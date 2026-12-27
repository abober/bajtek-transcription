"""Exercise an expedition with fabricated pages, a mock local model and no network."""
from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import factory
import guild


class Expedition(unittest.TestCase):
    def setUp(self):
        old = Path.cwd()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir,old)
        os.chdir(folder.name)
        guild.SOURCE.mkdir(parents=True)
        for i, text in enumerate(['Draw a square.', 'Each turn is 90 degrees.'],1):
            page = dict(issue='issue', page=i, pages=2, sha256='demo',
                        blocks=[dict(order=1,text=text,confidence=.82 if i==1 else .99)])
            (guild.SOURCE/f'{i:03}.json').write_text(json.dumps(page))
        self.assertEqual(factory.run('start'),'assemble')
        guild.PLAN.write_text(guild.PLAN.read_text().replace('page-1','lesson').replace('page-2','lesson'))
        self.assertEqual(factory.run('assemble'),'edit')

    def test_change_requires_a_new_handoff_and_approval(self):
        self.assertEqual(factory.run('check'),'export')
        path = guild.ROOT/'handoff.json'
        old = json.loads(path.read_text())
        self.assertEqual(old['pages'],{'lesson':[1,2]})
        self.assertEqual([x['reasons'] for x in old['findings']],[['confidence'],['digits']])
        draft = guild.ROOT/'edited.txt'
        correct = draft.read_text()
        draft.write_text(correct.replace('90','9'))
        self.assertEqual(factory.run('status'),'check')
        with self.assertRaises(ValueError):
            factory.run('export',old['approval'])
        factory.run('check')
        self.assertIn('numbers changed',path.read_text())
        with self.assertRaises(ValueError):
            factory.run('export',old['approval'])
        draft.write_text(correct)
        factory.run('check')
        data = json.loads(path.read_text())
        path.write_text('{}')
        with self.assertRaises(ValueError):
            factory.run('export',data['approval'])
        factory.run('check')
        self.assertEqual(factory.run('export',data['approval']),'complete')
        self.assertEqual(factory.run('status'),'complete')
        folder=guild.ROOT/'editions'/data['revision']
        self.assertEqual((folder/'transcript.txt').read_text(),correct)
        self.assertEqual(json.loads((folder/'approval.json').read_text()),data)

    def test_assignments_are_checked_and_inputs_are_pinned(self):
        original, cards = factory.load()
        for modify in [lambda c:c['stages'][0].update(next='editor'),
                       lambda c:c['review'].update(approval='automatic'),
                       lambda c:c['assistants']['edit'].update(socket='../editor.sock')]:
            cfg = deepcopy(original)
            modify(cfg)
            path = Path('changed.json')
            path.write_text(json.dumps(cfg))
            with self.assertRaises(ValueError):
                factory.load(path)
        with self.assertRaises(ValueError):
            factory.snapshot(original,dict(cards,twoflower='modified'))
        changed=deepcopy(original)
        changed['review']['flag_confidence_below']=.8
        with self.assertRaises(ValueError):
            factory.snapshot(changed,cards)
        page=guild.SOURCE/'001.json'
        page.write_text(page.read_text().replace('square','circle'))
        with self.assertRaises(ValueError):
            factory.run('status')

    def test_role_instructions_reach_local_models_and_never_rewrite_draft(self):
        draft = guild.ROOT/'edited.txt'
        before = draft.read_bytes()
        image = Path('sample.png')
        image.write_bytes(b'\x89PNG\r\n\x1a\n')
        settings,cards=factory.load()
        for job, spec in settings['assistants'].items():
            with patch('models.generate',return_value=dict(text='Proposal',stop='stop')) as generate:
                factory.assist(settings,cards,job,'lesson',image)
                _, payload, _ = generate.call_args.args
                message=payload['messages'][0]['content']
                if isinstance(message,list):
                    message=message[0]['text']
                self.assertIn(cards[spec['owner']].split('## Model instructions\n')[1].strip(),message)
                if job=='edit':
                    self.assertIn('Draw a square.',message)
                    self.assertIn('90 degrees.',message)
                log=json.loads(next(guild.ROOT.glob('lesson-'+job+'-*.json')).read_text())
                self.assertEqual(log['role'],spec['owner'])
                self.assertEqual(draft.read_bytes(),before)
