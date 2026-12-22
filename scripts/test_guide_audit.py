import datetime
from pathlib import Path
import tempfile
import unittest

from guide_themes import offline_palette
from guide_audit import inventory, report


class GuideAuditTest(unittest.TestCase):
    def test_union_and_scriptless_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'README.md').write_text('| [lost](reviews/lost.md) |')
            docs = root/'reviews'
            docs.mkdir()
            (docs/'notes.md').write_text('Revision: ' + '1'*40)
            (docs/'legacy.html').write_text('<head><style>.step {opacity: 0}</style></head>')
            rows = {row['slug']: row for row in inventory(root)}
            self.assertEqual(set(rows), {'lost','notes','legacy'})
            self.assertIn('missing-guide', rows['lost']['issues'])
            self.assertEqual(rows['notes']['ref'], '1'*40)
            self.assertIn('standalone-requires-js', rows['legacy']['issues'])

    def test_independent_triggers(self):
        item = dict(slug='demo', ref=None, issues=[], source='md', content='page')
        record = dict(date=datetime.date.today().isoformat(), status='pass', model='A', rules='v1')
        history = {'demo': {'guide': dict(record, hash='page')}}

        def reasons(rules='v1', model='A'):
            return report([item], history, rules, model, 90)['results'][0]['reasons']

        self.assertEqual(reasons(), ['source'])
        history['demo']['source'] = dict(record, hash='md')
        self.assertEqual(reasons(), [])
        self.assertEqual(reasons('v2'), ['skill'])
        self.assertEqual(reasons(model='B'), ['quality'])
        item['content'] = 'edited'
        self.assertEqual(reasons(), ['quality'])
        history['demo']['source']['status'] = 'blocked'
        self.assertEqual(report([item], history, 'v1', 'A', 90)['blocked'], 1)
        self.assertEqual(report([item], history, 'v1', 'A', 90, 'quality')['remaining'], 1)

    def test_template_default_visibility(self):
        template = Path(__file__).resolve().parents[1]/'skills/review/references/review-page-template.html'
        html = template.read_text()
        self.assertNotRegex(html, r'\.step\s*\{[^}]*opacity:\s*0')
        self.assertNotIn(' hidden>', html)
        self.assertIn('{{EXPLANATION_HTML}}', html)
        self.assertNotIn('<section', html)
        self.assertIn(offline_palette(), html)
        self.assertIn('field-guide-theme', html)


if __name__ == '__main__':
    unittest.main()
