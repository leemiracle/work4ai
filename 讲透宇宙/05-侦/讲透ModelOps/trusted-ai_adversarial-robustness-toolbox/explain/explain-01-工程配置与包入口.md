# explain-01 · 工程配置与包入口（图谱层 1＋2）

> 对应图谱层 1「根目录工程配置」（19 文件）与层 2「包入口与公共设施」（8 文件），合计 27 文件。行号锚基于 HEAD `691f253e4c238af62ccb614c811606202000e1e0`，口径 `nl -ba`。

## 1. 角色定位

这两层不实现任何攻防算法，是整个 ART 的**地基层**。层 1 是仓库的「门面与治理面」：README、贡献指南、行为准则、安全策略等社区文档，setup 三件套＋MANIFEST 的安装打包配置，Makefile/Dockerfile/run_tests.sh/conftest.py 的构建测试设施，以及 codecov/readthedocs/pylint 的服务配置。层 2 是 `art` 包的门面与公共设施：`art/__init__.py` 聚合六大子包，`art/config.py` 管全局数值精度与数据目录，`art/utils.py` 是全仓工具函数集（图谱 fanIn=191，全仓第一——191 个文件 import 它），`art/data_generators.py` 统一四框架数据迭代器，另有 exceptions、optimizers、summary_writer、visualization 四个小件。

一句话：**所有攻击、防御、估计器代码都站在这 27 个文件的肩膀上**；读不懂这层，就不知道包怎么装、测试怎么跑、数据从哪来。

## 2. 内部结构

**治理文档群（6 件）**。`README.md:30-36` 是项目定位原文：Linux Foundation AI & Data 托管、针对 Evasion/Poisoning/Extraction/Inference 四类威胁、支持 TF/Keras/PyTorch/scikit-learn/XGBoost/LightGBM/CatBoost/GPy 等框架；`README.md:53` 起是「ART for Red and Blue Teams」红蓝队选型表；`README.md:68` 是安装/示例/notebook 的链接入口表——注意 README 全文**没有任何可直接执行的命令**，动手命令都在 Makefile 与 run_tests.sh 里；`README.md:84-86` 是 DARPA 资助致谢（合同号 HR001120C0013）。中文版 `README-cn.md:1` 标题自带版本号（v1.20），`README-cn.md:12` 是 MIT License 徽章，`README-cn.md:30` 是中文定位句。`CONTRIBUTING.md` 只有 22 行：`:5-6` 鼓励把新攻防成果入库以便社区公平评测、`:9` 要求 PEP 8、`:11` 要求新功能单测覆盖 ≥80% 语句、`:14-17` 要求 DCO 签署（`git commit -s`）。`SECURITY.md:6` 给出安全问题的报告邮箱（info@lfai.foundation，LF AI 交付）。`CODE_OF_CONDUCT.md:1` 与 `PULL_REQUEST_TEMPLATE.md:1`（`# Description` 开头，`:3` 要求写 summary 与动机）是标准社区件。

**安装打包（4 件）**。`setup.py:6` 打开 README.md 读长描述；`:9-16` 的 `install_requires` 只有 numpy/scipy/scikit-learn/six/setuptools/tqdm 六项——刻意极轻；`:38` `get_version` 逐行扫 `art/__init__.py` 取 `__version__`（找不到抛 RuntimeError），`:48` 用它当版本单一来源；`:59` 起 `extras_require` 分 14 个桶（pytorch/tensorflow/keras/xgboost 等）按需装重框架；`:130` `find_packages(exclude=["tests", "tests.*"])`。`pyproject.toml:2` black line-length 120、`:13-19` 定义四个自定义 pytest marker（skip_framework/only_with_platform/framework_agnostic/skip_module——测试按框架分片的机制基础）、`:21` mypy `ignore_missing_imports`。`setup.cfg:5-10` flake8 行宽 120，并豁免 `__init__.py` 与 `preprocessing.py` 的 F401（re-export 惯例）。`MANIFEST.in:1` `include *.md`，但 `:2` `include CODE_OF_CONDUCT` 是**失效残留**（实际文件带 `.md` 后缀，靠第 1 行兜住），`:4` `recursive-include models/ *.npy` 指向仓根不存在的目录（权重实际在 utils/resources/models/，且该目录未入图谱）。

**测试设施（6 件）**。`run_tests.sh:6` 压 TF 日志级别、`:12` 定义五框架列表（tensorflow/keras/pytorch/scikitlearn/kerastf）、`:22` 起逐目录跑 `pytest --cov-report=xml --cov=art --cov-append --framework=<f>`——按框架分片是硬约束（TF1/TF2/kerastf 互斥）。`conftest.py:31` 从 `art.data_generators` import 测试用生成器，`:65-72` 定义 `deep_learning_frameworks` 六框架清单，`:79` 模块加载即 `master_seed(1234)` 固定全局种子（图谱 fanOut=48：被 48 个文件依赖）。`requirements_test.txt:1` 用 PyTorch CPU 源、`:2` 追加 PyPI 源；`:6` numpy 2.3.3、`:28` tensorflow 2.21.0。`.coveragerc:3` `source = art`、`:13-18` omit 掉 docs/examples/notebooks/tests/utils 五目录。`codecov.yml:1`/:4 关默认路径修正；`.pylintrc:1` 是 `[MAIN]` 起的 pylint 配置。

**Docker 与目标（2 件）**。`Dockerfile:1` 基于 nvidia/cuda:11.3.1-cudnn8-runtime-ubuntu20.04；`:7-12` 锁版安装 tensorflow 2.9.1/keras 2.9.0/numpy 1.22.4/torch 1.12.0 全家——**与 `requirements_test.txt:6`/:28 代差明显**（numpy 1.22 vs 2.3、TF 2.9 vs 2.21），而 `Dockerfile:24-25` 注释自己写着「改包时请与 requirements_test.txt 保持一致」，实际没同步；`:19` `pip3 install .` 装本仓。`Makefile` 六个目标 `build :3`（TF2 镜像）/`build1 :7`（TF1 镜像）/`run-bash :15`/`run-test :18`/`run-pep :21`/`run-jupyter :24` 全是 Docker 便捷入口，**没有本地 lint/test 目标**。

**文档服务（1 件）**：`readthedocs.yml:1` version 2、`:3` build 段——docs/ 目录本身未入图谱。

**层 2 八件**。`art/__init__.py:8` 一行聚合六大子包 `from art import attacks, defences, estimators, evaluations, metrics, preprocessing`；`:11` `__version__ = "1.20.1"`；`:13-37` 的 `LOGGING` 字典——art 包 logger 挂 `NullHandler`、tests logger 挂 `StreamHandler`，`:37` `logging.config.dictConfig(LOGGING)` 在导入期即落地。`art/config.py:32` `ART_NUMPY_DTYPE = np.float32`（全仓默认数值精度）、`:33` 声明 `ART_DATA_PATH`、`:43` `set_data_path`、`:60` 配置文件路径 `~/.art/config.json`、`:86` 默认值 `~/.art/data`、`:94-95` 模块加载时若配置里有 ART_DATA_PATH 就调 `set_data_path`。`art/utils.py`（1900 行）五大功能区：弃用装饰器（`deprecated` `:269`、`deprecated_keyword_arg` `:311`）、Lp 范数投影与球采样（`:369`/`:507`/`:564`）、标签操作（`to_categorical` `:727`、`check_and_transform_label_format` `:792`）、攻击评估（`compute_success_array` `:990`、`compute_success` `:1028`、`compute_accuracy` `:1052`）、数据集加载（`load_dataset` `:1532`、Keras 风格 `get_file` `:1591`）与杂项（`clip_and_round` `:1702`、`performance_diff` `:1771`）。`art/data_generators.py:44` `DataGenerator` 抽象基类 + 四框架实现：Numpy `:101`/Keras `:176`/PyTorch `:220`/TensorFlowV2 `:262`。`art/exceptions.py:25` `EstimatorError(TypeError)`——攻击×估计器撮合失败的唯一异常类型。`art/optimizers.py:25` 自带 `Adam`（供无框架优化场景）。`art/summary_writer.py:30` `SummaryWriter` 抽象 + `:106` 默认实现（TensorBoard 摘要）。`art/visualization.py` 四函数：`create_sprite` `:38`、`convert_to_rgb` `:71`、`save_image` `:93`、`plot_3d` `:112`。

## 3. 外部连接

- **依赖中心**：`art/utils.py` fanIn=191/fanOut=84——全仓被 import 最多的模块，改它的函数签名等于全仓回归；`art/config.py` fanIn=72；`art/data_generators.py` fanIn=26/fanOut=15；`art/__init__.py` fanIn=22/fanOut=6（六大子包是它的出边）。
- **测试↔包闭环**：`conftest.py:31` 直接 import `art.data_generators`——仓根测试设施与包公共设施的唯一交点，fanOut=48。
- **治理面互链**：根目录文档节点（README.md／README-cn.md／CONTRIBUTING.md）在图谱里**没有任何边**（fanIn=fanOut=0）——README 指向 examples/notebooks 的入口表、Makefile 指向 Dockerfile 都是文本引用，不是 import 边，图谱不记。
- **构建面**：setup.cfg／Makefile／Dockerfile 三个 config／service 节点同样没有出边；`Dockerfile` 的依赖声明与 `requirements_test.txt` 语义重复但数值漂移（见第 5 节）。
- **外围服务**：codecov.yml 接覆盖率上报（run_tests.sh 的 `--cov-report=xml` 产物）、readthedocs.yml 接文档构建、.pylintrc 接 lint。

## 4. 数据流

**导入时序**：`import art` 触发 `art/__init__.py:8` 依次导入六大子包——每个子包的 `__init__.py` 再聚合自己的孙模块（层 3 起的目录），形成一次全量级联导入；随后 `art/__init__.py:37` 执行 `dictConfig` 配好日志。级联中 `art/config.py` 在模块级执行：先读 `~/.art/config.json`（`art/config.py:60`），若含 `ART_DATA_PATH` 就调 `:43` 的 `set_data_path`（`:94-95`），否则用 `:86` 默认 `~/.art/data`——此后所有数据集下载（`art/utils.py:1591` `get_file`）都落到这个目录。

**一次本地测试的数据流**：开发者跑 `bash run_tests.sh pytorch` → 脚本按 `run_tests.sh:12` 的框架列表匹配 → 对每个测试目录执行 `pytest --cov=art --framework=pytorch`（`:22` 形态）→ pytest 收集时加载仓根 `conftest.py`，`:79` 立即 `master_seed(1234)` 固定 numpy/random/torch 种子 → 覆盖率累计（`--cov-append`）写 xml → codecov.yml 服务的平台消费。

**运行时公共设施流**：攻击/防御代码 → `from art.utils import ...`（191 个消费者）拿标签转换与成功率计算 → 数据迭代经 `DataGenerator` 四实现（`art/data_generators.py:101-262`）喂 `fit_generator` → 摘要经 `SummaryWriter`（`art/summary_writer.py:106`）写 TensorBoard → 撮合失败抛 `EstimatorError`（`art/exceptions.py:25`）。

## 5. 设计决策

- **版本单一来源**：`setup.py:38` 的 `get_version` 逐行扫 `art/__init__.py` 而不是 import 它（避免装包前 import 全仓重依赖），`__version__` 只写在 `art/__init__.py:11` 一处。
- **极轻核心＋extras 桶**：`install_requires` 六项（`setup.py:9-16`）保证 `pip install adversarial-robustness-toolbox` 不拖任何深度学习框架；重框架全走 `:59` 的 extras——多框架库避免「装一个带全家」的业界惯例。
- **日志在导入期配置**：`art/__init__.py:37` 是全仓副作用最早的语句之一。art 包自身挂 NullHandler 是「库不替应用配日志」的礼貌折中，但 tests logger 配 StreamHandler 又破了这层洁癖——务实优先。
- **测试按框架分片**：`run_tests.sh:12` 五框架＋`pyproject.toml:13-19` 四个 marker，本质是承认 TF1/TF2/kerastf 在同一进程里互斥——分片是被迫的，不是风格选择。
- **已知漂移（读码实证）**：`Dockerfile:7-12` 锁的版本（numpy 1.22.4/tensorflow 2.9.1/torch 1.12.0）与 `requirements_test.txt:6`/:28（numpy 2.3.3/tensorflow 2.21.0）代差两个大版本，`Dockerfile:24-25` 注释要求同步但未同步——用官方镜像复现 2022 年结果、用 requirements 复现 2026 年结果，两条路不可互换。`MANIFEST.in:2`/:4 两处失效残留说明 sdist 清单常年无人核对。
- **全局 float32**：`art/config.py:32` 一刀切——速度快但与 PyTorch 默认 float32 之外的训练产物对不上时，先查 dtype 再查算法。

## 6. 新人提示

- 第一次跑测试：`bash run_tests.sh pytorch`（框架名是 `run_tests.sh:12` 列表里的取值）；没有本地 lint 目标，PEP8 检查在 Docker 里（`Makefile:21` run-pep）。
- README 是地图不是手册：命令级内容要去 Makefile、run_tests.sh、Dockerfile 里找；中文读者注意 `README-cn.md` 版本号（`:1` v1.20）与代码 `__version__`（1.20.1）有尾差。
- 改 `art/utils.py` 前先想 fanIn=191：哪怕加一个默认参数也要全框架回归；反过来，找任何工具函数先来这里搜，大概率已存在。
- 写新估计器的 `fit_generator` 时，数据迭代器要从 `art/data_generators.py:101-262` 四实现里挑对应框架的那个，不要自己包 DataLoader。
- `ART_DATA_PATH` 是持久配置：第一次下载数据集后 `~/.art/config.json` 会记住路径（`art/config.py:60`/:94-95），换机器要重配或迁移该目录。
- 想贡献代码先过 `CONTRIBUTING.md` 三关：PEP 8（`:9`）、单测 ≥80%（`:11`）、DCO 签署（`:14-17`）；安全漏洞不走 GitHub issue，走 `SECURITY.md:6` 的邮箱。
