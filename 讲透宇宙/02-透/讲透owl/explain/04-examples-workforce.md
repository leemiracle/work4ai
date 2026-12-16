# examples/ 六入口：Workforce 编排范式的最小可用样本

## ① 角色定位

`examples/` 是 owl 仓的第二条编排主线入口。主线 `owl/run.py` 走 OwlRolePlaying 双 agent 社会（用户 agent 出指令、助手 agent 干活），而本目录的 `run.py`（238 行）演示的是 camel 框架的另一种编排范式——**Workforce**：一个任务分解协调器 + 一池专职工人的多 agent 协作结构。`run.py:32` 的 `from camel.societies import Workforce` 与 `run.py:34` 的 `from owl.utils import DocumentProcessingToolkit` 划清了边界：编排骨架来自 camel 上游，owl 的贡献是文档处理工具箱。目录里另有五个兄弟入口（run_claude/run_deepseek/run_groq/run_qwen/run_vllm，合计 1499 行），它们的唯一使命是证明这套 Workforce 拓扑可以整体搬迁到不同模型平台。

## ② 内部结构

`run.py` 由三个纯函数装配而成。`construct_agent_list()`（`run.py:45`）先造六个模型实例（`run.py:46-80`，全部 OPENAI 平台 + GPT_5_2 + temperature 0，分别预留给 web/文档/推理/图像/浏览/规划六类用途），再装配七个工具箱（`run.py:82-94`）：SearchToolkit、带模型的 DocumentProcessingToolkit、ImageAnalysisToolkit、`sandbox="subprocess"` 的 CodeExecutionToolkit、FileToolkit、ExcelToolkit，以及 `headless=False` 且内嵌两个子 agent 模型的 BrowserToolkit。随后产出三个专职 ChatAgent——Web Agent（`run.py:96`，系统提示足足 19 行，`run.py:117-123` 挂载 duckduckgo/wiki 搜索、文档抽取与浏览器全家桶）、Document Processing Agent（`run.py:126`）、Reasoning Coding Agent（`run.py:137`，写码必须真执行的强指令），最后以三个 dict 的列表返回（`run.py:147-169`）。`construct_workforce()`（`run.py:173`）另造 task_agent（"decompose tasks"）与 coordinator_agent（"assign tasks"，`run.py:190-198`），在 `run.py:200-204` 组装成 Workforce，再把三个工人用 `add_single_agent_worker` 循环注册进去（`run.py:208-212`）——注册时传的是 description 字段，协调器只看描述不见系统提示。

## ③ 外部连接

向上依赖 camel 的三层 API：`camel.models.ModelFactory`（模型工厂）、`camel.agents.ChatAgent`（工人本体）、`camel.societies.Workforce`（编排器），以及 `camel.tasks.task.Task`（`run.py:30`）作为任务载体。横向依赖 owl 自己的 `DocumentProcessingToolkit`（PDF/docx/音视频统一入口）。向下连接外部世界的是七个工具箱：搜索引擎 API、本地 subprocess 沙箱、文件系统、真实浏览器（BrowserToolkit 内部还自带 planning/browsing 两个子 agent）。环境侧通过 `owl/.env`（`run.py:39-40`）注入密钥，`run.py:118` 被注释掉的 `search_google` 就是缺 Google API key 时的降级痕迹。

## ④ 数据流

`main()`（`run.py:217`）从 `sys.argv[1]` 或默认任务出发（`run.py:220` 的默认任务是"用浏览器工具统计 owl 仓的 star/fork 数并写 Python 文件画图后执行"——一个自指的演示），包装成 `Task(content=...)`（`run.py:225`）后交给 `workforce.process_task(task)`（`run.py:231`）。此后控制权进入 Workforce 内部循环：协调器读任务拆子任务、按 description 挑工人、工人用自己的工具链执行并返回结果、失败可再分解，最终 `processed_task.result` 被打印（`run.py:234`）。整条数据流对调用方只剩一进一出，中间的多轮调度全部封装。

## ⑤ 设计决策

五兄弟入口是 **ModelFactory 平台抽象可移植性的活体实证**：同一份拓扑，run_claude.py 整体切到 ANTHROPIC/CLAUDE_OPUS_4_6（`run_claude.py:58-59`），run_deepseek.py 切 DEEPSEEK_CHAT，run_qwen.py 用字符串 `model_type="qwen3.5-plus"`（`run_qwen.py:59`），run_vllm.py 则走 `OPENAI_COMPATIBLE_MODEL` + `url=api_url`（`run_vllm.py:82-84`），自托管端点从 `VLLM_API_URL` 环境变量读取、默认 `http://localhost:8000/v1`（`run_vllm.py:77`）。细节处见调校：run_groq 把协调器降级到 GROQ_LLAMA_3_1_8B、工人保留 70B（`run_groq.py:186-187`）——分解派单是低难度任务用小模型的成本意识。但**六份近重复代码没有抽公共层**是明确的工程债：换一次工具组合要改六个文件，deepseek 版已经漂移（工人模型从六个缩到三个），再不收敛会持续分叉。

## ⑥ 新人提示

读这份样本时记住三件事：一，工人能力 = 系统提示 + 工具列表 + description 三件套，协调器只认第三件，所以 `run.py:149-165` 三个 dict 里 description 的措辞直接决定派单质量；二，`headless=False`（`run.py:91`）意味着跑起来会弹真浏览器，服务器上要改 True；三，想换模型优先拷 run_vllm.py 改环境变量而不是改 run.py——这是六兄弟里唯一不动代码就能换端点的入口。
