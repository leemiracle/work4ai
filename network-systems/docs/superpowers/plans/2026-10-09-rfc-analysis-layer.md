# RFC 解析层实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 建成 knowledge/rfc/ 三层结构：L0 全量索引（9847）+ L1 深度解析首批 20 篇 + 验收与接力机制。

**Architecture:** 三个 stdlib-only Python 脚本（解析/精选/验收）打地基，主会话单线程撰写 L1，verify_analysis.py 作为每批外部化验收门。

**Tech Stack:** Python 3.14（`C:\Python314`，仅标准库）；Git Bash on Windows；markdown 工件。

**Spec:** `docs/superpowers/specs/2026-10-09-rfc-analysis-layer-design.md`

## Global Constraints

- 仅标准库（re/json/pathlib/argparse/collections），零第三方依赖
- 禁止 `python -c` 重写文件（memory 教训：实测复写损坏）；改文件用 Edit/Write
- commit 一律限定路径 `git add <files>`，禁 `-A`；`data/` 不入 git
- 所有脚本与产物 UTF-8；文件名 ASCII kebab-case（D5）
- 源数据：`data/rfc/rfc-index.txt`（2026-10-08 版）、`data/rfc/txt/rfcN.txt`、`data/rfc/issued.numbers`
- 验收标准以命令 exit code 为准（规则 2），不采信自述

---

### Task 1: 索引解析器 + L0 生成器（TDD）

**Files:**
- Create: `tools/rfc/build_index.py`
- Test: `tools/rfc/tests/test_build_index.py`（自包含，`python tests/test_build_index.py` 直接跑）

**Interfaces:**
- Produces: `parse_index(text) -> list[dict]`（字段：num, citation, date, status, obsoletes, obsoleted_by, updates, updated_by, doi）；`write_shards(entries, outdir, selection_nums)`；`write_stats(entries, outdir)`
- 后续任务以 `python tools/rfc/build_index.py --index data/rfc/rfc-index.txt --out knowledge/rfc/index [--selection knowledge/rfc/SELECTION.md]` 调用

- [ ] **Step 1: 写失败测试**（fixture 覆盖：普通条目、跨行条目、Not Issued、无 DOI 老条目）

```python
# tools/rfc/tests/test_build_index.py
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from build_index import parse_index, MAIN_SECTIONS

FIX = """~~~~
RFC INDEX
~~~~

0001 Host Software. S. Crocker. April 1969. (Format: TXT=...) (Status: UNKNOWN)

0016 Not Issued.

793 Transmission Control Protocol. J. Postel.
   September 1981. (Format: TXT=...) (Obsoletes: RFC0761)
   (Status: STANDARD) (DOI: 10.17487/RFC0793)
"""

def test_parse():
    es = parse_index(FIX)
    assert len(es) == 3
    e1, e2, e3 = es
    assert e1['num'] == 1 and e1['date'] == 'April 1969'
    assert e2['num'] == 16 and e2['status'] == 'NOT ISSUED'
    assert e3['num'] == 793 and e3['obsoletes'] == 'RFC0761'
    assert e3['status'] == 'STANDARD' and e3['doi'] == '10.17487/RFC0793'
    assert 'Transmission Control Protocol' in e3['citation']
    print('test_parse OK')

if __name__ == '__main__':
    test_parse()
```

- [ ] **Step 2: 跑测试确认失败**：`cd tools/rfc && python tests/test_build_index.py` → ImportError/ModuleNotFoundError
- [ ] **Step 3: 最小实现**：`parse_index` 逐行状态机（行首数字=新条目，缩进行=续行）；元数据用 `\((Label):\s*([^)]*)\)` 抽取；date 用 `([A-Z][a-z]+ \d{4})\.$` 从去括号后的题录尾部抽；`write_shards` 每 500 号一分片（0001–0500…），表格列 `# | 题录 | 状态 | 谱系 | 深度`（谱系=Obs→n / ←n 缩写；深度列在编号∈selection_nums 时输出 `[解析](../analysis/rfcXXXX-slug.md)` 链接，slug 由 SELECTION 行取）；`write_stats` 输出状态分布/年代分布/总数对账
- [ ] **Step 4: 跑测试通过**
- [ ] **Step 5: 全量运行 Task 2 并提交**（与 Task 2 合并 commit）

### Task 2: L0 全量落地 + 对账

**Files:**
- Create: `knowledge/rfc/index/INDEX-*.md`（~21 分片）+ `stats.md` + `index.jsonl`
- Consumes: Task 1 脚本

- [ ] **Step 1: 生成**：`python tools/rfc/build_index.py --index data/rfc/rfc-index.txt --out knowledge/rfc/index`
- [ ] **Step 2: 对账**：分片行数和 == 10035（含 Not Issued）；jsonl `wc -l` == 10035；抽 3 条（1/793/10065）人工比对字段
- [ ] **Step 3: Commit**：`git add tools/rfc knowledge/rfc/index && git commit -m "feat(rfc-layer): L0 全量索引 10035 条落地"`

### Task 3: 精选清单（T 加权 ~480）

**Files:**
- Create: `tools/rfc/build_selection.py`（内嵌策展谱系表 FAMILIES）
- Create: `knowledge/rfc/SELECTION.md`（生成物）

**Interfaces:**
- FAMILIES 数据模式：`(t_tag, 家族名, [(编号, 一句理由), ...])`；t_tag ∈ {通用,T1..T8,时代}
- 校验：编号不在索引 → exit 1 列错号；配额偏差 >15% → exit 1
- 产出：SELECTION.md 按域分节表格（编号|题录|理由|analysis 文件名 slug），头部汇总配额表

- [ ] **Step 1: 编写脚本骨架 + 校验逻辑**（读 index.jsonl，不重复解析）
- [ ] **Step 2: 策展 FAMILIES 表**——按 spec 配额填入谱系（每域：根+关键中间+现行叶；代表样例：T1 `793,1122,1122,9293,6298`；T2 `896,2001,2581,5681,3168,8312,9000`；T5 `2246,4346,5246,8446,9325,2401,4301,7296`；T6 `1155,2578,4741,6241,6020,7950,8040`；时代 `1,1000,2324,1149,3251,9700` 等，执行时补满至配额）
- [ ] **Step 3: 生成 SELECTION.md，过校验**（编号全存在、配额 ±15%）
- [ ] **Step 4: 重建 L0 带`深度`列链接**：重跑 build_index --selection
- [ ] **Step 5: Commit**

### Task 4: L1 验收器（TDD）

**Files:**
- Create: `tools/rfc/verify_analysis.py`
- Test: `tools/rfc/tests/test_verify_analysis.py`

**Interfaces:**
- `parse_analysis(path) -> dict`（num, t_tag, hanzi_count, sections, slug_ok）
- CLI：`python tools/rfc/verify_analysis.py [--dir knowledge/rfc/analysis] [--summary]`；任何文件不达标或编号∉SELECTION → exit 1

- [ ] **Step 1: 失败测试**：构造 tmp 好/坏文件（坏例：字数 1999、缺"实践速查"节、文件名不规范）断言 parse 结果
- [ ] **Step 2: 确认失败**（模块不存在）
- [ ] **Step 3: 实现**：汉字数统计 = 剔除元信息块（首个 `---` 前）与 ``` 围栏代码块后的 `[\u4e00-\u9fff]` 计数；节齐全 = 七节标题 regex 命中；T 标签 = 元信息块 `T[1-8]|通用|时代`
- [ ] **Step 4: 测试通过；空 analysis/ 目录时 --summary 输出 0 并 exit 0**
- [ ] **Step 5: Commit**

### Task 5: README 骨架 + 接力台账

**Files:**
- Create: `knowledge/rfc/README.md`（层定位/目录导航/接力状态表：目标480·已完成0·游标=批1起点）
- Modify: `PROGRESS.md`（新增"RFC 解析层"台账节）

- [ ] **Step 1: 写两文件** — [ ] **Step 2: Commit**

### Task 6: L1 首批前 10 篇（基座脊柱）

精选编号（批 1 全 20 篇的一部分）：`1, 768, 791, 792, 793, 821, 822, 826, 894, 959`

- [ ] **Step 1..N（每篇同构）**：读 `data/rfc/txt/rfc<N>.txt` 原文（大文件优先读全，>150KB 分段）→ 按模板写 `knowledge/rfc/analysis/rfcXXXX-slug.md`（元信息块从 SELECTION/索引取，正文 ≥2000 汉字，引原文章节号，禁注水）
- [ ] **Step 验收**：`python tools/rfc/verify_analysis.py` exit 0
- [ ] **Step Commit**（10 篇一批，限定路径）

### Task 7: L1 首批后 10 篇（现代脊柱）+ 收官

精选编号：`1034, 1035, 1122, 1123, 1812, 2460, 2616, 8200, 9110, 9293`

- [ ] 同 Task 6 流程；验收 exit 0 后 commit
- [ ] **收官五检**：verify exit 0 / 台账更新（20/480，游标=下一批）/ README 状态表刷新 / PROGRESS 更新 / 报告断点与下会话指令

## Self-Review

- 覆盖 spec：三层结构✓（L0 T2、L1 T6/7、L2 留接力）、验收外部化✓（T4 全任务）、接力协议✓（T5/7）、精选算法✓（T3）
- 占位符：Task 3 Step 2 的 FAMILIES 为数据策展交付物，schema+样例已给全，非代码占位
- 命名一致性：parse_index/parse_analysis/write_shards 前后一致；slug 规则两处一致（4 位零填充+kebab）
