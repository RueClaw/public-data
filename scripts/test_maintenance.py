"""Exercise interruption, invalidation and private triage on disposable data."""
import io
from pathlib import Path
import shutil
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import guide_audit
import knowledge
import maintenance as queue
import maintenance_checks as checks


class QueueTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        self.root, self.private = base/'checkout', base/'private'
        self.root.mkdir()
        self.connect()

    def connect(self):
        self.db = queue.open_queue(self.root, self.private)
        self.addCleanup(self.db.close)

    def fixture(self):
        shutil.copytree(knowledge.ROOT/'knowledge', self.root/'knowledge')
        rows = []
        for path in (self.root/'knowledge/projects').glob('*.json'):
            project = knowledge.load(path)
            review = project['source']['review']
            rows.append(f'| [{path.stem}]({review}) |')
            patterns = [r['target'] for r in project['relationships'] if r['type'] == 'pattern']
            for name in [review, *patterns, *guide_audit.RULES]:
                (self.root/name).parent.mkdir(exist_ok=True, parents=True)
                shutil.copy(knowledge.ROOT/name, self.root/name)
        (self.root/'README.md').write_text('\n'.join(rows))

    def test_private_state(self):
        path = self.private/'maintenance.sqlite3'
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        link = self.private/'checkout-link'
        link.symlink_to(self.root)
        for directory in [self.root/'tmp', link]:
            with self.assertRaisesRegex(ValueError, 'outside'):
                queue.open_queue(self.root, directory)
        path.chmod(0o644)
        with self.assertRaisesRegex(ValueError, '0600'):
            queue.open_queue(self.root, self.private)

    def test_resume_and_version_changes(self):
        completed = []

        def finish(slug):
            if slug == 'b' and len(completed) == 1:
                raise KeyboardInterrupt
            completed.append(slug)
            return {}

        jobs = [queue.Job(s, 'e', lambda s=s: finish(s)) for s in 'abc']
        with self.assertRaises(KeyboardInterrupt):
            queue.batch(self.db, 'daily', jobs, 'v1', 3, 100)
        self.db.close()
        self.connect()
        self.assertEqual(queue.status(self.db, 'daily', 110, 0)['remaining'], 2)
        jobs[1].run = lambda: completed.append('b') or {}
        run = lambda version: queue.batch(self.db, 'daily', jobs, version, 3, 110)['checked']
        self.assertEqual(run('v1'), 2)
        self.assertEqual(completed, list('abc'))
        self.assertEqual(run('v1'), 0)
        for key in ['source', 'revision', 'evidence']:
            setattr(jobs[0], key, 'new')
            self.assertEqual(run('v1'), 1)
        jobs.pop()
        self.assertEqual(run('v2'), 2)
        self.assertEqual(queue.status(self.db, 'daily', 110, 0)['total'], 2)

    def test_backoff_and_recovery(self):
        def fail():
            raise OSError('unavailable')
        job = queue.Job('test', 'sha', fail)
        run = lambda t: queue.batch(self.db, 'upstream', [job], 'v', 1, t)
        now = 10
        for i in range(10):
            self.assertEqual(run(now)['checked'], 1)
            state = queue.status(self.db, 'upstream', now, 1)
            self.assertEqual(state['blocked'], 1)
            self.assertEqual(state['results'][0]['result']['activity'], 'unknown')
            now += min(900 * 2**i, queue.DAY)
            self.assertEqual(run(now - 1)['checked'], 0)
        job.run = lambda: {'activity': 'identical'}
        self.assertEqual(run(now), {'checked': 1, 'changed': 1})
        self.assertEqual(queue.status(self.db, 'upstream', now, 1)['clear'], 1)
        self.assertEqual(run(now + 7 * queue.DAY - 1)['checked'], 0)
        self.assertEqual(run(now + 7 * queue.DAY)['changed'], 0)

    def test_review_drift_scoped_to_its_consumers(self):
        self.fixture()
        def run(now):
            jobs, workflow, _ = queue.plan(self.root, self.private, 'daily')
            return queue.batch(self.db, 'daily', jobs, workflow, 100, now)
        def snapshot():
            return {p: p.read_bytes() for p in (self.root/'knowledge').rglob('*') if p.is_file()}
        before = snapshot()
        run(100)
        self.assertEqual(run(101)['checked'], 0)
        path = self.root/'reviews/tinyasr.md'
        path.write_text(path.read_text() + '\nNew evidence.\n')
        self.assertEqual(run(102), {'checked': 2, 'changed': 2})
        result = queue.status(self.db, 'daily', 102, 100)
        self.assertEqual(result['blocked'], 1)
        rows = {r['subject']: r for r in result['results']}
        self.assertEqual(rows['@knowledge']['state'], 'blocked')
        self.assertEqual(rows['worktrunk']['checked'], queue.stamp(100))
        drift = rows['tinyasr']['result']
        self.assertIn('recheck-evidence', drift['issues'])
        self.assertEqual(len(drift['claims']['tinyasr/revise-drafts']['sections']['A draft is not a transaction']), 1)
        self.assertEqual(drift['preview']['review_sha256'], knowledge.fingerprint(path.read_bytes()))
        lesson = 'knowledge/lessons/commit-dictation-once.json'
        self.assertEqual(set(drift['affected']), {lesson, 'knowledge/editorial/local-speech-recognition.json'})
        self.assertEqual(drift['affected'][lesson], ['tinyasr/revise-drafts'])
        self.assertEqual(before, snapshot())

    def test_orphan_project_survives_inventory_removal(self):
        self.fixture()
        (self.root/'reviews/tinyasr.md').unlink()
        (self.root/'README.md').write_text('')
        jobs, _, _ = queue.plan(self.root, self.private, 'daily')
        result = next(j.run() for j in jobs if j.subject == 'tinyasr')
        self.assertIn('missing-markdown', result['issues'])
        self.assertIsNone(result['preview'])
        self.assertIn('knowledge/lessons/commit-dictation-once.json', result['affected'])

    def test_monthly_search_failure_and_coverage(self):
        self.fixture()
        with patch.object(checks.evaluate_search, 'evaluate', return_value=dict(top10=6, expected=7)):
            self.assertIn('next', checks.search(self.root))
        topic = checks.coverage(self.root)['topics']['local-speech-recognition']
        self.assertIn('tinyasr/batch-throughput', topic['unverified'])
        self.assertIn('tinyasr/batch-throughput', topic['conflicts'])

    def test_links_and_incomplete_headers(self):
        path = self.root/'links.md'
        path.write_text('[ok](links.md#anchor) [outside](../private) [missing](gone.md) '
                        '[net](https://example.org/) `[inline](ignore)`\n```md\n[x](ignore)\n```')
        self.assertEqual(checks.local_links(self.root, path), ['../private', 'gone.md'])
        item = dict(slug='absent', issues=['missing-markdown'])
        data = checks.review(self.root, item, None)
        self.assertIn('unknown', data)
        self.assertIn('next', data)
        self.assertNotIn('candidate', data)

    def test_weekly_proposals_and_duplicates(self):
        self.fixture()
        result = checks.synthesis(self.root)
        self.assertTrue(result['proposals'])
        for row in result['proposals']:
            self.assertFalse({'tinyasr/revise-drafts', 'handy/shortcut-dictation'} <= set(row['claims']))
        a = dict(id='a', decision='Commit once.', evidence=['one/a'])
        b = dict(id='b', decision='commit once', evidence=['two/b'])
        with patch.object(checks, 'topics', return_value=[dict(lessons=[a, b], columns=[])]):
            self.assertEqual(checks.synthesis(self.root)['possibleDuplicates'], [['a', 'b']])

    def test_check_exact_revision(self):
        self.fixture()
        meta = checks.metadata(self.root, 'tinyasr')
        with patch.object(checks, 'compare_revision', return_value=dict(activity='ahead', commitsAhead=2)) as compare:
            result = checks.upstream(self.root, 'tinyasr', meta)
            compare.assert_called_once_with('dkaraush/tinyasr', meta['revision'])
            self.assertIn('knowledge/lessons/commit-dictation-once.json', result['affected'])
        with patch('library_agent.urlopen', return_value=io.BytesIO(b'{"ahead_by":0}')) as request:
            with self.assertRaises(ValueError):
                checks.upstream(self.root, 'tinyasr', meta)
            self.assertTrue(request.call_args.args[0].full_url.endswith('...HEAD?per_page=1&page=2'))

    def test_guide_sampling_uses_separate_history(self):
        self.fixture()
        path = self.private/'guide-audit.sqlite3'
        audit = sqlite3.connect(path)
        with audit:
            audit.execute('CREATE TABLE checks(slug, kind, record)')
            for kind in ['guide', 'source']:
                record = dict(status='pass', date='2025-02-01', hash='old', rules='old', note='private')
                audit.execute('INSERT INTO checks VALUES (?,?,?)', ('tinyasr', kind, knowledge.encode(record)))
        audit.close()
        before = path.read_bytes()
        jobs, _, _ = queue.plan(self.root, self.private, 'monthly')
        result = next(j.run() for j in jobs if j.subject == '@guides')
        self.assertTrue(result['sample']['tinyasr']['priorPassSample'])
        self.assertEqual(result['sample']['tinyasr']['lastSourceCheck'], '2025-02-01')
        self.assertNotIn('private', str(result))
        self.assertEqual(path.read_bytes(), before)

    def test_reconcile_private_experiment(self):
        self.fixture()
        args = (self.db, self.root, 'tinyasr/revise-drafts', 'contradicts', 'private note', 100)
        report = queue.observe(*args)
        self.assertEqual(report['lessons'], ['commit-dictation-once'])
        self.assertNotIn('private note', str(report))
        self.assertEqual(queue.observe(*args)['changed'], 0)
        with self.assertRaisesRegex(ValueError, 'Unknown claim'):
            queue.observe(self.db, self.root, 'missing/claim', 'supports', 'note', 102)
        queue.observe(self.db, self.root, 'tinyasr/batch-throughput', 'supports', 'second', 103)
        path = self.root/'knowledge/projects/tinyasr.json'
        project = knowledge.load(path)
        project['capabilities'][1]['limitation'] += ' Recheck.'
        path.write_text(knowledge.encode(project))
        results = queue.observations(self.db, self.root, 2)['results']
        self.assertEqual([r['evidenceChanged'] for r in results], [False, True])
        self.assertEqual(results[0]['note'], 'private note')


if __name__ == '__main__':
    unittest.main()
