# explain-03 · ResNet-Swin 缝合核心(fork 内五件)

## 1 角色定位

本篇讲 `stitching_resnet_swin/timm/` 这个 vendored fork 里 SN-Net 写/改的五个核心文件(图谱层「ResNet-Swin 缝合核心」):`timm/models/snnet.py`(259 行,1x1 卷积版缝合层+stage 化 SNNet)、`timm/models/resnet.py`(1676 行,上游 ResNet 加三个缝合接口)、`timm/models/swin_transformer.py`(上游 Swin 加同名接口)、`timm/loss/stitch_loss.py`(59 行,缝合蒸馏损失)、`timm/optim/optim_factory.py`(378 行,分层学习率的隐式注入点)。这条线的使命是把 CNN(ResNet-18/50)与 CNN-ViT(ResNet×Swin-Ti)缝起来——全仓唯一跨架构缝合,因此实现与 deit 版分叉最大。

## 2 内部结构

**timm/models/snnet.py** 五段:`unpaired_stitching` 第7行(interpolate 对齐不等深 block 序号,比 deit 版多一个 `if i == 0: continue` 的 第22-23行 防零位);`paired_stitching` 第28行(滑窗,多 `k == 0` 与 `j >= k` 双过滤 第41-44行);`get_stitch_configs(depths, stage_id)` 第59行(按 stage 生成,只产相邻锚对 `comb = (i-1, i)` 第72行,不做 deit 版的多锚链展开);`rearrange_activations` 第86行(**conv 感知版**:4 维输入先 `np.transpose(axes=[0,2,3,1])` 把通道挪到最后再展平,第87-93行);`ps_inv` 第101行(与 deit 版同构,注意 第120行 没有 `.to(x1_ones.device)` 的跨设备搬运——deit 版有,本版没有,纯 CPU/GPU 一致性假设)。`class StitchingLayer` 第129行:`nn.Conv2d(in_features, out_features, 1, 1)`(第132行)+ `cnn_to_vit` 标志;`init_stitch_weights_bias` 第135-139行 会把最小二乘解出的 2 维权重 `view(*shape, 1, 1)` 升成卷积核(第136-137行);forward 第141-146行 卷积后若 `cnn_to_vit` 则 `reshape(B, C, -1).permute(0, 2, 1)` 展平成 token 序列(第143-145行)——CNN 前半接 ViT 后半的桥就这两行。`class SNNet` 第151行:`__init__(anchor_models, cnn_to_vit=False)` 第156行 读各锚 `mod.depths`(第160行),**只缝 stage 1 与 2**(第174-176行 `for i in range(4): if i in [0, 3]: continue`),每 stage 每锚对建 num_s 个卷积缝合层(第181-188行),`stitching_map_id[f'{i}-{front}-{end}']` 三段键(第187行);`initialize_stitching_weights` 第198行(多锚一次 `extract_stage_features` 第200-203行,逐 stage 逐层解 ps_inv,第217-229行,层索引用 `self.stitch_layers[stage_id-1]`——**因跳过 stage 0,容器序号与 stage 号差一**,第229行);`forward` 第234-259行:两锚单点缝合,`forward_until`(第250行)→缝合层(第255行,同样 `[stage_id-1]` 索引)→`forward_from`(第257行),链长恒为 1。

**timm/models/resnet.py** 在上游 ResNet 类里加四件:`extract_layer_features`(第715行 附近,单 stage 内逐 block 记特征 dict);`extract_stage_features` 第722-737行(stem conv1/bn1/act1/maxpool 第724-727行 后逐 layer 提特征,dict 键 0-3 对应 layer1-4);`forward_until` 第739-754行(跑至指定 stage/blk 后 break,双层循环 第747-753行);`forward_from` 第756-767行(从指定 stage 的 blk_id 起 `layer[blk_id:]` 第762行 续跑并 `forward_head` 第766行)。**尾部死注册项 第1673-1676行**:`@register_model def stitch_resnet_18_34_50(...)` 函数体调用 `AssembleResNets(...)`(第1675行)——该名字全仓仅此一处出现、从未定义,此注册项被 `create_model('stitch_resnet_18_34_50')` 选中即 NameError;实际建 SNNet 完全不经过它(train.py:549-550 直接 import SNNet 构造)。

**timm/models/swin_transformer.py** 加一组镜像接口:`extract_stage_features` 第573-582行(patch_embed 后逐 layer `layer(x, extract_feat=True)` 收集);`get_model_size_util` 第584-592行 / `get_model_size_from` 第594-606行(按 stage/blk 切段数参数,服务 SNNet.get_model_size);`forward_until` 第608-618行(layer 接 `end=blk_id`);`forward_from` 第620-628行(layer 接 `start=blk_id`,尾部 `norm+forward_head` 第626-627行)。可见 BasicLayer 被扩了 `start/end/extract_feat` 三个关键字。

**timm/loss/stitch_loss.py**:`StitchDistillationLoss` 第4行,`__init__` 默认 `distillation_type='hard'`(第10行)且「无教师自动降级 none」(第16行 `self.distillation_type = distillation_type if teacher_model else 'none'`——deit 版没有这个保护);forward 第20-58行 与 deit 版 StitchDistillationLoss 同构(单 logits 直比,第56行 hard 型)。

**timm/optim/optim_factory.py**:`param_groups_weight_decay_stitch` 第59-89行——四分组:no_decay/decay(锚参数,`lr_scale: base_lr_scale` 默认 0.1)+ stitching_weights/stitching_bias(`lr_scale: stitch_lr_scale` 默认 1.0,第84-88行);分组规则 `param.ndim <= 1 or name.endswith('.bias')` 进免 decay 组(第74行),名字含 `'stitch'` 单独归堆(第75/80行)。**注入点在 `create_optimizer_v2` 第264-265行**:上游此处本调 `param_groups_weight_decay`,fork 换成 `param_groups_weight_decay_stitch(model_or_params, weight_decay, no_weight_decay)`——只传两参,lr_scale 用默认 0.1/1.0,train.py 侧零改动就启用了「锚 0.1×/缝合层 1.0×」。

## 3 外部连接

上游同包:snnet.py 经 barrel 挂出(`timm/models/__init__.py:66` 末行 `from .snnet import *`);stitch_loss.py 经 `timm/loss/__init__.py:5` 导出;`train.py:34-35` `from timm.loss import ... StitchDistillationLoss` 直接消费。消费方 `train.py`:第520-521行 读锚清单 JSON→第525-541行 `create_model` 建锚(锚含 swin 时置 `cnn_to_vit=True`,第526-527行)→第542-546行 顺带 FlopCountAnalysis 打印锚 FLOPs→第549-550行 函数体内延迟 `from timm.models.snnet import SNNet` + 构造(延迟是因为 import 时脚本目录优先,必须确保解析到 fork 而非 pip timm)。优化器:`train.py:624` `create_optimizer_v2(model, **optimizer_kwargs(cfg=args))` 走 第264-265行 的替换路径。lr_scale 的最终消费者是 fork 自己的 `timm/scheduler/scheduler.py:95-96`(`param_group[field] = value * param_group['lr_scale']`,上游 timm 机制,swin 线靠 pip timm 同款机制,见 explain-05)。注意 `timm/optim/__init__.py` 并不导出 stitch 分组函数(grep 零命中)——它是纯内部实现细节。

## 4 数据流

**初始化流**:train.py 的 `initiailize_stitching_layer`(train.py:365 起,函数名拼错 initiailize)建临时 dataset/loader→SNNet.initialize_stitching_weights(x)(snnet.py:198):`extract_stage_features` 一次性收全锚全 stage 特征(第200-203行,ResNet 版见 resnet.py:722-737)→逐 stage(仅 1/2)逐锚对,把「同一物理缝合层服务的所有位置」收进 stitching_dicts(第212-215行)→每个位置取 `model_features[front][stage_id][front_id]` 与 `[end_id][end_id-1]` 解 ps_inv(第220-223行;ResNet 特征是 (B,C,H,W),conv 感知版 rearrange_activations 先转置)→均值化写入(第226-229行)。

**前向流**(ResNet×Swin 示例,cnn_to_vit=True):输入图 → 前锚 ResNet `forward_until(x, stage_id, blk_id)`(resnet.py:739,输出 (B,C,H,W))→ StitchingLayer 1x1 卷积保持空间结构、随后 reshape 成 (B, L, C) token 序列(snnet.py:143-145)→ 后锚 Swin `forward_from(x, stage_id, blk_id)`(swin_transformer.py:620,layer(start=blk_id) 续跑 + norm + head)。同族 ResNet18×50 时 cnn_to_vit=False,缝合层输出仍是 (B,C,H,W) 直传。

**梯度流**:全参数可训练(fork 版无 deit 式冻结分支),损失 = 基础 CE 与教师蒸馏的加权和(stitch_loss.py:58);optimizer 收到四分组 param groups,每组带 lr_scale——Scheduler 每次 set lr 时按组乘系数,锚参数实际步长 = 全局 lr×0.1,缝合层 = 全局 lr×1.0。

## 5 设计决策

- **为何 1x1 卷积**:CNN 特征是 (B,C,H,W),`nn.Linear` 只作用最后一维等价于逐像素线性,但要与 ViT token 序列互转时还得补 reshape;`Conv2d(k=1)` 原生保持空间结构,`cnn_to_vit` 时一步完成「通道映射+展平」,最小二乘解也无需改(2 维矩阵 view 成 1x1 核,第136-137行)。
- **只缝 stage 1/2(跳过 stage 0/3)**:stage 3(最后一个 stage)不缝是四线共识——尾部特征已高度任务特化;stage 0 不缝是本线独有(swin 版缝 stage 0,见 stitching_swin/models/snnet.py:151-155),推断原因是跨族时 ResNet stem 输出(CNN 特征,56×56)与 Swin patch-embed+layer0 输出(token 序列)形态差异大、且 stage 0 深度太浅可缝位置少。
- **`[stage_id-1]` 索引**:因跳过 stage 0,`self.stitch_layers` 容器只有两个元素,stage 1/2 分别落在下标 0/1(snnet.py:229/255);swin 版不跳 stage 0 所以直接 `[stage_id]`(stitching_swin/models/snnet.py:210/259)。对照两版时这是最容易看漏的一处。
- **分层学习率藏进 fork 默认路径**(optim_factory.py:264-265)而不是在 train.py 显式传参:好处是上游训练脚本(train.py 以 timm 官方 train 脚本为底座)零改动;代价是可发现性极差——不看 fork diff 根本不知道 lr_scale 存在(任务书亦未提,本文按源码核实)。
- **死注册项 stitch_resnet_18_34_50**(resnet.py:1673-1676):推断是早期「注册成 timm 模型」方案的残骸,后改为 train.py:549 直接构造,注册项忘删。它无害但误导——grep `snnet` 会以为走 create_model。
- **fork 的 SN-Net diff 集中在五个文件**:models/snnet.py(259 行全新)、models/resnet.py 与 models/swin_transformer.py(各加三个接口+辅助函数)、loss/stitch_loss.py(59 行全新)、optim/optim_factory.py(param_groups_weight_decay_stitch + create_optimizer_v2 两行替换)——对照上游 0.7.0dev0 时只需看这五处,其余 1600+ 行是原样保留的上游体量;这也是 vendored fork 的通用读法:「diff 面」而非「文件面」决定理解成本。
- **无教师自动降级**(stitch_loss.py:16)是三线独有的防御:deit 版 StitchDistillationLoss 在教师缺失时行为未定义(fork 版 `distillation_type if teacher_model else 'none'`),ResNet 线因为常用无蒸馏的纯 CE 复现路径(README.md:83 超参未调优的实验多),这个保护实际被高频触发。

## 6 新人提示

- **必须在 `stitching_resnet_swin/` 目录下运行 train.py**:import 解析靠「脚本目录优先于 site-packages」;从别处跑,`from timm.data import ...` 会解析到 pip timm 0.6.12,fork 的 SNNet/损失/优化器替换全部失效且报 ImportError(pip timm 无 StitchDistillationLoss 导出)。
- **不要 `pip install .`**:setup.py:15 包名 `timm`、version.py:1 是 `0.7.0dev0`——装上会顶替 pip 的 timm 0.6.12,污染其余三条线。
- 对照 deit 版读 snnet.py 时准备一张差集清单:conv 化 / stage 化 / 无多锚链 / 无 kernel_size-stride 参数 / `[stage_id-1]` 索引 / 无 nearest_stitching——六个差异一次看清。
- `unpaired_stitching` 的 `interpolate` 对齐只保证序号单调,深度差大时(如 4 vs 50)映射很粗;同 stage 深度差过大时缝合配置质量靠 README.md:83 说的「选 Pareto 前沿」兜底。
- 改锚搭配只动 JSON(`configs/resnet18_swin_ti.json:2` 一行锚名清单),但锚名必须是 fork `create_model` 注册表里的名字;swin 系锚名形如 `swin_tiny_patch4_window7_224`。
- 教师蒸馏默认开:train.py 的 distillation 参数组消费 stitch_loss;没有教师时 stitch_loss.py:16 自动降级 none,不会崩。
- **调试单锚对**:想单独观察某对缝合层,可用 `model.stitching_map_id`(键形如 `'1-0-1'`,snnet.py:187)反查容器序号,再对 `model.stitch_layers[stage-1][j]` 逐层 print 形状——比在 forward 里下断点快;ps_inv 解出的 W 范数异常大通常意味着 rearrange 的通道序错了(conv 特征转置那步,snnet.py:87-93)。
- **跨设备假设**:本版 ps_inv(snnet.py:101-125)没有 `.to(x1_ones.device)` 搬运(deit 版 utils.py:376 有),锚特征与增广矩阵必须同卡——多卡 DDP 下 initialize 在各 rank 本地执行所以天然满足;自己抽出来单卡复用时留意。
