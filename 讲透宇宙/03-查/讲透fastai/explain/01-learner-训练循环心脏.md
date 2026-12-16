# 01 · fastai/learner.py：训练循环心脏

## 角色定位
Learner（`fastai/learner.py:107`，700 行）是整个 fastai 的中枢对象：把 dls（数据）、model、opt_func、loss_func、metrics、cbs 六件事打包成一个可 fit 的训练器。它本身几乎不含算法——算法在优化器和回调里，Learner 只负责**调度与生命周期**。`from fastai.basics import *` 拿到的训练体验全部经由它分发。

## 内部结构
继承 GetAttr（默认属性委托到 `self.dls`），核心成员：
- 回调管理：`_grab_cbs`（L143）按类型筛回调，`add_cb/add_cbs`（L153/L145），`ordered_cbs(event)`（L180）按 `order` 排序后收集实现了该事件钩子的回调；
- 优化器：`create_opt`（L189）在 fit 时惰性创建，配合 `set_hyper` 支持逐层超参；
- 训练驱动：`fit`（L264）→ `_with_events`（L207）→ `_do_fit`（L259）→ `_do_epoch`（L255）→ `_do_epoch_train/_do_epoch_validate`（L246/L250）。`_with_events` 把任意动作包在 before_X/after_X 事件对里，异常时发 after_cancel_X，这是回调注入的总闸门；
- 清理：`_end_cleanup`（L275）每轮 fit 后置空 `dl/xb/yb/pred/loss`，防 GPU 内存滞留；
- 推理侧：`validate`（L285）、`get_preds`（L291）、`predict`（L328，带反解码回原始条目）。

文件后半（L376-392 附近）是 `remove_cbs/no_mbar/load/save` 等 docstring 修饰的 @patch 方法群——注意源码风格：Learner 的许多"方法"实际是模块级函数经 `@patch` 装饰器注入。

## 外部连接
- 上游依赖 `data.all`（DataLoaders 类型）、`optimizer`（OptimWrapper）、`callback.core`（Callback 基类），导入见 L14-16；
- `metrics.py` 的 AvgMetric 体系通过 `Learner.metrics` 挂载，由 progress 回调在 after_batch/after_epoch 聚合呈现；
- `interpret.py` 的 Interpretation/ClassificationInterpretation 消费 `get_preds` 的输出；
- vision/text/tabular 各应用层的 `*_learner` 工厂（如 `vision_learner`、`tabular_learner`）本质都是"Learner + 领域默认回调/损失/模型构造"的封装；
- 分布式 `distributed.py:192` 的 `distrib_ctx` 直接包装 Learner.fit。

## 数据流
一轮 `fit(n_epoch, lr, wd, cbs, reset_opt)`：先 `_grab_cbs` 合并默认回调（训练模式/进度条等）与临时 cbs → `create_opt`（首 fit 或 reset_opt）→ 逐 epoch 逐 batch：`before_batch` → 前向 `loss = loss_func(pred, yb)` → `before_backward` → 反传 → `before_step/after_step` → `after_batch`（指标累积在此）。batch 从 `self.dl` 来（TfmdDL 已做完 after_item/after_batch 变换），设备搬运由数据侧完成，Learner 不管。

## 设计决策
1. **事件驱动而非继承驱动**：扩展点是回调不是子类，TrainEvalCallback（order=-10）连 train/eval 模式切换都做成回调——Learner 核心 700 行保持极小；
2. **GetAttr 委托**：`learn.dls` 的属性（如 `learn.vocab`）直接透传，省掉大量转发代码，代价是 IDE 补全失灵；
3. **argparse 式参数展开**（`_cast/call_cb`）：回调钩子可声明 `**kwargs` 少量具名参数，Learner 按名分发——半结构化的鸭子类型协议，比纯 kwargs 快又比强类型签名灵活；
4. fit_one_cycle/lr_find/to_fp16 全部不在本文件——全部以 @patch 方法形式从 callback 模块注入，心脏保持零策略。

## 新人提示
- 读源码先追 `_with_events` 一个函数，整个训练生命周期就通了；
- 调试时 `learn.cbs` + `learn.ordered_cbs('after_batch')` 能打印出真实执行的钩子序列；
- 改行为优先写 Callback 而不是子类化 Learner（仓内 19 个回调文件全是这个姿势）；
- 本文件是 nbdev 导出产物，正本是 `nbs/13a_learner.ipynb`，两边对照读有惊喜（笔记本里有课堂讲解）；
- `learn.xb/learn.pred` 在 fit 结束后被 `_end_cleanup` 置空，别指望 fit 后还能取到。
