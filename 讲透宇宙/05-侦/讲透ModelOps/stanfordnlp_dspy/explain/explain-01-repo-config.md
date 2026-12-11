# explain-01 · 仓根配置与说明文档（图谱层 1，5 文件）

## 1. 角色定位

这一层是仓库的「门厅」：五个文件不含任何 Python 运行时代码，却决定了包的身份（`pyproject.toml:9` name="dspy"、`pyproject.toml:11` version="3.3.0b1"）、依赖边界与质量闸门。`README.md`（88 行）是自我描述与引用入口；`pyproject.toml`（188 行）是唯一的构建与工具链配置（没有 setup.py／setup.cfg／Makefile）；`CONTRIBUTING.md`（178 行）给贡献流程与开发环境；`SECURITY.md`（17 行）给漏洞报告通道；`.pre-commit-config.yaml`（24 行）挂两条钩子链。仓根另有 `LICENSE` 与 `uv.lock`，二者未入知识图谱。

## 2. 内部结构

**README.md**：标题即定位——`DSPy: _Programming_—not prompting—Foundation Models`（`README.md:7`）；正文一句话讲清框架做什么：迭代构建模块化 AI 系统、算法优化提示与权重（`README.md:16`）；名字展开 Declarative Self-improving Python（`README.md:18`）。安装两行：`pip install dspy`（`README.md:31`）与从 main 直装（`README.md:37`）。引用部分给九篇论文链接（`README.md:49-57`），权威引用是两段 bibtex——ICLR 2024 的 DSPy 论文与 2022 年的 DSP 前作（`README.md:66-77`）；`README.md:80-87` 还有一段注释掉的历史演进叙述（DSP→DSPy）。文档本体全部外链到 dspy.ai（`README.md:24`），仓库内 `docs/` 目录（未入图）是文档站源码。

**pyproject.toml**：`[build-system]` 用 setuptools（`pyproject.toml:2-3`）。运行依赖 14 项（`pyproject.toml:23-38` 现数），关键三项：litellm>=1.64.0 是全部模型调用的底座；gepa[dspy]==0.1.1 是唯一钉死精确版本的依赖（GEPA 优化器的外部库）；tenacity 的注释明说它是 litellm 的未声明运行时依赖（`pyproject.toml:33`）。可选依赖 9 组（`pyproject.toml:41-68`）：anthropic／weaviate／mcp／langchain／optuna／numpy／litellm 七个单行组加 dev 与 test_extras；dev 组里 litellm 还按平台与 Python 版本写了两个条件变体（`pyproject.toml:58-59`，注释说 uvloop 支持 3.14 后移除条件）。工具链四大块：coverage（branch=true＋omit 列表，`pyproject.toml:81-95`）、pytest（只有一条 filterwarnings，压掉 litellm 的 pydantic 弃用告警，注释列了 litellm 侧五个相关 PR，`pyproject.toml:112-118`）、ruff（line-length 120（`pyproject.toml:128`）、select 十组规则（`pyproject.toml:133-144`）、`ban-relative-imports = "all"`（`pyproject.toml:174-175`）、对 `dspy/__init__.py` 单独放行 I001／E402／F405（`pyproject.toml:184-187`））。发布流程的敏感约定在 `pyproject.toml:6-8`：name 与 version 两行 `=` 两侧不能加空格，因为发布流程按 `#replace_package_name_marker` 这类标记注释做文本替换。

**.pre-commit-config.yaml**：两条链——astral-sh/ruff-pre-commit（rev v0.15.0）只跑 `--fix-only`（`.pre-commit-config.yaml:5-13`）；pre-commit-hooks（rev v5.0.0）五件：check-yaml／check-toml／check-added-large-files（1MB 上限）／check-merge-conflict／debug-statements（`.pre-commit-config.yaml:15-24`）。

**CONTRIBUTING.md**：六步提交流程（开 issue→改码→pre-commit 自动格式化→PR→review→merge），开发环境给 uv（`CONTRIBUTING.md:114-119`：`uv venv --python 3.10`＋`uv sync --extra dev`）与 conda+pip（`CONTRIBUTING.md:143-145`：`conda create -n dspy-dev python=3.10`＋`pip install -e ".[dev]"`）两条路；验证命令是 `uv run pytest tests/predict`（`CONTRIBUTING.md:127`，tests/ 未入图）。`CONTRIBUTING.md:154-176` 是一份对 AI 贡献的显式政策：欢迎 AI 辅助但要求作者理解每一行、披露工具与提示词、自己复现 AI 找到的 bug，并禁止全自动 agent 直接提 PR（`CONTRIBUTING.md:159-162`）。

**SECURITY.md**：不要开公开 issue（`SECURITY.md:5`），走 GitHub 私有漏洞报告（`SECURITY.md:7`），私有通道不可用时备选联系 isaac@dspy.ai（`SECURITY.md:9`）；披露节奏是「先私下修、修完再公开」，明确要求在维护者有机会处置前勿公开披露（`SECURITY.md:17`）。

## 3. 外部连接

- `pyproject.toml:70-73` 的包发现只收 `dspy` 与 `dspy.*`、排除 tests——安装产物与源码树的边界由这条定。
- `pyproject.toml:75-76` 把 `dspy/primitives/*.js`（即 Deno＋Pyodide 沙箱的 runner.js）按 package-data 打进轮子，这是仓里唯一的非 Python 运行时资产。
- `pyproject.toml:121` 的 ruff include 同时列了 tests——lint 范围与打包范围刻意不同。
- README 外链 dspy.ai 文档站与 Discord（`README.md:18`）；CONTRIBUTING 外链 GitHub issue 过滤器（`CONTRIBUTING.md:9-12`：good first issue／help wanted 两个标签清单）。
- classifiers 只有四条（`pyproject.toml:18-21`），其中 `Development Status :: 3 - Alpha` 与 3.3.0b1 的 beta 后缀互相印证——项目自我定位仍是前期版本。
- coverage 的 exclude_lines 列了一批模式排除（`pyproject.toml:97-110`）：repr、raise NotImplementedError、logger、try／except 块等不计入分母，读覆盖率数字时要记得这个口径。
- 层内五文件不被任何 Python 代码 import；它们的「消费者」是构建系统、CI、pre-commit 与人。

## 4. 数据流

这层没有运行时数据流，只有**配置数据流**：发布流水线读 `pyproject.toml:8`／`pyproject.toml:10` 的标记注释替换 name／version；同样的标记体系复制在 `dspy/__metadata__.py:1-4`，运行期 `dspy/__init__.py:53` 导入的版本信息来自后者而非 pyproject——两处版本必须同步改。pre-commit 在 `git commit` 时按 `.pre-commit-config.yaml:11` 的 files 正则筛变更文件交给 ruff `--fix-only` 自动修复，修复产生的 diff 需要开发者重新 stage（`CONTRIBUTING.md:56`）。CI（.github/ 未入图）与 coverage 的 omit 列表（`pyproject.toml:83-95`）共同决定哪些行计入覆盖率。

## 5. 设计决策

- **单一配置文件**：构建、依赖、lint、format、测试、覆盖率全部塞进 pyproject.toml（pre-commit 钩子配置除外），同一类工具没有第二个配置源，降低漂移面。
- **版本钉死的例外**：14 项运行依赖里只有 gepa 钉 `==0.1.1`（`pyproject.toml:37`）——优化器对外部库 API 敏感，其余依赖按语义版本区间走。
- **pre-commit 只修不拦**：ruff 钩子用 `--fix-only`（`.pre-commit-config.yaml:13`），把「拦下来让人改」改成「机器自动改」，配套 `pyproject.toml:150` 忽略 E501（行长度交给 formatter 处理）。
- **已知的不一致**：`.pre-commit-config.yaml:10-11` 的 `types_or` 列了 pyi，但 `files` 正则 `^(dspy|tests)/.*\.py$` 只认 `.py` 结尾的路径——类型存根文件实际不会被 ruff 钩子命中；这是配置之间互相打架的一个活例。
- **对 AI 贡献先立规矩**：`CONTRIBUTING.md:154-176` 用整节写 AI 政策（含对 AI agent 的直接喊话），并强调 MIT 兼容（`CONTRIBUTING.md:174`）。

## 6. 新人提示

- 看版本别去 README——它不含版本号；真源是 `pyproject.toml:11` 与 `dspy/__metadata__.py:4`（两处都是 3.3.0b1）。
- 改 name／version 千万别顺手格式化加空格（`pyproject.toml:6-8` 的警告是认真的，会打断发布替换）。
- 跑测试先看 `CONTRIBUTING.md:127` 的 `uv run pytest tests/predict`（最小冒烟集），全量测试集在 tests/（未入图）。
- 报安全问题走私有通道（`SECURITY.md:7`），别开公开 issue。
- 想贡献先读 `CONTRIBUTING.md:9-12` 的两个标签清单挑小 issue；提交前 `pre-commit run` 手动全量跑一遍（`CONTRIBUTING.md:63`）。
