# 01 存储后端基类族：StorageBackend 与五大云实现

## 角色定位

OSMO 的数据面（上传/下载/列举/删除）不绑死任何云厂商，而是用"后端描述对象 + 客户端对象"把 URI 语义与 API 调用解耦。先钉版一处事实纠偏：这块代码在 **Python** 的 `src/lib/data/storage/`（`src/lib` 是 Python 共享库，Go 侧共享库在 `src/lib/api` 与 `src/runtime/pkg`），图谱里"38 条 inherits"的存储主体就落在这里。整条链分两层：

- **Backend 层**（描述"存到哪"）：`StorageBackend` 抽象基类（`src/lib/data/storage/backends/common.py:99`）派生出 `Boto3Backend`（`backends.py:96`）→ Swift/S3/GS/TOS 四个 S3 兼容实现，外加独立分叉的 `AzureBlobStorageBackend`（`backends.py:873`）。
- **Client 层**（执行"怎么传"）：`StorageClient` 抽象类（`src/lib/data/storage/core/client.py:491`）定义 8 个契约方法，`S3StorageClient`（`backends/s3.py:654`）与 `AzureBlobStorageClient`（`backends/azure.py:311`）各自落地。

两层之间靠 `client_factory()` 桥接：Backend 解析 URI、解析凭据，产出 Client 工厂；Client 只对 bucket/key 操作。URI 是全系统的统一寻址语言，`swift://`/`s3://`/`gs://`/`tos://`/`azure://` 五种 scheme 由 `StorageBackendType` 枚举钉死（`common.py:40-48`）。

## 内部结构

**StorageBackend 是"abc.ABC × pydantic.BaseModel"双继承混搭**（`common.py:99-102`）：pydantic 管字段校验与序列化，abc 管抽象契约。5 个实例字段（scheme/uri/netloc/container/path，`common.py:112-116`）+ 9 个抽象成员：`create()` classmethod（`common.py:122`）、`endpoint`/`profile`/`container_uri`/`default_region` 四个抽象 property、`parse_uri_to_link()`（188）、`data_auth()`（210）、`region()`（227）、`client_factory()`（270）。三个具体实现：`__contains__()`（`common.py:133`）用 `os.path.commonpath` 判定超集关系（权限范围检查的基础）；`to_storage_path()`（253）折叠成 `StoragePath` frozen dataclass（60）；`resolved_data_credential` cached_property（291-316）三级凭据解析——profile 静态配置 → `supports_environment_auth` 时降级 `DefaultDataCredential` → 抛 `OSMOCredentialError` 提示 `osmo credential set`。

**Boto3Backend 是 S3 兼容家族中间层**（`backends.py:96`），贡献三件事：`supports_batch_delete` 开关（101）；`_get_extra_headers()`（114）把请求头挂到 boto3 事件系统——`before-call.s3.PutObject` 等四个上传事件注入 `UploadRequestHeaders`，其余类型目前只 warning（148）；统一 `client_factory()`（199），端点优先取凭据 `override_url` 再取 backend endpoint（214-215）。四个子类只做 URI 语法差异：`SwiftBackend`（227）多 `namespace` 字段（`swift://<netloc>/<namespace>/<container>/<path>`）；S3（392）/TOS（756）/GS（631）的 `supports_batch_delete` 分别 True/True/False（402/768/643）——GS 是厂商 API 语义决定的。Azure 独立实现 `AzureBlobStorageBackend`（873），URI `azure://<storage_account>/<container>/<path>`（904）。入口工厂 `construct_storage_backend()`（1030）按 scheme 五路分发（1045-1073）。

**Client 侧**：`StorageClient` 八抽象方法——`object_exists`（`core/client.py:497`）、`get_object_info`（507）、`get_object`（515）、`list_objects`（526）、`upload`（538）、`download`（549）、`copy`（560）、`delete`（572），响应统一包 `APIResponse[T]`（119）。传输健壮性核心是 `ResumableStream`（178）——同时实现 `Iterator[bytes]` 与 `io.IOBase`，内置 `APIContext` 重试上下文（61）与 `execute_api()` 执行器（278）；S3 侧 `S3ResumableStream`（`s3.py:403`）用 `_create_range_header()`（458）在断流后带 Range 头重建 `StreamingBody` 实现断点续传。错误处理走 `ErrorHandler` Protocol（144，`eligible()` 判可重试），`S3ErrorHandler` 在 `s3.py:260`。

## 外部连接

- **上游消费方**：`src/lib/data/storage/client.py` 的 `Client`（66 行起，1435 行高层编排类）把 backend、执行器、进度组装成"跑一批传输作业"的入口，CLI 的 `osmo data` 子命令与 workflow 的数据搬运最终都到这。
- **凭据系统**：`credentials/credentials.py` 的 `DataCredential` 与 profile 解析，被 `resolved_data_credential`（`common.py:302`）消费。
- **生命周期**：`core/provider.py` 的 `StorageClientProvider` Protocol（47，`bind`/`get` 上下文管理）、`StorageClientFactory` ABC（76）及两个实现——单例缓存 `CacheableClientProvider`（97）与池化 `StorageClientPool`（129）。
- **多后端混布**：`mux.py` 的 `MuxStorageClientFactory`（57）/`MuxStorageClientProvider`（81）按条目路由到不同后端，`run_multiplexed_job`（164）包装执行器入口——数据集跨后端分布时的关键件。
- **执行器**：`core/executor.py` 多进程/多线程框架（`ThreadWorkerInput` ABC 在 218 行）负责并行分片。

## 数据流

以"下载一个 s3 URI"为例：URI → `construct_storage_backend`（`backends.py:1030`）按 scheme 选中 `S3Backend.create()` → 经 `client_factory()`（199）拿 `S3StorageClientFactory`，其间完成凭据解析（`common.py:291`）与 endpoint 归一 → provider（`provider.py:47`）按需缓存/池化 → `S3StorageClient.download()`（`s3.py:1033`）经 `execute_api` 重试执行，失败由 `S3ErrorHandler`（260）裁决 → 流式返回 `ResumableStream`。上传走 980，删除走 1146（分页列举后按 `min(1000, env)` 批删，213-220）。Azure 对称：批删上限 256（`azure.py:81-84`）。

## 设计决策

1. **描述与执行分离**：Backend 是可序列化坐标，Client 是有状态连接——workflow spec 只存 URI，凭据与端点执行期解析，轮换不动 spec。
2. **S3 兼容家族吃掉四家**：Swift/GS/TOS 全部继承 Boto3Backend，只覆盖 URI 解析与少量属性——S3-compatible 生态的复利；代价是 GS 的批删语义差异必须显式建模（`supports_batch_delete=False`）。
3. **寻址风格归一**：`_get_s3_addressing_style()`（`s3.py:119`）优先级为显式参数 > 凭据配置 > 环境变量，`_get_boto_config`（157）区分 virtual/path 寻址——R2/Wasabi 等拒绝 path-style 的供应商由此兼容。
4. **双继承的取舍**：`abc.ABC + pydantic.BaseModel`（`common.py:99`）换来后端对象直进校验管线，`ignored_types=(functools.cached_property,)`（109）防缓存属性被序列化——混搭的补丁成本。
5. **重试内建在流里**：`ResumableStream` 把 APIContext、重试、行迭代（`iter_lines`，`core/client.py:297`）做进流对象，上层拿到的是"尽力而为连续"的迭代器。

## 新人提示

- 入口永远从 `construct_storage_backend()`（1030）看起，别手 new 具体类；新增后端 = 加枚举 + 写 `create()` + 工厂加分支。
- 排查"凭据不生效"先看三级降级顺序（`common.py:302-316`）：profile 配置 → 环境认证 → 报错；`supports_environment_auth` 默认 False（118）。
- 请求头只对 S3 上传四事件生效（`backends.py:127-139`），给 download 传 header 是 no-op 加 warning（148）——别在这里找 bug。
- 批删上限两家数字：S3 1000（`s3.py:220`）、Azure 256（`azure.py:84`），均可被环境变量下调。
- `__contains__`（133）语义是"容器坐标完全相同 + path 前缀"，跨 profile/netloc 恒为 False，写权限检查别想当然。
