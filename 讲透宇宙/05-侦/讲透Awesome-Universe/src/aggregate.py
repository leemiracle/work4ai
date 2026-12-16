#!/usr/bin/env python3
# 聚合 30 根索引: 每仓 GitHub 链接 slug 抽取 + 去重宇宙 + 结构统计
import re, os, json
from collections import Counter, defaultdict
AU = "/usr-data/data2/aiplus/awesome-universe"
GH = re.compile(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)")
SKIP_ORG = {"topics","site","sponsors","features","about","orgs","collections"}
per_repo = {}
all_slugs = Counter()          # slug -> 被多少索引引用
slug_refs = defaultdict(list)
for fn in sorted(os.listdir(f"{AU}/readmes")):
    slug = fn[:-3].replace("__", "/")
    text = open(f"{AU}/readmes/{fn}", encoding="utf-8", errors="ignore").read()
    slugs = set()
    for m in GH.finditer(text):
        org, name = m.group(1), m.group(2)
        if org.lower() in SKIP_ORG: continue
        if "." in name and not name.endswith((".js", ".py", ".go", ".rs", ".ts")):  # 排除文件名
            pass
        slugs.add(f"{org}/{name}")
    per_repo[slug] = {"links": len(slugs), "bytes": len(text)}
    for s in slugs:
        all_slugs[s] += 1
        slug_refs[s].append(slug)
# 统计
multi = sum(1 for s, c in all_slugs.items() if c >= 2)
top_shared = sorted(all_slugs.items(), key=lambda x: -x[1])[:40]
json.dump({"per_repo": per_repo,
           "universe_size": len(all_slugs),
           "multi_referenced": multi,
           "top_shared": top_shared},
          open(f"{AU}/agg-stats.json", "w"), ensure_ascii=False, indent=1)
with open(f"{AU}/indexed-universe.tsv", "w") as f:
    for s, c in sorted(all_slugs.items(), key=lambda x: (-x[1], x[0])):
        f.write(f"{s}\t{c}\t{';'.join(slug_refs[s])}\n")
print(f"索引宇宙: {len(all_slugs)} 唯一 slug | 被≥2索引引用: {multi}")
print(f"单仓链接数 top5: " + ", ".join(f"{k.split('/')[-1]}={v['links']}" for k,v in
      sorted(per_repo.items(), key=lambda x: -x[1]['links'])[:5]))
print("最高共识项目(被引次数):")
for s, c in top_shared[:15]: print(f"  {c:>2}x {s}")
