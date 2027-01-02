"""Offline triage and explicitly requested public revision comparisons. Never edit evidence."""
from itertools import combinations
import re
from urllib.parse import unquote, urlsplit

import evaluate_search
import knowledge
from library_agent import compare_revision
from topics import topics


def local_links(root, path):
    """Check local inline Markdown destinations. Do not fetch URLs from documents."""
    if not path.is_file() or path.is_symlink():
        return []
    text = re.sub(r'^```.*?^```[^\n]*', '', path.read_text(), flags=re.M | re.S)
    text = re.sub(r'`[^`\n]*`', '', text)
    missing = []
    for link in re.findall(r'\]\(<?([^\s)>]+)>?(?: "[^"]*")?\)', text):
        parsed = urlsplit(link)
        if parsed.scheme or parsed.netloc or not parsed.path or parsed.path.startswith('/'):
            continue
        target = (path.parent / unquote(parsed.path)).resolve()
        if not target.is_relative_to(root) or not target.exists():
            missing.append(link)
    return sorted(set(missing))


def metadata(root, slug):
    try:
        return knowledge.source(root, slug)[0]
    except ValueError:
        return None  # Legacy, ambiguous and non-repository sources need manual inspection.


def dependencies(root, slug):
    """Trace only the lessons and comparisons that consume this project's evidence."""
    consumers = {}
    for folder in ('lessons', 'editorial'):
        for path in (root/'knowledge'/folder).glob('*.json'):
            try:
                data = knowledge.load(path)
                if folder == 'lessons':
                    refs = [ref for ref in data['evidence'] if ref.startswith(slug + '/')]
                    if refs:
                        consumers[str(path.relative_to(root))] = refs
                elif slug in data['options']:
                    consumers[str(path.relative_to(root))] = [slug + '/' + row[slug] for row in data['rows'].values()]
            except (AttributeError, KeyError, TypeError, ValueError):
                continue  # The independent schema check reports malformed records.
    return consumers


def claim_locations(path, record):
    """Re-locate cited evidence in the changed review. Empty or multiple hits need inspection."""
    headings = {}
    if path.is_file():
        for number, line in enumerate(path.read_text().splitlines(), 1):
            heading = re.fullmatch(r'#{2,6} +(.+?) *', line)
            if heading:
                headings.setdefault(heading[1], []).append(number)
    return {record['slug'] + '/' + claim['id']: {
                'sections': {s: headings.get(s, []) for s in claim['sections']},
                'previousFinding': claim['behavior']}
            for claim in record['capabilities']}


def review(root, item, meta):
    slug = item['slug']
    path = root/'reviews'/f'{slug}.md'
    issues = [i for i in item['issues'] if i.startswith('missing-')]
    result = {'issues': issues, 'brokenLinks': local_links(root, path)}
    project = root/'knowledge/projects'/f'{slug}.json'
    if project.exists():
        record = knowledge.load(project)
        knowledge.require(isinstance(record, dict), 'Malformed project record.')
        current = record.get('source')
        if not meta or current != meta:
            issues.append('recheck-evidence')
            result['preview'] = meta
            result['claims'] = claim_locations(path, record)
            result['affected'] = dependencies(root, slug)
            result['next'] = 'Recheck the source, cited claims and dependent comparisons before accepting new fingerprints.'
    elif meta and meta['revision'] and meta['license']:
        result['candidate'] = meta
        result['proposal'] = 'Assess fit for extraction. Verify the review before drafting capabilities.'
    else:
        result['unknown'] = 'No complete, unambiguous repository header.'
    if issues or result['brokenLinks']:
        result.setdefault('next', 'Inspect the missing counterparts and local links. Verify any index exemptions.')
    return result


def integrity(root):
    guides = topics(root)
    referenced = {c['slug'] for g in guides for c in g['columns']}
    recorded = {p.stem for p in (root/'knowledge/projects').glob('*.json')}
    orphaned = sorted(recorded - referenced)
    result = {'topics': len(guides), 'uncompared': orphaned}
    if orphaned:
        result['next'] = 'Inspect projects without a comparison and confirm their intended coverage.'
    return result


def links(root, files):
    broken = {}
    for path in files:
        targets = local_links(root, path)
        if targets:
            broken[str(path.relative_to(root))] = targets
    result = {'files': len(files), 'brokenLinks': broken}
    if broken:
        result['next'] = 'Inspect missing local destinations and distinguish examples from real links.'
    return result


def upstream(root, slug, meta):
    comparison = compare_revision(meta['repository'].removeprefix('https://github.com/'), meta['revision'])
    if comparison['activity'] != 'identical' or comparison['commitsAhead']:
        comparison['affected'] = dependencies(root, slug)
        comparison['next'] = 'Inspect the public diff and releases for material changes before updating the review.'
    return comparison


def synthesis(root):
    """Propose questions from comparable rows without asserting a new lesson."""
    guides = topics(root)
    duplicates, proposals = [], []
    lessons = [lesson for guide in guides for lesson in guide['lessons']]
    for a, b in combinations(lessons, 2):
        if (re.findall(r'\w+', a['decision'].casefold()) == re.findall(r'\w+', b['decision'].casefold())
                or set(a['evidence']) == set(b['evidence'])):
            duplicates.append([a['id'], b['id']])
    for guide in guides:
        for left, right in combinations(guide['columns'], 2):
            for a, b in zip(left['cells'], right['cells']):
                if 'id' not in a:
                    continue
                refs = [left['slug'] + '/' + a['id'], right['slug'] + '/' + b['id']]
                if any(set(refs) <= set(lesson['evidence']) for lesson in guide['lessons']):
                    continue
                proposals.append({'topic': guide['id'], 'dimension': a['label'], 'claims': refs,
                                  'limits': [a['limitation'], b['limitation']]})
    result = {'possibleDuplicates': duplicates, 'proposals': proposals}
    if proposals or duplicates:
        result['next'] = 'Compare the cited limits. Look for a shared decision and a counterexample before proposing a lesson.'
    return result


def candidates(root):
    """Match complete headers to existing topics without creating public drafts."""
    vocab, _ = knowledge.taxonomy(root)
    patterns = {}
    for topic, aliases in vocab['topics'].items():
        phrases = [topic.replace('-', ' '), *aliases]
        patterns[topic] = re.compile(r'\b(?:' + '|'.join(map(re.escape, phrases)) + r')\b', re.I)
    inventory = knowledge.inventory(root)
    hits = []
    for slug in inventory['candidates']:
        text = (root/'reviews'/f'{slug}.md').read_text()
        summary = re.findall(r'^(?:# |\*\*(?:What it is|Stack):).+$', text, re.I | re.M)
        for topic, pattern in patterns.items():
            match = pattern.search(' '.join(summary))
            if match:
                hits.append({'slug': slug, 'topic': topic, 'matched': match[0]})
    result = {'headers': inventory['counts'], 'possibleAdditions': hits}
    if hits:
        result['next'] = 'Read the full reviews. Check the matched use case before extracting any claims.'
    return result


def coverage(root):
    guides = topics(root)
    result = {}
    for guide in guides:
        columns = guide['columns']
        result[guide['id']] = {
            'latestReview': max(c['source']['reviewed'] for c in columns),
            'projects': len(columns), 'questions': guide['questions'],
            'unverified': [c['slug'] + '/' + cell['id'] for c in columns for cell in c['cells']
                           if cell.get('verification') == 'author-claim'],
            'conflicts': [c['claim'] for c in guide['conflicts']],
            'unknowns': {c['slug']: [cell['label'] for cell in c['cells'] if not cell['behavior']] for c in columns},
        }
    return {'byOldestReview': sorted(result, key=lambda key: result[key]['latestReview']), 'topics': result,
            'next': 'Prioritize neglected topics and check author claims, conflicts and missing evidence.'}


def search(root):
    report = evaluate_search.evaluate(root)
    if report['top10'] < report['expected']:
        report['next'] = 'Inspect missing or low-ranked sources and reproduce the queries before changing ranking.'
    return report


def guide(row, sample):
    return {'issues': row['issues'], 'reasons': row['reasons'], 'priorPassSample': sample,
            'next': 'Check the standalone and sanitized reader. Record the human assessment with guide_audit.py.'}
