"""Small, offline, human-led reconstruction of one scanned magazine."""
import argparse
import difflib
from hashlib import sha256
from html import escape
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess

ROOT = Path('work')
SOURCE = ROOT/'issue'
PLAN = ROOT/'order.tsv'
os.umask(0o077)


def load():
    paths = sorted(SOURCE.glob('[0-9][0-9][0-9].json'))
    if not paths:
        raise ValueError('Run vision first')
    pages = [json.loads(p.read_text()) for p in paths]
    lines = {}
    for i, page in enumerate(pages, 1):
        if (page['page'] != i or page['pages'] != len(paths) or
                page['sha256'] != pages[0]['sha256'] or page['issue'] != 'issue'):
            raise ValueError('Incomplete or mixed scan')
        for block in page['blocks']:
            key = f"{i:03}.{block['order']:04}"
            if key in lines:
                raise ValueError('Duplicate line ID')
            lines[key] = block
    return pages, lines


def prepare():
    pages, lines = load()
    html = ['<meta charset="utf-8"><title>Source lines</title>',
            '<style>body{font:16px system-ui} img{width:53%;float:left;position:sticky;top:0}'
            'p{margin-left:55%}section{display:flow-root}b{color:#a12}</style>']
    plan = []
    for i, page in enumerate(pages, 1):
        html.append(f'<section><h2>Page {i}</h2><a href="issue/{i:03}.jpg"><img src="issue/{i:03}.jpg" alt="Scan {i}"></a>')
        for k, row in lines.items():
            if k.startswith(f'{i:03}.'):
                text = ' '.join(row['text'].split())
                html.append(f'<p><b>{k}</b> {escape(text)}</p>')
                plan.append(f'{k}\tpage-{i}\ttext\t{text}\n')
        html.append('</section>')
    (ROOT/'source.html').write_text('\n'.join(html))
    if not PLAN.exists():
        PLAN.write_text(''.join(plan))


def assemble():
    pages, lines = load()
    used, groups, warnings = set(), {}, []
    for row in PLAN.read_text().splitlines():
        key, name, kind, preview = row.split('\t', 3)
        if key in used or key not in lines or preview != ' '.join(lines[key]['text'].split()):
            raise ValueError('Repeated, missing or edited source '+key)
        used.add(key)
        if kind == 'skip':
            continue
        if not re.fullmatch('[a-z][a-z0-9-]{0,62}', name) or kind not in ('text','caption','code','break'):
            raise ValueError('Check article name or line type '+key)
        g = groups.setdefault(name, dict(pages=[],lines=[],protected=[]))
        n = int(key.split('.')[0])
        if g['pages'][-1:] != [n]:
            g['pages'].append(n)
        if kind in ('code','caption'):
            g['protected'].append(preview)
        if kind in ('code','caption') or lines[key]['confidence'] < .85 or re.search(r'\d',preview):
            warnings.append([name,key,kind,preview])
        g['lines'].append(('\n' if kind=='break' else '')+preview)
    if set(lines) != used or not groups:
        raise ValueError('Account for every source line exactly once and keep at least one article')
    return pages[0]['sha256'], groups, warnings


def review():
    digest, groups, warnings = assemble()
    text = ''.join(f'## {name}\n'+'\n'.join(g['lines'])+'\n\n' for name,g in groups.items())
    data = dict(source=digest,plan=sha256(PLAN.read_bytes()).hexdigest(),groups=groups,
                warnings=warnings,raw=sha256(text.encode()).hexdigest())
    marker = ROOT/'review.json'
    if marker.exists() and json.loads(marker.read_text()) != data:
        raise ValueError('Changed plan. Archive review.json and all downstream outputs before rebuilding')
    marker.write_text(json.dumps(data,ensure_ascii=False,indent=2))
    (ROOT/'raw.txt').write_text(text)
    if not (ROOT/'edited.txt').exists():
        (ROOT/'edited.txt').write_text(text)
    print(len(groups),'articles,',len(warnings),'lines to inspect in review.json')


def checked():
    digest, groups, warnings = assemble()
    m = json.loads((ROOT/'review.json').read_text())
    if (m['source'] != digest or m['plan'] != sha256(PLAN.read_bytes()).hexdigest() or
            m['groups'] != groups or m['warnings'] != warnings or
            m['raw'] != sha256((ROOT/'raw.txt').read_bytes()).hexdigest()):
        raise ValueError('Stale evidence')
    return groups


def blocks(text):
    if not text.startswith('## '):
        raise ValueError('Missing first heading')
    parts = re.split(r'^## ',text,flags=re.M)[1:]
    result = {}
    for part in parts:
        name, _, body = part.partition('\n')
        if not body.strip() or name in result:
            raise ValueError('Empty or repeated article')
        result[name] = body.strip()
    return result


def compare():
    groups = checked()
    draft = (ROOT/'edited.txt').read_text()
    raw = (ROOT/'raw.txt').read_text()
    before, after = blocks(raw), blocks(draft)
    if list(after) != list(groups):
        raise ValueError('Changed article list or reading order')
    changes = []
    for name,g in groups.items():
        for protected in set(g['protected']):
            if after[name].splitlines().count(protected) < g['protected'].count(protected):
                raise ValueError('Missing protected line in '+name)
        if re.findall(r'\d+',before[name]) != re.findall(r'\d+',after[name]):
            changes.append(name+' — CHECK NUMBERS')
        if len(after[name]) < .85*len(before[name]):
            changes.append(name+' — CHECK OMISSIONS')
    delta = difflib.unified_diff(raw.splitlines(),draft.splitlines(),fromfile='OCR',tofile='Edited',lineterm='')
    (ROOT/'changes.txt').write_text('\n'.join(changes+list(delta))+'\n')
    return after, sha256((ROOT/'review.json').read_bytes()+draft.encode()).hexdigest()


def export(approval):
    articles, digest = compare()
    if approval != digest:
        raise ValueError('Check changes.txt and approve the current digest')
    groups = checked()
    target = ROOT/'editions'/digest
    target.mkdir(parents=True,exist_ok=False)
    (target/'transcript.txt').write_text((ROOT/'edited.txt').read_text())
    navigation = [[k,'issue',g['pages'],[]] for k,g in groups.items()]
    (target/'routes.json').write_text(json.dumps(dict(articles=navigation,parts=[],glossaries=[])))
    with sqlite3.connect(target/'index.sqlite') as db:
        db.execute('CREATE VIRTUAL TABLE articles USING fts5(name, body)')
        db.executemany('INSERT INTO articles VALUES (?,?)',articles.items())
    print(target)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['prepare','review','compare','export'])
    parser.add_argument('--approve')
    args = parser.parse_args()
    if args.stage=='prepare':
        prepare()
    elif args.stage=='review':
        review()
    elif args.stage=='compare':
        print(compare()[1])
    else:
        export(args.approve)
