"""Exercise the private publication handoff with independent scheduler sessions."""
from datetime import datetime, timezone
from pathlib import Path
import shutil
import tempfile
import unittest

import knowledge
import maintenance
import review_flow as flow


class FlowTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name).resolve()/'private'
        self.root = self.directory.parent/'public'
        (self.root/'reviews').mkdir(parents=True)
        (self.root/'knowledge/projects').mkdir(parents=True)
        shutil.copy(knowledge.ROOT/'knowledge/taxonomy.json', self.root/'knowledge')
        self.now = int(datetime(2027, 1, 3, 15, tzinfo=timezone.utc).timestamp())
        self.connect()

    def connect(self):
        self.db = maintenance.open_queue(self.root, self.directory)
        self.addCleanup(self.db.close)
        flow.initialize(self.db)

    def daily(self):
        jobs = [maintenance.Job(s, 'guide', lambda: dict(issues=['missing-guide'], brokenLinks=[]),
                                source='https://github.com/test/'+s, revision='a'*40,
                                review_hash='md', issues=('missing-guide',)) for s in ('a', 'b', 'c', 'd')]
        maintenance.batch(self.db, 'daily', jobs, 'workflow', 4, self.now)
        return jobs

    def handoff(self, jobs, **kwargs):
        return flow.handoff(self.db, jobs, 'workflow', kwargs.pop('history', {}), self.now, **kwargs)

    def test_persistent_handoff_expires_and_rechecks(self):
        jobs = self.daily()
        self.assertFalse(self.handoff(jobs)['candidates'])
        plan = self.handoff(jobs, prepare=True, prefer='d')
        self.assertEqual([r['slug'] for r in plan['candidates']], ['d', 'a', 'b'])
        self.db.close()
        self.connect()
        self.now += 3600
        self.assertEqual(self.handoff(jobs), plan)
        jobs[3].evidence = 'guide edited'
        jobs[0].revision = 'b'*40
        self.assertEqual([r['slug'] for r in self.handoff(jobs)['candidates']], ['b'])
        self.now += 3*3600
        self.assertIn('fallback', self.handoff(jobs))

    def test_preference_requires_current_actionable_input(self):
        jobs = self.daily()
        with self.assertRaises(ValueError):
            self.handoff(jobs, prepare=True, prefer='../other')
        history = {'a': {'guide': dict(status='blocked')}, 'b': {'source': dict(status='pass', date='2027-01-02')}}
        picks = self.handoff(jobs, history=history, prepare=True)['candidates']
        self.assertEqual([r['slug'] for r in picks], ['c', 'd'])
        flow.finish(self.db, 'c', self.now)
        self.assertEqual(self.handoff(jobs, prepare=True)['completed'], 'c')
        with self.assertRaises(ValueError):
            flow.finish(self.db, 'd', self.now)

    def test_only_matching_comparison_has_priority(self):
        jobs = self.daily()
        compare = maintenance.Job('d', 'md', lambda: dict(activity='ahead', commitsAhead=12, next='inspect'),
                                  source=jobs[3].source, revision=jobs[3].revision)
        maintenance.batch(self.db, 'upstream', [compare], 'v', 1, self.now)
        first = self.handoff(jobs, prepare=True)['candidates'][0]
        self.assertEqual(first['slug'], 'd')
        self.assertEqual(first['upstream']['commitsAhead'], 12)
        jobs[3].review_hash = 'changed'
        self.assertNotIn('d', [r['slug'] for r in self.handoff(jobs)['candidates']])

    def test_rotation_and_pacific_midnight(self):
        jobs = self.daily()
        self.now += 16*3600 + 1800
        self.handoff(jobs, prepare=True)
        self.now += 3600
        self.assertIn('fallback', self.handoff(jobs))
        self.assertEqual(self.handoff(jobs, prepare=True)['candidates'][0]['slug'], 'd')

    def review(self, slug='example'):
        path = self.root/'reviews'/f'{slug}.md'
        path.write_text('# Test\n**Repo:** https://github.com/test/example\n**Reviewed:** 2026-10-20\n'
                        '**License:** MIT\n**Revision:** ' + 'a'*40 +
                        '\n## Finding\nOnly applies locally.\n\n```md\n## Fake\nFake claim\n```\n')
        return path

    def scan(self, **kwargs):
        return flow.scan(self.db, self.root, self.now, **kwargs)

    def data(self):
        return dict(review_sha256=knowledge.source(self.root, 'example')[0]['review_sha256'],
                    topic=None, lesson='Test locally.', first_experiment='Try two fixtures.',
                    capability=dict(id='local-mode', problem='Availability', behavior='Runs locally',
                                    conditions='Local device', limitation='One device', verification='inference',
                                    sections=['Finding'], permalink=None))

    def test_baseline_and_automatic_extraction(self):
        existing = self.review('old')
        self.assertEqual(self.scan(baseline=True)['baseline'], 1)
        with self.assertRaises(ValueError):
            self.scan(baseline=True)
        path = self.review()
        before = path.read_bytes()
        self.assertEqual(self.scan()['slugs'], ['example'])
        packet = flow.show(self.db, self.root, 'example')
        self.assertEqual(packet['evidence'], [dict(section='Finding', line=7, excerpt='Only applies locally.')])
        self.assertEqual(self.scan()['unchanged'], 2)
        self.assertEqual(path.read_bytes(), before)
        self.assertFalse(list((self.root/'knowledge/projects').iterdir()))
        existing.write_text(existing.read_text() + 'changed')
        self.assertEqual(self.scan()['pending'], 2)

    def test_validated_draft_retries_and_changed_source(self):
        self.scan(baseline=True)
        path = self.review()
        self.scan()
        data = self.data()
        def save():
            return flow.save(self.db, self.root, 'example', data)
        self.assertTrue(save()['changed'])
        self.assertFalse(save()['changed'])
        self.assertEqual(self.scan()['drafted'], 1)
        data['lesson'] = 'Overwritten'
        with self.assertRaises(ValueError):
            save()
        before = path.read_text()
        path.write_text(before + 'Changed')
        with self.assertRaises(ValueError):
            flow.show(self.db, self.root, 'example')
        self.assertEqual(self.scan()['pending'], 1)
        with self.assertRaises(ValueError):
            save()
        self.assertIsNone(flow.show(self.db, self.root, 'example')['draft'])
        path.write_text(before)
        self.assertEqual(self.scan()['drafted'], 1)
        self.assertEqual(flow.show(self.db, self.root, 'example')['draft']['lesson'], 'Test locally.')

    def test_no_uncited_or_invented_observations(self):
        path = self.review()
        self.scan(baseline=True)
        self.scan(target='example')
        for change in (dict(sections=['Fake']), dict(sections=['Missing']), dict(verification='observed-test'),
                       dict(permalink='https://example.com/')):
            data = self.data()
            data['capability'].update(change)
            with self.assertRaises(ValueError):
                flow.save(self.db, self.root, 'example', data)
        path.write_text(path.read_text() + '\n## Finding\nambiguous')
        self.scan()
        with self.assertRaises(ValueError):
            flow.save(self.db, self.root, 'example', self.data())

    def test_curated_and_ineligible_exit_queue(self):
        self.scan(baseline=True)
        path = self.review()
        self.scan()
        record = self.root/'knowledge/projects/example.json'
        record.write_text('curated')
        self.assertEqual(self.scan()['retired'], 1)
        with self.assertRaises(ValueError):
            self.scan(target='example')
        self.assertEqual(record.read_text(), 'curated')
        record.unlink()
        path.write_text('# No metadata')
        self.assertEqual(self.scan()['pending'], 0)
        with self.assertRaises(ValueError):
            self.scan(target='../outside')

    def test_defer_is_tied_to_one_review_fingerprint(self):
        self.scan(baseline=True)
        path = self.review()
        self.scan()
        digest = self.data()['review_sha256']
        flow.defer(self.db, self.root, 'example', digest)
        self.assertEqual(self.scan()['pending'], 0)
        self.assertEqual(flow.drafts(self.db, 5, 'deferred')['slugs'], ['example'])
        path.write_text(path.read_text() + 'New details')
        self.assertEqual(self.scan()['pending'], 1)
        with self.assertRaises(ValueError):
            flow.defer(self.db, self.root, 'example', digest)

    def test_backfill_migrates_baseline_and_resumes_across_restarts(self):
        for slug in ('example', 'other', 'third'):
            self.review(slug)
        self.scan(baseline=True)
        self.db.execute('DROP TABLE review_backfill')  # Existing pre-backfill database.
        self.db.close()
        self.connect()
        first = flow.backfill(self.db, self.root, self.now, 2)
        self.assertEqual(first['slugs'], ['example', 'other'])
        self.assertEqual(first['total'], 3)
        flow.save(self.db, self.root, 'example', self.data())
        self.db.close()
        self.connect()
        retry = flow.backfill(self.db, self.root, self.now + 60, 2)
        self.assertEqual(retry['slugs'], ['other'])
        self.assertEqual(retry['drafted'], 1)
        self.assertEqual(retry['unstarted'], 1)
        following = flow.backfill(self.db, self.root, self.now + 86400, 1)
        self.assertEqual(following['slugs'], ['other'])
        self.assertEqual(following['remaining'], 2)

    def test_backfill_keeps_current_work_separate_and_retires_old_evidence(self):
        path = self.review()
        self.review('old')
        self.scan(baseline=True)
        flow.backfill(self.db, self.root, self.now)
        self.review('fresh')
        self.assertEqual(self.scan()['slugs'], ['fresh'])
        self.assertEqual(flow.drafts(self.db, 10)['pending'], 3)
        path.write_text(path.read_text() + 'Revised review')
        (self.root/'knowledge/projects/old.json').write_text('curated')
        progress = flow.backfill(self.db, self.root, self.now)
        self.assertEqual(progress['retired'], 2)
        self.assertEqual(progress['remaining'], 0)
        self.assertEqual(progress['slugs'], [])
        self.assertEqual(self.scan()['slugs'], ['example', 'fresh'])

    def test_backfill_daily_cap_and_deferred_work(self):
        for i in range(7):
            self.review('old-' + str(i))
        self.scan(baseline=True)
        for limit in (0, 6):
            with self.assertRaises(ValueError):
                flow.backfill(self.db, self.root, self.now, limit)
        now = self.now + 16*3600 + 1800  # 23:30 Pacific
        first = flow.backfill(self.db, self.root, now)
        self.assertEqual(first['assignedToday'], 5)
        for slug in first['slugs']:
            flow.defer(self.db, self.root, slug, knowledge.source(self.root, slug)[0]['review_sha256'])
        self.assertEqual(flow.backfill(self.db, self.root, now + 60)['slugs'], [])
        self.assertEqual(flow.backfill_status(self.db, now + 3600)['assignedToday'], 0)
        next_day = flow.backfill(self.db, self.root, now + 3600)
        self.assertEqual(next_day['slugs'], ['old-5', 'old-6'])
        self.assertEqual(next_day['remaining'], 2)
        self.assertEqual(next_day['deferred'], 5)

    def test_backfill_prefers_topic_leads_without_assigning_a_topic(self):
        self.review('alpha')
        match = self.review('zen')
        match.write_text(match.read_text().replace('# Test', '# Dictation tool'))
        self.scan(baseline=True)
        result = flow.backfill(self.db, self.root, self.now, 1)
        self.assertEqual(result['slugs'], ['zen'])
        self.assertIsNone(flow.show(self.db, self.root, 'zen')['draft'])


if __name__ == '__main__':
    unittest.main()
