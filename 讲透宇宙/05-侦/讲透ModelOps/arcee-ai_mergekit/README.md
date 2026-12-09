# arcee-ai/mergekit 知识单元（2026-11-28，commit 0f1423ec，v0.1.5）

模型合并工具库（原 cg123/mergekit，现归 Arcee AI）：YAML 配方 → 20 个合并方法（Linear / TIES / DARE / Task-Arithmetic 族 / SLERP / NuSLERP / Multi-SLERP / Karcher / Model Stock / Nearswap / Arcee Fusion / Passthrough / RAM / RAMPlus-TL …）→ 任务图执行 → HF 风格落盘＋模型卡；另有 tokensurgeon（token 外科）、MoE 上变换、evolutionary 合并、多阶段合并、LoRA 抽取等 CLI。本地克隆 `/usr-data/data2/aiplus/model-ops/repos/arcee-ai/mergekit`。

| 层 | 状态 | 位置 |
|---|---|---|
| DeepWiki | ✅ 33 页（B 阶段抓取，上游快照） | `deepwiki/`（`INDEX.md` ＋ `_coverage-check.md` ＋ `wiki_full.md`） |
| understand 图谱 | ✅ 517 节点 / 1052 边 / 15 层 / 16 步 tour，validator 0 issues 0 warnings，fingerprints 95 文件 | 本地克隆 `/usr-data/data2/aiplus/model-ops/repos/arcee-ai/mergekit/.understand-anything/knowledge-graph.json`（同目录 `validate-report.json` / `fingerprints.json` / `onboard-input.json` / `NOTES-DIGEST.md`（0 条——批产物无 notes 字段）；intermediate 已清，只留 `scan-result.json`） |
| ONBOARDING | ✅ 8 节（不计空格 8626 字符） | `onboarding/ONBOARDING.md` |
| explain | ✅ 8 篇（8181–14452 不计空格字符，各 6 节） | `explain/explain-0N-*.md`：01 项目门面与配方语言 · 02 主干链路（YAML→合并模型）· 03 方法框架与数值契约 · 04 方法内核全家福 · 05 架构定义与 tokenizer 对齐 · 06 token 外科 tokensurgeon · 07 MoE 上变换与进化式合并 · 08 CLI 脚本层与 model card |

节点构成：function 321 / class 101 / file 91 / config 2 / document 2；边构成：contains 422 / calls 289 / imports 288 / inherits 34 / configures 11 / documents 8；悬空边 0。

验收（2026-11-28 主会话独立复核）：
- **行号锚三格式全查**。`文件:行` 锚 323 个（ONBOARDING 38 ＋ explain 285）`anchor_verify.py` 全界内；`标识符 :行` 内联锚 472 个逐个回源码做内容核验（456 个在引用行段内命中标识符，16 个人工整行核对全中）；裸 `:行` 锚 705 个抽验 36 处全中。
- **机械全界内 ≠ 锚对**：对 `文件:行` 锚再做「同一句里的标识符是否出现在引用行段」漂移审查，46 个可疑项整行回源，**纠正 5 处行号**（`merge.py:33`→`:42` 两处，`get_architecture_info` 的调用点不在签名行；`merge_methods/__init__.py:5`→`:4`；`README.md:85-91`→`pyproject.toml:46/:49/:47` 两处，CLI 入口表在 pyproject 不在 README 的 Community Tools 节）。这是本线第一次把内联/裸锚纳入验收——新写的 DOCS 任务书应要求两种格式都自检。
- 语义门：批阶段摘要行号漂移 63 处纠正（见 `../PROGRESS.md` 23:0x 段落之前的记录）；`imports_truth.py` MISSING 0，自有 AST 复核 `/tmp/_imp_truth2.py` 全支持。

## 精讲里钉下的源码级坑（择要，均 `nl -ba` 口径）
- **README 方法表漏两个新方法**：`README.md:344-358` 的 15 行表没有 `ram` / `ramplus_tl`，而 `mergekit/merge_methods/registry.py:19` 已导入注册——YAML 里直接写方法名可用。
- **tokensurgeon 三处潜在 bug**：john_hewitt 非 PD 降级分支 `len(num_new_tokens)`（`scripts/tokensurgeon.py:274`，对 int 取 len）；STB 方法把 options 对象传给 `k: int` 形参（`tokensurgeon.py:466-474` ↔ `tokensurgeon/token_basis.py:75`）；`estimate_pos_id_best` 的择优逻辑在提前 return 之后是死代码（`rope_helpers.py:193-235`）。另 CLI 默认 omp 与 Options 默认 common_interpolation 不一致（`:590` vs `:88`）；`trust_remote_code=True` 在 `:511`/`:516` 硬编码。
- **入口名三坑**：`mergekit-multi` 的 click 命令名是 `mergekit-multimerge`（`pyproject.toml:51` vs `scripts/multimerge.py:63`）；`bakllama` 入口无 `mergekit-` 前缀（`pyproject.toml:45`）；`fill_missing_params.py` 无安装入口（只能 `python -m`/直接跑）。
- **multimerge 的 lazy 短路**只查中间文件存在不查完整性（`multimerge.py:40-49`）——中断后重跑先清可疑中间目录。
- **evo 的 monkeypatch 没有卸载机制**且 patch 的是 lm_eval 类本身（`evo/monkeypatch.py:12-13/31` 的 `_monkey_patched` 哨兵只防重复打补丁）——同进程后续 lm-eval 评估都会被影响；`tqdm_ray` 那个补丁在 `actors.py:74` 被注释掉未启用。
- **evolve 的 None 分数脆弱点**：评估失败返回 `{"score": None}`（`evo/actors.py:104/263`），`parallel_evaluate` 只在 wandb 分支过滤 None（`scripts/evolve.py:327`），非 wandb 路径 `-x["score"]` 遇 None 会炸。
- **两代 org 并存**：`pyproject.toml:38` repository 仍指旧 org `cg123/mergekit`，模型卡模板 `card.py:20` cg123 vs `:46` arcee-ai——上游文档债，别当 fork 证据。
- **实验残留**：`tokensurgeon/omp.py` 的 `batch_mp_resets :117-199` 全仓零调用方（`__init__` 不导出）。
- **merge.py 收尾会删合并目录**：架构声明了 `post_fill_parameters` 时，`copy_and_fill_missing_params` 补齐缺参后 `shutil.rmtree(out_path)`（`mergekit/merge.py:152`）——fill 工具写到别处，原目录被清。
