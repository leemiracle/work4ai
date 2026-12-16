#!/usr/bin/env python3
import json
from collections import Counter, defaultdict
AU = "/usr-data/data2/aiplus/awesome-universe"
BUCKETS = [  # (桶名, 来源索引匹配子串列表)
    ("语言生态-Go",        ["avelino/awesome-go"]),
    ("语言生态-Rust",      ["rust-unofficial/awesome-rust"]),
    ("语言生态-Python",    ["vinta/awesome-python"]),
    ("语言生态-C/C++",     ["fffaraz/awesome-cpp"]),
    ("语言生态-Node/JS",   ["sindresorhus/awesome-nodejs", "enaqx/awesome-react", "Chalarangelo/30-seconds-of-code"]),
    ("语言生态-Java",      ["iluwatar/java-design-patterns"]),
    ("移动/客户端",        ["Solido/awesome-flutter", "wasabeef/awesome-android-ui"]),
    ("自托管应用/服务",    ["awesome-selfhosted/awesome-selfhosted"]),
    ("API 服务目录",       ["public-apis/public-apis"]),
    ("SaaS 免费层",        ["ripienaar/free-for-dev"]),
    ("学习/课程/教育",     ["codecrafters-io/build-your-own-x", "ossu/computer-science", "prakhar1989/awesome-courses", "MunGell/awesome-for-beginners"]),
    ("AI/提示词/Agent",    ["f/prompts.chat", "hesreallyhim/awesome-claude-code", "VoltAgent/awesome-design-md"]),
    ("安全/攻防",          ["Hack-with-Github/Awesome-Hacking", "trimstray/the-book-of-secret-knowledge"]),
    ("桌面应用目录",       ["jaywcjlove/awesome-mac"]),
    ("工程方法论/架构",    ["binhnguyennus/awesome-scalability", "thedaviddias/Front-End-Checklist", "tiimgreen/github-cheat-sheet"]),
    ("求职/科研",          ["DopplerHQ/awesome-interview-questions", "papers-we-love/papers-we-love"]),
    ("中文入口",           ["521xueweihan/HelloGitHub"]),
]
rows = [l.rstrip("\n").split("\t") for l in open(f"{AU}/indexed-universe.tsv")]
bucket = Counter(); unassigned = 0
for slug, cnt, refs in rows:
    rset = refs.split(";")
    hit = None
    for name, pats in BUCKETS:
        if any(p in rset for p in pats): hit = name; break
    if hit: bucket[hit] += 1
    else: unassigned += 1
print(f"宇宙 {len(rows)} | 分类命中 {sum(bucket.values())} | 仅根索引引用 {unassigned}")
for k, v in bucket.most_common(): print(f"  {v:>5}  {k}")
