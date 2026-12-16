# 06 · cli/main.py —— 终端产品层与它的两处暗坑

## 角色定位
cli/main.py 是用户量最大的入口（pyproject 的 console_script `tradingagents` 指向 cli.main:app）：Typer 应用 + 七步 questionary 向导 + Rich Live 四区布局实时渲染分析过程。它不改变任何决策逻辑，是 trading_graph 的一层"驾驶舱"。同时这个文件藏着两处值得所有读代码的人警惕的暗坑（见设计决策）。

## 内部结构
`MessageBuffer`（:43-227）是渲染中枢：FIXED_AGENTS 定义四个常驻团队（:45-50，注意含 "Portfolio Management"）、REPORT_SECTIONS 把 7 个报告段映射到产出代理（:63-71）、deque 双通道存消息与工具调用、`get_completed_reports_count`（:119-138）要求"有内容且负责代理已完成"双条件才算完成。`update_display`（:255-459）画进度表/消息流/当前报告/统计栏四区。`get_user_selections`（:462-589）七步向导（ticker→日期→分析师→深度→供应商→双模型→思考参数）。`run_analysis`（:899-1167）串起全流程：构造 config（:904-913）→ TradingAgentsGraph(callbacks=[stats_handler])（:923）→ 三个装饰器给 buffer 方法挂落盘钩子（:944-981）→ Live 循环消费 graph.stream 每个 chunk 更新状态机（:1022-1123）→ 保存报告（save_report_to_disk:616-703 分五目录写 md+汇总 complete_report.md）。

## 外部连接
上游：pyproject console_script 与 `tradingagents` 命令。下游：TradingAgentsGraph（:26 导入）、cli/utils.py 九个向导函数（:29 星号导入）、stats_handler.StatsCallbackHandler（:31，线程锁累计四项计数供状态栏）、announcements.py 远程公告（:30，api.tauric.ai 失败静默回退）。

## 数据流
chunk 流 → classify_message_type（:866-889，LangChain 消息分 User/Agent/Data/Control 四类）→ buffer.add_message/add_tool_call（被装饰器同步写 message_tool.log）→ update_analyst_statuses（:790-822，按报告出现推断分析师完成态）→ 辩论/风险状态机（:1050-1118 按 chunk 字段推进代理状态）→ 4Hz Live 刷新。终态：全代理 completed → process_signal（:1127）→ 报告落盘五目录（1_analysts/2_research/3_trading/4_risk/5_portfolio）。

## 设计决策（两处暗坑）
- **星号导入遮蔽死代码**：:29 `from cli.utils import *` 把 utils 的 get_ticker/get_analysis_date（questionary 版，cli/utils.py:18/:38 带日期校验循环）导入后，cli/main.py:592/:597 又本地定义了同名 typer.prompt 简化版——本地定义在模块顶层后出现，**遮蔽了导入版，questionary 版沦为死代码**。实际运行走的是不带 questionary 交互的简化版。改输入体验要先看这里，别只改 utils.py。
- **Portfolio Manager 是展示别名**：FIXED_AGENTS（cli/main.py:49）与报告段（cli/main.py:70/:1113）宣传第五团队 Portfolio Manager，但图里没有该节点——setup.py:127 的节点叫 Risk Judge，其 judge_decision 在 CLI 层被冠名 "Portfolio Manager Decision"（cli/main.py:1113）。README 的五团队图与代码的四+1 团队有口径差。
- **状态推断而非事件驱动**：CLI 不接入 LangGraph 事件，而是从 chunk 的报告字段出现与否反推代理状态（cli/main.py:790-822）——展示层与执行层解耦的代价是状态可能滞后一拍。

## 新人提示
cli/main.py:465 用 `./cli/static/welcome.txt` 相对路径，必须在仓根启动否则 FileNotFoundError；message_tool.log/reports 落盘路径由 config["results_dir"]（default_config.py:5，默认 ./results）控制；StatsCallbackHandler 的线程锁（stats_handler.py:14）是 LangChain 回调多线程并发的必要防护，别拆。
