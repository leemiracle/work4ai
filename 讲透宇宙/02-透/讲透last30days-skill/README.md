# 讲透 last30days-skill

> mvanhorn/last30days-skill v3.3.2 · 30 天趋势追踪 Claude Code skill（17 路数据源+RRF 融合+LLM 重排聚类）
> 全链完成 2026-11-18 · 本目录=知识产物归档；图谱在仓内 `/usr-data/data2/repos/ai-trending/last30days-skill/.understand-anything/knowledge-graph.json`

## 状态表

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ 1067 节点/1751 边/13 层/15 步 tour | 仓内 `.understand-anything/knowledge-graph.json`（validator 0 issues/0 warnings） |
| fingerprints | ✅ 216 文件基线 @12215841 | 仓内 `.understand-anything/fingerprints.json`（增量更新可用） |
| onboarding | ✅ 5086 字符（不计空格）· 8 节 | `onboarding/ONBOARDING.md` |
| explain | ✅ 6 篇 · 六节结构 · 2034-2203 字符/篇 | `explain/01-06`（pipeline/CLI/planner/schema/fusion/render） |
| 锚终验 | ✅ 210 锚（40 具名+170 裸）0 坏，内容抽验 28 声明 0 失配 | 仓内 `.understand-anything/anchor-verify-report.json` |

## explain 索引

1. `explain/01-lib-pipeline.md` — v3 编排主管道（DEPTH_SETTINGS/429 熔断/Phase 2-3）
2. `explain/02-last30days-py.md` — CLI 入口与宿主协议层（29 旗标/竞品三函数链）
3. `explain/03-lib-planner.md` — LLM 优先查询规划器（确定性护栏/LAW 7 喊话）
4. `explain/04-lib-schema.md` — v3 数据模型全家（SourceItem→Candidate→Cluster→Report）
5. `explain/05-lib-fusion.md` — 加权 RRF 跨源融合（RRF_K=60/URL 归一化/多样性）
6. `explain/06-lib-render.md` — OUTPUT CONTRACT 执行者（徽章/边界/降级横幅/四口径）

## 本轮勘误与钉版（前代理遗留批产物修复实录）

- **4 条悬空边全源码核实后修复**：①batch-2 `normalize.py calls schema.py:to_dict` 为伪边（normalize 无 to_dict 调用），真调用方=last30days.py:137/161，改写 source；②schema.py:175 `to_dict` 节点缺失（真实函数）补节点；③batch-12 `config:.gitattributes/.clawhubignore` 前缀错位改 `file:`；④chrome_cookies.py:277 `extract_chrome_cookies_macos` 节点缺失（cookie_extract.py:251 真调用）补节点+contains/exports 边。
- **file 级覆盖口径**：yml→pipeline、md→document、杂项→config 前缀均算 file 级（去前缀恰等于 filePath 判定），16/16 批全覆盖。
- merge 零丢失（Input=Output=1067n/1751e，无悬空 drop）；tested_by linker 产出 59 个 "tested" 标签。
- 图谱 13 层设计：门面→多宿主封装→CI→skill 本体→CLI/编排→Reddit 七路→X/视频图片社媒→HN/聚合/预测→凭据运行时→数据模型融合→LLM 平面→渲染投递→测试 fixtures（220 file 节点全集恰归一层，validator 强校验通过）。

## 命令速查

```bash
# 全量验证批产物（可复跑）
python3 /usr-data/data2/repos/ai-trending/last30days-skill/.understand-anything/validate_batches.py
# 锚终验
python3 /usr-data/data2/repos/ai-trending/last30days-skill/.understand-anything/anchor_verify.py
# 图谱独立校验
node ~/ai/pipeline-bin/understand/ua-inline-validate.cjs \
  /usr-data/data2/repos/ai-trending/last30days-skill/.understand-anything/knowledge-graph.json /tmp/l30d-val.json
```
