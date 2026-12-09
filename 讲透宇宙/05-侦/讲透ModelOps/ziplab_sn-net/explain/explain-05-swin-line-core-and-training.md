# explain-05 · Swin 线核心与训练评测主线

## 1 角色定位

`stitching_swin/` 是四条线里「配置工程」最正规的一条(图谱层「Swin 缝合核心」+「Swin 训练评测链路」):以 Microsoft Swin-Transformer 官方训练仓为底座,缝合核心(`models/snnet.py` 263 行、`models/swin_transformer.py` 706 行、`models/build.py` 180 行、`losses.py`)与训练主线(`main.py` 427 行、`config.py` 356 行、`lr_scheduler.py`、`logger.py`、`utils.py` 226 行、`optimizer.py` 212 行)全套 yacs+YAML 化。它与 deit 线同构(纯 ViT 家族、nn.Linear 缝合层)但按 stage 重组,与 fork 版共享 stage 化思想但实现独立——同名 `snnet.py` 在仓里有两份不同实现,别混。

## 2 内部结构

**models/snnet.py(263 行)**:配置三函数 `unpaired_stitching` 第7行 / `paired_stitching` 第26行 / `get_stitch_configs` 第53行(签名 `(depths, stage_id)`,逐 stage 产相邻锚对 `comb=(i-1, i)` 第66行,与 fork 版同款);`rearrange_activations` 第79行 / `ps_inv` 第85行(deit 版直系,第104行 保留 `.to(x1_ones.device)` 跨设备搬运);`StitchingLayer` 第113行(`nn.Linear`,无 conv 分支);`SNNet` 第127行:`__init__(anchors)` 第132行 读 `anc.depths`(第136行),**缝 stage 0/1/2、只跳 stage 3**(第151-155行 `for i in range(4): if i == 3: continue`)——与 fork 版「跳 0 和 3」不同;层容器 `stitch_layers[stage_id]`(第169行,不偏移,因 stage 0 也缝);`reset_stitch_id` 第175行;`initialize_stitching_weights` 第179行(逐锚 `extract_stage_features`,第210行 直接 `[stage_id]` 索引);`get_model_size` 第214行(委托锚的 `get_model_size_util`/`get_model_size_from`,第225行/第233行);`forward` 第238-263行(两锚单点缝合,`forward_until`→Linear 缝合→`forward_from`)。**注意本版没有 deit 线的 kernel_size/stride/nearest_stitching 参数**——paired_stitching 全部默认参(第158行 调用没传)。

**models/swin_transformer.py**:`class SwinTransformer` 第503行(Microsoft 官方实现),SN-Net 加的接口在类尾部:`extract_stage_features` 第573行(逐 layer `layer(x, extract_feat=True)`);`get_model_size_util` 第584行 / `get_model_size_from` 第594行(按 stage/blk 切段数参数);`forward_until` 第608行(layer 接 `end=blk_id`)/ `forward_from` 第620行(`start=blk_id` + norm + head 第626-627行)。BasicLayer 因此扩了 start/end/extract_feat 关键字。

**models/build.py**:`build_model` 第15行 按 `config.MODEL.TYPE` 分发;`elif model_type == 'snnet':` 分支 第118行 硬编码三锚:tiny 第119行(`embed_dim=96` 第123行、`depths=[2,2,6,2]` 第124行、`num_heads=[3,6,12,24]` 第125行)、small 第138行(`embed_dim=96` 第142行、`depths=[2,2,18,2]` 第143行)、base 第157行(`embed_dim=128` 第161行、`num_heads=[4,8,16,32]` 第163行)→ 第176行 `SNNet([tiny, small, base])`。**头部 第8-13行 还导入 swin_transformer_v2/swin_transformer_moe/swin_mlp/simmim**(未入图的上游变体,build 分支引用它们但不属缝合主线)。`models/__init__.py` 一行 `from .build import build_model`(models/__init__.py:1)。

**losses.py**:`StitchDistillationLoss` 第4行(与 fork 版 stitch_loss 同构,`__init__` 第9行 默认 hard/0.5/1.0)。

**optimizer.py**:`build_optimizer` 第30行 内 第39行 调 `set_weight_decay_stitch(model, skip, skip_keywords, config.TRAIN.BASE_LR_SCALE, config.TRAIN.STITCH_LR_SCALE)`;`set_weight_decay_stitch` 第75-95行:三分组——锚 has_decay/锚 no_decay(均 `lr_scale: base_lr_scale`)+ `stitching_groups`(`lr_scale: stitch_lr_scale`,第84-86行 名字含 'stitch' 单独归堆,第93-95行);`set_weight_decay_stitch_v2` 第98-123行 **全仓零调用**且分组命名颠倒(第111-112行 一维参数进 stitching_weights、第116-117行 多维进 stitching_bias——语义反了,幸好没人用)。分层学习率消费链:torch AdamW 忽略 param group 里的自定义键但保留(optimizer.py:47-48),真正的乘法发生在 timm Scheduler 基类(本线 `lr_scheduler.py:11-13` `from timm.scheduler... import CosineLRScheduler/StepLRScheduler/Scheduler`——pip timm 0.6.12 的 Scheduler;fork 版同一上游机制可见 `timm/scheduler/scheduler.py:95-96`)。

**main.py(427 行)**:顶部批量导入八个本地模块 第23-32行(config/models/data/lr_scheduler/optimizer/logger/utils/losses)+pip timm create_model 第33行 + fvcore 第34行;`parse_option` 第38行(`--cfg` required 第40行、`--local_rank` required 第72行、`--eval` 第68行、`--throughput` 第69行);`initialize_model_stitching_layer` 第89行(单 batch);`main(config)` 第101行 **有参数**(deit 线无参):`build_loader` 第102行→`build_model` 第105行→**三锚权重加载 第119-122行**(`torch.load(config.MODEL.WEIGHTS[i])` + `strict=False`)→**ls_init 第124-128行**(`build_loader(config, init_stitch=True)` 第125行 产 batch_size=100 专用 loader,见 explain-06)→optimizer 第133行→DDP 第134行(`find_unused_parameters=True`)→criterion 第142-161行(StitchDistillationLoss 第161行)→AUTO_RESUME 第167-177行→EVAL_MODE 短路 第182-184行→训练循环 第197-204行(epoch 存 checkpoint);`train_one_epoch` 第212行(梯度累积 第234行/第241-243行);`validate` 第274-352行(断点续评 第280-286行、reset+get_model_size 第293-299行、FlopCountAnalysis 第306-307行、结果行 cfg_id/acc1/flops/params 第345-349行、rank 0 追加写 第350-352行);`throughput` 第356行。尾部 第427行 `main(config)`。**线性 lr 缩放 第400-407行**(含 ACCUMULATION_STEPS 补偿 第404-407行)。

**config.py(356 行)**:yacs 默认 `_C.TRAIN.STITCH_LR_SCALE = 0.5` 第157行、`_C.TRAIN.BASE_LR_SCALE = 0.1` 第158行(库默认);`_C.OUTPUT = ''` 第248行、`_C.TAG = 'default'` 第250行;`get_config` 合并 YAML→opts→命令行检测(第318-325行 output/tag/eval/throughput),最终 `config.OUTPUT = join(OUTPUT, MODEL.NAME, TAG)` 第344行(即 `output/stitch_swin_ti_s_b/default/`,README.md:58 的 `outputs/[name]/default/` 前半截与代码 `output` 差一个 s,以代码为准)。

**lr_scheduler.py**:`build_scheduler` 第16行 分发 cosine/linear/step/multistep,cosine 直接用 pip timm 的 `CosineLRScheduler`(第24-34行);Linear/MultiStep 两类本地子类 第66行/第118行。**logger.py**:`@functools.lru_cache()` 的 `create_logger` 第15-16行(Swin 官方工厂)。**utils.py**:`load_checkpoint` 第14行 / `load_pretrained` 第41行 / `save_checkpoint` 第131行 / `auto_resume_helper` 第159行 / `NativeScalerWithGradNormCount` 第200行;**坑 第88行 `if C1 != C1:`**——load_pretrained 里相对位置嵌入维度检查恒假(本意 `C1 != C2`),维度不匹配时不会告警而直接走 else 的插值分支。

## 3 外部连接

上游:pip timm 0.6.12(Mixup/accuracy/create_model/create_scheduler 系,main.py:20-33);Microsoft Swin-Transformer 官方仓(目录结构、config/logger/utils/data 全套世系,Copyright 头注释见 models/build.py:1-6 与 lr_scheduler.py:1-6)。下游:YAML 配置(`configs/snnet/stitch_swin_ti_s_b.yaml`,explain-06)、scripts/train.sh/eval.sh、visualize_stitches.py。锚权重:三个 22k→1k 预训练(权重路径列表在 YAML 第5-7行,加载在 main.py:119-122);教师 regnety_160(main.py:153-158,`create_model(pretrained=True)`)。models/__init__.py 单行 barrel 让 main.py:24 `from models import build_model` 生效。

## 4 数据流

**建模流**:YAML→config(`MODEL.TYPE: snnet`)→build_model 第118行 分支→三档 SwinTransformer 构造(第119-174行)→SNNet 组装(第176行,stage 配置生成见 §2)→pretrained 权重逐锚 load_state_dict(strict=False,main.py:121——strict=False 容忍 head 尺寸差异)→ls_init:专用 loader 一个 batch(explain-06 §4)过 `initialize_stitching_weights`(snnet.py:179)。

**训练流**:每 step:DDP forward(训练期随机配置,snnet.py:239-240)→StitchDistillationLoss(教师 no_grad 前向)→梯度累积(默认 1)→NativeScalerWithGradNormCount 反传(带 grad_norm 记录,utils.py:200)→lr_scheduler.step_update(main.py:243,per-step 余弦)。lr 三层作用:BASE_LR 线性缩放(main.py:400)→param groups 打 lr_scale(optimizer.py:93-95)→Scheduler 乘系数——**锚参数有效 lr = BASE_LR×0.1、缝合层 = BASE_LR×1.0(YAML 覆盖后,见 explain-06)**。

**评测流**:validate 第274行 逐配置 reset_stitch_id→FLOPs→全验证集→写 `<config.OUTPUT>/stitches_res.txt`(第278行)。AUTO_RESUME(main.py:167-177)扫 `config.OUTPUT` 下最新 checkpoint 自动续训(config.py:162 默认 True)。

## 5 设计决策

- **STITCH_LR_SCALE 库默认 0.5、YAML 覆盖 1.0**:config.py:157 的 0.5 是保守默认,YAML `STITCH_LR_SCALE: 1.0`(explain-06)把缝合层学习率抬满——对应根 README.md:73「锚小 lr、缝合层相对大 lr」的推荐配方;BASE_LR_SCALE 0.1 全程不变。
- **缝 stage 0 而fork 版不缝**:同族 Swin×Swin 的 stage 0 输出同为 token 序列(仅 embed_dim 96/128 之差),Linear 可接;fork 版跨族 ResNet stem 输出是 CNN 特征,stage 0 缝不动(explain-03 §5)。同一算法在不同架构配对下剪裁缝合空间,是「按 stage 缝合」策略(根 README.md:65)的两次落地。
- **get_model_size 委托锚模型**(snnet.py:225/233→swin_transformer.py:584/594):swin 的 downsample 层参数归属 stage 尾(swin_transformer.py:601-602),数参数必须懂 Swin 内部结构,干脆把工具方法写进 SwinTransformer 类——与 deit 版在 SNNet 里手数(snnet.py:145-164)是两种组织选择。
- **lr_scale 不在 optimizer 里乘**:torch 优化器构造时 group 里放 lr_scale 只是标记,实际缩放交给 timm Scheduler 每次 set lr——好处是 warmup/余弦曲线自动带系数;风险是若换用不认 lr_scale 的调度器,分层静默失效(本线无此问题)。
- **`--local_rank` required**(main.py:72):Swin 官方脚本惯性,强制走 distributed.launch,没有单卡裸跑路径——与 deit 线「单卡也能跑(但有 §6 bug)」形成对照。

## 6 新人提示

- 入口命令:`python -m torch.distributed.launch --nproc_per_node 8 --master_port 12345 main.py --cfg configs/snnet/stitch_swin_ti_s_b.yaml`(README.md:36-38);评测加 `--eval --resume [权重]`(README.md:51-55)。
- **改锚搭配要动代码**:build.py 第118-176行 硬编码 tiny/small/base,换锚(如 swin-B×swin-L)必须改 build.py 并补 YAML 权重——不像 resnet_swin 线改 JSON 即可。
- load_pretrained 的 pos_embed 维度检查失效(utils.py:88 恒假),输入尺寸与预训练不一致时会静默走双三次插值分支而非报错——排查「换了分辨率结果怪」时先想起这里。
- DDP 用了 `find_unused_parameters=True`(main.py:134):随机采样缝合配置导致每 step 只有部分锚参数参与图,必须放开;代价是反向略慢。
- `set_weight_decay_stitch_v2` 是带 bug 的死代码(optimizer.py:98-123),别把它当「更高级版本」抄走。
- 教师默认 regnety_160 且 `create_model(pretrained=True)` 需联网下载到 timm 缓存;离线环境先备好缓存或改 config.TEACHER_MODEL(explain-06)。
