# 04 RDB 关系存储与 Alembic 迁移链（图谱层 6，16 文件）

## 1. 角色定位

`RDBStorage`（`optuna/storages/_rdb/storage.py:106`，继承 `BaseStorage, BaseHeartbeat`）是最常用的持久后端：SQLite／PostgreSQL／MySQL 通吃，trial 历史即席可查，且是 gRPC 存储代理唯一支持的底层形态（`optuna/storages/_grpc/server.py:75-78`）。数据模型在 `optuna/storages/_rdb/models.py`（12 张 ORM 表），schema 演化交给 Alembic——`optuna/storages/_rdb/alembic/versions/` 下 10 个迁移文件串成一条从 v0.9.0 到 v3.2.0 的单向链。生产环境长寿命数据库能否随版本升级，完全取决于这条链的完备性。

## 2. 内部结构

- **ORM 模型**（`optuna/storages/_rdb/models.py`）：12 张表——studies（`optuna/storages/_rdb/models.py:57`）、study_directions（`optuna/storages/_rdb/models.py:94`）、study_user_attributes（`optuna/storages/_rdb/models.py:111`）、study_system_attributes（`optuna/storages/_rdb/models.py:143`）、trials（`optuna/storages/_rdb/models.py:175`）、trial_user_attributes（`optuna/storages/_rdb/models.py:343`）、trial_system_attributes（`optuna/storages/_rdb/models.py:375`）、trial_params（`optuna/storages/_rdb/models.py:407`）、trial_values（`optuna/storages/_rdb/models.py:456`）、trial_intermediate_values（`optuna/storages/_rdb/models.py:519`）、trial_heartbeats（`optuna/storages/_rdb/models.py:589`）、version_info（`optuna/storages/_rdb/models.py:614`）。SQLAlchemy 1.3 兼容 shim 在 `optuna/storages/_rdb/models.py:29-31`。
- **存储实现**（`optuna/storages/_rdb/storage.py`，1,241 行）：构造器（`optuna/storages/_rdb/storage.py:206`）建 engine 与 scoped_session；`create_new_trial`（`optuna/storages/_rdb/storage.py:456`）委托 `_create_new_trial`（`optuna/storages/_rdb/storage.py:459`，死锁重试在此）；`set_trial_state_values`（`optuna/storages/_rdb/storage.py:670`）；`remove_session`（`optuna/storages/_rdb/storage.py:1006`）；`upgrade`（`optuna/storages/_rdb/storage.py:1021`）供 CLI `storage upgrade` 调用；版本管理器 `_VersionManager`（`optuna/storages/_rdb/storage.py:1096`，`_init_version_info_model` 在 `optuna/storages/_rdb/storage.py:1109`）。
- **Alembic 配置**：`optuna/storages/_rdb/alembic.ini:5` 指 script_location；`optuna/storages/_rdb/alembic/env.py:25` 挂 `models.BaseModel.metadata` 作 target_metadata、在线迁移走 `run_migrations_online`（`optuna/storages/_rdb/alembic/env.py:54`）；`script.py.mako` 是迁移文件模板。
- **迁移链**（每文件头部 `revision`／`down_revision` 串链）：v0.9.0.a（`optuna/storages/_rdb/alembic/versions/v0.9.0.a.py:13-14`，down_revision=None 起点，`create_table` ×9 建全库）→ v1.2.0.a（`optuna/storages/_rdb/alembic/versions/v1.2.0.a.py:14-15`）→ v1.3.0.a（`optuna/storages/_rdb/alembic/versions/v1.3.0.a.py:24-25`，给 trials 批量加 number 列 `:54`）→ v2.4.0.a（`optuna/storages/_rdb/alembic/versions/v2.4.0.a.py:32-33`）→ v2.6.0.a（`optuna/storages/_rdb/alembic/versions/v2.6.0.a_.py:14-15`）→ v3.0.0.a（`optuna/storages/_rdb/alembic/versions/v3.0.0.a.py:48-49`）→ v3.0.0.b（`optuna/storages/_rdb/alembic/versions/v3.0.0.b.py:28-29`）→ v3.0.0.c（`optuna/storages/_rdb/alembic/versions/v3.0.0.c.py:27-28`）→ v3.0.0.d（`optuna/storages/_rdb/alembic/versions/v3.0.0.d.py:27-28`）→ v3.2.0.a（`optuna/storages/_rdb/alembic/versions/v3.2.0.a_.py:13-14`，链尾）。

## 3. 外部连接

`get_storage` 遇 `sqlite:///`／`postgresql+` 等 URL 即建 `RDBStorage`；`optuna/storages/_cached_storage.py:36` 的 `_CachedStorage` 默认包一层读缓存；心跳判活靠本层的 `trial_heartbeats` 表（`optuna/storages/_rdb/models.py:589`）配合 `optuna/storages/_heartbeat.py`。CLI 的 `storage upgrade` 子命令（`optuna/cli.py:823` 表项）直通 `upgrade()`（`optuna/storages/_rdb/storage.py:1021`）。gRPC 代理（层 7）在服务端实例化的正是 `RDBStorage`。`optuna/testing/pytest_storages.py:37` 的 46 用例对它逐条断言。

## 4. 数据流

建 trial 的并发安全路径：`_create_new_trial`（`optuna/storages/_rdb/storage.py:459`）持锁计算 trial.number 防竞态，死锁（`StorageInternalError`）最多重试 5 次（`MAX_RETRIES = 5`，`optuna/storages/_rdb/storage.py:500`），每次退避 `time.sleep(random.random() * 2.0)`（`optuna/storages/_rdb/storage.py:519`）——注释（`optuna/storages/_rdb/storage.py:517-518`）明言「拥堵治理交给 DB 管理员」，刻意不用指数退避。读路径默认被 `_CachedStorage` 截流：命中即返回缓存快照，miss 才落 SQL。心跳侧，宽限期缺省为心跳间隔两倍（`optuna/storages/_rdb/storage.py:1056-1057`）。schema 升级流：新版本代码打开旧库 → `_VersionManager` 比对 version_info 表 → 逐级执行 Alembic 迁移；读出的 trial 经 `RDBStorage._build_frozen_trial_from_trial_model`（`optuna/storages/_rdb/storage.py:925`）反查拼装回 `FrozenTrial`。

## 5. 设计决策

1. **非指数退避是立场不是疏忽**（`optuna/storages/_rdb/storage.py:517-519`）：分布式死锁的病根在 DB 调度，客户端指数退避只会拖长全局收敛——治拥堵是 DBA 的职责。
2. **迁移只保证升级**：三处降级残缺各有成因——`optuna/storages/_rdb/alembic/versions/v3.0.0.c.py:191` 误引不存在的 `IntermediateValueModel.FloatTypeEnum`（执行 downgrade 必 AttributeError，正确写法见 `optuna/storages/_rdb/alembic/versions/v3.0.0.d.py:193` 的 `TrialValueModel.TrialValueType`）；`optuna/storages/_rdb/alembic/versions/v3.2.0.a_.py:24-28` 注释明示 MySQL 上 DROP INDEX 被外键约束挡住不可降；`optuna/storages/_rdb/alembic/versions/v2.4.0.a.py:185-187` 留空 `pass`＋TODO。升级前请备份，降级路线从未被承诺。
3. **版本表双轨**：version_info 表（`optuna/storages/_rdb/models.py:614`）与 Alembic 版本表并存，`_VersionManager`（`optuna/storages/_rdb/storage.py:1096`）负责对齐两套版本口径。
4. **旧版 SQLAlchemy 兼容**：`optuna/storages/_rdb/models.py:29-31` 的 import shim 服务 SQLAlchemy ≤1.3，运行依赖只要求 `>=1.4.2`（`pyproject.toml:38`）。
5. **迁移文件按功能版本命名**（`vX.Y.Z.a` 序列），文件名尾部下划线（如 `v2.6.0.a_.py`）规避 Python 标识符限制——定位迁移时按文件名而非 revision id 搜索。

## 6. 新人提示

- 长寿数据库升级顺序：备份 → `optuna storage upgrade --storage <url>`（`optuna/cli.py:823`）→ 验证 version_info；切勿让新代码直接打开旧库自动迁移生产数据。
- 排查「trial 编号重复」类 bug 从 `optuna/storages/_rdb/storage.py:459` 的锁注释读起——trial.number 计算不是原子操作。
- 心跳宽限期 = 2×interval（`optuna/storages/_rdb/storage.py:1056-1057`）：调小 interval 记得同步评估 grace，否则网络抖动会把 RUNNING trial 误判 FAIL。
- 改 ORM 模型必须同时新增 Alembic 迁移文件并接好 `down_revision` 链（参照 `optuna/storages/_rdb/alembic/versions/v3.2.0.a_.py:13-14` 的链尾接法），漏接会分叉。
- Alembic 目录被 mypy 排除（`.pre-commit-config.yaml:15-34`），迁移文件里的类型错误静态检查抓不到，改动要自测。
