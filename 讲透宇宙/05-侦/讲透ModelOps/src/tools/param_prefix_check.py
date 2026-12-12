#!/usr/bin/env python
"""Check「参数表：<name>(<sig>)」prefixes in node summaries against the real `def` signature (AST).

tools/sig_check.py only parses summaries that start with "(…)"；the "参数表：…" prefix style is invisible to it.
usage: param_prefix_check.py <repo> <part.json> [<part.json> ...]
Exit code = number of mismatches.
"""
import ast, json, re, sys

cache = {}


def sigs(rel_path):
    """{qualname: param_text} for every def in file (methods keyed 'Class.method', nested 'outer.inner')."""
    if rel_path in cache:
        return cache[rel_path]
    out = {}
    try:
        tree = ast.parse(open(rel_path, encoding='utf-8').read())
    except (OSError, SyntaxError):
        cache[rel_path] = out
        return out

    def visit(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                visit(child, prefix + child.name + '.')
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out[prefix + child.name] = ast.unparse(child.args)
                visit(child, prefix + child.name + '.')
            else:
                visit(child, prefix)  # statements (with/if/for/try…) may nest defs
    visit(tree, '')
    cache[rel_path] = out
    return out


_NUM = re.compile(r'(?<![\w.])(\d+(?:\.\d*)?(?:[eE][+-]?\d+)?)(?![\w.])')


def norm(s):
    """Drop whitespace, unify quotes, canonicalize bare numeric literals (989.5e12 == 989500000000000.0)."""
    s = ''.join(s.split()).replace("'", '"')
    return _NUM.sub(lambda m: repr(float(m.group(1))), s)


def extract(summary):
    """Return (name, params) of a「参数表：name(params)。」prefix, or None. Balanced ASCII parens."""
    i = summary.find('参数表：')
    if i < 0:
        return None
    j = summary.find('(', i)
    if j < 0:
        return None
    depth, k = 0, j
    while k < len(summary):
        if summary[k] == '(':
            depth += 1
        elif summary[k] == ')':
            depth -= 1
            if depth == 0:
                break
        k += 1
    if depth != 0:
        return None
    return summary[i + 4:j].strip(), summary[j + 1:k]


def main():
    repo, parts = sys.argv[1], sys.argv[2:]
    bad = total = 0
    for part in parts:
        d = json.load(open(part, encoding='utf-8'))
        for n in d['nodes']:
            if n.get('type') in ('file', 'config', 'document', 'service'):
                continue  # 文档里的「参数表：」是 Dockerfile ARG 表之类的散文，不对读
            got = extract(n['summary'])
            if not got:
                continue
            total += 1
            name, params = got
            table = sigs(repo + '/' + n['filePath'])
            qual = n['id'].split(':', 1)[1].split(':', 1)[-1] if n['type'] != 'function' else n['id'].split(':', 2)[-1]
            qual = n['id'].split(':', 2)[-1] if n['id'].count(':') >= 2 else n['id'].split(':')[-1]
            if name.endswith('.__init__') and name != qual:
                qual = qual + '.__init__' if not qual.endswith('.__init__') else qual
            real = table.get(qual)
            if real is None:
                cands = [k for k in table if k.endswith('.' + name)]
                if len(cands) == 1:
                    real = table[cands[0]]
            if real is None:
                print(f'?? {n["id"]}  参数表 name={name} 在 AST 里找不到对应 def')
                bad += 1
                continue
            if norm(params) != norm(real):
                print(f'XX {n["id"]}\n   摘要参数表: ({params})\n   源码 def  : ({real})')
                bad += 1
    print(f'PARAM-PREFIX result={"PASS" if bad == 0 else "FAIL"} checked={total} bad={bad}')
    sys.exit(min(bad, 255))


if __name__ == '__main__':
    main()
