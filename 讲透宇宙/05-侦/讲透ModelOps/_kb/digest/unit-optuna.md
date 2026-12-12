---
unit: unit-optuna
title: Optuna ONBOARDING（optuna/optuna @0f1cc4c5）
type: audit
source: ../optuna_optuna/onboarding/ONBOARDING.md
level: 工程
topics: [Optuna, HPO 超参优化, define-by-run, TPE 采样器, GP 贝叶斯优化, 存储后端 Journal/RDB/gRPC, PED-ANOVA 重要性, Alembic 迁移, 剪枝器, 源码级坑]
related: [card-05-automation-management, doc-00-overview]
---
# Optuna ONBOARDING（optuna/optuna @0f1cc4c5）
define-by-run（参数运行中逐个声明）范式的黑箱超参优化框架：目标函数里调 `trial.suggest_*`，框架负责采样、剪枝与历史管理（L7；v5.1.0.dev，README 宣告 v5.0.0 与 Rustuna v0.1.0 已发布）。图谱 16 层／16 步导览／235 文件／1,276 节点／2,359 边（L3）。三个最常用入口：§2 五分钟架构＝L13-20；§4 核心子系统＝L31-46；§7 哲学与坑＝L65-73。

## 根本价值
工程取向四标签（L9）：**依赖极轻**——运行依赖仅 7 项（PyYAML 仅服务 CLI）；**TPE 零 SciPy 运行时依赖**——erf 与截断正态内嵌移植（`LICENSE_THIRD_PARTY` 仅有的两条第三方许可正对应）；**GP 自研 PyTorch+SciPy 栈**、不依赖 BoTorch；**三代存储** InMemory／Journal／RDB＋可独立部署 gRPC 代理。

## 关键结论
- 两条主线（L15、L17）：`create_study`→`Study.optimize` 主循环——catch 必须元组、`n_jobs=-1` 映射 `os.cpu_count()`、并行子任务 `reseed_sampler_rng` 防共享随机态，`_suggest` 五路分派采样器 relative／independent 双轨、中间值经 `report`／`should_prune` 走存储与剪枝器（L15）；ask/tell 拆开取参与报结果、CLI `_Ask` 自 v4.0.0 起不再隐式建 study（L17）。
- **TPE 默认值反转是本版最大认知坑**（L39、L71）：`constant_liar=True`（`sampler.py:345`）、单目标默认 multivariate／多目标 independent（`:414-429`）——旧教程结论直接作废；七个超参统一 v6.0.0 移除（`:348-366`）。
- 采样器全谱（L39）：GP 的 `Matern52Kernel` 用自定义 autograd.Function 手推导数防 `d²=0` 零除；`limit_threads_in_optimization` 治 Linux OpenBLAS×OpenMP 争核（实测 6-12× 加速）；NSGA 交叉算子无上限 `while True` 重试；超体积 3 维走专用 O(N²) 算法、4 维起才 WFG。
- 三代存储各有独门雷（L37）：工厂对 `redis://` 直接抛 ValueError（RedisStorage v3.1.0 已移除）；Journal 快照按 study/trial 编号 100 倍数触发；文件后端用符号链接锁从 0.001s 指数退避；RDB 建试次对死锁最多重试 5 次、退避故意非指数随机；gRPC 代理 19 个 RPC 在 grpcio<1.68.1 时导入即 raise、不支持 JournalStorage。
- **Alembic 降级三残缺**（L37）：`v3.0.0.c.py:191` 误引不存在的 `IntermediateValueModel.FloatTypeEnum`、执行降级必 AttributeError；MySQL 上 `DROP INDEX` 因外键不可降级；`v2.4.0.a.py:185-187` 的 downgrade 是空 `pass`。
- 重要性评估已换代（L17、L43）：缺省评估器已是 PED-ANOVA（L17）；按 regime 分区原生支持离散条件搜索空间、多目标自定义 `target` 强制 `is_lower_better=True`、fANOVA/MDI 默认 64 树深 64 且拒绝动态搜索空间（L43）。
- 剪枝器语义（L41）：Hyperband 用 `crc32(f"{study_name}_{trial.number}")` 确定性分配 bracket、`__getattribute__` 白名单锁死宿主 study 访问；SuccessiveHalving bootstrap 期直接返回 True 剪枝防过早晋升；`MedianPruner` 只是 `PercentilePruner(50.0)` 薄壳；`optuna/terminator/` 整模块 v4.9.0 起弃用。
- Trial 高频语义（L35）：同一 step 的 `report` 仅首次生效；越界固定值只告警仍采用；状态机五态显式 `__str__` 输出名称。
- 工件、集成与可视化（L45）：artifacts 经 system_attrs 先写内容再写 JSON；Boto3 全量拷 BytesIO、GCS 非流式；19 个集成垫片全是迁往 optuna-integration 的过渡层；单目标画超体积史直接 raise。
- 构建与治理（L59、L62）：uv 时间盒 `exclude-newer="5 days"`＋排除 PyTorch 索引歪轮（L59）；PR 明文「首发贡献者主要由 LLM 生成的 PR 默认不收」（L62）。
- 弃用治理激进且留痕（L70）：五分布类、七 TPE 超参、terminator 整模块、NSGA constraints_func 在 6.0.0/7.0.0 移除线上；docstring 与实现打架要先信实现（L70）。`GridSampler` `seed=None` 等价固定种子 0 且构造期即 shuffle（L72）。

## 去哪查
- L1-4 头部：源码钉版／图谱口径／裁剪范围
- L5-12 §1 这是什么项目：定位、v5 版图、四工程标签
- L13-20 §2 五分钟架构：优化旅程＋ask/tell 双主线
- L21-30 §3 目录地图：16 层归并 7 组（235 文件）
- L31-46 §4 核心子系统深读：七个子系统
- L47-55 §5 新人第一周路线：16 步导览排 5 天
- L56-64 §6 构建与测试：依赖／uv 治理／文档线
- L65-73 §7 设计哲学与坑：六条哲学
- L74-78 §8 深入索引：explain 12 篇＋图谱位置

## 何时来查
- 问「Optuna 一次优化内部怎么走、ask/tell 怎么拆」→ L15、L17
- 问「TPE 新默认值是什么、哪些 API 已弃用」→ L39、L71
- 问「存储后端怎么选、迁移降级有什么雷」→ L37
- 问「重要性评估／剪枝器／工件怎么用」→ L43、L41、L45

## 局限与勘误
- 锚口径：全部锚已回源现读核实（L3）；行锚相对仓根，tests／docs／tutorial／.github 未入图（235 文件入图），引用须标「未入图」（L3、L54）。
- 单元 README（次源，不挂行锚）钉：源码结论均静态核实未运行；858 文档锚 0 坏；merge 回补 36 条 importMap 边 AST 验真全假已清除；`journal/_redis.py` 读缺号无限退避不超时；`STORAGE_MODES` 仍列 `grpc_journal_file`、与 gRPC 不支持 JournalStorage 矛盾（见单元 README）。
- 既有 DeepWiki 单元只作背景、勿直接引用其断言（L78）。
