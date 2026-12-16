# 01 · server/main.py：生产入口与鉴权骨架

## 角色定位

`server/main.py`（157 行）是插件的生产形态入口：FastAPI 应用承担两件事——对外用 Bearer token 锁死全部端点，对内把 HTTP 请求翻译成 `DataStore` 的三个抽象调用。它不包含任何向量库细节，存储实现完全由 `datastore/factory.py` 在 startup 时注入，这正是「换 15 种后端不改一行 server 代码」的解耦点。`pyproject.toml` 的 `start` 脚本指向这里的 `start()`。

## 内部结构

骨架按「鉴权 → 应用装配 → 端点 → 生命周期」四段展开：

- **导入期断言**：`BEARER_TOKEN = os.environ.get("BEARER_TOKEN")` 后紧跟 `assert BEARER_TOKEN is not None`（`server/main.py:23-24`）——环境变量缺失会让进程在 import 阶段崩溃，杜绝「无 token 静默裸奔」。
- **鉴权函数**：`validate_token`（L27-30）用 `HTTPBearer` scheme 校验，scheme 非 Bearer 或凭据不匹配抛 401。
- **双应用装配**（L33-44）：主 `app = FastAPI(dependencies=[Depends(validate_token)])` 全局挂鉴权依赖，同时把 `.well-known` 目录以 StaticFiles 挂出（L34）供 ChatGPT 抓清单；`sub_app`（L37-43）是独立 FastAPI 实例，同样带鉴权依赖，挂到 `/sub` 路径——专供生成「只有查询」的 OpenAPI schema。
- **五个端点**：`/upsert-file`（L47-71，UploadFile+可选 metadata Form）、`/upsert`（L74-86）、`/query`（L89-103）、`/sub/query`（L106-122，description 里写了给模型看的使用指引：拆子问题、少用过滤）、`/delete`（L125-146，L132-136 强制三选一否则 400）。
- **生命周期**：`@app.on_event("startup")`（L149-152）把工厂产物塞进模块级全局 `datastore`；`start()`（L155-156）以 uvicorn 起 8000 口且 `reload=True`。

## 外部连接

上游消费 `models/api.py` 六个 DTO 与 `models/models.py` 的 DocumentMetadata/Source；`/upsert-file` 委托 `services/file.py:get_document_from_file` 抽文本；存储调用全部走 `DataStore` 接口（upsert/query/delete）。`/sub` 子应用的 schema 就是 `.well-known/openapi.yaml` 的镜像来源，ChatGPT 安装插件时读的则是静态那份。

## 数据流

以文件上传为例：UploadFile →（metadata Form 解析失败即回退 `source=file`，L55-62）→ Document → `datastore.upsert([document])` → 幂等删旧+切块+嵌入+落库 → 返回 `UpsertResponse(ids)`。查询则是 QueryRequest → `datastore.query(request.queries)` → QueryResponse。所有异常统一 logger.error 后转 500，错误细节不外泄（`/upsert-file` 例外地把异常拼进 detail，L71，算个小瑕疵）。

## 设计决策

1. **fail-fast 鉴权**：assert 而非默认值，是安全配置的正确姿势。
2. **双 /query 并存**：主应用给运维/测试，`/sub` 给 ChatGPT——用子应用换 schema 而不是条件路由，是 FastAPI 时代的常用技巧，但初次读代码者常把两处 query 当重复代码。
3. **全局 Depends 而非逐端点装饰器**：新增端点自动带鉴权，忘配的风险为零。
4. **reload=True 进生产入口**：docker CMD 实际用的是 `uvicorn server.main:app` 直启（见 Dockerfile），`start()` 更像开发后门。
5. 全局可变 `datastore` 变量 + startup 注入：简单粗暴，测试时可 monkeypatch。

## 新人提示

改端点先看 `/sub` 是否需要同步（契约只认 /query）；本地起服务用 `poetry run dev`（走 local_server，3333 口带 CORS）；压测前记得 BEARER_TOKEN 必须设，否则连 import 都过不去；`/delete` 的三选一校验在前、异常捕获在后，构造请求时先过 L132 的 if 再谈存储层行为。
