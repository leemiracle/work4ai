# 06 · src/state.py + src/project.py — 状态栈与消息账本

## 角色定位
系统的两只手：project.py 的 ProjectManager 是对话账本（谁说了什么、项目在哪、产物怎么打包），state.py 的 AgentState 是执行状态栈（agent 现在想什么、终端跑了什么、token 烧了多少）。两者都是 SQLModel + SQLite 单文件库，挂在 STORAGE 的 db 目录；前端整个状态面板与对话流就是这两份数据的实时投影。

## 内部结构
project.py：Projects 表（project.py:11，项目名主键）+ ProjectManager 十七方法——new_message 构造方向标记的消息 dict，add_message_from_devika/add_message_from_user（project.py:61/67）双向入账且各带 emit_agent("server-message") 广播，get_all_messages_formatted（project.py:115）把全历史拼成规划提示词可用的文本，project_to_zip 打包产物，get_project_files 列文件树。state.py：AgentStateModel 表按项目存 JSON 状态栈（state.py:10），AgentState 十四方法操作栈顶——new_state 造空态（internal_monologue/terminal_session/browser_session/token_usage 四键），add_to_current_state（state.py:65）压栈并广播 agent-state，set_agent_active/set_agent_completed 管生命周期旗标，update_token_usage 累计用量。同目录 knowledge_base.py 的 Knowledge 表（tag/contents）+ 读写两方法，是最简缓存设计。

## 外部连接
ProjectManager 被 Agent 三条执行路径与 devika.py 的 messages 端点共用；AgentState 被 Agent、12 个 agent 子包（经 emit_agent 间接）、llm.py（token 计量）、前端 get-agent-state 端点消费。PDF/zip 下载端点读 ProjectManager 的路径方法。knowledge_base 的唯一潜在消费方 agent.py search_queries 里被注释停用——建表即闲置。

## 数据流
一次 execute 的账本轨迹：add_message_from_user 记输入（消息 dict 三键：from_devika/message/timestamp，new_message 在 project.py:25-33 构造，默认 from_devika=True 由调用方覆写）→ Planner/Researcher/Coder 各环节的中间产物走 add_message_from_devika 入账并广播 → 状态侧 add_to_current_state 压独白、Runner 写 terminal_session、llm.py 累 token → 结束 set_agent_active(False) + set_agent_completed(True) → 前端每步都收到 server-message/agent-state 两路推送。下次任务 get_all_messages_formatted 把全历史拼进提示词——上下文的延续全靠这本账，也正因此长对话项目会把提示词撑到 token 上限——裁历史、限上下文都要从这本账下手。

## 设计决策
(1) JSON 状态栈而非宽表——agent 产物形态多变（独白是文本、终端是命令+输出、浏览器是 URL+截图路径），JSON 键自由度最高，代价是查询能力为零；(2) 消息表无会话/轮次分离，全历史扁平存储——多任务混在同一项目里时上下文会互相污染；(3) knowledge_base 缓存被注释而非删除——作者在"每次全新搜索"与"命中缓存"间摇摆的实证。

## 新人提示
看状态结构直接读 state.py:25 的 new_state 四键，前端 agent-state 事件就是这份 dict 的数组。两库都无迁移机制——改表结构要删 db 目录重来（init.py 建目录不管建表，SQLModel 首次访问自动建）。排查"前端状态面板不动"链路：agent 是否 add_to_current_state → emit_agent 是否打出 SOCKET 日志 → 前端 sockets.js agent-state 监听是否触发 store 更新。knowledge_base 别当缓存用——它从未被启用过；真要启用，agent.py search_queries 里被注释的 add/get 调用就是现成的接线位。
