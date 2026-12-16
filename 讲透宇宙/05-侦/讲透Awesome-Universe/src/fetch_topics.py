#!/usr/bin/env python3
# 探测 topic:awesome / awesome-list / resources / lists 的头部索引仓（search API, 匿名匀速）
import json, subprocess, time, sys, os
OUT = "/usr-data/data2/aiplus/awesome-universe"
QUERIES = [
    ("awesome",      "topic:awesome", 3),      # top 300
    ("awesome-list", "topic:awesome-list", 2), # top 200
    ("resources",    "topic:resources", 1),    # top 100
    ("lists",        "topic:lists", 1),        # top 100
]
def fetch(url, dest):
    r = subprocess.run(["curl","-s","--max-time","30","-H","User-Agent: Mozilla/5.0",
                        "-H","Accept: application/vnd.github+json", url],
                       capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except Exception:
        print(f"PARSE_FAIL {url}: {r.stdout[:120]}"); return None
    if "items" not in d:
        print(f"NO_ITEMS {url}: {json.dumps(d)[:160]}"); return None
    json.dump(d, open(dest,"w"), ensure_ascii=False)
    return d
rows = {}
total = 0
for name, q, pages in QUERIES:
    for p in range(1, pages+1):
        url = f"https://api.github.com/search/repositories?q={q.replace(" ", "+")}&per_page=100&page={p}"
        dest = f"{OUT}/raw/{name}-p{p}.json"
        if os.path.exists(dest):
            d = json.load(open(dest))
        else:
            d = fetch(url, dest)
            time.sleep(6.8)
        if not d: continue
        for it in d["items"]:
            slug = it["full_name"]
            rows[slug] = {
                "topic_set": name, "stars": it["stargazers_count"],
                "desc": (it.get("description") or "").replace("\t"," ")[:160],
                "lang": it.get("language") or "-",
                "archived": it["archived"], "push": (it.get("pushed_at") or "")[:10],
            }
        total += len(d["items"]); print(f"{name} p{p}: +{len(d['items'])} (cum {total})")
with open(f"{OUT}/topics-universe.tsv","w") as f:
    f.write("slug\ttopic_set\tstars\tlang\tarchived\tpush\tdesc\n")
    for slug, r in sorted(rows.items(), key=lambda x: -x[1]["stars"]):
        f.write(f"{slug}\t{r['topic_set']}\t{r['stars']}\t{r['lang']}\t{r['archived']}\t{r['push']}\t{r['desc']}\n")
print(f"TOTAL unique: {len(rows)}")
