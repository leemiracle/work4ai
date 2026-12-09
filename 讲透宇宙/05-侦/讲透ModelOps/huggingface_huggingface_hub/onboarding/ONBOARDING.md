# huggingface_hub · 新人上手 ONBOARDING

对象：huggingface/huggingface_hub，HEAD `1092497a`（2026-09-29，浅克隆），版本 `2.1.0.dev0`（`src/huggingface_hub/__init__.py:49`，2.x 开发线）。全文锚＝仓相对路径:行号，均按本 HEAD 现读核对。

## 1 这是什么项目

`huggingface_hub` 是 Hugging Face Hub 的官方 Python 客户端——一个包、两个接口：`hf` 命令行与 Python 库（`README.md:88`）。它覆盖与 Hub 交互的全部场景：下载文件、上传发布、仓库管理、推理调用（Inference Providers）、在 HF 托管算力上跑 Jobs、搜索、分享 Model Card、参与社区讨论（`README.md:90-98` 九条能力清单）。

值得先记住的时代特征：这个 CLI 是「为人也为 agent 设计」的——同一命令在 agent 环境下会自适应输出（`README.md:102`），还提供 `hf skills add` 把命令参考生成为 agent 技能（`README.md:104-107`）。仓根的 `AGENTS.md`（`CLAUDE.md` 是它的软链）就是写给 coding agent 的协作约定，属于本仓的一等公民文档。

体量与形态：全仓入图 227 个文件（核心包 `src/huggingface_hub/` 186 个，另根目录工程文件 12、`utils/` 23、`.opencode/skills/` 6）；最大文件 `hf_api.py` 15,298 行，单文件承载 `HfApi` 这个 Hub REST 总客户端（`src/huggingface_hub/hf_api.py:2086`）。工程底座是 setup.py 而非 pyproject `[project]` 节——`pyproject.toml` 只管工具链配置（`pyproject.toml:1` 起 mypy/ty/pytest/ruff 各节），包元数据、extras、entry_points 全在 `setup.py:103-124`：两个 console_scripts `hf` 与 `tiny-agents`（`setup.py:119-120`），外加把 fsspec 的 `hf://` scheme 注册给 `HfFileSystem`（`setup.py:122`）。

安装侧（写给读者的动手命令，本文不执行）：Python 库 `pip install huggingface_hub`（`README.md:116`）或 `uv pip install huggingface_hub`（`README.md:122`）；可选依赖如 `pip install "huggingface_hub[mcp]"`（`README.md:128`）；独立安装器 curl 安装 CLI（`README.md:51`）与 PowerShell 版（`README.md:56`）。

## 2 五分钟架构

一条主线：**所有 Hub 交互都是「认证 → HTTP 会话 → REST/传输」三段式**。

- 包入口 `src/huggingface_hub/__init__.py` 是惰性门面：两种模式（正常使用惰性加载／静态检查全量加载）在文件头注释讲清（`src/huggingface_hub/__init__.py:15-41`），lazy loader 抄自 scientific-python/lazy_loader（`:42`），`_SUBMOD_ATTRS` 收 33 个子模块（`:54`），`__all__` 511 条（`:645`），`_attach` 生成模块级 `__getattr__`/`__dir__`（`:1160`、`:1243`），`EAGER_IMPORT` 环境变量可强制全量导入（`:1245-1247`），`if TYPE_CHECKING:` 静态导入镜像在文件尾（`:1260`）。静态导入由 `utils/check_static_imports.py` 生成（`src/huggingface_hub/__init__.py:35` 注释即此说明）。
- 配置中枢 `constants.py`：默认分支 `DEFAULT_REVISION="main"`（`src/huggingface_hub/constants.py:60`）、端点 `ENDPOINT`（`:69`）、`HF_HOME`（`:160`）、旧 `HUGGINGFACE_HUB_CACHE`（`:173`）与新 `HF_HUB_CACHE`（`:177`）、离线总闸 `HF_HUB_OFFLINE`（`:194`）、遥测开关 `HF_HUB_DISABLE_TELEMETRY`（`:244`）。
- HTTP 基座是 **httpx2**（2.x 开发线的关键事实）：异常基类直接 `from httpx2 import HTTPError, Response`（`src/huggingface_hub/errors.py:6`），install_requires 里 `httpx2>=2.0.0,<3`（`setup.py:22`）。会话工厂 `get_session`（`src/huggingface_hub/utils/_http.py:405`）、可替换的 client 工厂 `set_client_factory`（`:372`）、指数退避 `http_backoff`（`:572`）与流式版 `http_stream_backoff`（`:653`）、限流头解析 `parse_ratelimit_headers`（`:85`）、错误翻译 `hf_raise_for_status`（`:806`）。请求头组装在 `build_hf_headers`（`src/huggingface_hub/utils/_headers.py:31`）含 User-Agent（`:157`），翻页统一走 `paginate`（`src/huggingface_hub/utils/_pagination.py:27`）。
- 异常体系 `errors.py`：`HfHubHTTPError`（`src/huggingface_hub/errors.py:90`）是 HTTP 错误基座，其下按场景细分 `RepositoryNotFoundError`（`:313`）、`GatedRepoError`（`:343`）、`EntryNotFoundError`（`:422`）、`LocalEntryNotFoundError`（`:467`）、`BadRequestError`（`:504`）；参数侧 `HFValidationError`（`:217`）；CLI 侧 `CLIError`（`:583`）。
- `HfApi` 是总客户端（`src/huggingface_hub/hf_api.py:2086`，`__init__` 在 `:2117`）：`whoami`（`:2178`）、`list_models`（`:2270`）、`list_repo_files`（`:3789`）、`create_repo`（`:4499`）、`delete_repo`（`:4711`）、`create_commit`（实现 `:4940`，重载声明 `:4903`/`:4921`）、`upload_file`（`:5537`）、`upload_folder`（`:5724`）、`super_squash_history`（`:4269`）、`list_inference_catalog`（`:9284`）、`create_bucket`（`:13553`）；配套返回值类型 `CommitInfo`（`:344`）、`RepoUrl`（`:504`）、`RepoFile`（`:645`）、`ModelInfo`（`:763`）、`DatasetInfo`（`:978`）、`SpaceInfo`（`:1112`）；文件尾还有本地 safetensors 元数据工具 `parse_local_safetensors_file_metadata`（`:14949`）与 `get_local_safetensors_metadata`（`:15001`）。`validate_hf_hub_args` 参数校验装饰器（`src/huggingface_hub/utils/_validators.py:42`，`validate_repo_id` 在 `:94`）贴在 164 个公开方法名中的 105 个上（AST 现算；Collections／Jobs／Endpoints／tags／papers 等较新的方法族不带）。

其余子系统全部挂在这条主线上：认证（token 解析）、下载缓存（HTTP/Xet 两条传输）、上传提交（commit 抽象）、文件系统视图（fsspec）、推理（Inference Providers + MCP）、托管算力（Jobs/Sandbox/Spaces/Endpoints）、CLI（把以上全暴露给终端）。

## 3 目录地图

16 个图谱层归并成六组（层名与文件数以图谱为准）：

- **工程配置与包门面（图谱层 1–2，12＋7 文件）**：根目录 12 个工程文件（README/AGENTS/CONTRIBUTING/SECURITY/setup.py/Makefile/pyproject 等）＋包入口、constants、errors、hf_api、`src/huggingface_hub/README.md`（用法速查，`src/huggingface_hub/README.md:1`）、dataclasses、py.typed。代表锚 `setup.py:103`、`src/huggingface_hub/__init__.py:49`。
- **utils 工具层（图谱层 3，36 文件）**：`src/huggingface_hub/utils/` 全目录，自身也是惰性门面（`src/huggingface_hub/utils/__init__.py:38` `_SUBMOD_ATTRS`、`:241` `_LazyUtilsModule`）。HTTP/认证/Xet/缓存扫描/校验器全在这层。
- **认证·下载·缓存（图谱层 4–5，3＋5 文件）**：`_login.py`、`_oauth.py`、`_oidc.py` 三入口（层 4）；`file_download.py`、`_snapshot_download.py`、`_local_folder.py`、`_tree_cache.py`、`_revision.py`（层 5）。
- **上传·文件系统·桶（图谱层 6–7，4＋2 文件）**：`_commit_api.py`、`lfs.py`、`_upload_pipeline.py`、`_commit_scheduler.py`（层 6）；`hf_file_system.py`、`_buckets.py`（层 7）。
- **算力·序列化·热重载·推理（图谱层 8–12，7＋8＋13＋36＋22 文件）**：算力资源（`_jobs_api.py` 等 7 个，层 8）；序列化与热重载（serialization/ 4 个＋_hot_reload/ 4 个，层 9）；推理客户端与 MCP（inference/ 顶层与 `_generated/` 5 个＋`_mcp/` 8 个，层 10）；任务类型 `_generated/types/` 34 个任务模块＋`base.py`＋`__init__.py`（层 11）；19 家提供商适配＋`__init__.py`／`_common.py`／`new_provider.md`（层 12）。
- **卡片集成·CLI·维护脚本·发版（图谱层 13–16，10＋33＋17＋12 文件）**：repocard/hub_mixin/templates 等（层 13）；cli/ 33 个文件（层 14）；仓根 `utils/` 维护脚本与安装器（层 15）；`utils/release_notes/`＋`.opencode/skills/hf-release-notes/`（层 16）。

注意同名文件：仓内 `__init__.py` ×12、`README.md` ×3、`setup.py` ×2（根目录与 `utils/hf/setup.py`）、`lfs.py` ×2（包根与 cli/）、`constants.py` ×2——引用必须带目录前缀。

## 4 核心子系统深读

① **认证五件套**。命令行/交互/notebook 登录：`login`（`src/huggingface_hub/_login.py:57`）、`logout`（`:120`）、`auth_switch`（`:162`）、`auth_list`（`:191`）、`interpreter_login`（`:284`）、`notebook_login`（`:335`）。令牌解析中枢 `get_token`（`src/huggingface_hub/utils/_auth.py:60`），OIDC 侧 `_get_token_from_oidc`（`:172`），OAuth 刷新 `_refresh_oauth_token_if_needed`（`:246`），多令牌按名存储 `get_stored_tokens`（`:360`）/`_save_token`（`:424`）。设备码流程 `request_device_code`/`poll_device_token`/`refresh_access_token`（`src/huggingface_hub/utils/_oauth_device.py:56`/`:84`/`:155`）。Space 内 FastAPI 挂 OAuth：`attach_huggingface_oauth`（`src/huggingface_hub/_oauth.py:125`）。CI 无密钥认证（Trusted Publishers）：`get_oidc_token`/`exchange_oidc_token`/`oidc_login`（`src/huggingface_hub/_oidc.py:76`/`:99`/`:129`）。

② **单文件下载**。`hf_hub_url` 把 repo+文件拼成 resolve URL（`src/huggingface_hub/file_download.py:211`）；两条传输：普通 `http_get`（`:334`）与 Xet `xet_get`（`:498`）。入口 `hf_hub_download`（`:784`）分叉成「到缓存目录」`_hf_hub_download_to_cache_dir`（`:1068`，ETag 校验＋blob 落盘＋symlink 快照）与「到本地目录」`_hf_hub_download_to_local_dir`（`:1313`，布局由 `_local_folder.py` 的 `get_local_download_paths` 决定，`src/huggingface_hub/_local_folder.py:230`）。离线探测 `try_to_load_from_cache`（`src/huggingface_hub/file_download.py:1523`）、元数据 `get_hf_file_metadata`（`:1617`）。已解析版本的表达是 `ResolvedRevision`（`src/huggingface_hub/_revision.py:4`）。

③ **快照与缓存**。`snapshot_download` 整仓并发下载（`src/huggingface_hub/_snapshot_download.py:47`）；`_tree_cache.py` 把每个 commit 的文件清单按 commit hash 落盘（`src/huggingface_hub/_tree_cache.py:14-21`，条目类 `TreeCacheEntry` 在 `:55`），commit 不可变故无需失效逻辑；`get_cached_repo_tree`（`src/huggingface_hub/_snapshot_download.py:595`）。缓存管理面：`scan_cache_dir`（`src/huggingface_hub/utils/_cache_manager.py:692`）、`HFCacheInfo`（`:384`）、`DeleteCacheStrategy`（`:261`）。

④ **Xet 与共享 blob**。Xet 会话由 `XetSessionHolder`（`src/huggingface_hub/utils/_xet.py:254`）持有、连接信息按需刷新（`refresh_xet_connection_info`，`src/huggingface_hub/utils/_xet.py:109`，文件数据 `XetFileData` 在 `:36`）。共享 blob 是缓存级跨仓去重存储：仓内 `blobs/<etag>` 是指向它的**相对符号链接**，配套 `.refs` 清单供删缓存时核对（模块 docstring `src/huggingface_hub/utils/_shared_blobs.py:17-18`，`_MANIFEST_SUFFIX=".refs"` 在 `:49`，`_make_temporary_symlink` 用 `os.path.relpath`＋`os.symlink` 在 `:374-377`）；`try_link_from_shared_store`（`:386`）落链接、`publish_blob_to_shared_store`（`:432`）发布、`sweep_shared_blob`（`:584`）清扫。Xet 依赖可选包 `hf-xet`（`setup.py:15`、extras `setup.py:48`，平台限定条件在 `setup.py:21`）。

⑤ **上传与提交**。统一抽象是 commit 操作：`CommitOperationAdd`（`src/huggingface_hub/_commit_api.py:141`）、`CommitOperationCopy`（`:87`）、`CommitOperationDelete`（`:56`）；大文件双通道——LFS `_upload_lfs_files`（`:465`，batch 协议在 `src/huggingface_hub/lfs.py:133` `post_lfs_batch_info`、`:236` `lfs_upload`）与 Xet `_upload_xet_files`（`src/huggingface_hub/_commit_api.py:552`）；payload 组装 `_prepare_commit_payload`（`src/huggingface_hub/_commit_api.py:909`）与发送 `_send_commit`（`src/huggingface_hub/_commit_api.py:1013`）。文件夹上传的流水线在 `_upload_pipeline.py`：协调线程每 256 个文件一批（`src/huggingface_hub/_upload_pipeline.py:19` 注释），`_UploadPipeline`（`:373`）、`pipelined_upload`（`:714`）——一批在提交时下一批已在传。定期自动提交本地文件夹用 `CommitScheduler`（`src/huggingface_hub/_commit_scheduler.py:30`，docstring `:32` 明说是通用「本地文件夹→Hub」而非 Space 专用）。

⑥ **文件系统与存储桶**。`HfFileSystem` 让 pandas 等直接开 `hf://` 路径（`src/huggingface_hub/hf_file_system.py:144`，文件句柄 `HfFileSystemFile` 在 `:1215`）；URI/挂载解析 `parse_hf_uri`/`parse_hf_mount`（`src/huggingface_hub/utils/_hf_uris.py:259`/`:443`，数据类 `HfUri`/`HfMount` 在 `:79`/`:207`）。桶子系统 CLI 与 Python 共用（`src/huggingface_hub/_buckets.py:14-17`）：`BucketInfo`（`:65`）、`SyncPlan`（`:302`）、`_compute_sync_plan`（`:562`）、`sync_bucket_internal`（`:1011`）。

⑦ **推理（Inference Providers＋MCP）**。`InferenceClient`（`src/huggingface_hub/inference/_client.py:122`）统一入口：`chat_completion`（`:452`）、`text_generation`（`:1945`）、`document_question_answering`（`:931`）、`feature_extraction`（`:1018`）、`image_to_image`（`:1275`）；共用件 `RequestParameters`（`src/huggingface_hub/inference/_common.py:57`）、`MimeBytes` 多模态编码（`:66`，`_open_as_mime_bytes` 实现在 `:126`）、文本生成错误解析（`:394`/`:423`）；异步镜像 `AsyncInferenceClient` 由脚本生成（`src/huggingface_hub/inference/_generated/_async_client.py:112`）；内部路由 `_ProxyClient`（`src/huggingface_hub/inference/_client.py:3345`）。19 家提供商经注册表分发（`src/huggingface_hub/inference/_providers/__init__.py:98` `PROVIDERS`、`:214` `get_provider_helper`，`PROVIDER_T` 19 取值在 `:72`），公共基类 `TaskProviderHelper`（`src/huggingface_hub/inference/_providers/_common.py:65`）。MCP/Tiny Agents：`MCPClient`（`src/huggingface_hub/inference/_mcp/mcp_client.py:55`）聚合多 server 工具，`Agent` 加 while 循环（`src/huggingface_hub/inference/_mcp/agent.py:13`、`:77`，停止条件 `:91-98`，轮数上限 `MAX_NUM_TURNS=10` 在 `src/huggingface_hub/inference/_mcp/constants.py:48`）。

⑧ **托管算力与工程化**。数据模型层：`JobHardware`/`JobInfo`/`JobSpec`/`ScheduledJobInfo`（`src/huggingface_hub/_jobs_api.py:28`/`:186`/`:338`/`:398`）、`SpaceHardware`/`Volume`/`SpaceRuntime`（`src/huggingface_hub/_space_api.py:68`/`:122`/`:195`）、`Sandbox`（`src/huggingface_hub/_sandbox.py:783`）与 `SandboxPool`（`:1313`）、`InferenceEndpoint`（`src/huggingface_hub/_inference_endpoints.py:116`，`.client`/`.wait`/`.scale_to_zero` 在 `:221`/`:264`/`:469`）；请求方法都在 HfApi 上。序列化：`split_state_dict_into_shards_factory`（`src/huggingface_hub/serialization/_base.py:50`）、`save_torch_model`/`split_torch_state_dict_into_shards`/`load_torch_model`（`src/huggingface_hub/serialization/_torch.py:47`/`:302`/`:375`）、DDUF 读写（`src/huggingface_hub/serialization/_dduf.py:91`/`:160`/`:249`）。热重载：`ReloadClient`（`src/huggingface_hub/_hot_reload/client.py:53`）经自研 `SSEClient`（`src/huggingface_hub/_hot_reload/sse_client.py:24`）逐副本读事件（`multi_replica_reload_events`，`src/huggingface_hub/_hot_reload/client.py:82`）。Webhooks：`WebhooksServer`（`src/huggingface_hub/_webhooks_server.py:37`）、`webhook_endpoint`（`:222`）、`WebhookPayload`（`src/huggingface_hub/_webhooks_payload.py:129`，pydantic 可选 `:18`）。

## 5 新人第一周路线（16 步导览排 5 天）

图谱 16 步导览（t01–t16）按依赖序排进 5 天；每天的动手命令均出自 `README.md:61-82` 与 `README.md:137-185`（读者执行，本文作者不执行）。

- **Day 1 总览与核心**（t01 总览与包入口、t02 HfApi 客户端核心、t03 HTTP 基础设施）：读 `README.md:86-98` 能力清单，过 `src/huggingface_hub/__init__.py:15-41` 两种模式，浏览 `HfApi` 方法面。动手：`pip install huggingface_hub`（`README.md:116`），然后 `hf --help`（`README.md:81`）。
- **Day 2 认证与下载**（t04 认证与令牌、t05 单文件下载与缓存、t06 快照下载与文件系统视图）：读 `_login.py`→`utils/_auth.py` 链路，跟一遍 `_hf_hub_download_to_cache_dir`。动手：`hf auth login`（`README.md:63`）；Python 侧 `hf_hub_download(repo_id="zai-org/GLM-5.2", filename="config.json")`（`README.md:138-140`）与 `snapshot_download("sentence-transformers/all-MiniLM-L6-v2")`（`README.md:146-148`）。
- **Day 3 发布与桶**（t07 Xet 传输与共享 blob、t08 上传与提交管线、t09 存储桶同步）：读三类 CommitOperation 与 `_upload_pipeline.py` 协调线程注释。动手：`hf upload username/my-cool-model ./model.safetensors`（`README.md:72`）、`hf buckets sync ./checkpoints hf://buckets/username/my-bucket`（`README.md:75`）。
- **Day 4 推理与 agent**（t10 Inference 推理客户端、t11 推理提供商适配、t12 MCP 与 Tiny Agents）：从 `InferenceClient.chat_completion` 到 providers 注册表再到 `_mcp/`。动手：`hf models ls --warm`（`README.md:66`）。
- **Day 5 收尾全景**（t13 序列化与热重载、t14 算力资源 API、t15 仓库卡片与框架集成、t16 CLI 与工程化收尾）：读 serialization/、`hub_mixin.py` 的 `ModelHubMixin`（`src/huggingface_hub/hub_mixin.py:66`），最后把 CLI 框架 `_framework.py` 读完。动手：`hf jobs run python:3.12 python -c "print('Hello from the cloud!')"`（`README.md:78`）；Python 侧 `create_repo`（`README.md:156-158`）与 `upload_folder`（`README.md:178-184`）。

## 6 构建与测试

- 质量：`make quality`＝ruff check＋format check＋五个校验/生成脚本＋`ty check src`（`Makefile:7-16`：`check_inference_input_params`、`check_static_imports`、`check_all_variable`、`generate_async_inference_client`、`generate_cli_reference`）。
- 格式化：`make style`＝ruff format＋fix，再以 `--update` 模式重生成静态导入/`__all__`/异步客户端/CLI 参考（`Makefile:18-24`）。`AGENTS.md:22` 要求提交前跑 `make style` 再 `make quality`。
- 推理类型守门：`make inference_check`＝`generate_inference_types.py`＋`check_task_parameters.py`（`Makefile:26-28`），更新模式 `inference_update`（`Makefile:30-32`）；卡片示例 `make repocard`（`Makefile:35-36`）。
- 测试：`make test`＝`pytest ./tests/`（`Makefile:39-40`）。pytest 配置在 `pyproject.toml:34-43`——`-Werror::FutureWarning --strict-markers`，并用 `xet`/`no_xet` marker 区分两条传输通道的测试（Xet vs non-Xet 双 CI job，`CONTRIBUTING.md:228` 有专门说明）；Inference 测试用 pytest-vcr 模拟（`CONTRIBUTING.md:250`）。
- 类型与 lint：mypy（`pyproject.toml:1`）＋ty（`:4`）＋ruff（`:60`，line-length 119 在 `:82`）＋tomlsort（`:95`）；pre-commit 7 个 hook（`.pre-commit-config.yaml:5-18`）。typing 依赖清单在 `setup.py:83-90` 且与 pre-commit 同步（`setup.py:81-82` 注释）。
- 安装器与安全：`utils/installers/install.sh`（`utils/installers/install.sh:3` 用法行）与 install.ps1 只读参考；`SECURITY.md:3`/`:7` 支持版本与漏洞上报、`:69` 威胁模型、`:88`/`:98` 范围内外。

## 7 设计哲学与坑

① **惰性加载是全局纪律**：包入口与 utils 都是惰性门面，任何「import 即耗时」的回归都违背设计；新增公开符号要同时改运行时映射与 `TYPE_CHECKING` 镜像两处，由 `make quality` 守门（`src/huggingface_hub/__init__.py:27-30`）。
② **生成物三族不可手改**：包入口静态导入（`utils/check_static_imports.py:105`）、异步推理客户端（`utils/generate_async_inference_client.py:73`，生成头见 `src/huggingface_hub/inference/_generated/_async_client.py:17-18`「Any change ... automatically reflected」）、任务类型（`src/huggingface_hub/inference/_generated/types/__init__.py:2`「Do not modify it manually」）。
③ **HTTP 基座换代**：2.x 用 httpx2 而非 requests/httpx（`src/huggingface_hub/errors.py:6`、`setup.py:22`）——读旧版资料或写集成时别按 requests 心智套。
④ **CLI 无 Typer 依赖**：`_framework.py` 只 vendored Typer 的一小片、直接依赖 Click 公共 API（`src/huggingface_hub/cli/_framework.py:14-25`），入口用 `typer_factory`＋`LazyHfGroup` 惰性注册（`src/huggingface_hub/cli/hf.py:141-150`）而非 `app.add_typer`。
⑤ **已知坑与勘误（8 条，全部源码核实）**：1) `CLAUDE.md` 是 `AGENTS.md` 软链，图谱里是两个同内容节点；2) `AGENTS.md:29` 说 hf_api.py「~11k lines」，实际 15,298 行；3) `AGENTS.md:34` 列的 `_upload_large_folder.py` 在 HEAD 树里不存在（浅克隆查不到删除史，勿写删除时间）；4) `AGENTS.md:52` 说提供商「24+」，实际 `PROVIDER_T` 19 取值、providers 目录 19 个 provider 模块（`src/huggingface_hub/inference/_providers/__init__.py:72`）；5) `AGENTS.md:70`/`:76` 把 CLI 说成 Typer app，实际入口 `typer_factory`（`src/huggingface_hub/cli/_cli_utils.py:733`），源码顶层无 `import typer`；6) `AGENTS.md:59` 写 `scan-cache`/`delete-cache`，实际命令是 `hf cache ls/rm/prune/verify`（`src/huggingface_hub/cli/cache.py:428`/`:592`/`:697`/`:794`）；7) `AGENTS.md:108` 的 `docs/sources/en/guides/cli.md` 是笔误（正确为 docs/source/，docs/ 未入图）；8) 四个 0 字节文件无锚可引：`inference/__init__.py`、`inference/_generated/__init__.py`、`inference/_mcp/__init__.py`、`src/huggingface_hub/py.typed`。另：`AGENTS.md:86` 提到的 `FormatWithAutoOpt` 在源码中不存在，实际类型别名是 `FormatOpt`（`src/huggingface_hub/cli/_cli_utils.py:404`）。
⑥ **图谱使用注意**：知识图谱（`.understand-anything/knowledge-graph.json`，2226 节点/3855 边/16 层/16 步）是导航不是事实源——同一全路径的同名定义只建首个节点、12 个 `__init__.py` 的节点名都叫目录名（按 filePath 区分）；一切以现读源码为准。`src/huggingface_hub/inference/_generated/_async_client.py` 的「49 个方法」图层说法按 AST 复核为 41 个公开 def（见 explain-06）。

## 8 深入索引

- explain 12 篇（同目录 `../explain/`）：01 根目录工程配置与包入口 · 02 utils 工具层 · 03 认证下载缓存 · 04 上传提交文件系统存储桶 · 05 托管算力序列化热重载 · 06 Inference 客户端与 MCP · 07 推理任务类型 · 08 推理提供商适配 · 09 仓库卡片与框架集成 · 10 hf 命令行 · 11 仓库维护脚本与安装器 · 12 发版工具链。
- 图谱与中间产物：`$REPO/.understand-anything/knowledge-graph.json`（终图）、`onboard-input.json`（16 层＋16 步＋枢纽精简版）、`intermediate/phase4-input.json`（227 文件全集）、`intermediate/batch-*.json`（逐文件节点摘要索引）、`layers.json`/`tour.json`（图层与导览原文）——均在仓内，只读。
- DeepWiki 快照：仓内 `deepwiki/` 目录（未入图、可能滞后于 HEAD），只作背景参考。
- 官方面：`README.md:189-202` 讲第三方库与 Hub 集成路线；贡献流程 `CONTRIBUTING.md`；`utils/hf/README.md:29-30` 讲 `uvx hf` 壳包定位（「只提供 CLI、不能当包导入」）。
