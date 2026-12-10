# OpenRLHF/OpenRLHF 知识单元（2026-11-28，commit 2649449）

RLHF / RLAIF 训练与推理框架（Ray ＋ DeepSpeed ＋ vLLM ＋ HuggingFace）：SFT / RM / PPO / DPO / GRPO / KTO 全家桶，另有多轮 agent 训练线与 RM / 模型 serving。本地克隆（软链仓，就地钉 commit）`/usr-data/data2/aiplus/rl/repos/OpenRLHF/OpenRLHF`。

| 层 | 状态 | 位置 |
|---|---|---|
| DeepWiki | ✅（上游快照，B 阶段复用既有产物） | `../../讲透RL/OpenRLHF_OpenRLHF/deepwiki/`（46 个文件） |
| understand 图谱 | ✅ 395 节点 / 673 边 / 15 层 / 16 步 tour，validator 0 issues 0 warnings，fingerprints 67 文件 | 本地克隆 `/usr-data/data2/aiplus/rl/repos/OpenRLHF/OpenRLHF/.understand-anything/knowledge-graph.json`（同目录 `NOTES-DIGEST.md` 收 8 条批阶段甄别笔记；intermediate 已清，只留 `scan-result.json`） |
| ONBOARDING | ✅ 8 节（不计空格 12461 字符） | `onboarding/ONBOARDING.md` |
| explain | ✅ 8 篇（7030–9633 不计空格字符） | `explain/explain-0N-*.md`：01 总览与打包 · 02 CLI 入口与数据集 · 03 模型 · 04 单线 trainer 与 serving · 05 DeepSpeed 与 utils · 06 PPO trainer 与 ppo_utils · 07 Ray / vLLM 引擎与 PPO actors · 08 agent 框架与示例 |

验收（2026-11-28 主会话独立复核）：371 个行号锚全部界内（`anchor_verify.py`，ONBOARDING 79 ＋ explain 292），裸 `L` 锚 0，explain 六节 × 8 篇 ＝ 48 节齐全；另抽 18 条源码级结论回源码整行核对全中。最重的坑见上级 `../UNDERSTAND.md`。

## 精讲里钉下的源码级坑（择要）
- **README 顶部推荐的是另一个框架**：`README.md:35` 横幅推荐 NVIDIA Molt——读文档时别当成本仓组件。
- **`serve_rm` 只能 `python -m` 起**：`app = FastAPI()` 建在 `__main__` 里（`openrlhf/cli/serve_rm.py:126`，守卫 `:74`，`uvicorn.run` `:137`），没有模块级 `app`。
- **多轮 gem 示例按原样跑不起来**：`examples/python/agent_func_gem_multiturn.py:49` 是 `async def __init__`（实例化即 `TypeError`），`:37-42` 的 `TEMPLATE_FACTORY` 整段注释且引用全文件未定义的 `apply_code_template`。
- **assert 文案与真实 flag 名不符**：`openrlhf/cli/train_ppo_ray.py:720-724` 文案写 `--remote_rm_url` / `--agent_func_path`，真实参数是 `--reward.remote_url`（`:80`）/ `--train.agent_func_path`（`:79`）。
- **vLLM 侧扩展点全是字符串挂载**：`openrlhf/trainer/ray/vllm_engine.py:267` 用点分字符串挂 `WorkerWrap`，agent 线用 `.py` 路径 `importlib` 加载——静态图上看不到常规 import 边。
- **import 卫生是硬约束**：`openrlhf/trainer/__init__.py:1`（及 `trainer/ray/__init__.py:1`）一行注释钉死「不许隐式 import deepspeed」，否则污染 vLLM 进程环境。
- **图谱摘要行号差一**：`onboard-input.json` 的层摘要行号普遍比 `nl -ba` 口径大 1，用前先对齐（本单元锚一律 `nl -ba`）。

## 勘误（2026-12-10）

- 图谱节点摘要里 **1 处文件级行数多计 1**（`requirements.txt` 30→29，批分析工人的计数口径问题）——已就地改正；节点／边数不变（395／673），validator 仍 0/0。
