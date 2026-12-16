# 04 · fastai/callback/：回调协议与训练控制

## 角色定位
callback/ 是 fastai 的扩展机制全集：19 个文件里除 `core.py` 定义协议外，其余全是协议的化身——学习率调度、早停、进度条、混合精度、数据增强混叠、实验追踪，全部以同一协议挂进 Learner。读懂 `core.py` 的 190 行，等于拿到全库扩展语法的钥匙。

## 内部结构
- **Callback 基类**（`callback/core.py:49`，190 行文件）：继承 Stateful+GetAttr；五个类属性 `order/_default/learn/run/run_train/run_valid`（L51）控制执行——order 定同事件内的先后（TrainEvalCallback L81 取 -10 抢跑），run 可被回调自己置 False 提前终止训练；L59-66 的 `_call` 是分发核心：inner loop 事件只在对应训练/验证阶段触发，`after_fit` 时重置 run；
- **schedule.py**：`ParamScheduler`（L90）在 batch 步进时按调度表改超参；`fit_one_cycle`（L114，`div/div_final/pct_start` 参数即一周期策略）与 `lr_find`（L293，默认 `SuggestionMethod.Valley` 建议学习率）都是 `@patch def xxx(self:Learner)` 形式注入 Learner 的方法；
- **tracker.py**：TrackerCallback 基类派生 EarlyStoppingCallback/SaveModelCallback/ReduceLROnPlateau，监控 monitor 指标（comp=_np.min 默认取最优）；
- **progress.py**：master_bar 包 epoch、progress_bar 包 batch，聚合各回调记录的指标成表；
- **数值技巧族**：fp16（to_fp16 混合精度+GradScaler）、mixup（标签线性混叠）、hook（module 钩子收激活，hook_output+HeatMap 可视化）、rnn（语言模型打包/解包序列状态）、channelslast（内存格式优化）、preds（CollectPredCallback 收集推理输出）；
- **外部平台族**（L07 层）：wandb/tensorboard/comet/captum/azureml。

## 外部连接
- 与 Learner 双向持有：`learn.cbs` 列表 ←→ `cb.learn` 引用（GetAttr 使回调内 `self.model` 直达 Learner 成员）；
- metrics.py 的 AvgMetric（`metrics.py:458` 的 LossMetric 是其子类）在 after_batch 累积、after_epoch 出值，由 progress 呈现；
- Learner.fit 的 `_with_events`（`learner.py:207`）是全部 before/after 事件的发射器；
- vision.learner、text.learner 会按领域自动挂默认回调（rnn.py 的 ModelResetter/MaskedLossCallback 由 text 侧装配）。

## 数据流
以 fit_one_cycle 为例：ParamScheduler 注册 lr/wd 两张调度表 → 每个 batch_step 前按进度写入 optimizer 超参（OptimWrapper 的 set_hyper，`optimizer.py:53`）→ 训练推进 → tracker 若监控指标劣化 N epoch 触发 run=False → Learner 的 `_call` 链感知 run=False 提前收束 → SaveModelCallback 已在每 improvement 存盘。整个过程零 Learner 核心改动。

## 设计决策
1. **order 数轴代替继承层级**：回调间依赖（进度条要在指标更新后）用标量排序表达，配 `sorted('order')`；
2. **run=False 软终止**：任何回调都能优雅叫停训练（早停、lr_find 的发散检测），不需要异常机制；
3. **@patch 注入而非方法堆积**：fit_one_cycle/lr_find/to_fp16 住在各自主题模块里，Learner 类保持稳定——"按主题组织代码，不按宿主类组织"；
4. **钩子名即文档**：before_fit/after_create/before_batch/after_loss/before_step/after_cancel...（十余个事件名）自解释，无需查文档；
5. 外部平台回调全部可选依赖（import 失败给安装提示），核心库零强制集成。

## 新人提示
- 写第一个回调从 `class MyCB(Callback): def after_batch(self): ...` 开始，`learn.add_cb` 或 fit 临时传入均可；
- 调试回调执行顺序：`learn.ordered_cbs('after_batch')` 现场打印；
- lr_find 之后正式训练前记得 `learn.remove_cb(LRFinder)`（或重启 Learner），残留回调会污染调度；
- Captum/wandb 回调需要在对应平台的上下文里用（wandb.init 之后），它们只是协议适配器不含平台逻辑；
- 正本对照：`nbs/13_callback.core.ipynb`（协议）、`14_callback.schedule.ipynb`（调度）、`17_callback.tracker.ipynb`（追踪）。
