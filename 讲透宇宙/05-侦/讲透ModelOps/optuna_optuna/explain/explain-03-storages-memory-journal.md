# 03 存储抽象、内存、缓存、心跳与 Journal 日志存储（图谱层 5，11 文件）

## 1. 角色定位

这一层定义「trial 数据住哪里」。`BaseStorage`（`optuna/storages/_base.py`）是全仓存储契约的唯一真相源，约 30 个抽象方法覆盖 study CRUD（如 `create_new_study` 在 `optuna/storages/_base.py:52`）、trial 生命周期（`create_new_trial` 在 `optuna/storages/_base.py:231`、`set_trial_state_values` 在 `optuna/storages/_base.py:342`）与读写（`get_trial` 在 `optuna/storages/_base.py:444`、`get_all_trials` 在 `optuna/storages/_base.py:461`）。本层给出三个实现：单进程 `InMemoryStorage`、套在 RDB 外的缓存与心跳支撑件，以及 Journal——把全部写操作记成仅追加日志再重放的分布式后端（文件或 Redis 承载）。

## 2. 内部结构

- **工厂与导出**：`optuna/storages/__init__.py` 的 `get_storage` 按 URL 分流；对 `redis` 开头的 URL 直接抛 `ValueError`（`optuna/storages/__init__.py:47-50`）——`RedisStorage` 已在 v3.1.0 移除，指引改用 `JournalRedisBackend`。
- **InMemory**（`optuna/storages/_in_memory.py`）：纯内存 dict 结构。状态迁移只允许 WAITING→RUNNING（`optuna/storages/_in_memory.py:276-277`，其余返回 False）；`get_all_trials` 只取 WAITING 时走 `_prev_waiting_trial_number` 跳读快路径（`optuna/storages/_in_memory.py:386-396`），`deepcopy` 开关决定每返回 trial 做深拷贝还是浅拷贝。
- **缓存**（`optuna/storages/_cached_storage.py`）：`_CachedStorage(BaseStorage, BaseHeartbeat)`（`optuna/storages/_cached_storage.py:36`）给 RDB 套读缓存，`_StudyInfo`（`optuna/storages/_cached_storage.py:22`）按 study 缓存 trial 快照。
- **心跳**（`optuna/storages/_heartbeat.py`）：`BaseHeartbeat`（`optuna/storages/_heartbeat.py:18`）约定期打点；`HeartbeatThread`（`optuna/storages/_heartbeat.py:117`）后台线程、`get_heartbeat_thread`（`optuna/storages/_heartbeat.py:147`）取线程、`fail_stale_trials`（`optuna/storages/_heartbeat.py:156`）把超时未打点的 RUNNING trial 判 FAIL、`is_heartbeat_enabled`（`optuna/storages/_heartbeat.py:195`）探测开关。
- **回调件**（`optuna/storages/_callbacks.py`，注意与 `optuna/_callbacks.py` 同名不同目录）：`RetryHeartbeatStaleTrialCallback`（`optuna/storages/_callbacks.py:17`）重试心跳判死的 trial，`RetryFailedTrialCallback`（`optuna/storages/_callbacks.py:135`）继承它再扩展。
- **Journal 族**（`optuna/storages/journal/`）：`BaseJournalBackend`（`optuna/storages/journal/_base.py:10`，读 `optuna/storages/journal/_base.py:22`、写 `optuna/storages/journal/_base.py:38`）、快照接口 `BaseJournalSnapshot`（`optuna/storages/journal/_base.py:49`）；文件后端 `JournalFileBackend` 与 Redis 后端 `JournalRedisBackend`（导出于 `optuna/storages/journal/__init__.py:13` 与 `optuna/storages/journal/__init__.py:17`）；重放引擎 `JournalStorage`。v4.0.0 弃用的 `JournalFileStorage` 等旧名刻意不再导出（`optuna/storages/journal/__init__.py:9` 注释）。

## 3. 外部连接

`get_storage` 被 `create_study`／CLI 消费；`Study` 全部读写经本层协议落到具体后端。Journal 与 RDB/gRPC（层 6／层 7）构成三代可持久化选项，选型时 Journal 胜在无外部数据库依赖、RDB 胜在即席 SQL 查询。心跳支撑件与 RDB 协作（`_CachedStorage` 直接实现 `BaseHeartbeat`）；Journal 是 gRPC 代理不支持的存储形态（`optuna/storages/_grpc/server.py:75-78`，issue 6084）。`fail_stale_trials` 挂在 `Study.optimize` 的失败重试回调链上。`optuna/testing/pytest_storages.py:37` 的 46 用例 `StorageTestCase` 对本层与 RDB/gRPC 全部后端跑同一套断言。

## 4. 数据流

**Journal 写路径**：业务写操作 → `JournalStorage` 序列化成一条日志 dict → `append_logs` 追加到后端（文件 append 或 Redis eval）→ 本地重放更新 `_replay_result`。当 study/trial 编号是 100 的倍数且后端实现 `BaseJournalSnapshot` 时，把 `pickle.dumps(self._replay_result)` 存快照（`optuna/storages/journal/_storage.py:173-178` study 侧、`optuna/storages/journal/_storage.py:275-280` trial 侧，间隔常量 `SNAPSHOT_INTERVAL = 100` 在 `optuna/storages/journal/_storage.py:38`）——注意触发条件是「新建对象编号为 100 倍数」，不是「每 100 条日志」。**读路径**：新进程先 `load_snapshot`（有则从 pickle 恢复）再追放其后日志。**并发**：文件后端用符号链接锁，从 0.001s 起指数退避、每 10s 警告一次（`optuna/storages/journal/_file.py:152-153`），锁文件 mtime 超过 `grace_period`（缺省 30s）未变视为死锁强制释放（`optuna/storages/journal/_file.py:179-188`），写中途崩溃的恢复走 `.rename` 后缀文件（`optuna/storages/journal/_file.py:20`）；Redis 后端读日志缺号时从 0.1s 翻倍自旋封顶 10s（`optuna/storages/journal/_redis.py:63-69`），初始化 `setnx log_number -1`、非 cluster 模式用单条 `eval` Lua 脚本原子完成自增与写入（`optuna/storages/journal/_redis.py:77-80`）。

## 5. 设计决策

1. **快照以对象编号为轴**：以 study_id/trial_id 的 100 倍数触发（`optuna/storages/journal/_storage.py:38`），语义是「新建第 N 百个对象时定格」，实现简单且与日志序号解耦。
2. **死锁治理两派**：文件锁靠宽限期 + 强制释放（信任 mtime），Redis 靠自旋等待（信任最终一致）；RDB 则干脆把拥堵治理交给 DB 管理员（见层 6 的非指数退避）——三个后端三种哲学。
3. **InMemory 的 WAITING 快路径**（`optuna/storages/_in_memory.py:386-396`）：`enqueue_trial` 大量排队时避免全量扫描，用 `_prev_waiting_trial_number` 记住扫描水位。
4. **心跳判活是 RDB 专属能力**：`is_heartbeat_enabled`（`optuna/storages/_heartbeat.py:195`）探测存储是否支持，`InMemoryStorage` 天然单进程无需心跳——这就是「不在 optimize 循环里用 ask」要告警的根因（`optuna/study/study.py:579-580`）。
5. **旧类名不进 `__all__`**（`optuna/storages/journal/__init__.py:9`）：弃用类保留 import 兼容但不再宣传，新代码只该看到 `*Backend` 命名。

## 6. 新人提示

- 调试分布式死锁先看 `optuna/storages/journal/_file.py:179-188` 的宽限期逻辑：`grace_period` 小于 3s 会警告（长操作会被误判死锁强抢）。
- Redis 读自旋单次退避封顶 10s（`optuna/storages/journal/_redis.py:63-69`）：`while True` 循环从 0.1s 翻倍到单次 10s 持续等待、**不会超时抛错**，若写端崩溃丢号会永久阻塞。
- `deepcopy=False` 的 `get_all_trials` 返回浅拷贝，改返回对象会污染存储内态——只读场景才敢关。
- 想新增存储后端：实现 `BaseStorage` 全部方法，然后跑 `optuna/testing/pytest_storages.py` 的参数化用例即可验证合规（`optuna/testing/storages.py:34` 的 `STORAGE_MODES` 加一行）。
- `optuna/storages/_callbacks.py` 与 `optuna/_callbacks.py` 同名：前者是 optimize 重试回调，后者是 `MaxTrialsCallback`——grep 记得带目录。
