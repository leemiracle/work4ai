# explain-04 · 上传提交、文件系统与存储桶

对象：图谱层 6–7 共 6 个文件——提交操作抽象 `src/huggingface_hub/_commit_api.py`、LFS batch 协议 `src/huggingface_hub/lfs.py`、流式上传管线 `src/huggingface_hub/_upload_pipeline.py`、定时调度器 `src/huggingface_hub/_commit_scheduler.py`、fsspec 文件系统 `src/huggingface_hub/hf_file_system.py`、桶同步核心 `src/huggingface_hub/_buckets.py`。锚＝仓相对路径:行号。

## 1 角色定位

这一组是 Hub 的「写路径」加两个旁路消费者。写路径分三个层次：最底层是**操作抽象**——`_commit_api.py` 把「往仓库提交什么」建模成三种 operation 对象，并负责 LFS/Xet 两条上传通道与 commit payload 的组装；中间层是**流式管线**——`_upload_pipeline.py` 用「协调线程＋提交线程」把上万文件的文件夹拆成多个 commit 流式上传；顶层是**周期调度**——`_commit_scheduler.py` 让训练脚本每几分钟自动推一次 checkpoint。两个旁路：`hf_file_system.py` 把仓库（和桶）挂载成 fsspec 文件系统供 pandas/datasets 等生态直读；`_buckets.py` 是与 repo 平级的「通用存储桶」双向同步核心，CLI 与 Python API 共用（模块 docstring `src/huggingface_hub/_buckets.py:14-17`）。`lfs.py` 单独承担 git-lfs batch 开放协议的客户端实现。

## 2 内部结构

**操作抽象**。`_commit_api.py` 定义三种操作：`CommitOperationAdd`（`src/huggingface_hub/_commit_api.py:141`）、`CommitOperationDelete`（`:56`）、`CommitOperationCopy`（`:87`）。Add 是主角：`path_in_repo`＋`path_or_fileobj` 两字段对外（`:165-166`），`path_or_fileobj` 接受 str/Path/bytes/BinaryIO 四种形态（docstring `:148-153`），`__post_init__`（`:188`）负责校验并计算 `upload_info`（样本大小与 sha256）。真正让管线成为可能的是一批内部状态字段（`:169-186`）：`_upload_mode`（"lfs" 或 "regular"，问过 Hub 才知道）、`_should_ignore`（服务端 .gitignore 判定）、`_remote_oid`（远端已存在的 OID——判断「这次提交会不会是空的」全靠它）、`_is_uploaded`/`_is_committed`（两阶段完成标记）。上传通道两个函数：`_upload_lfs_files`（`:465`）与 `_upload_xet_files`（`:552`）；随后 `_prepare_commit_payload`（`:909`）把操作列表翻译成逐操作的 dict 迭代器，`_send_commit`（`:1013`）拼成 ndjson POST 到 Hub 的 `/commit`。

**LFS batch 协议**。`post_lfs_batch_info`（`src/huggingface_hub/lfs.py:133`）按 git-lfs 的 batch 规范向 Hub 声明一批文件（oid＋size），Hub 返回每文件的动作——要么给上传 URL，要么直接说「已存在」；默认 transfers 是 `["basic", "multipart"]`（`:188`）。`lfs_upload`（`src/huggingface_hub/lfs.py:236`）执行单文件上传，分块读文件靠 `SliceFileObj`（`src/huggingface_hub/utils/_lfs.py:22`，把文件对象限定在窗口内）。注意同名文件：`src/huggingface_hub/lfs.py` 是协议客户端、`src/huggingface_hub/utils/_lfs.py` 是读文件工具，引用务必带目录前缀。

**流式管线**。`_upload_pipeline.py` 的模块 docstring（`src/huggingface_hub/_upload_pipeline.py:15-31`）就是设计文档：①**协调线程**（调用方线程）每 256 个文件向 Hub 问一次三分类——regular git blob / xet 文件 / 被忽略（`:19-20`）；regular 直接积累，xet 文件注册进 `XetSession` 上传提交（分块、去重、重试都在后台做，协调线程继续走）；**Python 侧零 sha256 计算**——hf_xet 在分块时单遍读取顺带算出（`:21-23`）。②攒够一批（自适应批大小）就交给**提交线程**：等 xet 上传汇合、丢弃未变更文件（`_remote_oid` 对比）、为这批建 git commit——**提交期间协调线程已在传下一批**（`:24-27`）。③中断后重跑同一调用即续传：已提交文件被识别为 no-op、已上传分块被 xet 后端去重，「传输约 0 字节」（`:28-30`）。实现类是 `_UploadPipeline`（`:373`），公开入口 `pipelined_upload`（`:714`）。

**定时调度**。`CommitScheduler`（`src/huggingface_hub/_commit_scheduler.py:30`）按固定间隔把本地文件夹推上 Hub：`every` 默认 5 分钟（docstring `:45`、签名 `:106`）；推荐用法是上下文管理器——退出时保证 stop 并触发最后一次提交（`:34-35`）；`squash_history` 参数（`:61-63`）在仓库长大后压扁历史避免性能劣化。典型场景是训练循环里 append 日志/csv，调度器在旁边周期性上传（示例 `:67-82`）。

**fsspec 文件系统**。`HfFileSystem`（`src/huggingface_hub/hf_file_system.py:144`）继承 `fsspec.AbstractFileSystem`，支持 `hf://` 路径：模型/数据集/Space 三类（`:153-161`）加桶路径 `hf://buckets/<bucket-id>/...`（`:163-167`）。类级缓存由定制 `_Cached` metaclass（`:91-141`）接管，相对 fsspec 原版的三点改进写在 `:100-104`：tokenize 不掺 pid、对参数默认值与顺序鲁棒、**子线程新实例直接继承主线程实例的缓存状态**（`:130-134`）——这对「主线程建了 fs、DataLoader worker 线程再建一个」的场景是实质优化。文件级抽象 `HfFileSystemFile`（`:1215`）继承 `AbstractBufferedFile`。docstring 的 WARNING（`:148-151`）值得当真：兼容层有额外开销，能用 `HfApi` 就别绕道 fsspec。

**桶同步**。`_buckets.py` 的数据结构三层：`BucketInfo`（`:65`）描述桶元信息；`SyncOperation`（`:288-298`）是单个同步动作——action 四值 `upload/download/delete/skip`（`:292`）、`reason` 人读理由、双侧 `local_mtime`/`remote_mtime`；`SyncPlan`（`:302`）聚合全部操作并给 `summary()`（`:310-322`）输出四类计数与总字节数。计划生成在 `_compute_sync_plan`（`:562`）：先判定方向——source/dest 恰一端是桶路径，否则 ValueError（`:583-584`）；逐文件决策链在 `:549-559`——`ignore_times` 模式只看大小、默认模式看「大小不同或源头更新」；`FilterMatcher`（`:330`）做 include/exclude 模式匹配且**全平台大小写敏感**（docstring `:333-334`）。执行入口 `sync_bucket_internal`（`:1011`）被 CLI 的 `sync` 命令（`src/huggingface_hub/cli/buckets.py:616`）调用；桶路径的解析与判定依赖 `parse_hf_uri`（`src/huggingface_hub/utils/_hf_uris.py:259`）返回的 `HfUri`（`:79`）对象——`_buckets.py:278-280` 正是用 `parse_hf_uri(path).is_bucket` 判定桶路径。

## 3 外部连接

上游入口三件：Python 用户最常用 `HfApi.upload_folder`（`src/huggingface_hub/hf_api.py:5724`）与大文件夹变体，内部都落到 `pipelined_upload`；`create_commit`（`src/huggingface_hub/hf_api.py:4940`）是单 commit 的公开包装，操作列表就是 `_commit_api.py` 的三类对象；`hf upload` 命令是 CLI 侧包装。`CommitScheduler` 内部同样持一个 `HfApi`（可注入自定义 token/UA，`src/huggingface_hub/_commit_scheduler.py:64-65`）。`hf_file_system.py` 的注册入口在 `setup.py:122` 的 fsspec entry point（`hf` scheme）；消费者是 pandas/datasets/任何 fsspec 生态。`_buckets.py` 的 CLI 侧是 `cli/buckets.py`（sync 命令 `src/huggingface_hub/cli/buckets.py:616`）。依赖侧：管线 import `_commit_api` 的 `_fetch_upload_modes` 等（`src/huggingface_hub/_upload_pipeline.py:42-45`）；xet 通道依赖可选包 hf_xet 与 `XetSessionHolder`（`src/huggingface_hub/utils/_xet.py:254`）；哈希与 git 哈希用 `utils/sha.py`；桶同步的本地侧复用 `_validate_relative_filename`（`_buckets.py:33` 从 `_local_folder.py` 导入）。

## 4 数据流

**一次大文件夹上传**：用户 `upload_folder(repo_id, folder_path)`（`src/huggingface_hub/hf_api.py:5724`）→ 扫描本地文件构建 `CommitOperationAdd` 列表（`src/huggingface_hub/_commit_api.py:141`）→ `pipelined_upload`（`src/huggingface_hub/_upload_pipeline.py:714`）起两条线：协调线程每 256 文件问 Hub 三分类（`:19-20`）——LFS 类走 `_upload_lfs_files`（`src/huggingface_hub/_commit_api.py:465`）→ `post_lfs_batch_info`（`src/huggingface_hub/lfs.py:133`）拿上传指令 → `lfs_upload`（`:236`）分块上传；xet 类注册进 XetSession 后台上传（`_upload_xet_files` `src/huggingface_hub/_commit_api.py:552`）；攒批后提交线程过滤掉 `_remote_oid` 未变的文件、调 `_prepare_commit_payload`（`:909`）＋`_send_commit`（`:1013`）落 commit，同时协调线程已在传下一批。**一次桶同步**：`hf buckets sync ./dir hf://buckets/my-bucket/`（`src/huggingface_hub/cli/buckets.py:616`）→ `sync_bucket_internal`（`src/huggingface_hub/_buckets.py:1011`）→ `_compute_sync_plan`（`:562`）列双侧清单、逐文件比大小与 mtime 产 `SyncPlan`（`:302`）→ 逐操作执行 upload/download/delete，skip 直接跳过 → `summary()` 报数。**一次 fsspec 读**：`pandas.read_csv("hf://datasets/org/repo/data.csv")` → fsspec 经 entry point 找到 `HfFileSystem`（`src/huggingface_hub/hf_file_system.py:144`，metaclass 缓存命中 `:123-126`）→ 目录列举走 `HfApi.list_repo_tree`（`_ls_tree` `:519`、调用在 `:608`）→ 内容直接经 `http_get` 拉取（`get_file` `:1166`；`HfFileSystemFile` `:1215` 包装成可 range 读的文件对象，走 `http_backoff` `:1240`）——既不经 `hf_hub_download`，也不碰 `_tree_cache.py`。

## 5 设计决策

① **操作对象化＋两阶段状态**：把「意图」（Add/Delete/Copy）与「传输细节」分离，`_upload_mode`/`_remote_oid`/`_is_uploaded`/`_is_committed` 四个内部字段（`src/huggingface_hub/_commit_api.py:169-186`）让上层管线可以随时暂停、恢复、跳过——断点续传的前提是状态挂在操作上而非全局。② **多 commit 流水线而非单个巨大 commit**：256 文件一批问询、提交与上传重叠（`src/huggingface_hub/_upload_pipeline.py:19-27`），内存有界且失败爆炸半径小；重跑即续传（`:28-30`）把幂等性做进协议层。③ **Python 零 sha256**：让 hf_xet 在分块的单遍读取里顺带算哈希（`:21-23`），避免 Python 侧再读一遍大文件。④ **LFS 走开放协议**：`post_lfs_batch_info` 说的是 git-lfs batch 规范（`src/huggingface_hub/lfs.py:133`），与 git-lfs 互操作而非私有 API。⑤ **fsspec 兼容层自认二等公民**：docstring 直接警告开销（`src/huggingface_hub/hf_file_system.py:148-151`），但 metaclass 仍精修缓存行为（`:100-104`）——兼容是给生态的，不是给追求性能的用户的。⑥ **同步先计划后执行**：`SyncPlan` 可整体序列化（`bucket_file` 字段标注不进计划文件，`src/huggingface_hub/_buckets.py:298`），diff 与执行分离，方便预览（dry-run）与审计。

## 6 新人提示

- 两个 `lfs.py` 别混：`src/huggingface_hub/lfs.py` 是 batch 协议客户端，`src/huggingface_hub/utils/_lfs.py` 是 SliceFileObj 读文件工具；写锚必须带完整前缀。
- 判断「为什么我的 commit 是空的」：看 Add 的 `_remote_oid`（`src/huggingface_hub/_commit_api.py:178-180`）——内容已在远端就会被提交线程丢弃（`src/huggingface_hub/_upload_pipeline.py:25`），这是特性不是 bug。
- `CommitScheduler` 一定用 `with`（`src/huggingface_hub/_commit_scheduler.py:34-35`）；裸起实例在脚本异常退出时会丢最后一次变更。
- 桶同步的默认对比是「大小或 mtime」（`src/huggingface_hub/_buckets.py:554-559`）；`--ignore-times` 只看大小，想强制全量传加 `--delete` 组合要看清方向——方向由哪端是桶路径决定（`:580-584`）。
- `HfFileSystem` 出性能问题先读 WARNING（`src/huggingface_hub/hf_file_system.py:148-151`）再决定是否换 `HfApi` 直连；多线程场景记住 metaclass 会把主线程实例状态搬给子线程新实例（`:130-134`），线程各自 new fs 不会冷启动。
- 上传路径调参优先级：`_upload_pipeline` 的批大小是自适应的（`:24`），不要在外层自己切文件列表——手工分批会破坏「提交期间传下一批」的重叠。
- `CommitOperationAdd.path_or_fileobj` 传 bytes 或文件对象时必须支持 seek/tell（`src/huggingface_hub/_commit_api.py:153`）；StringIO 虽有 seek/tell，但不是二进制 `BufferedIOBase`，在 `__post_init__` 的类型检查就被拒（`:199-205`）。
