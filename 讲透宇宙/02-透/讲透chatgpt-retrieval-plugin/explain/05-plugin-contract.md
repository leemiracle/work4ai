# 05 · 插件契约面：.well-known、鉴权变体与本地调试 server

## 角色定位

这是「ChatGPT 眼中的插件」全集：`.well-known/` 是对外的清单与契约（生产），`local_server/` 是本地安装调试变体，`examples/authentication-methods/` 收齐四种鉴权形态的 ai-plugin.json 样本，`examples/memory/` 演示把插件升级为「带记忆」。四个位置合起来回答一个问题：**一个 HTTP 服务要被 ChatGPT 当插件安装，最少要声明什么**。

## 内部结构

- **.well-known/ai-plugin.json**：schema v1 清单——`name_for_model`（retrieval，模型看到的工具名）、`description_for_model`（告诉模型何时调用：用户问私人文档相关问题时）、`auth.type=user_http + authorization_type=bearer`、`api.url` 指向同目录 openapi.yaml。
- **.well-known/openapi.yaml**：`paths:` 节**只有 `/query` 一个 POST**。upsert/delete 虽然在 server 里存在，但不在契约内——ChatGPT 永远只能查，写入是运维侧行为。description 里写给模型看的使用策略：复杂问题拆子查询、少用过滤、遇 ResponseTooLargeError 再拆。
- **local_server/main.py**（150 行）：`app = FastAPI()`（L25，无鉴权依赖）+ `PORT = 3333`（L27）；CORS 白名单同时放行 localhost 与 `https://chat.openai.com`（L29-33）；三个 FileResponse 路由手写 `/.well-known/ai-plugin.json|logo.png|openapi.yaml`（L36-60），manifest 路由额外发 `Access-Control-Allow-Private-Network: true` 头（L47）——公网页面访问 localhost 资源的前置条件。端点集与生产版相同。
- **鉴权变体**（examples/authentication-methods/）：`no-auth/`（唯一配可运行 main.py 的变体，四端点裸奔）、`user-http/`、`service-http/`（verification_tokens 带 openai 槽位）、`oauth/`（client_url/authorization_url/scope/authorization_content_type 全套）——后三者**只有 ai-plugin.json 清单模板，仓内无对应 server 实现**。
- **examples/memory/**：完整可跑的「记忆插件」——main.py 是生产 server 的近拷贝（头两行注释说明把 upsert 也开放给模型），openapi.yaml 同步暴露 `/upsert` 与 `/query` 两个端点，description_for_model 追加「或要求保存信息以备后用」的触发语。

## 外部连接

生产 server 用 `app.mount("/.well-known", StaticFiles(...))` 把清单目录直接挂出（`server/main.py:34`）；`/sub` 子应用（L37-44）的 schema 与静态 openapi.yaml 内容同源。安装链路：ChatGPT 拉 ai-plugin.json → 解析 auth 决定向用户要什么凭据 → 拉 openapi.yaml 学会调 /query。local_server 的三个 FileResponse 把同一套文件按需吐给浏览器安装流程。

## 数据流

安装期：ChatGPT → GET /.well-known/ai-plugin.json → （user_http 则用户在 UI 填 bearer token）→ GET openapi.yaml → 插件就绪。运行期：模型决策调用 → POST /query（带 Bearer）→ QueryRequest → QueryResponse。memory 变体多一条：模型判断「值得记住」→ POST /upsert → 下轮对话可检索。

## 设计决策

1. **契约最小化**：只暴露 /query 是安全设计——模型不能写、不能删，攻击面收敛到读；要写能力就学 memory 变体自己开。
2. **鉴权声明与实现解耦**：ai-plugin.json 的 auth 块只影响 ChatGPT 侧的凭据获取 UX，服务端校验永远要自己写（server/main.py:27-30）——变体目录的四张清单恰好是四种 UX 的对照标本。
3. **CORS+Private-Network 双头**：浏览器里的 chat.openai.com 跨域访问 localhost 服务，两个头缺一不可——本地调试插件最常见的坑。
4. **FileResponse 的 media_type 统一 "text/json"**（local_server/main.py:44-60）：yaml 和 png 也按 JSON MIME 发，浏览器宽容所以能跑，但严格客户端可能拒收——官方示例的粗糙处。
5. oauth 变体停在清单模板层：真做 OAuth 要自建 authorize/token 两端点，仓内刻意不背这个复杂度。

## 新人提示

本地装插件：`poetry run dev` 起 3333 口 → ChatGPT 填 `http://localhost:3333` → 若被拒先查 Private-Network 头与 CORS；换鉴权形态=换 ai-plugin.json+服务端校验代码，契约与服务两头都要动；读 openapi.yaml 的 description 是理解「模型被如何引导使用工具」的一手材料；memory 变体是给 agent 加长期记忆的最简参照（这正是后来 Mem0 等记忆框架的起点）。
