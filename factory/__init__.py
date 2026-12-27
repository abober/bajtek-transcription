"""A local transcription expedition with human review and resumable handoffs."""
from argparse import Namespace
from hashlib import sha256
import json
from pathlib import Path
import re

import guild
import models

BASE = Path(__file__).resolve().parents[1]
CONFIG = BASE/'expeditions/bajtek/expedition.json'
WORK = guild.ROOT
STAGES = ('start', 'assemble', 'edit', 'check', 'handoff', 'export')
ROLES = ('twoflower', 'carrot', 'vetinari', 'zgredek', 'editor')


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def load(config=CONFIG):
    settings = json.loads(config.read_text())
    review = settings['review']
    steps = settings['stages']
    if (settings['schema'] != 1 or settings['id'] != 'bajtek' or settings['source'] != str(guild.SOURCE)
            or tuple(row['action'] for row in steps) != STAGES
            or [row['owner'] for row in steps] != ['twoflower','twoflower','vetinari','carrot','zgredek','editor']
            or [row['next'] for row in steps] != [row['owner'] for row in steps[1:]] + [None]
            or [row['deliverable'] for row in steps] != ['source.html','review.json','edited.txt',
                                                        'changes.txt','handoff.json','transcript.txt']
            or review['approval'] != 'human' or review['protected'] != ['caption','code']
            or not 0 < review['flag_confidence_below'] <= 1
            or not 0 <= review['flag_shortening_above'] < 1):
        raise ValueError('Invalid expedition, handoff order or review policy')
    if set(settings['assistants']) != {'edit','tags','crop','witness'}:
        raise ValueError('Missing assistant assignment')
    for job, spec in settings['assistants'].items():
        if spec['owner'] != ('vetinari' if job in ('edit','tags') else 'twoflower'):
            raise ValueError('Invalid assistant assignment')
        if job == 'witness':
            if spec.get('backend') != 'ollama':
                raise ValueError('Expected local Ollama')
        elif not re.fullmatch(r'[a-z0-9-]+\.sock',spec['socket']):
            raise ValueError('Only a local socket name is allowed')
    cards = {key:(BASE/'roles'/key/'ROLE.md').read_text() for key in ROLES}
    if not all(card.strip() for card in cards.values()):
        raise ValueError('Missing role instructions')
    return settings, cards


def save(name, value):
    path = WORK/name
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')
    temp.replace(path)


def inspect_run(settings, cards):
    pages, _ = guild.load()
    return dict(expedition=settings['id'], configuration=digest(settings), roles=digest(cards),
                source=pages[0]['sha256'], ocr=digest(pages))


def snapshot(settings, cards):
    marker = WORK/'expedition.json'
    if not marker.exists() or json.loads(marker.read_text()) != inspect_run(settings, cards):
        raise ValueError('Start first. Changed OCR, configuration or roles require a fresh workspace')
    return json.loads(marker.read_text())


def start(settings, cards):
    run = inspect_run(settings, cards)
    if (WORK/'expedition.json').exists():
        snapshot(settings,cards)
    guild.prepare()
    save('expedition.json',run)


def check(settings, cards):
    run = snapshot(settings,cards)
    articles, revision = guild.compare()
    raw = guild.blocks((WORK/'raw.txt').read_text())
    policy = settings['review']
    _, lines = guild.load()
    findings = []
    for row in guild.PLAN.read_text().splitlines():
        key, article, kind, text = row.split('\t',3)
        if kind == 'skip':
            continue
        reasons = []
        if lines[key]['confidence'] < policy['flag_confidence_below']:
            reasons.append('confidence')
        if kind in policy['protected']:
            reasons.append(kind)
        if re.search(r'\d',text):
            reasons.append('digits')
        if reasons:
            findings.append(dict(article=article,line=key,reasons=reasons))
    for name, text in articles.items():
        reasons = []
        if re.findall(r'\d+',text) != re.findall(r'\d+',raw[name]):
            reasons.append('numbers changed')
        if len(text) < len(raw[name]) * (1-policy['flag_shortening_above']):
            reasons.append('possible omission')
        if '[?]' in text:
            reasons.append('uncertain reading')
        if reasons:
            findings.append(dict(article=name,reasons=reasons))
    groups = guild.checked()
    handoff = dict(run=run, revision=revision, stages=settings['stages'],
                   pages={name:g['pages'] for name,g in groups.items()},findings=findings,
                   changes=sha256((WORK/'changes.txt').read_bytes()).hexdigest())
    handoff['approval'] = digest(handoff)
    return handoff


def assist(settings, cards, job, article, image):
    snapshot(settings,cards)
    spec = settings['assistants'][job]
    card = cards[spec['owner']]
    instructions = card.partition('## Model instructions\n')[2].partition('\n## ')[0].strip()
    if not instructions:
        raise ValueError('Missing model instructions')
    socket = WORK/spec['socket'] if 'socket' in spec else None
    models.run(Namespace(job=job,article=article,image=image,socket=socket),
               instructions=instructions,owner=spec['owner'])


def status(settings,cards):
    if not (WORK/'expedition.json').exists():
        return 'start'
    snapshot(settings,cards)
    if not (WORK/'review.json').exists():
        return 'assemble'
    guild.checked()
    if not (WORK/'handoff.json').exists():
        return 'edit'
    last = json.loads((WORK/'handoff.json').read_text())
    if last != check(settings,cards):
        return 'check'
    folder = WORK/'editions'/last['revision']
    if folder.exists():
        if not (folder/'approval.json').is_file() or json.loads((folder/'approval.json').read_text()) != last:
            raise ValueError('Edition directory exists without this expedition approval')
        return 'complete'
    return 'export'


def run(action, approval=None):
    settings,cards = load()
    if action == 'start':
        start(settings,cards)
    elif action == 'assemble':
        snapshot(settings,cards)
        guild.review()
    elif action == 'check':
        handoff = check(settings,cards)
        save('handoff.json',handoff)
        print('Inspect work/changes.txt and work/handoff.json against the scan.')
        print('Review items:',len(handoff['findings']))
        print('Approval ID:',handoff['approval'])
    elif action == 'export':
        current = check(settings,cards)
        saved = WORK/'handoff.json'
        if (not saved.is_file() or json.loads(saved.read_text()) != current
                or approval != current['approval']):
            raise ValueError('Review the current handoff and supply its approval ID')
        guild.export(current['revision'])
        save(Path('editions')/current['revision']/'approval.json',current)
    elif action != 'status':
        raise ValueError('Unknown action')
    pending = status(settings,cards)
    if pending == 'complete':
        print('Complete. Local files only.')
    else:
        step = next(s for s in settings['stages'] if s['action'] == pending)
        print('Next:',pending,'|',step['owner'],'| roles/'+step['owner']+'/ROLE.md')
        if pending == 'edit':
            print('Review work/edited.txt, then run python3 -m factory check.')
    return pending
