"""Build portable topic guides and a shared, read-only web comparison model."""
import re
from knowledge import CONSTRAINTS, check_sections, keys, load, read_collection, require, strings, words


def build_topics(root, collection):
    projects, lessons, aliases = collection
    guides = []
    for path in sorted((root / 'knowledge/editorial').glob('*.json')):
        topic = path.stem
        require(topic in aliases.values() and path.resolve() == path, f'unrecognized topic {topic}')
        draft = load(path)
        conflicts = draft.pop('conflicts', []) if isinstance(draft, dict) else []
        keys(draft, ('title', 'question', 'summary', 'options', 'rows', 'questions'), topic)
        require(all(words(draft[k]) for k in ('title', 'question', 'summary')), f'{topic}: incomplete summary')
        strings(draft['questions'], topic)
        options, rows = draft['options'], draft['rows']
        require(isinstance(options, dict) and len(options) >= 2, f'{topic}: expected alternatives')
        require(isinstance(rows, dict) and rows, f'{topic}: missing comparison')
        for label, refs in rows.items():
            require(words(label), f'{topic}: empty row label')
            keys(refs, options, label)
        columns, patterns = [], {}
        for slug, option in options.items():
            project = projects.get(slug)
            require(project and project['topic'] == topic, f'{topic}: invalid project {slug}')
            keys(option, ('name', 'task', 'reason', 'sources'), slug)
            require(all(words(option[k]) for k in ('name', 'task', 'reason')), f'{slug}: incomplete choice')
            source = project['source']
            headings = re.findall(r'^#{2,6} +(.+?) *$', (root / source['review']).read_text(encoding='utf-8'), re.M)
            claims = {c['id']: c for c in project['capabilities']}
            cells = []
            for label, refs in rows.items():
                ref = refs[slug]
                require(words(ref) and ref in claims, f'{label}: invalid capability {slug}/{ref}')
                cells.append({'label': label, **claims[ref]})
            constraints = project['constraints']
            keys(option['sources'], [k for k in CONSTRAINTS if constraints[k]], slug + ' citations')
            for field in CONSTRAINTS:
                citations = option['sources'].get(field, [])
                if constraints[field]:
                    check_sections(citations, [*headings, 'Review header'], f'{slug}: invalid evidence for {field}')
                cells.append({'label': field.capitalize(), 'behavior': constraints[field], 'sections': citations})
            columns.append({'slug': slug, 'name': option['name'], 'task': option['task'],
                            'reason': option['reason'], 'source': source, 'cells': cells})
            for link in project['relationships']:
                if link['type'] == 'pattern':
                    patterns[link['target']] = link['reason']
        related = [lesson for lesson in lessons.values() if lesson['topic'] == topic]
        require(related, f'{topic}: missing lesson')
        cited = {col['slug'] + '/' + c['id'] for col in columns for c in col['cells'] if 'id' in c}
        for lesson in related:
            require(set(lesson['evidence']) <= cited, f'{topic}: missing comparison for {lesson["id"]}')
        require(isinstance(conflicts, list), f'{topic}: invalid conflicts')
        if conflicts:
            strings(conflicts, topic)
        require(set(conflicts) <= cited, f'{topic}: missing comparison for conflict')
        disputed = [{'review': col['source']['review'], 'claim': col['slug'] + '/' + cell['id'],
                     'finding': cell['behavior'], 'limit': cell['limitation'], 'sections': cell['sections'],
                     'verification': cell['verification']}
                    for col in columns for cell in col['cells']
                    if 'id' in cell and col['slug'] + '/' + cell['id'] in conflicts]
        guides.append({k: draft[k] for k in ('title', 'question', 'summary', 'questions')} |
                      {'id': topic, 'conflicts': disputed, 'columns': columns, 'patterns': patterns, 'lessons': related,
                       'aliases': [name for name, target in aliases.items() if target == topic]})
    require(guides, 'missing editorial sources')
    missing = {lesson['topic'] for lesson in lessons.values()} - {guide['id'] for guide in guides}
    require(not missing, f'missing editorial sources for {sorted(missing)}')
    return guides


def md(value):
    return re.sub(r'([\\|\[\]*_`])', r'\\\1', value.replace('\n', ' ')).replace('<', '&lt;')


def render_topic(guide):
    topic = guide['id']
    cols = guide['columns']
    lines = [f'<!-- Generated from ../editorial/{topic}.json with scripts/knowledge.py topics --write -->',
             '# ' + md(guide['title']), '', '## ' + md(guide['question']), '', md(guide['summary']), '']
    for col in cols:
        meta = col['source']
        lines += [f"**{md(col['task'])}** → [{md(col['name'])}](../../{meta['review']}) "
                  f"({meta['reviewed']}). {md(col['reason'])}", '']
    lines += ['## Comparison and evidence', '',
              'Dates refer to the reviewed revisions. Unknown means the review did not establish an answer.',
              '', '| Decision | ' + ' | '.join(f"[{md(c['name'])}](../../{c['source']['review']})" for c in cols) + ' |',
              '|---|' + '---|' * len(cols)]
    for row in zip(*(c['cells'] for c in cols)):
        if not any(cell['behavior'] for cell in row):
            continue
        values = []
        for col, cell in zip(cols, row):
            if not cell['behavior']:
                values.append('Unknown in this review')
                continue
            value = md(cell['behavior'])
            if 'id' in cell:
                value += ' ' + md(cell['conditions']) + ' **Limit** ' + md(cell['limitation'])
                value += ' (' + cell['verification'].replace('-', ' ') + ')'
            path = '../../' + col['source']['review']
            for i, heading in enumerate(cell['sections'], 1):
                anchor = '' if heading == 'Review header' else '#' + re.sub(r'[^\w -]', '', heading.lower()).replace(' ', '-')
                value += f' [§{i}]({path}{anchor})'
            if cell.get('permalink'):
                value += f" [Original]({cell['permalink']})"
            values.append(value)
        lines.append('| **' + md(row[0]['label']) + '** | ' + ' | '.join(values) + ' |')
    for lesson in guide['lessons']:
        lines += ['', '## ' + md(lesson['title']), '', md(lesson['decision']), '', md(lesson['rationale']), '',
                  '**Where it applies** ' + md(lesson['applies_when']), '', '**Failure** ' + md(lesson['failure_mode']),
                  '', '**Exception** ' + md(lesson['counterexample']), '',
                  '**Proposed experiment** ' + md(lesson['first_experiment']), '',
                  f"[Lesson and supporting claims](../lessons/{lesson['id']}.json)"]
    for path, reason in guide['patterns'].items():
        lines += ['', f'[Implementation pattern](../../{path}) · {md(reason)}']
    lines += ['', '## Open questions', '', *['- ' + md(q) for q in guide['questions']], '', '## Reviewed sources']
    for col in cols:
        source = col['source']
        lines += ['', f"- [{md(col['name'])}](../projects/{col['slug']}.json) · {source['reviewed']} · "
                  f"[{md(source['owner'])} @ {source['revision'][:10]}]({source['repository']}/tree/{source['revision']})"
                  f" · {md(source['author'] or source['owner'])} · {md(source['license'])}"]
    return '\n'.join(lines) + '\n'


def topics(root, collection=None, write=False):
    guides = build_topics(root, collection or read_collection(root))
    directory = root / 'knowledge/topics'
    require(directory.resolve() == directory, 'linked topics directory')
    orphaned = {path.stem for path in directory.glob('*.md')} - {guide['id'] for guide in guides}
    require(not orphaned, f'orphan topic guides {sorted(orphaned)}')
    pending = {}
    for guide in guides:
        path = directory / (guide['id'] + '.md')
        require(not path.is_symlink(), f'linked topic {path.name}')
        expected = render_topic(guide).encode()
        if path.exists():
            existing = path.read_bytes()
            if existing == expected:
                continue
            require(existing.startswith(b'<!-- Generated from ../editorial/'), f'unmanaged guide {path.name}')
        pending[path] = expected
    if write:
        directory.mkdir(exist_ok=True)
        for path, content in pending.items():
            path.write_bytes(content)
    else:
        require(not pending, 'Regenerate with knowledge.py topics --write: ' + ', '.join(p.name for p in pending))
    return guides
