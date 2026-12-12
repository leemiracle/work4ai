#!/usr/bin/env python3
"""documents 边完备性审计（merge 之后跑）：markdown 节点行段内出现的图内文件路径，是否都有 documents 边。

动机（2026-12-13，huggingface/trl）：documents 边在批分析阶段建，目标节点若晚于 markdown 节点所在批次建出
（如 Makefile／VERSION／Dockerfile／CITATION.cff 在最后几批才入图），早批的 md 节点当时无从挂边——
merge 之后必须全图对账一次。此前的提及枚举只匹配带扩展名的路径，Makefile／VERSION／docker/*/Dockerfile
这类无扩展名文件的提及是盲区，本工具一并覆盖。

用法：
  python3 -B documents_backfill_audit.py <仓根>            # 只读：列出缺失的 (md 节点 -> 目标) 对与提及行证据
  python3 -B documents_backfill_audit.py <仓根> --write    # 把缺失边写回「含该 md 节点的那个批产物」(documents/0.5/forward)
                                                          # 写完需重跑 merge-batch-graphs.py 再复核
口径：
  - 带扩展名路径：按归一化后的相对路径精确等于图内文件级节点路径才算命中（不解析「目录/」前缀省略、不模糊匹配）。
  - 无扩展名路径：带目录的按全路径匹配；仓根的（Makefile／VERSION 等）按整词 basename 匹配。
  - 只看 document 类型且扩展名为 .md／.rst／.txt 的节点；行段取节点 lineRange。
退出码：缺失 0 -> 0；有缺失 -> 1（--write 后仍非 0 说明有对无法落盘，见输出）。
"""
import collections
import glob
import json
import os
import re
import sys

EXT = r"py|pyi|md|rst|jinja|jinja2|yml|yaml|toml|sh|bash|json|cff|in|txt|cfg|ini|proto|h|hpp|cc|cpp|cu|cuh|js|jsx|ts|tsx|vue|java|go|rs|rb|pl|lua|sql|make|mk"
PATH_RE = re.compile(r"[\w./\-]+\.(?:%s)\b" % EXT)
DOC_EXT = (".md", ".rst", ".txt")


def main():
    root = os.path.realpath(sys.argv[1])
    write = "--write" in sys.argv
    inter = os.path.join(root, ".understand-anything", "intermediate")
    g = json.load(open(os.path.join(inter, "assembled-graph.json"), encoding="utf-8"))
    nodes, edges = g["nodes"], g["edges"]
    file_level = {}
    for n in nodes:
        if n["type"] in ("file", "config", "document", "service") and ":" in n["id"]:
            file_level[n["id"].split(":", 1)[1]] = n["id"]
    out = collections.defaultdict(set)
    for e in edges:
        if e["type"] == "documents":
            out[e["source"]].add(e["target"])
    extless = {p: i for p, i in file_level.items() if not re.search(r"\.[A-Za-z0-9]+$", p)}

    missing = collections.OrderedDict()
    checked = 0
    for n in nodes:
        if n["type"] != "document" or not n.get("filePath", "").endswith(DOC_EXT):
            continue
        fp = os.path.join(root, n["filePath"])
        if not os.path.isfile(fp):
            continue
        lines = open(fp, encoding="utf-8", errors="replace").read().split("\n")
        lr = n.get("lineRange")
        a, b = (lr if isinstance(lr, list) and len(lr) == 2 else (1, len(lines)))
        a, b = max(1, int(a)), min(len(lines), int(b))
        checked += 1
        cands = set()
        for i in range(a, b + 1):
            for tok in PATH_RE.findall(lines[i - 1]):
                t = tok.lstrip("./")
                while t.startswith("../"):
                    t = t[3:]
                if t in file_level:
                    cands.add((file_level[t], i, lines[i - 1].strip()))
            for p, tid in extless.items():
                if tid == n["id"] or tid in out.get(n["id"], set()):
                    continue
                pat = re.escape(p) if "/" in p else r"(?<![\w./-])" + re.escape(os.path.basename(p)) + r"(?![\w.-])"
                if re.search(pat, lines[i - 1]):
                    cands.add((tid, i, lines[i - 1].strip()))
        for tid, i, text in sorted(cands):
            if tid == n["id"] or tid in out.get(n["id"], set()):
                continue
            missing.setdefault((n["id"], tid), []).append((i, text))

    print("md 类 document 节点 %d 个已对账 | documents 边 %d 条 | 图内文件级节点 %d（其中无扩展名 %d）"
          % (checked, sum(1 for e in edges if e["type"] == "documents"), len(file_level), len(extless)))
    print("MISSING documents 边: %d 对" % len(missing))
    for (s, t), hits in missing.items():
        print("  %s\n      -> %s  (%d 处提及)" % (s, t, len(hits)))
        for i, text in hits[:2]:
            print("         L%d| %s" % (i, text[:150]))

    if write and missing:
        files = sorted(glob.glob(os.path.join(inter, "batch-*.json")))
        data = {}
        touched = collections.Counter()
        unplaced = []
        for (s, t) in missing:
            hit = None
            for f in files:
                if f not in data:
                    try:
                        data[f] = json.load(open(f, encoding="utf-8"))
                    except Exception:
                        continue
                if any(n["id"] == s for n in data[f]["nodes"]):
                    hit = f
                    break
            if hit is None:
                unplaced.append((s, t))
                continue
            if not any(e["source"] == s and e["target"] == t for e in data[hit]["edges"]):
                data[hit]["edges"].append({"source": s, "target": t, "type": "documents", "weight": 0.5, "direction": "forward"})
                touched[hit] += 1
        for f, c in sorted(touched.items()):
            json.dump(data[f], open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("  +%d %s" % (c, os.path.basename(f)))
        print("WROTE %d edges | unplaced %d %s" % (sum(touched.values()), len(unplaced), unplaced[:5]))
        print("下一步：重跑 merge-batch-graphs.py 与 dangling_edges.py，再跑本工具确认 MISSING 0")
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
