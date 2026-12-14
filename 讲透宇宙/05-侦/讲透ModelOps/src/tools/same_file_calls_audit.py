#!/usr/bin/env python3
"""Same-file calls-edge audit (G10, v2): AST-walk every file of a batch and report `calls` edges that
should exist between two nodes of the SAME file (caller -> callee) but are missing on disk.

Usage:
  python3 same_file_calls_audit.py --repo <repo> --batch <N> [--emit <out.json>] [--apply]
                                    [--per-file] [--show <node-id-substr]...]

Node id conventions (understand-anything batch products):
  file     -> file:<path>
  function -> function:<path>:<qualname>      (top-level def, nested def, @staticmethod methods)
  method   -> function:<path>:<Class>.<method> (instance/class methods)
  class    -> class:<path>:<Name>

Resolution is class-aware (v2):
  * `self.m(...)` / `cls.m(...)`  -> method `m` of the enclosing class, else of a base class defined
                                     in the same file (base order, breadth-first).
  * `super().m(...)`              -> method `m` of the nearest base class (same file) that defines it,
                                     even when the enclosing method is itself named `m`.
  * `X.m(...)` with `X` a class defined in the file -> method `m` of `X`.
  * `f(...)` / `X(...)`           -> module-level / nested function `f`, or class `X`.
Anything else falls back to a by-simple-name lookup (reported as resolved_by="name"), which keeps the
v1 behaviour for plain function calls. Calls whose resolved target has no node on disk (below the
symbol threshold) are reported separately as `target_without_node` and are NOT required.
Module-level calls (registry tables, decorators applied at import time) are reported separately and
are NOT required.
"""
import argparse
import ast
import json
from collections import deque
from pathlib import Path


class DefInfo:
    __slots__ = ("node", "qualname", "class_qn", "is_static", "id", "local_names")

    def __init__(self, node, qualname, class_qn, is_static, node_id):
        self.node = node
        self.qualname = qualname
        self.class_qn = class_qn
        self.is_static = is_static
        self.id = node_id
        self.local_names = local_bound_names(node)


def local_bound_names(fn):
    """Names bound inside ``fn`` itself (params, imports, assignments, nested def/class names),
    without descending into nested defs/classes. A call whose callee name is shadowed here is NOT a
    call to the same-file def of that name (e.g. a lazily imported ``process_vision_info``)."""
    names = {a.arg for a in (*fn.args.args, *fn.args.kwonlyargs, *fn.args.posonlyargs)}
    if fn.args.vararg:
        names.add(fn.args.vararg.arg)
    if fn.args.kwarg:
        names.add(fn.args.kwarg.arg)
    stack = list(fn.body)
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            # A nested def/class name is NOT a shadow: a call to it resolves to that nested def
            # (handled by the "direct nested def of the enclosing function" probe in _resolve).
            continue
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            for alias in n.names:
                names.add((alias.asname or alias.name).split(".")[0])
        elif isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            names.add(n.id)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            names.add(n.name)
        stack.extend(ast.iter_child_nodes(n))
    return names


class FileInfo:
    """Per-file symbol table built from the AST."""

    def __init__(self, path, tree):
        self.path = path
        self.classes = {}      # class qualname -> {"bases": [class qualname...], "methods": {simple: DefInfo}}
        self.functions = {}    # simple name -> [DefInfo...] (module-level and nested, in source order)
        self.def_nodes = {}    # id(ast.FunctionDef) -> DefInfo
        self.class_nodes = {}  # class qualname -> ast.ClassDef
        self.decorator_calls = set()  # id(ast.Call) of calls appearing in decorator expressions
        self._collect(tree.body, [], None)

    def _collect(self, body, stack, class_qn):
        for stmt in body:
            if isinstance(stmt, ast.ClassDef):
                qn = ".".join(stack + [stmt.name])
                bases = []
                for base in stmt.bases:
                    name = ast.unparse(base)
                    bases.append(name.split(".")[-1])
                self.classes[qn] = {"bases": bases, "methods": {}}
                self.class_nodes[qn] = ast.ClassDef
                self._collect(stmt.body, stack + [stmt.name], qn)
            elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                qn = ".".join(stack + [stmt.name])
                decorators = {ast.unparse(d) for d in stmt.decorator_list}
                is_static = any(d.endswith(".staticmethod") or d == "staticmethod" for d in decorators)
                if class_qn is not None and stack and stack[-1] == class_qn.split(".")[-1]:
                    # direct method of the current class. Node id is class-qualified for staticmethods too
                    # (on-disk convention: function:<path>:<Class>.<name>; 43/43 frozen nodes agree).
                    node_id = f"function:{self.path}:{qn}"
                    self.classes[class_qn]["methods"].setdefault(stmt.name, DefInfo(stmt, qn, class_qn, is_static, node_id))
                else:
                    node_id = f"function:{self.path}:{qn}"
                info = DefInfo(stmt, qn, class_qn, is_static, node_id)
                for dec in stmt.decorator_list:
                    for sub in ast.walk(dec):
                        if isinstance(sub, ast.Call):
                            self.decorator_calls.add(id(sub))
                self.functions.setdefault(stmt.name, []).append(info)
                self.def_nodes[id(stmt)] = info
                self._collect(stmt.body, stack + [stmt.name], class_qn)

    def resolve_method(self, class_qn, name, skip_own=False):
        cls = self.classes.get(class_qn)
        if cls is None:
            return None
        if not skip_own and name in cls["methods"]:
            return cls["methods"][name]
        seen = {class_qn}
        queue = deque(cls["bases"])
        while queue:
            base = queue.popleft()
            if base in seen or base not in self.classes:
                continue
            seen.add(base)
            base_methods = self.classes[base]["methods"]
            if name in base_methods:
                return base_methods[name]
            queue.extend(self.classes[base]["bases"])
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--batch", required=True, type=int)
    ap.add_argument("--emit", help="write the missing edges as JSON list")
    ap.add_argument("--apply", action="store_true", help="add STRONG missing edges into the part holding the caller node")
    ap.add_argument("--tiers", default="strong", help="comma list of tiers to emit/apply: strong[,weak]")
    ap.add_argument("--lines", action="store_true", help="print each missing edge with its source line")
    ap.add_argument("--per-file", action="store_true", help="print a per-file breakdown")
    ap.add_argument("--show", nargs="*", default=[], help="print resolved edges whose node id contains any substring")
    args = ap.parse_args()
    want_tiers = {t.strip() for t in args.tiers.split(",") if t.strip()}

    repo = Path(args.repo)
    inter = repo / ".understand-anything" / "intermediate"
    batches = json.loads((inter / "batches.json").read_text(encoding="utf-8"))
    files = [f["path"] if isinstance(f, dict) else f for f in batches["batches"][args.batch - 1]["files"]]

    nodes, edges, part_of = {}, set(), {}
    for p in sorted(inter.glob(f"batch-{args.batch}-part-*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        for n in d["nodes"]:
            nodes[n["id"]] = n
            part_of[n["id"]] = p
        for e in d["edges"]:
            edges.add((e["source"], e["target"], e["type"]))

    missing, module_level, target_without_node, shown, self_recursive = [], [], [], [], []
    total_sites = 0
    per_file = {}
    for rel in files:
        try:
            src = (repo / rel).read_text(encoding="utf-8")
            tree = ast.parse(src)
        except (OSError, SyntaxError, UnicodeDecodeError):
            continue
        info = FileInfo(rel, tree)
        file_missing = 0

        class C(ast.NodeVisitor):
            def __init__(self):
                self.def_stack = []     # DefInfo of enclosing functions
                self.class_stack = []   # class qualnames

            def _visit_func(self, node):
                self.def_stack.append(info.def_nodes.get(id(node)))
                self.generic_visit(node)
                self.def_stack.pop()

            visit_FunctionDef = _visit_func
            visit_AsyncFunctionDef = _visit_func

            def visit_ClassDef(self, node):
                # class qualname: nearest enclosing class + this name
                parent = self.class_stack[-1] if self.class_stack else None
                qn = f"{parent}.{node.name}" if parent else node.name
                # nested class qualname in FileInfo uses the function stack too; fall back by name lookup
                if qn not in info.classes:
                    cands = [k for k in info.classes if k.split(".")[-1] == node.name]
                    qn = cands[0] if cands else qn
                self.class_stack.append(qn)
                self.generic_visit(node)
                self.class_stack.pop()

            def visit_Call(self, node):
                nonlocal total_sites, file_missing
                target_info, resolved_by = self._resolve(node.func)
                if target_info is None:
                    self.generic_visit(node)
                    return
                total_sites += 1
                caller = next((d for d in reversed(self.def_stack) if d is not None and d.id in nodes), None)
                if caller is None:
                    module_level.append((rel, target_info.qualname, node.lineno))
                    self.generic_visit(node)
                    return
                if target_info.id == caller.id:
                    self_recursive.append((rel, caller.id, node.lineno))
                    self.generic_visit(node)
                    return
                if id(node) in info.decorator_calls:
                    tier = "decorator"
                else:
                    tier = "strong" if resolved_by != "name" or isinstance(node.func, ast.Name) else "weak"
                if target_info.id not in nodes:
                    target_without_node.append((rel, caller.id, target_info.qualname, node.lineno))
                    self.generic_visit(node)
                    return
                if args.show and any(s in caller.id or s in target_info.id for s in args.show):
                    shown.append((rel, node.lineno, caller.id, target_info.id, resolved_by,
                                  (caller.id, target_info.id, "calls") in edges))
                if (caller.id, target_info.id, "calls") not in edges:
                    missing.append({"source": caller.id, "target": target_info.id, "type": "calls", "weight": 0.8,
                                    "direction": "forward", "line": node.lineno, "_part": part_of[caller.id].name,
                                    "_by": resolved_by, "_tier": tier, "_src": src.splitlines()[node.lineno - 1].strip() if node.lineno <= len(src.splitlines()) else ""})
                    file_missing += 1
                self.generic_visit(node)

            def _resolve(self, func):
                # direct nested def of the enclosing function: f_inner(...) -> that nested def
                if isinstance(func, ast.Name):
                    enclosing = next((d for d in reversed(self.def_stack) if d is not None), None)
                    if enclosing is not None:
                        for stmt in enclosing.node.body:
                            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)) and stmt.name == func.id:
                                target = info.def_nodes.get(id(stmt))
                                if target is not None:
                                    return target, "nested"
                # super().m(...)
                if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Call) and \
                        isinstance(func.value.func, ast.Name) and func.value.func.id == "super":
                    if self.class_stack:
                        found = info.resolve_method(self.class_stack[-1], func.attr, skip_own=True)
                        if found is not None:
                            return found, "super"
                    return None, None
                if isinstance(func, ast.Attribute):
                    name = func.attr
                    if isinstance(func.value, ast.Name):
                        recv = func.value.id
                        if recv in ("self", "cls", "this") and self.class_stack:
                            found = info.resolve_method(self.class_stack[-1], name)
                            if found is not None:
                                return found, "self"
                        if recv in info.classes:
                            cls = info.classes[recv]
                            if name in cls["methods"]:
                                return cls["methods"][name], "class-attr"
                    # fall through to by-name lookup
                    if self._shadowed(name):
                        return None, None
                    cands = info.functions.get(name)
                    if cands:
                        return self._prefer(cands, static=True), "name"
                    return None, None
                if isinstance(func, ast.Name):
                    name = func.id
                    if self._shadowed(name):
                        return None, None
                    cands = info.functions.get(name)
                    if cands:
                        return self._prefer(cands), "name"
                    return None, None
                return None, None

            def _shadowed(self, name):
                enclosing = next((d for d in reversed(self.def_stack) if d is not None), None)
                return enclosing is not None and name in enclosing.local_names

            def _prefer(self, cands, static=False):
                # Prefer a def at module level (no class), else a staticmethod (id has no class prefix),
                # else the first one.
                for c in cands:
                    if c.class_qn is None:
                        return c
                if static:
                    for c in cands:
                        if c.is_static:
                            return c
                    # fall through: a staticmethod was removed from `cands` only via class-qualified
                    # lookup, never by name, so the first candidate is the best available.
                return cands[0]

        C().visit(tree)
        per_file[rel] = file_missing

    all_missing = missing
    by, tier_count = {}, {}
    for m in all_missing:
        by[m["_by"]] = by.get(m["_by"], 0) + 1
        tier_count[m["_tier"]] = tier_count.get(m["_tier"], 0) + 1
    missing = [m for m in all_missing if m["_tier"] in want_tiers]
    print(f"G10v2 batch {args.batch}: files={len(files)} same-file call sites={total_sites} "
          f"missing_edges={len(missing)} (of {len(all_missing)} all tiers; tiers={args.tiers}) "
          f"module_level_refs={len(module_level)} self_recursive={len(self_recursive)} "
          f"target_without_node={len(target_without_node)}")
    print(f"   all-tier breakdown: resolved_by={dict(sorted(by.items()))} tiers={tier_count}")
    by_part = {}
    for m in missing:
        by_part.setdefault(m["_part"], 0)
        by_part[m["_part"]] += 1
    for k in sorted(by_part):
        print(f"   {k}: +{by_part[k]}")
    if args.per_file:
        for rel in sorted(per_file, key=lambda r: -per_file[r]):
            if per_file[rel]:
                print(f"   {per_file[rel]:4d}  {rel}")
    for row in shown:
        print("   SHOW", row)
    if args.lines:
        for m in missing:
            print(f"   [{m['_tier']}/{m['_by']}] {m['_part']} L{m['line']}: {m['source'].split(':')[-1]} -> {m['target'].split(':')[-1]}  |  {m['_src']}")
    if args.emit:
        Path(args.emit).write_text(json.dumps(missing, ensure_ascii=False, indent=1), encoding="utf-8")
        print("emit ->", args.emit)
    if args.emit:
        Path(args.emit + ".module_level.json").write_text(
            json.dumps([{"file": r, "target": t, "line": ln} for r, t, ln in module_level], ensure_ascii=False, indent=1),
            encoding="utf-8")
        Path(args.emit + ".target_without_node.json").write_text(
            json.dumps([{"file": r, "caller": c, "target": t, "line": ln} for r, c, t, ln in target_without_node],
                       ensure_ascii=False, indent=1), encoding="utf-8")
    if args.apply and missing:
        adds = {}
        for m in missing:
            # one edge per (source, target, type): several call sites of the same pair must not
            # produce duplicate edges (verify_batches flags those as E2; batch 6 had two such dupes).
            key = (m["source"], m["target"], m["type"])
            lst = adds.setdefault(m["_part"], [])
            if key not in {(e["source"], e["target"], e["type"]) for e in lst}:
                lst.append({k: m[k] for k in ("source", "target", "type", "weight", "direction")})
        for part, lst in adds.items():
            p = inter / part
            d = json.loads(p.read_text(encoding="utf-8"))
            existing = {(e["source"], e["target"], e["type"]) for e in d["edges"]}
            new = [e for e in lst if (e["source"], e["target"], e["type"]) not in existing]
            d["edges"].extend(new)
            p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"APPLIED {part}: +{len(new)} edges")


if __name__ == "__main__":
    main()
