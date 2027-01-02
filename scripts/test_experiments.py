"""Keep project trials and all simulated evaluator histories in disposable private state."""
from contextlib import closing
from datetime import date, timedelta
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import experiment_runner as runner
import experiments as book
import knowledge
import maintenance


class TrialTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.db = book.open_book(knowledge.ROOT, self.base/'first')
        self.addCleanup(self.db.close)
        self.data = book.template(knowledge.ROOT, 'tinyasr')
        self.data.update(procedure='Private setup', expected='Private expectation', limitations='Private limitations',
                         environmentNotes='Private device name')
        self.data['stages']['sourceReview'] = 'pass'

    def record(self):
        return book.save(self.db, *book.manual(knowledge.ROOT, self.data))

    def test_private_decision_and_independent_stages(self):
        self.data.update(decision='defer', reason='Private reason')
        first = self.record()
        self.assertFalse(first['tried'])
        self.data['stages'].update(installation='fail', useCase='blocked')
        self.data.update(failure='Private log path', decision='reject', recheck=date.today().isoformat())
        second = self.record()
        self.assertTrue(second['tried'])
        self.assertEqual(second['failedOn'], self.data['tested'])
        self.assertEqual(book.history(self.db, due=True), [second])
        record = book.get(self.db, second['id'], private=True)
        self.assertEqual(record['private']['previous'], first['id'])
        self.assertEqual(record['private']['decision'], 'reject')
        self.assertEqual(record['report']['stages']['basicFunction'], 'unknown')
        redacted = book.get(self.db, second['id'])
        for value in ('Private', 'reject', 'reason', 'recheck', 'previous', 'failure'):
            self.assertNotIn(value, json.dumps(redacted))
        self.assertNotIn('Private', str(book.history(self.db)))
        self.data['stages'].update(installation='pass', useCase='unknown')
        self.data.update(recheck=(date.today() + timedelta(days=1)).isoformat(), decision='adopt')
        self.record()
        self.assertEqual(book.history(self.db, due=True), [])
        self.assertEqual(len(book.history(self.db, 'tinyasr')), 3)

    def test_claim_link_and_disagreement(self):
        self.data.update(claim='tinyasr/revise-drafts', finding='contradicts',
                         measurements={'attempts': 2, 'successes': 0, 'latencyMs': 43.7}, failure='Private result')
        with self.assertRaisesRegex(ValueError, 'functional'):
            self.record()
        self.data['stages']['useCase'] = 'fail'
        result = self.record()
        self.assertIn('commit-dictation-once', result['lessons'])
        observation = maintenance.observations(self.db, knowledge.ROOT, 1)['results'][0]
        self.assertEqual(observation['outcome'], 'contradicts')
        self.assertIn(f"Experiment {result['id']} ", observation['note'])
        self.assertNotIn('Private', observation['note'])
        self.assertFalse(observation['evidenceChanged'])
        self.assertEqual(book.get(self.db, result['id'])['measurements']['attempts'], 2)

    def test_atomic_observation(self):
        self.data['stages']['basicFunction'] = 'pass'
        self.data.update(claim='tinyasr/revise-drafts', finding='supports')
        with patch.object(maintenance, 'store_observation', side_effect=sqlite3.Error('failed')):
            with self.assertRaises(sqlite3.Error):
                self.record()
        self.assertFalse(book.history(self.db))

    def test_reject_ambiguous_and_private_export_inputs(self):
        self.data['stages']['basicFunction'] = 'pass'
        for change in [dict(revision='a'*40), dict(project='../other'), dict(log='details'),
                       dict(decision='reject'), dict(tested='2100-01-01'), dict(recheck='2000-01-01'),
                       dict(environment=dict(self.data['environment'], system='my-machine')),
                       dict(stages=dict(self.data['stages'], installation='fail')),
                       dict(stages=dict.fromkeys(book.STAGES, 'unknown')),
                       dict(claim='worktrunk/local-integration', finding='supports'),
                       dict(claim='tinyasr/unknown', finding='supports'),
                       dict(measurements={'attempts': True}), dict(measurements={'address': 3}),
                       dict(measurements={'latencyMs': float('nan')}), dict(measurements={'errors': -1}),
                       dict(measurements={'attempts': 1, 'successes': 2})]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                book.manual(knowledge.ROOT, self.data | change)
        self.assertFalse(book.history(self.db))

    def test_replay_and_compare(self):
        baseline, _ = book.manual(knowledge.ROOT, self.data)
        self.data['environment'].update(system='linux', network='offline')
        self.data['measurements']['durationMs'] = 15
        other, _ = book.manual(knowledge.ROOT, self.data)
        diff = book.compare(baseline, other)
        self.assertTrue(diff['sameEvidence'])
        self.assertEqual(set(diff['differences']), {'environment', 'measurements'})
        self.assertFalse(book.compare(baseline, other | {'sources': {}})['sameEvidence'])
        with self.assertRaises(ValueError):
            book.compare(baseline, other | {'kind': 'lesson'})

    def test_sandbox_unavailable_never_falls_back(self):
        with patch.object(runner.subprocess, 'run', side_effect=FileNotFoundError) as invoke:
            result = book.save(self.db, *book.run(knowledge.ROOT, 'commit-dictation-once'))
            self.assertLessEqual(invoke.call_count, 1)
            if invoke.called:
                cmd = invoke.call_args.args[0]
                self.assertIn('--unshare-all', cmd)
                self.assertIn('--clearenv', cmd)
                self.assertNotIn(str(knowledge.ROOT), str(cmd))
                self.assertEqual(invoke.call_args.kwargs['env'], {})
                self.assertEqual(invoke.call_args.kwargs['timeout'], 10)
        self.assertEqual(result['status'], 'blocked')
        self.assertIsNone(result['measurements'])
        self.assertNotIn('stages', result)
        self.assertEqual(maintenance.observations(self.db, knowledge.ROOT, 10)['results'], [])

    def test_pins_and_no_custom_execution(self):
        worker = self.base/'worker'
        worker.write_text('changed')
        with patch.object(runner, 'WORKER', worker), patch.object(runner.subprocess, 'run') as launch:
            for name in ('commit-dictation-once', 'arbitrary'):
                with self.assertRaises(ValueError):
                    runner.sandbox(name)
            launch.assert_not_called()
        collection = knowledge.read_collection(knowledge.ROOT)
        name = 'prove-the-candidate'
        directory = self.base/'knowledge/lessons'
        directory.mkdir(parents=True)
        path = directory/(name+'.json')
        shutil.copy(knowledge.ROOT/'knowledge/lessons'/path.name, path)
        path.write_text(path.read_text() + '\n')
        with self.assertRaisesRegex(ValueError, 'changed'):
            runner.recipe(self.base, name, collection)

    @unittest.skipUnless(Path('/usr/bin/bwrap').is_file(), 'Linux Bubblewrap required for live fixtures')
    def test_two_disposable_evaluators(self):
        with closing(book.open_book(knowledge.ROOT, self.base/'second')) as db:
            for name in runner.RECIPES:
                with self.subTest(recipe=name):
                    first = book.save(self.db, *book.run(knowledge.ROOT, name))
                    second = book.save(db, *book.run(knowledge.ROOT, name))
                    self.assertEqual(first['status'], 'pass')
                    self.assertEqual(first['expected'], first['measurements'])
                    report = book.get(self.db, first['id'])
                    self.assertNotIn('stages', report)
                    self.assertGreaterEqual(len(report['sources']), 2)
                    self.assertFalse(book.compare(report, book.get(db, second['id']))['differences'])
            self.assertFalse(maintenance.observations(db, knowledge.ROOT, 1)['results'])

    def test_sandbox_output_validation(self):
        if not Path('/usr/bin/bwrap').is_file():
            self.skipTest('requires Bubblewrap')
        with patch.object(runner.subprocess, 'run', side_effect=subprocess.TimeoutExpired('bwrap', 10)):
            self.assertEqual(runner.sandbox('restore-the-evidence')['status'], 'blocked')
        report = {'runtime': {'python': '3.13.0'}, 'measurements': {'verifiedPair': 1, 'missingReported': 0}}
        with patch.object(runner.subprocess, 'run') as launch:
            launch.return_value.stdout = json.dumps(report)
            self.assertEqual(runner.sandbox('restore-the-evidence')['status'], 'fail')
            report['runtime']['secret'] = 'Private'
            launch.return_value.stdout = json.dumps(report)
            with self.assertRaises(ValueError):
                runner.sandbox('restore-the-evidence')


if __name__ == '__main__':
    unittest.main()
