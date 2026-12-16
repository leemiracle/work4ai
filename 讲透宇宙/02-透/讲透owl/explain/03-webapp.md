# webapp.py：Gradio 单文件演示层与它的执行契约断裂

## ① 角色定位

`owl/webapp.py`（1328 行，仓内最大单文件）是 owl 的网页演示门面：一个 Gradio 单文件应用，把多 agent 社会包装成"输入问题→选模块→看对话记录"的浏览器体验，自述 beta 仅供演示（`webapp.py:879`）。姿态克制：零 agent 装配逻辑，能力全靠动态导入 `examples/` 入口复用。但它也是仓内近重复之最：与 `webapp_zh.py`（1291 行）/`webapp_jp.py`（1319 行）/`webapp_backup.py`（803 行）构成 4741 行四兄弟。源码核实更揭示：当前 HEAD 上其**运行功能整体不可用**（见⑤）——一块示例重构前时代的界面化石。

## ② 内部结构

五大块。日志系统：`setup_logging()`（`webapp.py:33`）把根 logger 接文件（`logs/gradio_log_*.txt`，:41）与控制台；后台线程 `log_reader_thread`（:84）seek 到文件尾（:89）逐行轮询（:97 每 0.1s）入 `LOG_QUEUE`；`get_latest_logs`（:102）只保留含 `camel.agents.chat_agent - INFO` 的行（:156-160），用正则从日志文本里反向解析出消息数组（:191-193），失败再降级到 python dict 字面量正则（:210-223），去重后格式化成 🙋/🤖 对话块（:172-186）。模块注册表：`MODULE_DESCRIPTIONS`（:244）15 条描述，下拉框 `module_dropdown`（:1100）以它为选项源（:1101）、默认值 "run"（:1102），`update_module_description`（:439）联动刷新描述框（:1108）。执行器：`run_owl`（:318）是七步流水（见④）。环境变量管理器：`init_env_file`（:448）以 `DEFAULT_ENV_TEMPLATE`（:264）播种 .env；`load_env_vars`（:458）按三层优先级 System < .env file < Frontend 合并（:487-497）；`is_api_related`（:588）按关键词表（:598-613）筛 API 变量、`get_api_guide`（:619）配取 key 链接；`save_env_table_changes`（:671）差集删除（:751-757）。UI 装配：`create_ui()`（:781）内嵌约 200 行 CSS（:884-1086），`process_with_live_logs`（:805）后台线程+每秒 yield。

## ③ 外部连接

顶部 `from utils import run_society`（`webapp.py:15`）不是包导入，要求从 `owl/` 目录启动——脚本直跑时代痕迹。向 Gradio 交出界面（:17，:870 `gr.Blocks`，:1305-1312 `app.queue()` + `app.launch`）。与 examples/ 的耦合是本文件的存在意义：`module_path = f"examples.{example_module}"`（:356）+ `importlib.import_module`（:359）按名加载，:347 白名单。与 .env 双向读写（`set_key`/`unset_key`，:522/:573）。最深的暗依赖是对 camel 日志格式的正则耦合：对话记录完全建立在 camel `chat_agent` INFO 行格式（"processed these messages: [...]"，:191-193）之上——上游改一行日志措辞，前端对话区立即失明。

## ④ 数据流

点击 Run（:1248-1252）进入 `process_with_live_logs`（:805）：`clear_log_file`（:810）清场，后台线程跑 `run_owl`（:815-827，记入 `CURRENT_PROCESS` :826），主线程 `while bg_thread.is_alive()` 每秒 yield 日志快照（:830-841），结束后取三元组按状态着色收尾（:844-861）。`run_owl` 内部七步：`validate_input` 拒空（:331）→ `load_dotenv` 装环境（:341）→ 白名单（:347）→ 动态导入（:356-359）→ `hasattr(module, "construct_society")` 契约检查（:377-378）→ `module.construct_society(question)` 建社会（:390-391）→ `run_society(society)` 拿 `(answer, chat_history, token_info)`（:403-404）。token 报告有防御：`isinstance(token_info, dict)` 不符则置空 dict（:415-416），再拆 completion/prompt 求和（:418-420），拼成千分位字符串返回（:426-429）。日志侧线与之并行：INFO 写文件→轮询入队→`get_latest_logs` 解析→前端每秒刷新。

## ⑤ 设计决策

两个重磅勘误（全部源码实证）。**其一，模块注册表与现实脱节**：`MODULE_DESCRIPTIONS`（:244）列 15 条，而 `examples/` 实际只有 6 个入口（run/run_claude/run_deepseek/run_groq/run_qwen/run_vllm），交集仅 run/run_claude/run_groq 三个——run_mini/run_gemini/run_mistral/run_ollama 等 12 条是已删模块的幽灵条目（选中落 :360-366 导入失败分支）；反过来 run_deepseek/run_qwen/run_vllm 三个真实入口进不了下拉框。**其二，执行契约断裂**：webapp 要求模块定义单参函数 `construct_society`（:378 hasattr 检查、:391 调用），但 examples 六入口已全部重构成 `construct_workforce` 范式（grep examples/ 零命中；construct_society 只剩 `community_usecase/` 十处，:356 加载路径固定 examples 命名空间够不着）——当前 HEAD 无论选哪个模块，哪怕真实存在的 run，都必落 :385 的 "❌ Error: Module interface incompatible"。运行整体失效，界面滞后于示例重构是仓内最重的债；四份全断（webapp_zh.py:365 / webapp_jp.py:374 / webapp_backup.py:389 同款 hasattr）。backup 注册表（webapp_backup.py:262）是更老的 9 条中文快照（含 run_terminal_zh/run_gaia_roleplaying），四份三层化石 4741 行维护税，修一次契约改四处。另两刺：模板引导申请 CHUNKR_API_KEY（:294-295）而 Chunkr 路径是死代码（见 02 篇）；`CURRENT_PROCESS`（:79/:826）与 `STOP_REQUESTED`（:80）全文件零消费者——"停止"能力只有占位。

## ⑥ 新人提示

三点忠告：一，别拿 webapp 做演示——当前 HEAD 点 Run 必报 "Module interface incompatible"；修复=把 :378/:391 的 `construct_society` 换成 `construct_workforce` 适配（Workforce 是编排器实例非函数工厂，须包一层 question→Task→process_task 的适配函数），顺手把 :244 注册表裁成真实六入口；二，必须在 `owl/` 目录下启动，:15 的 `from utils import run_society` 是裸路径导入，从仓根跑会 ImportError；三，对话区空白先查两处：模块是否在交集三兄弟里（否则无日志）；camel 的 chat_agent 日志格式是否变了（:191-193 的正则是前端生命线）。改 UI 四份须同步，或先删 zh/jp/backup 再动手。
