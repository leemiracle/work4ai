# 04 · devika.py + src/socket_instance.py — 服务入口与实时通道

## 角色定位
devika.py（约 210 行）是后端唯一进程入口（1337 端口）：Flask REST + SocketIO 长连接双通道的宿主，也是 agent 流水线的触发器。socket_instance.py 只有 30 行，却是后端到前端的唯一广播出口——所有"agent 在干什么"的实时感都从这 30 行走；理解了它就理解了前后端的全部对话。

## 内部结构
devika.py 顶部 gevent monkey-patch（用 Flask+SocketIO 做推送的前提），随后初始化 Devika 类。SocketIO 事件两个：`socket_connect`（devika.py:53）纯握手、`user-message`（devika.py:77）是总闸——收到用户消息后开线程跑 Agent.execute/subsequent_execute，立刻返回让前端不等待。REST 路由十余个全部内联：/api/data（初始数据）、/api/messages、/api/execute-agent、/api/get-agent-state、/api/get-browser-snapshot（devika.py:123）、/api/get-terminal-session、/api/run-code、/api/calculate-tokens、/api/token-usage、/api/logs、/api/settings 读写；项目 CRUD 六端点拆在 src/apis/project.py 蓝图（create/delete/list/download zip/download pdf/get-project-files）。socket_instance.py 的 `emit_agent(channel, content, log=True)`（socket_instance.py:9）包 socketio.emit + SOCKET 前缀日志，异常自吞返回 False。

## 外部连接
向下连 Agent 编排、ProjectManager、AgentState、Config；向上同时服务 SvelteKit 前端（REST 拉数据 + socket 收推送）。Docker 侧被 devika.dockerfile 构建为 devika-backend-engine 容器，OLLAMA_HOST 环境变量指向 ollama-service 容器。

## 数据流
一次典型交互：前端 MessageInput 经 socket 发 user-message（devika.py:77 的处理器拆出 prompt/project_name/base_model/search_engine 四元组）→ devika.py 开线程跑 Agent → 流水线各环节 emit_agent（agent-state/tokens/inference/code/screenshot）→ 前端 sockets.js 六路监听各自更新 store → 组件重渲染。REST 与 socket 的分工：结构性数据（项目列表/消息历史/设置）走 REST 拉取，过程性数据（状态/进度/产物）走 socket 推送。settings 端点成对（devika.py:187 POST 写 / devika.py:195 GET 读）直改 config——前端设置页保存即热生效，无需重启（Config 单例每次属性访问都重读 toml，这是全系统唯一的热配置通道）。

## 设计决策
(1) 一线程一任务的裸线程模型——无队列无并发上限，多项目同时跑全靠 gevent 撑；(2) emit_agent 统一加日志再广播，让 /api/logs 与前端日志页天然拿到全部 socket 流量（SOCKET 前缀过滤即成）；(3) SocketIO CORS 全开（socket_instance.py:7 `cors_allowed_origins="*"`）——本地工具的便利与生产部署的风险一体两面。

## 新人提示
（本篇与 explain 05 前端篇对照读，契约漂移两视角互证。）
契约漂移重灾区：前端 api.js:118 调 `/api/browser-snapshot`，这里叫 `/api/get-browser-snapshot`（devika.py:123）——浏览器快照按钮永远 404；前端 sockets.js 监听 `socket_response`，而 socket_connect 处理器从不回发该事件。排查"前端没动静"先看 logger 的 SOCKET 前缀日志（后端到底发没发），再看 sockets.js 的六路监听（前端收没收），最后查 store 订阅（组件读没读）——三段式定位一次命中。run-code 端点直接执行代码、settings 端点明文写配置（API Keys 经 GET 也能读回）——暴露到公网前必须加鉴权；日志端点实时 tail 日志文件末段，是唯一不落库的只读通道。
