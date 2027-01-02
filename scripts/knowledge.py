"""Extract review headers, validate curated claims and follow their evidence offline."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
VERSION = 1
EXTRACTOR = 1
CONSTRAINTS = ('platforms', 'interfaces', 'hardware', 'dependencies', 'hosting', 'network', 'cost')
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
REPO = re.compile(r'https://github\.com/([\w.-]+)/[\w.-]+')
SHA = re.compile(r'\b[0-9a-f]{40}\b', re.I)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f'duplicate JSON key {key}')
        result[key] = value
    return result


def load(path):
    require(not path.is_symlink() and path.is_file(), f'missing or linked file {path.name}')
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique_keys)


def encode(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + '\n'


def fingerprint(data):
    return hashlib.sha256(data).hexdigest()


def source(root, slug):
    """Parse declared metadata only. Do not borrow a hash from an arbitrary link."""
    require(SLUG.fullmatch(slug), f'invalid project slug {slug}')
    relative = f'reviews/{slug}.md'
    path = root / relative
    require(path.resolve() == path and path.is_file(), f'missing review {relative}')
    raw = path.read_bytes()
    text = raw.decode('utf-8')
    header = re.split(r'^## |^---\s*$', text, maxsplit=1, flags=re.M)[0]
    header = re.sub(r'\s*·\s*\*\*Revision:', '\n**Revision:', header)

    def field(labels):
        match = re.search(r'^(?:- )?(?:\*\*)?(?:' + labels + r'):(?:\*\*)?[ \t]*(.+)$',
                          header, re.M | re.I)
        return re.sub(r'<br\s*/?>$', '', match[1].strip()).strip() if match else ''

    url = re.search(r'https?://[^\s)<>*]+', field('Repo|Repository|Source'))
    repo = url[0].removesuffix('/').removesuffix('.git') if url else ''
    owner = REPO.fullmatch(repo)
    require(owner, f'{slug}: expected a declared GitHub repository URL')
    reviewed = field('Reviewed')[:10]
    require(re.fullmatch(r'\d{4}-\d{2}-\d{2}', reviewed), f'{slug}: missing review date')
    dt.date.fromisoformat(reviewed)
    hashes = set(SHA.findall(field('Revision|Commit reviewed|Commit|SHA')))
    require(len(hashes) <= 1, f'{slug}: ambiguous revision')
    commit = next(iter(hashes), None)
    if not commit:
        # Older reviews put the dated revision in Update Notes.
        note = re.search(r'^## Update Notes\s+Checked on ' + reviewed + r' against `([a-f0-9]{40})`', text, re.M)
        if note:
            commit = note[1]
    license_text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', field('License'))
    metadata = {
        'review': relative, 'review_sha256': fingerprint(raw), 'extractor': EXTRACTOR,
        'repository': repo, 'owner': owner[1], 'author': field('Author') or None,
        'license': license_text or None, 'reviewed': reviewed, 'revision': commit,
        'verification_note': field('Verification') or None,
    }
    return metadata, text


def trial_template(slug, revision):
    """Public blank form shared by the topic reader and the private notebook."""
    require(revision, 'A project trial needs an exact reviewed commit.')
    return dict(project=slug, revision=revision, tested=dt.date.today().isoformat(),
                environment=dict(system='unknown', architecture='unknown', network='unknown'),
                stages=dict(sourceReview='unknown', installation='unknown', basicFunction='unknown', useCase='unknown'),
                measurements={}, claim=None, finding=None, decision='undecided', recheck=None,
                procedure='', expected='', limitations='', environmentNotes='', failure='', reason='')


def inventory(root):
    """Triage public headers without creating drafts or certifying any claims."""
    records, candidates, skipped = [], [], {}
    for path in sorted((root / 'reviews').glob('*.md')):
        slug = path.stem
        try:
            meta, _ = source(root, slug)
            missing = [field for field in ('license', 'revision') if not meta[field]]
            if missing:
                skipped[slug] = 'missing ' + ' and '.join(missing)
            elif (root / 'knowledge/projects' / (slug + '.json')).is_file():
                records.append(slug)
            else:
                candidates.append(slug)
        except ValueError as error:
            skipped[slug] = str(error).removeprefix(slug + ': ')
    return {'counts': {'records': len(records), 'candidates': len(candidates), 'skipped': len(skipped)},
            'records': records, 'candidates': candidates, 'skipped': skipped}


def extract(root, slug, write=False):
    metadata, _ = source(root, slug)
    path = root / 'knowledge/projects' / (slug + '.json')
    require(path.resolve() == path, f'{slug}: linked project path')
    if path.exists():
        record = load(path)
        require(isinstance(record, dict) and record.get('slug') == slug, f'{slug}: identity mismatch')
        if write:
            require(record.get('source') == metadata,
                    f'{slug}: changed source. Recheck claims and compare the read-only preview before editing.')
        record['source'] = metadata
    else:
        record = {'version': VERSION, 'slug': slug, 'source': metadata, 'topic': None,
                  'constraints': dict.fromkeys(CONSTRAINTS) | {'sections': []},
                  'capabilities': [], 'relationships': []}
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        output = encode(record)
        if not path.exists() or path.read_bytes() != output.encode():
            path.write_text(output, encoding='utf-8', newline='\n')
    return record


def keys(obj, names, where):
    require(isinstance(obj, dict), f'{where}: expected object')
    diff = set(names) ^ obj.keys()
    require(not diff, f'{where}: missing or unexpected fields {sorted(diff)}')


def words(value):
    return isinstance(value, str) and bool(value.strip())


def strings(values, where):
    require(isinstance(values, list) and values and all(map(words, values)), f'{where}: expected nonempty strings')
    require(len(values) == len(set(values)), f'{where}: duplicate references')


def taxonomy(root):
    data = load(root / 'knowledge/taxonomy.json')
    keys(data, ('version', 'topics', 'verification', 'relationships'), 'taxonomy')
    require(type(data['version']) is int and data['version'] == VERSION, 'unsupported taxonomy version')
    keys(data['verification'], ('source-inspection', 'author-claim', 'inference', 'observed-test'), 'verification')
    keys(data['relationships'], ('contrasts-with', 'alternative', 'depends-on', 'pattern'), 'relationships')
    require(all(map(words, [*data['verification'].values(), *data['relationships'].values()])), 'missing definitions')
    aliases = {}
    require(isinstance(data['topics'], dict) and data['topics'], 'missing topics')
    for name, labels in data['topics'].items():
        require(SLUG.fullmatch(name), f'invalid topic {name}')
        strings(labels, name)
        for label in [name, *labels]:
            normalized = label.strip().casefold()
            require(normalized not in aliases, f'ambiguous topic alias {label}')
            aliases[normalized] = name
    return data, aliases


def check_sections(sections, headings, where):
    strings(sections, where)
    for section in sections:
        require(headings.count(section) == 1, f'{where}: missing or ambiguous evidence section {section}')


def check_project(root, project, slug, vocab):
    keys(project, ('version', 'slug', 'topic', 'source', 'constraints', 'capabilities', 'relationships'), slug)
    require(type(project['version']) is int and project['version'] == VERSION and project['slug'] == slug, f'{slug}: version or slug mismatch')
    require(words(project['topic']) and project['topic'] in vocab['topics'], f'{slug}: unknown topic')
    claims = project['capabilities']
    require(isinstance(claims, list) and claims, f'{slug}: missing capabilities')
    meta, text = source(root, slug)
    if project['source'] != meta:
        affected = [c.get('id') for c in claims if isinstance(c, dict)]
        raise ValueError(f'{slug}: source changed or metadata differs from {meta["review"]}. Recheck {affected}')
    require(meta['license'] and meta['revision'], f'{slug}: publication needs license and exact revision')
    headings = re.findall(r'^#{2,6} +(.+?) *$', text, re.M)
    constraints = project['constraints']
    keys(constraints, (*CONSTRAINTS, 'sections'), slug + ' constraints')
    for name in CONSTRAINTS:
        require(constraints[name] is None or words(constraints[name]), f'{slug}: invalid {name}')
    check_sections(constraints['sections'], headings, slug + ' constraints')
    check_capabilities(slug, claims, vocab, meta, text, headings)


def check_capabilities(slug, claims, vocab, meta, text, headings):
    ids = set()
    for claim in claims:
        fields = ['id', 'problem', 'behavior', 'conditions', 'limitation', 'verification', 'sections', 'permalink']
        if isinstance(claim, dict) and claim.get('verification') == 'observed-test':
            fields.append('observation')
            observation = claim.get('observation')
            require(words(observation) and observation in text, f'{slug}: missing test observation in review')
            note = meta['verification_note'] or ''
            require(not re.match(r'static\b', note, re.I), f'{slug}: review declares static inspection')
        keys(claim, fields, slug + ' capability')
        key = claim['id']
        require(words(key) and SLUG.fullmatch(key) and key not in ids, f'{slug}: invalid or duplicate claim {key}')
        ids.add(key)
        where = f'{slug}/{key}'
        for name in ('problem', 'behavior', 'conditions', 'limitation'):
            require(words(claim[name]), f'{where}: missing {name}')
        method = claim['verification']
        require(words(method) and method in vocab['verification'], f'{where}: unknown verification')
        check_sections(claim['sections'], headings, where)
        url = claim['permalink']
        if url is not None:
            prefix = meta['repository'] + '/blob/' + meta['revision'] + '/'
            require(words(url) and url.startswith(prefix) and url in re.findall(r'https?://[^\s)<>]+', text),
                    f'{where}: unverified permalink')


def check_relationships(root, slug, links, projects, vocab):
    require(isinstance(links, list), f'{slug}: expected relationships list')
    seen = set()
    for link in links:
        keys(link, ('type', 'target', 'reason'), slug + ' relationship')
        kind, target = link['type'], link['target']
        require(words(kind) and kind in vocab['relationships'] and words(target) and words(link['reason']),
                f'{slug}: invalid relationship')
        require((kind, target) not in seen, f'{slug}: duplicate relationship {target}')
        seen.add((kind, target))
        if kind == 'pattern':
            path = root / target
            require(re.fullmatch(r'patterns/(?:[\w-]+/)*[\w-]+\.md', target)
                    and path.is_file() and path.resolve().is_relative_to((root / 'patterns').resolve()),
                    f'{slug}: invalid pattern {target}')
        else:
            require(target != slug and target in projects, f'{slug}: invalid project relationship {target}')


def basis(evidence, projects, claims):
    # An unchanged claim ID can still refer to a different finding after a refresh.
    records = [[projects[ref.split('/')[0]]['source']['review_sha256'], claims[ref]] for ref in evidence]
    return fingerprint(json.dumps(records, sort_keys=True, ensure_ascii=False).encode())


def read_collection(root):
    vocab, aliases = taxonomy(root)
    projects, claims, lessons = {}, {}, {}
    errors = []
    for path in sorted((root / 'knowledge/projects').glob('*.json')):
        slug = path.stem
        try:
            project = load(path)
            check_project(root, project, slug, vocab)
            for claim in project['capabilities']:
                claims[slug + '/' + claim['id']] = claim
            projects[slug] = project
        except (OSError, ValueError) as error:
            errors.append(f'{path.name}: {error}')
    for slug, project in projects.items():
        try:
            check_relationships(root, slug, project['relationships'], projects, vocab)
        except ValueError as error:
            errors.append(str(error))
    for path in sorted((root / 'knowledge/lessons').glob('*.json')):
        key = path.stem
        try:
            lesson = load(path)
            fields = ('title', 'decision', 'rationale', 'applies_when', 'counterexample', 'failure_mode', 'first_experiment')
            keys(lesson, ('version', 'id', 'topic', 'verification', 'evidence', 'basis_sha256', *fields), key)
            require(type(lesson['version']) is int and lesson['version'] == VERSION and lesson['id'] == key and SLUG.fullmatch(key)
                    and key not in projects, f'{key}: invalid or duplicate lesson identity')
            require(lesson['verification'] == 'inference' and all(words(lesson[f]) for f in fields),
                    f'{key}: incomplete editorial inference')
            strings(lesson['evidence'], key)
            sources = set()
            for ref in lesson['evidence']:
                require(ref in claims, f'{key}: missing or stale claim {ref}')
                slug = ref.split('/')[0]
                require(projects[slug]['topic'] == lesson['topic'], f'{key}: mismatched topic for {ref}')
                sources.add(slug)
            require(len(sources) >= 2, f'{key}: cite at least two projects')
            digest = basis(lesson['evidence'], projects, claims)
            require(lesson['basis_sha256'] == digest, f'{key}: recheck synthesis before accepting basis_sha256 {digest}')
            lessons[key] = lesson
        except (OSError, ValueError) as error:
            errors.append(f'{path.name}: {error}')
    require(not errors, '\n'.join(errors))
    require(projects and lessons, 'empty knowledge collection')
    return projects, lessons, aliases


def knowledge(root, query):
    projects, lessons, aliases = read_collection(root)
    topic = aliases.get(query.strip().casefold())
    require(not query.strip() or topic, 'Unknown topic. Choose ' + ', '.join(sorted(set(aliases.values()))))
    return {'action': 'knowledge', 'topics': sorted(set(aliases.values())),
            'projects': [p for p in projects.values() if not topic or p['topic'] == topic],
            'lessons': [l for l in lessons.values() if not topic or l['topic'] == topic]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    draft = sub.add_parser('extract', help='Preview one project, preserving editorial fields')
    draft.add_argument('slug')
    draft.add_argument('--write', action='store_true', help='Save draft only if existing evidence is current')
    sub.add_parser('inventory', help='List recorded, candidate and skipped review headers without writing')
    sub.add_parser('validate', help='Check all records, relationships and dependent lessons')
    guides = sub.add_parser('topics', help='Check generated topic guides against current evidence')
    guides.add_argument('--write', action='store_true', help='Regenerate Markdown from editorial files and validated records')
    args = parser.parse_args()
    try:
        if args.action == 'extract':
            result = extract(ROOT, args.slug, args.write)
        elif args.action == 'inventory':
            result = inventory(ROOT)
        else:
            from topics import topics
            collection = read_collection(ROOT)
            projects, lessons, _ = collection
            guides = topics(ROOT, collection, write=args.action == 'topics' and args.write)
            result = {'topics': len(guides), 'projects': len(projects), 'lessons': len(lessons),
                      'capabilities': sum(len(p['capabilities']) for p in projects.values())}
        print(encode(result), end='')
    except (ValueError, OSError) as error:
        parser.exit(1, encode({'error': str(error)}))


if __name__ == '__main__':
    main()
