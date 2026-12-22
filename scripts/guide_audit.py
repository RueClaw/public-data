"""Inventory field guides and maintain private, independent assessment records."""
import argparse
from collections import Counter
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3

from safe_guide import sanitize_guide

ROOT = Path(__file__).resolve().parents[1]
STATE = Path.home() / '.local/state/public-data/guide-audit.sqlite3'
RULES = ('skills/review/references/guide-maintenance.md', 'skills/review/SKILL.md', 'skills/review/references/review-page-template.html',
         'scripts/safe_guide.py', 'scripts/guide_themes.py', 'scripts/guide_audit.py')


def digest(text):
    return sha256(text.encode()).hexdigest()


def inventory(root):
    index = {Path(link).stem for line in (root/'README.md').read_text().splitlines()
             if line.lstrip().startswith('|')
             for link in re.findall(r'\((?:\./)?reviews/([^/)]+\.(?:md|html))\)', line)}
    docs = root/'reviews'
    notes = {p.stem for p in docs.glob('*.md')}
    pages = {p.stem for p in docs.glob('*.html')}
    for slug in sorted(index | notes | pages):
        md = (docs/f'{slug}.md').read_text() if slug in notes else ''
        html = (docs/f'{slug}.html').read_text() if slug in pages else ''
        issues = []
        if slug not in index:
            issues.append('missing-index-row')
        if not md:
            issues.append('missing-markdown')
        if not html:
            issues.append('missing-guide')
        else:
            reader = sanitize_guide(html).decode()
            points = [classes for classes in re.findall(r'<[^>]+ class="([^"]+)"', reader)
                      if 'step' in classes.split()]
            if not 3 <= len(points) <= 5:
                issues.append('inspect-key-points')
            if re.search(r'\.step\s*\{[^}]*opacity:\s*0', html):
                issues.append('standalone-requires-js')
            if not re.search(r'<figure\b|<svg\b', reader):
                issues.append('inspect-visual')
            if not re.search(r':has\([^)]*\[open\]|:target\b|:checked\b', reader):
                issues.append('inspect-interaction')
            if 'field-guide-theme' not in html:
                issues.append('legacy-theme')
            if re.search(r'\{\{[A-Z_0-9]+\}\}', html):
                issues.append('placeholder')
        ref = re.search(r'(?:Revision|Commit|SHA|hash)[^\n]*?\b([0-9a-f]{40,64})\b', md, re.I)
        yield dict(slug=slug, issues=issues, ref=ref[1] if ref else None,
                   source=digest(md), content=digest(md+'\0'+html))


def report(items, history, rules, model, days, focus=None):
    queue = []
    counts = Counter()
    for item in items:
        slug = item['slug']
        old = history.get(slug, {})
        guide = old.get('guide', {})
        source = old.get('source', {})
        reasons = []
        if not source or source['hash'] != item['source'] or source['status'] != 'pass' or (
                date.today()-date.fromisoformat(source['date'])).days >= days:
            reasons.append('source')
        if guide and guide['rules'] != rules:
            reasons.append('skill')
        if not guide or guide['hash'] != item['content'] or guide['status'] != 'pass' or (
                model and model != guide['model']) or (
                date.today()-date.fromisoformat(guide['date'])).days >= days:
            reasons.append('quality')
        if focus and focus not in reasons:
            continue
        relevant = old.values() if not focus else [source if focus == 'source' else guide]
        blocked = any(entry.get('status') == 'blocked' for entry in relevant)
        status = 'blocked' if blocked else 'remaining' if reasons else 'reviewed'
        counts[status] += 1
        queue.append(dict(slug=slug, ref=item['ref'], issues=item['issues'], reasons=reasons,
                          status=status, history=old))
    def priority(row):
        checks = row['history']
        latest = max((v['date'] for v in checks.values()), default='')
        urgent = {'placeholder', 'inspect-key-points', 'standalone-requires-js'}
        return (row['status'] != 'remaining', latest, not urgent.intersection(row['issues']), row['slug'])

    queue.sort(key=priority)
    return dict(total=len(queue), **{k: counts[k] for k in ('reviewed','remaining','blocked')},
                issues=Counter(i for row in queue for i in row['issues']), rules=rules, results=queue)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--slug')
    parser.add_argument('--focus', choices=('source', 'skill', 'quality'))
    parser.add_argument('--record', choices=('source','guide'))
    parser.add_argument('--status', choices=('pass','repair','blocked'))
    parser.add_argument('--note', help='Findings and next action')
    parser.add_argument('--model', help='Model or rubric to assess against')
    parser.add_argument('--days', type=int, default=90)
    parser.add_argument('--limit', type=int, default=20)
    args = parser.parse_args()
    if args.days < 0 or args.limit < 0:
        parser.error('days and limit must be nonnegative')
    items = list(inventory(ROOT))
    if args.slug:
        items = [i for i in items if i['slug'] == args.slug]
        if not items:
            parser.error('unknown slug')
    rules = digest('\0'.join((ROOT/p).read_text() for p in RULES))
    if STATE.resolve().is_relative_to(ROOT):
        parser.error('state must be outside the checkout')
    STATE.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with sqlite3.connect(STATE) as db:
        db.execute('CREATE TABLE IF NOT EXISTS checks (slug TEXT, kind TEXT, record TEXT, PRIMARY KEY(slug,kind))')
        if args.record:
            if not (args.slug and args.status and args.note):
                parser.error('record requires slug, status and note')
            item = items[0]
            key = 'source' if args.record == 'source' else 'content'
            record = dict(date=date.today().isoformat(), status=args.status, note=args.note,
                          model=args.model, rules=rules, hash=item[key], ref=item['ref'])
            db.execute('INSERT OR REPLACE INTO checks VALUES (?,?,?)',
                       (args.slug, args.record, json.dumps(record)))
        history = {}
        for slug, kind, data in db.execute('SELECT * FROM checks'):
            history.setdefault(slug, {})[kind] = json.loads(data)
    result = report(items, history, rules, args.model, args.days, args.focus)
    # Reserve every fifth place for entries without a known visibility defect.
    rows = result['results']
    regular = [row for row in rows if row['status'] == 'remaining' and
               not {'placeholder', 'inspect-key-points', 'standalone-requires-js'}.intersection(row['issues'])]
    selected = []
    seen = set()
    candidates = iter(rows)
    rotation = iter(regular)
    for n in range(min(args.limit, len(rows))):
        row = next((r for r in rotation if r['slug'] not in seen), None) if n % 5 == 4 else None
        if row is None:
            row = next(r for r in candidates if r['slug'] not in seen)
        selected.append(row)
        seen.add(row['slug'])
    result['results'] = selected
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
