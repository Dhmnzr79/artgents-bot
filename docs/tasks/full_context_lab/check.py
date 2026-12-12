"""Offline content invariants and C2 candidate screening. Never executes an action."""
import json
import re
from build import build, corpus, samples, PILOT, FIELDS, dump
from contracts.d2_dialogue_result import PriceOperation


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('duplicate key')
    return dict(pairs)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def allowed(system, joined):
    def block(name):
        return json.loads(system.split('=== ' + name + ' ===\n', 1)[1].splitlines()[0])
    services = {row[0]: {op['option_id'] for op in row[4]} for row in joined['services'] if row[2]}
    topics = {t['topic_id'] for t in block('D2_DIRECTION_PRICES')}
    return services, topics, set(block('BRAND_CATALOG')['brands'])


def screen(raw, catalog):
    """Return parsed candidates only. Runtime policy/offer resolution is deliberately out of scope."""
    services, topics, brands = catalog
    obj = json.loads(raw, object_pairs_hook=unique)
    require(type(obj) is dict and 'text' in obj and set(obj) <= {'text', 'price'}, 'shape')
    text = obj['text']
    require(type(text) is str and not re.search(r'[{}]|D2_META|<NEXT>|~~~|\x60{3}', text, re.I), 'text')
    actions = obj.get('price')
    if actions is None:
        actions = []
    require(type(actions) is list and (text.strip() or actions), 'no usable response')
    ops = []
    for item in actions:
        require(type(item) is dict and set(item) <= {
            'topic', 'service', 'clarify', 'jaw', 'extent', 'count', 'option', 'brand'}, 'action')
        target = set(item) & {'topic', 'service', 'clarify'}
        require(len(target) == 1 and None not in item.values(), 'one target, no null arguments')
        name = target.pop()
        value = item[name]
        require(type(value) is str, 'target id')
        args = {}
        if name == 'clarify':
            require(value == 'term', 'clarification')
            args['clarification'] = {'missing': 'term'}
        else:
            require(value in (services if name == 'service' else topics), 'unknown or inactive target')
            args['target'] = {'type': name, 'id': value}
        if 'option' in item:
            require(name == 'service' and type(item['option']) is str
                    and item['option'] in services[value], 'option')
            args['option_id'] = item['option']
        if 'brand' in item:
            require(type(item['brand']) is str and item['brand'] in brands, 'brand')
            args['brand_id'] = item['brand']
        vol = {k: item[k] for k in ('extent', 'jaw') if k in item}
        if 'count' in item:
            n = item['count']
            require(type(n) is int and n > 0, 'count')
            vol['tooth_count'] = n
            vol.setdefault('extent', 'one_tooth' if n == 1 else 'few_teeth')
        if vol:
            args['volume'] = vol
        ops.append(PriceOperation(**args, kind='price', request_id='r' + str(len(ops) + 1)))
    return text, ops


def normalized(body):
    body = re.sub(r' \{#[^}\n]+\}', '', body)
    return [s.rstrip() for s in body.splitlines() if s.strip() and s.rstrip() != '### Коротко']


def check():
    vs, docs, anchors, catalogs = build()
    ref, active, joined, facts, groups = catalogs
    require(len(docs) == 61 and set(samples()) <= docs.keys(), 'Demo source set')
    require(all(v['messages'][1] == vs['D2']['messages'][1] for v in vs.values()), 'user block')
    rows = [dict(zip(joined['columns'], row, strict=True)) for row in joined['services']]
    require([dict(service_id=r['service_id'], title=r['title'], active=r['active'],
                  aliases=r['aliases']) for r in rows] == ref['services'], 'all services')
    restored = [{k: r[k] for k in ('service_id', 'title', 'options') if r[k]}
                for r in rows if r['active']]
    require(dict(services=restored, allowed_patient_stages=joined['allowed_patient_stages'])
            == active, 'active catalog')
    restored = []
    for g in groups:
        for item in g['facts']:
            x = dict(item, allowed_service_ids=g['allowed_service_ids'])
            for k in ('allowed_topics', 'allowed_offer_ids', 'incompatible_with', 'excluded_service_ids'):
                x.setdefault(k, [])
            restored.append(x)
    require(sorted(restored, key=lambda x: x['fact_id']) == facts, 'commercial fields')
    for edits, variant in (({}, 'C2-tech'), (samples(), 'C2-pilot')):
        pack = corpus(docs, anchors, edits, False)
        require(pack in vs[variant]['messages'][0]['content'], 'missing corpus')
        pieces = re.split(r'^=== ([\w.-]+\.md)\n', pack, flags=re.M)
        require(pieces[1::2] == list(docs), 'document order')
        parts = dict(zip(pieces[1::2], pieces[2::2], strict=True))
        for name, (m, body, _) in docs.items():
            lines = parts[name].splitlines()
            fields = {k: m[k] for k in FIELDS if k in m}
            if fields:
                require(json.loads(lines.pop(0)) == fields, name)
            require(normalized('\n'.join(lines)) == normalized(edits.get(name, body)), name)
        for link in anchors:
            path, anchor = link.split('#')
            require(parts[path].count('{#' + anchor + '}') == 1, link)
    print('Documents / anchors / facts / service groups:', len(docs), len(anchors), len(facts), len(groups))
    print('Service aliases / document aliases:', sum(len(r['aliases']) for r in rows),
          sum(len(m['aliases']) for m, _, _ in docs.values()))
    for name in sorted(PILOT):
        one = {name: docs[name]}
        print(name, len(docs[name][2]), len(corpus(one, anchors, {}, False)),
              len(corpus(one, anchors, samples(), False)))
    for variant in ('C2-pilot', 'C2-ordered'):
        content = vs[variant]['messages'][0]['content']
        pos = content.index('До 31 декабря 2026 —')
        article = content.index('До 31 декабря 2026 года консультация по имплантации и протезированию бесплатна.')
        print(variant, 'prefix before text_fact / before either mention:', pos, min(pos, article))
    return allowed(vs['C2-pilot']['messages'][0]['content'], joined)


def examples(catalog):
    for obj in ({'text': 'Ответ'}, {'text': 'Ответ', 'price': None}, {'text': 'Ответ', 'price': []}):
        require(screen(dump(obj), catalog) == ('Ответ', []), 'empty actions')
    actions = [{'topic': 'implantation'}, {'service': 'all_on_4', 'jaw': 'upper'},
               {'service': 'all_on_6'}, {'clarify': 'term'}]
    ops = screen(dump({'text': '', 'price': actions}), catalog)[1]
    require([op.target.id if op.target else op.clarification.missing for op in ops]
            == ['implantation', 'all_on_4', 'all_on_6', 'term'], 'order')
    bad = [None, {}, {'service': 'braces'}, {'topic': 'invalid'}, {'service': 'unknown'},
           {'topic': 'implantation', 'service': 'classic'}, {'clarify': 'Люмакор-77'},
           {'service': 'classic', 'count': True}, {'topic': 'implantation', 'jaw': 'left'},
           {'service': 'classic', 'option': 'partial'}, {'service': 'classic', 'brand': 'alien'},
           {'service': 'classic', 'count': 2, 'extent': 'one_tooth'},
           {'service': 'classic', 'amount': 100}, {'service': 'classic', 'request_id': 'r1'}]
    rejected = [dump({'text': 'Ответ', 'price': [item]}) for item in bad]
    rejected += ['{}', '{"text":"","price":null}', '{"text":"a","text":"b"}', '{"text":',
                 '{"text":"<D2_META>"}', '{"text":"да","price":{}}', '{"text":"да","cta":"x"}']
    for raw in rejected:
        try:
            screen(raw, catalog)
        except ValueError:
            continue
        raise AssertionError('unsafe acceptance')
    print('Rejected invalid fixtures:', len(rejected))


if __name__ == '__main__':
    examples(check())
