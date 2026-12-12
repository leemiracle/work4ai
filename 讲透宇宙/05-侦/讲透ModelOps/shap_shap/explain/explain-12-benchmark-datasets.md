# explain-12 · 基准评测与数据集 `shap/benchmark/`＋`shap/datasets.py`（图谱层 14，13 项）

## 1. 角色定位

这层是仓内的"解释方法评测机"：`shap/benchmark/` 12 文件 3455 行把十几种归因方法（SHAP 各变体、LIME、MAPLE、Saabas 等）放到合成与真实数据上，按掩码/重训/重采样/人类共识等指标打分；`shap/datasets.py`（716 行）提供 13 个数据装载入口。编排靠字符串分派：实验网格铺 [数据集,模型,方法,指标] 四元组（锚见第 2 节），`shap/benchmark/experiments.py:231-232` getattr 取同名函数执行。它是**科研遗留工件**而非产品 API：门面 `shap/benchmark/__init__.py:1-4` 只导出四符号，framework 子模块断链（第 6 节），能跑通的仅靠两个未入图冒烟测试（`tests/benchmark/test_imports.py:1-4`、`tests/benchmark/test_sequential.py:4-9`）。

## 2. 内部结构

**度量内核（measures.py，444 行）**。八个基础度量：remove_retrain `shap/benchmark/measures.py:11`（逐样本重训，警告自认可能错误评估 `shap/benchmark/measures.py:25`）；remove_mask 按列均值掩码 `shap/benchmark/measures.py:76`（正确写法 X_train.mean(0) 在 `shap/benchmark/measures.py:88`）；remove_impute 多元正态条件期望补全 `shap/benchmark/measures.py:99-129`；remove_resample 背景行重采样百次均值 `shap/benchmark/measures.py:138-148`。keep 四兄弟对称：retrain `shap/benchmark/measures.py:210`、mask `shap/benchmark/measures.py:275`、impute `shap/benchmark/measures.py:297`、resample `shap/benchmark/measures.py:336`（docstring 内嵌自疑注释 "# why broken? overwriting?" `shap/benchmark/measures.py:339`）。批量近似 ROAR `shap/benchmark/measures.py:168-176` 与 KAR `shap/benchmark/measures.py:366-374` 整批只重训一次。工具 strip_list 多输出取第二类 `shap/benchmark/measures.py:439-444`、local_accuracy 归因求和逼近输出 `shap/benchmark/measures.py:405-415`。

**指标层（metrics.py，880 行）**。runtime 计时并按千样本归一 `shap/benchmark/metrics.py:22-53`；local_accuracy 用归一化 std 打分 `shap/benchmark/metrics.py:56-71`；consistency_guarantees **硬编码查表**——17 方法各给 1.0/0.8/0.6/0.0 理论保证分 `shap/benchmark/metrics.py:74-103`（注释还把 guarantees 拼成 garuntees `shap/benchmark/metrics.py:82`）。主体 34 个薄包装 `shap/benchmark/metrics.py:111-413`（keep/remove × mask/resample/impute/retrain × 正/负/绝对）统一经 __run_measure 落到 measures（绝对值化、nmask 封顶正贡献数）`shap/benchmark/metrics.py:415-428`。引擎 __score_method `shap/benchmark/metrics.py:496-550`：十次切分；dill 缺失即 ImportError `shap/benchmark/metrics.py:500-503`；data_hash 双 sha256 `shap/benchmark/metrics.py:511`；模型 pickle 缓存 `shap/benchmark/metrics.py:516-521`；归因闭包缓存（已算过传 score(None)）`shap/benchmark/metrics.py:525-547`；重复取均值 `shap/benchmark/metrics.py:550`。human 族 `shap/benchmark/metrics.py:572-880`：_fit_human 造百万行近零背景 `shap/benchmark/metrics.py:572-587`、_human_and 拿 mturk 人类共识数组当真值 `shap/benchmark/metrics.py:590-610`，and/or/xor/sum × 00/01/11 共 12 指标。

**方法与模型工厂**。methods.py 17 个 (model,data)→归因函数工厂：linear_shap_corr `shap/benchmark/methods.py:17`、kernel_shap_1000_meanref 用 kmeans 单参考 `shap/benchmark/methods.py:40`、tree_shap_independent_200 重采样 200 背景 `shap/benchmark/methods.py:64`、mean_abs_tree_shap 均值归因平铺冒充逐样本 `shap/benchmark/methods.py:73`、saabas 即 approximate `shap/benchmark/methods.py:89`、LIME 双版 `shap/benchmark/methods.py:105-118`、deep_shap/expected_gradients 解包 KerasWrap 取内层模型 `shap/benchmark/methods.py:138-139`。models.py 三数据集族各六估计器（lasso/ridge/tree/rf/gbm/ffnn）：corrgroups60 族 `shap/benchmark/models.py:36-77`、independentlinear60 族 `shap/benchmark/models.py:80-122`、cric 族 `shap/benchmark/models.py:125-197`（predict 覆写成 predict_proba 概率 `shap/benchmark/models.py:130`、xgb 取 margin `shap/benchmark/models.py:177-178`）；KerasWrap 做权重快照重置保证重训可比 `shap/benchmark/models.py:7-30`；human__decision_tree 内嵌百万行 XOR `shap/benchmark/models.py:200-219`。

**序列掩码与解释误差（新 API）**。SequentialMasker 拒绝 DataFrame 实参（TypeError 有专测，第 3 节）`shap/benchmark/_sequential.py:16-20`；SequentialPerturbation 三种排序 `shap/benchmark/_sequential.py:65-72`，__call__ 主循环 `shap/benchmark/_sequential.py:88-214`：keep/remove 初值 `shap/benchmark/_sequential.py:148`、**符号感知跳过**（positive 序只掩正归因）`shap/benchmark/_sequential.py:156-161`、曲线插值 100 点＋标准误＋AUC `shap/benchmark/_sequential.py:194-202`。ExplanationError 量归因预测输出与真实输出之差：固定 seed=38923 `shap/benchmark/_explanation_error.py:38` 让各方法共用同一批置换（理由注释 `shap/benchmark/_explanation_error.py:105-106`），聚类感知洗牌 `shap/benchmark/_explanation_error.py:146-150`，平方误差 (v-(base+Σattr))² `shap/benchmark/_explanation_error.py:164-165`，num_permutations 次平均 `shap/benchmark/_explanation_error.py:167-171`。

**实验编排与绘图**。experiments.py 指标名单（*_impute 全注释）`shap/benchmark/experiments.py:20-81`、方法名单 `shap/benchmark/experiments.py:83-166`、19 组模型网格 `shap/benchmark/experiments.py:168-200`、run_experiment /tmp 缓存 `shap/benchmark/experiments.py:216-239`；**远程 SSH 机队** `shap/benchmark/experiments.py:335-385`：pkill 清旧 worker `shap/benchmark/experiments.py:361`、双 shuffle 防扎堆 `shap/benchmark/experiments.py:357`、连接限流 `shap/benchmark/experiments.py:280-283`、python -c 命令显式 CUDA_VISIBLE_DEVICES="" `shap/benchmark/experiments.py:404-405`、scp 回收 `shap/benchmark/experiments.py:416`、缓存键含版本 `shap/benchmark/experiments.py:426-428`。plots.py 出 HTML：**metadata 配置块整段注释成死代码** `shap/benchmark/plots.py:22-218`、活字典 `shap/benchmark/plots.py:220-229`；三件套运行时解析 docstring 元数据——颜色 `shap/benchmark/plots.py:249-258`、线型 `shap/benchmark/plots.py:261-266`、指标属性 `shap/benchmark/plots.py:269-283`（methods/metrics 的 docstring 因此写着 color=、transform=）；plot_curve AUC 归一 `shap/benchmark/plots.py:297`、图例反转 `shap/benchmark/plots.py:320`；make_grid 哨兵 -28567 填充＋缺数据 assert `shap/benchmark/plots.py:416-422`；plot_grids 每格 PNG base64 内嵌 `shap/benchmark/plots.py:479-490`。

**datasets.py**。13 个装载入口（11 下载＋2 合成）：california `shap/datasets.py:67`、imdb `shap/datasets.py:167`、adult `shap/datasets.py:367`、iris 双重载 `shap/datasets.py:313-318`、rank（LightGBM lambdarank 四件套）`shap/datasets.py:665-702`；数据 URL 钉死 commit 防分支漂移 `shap/datasets.py:16-19`；cache 按 basename 落包内 cached_data/、首拉 urlretrieve `shap/datasets.py:705-716`。corrgroups60 生成器 `shap/datasets.py:503-572`：beta 每 3 取 1 置 1 `shap/datasets.py:542`、三特征组 0.99 相关＋白化+Cholesky 强制样本相关精确匹配 `shap/datasets.py:545-565`、噪声 1e-2 `shap/datasets.py:567`——检验相关特征下归因正确性的靶场。

## 3. 外部连接

- **层内链**：experiments→metrics→(measures,methods)；plots→(methods,metrics,models)；methods 借 shap 顶层解释器 `shap/benchmark/methods.py:4-13`；metrics 依赖可选包 dill `shap/benchmark/metrics.py:11-14`。
- **datasets 双面角色**：benchmark 网格经 getattr 消费 `shap/benchmark/experiments.py:231`；同时是全仓测试公共数据源（tests/explainers、tests/plots conftest 大量调用）。
- **测试覆盖极薄（未入图）**：`tests/benchmark/` 四文件只有冒烟（FIXME 引 PR #3076 `tests/benchmark/test_imports.py:2-3`）和 DataFrame 拒绝 `tests/benchmark/test_sequential.py:9` 被 pytest 收集；另两个旧测试不带 test_ 前缀被静默跳过（第 6 节）。benchmark/ 目录零生产引用（grep 现查）。
- **命名陷阱**：`shap/plots/__init__.py:10` 导入的 _benchmark 是绘图函数（层 12），与本层同名异物。

## 4. 数据流

run_experiments("corrgroups60","lasso")：过滤网格四元组 → run_experiment 查 /tmp 缓存 → 未命中则 getattr 拉数据与指标：__score_method 起十次切分，首次遇到该 (模型,数据) 组合时训练并缓存（第 2 节锚），归因算一次进全局字典 `shap/benchmark/metrics.py:493`，34 个指标包装复用——每档特征数调 measures（mask 只前向、retrain 重训、resample 百倍），十次均值成曲线点。plot_curve 按 AUC 归一、从 docstring 抠颜色线型；plot_grids 汇总成 HTML；远程模式把实验变成 ssh python -c 命令，产物经 scp 回流。

## 5. 设计决策

- **docstring 即配置**：颜色/线型/xlabel/transform/sort_order 写在 docstring 里运行时解析（第 2 节三件套），配置与方法定义同处；代价是拼错 key 无报错、IDE 不可见，metadata 字典旧方案弃用成注释块（第 2 节锚）——配置换代的化石现场。
- **缓存三级**：实验结果/模型/归因三层——重训与重解释只发生一次，网格几千次指标计算摊薄到接近纯前向。
- **字符串分派**：新增数据集/方法/指标只需加同名函数即入网格，但死名（断链 framework）也因此存活很久无人发现。
- **远程机队内建**：需要 ssh 机队时不必改代码——限流、防扎堆、缺文件抛 FileNotFoundError `shap/benchmark/experiments.py:423` 全在层内。
- **合成数据精确可控**：corrgroups60 用白化+Cholesky 把样本相关阵强制到设计值并 assert 校验 `shap/datasets.py:560-562`，相关组结构靠构造而非大数定律。

## 6. 新人提示

- **framework.py 整体断链**：`shap/benchmark/framework.py:7` 的 from . import perturbation 指向不存在的模块（SequentialPerturbation 真身锚见第 2 节）；`shap/benchmark/__init__.py:6-7` 注释化石证实它是被弃用的旧门面。旧测试还按 9 实参调 update（现行 8 参）`tests/benchmark/framework.py:17`——**靠不带 test_ 前缀逃过 pytest 收集**，别当示例抄。
- **ExplanationError 汇总错行（重磅）**：`shap/benchmark/_explanation_error.py:186` 把逐行收集的 svals 转数组，但返回值 `shap/benchmark/_explanation_error.py:191` 却用循环残留**末行** total_values 开方平均——多样本时只反映最后一个样本。
- **old_seed=None 家族**：np.random.seed() 返回 None，old_seed=np.random.seed() 后 seed(old_seed) 等于把全局随机源重置成随机——`shap/benchmark/_explanation_error.py:107`、`shap/benchmark/measures.py:424`、`shap/benchmark/metrics.py:505`、`shap/datasets.py:534` 四处同病（另一处 runtime `shap/benchmark/metrics.py:27`）；正确写法应先存 np.random.get_state()。
- **双 .pickle 后缀**：`shap/benchmark/metrics.py:516-517` model_id 已含 ".pickle" 又拼一次，缓存名 *.pickle.pickle——读写一致能跑，清理 /tmp 别只 glob 单层后缀。
- **retrain 度量掩码用错均值**：`shap/benchmark/measures.py:60-61` 与 `shap/benchmark/measures.py:259-260` 的 .mean() 缺 axis=0，整块训练切片塌缩成全局标量填所有掩码位（mask/batch 变体是对的，第 2 节锚）——retrain 系指标语义与文档不符。
- **KerasWrap 缩放偏斜**：`shap/benchmark/models.py:22-23` scaler.fit 后用未缩放 X 训练，`shap/benchmark/models.py:26` predict 却先 transform——ffnn 分数都带此系统性偏移。
- **死方法 score()**：`shap/benchmark/_sequential.py:216-340` 调 self.f（`shap/benchmark/_sequential.py:269`、`shap/benchmark/_sequential.py:297`）但定义 `shap/benchmark/_sequential.py:57` 已注释——一调用就 AttributeError。
- **datasets.cache 无校验和**：首拉后永久信任包目录缓存（第 2 节锚）；网络换内容不会被发现，且要求包目录可写。
- **小化石群**：Python2 Queue 导入 `shap/benchmark/experiments.py:14-17`；X.shape 无操作语句两处 `shap/benchmark/models.py:206`、`shap/benchmark/metrics.py:577`；HTML 双闭合 </td></td> `shap/benchmark/plots.py:495` 与硬编码 title='shap.LinearExplainer(model)' `shap/benchmark/plots.py:513`；拼写 performans `shap/benchmark/plots.py:427`。
