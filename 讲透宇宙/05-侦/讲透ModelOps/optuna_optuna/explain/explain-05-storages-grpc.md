# 05 gRPC 分布式存储代理与 Protobuf 契约（图谱层 7，8 文件）

## 1. 角色定位

这一层把 `BaseStorage` 服务化：一台（或一组）机器跑 `run_grpc_proxy_server` 守着真实存储（实践中是 `RDBStorage`），各优化 worker 进程持有 `GrpcStorageProxy`——一个在本进程实现 `BaseStorage`（`optuna/storages/_grpc/client.py:46`）的纯转发代理。相比让每个 worker 直连数据库，代理模式把连接数与缓存压力收敛到服务端，是大规模分布式优化（如 k8s 多 Pod）的选项。整套形态仍挂实验性标签（`optuna/storages/_grpc/client.py:45` 的 `@experimental_class("4.2.0")`）。

## 2. 内部结构

- **契约源**（`optuna/storages/_grpc/api.proto`）：`syntax = "proto3"`（`optuna/storages/_grpc/api.proto:15`），`service StorageService`（`optuna/storages/_grpc/api.proto:22`）声明 19 个 rpc——study 侧 10 个（`CreateNewStudy` 在 `optuna/storages/_grpc/api.proto:26`，`GetAllStudies` 在 `optuna/storages/_grpc/api.proto:71`）＋trial 侧 9 个（`CreateNewTrial` 在 `optuna/storages/_grpc/api.proto:76`，`GetTrials` 在 `optuna/storages/_grpc/api.proto:116`），全部一问一答。
- **生成物**（`optuna/storages/_grpc/auto_generated/`）：`api_pb2.py`（消息）、`api_pb2_grpc.py`（stub 与 servicer 骨架）、`api_pb2.pyi`（mypy-protobuf 类型桩）。生成命令与工具链版本钉死在 proto 头注释（`optuna/storages/_grpc/api.proto:4-13`）：`mypy-protobuf==3.6.0`／`protobuf==5.28.1`／`grpcio==1.68.1`／`grpcio-tools==1.68.1`，生成后还要 `sed` 改写导入路径为绝对包路径（`optuna/storages/_grpc/api.proto:11-13`）。
- **服务端**（`optuna/storages/_grpc/server.py`＋`servicer.py`）：`run_grpc_proxy_server`（`optuna/storages/_grpc/server.py:39`，`@experimental_func("4.2.0")` 挂在 `optuna/storages/_grpc/server.py:38`）默认地址 localhost、端口 13000（`optuna/storages/_grpc/server.py:42-43`），线程池可注入、缺省 10 workers；`make_server`（`optuna/storages/_grpc/server.py:27`）供测试组装。`_StorageServiceServicer` 持 `self._lock = threading.Lock()`（`optuna/storages/_grpc/servicer.py:38`）串行化对后端的调用，19 个大写方法逐一翻译 proto 请求为 `BaseStorage` 调用——如 `CreateNewStudy`（`optuna/storages/_grpc/servicer.py:40`）把 `DuplicatedStudyError` 翻译成 gRPC `ALREADY_EXISTS` 中止（`optuna/storages/_grpc/servicer.py:53-54`）。
- **客户端**（`optuna/storages/_grpc/client.py`）：`GrpcStorageProxy(BaseStorage)`（`optuna/storages/_grpc/client.py:46`）每个协议方法建 request、调 stub、拆 reply；`wait_server_ready`（`optuna/storages/_grpc/client.py:86`）阻塞等通道就绪；grpc 相关导入走 `_LazyImport`（`optuna/storages/_grpc/client.py:33-36`），未装 grpcio 不阻断包加载。明文信道 `create_insecure_channel` 把 `grpc.max_receive_message_length` 设为 -1（不限长，`optuna/storages/_grpc/client.py:39-42`）——FrozenTrial 列表可能很大。
- **导出**：`optuna/storages/_grpc/__init__.py:5-7` 只出 `run_grpc_proxy_server` 与 `GrpcStorageProxy` 两个名字，目录内 servicer 与生成物全部保持私有。

## 3. 外部连接

上游是任意 `BaseStorage` 用户（`create_study(storage=GrpcStorageProxy(...))`）；下游唯一被 docstring 认可的后端是 `RDBStorage`——`optuna/storages/_grpc/server.py:75-78` 明言不支持 `JournalStorage`（issue 6084 追踪），Journal 本身自带分布式能力（层 5），套代理属于叠床架屋。依赖面：`grpcio`／`protobuf>=5.28.1` 是 optional-dependencies（`pyproject.toml:101-102`）。与 CLI/storage upgrade 无交集；`optuna/testing/pytest_storages.py` 的合规用例不覆盖代理（它转发而非实现语义）。

## 4. 数据流

worker 侧一次 `create_new_trial`：`GrpcStorageProxy.create_new_trial`（`optuna/storages/_grpc/client.py:242`）把 `FrozenTrial` 模板序列化进 `CreateNewTrialRequest` → stub 以 unary_unary 调用（19 个 RPC 存根全部是 `channel.unary_unary`，首见 `optuna/storages/_grpc/auto_generated/api_pb2_grpc.py:39`）→ 服务端线程池取一个 worker 执行 `_StorageServiceServicer.CreateNewTrial` → 持锁调后端 `RDBStorage` → reply 携 trial_id 原路返回。启动期 `wait_server_ready`（`optuna/storages/_grpc/client.py:86`）轮询通道状态。版本护栏在 import 期：`api_pb2_grpc.py` 检测到 grpcio 低于生成版本（`1.68.1`）直接 raise RuntimeError（`optuna/storages/_grpc/auto_generated/api_pb2_grpc.py:18-25`）——旧 grpc 运行时跑不了新生成码，宁可在导入时炸。

## 5. 设计决策

1. **契约即生成命令**：proto 头注释保存完整 protoc＋sed 命令与四个精确版本（`optuna/storages/_grpc/api.proto:4-13`，`api_pb2.pyi` 头部同步冗余一份）——生成物不可手改，可复现性全靠这段注释。
2. **全 unary、无流**：19 个 RPC 全部 unary_unary（如 `optuna/storages/_grpc/auto_generated/api_pb2_grpc.py:39` 起）；`GetTrials` 拉全量也不分页，靠「不限收包长」（`optuna/storages/_grpc/client.py:41`）兜底——简单优先，超大 study 会吃内存。
3. **单一互斥锁串行化**：servicer 用一把 `threading.Lock`（`optuna/storages/_grpc/servicer.py:38`）而不是细粒度锁——正确性优先，吞吐靠多部署代理实例横向扩。
4. **错误码翻译**：领域异常映射 gRPC status（`optuna/storages/_grpc/servicer.py:53-54` 的 `ALREADY_EXISTS`），客户端再还原成 `DuplicatedStudyError`——跨进程异常语义不断链。
5. **实验性双标签**：server 与 client 分别挂 `experimental_func`／`experimental_class`（`optuna/storages/_grpc/server.py:38`、`optuna/storages/_grpc/client.py:45`），实例化时才告警（机制见 `optuna/_experimental.py:109-124`）。

## 6. 新人提示

- 别给代理套代理或套 JournalStorage（`optuna/storages/_grpc/server.py:75-78`）；部署拓扑就是 N 个 `GrpcStorageProxy` 对 1 个 `run_grpc_proxy_server(RDBStorage(...))`。
- 端口默认 13000、地址默认 localhost（`optuna/storages/_grpc/server.py:42-43`），跨机部署记得显式传 host。
- 升级 grpcio 要连 `grpcio-tools` 一起对齐 proto 注释的版本钉（`optuna/storages/_grpc/api.proto:4`）；若用更高版本 `grpcio-tools` 重生成后跑在低版本 `grpcio` 运行时（或运行时低于 `1.68.1`），`optuna/storages/_grpc/auto_generated/api_pb2_grpc.py:14-25` 的 `first_version_is_lower` 护栏会在 import 期直接抛 RuntimeError。
- proto/.pyi 锚在本篇出现是契约文件的正常引用，静态检查工具对这两类扩展的支持有限，核对以源行为准。
- 排查「代理卡死」先看服务端线程池容量（缺省 10）与 `optuna/storages/_grpc/servicer.py:38` 的全局锁——长事务（如大 `GetTrials`）会排队。
