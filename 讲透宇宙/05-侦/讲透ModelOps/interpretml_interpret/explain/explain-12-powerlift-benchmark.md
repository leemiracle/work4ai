# explain-12 · Powerlift 基准子项目

> 覆盖图谱层 16（Powerlift基准子项目，28 文件）：`python/powerlift/{CHANGELOG.md,README.md,pyproject.toml}`、`powerlift/{__init__.py,_version.py}`、`powerlift/bench/{__init__.py,benchmark.py,experiment.py,store.py}`、`powerlift/db/{__init__.py,actions.py,schema.py}`、`powerlift/executors/{__init__.py,aci.json,azure_ci.py,azure_vm.py,base.py,bicep_azure_ci.py,docker.py,localmachine.py,startup.sh}`、`powerlift/measures/{__init__.py,task_measures.py}`、`powerlift/run/{__main__.py,azure_ci.py,azure_vm.py}`、`python/powerlift/scripts/{Dockerfile,build-docker.sh}`。

## 1 角色定位

Powerlift 是仓内的**独立版本号基准编排框架**（`powerlift/_version.py:5` `__version__ = "0.1.12"`，`pyproject.toml:7` 同；`interpret` 包不导入它）。它解决的问题是：把「跑一组（模型×数据集×度量）实验」变成数据库驱动的工作流——Experiment/Trial 落 PostgreSQL（SQLAlchemy schema），任务由各类 Executor（本机/Docker/Azure VM/Azure 容器实例）领取执行，结果回写数据库。`bench/__init__.py` 开头注释写明哲学：允许灵活编排。它是 InterpretML 作者跑 EBM 对比实验的内部基础设施开源化。**与通用实验框架（MLflow/Optuna 等）的差异**：powerlift 只做「多模型×多数据集的矩阵式对比」，不做超参搜索或模型注册；它的核心抽象是 Wheel（被测包）×Task（数据集）×Measure（指标）的三维笛卡尔积，每个格点是一个 Trial——这个窄定位让它可以用 28 个文件讲完全部故事。

## 2 内部结构

**编排三层**：`bench/benchmark.py:18` `class Benchmark`（242 行，顶层的编排入口——定义 Benchmark → Experiment → Trial 三级），方法面现读：`:47` `run`（把实验矩阵真正落库并启动执行器）、`:160` `wait_until_complete`（轮询阻塞到全部 Trial 终态）、`:191` `status`（实时状态 DataFrame）、`:200` `results`（收集 MeasureOutcome 成宽表）、`:221` `available_tasks`（列出库中可跑的数据集任务，含可选 measures）、`:236`/`:240` name/description 属性——一个 Benchmark 对象就是「发起—监控—收数」的完整生命周期句柄。`bench/experiment.py` 数据与执行类：`:15` `Wheel`（被测 wheel 包）、`:24` `Measure`（度量定义）、`:38` `Task`（数据集任务）、`:73` `class Experiment`、`:87` `class Trial`（单次试验，worker 侧执行单元）。

**数据层**：`db/schema.py` 五表两枚举——`:31` `TypeEnum`、`:37` `StatusEnum`、`:45` `Experiment`、`:63` `Trial`、`:102` `MeasureOutcome`、`:129` `Task`、`:158` `Wheel`（SQLAlchemy Base 表）；`db/actions.py` 四操作 `:9` `delete_db`、`:25` `create_tables`、`:34` `drop_tables`、`:43` `create_db`；`db/__init__.py` 注释说明选型 SQLAlchemy。**数据集仓储** `bench/store.py`（1485 行）：`:106` `class Store`（连接串进、ORM 会话出），`:577` `get_experiment`（按名查重）、`:616` `create_trials`（批量落 Trial 行——`Benchmark.run` 的落库动作最终落到这里）、`:1005` `retrieve_cache`（数据集本地缓存读取）、`:1118` `populate_with_datasets`、`:1150` `retrieve_openml`、`:1260` `retrieve_openml_automl_regression`、`:1275` `retrieve_openml_automl_classification`、`:1290` `retrieve_openml_cc18`、`:1305` `retrieve_catboost_50k`、`:1410` `retrieve_pmlb`——**六个 retrieve_* 是六个现成基准族**（OpenML 通用/AutoML 回归/AutoML 分类/CC18/CatBoost 50k/PMLB），各自封装下载-清洗-入库，跑新对比实验通常零新代码、只换 Task 名。

**执行器族 `executors/`**：基类 `base.py:10` `class Executor`＋`:52` `timed_run`（带超时的函数执行，默认 3600s）＋`:88` `handle_err`（异常落库）；四个实现——`localmachine.py:13` `LocalMachine`、`docker.py:36` `class InsecureDocker(LocalMachine)`（`:14` `_run_docker` 起 worker 容器；类名自曝风险：仅限可信环境）、`azure_vm.py:10` `AzureVMInstance`、`azure_ci.py:14` `AzureContainerInstance`、`bicep_azure_ci.py:15` `BicepAzureContainerInstance`（用 Bicep 模板部署）。`aci.json` 现读为 **bicep 编译出的 ARM deployment template**（`"$schema": ...deploymentTemplate.json`、`_generator.name: "bicep"`）——容器实例的声明式定义。`startup.sh` 是容器自举脚本（`self_delete` 在退出时自删容器组）。`executors/__init__.py` 导入并暴露 BicepAzureContainerInstance 等。**执行器的公共契约极小**：基类只要求「能把一批容器/进程拉起来跑 `python -m powerlift.run`」——Task 的分发、结果回写全在 worker 侧与数据库之间完成，执行器不碰业务数据；所以新增一种执行环境（如 GCP/K8s）只需实现「拉起容器」一件事。

**worker 入口 `run/`**：`__main__.py:1` docstring「This is called to run a trial by worker nodes (local / remote)」、`:4` `run_trials`——`python -m powerlift.run` 即 worker。两份 Azure 启动脚本（527/529 行）函数名相同（`run_azure_process`）但**管理面不同**：`run/azure_vm.py:80` 走 `azure.mgmt.compute`（虚拟机生命周期），`run/azure_ci.py:86` 走 `azure.mgmt.containerinstance`（容器组）——差异在 SDK 客户端与资源清理路径。

**度量 `measures/task_measures.py`**：`:11` `entropy`、`:49` `class_stats`、`:67` `regression_stats`、`:83` `data_stats`——数据集难度画像（类别不平衡/熵/回归分布），供 benchmark 挑选与分层；`measures/__init__.py` 导出这组函数。它们与 `bench/experiment.py:24` `Measure` 的分工：task_measures 刻画**数据集本身的性质**（跑任何模型前就能算），`Measure` 刻画**模型在该数据上的表现**（Trial 执行后填进 `MeasureOutcome`，`schema.py:102`）——前者用于实验设计，后者用于实验结论。

**worker 与发起方的会合点**是数据库轮询而非消息队列：`run/__main__.py:4` `run_trials` 循环「查未领 Trial → 领取（状态翻转）→ `timed_run` 执行 → 写 `MeasureOutcome`」；发起方的 `wait_until_complete`（`benchmark.py:160`）在同一张表上等全部终态。没有 broker、没有 RPC——PostgreSQL 既是存储也是队列，这是整个子项目最省运维的决策。

**打包与文档**：`pyproject.toml:6-8`（name=powerlift、version=0.1.12、requires-python>=3.10）；`scripts/Dockerfile:1` `# syntax=docker/dockerfile:1`（worker 镜像）；`scripts/build-docker.sh:1` 构建脚本；`README.md:1`「# Powerlift」（含 License badge）；`CHANGELOG.md:1`「All notable changes」。`powerlift/__init__.py` 仅版权。

## 3 外部连接

- 对外依赖：SQLAlchemy（db 层）、azure SDK（run/executors 的 Azure 路径）、docker CLI（InsecureDocker）、OpenML（store 数据源）、pandas（measures）。
- 与主仓关系：**零代码耦合**——`interpret` 与 `powerlift` 互不 import；唯一的共享是同一个 git 仓与发布节奏（`python/scripts/update-version.py` 同步版本时二者各自独立编号）。被测对象以 `Wheel`（`experiment.py:15`）解耦：基准跑的是「已构建的 wheel 包」而非源码 checkout——同一套 Trial 可以同时对比 interpret 0.7.x 各版本与任何竞品包，只要它们实现了约定接口。
- CI：`.github/`（未入图）里有 powerlift 的测试工作流；`python/powerlift/tests/` 同未入图。

## 4 数据流

发起方：`Benchmark`（`benchmark.py:18`）声明实验矩阵 → `Store`（`store.py:106`）连库、`populate_with_datasets`（`:1118`）或 `retrieve_openml*`（`:1150-1290`）备好 Task → `Benchmark.run`（`:47`）建 `Experiment`/`Trial` 行（经 `create_trials`，`store.py:616`；schema 见 `schema.py:45`/`:63`）→ 选择 Executor（如 `BicepAzureContainerInstance`，经 `aci.json` 模板拉起容器组）→ 容器内 `python -m powerlift.run`（`__main__.py`）→ `run_trials`（`:4`）领任务、`timed_run`（`base.py:52`）限时执行被测 wheel 的 Trial → `MeasureOutcome`（`schema.py:102`）写回 → `handle_err`（`:88`）兜异常。发起侧随后 `wait_until_complete`（`benchmark.py:160`）轮询，`status`（`:191`）与 `results`（`:200`）随时取进展与宽表。Azure VM 路线由 `run/azure_vm.py:80` `run_azure_process` 管理开关机，容器路线对应 `run/azure_ci.py:86`。

## 5 设计决策

1. **数据库为唯一真相**：Trial 状态、结果、失败栈全在 PostgreSQL——worker 可任意崩（`startup.sh` 的 self_delete 甚至主动清理），重跑即重领任务。
2. **执行器继承树按「信任级」组织**：`InsecureDocker` 继承 `LocalMachine`（`docker.py:36`）直白命名警告「不安全」——Docker 内跑任意代码的安全边界问题不掩盖、用名字提示。
3. **ARM/Bicep 双形态**：`bicep_azure_ci.py` 用 bicep 源，`aci.json` 是其编译产物（`_generator` 元数据）——声明式基础设施与代码同仓版本化。
4. **两份 Azure 脚本故意不复用**：VM 与容器实例的 SDK、清理逻辑差异大（compute vs containerinstance），强行抽象反而脆——同名函数 `run_azure_process` 两处实现（`azure_vm.py:80`/`azure_ci.py:86`）。
5. **独立版本号**（`_version.py:5` 0.1.12 ≠ interpret 0.7.8）：基准框架的成熟度节奏与主包解耦，坏一处不连带发版。
6. **六个 retrieve_* 即六个「实验预设」**：`store.py:1150-1410` 的 OpenML/AutoML/CC18/CatBoost-50k/PMLB 族把「选数据集」从自由文本参数变成具名函数——新实验的可复现性来自「同名的 retrieve 管道」，而非散落在 notebook 里的下载代码。
7. **监控面内建在编排类上**：`benchmark.py:191`/`:200` 的 `status`/`results` 直接返回 DataFrame（pandas 依赖因此进主链）——基准工具的消费者是数据分析者， DataFrame 是他们的母语，比 REST API 或 CLI 更贴近用户。

## 6 新人提示

- 主仓贡献者大概率不需要动 powerlift；只有跑大规模对比实验时才进来——先读 `README.md` 与 `bench/__init__.py` 的哲学注释。
- 本地试跑最小路径：`Store` 用 SQLite/本地 PG → `LocalMachine`（`localmachine.py:13`）→ `python -m powerlift.run`，完全不碰 Azure。
- `InsecureDocker`（`docker.py:36`）别对公网开放——被测 wheel 里的代码是任意执行体。
- 行数口径：`run/azure_vm.py` 527 行、`run/azure_ci.py` 529 行（`nl -ba`；若见 528/530 系多算 1）。
- `aci.json` 是编译产物勿手改——改 `bicep_azure_ci.py` 引用的 bicep 源后重新生成。
- 想知道「库里现在有什么可跑的」：`Benchmark.available_tasks`（`benchmark.py:221`）一行代码出全表——别手写 SQL。
- 跑一半的 Experiment 可以追加 Trial：`create_trials`（`store.py:616`）只插行不动既有行，worker 下一轮就会领走。
- 数据集入库慢/重复下载：`retrieve_cache`（`store.py:1005`）的 cache_dir 是磁盘缓存入口，CI 上记得挂卷，否则每个 Trial 都重新拉 OpenML。
- Trial 卡在 IN_PROGRESS 半天：先看执行器存活（VM 路线 `run/azure_vm.py:80` 的进程日志）再看 `timed_run`（`executors/base.py:52`）的默认 3600s 超时——多数「卡死」是超时未到。
- `CHANGELOG.md`（`python/powerlift/CHANGELOG.md:1`）只记 powerlift 自己的版本——interpret 主包的变更不在这，别混查。
