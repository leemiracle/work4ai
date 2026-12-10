#!/usr/bin/env python3
"""Read-only cross-check of KGLAB.tsv against Neo4j (kglab) via kglab_mcp.get_driver().

No writes anywhere except stdout. Catches transcription errors in the hand-assembled TSV.
"""
import csv
import re
import sys

sys.path.insert(0, '/usr-data/data2/aiplus/kglab/bin')
import kglab_mcp  # noqa: E402

TSV = '/usr-data/data2/aiplus/agent-survey/KGLAB.tsv'
driver = kglab_mcp.get_driver()

rows = list(csv.DictReader(open(TSV, encoding='utf-8'), delimiter='\t'))
print('rows', len(rows))

def truth(slug):
    with driver.session() as s:
        repo = list(s.run(
            "MATCH (r:Repo) WHERE r.slug = $s OR toLower(r.slug) = toLower($s) "
            "RETURN r.slug AS slug, r.virtual AS virt, r.tier AS tier, r.stars AS stars, "
            "r.n_nodes AS nn, r.n_edges AS ne", s=slug))
        gnodes = list(s.run(
            "MATCH (n:GNode {repo:$s}) RETURN count(n) AS c", s=slug))
        edges = list(s.run(
            "MATCH (a:GNode {repo:$s})-[e]->() RETURN count(e) AS c", s=slug))
        units = list(s.run(
            "MATCH (r:Repo {slug:$s})-[:HAS_DOCUNIT]->(u:DocUnit) "
            "RETURN u.unit AS unit, u.dw_pages AS dw_pages, u.rd_files AS rd_files", s=slug))
        concepts = list(s.run(
            "MATCH (r:Repo {slug:$s})-[:ABOUT]->(c:Concept) "
            "OPTIONAL MATCH (r2:Repo)-[:ABOUT]->(c) "
            "WITH c.name AS cn, count(DISTINCT r2) AS k ORDER BY k DESC "
            "RETURN collect(cn) AS allc, collect(k) AS allk", s=slug))
    return {
        'repo': [(x['slug'], x['virt'], x['tier'], x['stars'], x['nn'], x['ne']) for x in repo],
        'nodes': gnodes[0]['c'] if gnodes else 0,
        'edges': edges[0]['c'] if edges else 0,
        'units': [(x['unit'], x['dw_pages'], x['rd_files']) for x in units],
        'concepts': concepts[0]['allc'] if concepts and concepts[0]['allc'] else [],
    }

bad = 0
notes = []
for r in rows:
    slug, ink = r['slug'], r['in_kglab']
    t = truth(slug)
    probs = []
    has_assets = t['nodes'] > 0 or t['units'] or t['concepts']
    if ink == 'N':
        if has_assets:
            probs.append(f"N row but kglab has assets: nodes={t['nodes']} units={t['units']} concepts={len(t['concepts'])}")
        if ink == 'N' and t['repo'] and not has_assets and False:
            probs.append('N row but Repo node exists?')
        # alias slugs mentioned in notes are checked separately below
    else:
        ks = r['kglab_slug']
        if ks != slug:
            probs.append('alias-type row (manual review)')
        exact = [x for x in t['repo'] if x[0] == slug]
        if not exact:
            probs.append(f"Y row but no exact Repo node; got {t['repo']}")
        # graph
        g = r['图谱节点与边']
        if t['nodes'] or g:
            m = re.match(r'^(\d+)/(\d+)$', g)
            if not m:
                probs.append(f"graph field not N/E: '{g}' (truth {t['nodes']}/{t['edges']})")
            else:
                if int(m.group(1)) != t['nodes']:
                    probs.append(f"nodes {m.group(1)} != truth {t['nodes']}")
                ne = [x[5] for x in exact if x[5] is not None]
                exp_e = ne[0] if ne else t['edges']
                if int(m.group(2)) != exp_e:
                    probs.append(f"edges {m.group(2)} != Repo.n_edges/truth {exp_e} (out-edges {t['edges']})")
        # dw pages
        dw = r['DeepWiki 页数']
        dwp = [x[1] for x in t['units'] if x[1] is not None]
        exp_dw = dwp[0] if len(dwp) == 1 else None
        if '(kglab)' in dw:
            m = re.match(r'^(\d+)\(kglab', dw)
            if not m:
                probs.append(f"dw field unparsable: '{dw}'")
            elif exp_dw is None or int(m.group(1)) != exp_dw:
                probs.append(f"dw {m.group(1)} != truth {dwp}")
        elif '(仓表第14列)' in dw:
            if dwp:
                probs.append(f"dw says table-only but kglab has dw pages {dwp}")
        elif dw == '':
            if dwp:
                probs.append(f"dw empty but kglab has dw pages {dwp}")
        else:
            probs.append(f"dw field unexpected: '{dw}'")
        # concepts
        n = r['ABOUT 概念数']
        if t['concepts']:
            if n == '' or int(n) != len(t['concepts']):
                probs.append(f"concept count {n} != truth {len(t['concepts'])}")
            top = [x for x in r['代表概念'].split(';') if x]
            if not top:
                probs.append('top3 empty though concepts exist')
            for c in top:
                if c not in t['concepts']:
                    probs.append(f"concept '{c}' not an ABOUT concept of repo")
            if len(top) > 3:
                probs.append('more than 3 concepts listed')
        else:
            if n not in ('', '0') or r['代表概念']:
                probs.append(f"concept fields filled but truth has 0: n={n}")
    if probs:
        bad += 1
        print('MISMATCH', slug, '|', ' ; '.join(probs))

print('rows with problems:', bad)

# alias-slug facts quoted in notes
print('--- alias/extra slugs quoted in notes ---')
for s in ['hwchase17/langchain', 'princeton-nlp/swe-agent', 'nousresearch/hermes-agent', 'badlogic/pi-mono',
          'nvidia/megatron-lm', 'zju-real/gui-rcpo', 'allenai/beacon', 'chenxinan-fdu/polaris']:
    t = truth(s)
    print(s, '| repo=', t['repo'], '| nodes=', t['nodes'], '| units=', t['units'], '| concepts=', len(t['concepts']),
          t['concepts'][:3])
