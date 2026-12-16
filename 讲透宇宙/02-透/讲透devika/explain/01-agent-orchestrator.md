# 01 · src/agents/agent.py — 12 agent 的编排核心

## 角色定位
devika 的大脑与总线。全系统唯一知道"接下来该叫哪个 agent"的文件：`Agent.__init__`（agent.py:37）一次性实例化 12 个专职 agent（Planner/Researcher/Formatter/Coder/Action/InternalMonologue/Answer/Runner/Feature/Patcher/Reporter/Decision）加 ProjectManager、AgentState、tiktoken 编码器；devika.py 的 user-message 事件只管把消息丢进来，所有编排决策都在本文件。

## 内部结构
三条执行路径各自成法：`execute`（agent.py:270）首条消息走完整 agentic 流；`subsequent_execute`（agent.py:179）后续消息先经 Action agent 判意图再六路分派；`make_decision`（agent.py:128）用 Decision agent 做 function-call 路由。辅助方法 `search_queries`（agent.py:91 起）封装"搜索→开浏览器→读正文→Formatter 清洗"的循环，`update_contextual_keywords` 是 KeyBERT 关键词累积通道，`open_page` 是 Playwright 一次性导航三连（go_to/screenshot/extract_text）。

## 外部连接
向上被 devika.py 的 socket 处理器调用；向下横向调 12 个 agent 子包、纵向贯穿 ProjectManager（消息账本）、AgentState（状态栈）、SentenceBert（关键词）、三搜索引擎、Browser、ReadCode（代码回读）、Netlify（部署）、PDF（报告导出）。emit_agent("screenshot") 在搜索循环里把浏览器截图推给前端（agent.py:111）。

## 数据流
以 execute 为主线：Planner 五段格式计划 → parse_response 行式状态机抽字段（初始化四元组在 planner.py:22-25 的 reply/focus/plans/summary；planner.py:38-46 逐行遇段头切 current_section，`line.split(":", 1)[1]` 取段值）→ Current Focus 喂关键词累积 → InternalMonologue 写独白进状态栈 → Researcher 出 {queries, ask_user} → 有反问则 `while not got_user_query`（agent.py:328）+ `time.sleep(5)`（agent.py:339）忙等用户，收到后回一句 "Thanks! 🙌" → search_queries 每 query 只取 `get_first_link()`（agent.py:106）首条 → Coder 围栏协议生成多文件代码 → save_code_to_project 落盘 → 广播完成，收尾固定发"我完成了任务，还需要什么请告诉我"。subsequent_execute 的六路里 deploy 走 Netlify 拿 deploy_url 回填消息、bug 走 Patcher 修复落盘、report 走 Reporter+PDF 三件套生成下载链接（URL 硬编码 `http://127.0.0.1:1337/api/download-project-pdf`），各成支线。

## 设计决策
三个决策值得记：(1) 忙等轮询而非事件回调实现"人机协作"，是 2024 初代 agent 最朴素的等用户方案，代价是线程空转与 5 秒延迟粒度；(2) 搜索只取首条结果——把搜索排序当研究深度上限，配 knowledge_base 缓存被注释停用（源码里 add/get_knowledge 调用还在），等于每次任务都从零研究；(3) 两条意图路由并存（Action 的六动作 + Decision 的四函数）职责重叠，是演化中途的并行方案。

## 新人提示
必看的三处坑：`make_decision` 的 browser_interaction 分支 `start_interaction(self.base_model, ...)`（agent.py:160）引用了从未在 __init__ 赋值的属性，必 AttributeError；Decision 的 git_clone 分支只有一行注释（实现从未写）；`search_queries` 里每个 query 新开 asyncio event loop 的写法在 gevent monkey-patch 环境下行为微妙。改动时记住 12 个 agent 共享同一个 base_model 字符串——换模型只需改构造参数，前端 ControlPanel 的模型下拉经 execute-agent 请求体传入。
