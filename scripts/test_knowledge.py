"""Exercise the pilot as a reference set and mutate only disposable copies."""
from pathlib import Path
import re
import shutil
import tempfile
import unittest

from topics import topics
from knowledge import ROOT, encode, extract, inventory, knowledge, load, read_collection


class KnowledgeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.data = self.root / 'knowledge'
        shutil.copytree(ROOT / 'knowledge', self.data)
        for folder in ('reviews', 'patterns'):
            (self.root / folder).mkdir()
        for path in (self.data / 'projects').glob('*.json'):
            row = load(path)
            files = [row['source']['review']]
            files.extend(link['target'] for link in row['relationships'] if link['type'] == 'pattern')
            for name in files:
                (self.root / name).parent.mkdir(exist_ok=True, parents=True)
                shutil.copy(ROOT / name, self.root / name)
        self.project = self.data / 'projects/tinyasr.json'
        self.lesson = self.data / 'lessons/commit-dictation-once.json'

    def test_alias_and_evidence(self):
        for alias, topic in [(' ASR ', 'local-speech-recognition'), ('worktrees', 'parallel-coding-agents'),
                             ('context management', 'agent-memory')]:
            result = knowledge(self.root, alias)
            self.assertGreaterEqual(len(result['projects']), 2)
            self.assertTrue(result['lessons'])
            self.assertTrue(all(item['topic'] == topic for item in result['projects'] + result['lessons']))
        with self.assertRaisesRegex(ValueError, 'Unknown topic'):
            knowledge(self.root, 'missing')

    def test_comparison_evidence_and_local_links(self):
        guides = topics(self.root)
        self.assertEqual({g['id'] for g in guides}, {'local-speech-recognition', 'agent-memory', 'parallel-coding-agents'})
        for guide in guides:
            page = self.data / 'topics' / (guide['id'] + '.md')
            text = page.read_text()
            self.assertIn(guide['lessons'][0]['first_experiment'], text)
            for col in guide['columns']:
                self.assertIn(col['source']['reviewed'], text)
                self.assertIn(col['task'], text)
                for cell in col['cells']:
                    self.assertEqual(bool(cell['behavior']), bool(cell['sections']))
                    if cell.get('permalink'):
                        self.assertIn(cell['permalink'], text)
            for url in re.findall(r'\]\((\.\.[^)]+)\)', text):
                name, _, fragment = url.partition('#')
                target = (page.parent / name).resolve()
                self.assertTrue(target.is_file() and target.is_relative_to(self.root), url)
                if fragment:
                    names = re.findall(r'^#+ (.+)$', target.read_text(), re.M)
                    anchors = [re.sub(r'[^\w -]', '', n.lower()).replace(' ', '-') for n in names]
                    self.assertIn(fragment, anchors, url)

    def test_topic_regeneration_preserves_editorial_source(self):
        editorial = self.data / 'editorial/local-speech-recognition.json'
        draft = load(editorial)
        draft['summary'] = 'A new editorial sentence.'
        editorial.write_text(encode(draft))
        page = self.data / 'topics/local-speech-recognition.md'
        before = page.read_bytes()
        with self.assertRaisesRegex(ValueError, 'Regenerate'):
            topics(self.root)
        self.assertEqual(page.read_bytes(), before)
        other = self.data / 'topics/agent-memory.md'
        unchanged = other.stat().st_mtime_ns
        topics(self.root, write=True)
        self.assertIn(draft['summary'], page.read_text())
        self.assertIn('120.3 times', page.read_text())
        self.assertIn('Unknown in this review', page.read_text())
        changed = page.stat().st_mtime_ns
        topics(self.root, write=True)
        self.assertEqual(changed, page.stat().st_mtime_ns)
        self.assertEqual(unchanged, other.stat().st_mtime_ns)
        self.assertEqual(editorial.read_text(), encode(draft))

    def test_conflicts_must_reference_compared_claims(self):
        path = self.data / 'editorial/local-speech-recognition.json'
        draft = load(path)
        for conflicts in [['tinyasr/not-a-claim'], ['worktrunk/local-integration'], 'unknown', None]:
            path.write_text(encode(draft | {'conflicts': conflicts}))
            with self.assertRaisesRegex(ValueError, 'conflict'):
                topics(self.root)

    def test_reject_bad_topic_references_before_writing(self):
        path = self.data / 'editorial/local-speech-recognition.json'
        draft = load(path)
        draft['rows']['Delivery']['handy'] = 'no-such-claim'
        path.write_text(encode(draft))
        with self.assertRaisesRegex(ValueError, 'invalid capability'):
            topics(self.root, write=True)
        draft['rows']['Delivery']['handy'] = 'shortcut-dictation'
        draft['options']['tinyasr']['sources']['network'] = ['Missing heading']
        path.write_text(encode(draft))
        with self.assertRaisesRegex(ValueError, 'invalid evidence'):
            topics(self.root, write=True)
        path.unlink()
        with self.assertRaisesRegex(ValueError, 'missing editorial'):
            topics(self.root)

    def test_refuse_unmanaged_or_linked_guide(self):
        path = self.data / 'topics/agent-memory.md'
        path.write_text('Private draft')
        with self.assertRaisesRegex(ValueError, 'unmanaged guide'):
            topics(self.root, write=True)
        self.assertEqual(path.read_text(), 'Private draft')
        path.unlink()
        path.symlink_to(self.project)
        with self.assertRaisesRegex(ValueError, 'linked topic'):
            topics(self.root, write=True)

    def test_twice_is_byte_identical(self):
        for path in (self.data / 'projects').glob('*.json'):
            before = path.read_bytes()
            for _ in range(2):
                extract(self.root, path.stem, write=True)
                self.assertEqual(path.read_bytes(), before, path.name)

    def test_new_draft_and_unknown_revision(self):
        review = self.root / 'reviews/new.md'
        review.write_text('# New\n**Repo:** https://github.com/User/Repo.git\n'
                          '**Reviewed:** 2026-12-01\n## References\n' + 'a'*40)
        draft = extract(self.root, 'new')
        self.assertFalse((self.data / 'projects/new.json').exists())
        self.assertIsNone(draft['source']['revision'])
        self.assertIsNone(draft['source']['license'])
        self.assertEqual(draft['source']['owner'], 'User')
        self.assertEqual(extract(self.root, 'new', write=True), draft)
        with self.assertRaisesRegex(ValueError, 'unknown topic'):
            read_collection(self.root)

    def test_stale_source_cannot_be_blessed_by_extraction(self):
        before = self.project.read_bytes()
        with (self.root / 'reviews/tinyasr.md').open('a') as f:
            f.write('\nRevised conclusion.\n')
        with self.assertRaisesRegex(ValueError, 'changed source'):
            extract(self.root, 'tinyasr', write=True)
        self.assertEqual(self.project.read_bytes(), before)
        with self.assertRaises(ValueError) as error:
            knowledge(self.root, 'asr')
        for fragment in ('source changed', 'revise-drafts', 'commit-dictation-once'):
            self.assertIn(fragment, str(error.exception))
        # Even once a project has been reviewed, synthesis still needs attention.
        self.project.write_text(encode(extract(self.root, 'tinyasr')))
        with self.assertRaisesRegex(ValueError, 'recheck synthesis'):
            read_collection(self.root)

    def test_changed_claim_invalidates_synthesis(self):
        project = load(self.project)
        project['capabilities'][0]['conditions'] = 'New condition'
        self.project.write_text(encode(project))
        with self.assertRaisesRegex(ValueError, 'commit-dictation-once: recheck synthesis'):
            read_collection(self.root)

    def test_invalid_claims(self):
        original = load(self.project)
        for key, value, message in [
            ('sections', [], 'nonempty'), ('sections', ['Fiction'], 'missing or ambiguous'),
            ('permalink', 'https://github.com/dkaraush/tinyasr/blob/main/file', 'permalink'),
            ('verification', 'seems-fine', 'unknown verification'),
            ('verification', 'observed-test', 'missing test observation'),
            ('id', original['capabilities'][1]['id'], 'duplicate claim'),
            ('limitation', ' ', 'missing limitation'),
        ]:
            with self.subTest(key=key, value=value):
                project = load(self.project)
                project['capabilities'][0] = original['capabilities'][0] | {key: value}
                self.project.write_text(encode(project))
                with self.assertRaisesRegex(ValueError, message):
                    read_collection(self.root)

    def test_relationships(self):
        for kind, target in [('alternative','tinyasr'), ('depends-on','missing'), ('fiction','handy'),
                             ('pattern','patterns/missing.md'), ('pattern','patterns/../reviews/handy.md')]:
            with self.subTest(kind=kind, target=target):
                project = load(self.project)
                project['relationships'] = [{'type':kind, 'target':target, 'reason':'Test'}]
                self.project.write_text(encode(project))
                with self.assertRaisesRegex(ValueError, 'invalid'):
                    read_collection(self.root)

    def test_lesson_must_synthesize(self):
        lesson = load(self.lesson)
        for refs in [['tinyasr/revise-drafts'], ['tinyasr/absent'], ['worktrunk/local-integration']]:
            self.lesson.write_text(encode(lesson | {'evidence': refs}))
            with self.assertRaisesRegex(ValueError, 'two projects|stale claim|mismatched topic'):
                read_collection(self.root)

    def test_ambiguous_alias_and_duplicate_keys(self):
        path = self.data / 'taxonomy.json'
        vocab = load(path)
        vocab['topics']['agent-memory'].append('ASR')
        path.write_text(encode(vocab))
        with self.assertRaisesRegex(ValueError, 'ambiguous topic alias'):
            read_collection(self.root)
        path.write_text('{"version": 1, "version": 2}')
        with self.assertRaisesRegex(ValueError, 'duplicate JSON key'):
            read_collection(self.root)

    def test_inventory_separates_candidates_and_ambiguous_headers(self):
        review = self.root / 'reviews/new.md'
        header = ('# New\n**Repo:** https://github.com/User/New\n**License:** MIT\n'
                  '**Reviewed:** 2026-12-01\n**Revision:** ' + 'a' * 40)
        review.write_text(header)
        (self.root / 'reviews/other.md').write_text(header + ' prior release ' + 'b' * 40)
        result = inventory(self.root)
        self.assertEqual(result['candidates'], ['new'])
        self.assertIn('tinyasr', result['records'])
        self.assertEqual(result['skipped']['other'], 'ambiguous revision')
        self.assertFalse((self.data / 'projects/new.json').exists())

    def test_static_inspection_is_not_an_experiment(self):
        project = load(self.project)
        project['capabilities'][0].update(verification='observed-test', observation='Static public text')
        self.project.write_text(encode(project))
        with self.assertRaisesRegex(ValueError, 'static inspection'):
            read_collection(self.root)

    def test_unsafe_paths(self):
        with self.assertRaisesRegex(ValueError, 'invalid project slug'):
            extract(self.root, '../reviews/handy', write=True)
        self.project.unlink()
        self.project.symlink_to(self.lesson)
        with self.assertRaisesRegex(ValueError, 'linked project path'):
            extract(self.root, 'tinyasr', write=True)


if __name__ == '__main__':
    unittest.main()
