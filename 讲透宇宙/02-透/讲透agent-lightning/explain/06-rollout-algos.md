# 06 深讲 rollout 管理与逐 rollout 算法族

## 一、角色定位

本篇四文件是 _rollout 桥的下半场：`agentlightning/verl/agl_rollout_manager.py` 负责入队、轮询、拉取结果；`agentlightning/verl/rollout_adapter.py` 把结果对齐成 verl 训练 batch；`agentlightning/verl/rollout_level_advantage.py` 与 `agentlightning/verl/per_rollout_loss.py` 是配套算法：优势下沉到 rollout 粒度、损失按 rollout 归一化。

## 二、内部结构

数据载体：Triplet 单轮 prompt-response-reward 加多模态 image_urls（`agl_rollout_manager.py:41`）；EnqueuedRollout 记 data_id/enqueue_time/running_at/finished_at；CompletedRollout 是终态聚合。

AglRolloutManagerBase：构造期把 local/k8s 配置塞进 rollout_config，HTTP 仅 GET 自动重试。`_create_rollouts`（`agl_rollout_manager.py:358`）train 每 sample 发 train_rollout_n 个、val 发 1 个；先过 hooks 再补 uuid4.hex 主键，预分配 id 使批量 POST 可重试。轮询首见 RUNNING 时记 running_at（docstring 注明 pod 分批启动时 QUEUING 会久留）。终态后 `_build_completed_rollout`（`agl_rollout_manager.py:448`）：从 format=triplet 事件过滤 triplets（error、HTTP>=400、空响应剔除）；多模态对齐 `_aligned_image_urls`（`agl_rollout_manager.py:166`）复刻服务端按 prompt token 去重留末次的视图，对不上数就整单放弃并打印告警（`agl_rollout_manager.py:237-242`）；最终奖励取最后一条 reward 事件挂到末个 triplet。

两个等待器：同步 enqueue_and_wait_until_completed（`agl_rollout_manager.py:517`）轮询全部终态，已完成的先删再继续轮询以压缩服务端状态；异步 enqueue_and_wait_until_group_completed（`agl_rollout_manager.py:573`）按 data_id 分组、断言组内恰好 train_rollout_n 个，凑满 target 组数即返回，未完成组作 carry-over 带回下轮，组读完即删。

`rollout_level_advantage.py`：`compute_rollout_level_advantage`（`rollout_level_advantage.py:15`）按 rollout_id 分组取首行为代表，硬校验组内 uid 与奖励一致，只对代表行跑 verl compute_advantage 再把标量优势广播回全组（`rollout_level_advantage.py:52-72`）；抽取时还要求组内优势逐 token 恒定（outcome 式奖励），否则报错（`rollout_level_advantage.py:143-147`）。

`per_rollout_loss.py`：`normalize_advantages_by_rollout`（`per_rollout_loss.py:16`）用"该 rollout 总 token 数 × 训练行数"做逐行除数并 clamp_min(1)；注册的 per_rollout_mean 损失是双向 clip 的 PPO——常规上下 clip 之外，负优势再经 clip_ratio_c（默认 3.0）下界裁剪（`per_rollout_loss.py:57-77`），聚合用 masked_sum 乘 dp_size 而非 masked_mean，因优势已预归一化（`per_rollout_loss.py:82-83`）。

`rollout_adapter.py`：prompt 左填充（超长砍头保尾）、response 右填充；transition 级每 triplet 一行，trajectory 级用 ids_startswith 前缀判定把多轮拼成一行、观察段 mask 置 0（`rollout_adapter.py:525-531`），拼不上的 mismatch 行截断留证上传 wandb（`rollout_adapter.py:542-560`）；奖励放在最后一个有效 token 位（`rollout_adapter.py:725-729`）；含图行构建 pixel_values 与 mrope 位置编码，is_drop 截断行或处理失败行一律降级纯文本而非报错（`rollout_adapter.py:641-665`）。

## 三、外部连接

manager 与 adapter 互相依赖；trainer 导入全部四件；测试对应四组同名 test_* 文件（图谱边可见）。manager 上游是 client 与 schemas；adapter 上游是 verl DataProto；per_rollout_loss 注册进 verl 的 policy loss registry，由 entrypoint 的 worker_process_setup_hook 在每个 Ray 进程触发（`per_rollout_loss.py:92`）。

## 四、数据流

一条 rollout 的生命周期：trainer 递 dict → `_create_rollouts` 展开发批 POST → server 排队、controller 执行 → manager 每 poll_interval 秒 GET 状态记时间戳 → 终态后拉 raw 与 triplet 两份事件 → `_build_completed_rollout` 组装 triplets/奖励/多模态对齐 → adapter 排序保序、逐 triplet 或合并成行、左右填充、奖励置末 token，产出含 uid/rollout_id_list 的 DataProto → trainer 算优势（代表行路径或原生）、per_rollout_mean 再逐 rollout 归一化进损失。异步模式未齐组的不进本步，随 carry-over 进下一轮。

## 五、设计决策

1. 训练单元从样本改为 rollout：GRPO 组是同一 prompt 的 n 次采样（data_id 组），rollout 级算法把一次完整 agent 交互当原子——代表行算优势再广播，同 rollout 各行共享同一标量优势。
2. 硬校验挡静默错误：uid 混组、奖励不齐、优势非恒定、多模态对不上全部 RuntimeError 或告警放弃，宁可炸不悄悄训错。
3. 幂等优先：预分配 rollout_id 使批量 POST 可重试；register_model/delete 容忍重复。
4. 逐 rollout 归一化配合 masked_sum：等价于每个 rollout 先内部求均值再跨 rollout 平均，长 rollout 不因 token 多主导梯度。
5. 双向 clip 是 DAPO 式下界：负优势的 ratio 失控被 clip_ratio_c 截住，防 collapse；多模态对齐尽力而为且留证——对不上走纯文本，mismatch 表与轨迹 artifact 上传 wandb 供审计。
6. 观察段 mask=0：trajectory 级把环境返回文本排除出策略梯度，只训模型生成的 token。

## 六、新人提示

- transition 与 trajectory 二选一；含图训练强制 transition（trajectory 合并破坏图-token 对应，adapter 直接抛错）。
- rollout_id_list/uid/data_id_list 三个 non_tensor 键贯穿算法族，排错先看它们是否对齐。
- 轮询默认 1s；carry-over 由 trainer 内存持有、不落盘，trainer 崩了未完成组即丢。
- 奖励缺失去 reward_fillna_value 填充（默认 0），val/reward 因此偏保守。
- 延伸阅读：trainer.py 看 enqueue 时机，server 的 events 路由看 triplet 格式如何生成。
