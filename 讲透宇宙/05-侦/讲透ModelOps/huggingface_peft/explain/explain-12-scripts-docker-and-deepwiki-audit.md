# explain-12 · 运维脚本、Docker 镜像与 DeepWiki 快照审计

> 覆盖图谱层 14＋15＋16 共 52 文件：`scripts/` 10、`docker/` 3、`deepwiki/` 39（35 页＋INDEX/_coverage-check/_structure/wiki_full）。

## 1. 角色定位

前十一层都在 `src/peft/` 里讲适配器怎么算；这三层是仓的「外围设施」——层 14 的十个脚本管 CI 门禁、能力矩阵生成、PR 自动分诊与回归守护（`scripts/check_doc_coverage.py:16`）；层 15 的两套 Dockerfile 管 CPU/GPU 开发镜像（`docker/peft-cpu/Dockerfile:5`）；层 16 的 39 件 DeepWiki 快照是 2026-11-17 抓取的文档镜像，本身是图谱的 `document` 节点、也是「文档说法 vs 源码事实」的对照素材（`deepwiki/wiki_full.md` 7,300 行、35 个 `# Page:` 分隔符）。外围不等于次要：本篇六条勘误全部落在这三层与它们的对照关系上。

## 2. 内部结构

**文档覆盖门禁（check_doc_coverage.py，597 行）。**用 `griffe` 静态解析各模块 `__all__`（`scripts/check_doc_coverage.py:16`），`--inspect` 才导入包读运行时 `__all__` 兜底（`scripts/check_doc_coverage.py:22`）；扫 `docs/`（未入图）四路正则（autodoc/行内代码/标题/代码块），有未覆盖符号即 `return 1` 作 CI 门禁（`scripts/check_doc_coverage.py:593`）。`griffe` 依赖在 `setup.py:26` 的 quality extras 显式声明。

**能力矩阵生成（generate_method_capabilities.py，769 行）。**对全部注册方法跑 13 类检查（`scripts/generate_method_capabilities.py:666` 的 `TASK_CLASSES`）。两个设计点：`MergeTask`（`scripts/generate_method_capabilities.py:483`）静态查 merge 覆写＋动态 `torch.allclose(atol=1e-4)`（`scripts/generate_method_capabilities.py:522`），探针失败仍按静态信号报 True；`PaperLinkTask`（`scripts/generate_method_capabilities.py:624`）对多于一个不同 URL 判歧义跳过——宁缺勿错。结果写文件而非 stdout，注释明言防 BOFT 编译 CUDA 扩展时 ninja 输出污染 JSON（`scripts/generate_method_capabilities.py:762`、`scripts/generate_method_capabilities.py:763`）。

**PR 自动分诊（triage_prs.py，380 行）。**强制 PR 关联已获批的 issue/discussion，四路豁免（maintainers/allowed_users/HF 公共成员/allowed_organizations，`scripts/triage_prs.py:245`）；公共请求剥 Authorization 且 `allow_redirects=False`（`scripts/triage_prs.py:110`）；错误信息经 `repr(error).replace("::", ": :").replace("##[", "# #[")` 转义新旧两代 Actions 命令定界符、堵日志注入（`scripts/triage_prs.py:357`）。

**回归守护与杂项（其余七件）。**`launch_notebook_mp.py` 47 行，docstring 钉版守护「PEFT 过早 import bitsandbytes 初始化 CUDA → fork 子进程 RuntimeError」（`scripts/launch_notebook_mp.py:16`）；`evaluate-lora-conversion.py` 三处口径瑕疵：取 `memory_reserved(0)` 非峰值口径（`scripts/evaluate-lora-conversion.py:89`）却打印 Max CUDA Memory Reserved（`scripts/evaluate-lora-conversion.py:91`），且 f-string 内混用多余 `.format()`（`scripts/evaluate-lora-conversion.py:92`）；`ci_clean_cache.py` 按最后访问时间清缓存、`convert-bone-to-miss.py` 转 Bone checkpoint、`log_reports.py`、`stale.py`、`train_memory.py` 为配套小工具。

**Docker 两镜像。**`docker/peft-cpu/Dockerfile` 46 行，**两处注释与实际相反**：首行写 `# Builds GPU docker image of PyTorch`（`docker/peft-cpu/Dockerfile:1`）但 pip 列表无任何 torch/CUDA 轮子、目录名 `peft-cpu` 佐证 CPU 镜像；`docker/peft-cpu/Dockerfile:2` 声称 multi-staged 但全文仅 `docker/peft-cpu/Dockerfile:5` 一个 `FROM`；`docker/peft-cpu/Dockerfile:21-22` 注释称「改用 direct torch wheel」实际从未安装。`transformers/accelerate/peft[test]` 全部 `git+https` 直装主分支（`docker/peft-cpu/Dockerfile:33`、`docker/peft-cpu/Dockerfile:35`）——镜像内容每天随上游漂移。`docker/peft-gpu/Dockerfile` 89 行同款首行注释（此处是对的）。`docker/README.md:6` 把 compiled 拼成 `complied`。

**DeepWiki 快照（39 件）。**结构：`INDEX.md` 入口＋`_structure.txt` 章节树＋`_coverage-check.md` 抓取对账＋35 个分页＋`wiki_full.md` 全文汇总。它们以 `document` 节点入图，`documents` 边按「页面文本出现 ∧ 目标文件在图内」建立——`1.2-documentation-site.md` 源文件全在 `docs/` 与 `.github/workflows/`（均未入图）故零边。

## 3. 外部连接

- **六条 DeepWiki 勘误核对清单**（页锚＋本地源码锚成对，全部过本地源码）：
  1. Python 版本滞后：`deepwiki/6.1-installation-and-setup.md:86` 写 3.9+、`deepwiki/6.1-installation-and-setup.md:90` 写 >=3.9（快照页忠实转述滞后的 `docs/source/install.md`，未入图）——本地 `setup.py:67` 实证 `python_requires=">=3.10.0"`、`pyproject.toml:7` ruff `target-version = "py310"`。
  2. `infer_device` 漏 `mlu`：`deepwiki/6.2-testing-framework.md:148` 列 CUDA/MPS/XPU/NPU/CPU——本地 `src/peft/utils/other.py:95` 实有 `mlu_available = is_mlu_available()`、`src/peft/utils/other.py:149` 实有 `elif mlu_available:` 分支。
  3. MiSS 全称：`deepwiki/3.4-other-adapter-methods.md:248` 写 Minimal Subspace Search——本地 `src/peft/tuners/miss/model.py:40` 竟写 Householder reflection adaptation（上游抄 `HRAModel` docstring 忘改）；论文 2409.15371 与仓内文档实为 Matrix Shard Sharing。三方三个说法。
  4. HRA 全称与类名双错：`deepwiki/3.4-other-adapter-methods.md:249` 写 High-Rank / Hierarchical Residual Adaptation 与 `HraLayer`——本地 `src/peft/tuners/hra/model.py:26` 实为 Householder reflection adaptation (HRA)、类名 `src/peft/tuners/hra/layer.py:28` 实为 `HRALayer`。
  5. HiRA 全称：`deepwiki/3.4-other-adapter-methods.md:255` 写 Hierarchical residual adapter——本地 `src/peft/tuners/hira/config.py:31` 实为经 Hadamard 乘积实现的高秩适配。
  6. `wiki_full.md` 围栏内伪一级标题：7,300 行含 21 处代码块围栏内 `# ` 开头的注释行（如 `deepwiki/wiki_full.md:231`、`deepwiki/wiki_full.md:478`）——按行首 `# ` 切分必误判页边界。
- **Makefile 与 pyproject 联动**：`Makefile:23` 起 9 个 GPU 目标（examples/core×单多卡×bnb 八目标＋`Makefile:39` 的 `tests_common_gpu`，排除 gemma 防 `torch.compile` 副作用）；`Makefile:66` 的 `tests_training` 含 10 条 `accelerate launch`（deepspeed/fsdp/fsdp2/tp × 4bit/8bit）。ruff 0.16.4 由 `setup.py:25`、`pyproject.toml:10`（`required-version = "==0.16.4"`）与 `.pre-commit-config.yaml`（未入图）三处钉死；`pyproject.toml:27-40` ignore 14 条；`pyproject.toml:63-68` 把 transformers 弃用告警升为 error；`pyproject.toml:1-4` 的 black 配置仅供 hf-doc-builder。
- **requirements.txt 与 AGENTS.md**：15 包全无版本约束且含 `peft` 自身（`requirements.txt:6`）；`AGENTS.md:13` 纯代码 agent PR 不允许、`AGENTS.md:36` `@peft-triage approved` 是自动分诊凭证——`AGENTS.md` 与 `CLAUDE.md` 均为指向 `.ai/AGENTS.md` 的符号链接。

## 4. 数据流

CI 侧：PR 开出 → triage_prs.py 核豁免与获批状态（`scripts/triage_prs.py:357` 转义后输出）→ 质量检查跑 ruff 0.16.4 与 check_doc_coverage.py（未覆盖符号返回 1 拦截，`scripts/check_doc_coverage.py:593`）→ GPU 目标按 Makefile 分层跑。发布侧：setup.py 定义 extras（quality 含 griffe，`setup.py:26`）与 `python_requires>=3.10.0`（`setup.py:67`）。镜像侧：peft-cpu 从 miniconda3 基础镜像起（`docker/peft-cpu/Dockerfile:5`）装 git+ 直装的三件套（`docker/peft-cpu/Dockerfile:35`）。知识侧：deepwiki 快照是只读镜像，`documents` 边把页内提到的源码文件挂进图谱——消费它的正确姿势是「页锚＋源码锚」成对引用，单引页内说法必须注快照口径。

## 5. 设计决策

- **静态优先、运行为辅**：覆盖门禁默认 griffe 静态解析（`scripts/check_doc_coverage.py:16`）、能力矩阵探针失败回退静态信号——外围工具的设计哲学是「不因环境抖动误报」，与测试断言的严格性形成互补。
- **stdout 是危险通道**：能力矩阵写文件规避 ninja 污染（`scripts/generate_method_capabilities.py:762`）、triage 转义 Actions 定界符（`scripts/triage_prs.py:357`）——CI 环境里任何进 stdout 的外部输出都可能被日志系统解释。
- **git+ 直装的漂移换新鲜**：两套镜像都从 GitHub 主分支直装（`docker/peft-cpu/Dockerfile:33`），换来「每天最新」也换来「不可复现」——注释还停留在旧的构建方案（`docker/peft-cpu/Dockerfile:1`）。
- **快照的信任等级分层**：源码 > 论文／仓内文档 > DeepWiki 快照，三方冲突时源码是唯一裁判——本篇六条勘误里 MiSS 三重罗生门（快照 Minimal Subspace Search / 源码 docstring Householder 残留 / 论文 Matrix Shard Sharing）是最好的教学案例：文档链每一环都可能抄错。
- **已知缺陷清单**：evaluate-lora-conversion.py 的口径与格式三连（`scripts/evaluate-lora-conversion.py:89`）；docker/README.md:6 拼写；peft-cpu 注释两处反实。

## 6. 新人提示

上手顺序：先读 `Makefile` 认测试分层（GPU 九目标＋training 十命令），再读 `pyproject.toml` 认质量约束（ruff 三钉 0.16.4、弃用告警即 error），最后用 `scripts/generate_method_capabilities.py` 的产出反查各方法能力面——它就是仓的「方法×功能」对照表。想给仓提 PR：先过 `AGENTS.md:13` 的人类理解要求、在 issue 拿 `@peft-triage approved`（`AGENTS.md:36`）。想本地复现文档检查：quality extras 装好后跑 check_doc_coverage.py，看它返回的未覆盖符号清单。想读 DeepWiki 快照：从 `deepwiki/INDEX.md` 进、按 `_structure.txt` 的章节树走，遇到版本号/类名/方法全称先过本篇六条勘误清单再引用；切分 `wiki_full.md` 用 `# Page:` 而不是行首 `# `（`deepwiki/wiki_full.md:231` 的教训）。三个坑位提醒：peft-cpu 镜像注释是 GPU（`docker/peft-cpu/Dockerfile:1`）别被带偏；`requirements.txt` 里那个 peft 是自引用不是漏写；`evaluate-lora-conversion.py` 的 Max CUDA Memory Reserved 不是峰值口径（`scripts/evaluate-lora-conversion.py:91`）。
