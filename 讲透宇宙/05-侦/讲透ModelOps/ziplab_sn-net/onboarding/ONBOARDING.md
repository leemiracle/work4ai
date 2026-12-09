# SN-Net(Stitchable Neural Networks)Onboarding

> 仓:`repos/ziplab/SN-Net`(commit c2dcf30,入图 72 文件)。图谱:`.understand-anything/knowledge-graph.json`(348 节点 / 415 边 / 14 层 / 16 步 tour)。本仓无 DeepWiki 页,上游 README 拷贝在 `$OUT/repo-docs/`。所有行号锚均以 `nl -ba` 核实。

## 1. 这是什么项目

SN-Net 是 CVPR 2023 Highlight 论文《Stitchable Neural Networks》(arXiv 2302.06586,README.md:7)的官方 PyTorch 实现。一句话定位:给定一族预训练锚网络(anchors),把每个锚按 block 切开,用极简缝合层(StitchingLayer,一个 `nn.Linear` 或 1x1 卷积)把前一个锚的激活映射到后一个锚的表征空间,运行时通过 `reset_stitch_id` 切换缝合位置,即得到一族不同 FLOPs/精度折中的子网络(README.md:28-30)。训练只花几十个 epoch 的教师蒸馏,评测时逐缝合配置记 FLOPs 写 `stitches_res.txt`。

成熟度定位:**科研代码**——全仓无单元测试(`git ls-files | grep -i test` 只命中 fork 的 `timm/models/layers/test_time_pool.py`,那是 timm 的推理期池化模块),四条实验线各自为政、互不 import。四个子目录:`stitching_deit`(plain ViT)、`stitching_swin`(hierarchical ViT)、`stitching_resnet_swin`(CNN 与 CNN-ViT,内嵌 timm fork)、`stitching_levit`(lightweight ViT),分别于 2023-02/03 分四批开源(README.md:16-19)。

## 2. 五分钟架构

四条线实现完全独立,但共享同一条骨架流水线:

```mermaid
flowchart LR
    A[预训练锚网络<br/>DeiT-Ti/S/B · Swin-Ti/S/B · ResNet18/50 · LeViT-192/256] --> B[缝合配置生成<br/>paired/unpaired_stitching<br/>+ get_stitch_configs]
    B --> C[StitchingLayer<br/>nn.Linear 或 1x1 Conv]
    C --> D[最小二乘初始化 ls_init<br/>ps_inv + stitch_init_bs=100]
    D --> E[教师蒸馏训练<br/>StitchDistillationLoss<br/>锚/缝合层分层学习率]
    E --> F[逐配置评测<br/>evaluate_snnet + FlopCountAnalysis]
    F --> G[stitches_res.txt]
    G --> H[visualize_stitches.py<br/>FLOPs-精度气泡图]
```

- **建锚**:deit 线经 pip timm `create_model` 下载 DeiT 权重(stitching_deit/main.py:127-139);swin 线在 build.py 硬编码三档后从 YAML 权重路径 `torch.load`(stitching_swin/main.py:119-122);resnet_swin 线从 JSON 锚清单建锚(stitching_resnet_swin/train.py:520-547);levit 线把两张模型卡写死在代码里(stitching_levit/main.py:255-264)。
- **配置生成**:`paired_stitching`(等深滑窗,`stitch_kernel_size`/`stitch_stride`)与 `unpaired_stitching`(不等深用 `F.interpolate` 对齐 block 序号)产出 `(front_blk, end_blk)` 对,`get_stitch_configs` 再展开成候选组合(stitching_deit/utils.py:247-348)。
- **初始化**:一个 batch(100 样本)过锚网络,对每对 block 边界特征解最小二乘 `ps_inv`,多路径共享同一缝合层时取权重平均(stitching_deit/snnet.py:61-95)。
- **训练**:训练期 forward 每步随机采样缝合配置(stitching_deit/snnet.py:99-100);损失为「基础 CE ×(1-α)+ 教师蒸馏 × α」的 `StitchDistillationLoss`(stitching_deit/losses.py:66);分层学习率两派——全局 lr 降 10 倍(deit/levit)或锚 0.1×/缝合层 1.0×(swin/resnet_swin),对应 README.md:72-73。
- **评测**:`evaluate_snnet` 逐配置 `reset_stitch_id`,`FlopCountAnalysis` 记 FLOPs,断点续评(读已写文件的最后一行 cfg_id),逐行 JSON 追加写 `stitches_res.txt`(stitching_deit/engine.py:82-144)。
- **可视化**:两个 `visualize_stitches.py` 都读 CWD 相对路径 `results/stitches_res.txt` 画气泡图(stitching_deit/visualize_stitches.py:20 / stitching_swin/visualize_stitches.py:22)。

四条线配置形态差异:deit=argparse+`--config` JSON 覆盖(stitching_deit/params.py:165-173);swin=yacs+`--cfg` YAML(stitching_swin/main.py:40);resnet_swin=argparse+`--stitch_config` 锚清单 JSON(stitching_resnet_swin/train.py:361);levit=纯命令行、无配置文件(stitching_levit/README.md:29-38)。

## 3. 目录地图

图谱 14 层按实验线归并成五组:

- **项目总览(图谱层 1)**:根 README.md 是唯一全局地图;`stitching_resnet_swin/requirements.txt` 是全仓唯一依赖清单(README.md:34-55)。
- **DeiT 线(图谱层 2-4,13 文件)**:缝合核心 `stitching_deit/snnet.py`+`models.py`+`losses.py`;训练评测链路 `main.py`/`engine.py`/`params.py`/`utils.py` 等 7 件;配置与外围 JSON/eval.sh/visualize 等 7 件。代表锚:stitching_deit/snnet.py:10(StitchingLayer)、stitching_deit/engine.py:82(evaluate_snnet)。
- **ResNet-Swin 线(图谱层 5-7,20 文件)**:fork 内缝合核心(`timm/models/snnet.py` 等 5 件)、timm fork 包入口与打包(10 个 barrel/setup 件)、训练入口与配置(`train.py`/两 JSON/distributed_train.sh)。代表锚:stitching_resnet_swin/timm/models/snnet.py:129(1x1 卷积 StitchingLayer)、stitching_resnet_swin/train.py:549(延迟导入 SNNet)。
- **Swin 线(图谱层 8-11,21 文件)**:缝合核心 `models/` 六件、训练评测链路五件、四线唯一成包的数据层 `data/` 五件、YAML/脚本外围五件。代表锚:stitching_swin/models/snnet.py:127(SNNet)、stitching_swin/config.py:157-158(两个 LR_SCALE)。
- **LeViT 线(图谱层 12-14,12 文件)**:自持 LeViT 模型库 `levit.py`+`levit_c.py`+`snnet.py`+`losses.py`;训练链路五件;外围三件。代表锚:stitching_levit/levit.py:457(extract_block_features)、stitching_levit/main.py:255-258(硬编码两锚)。

未入图但存在于磁盘:`stitching_swin/` 里与缝合无关的上游 Swin 变体(`main_moe.py`、`models/swin_transformer_v2.py` 等)与 CUDA kernels;fork 的 `timm/` 只保留 SN-Net 写/改的文件+barrel;results/figures/logs/LICENSE。提到这些文件时注意「未入图」。

## 4. 核心子系统深读

**① 三份 SNNet/StitchingLayer 实现的分叉**。deit 版 `StitchingLayer` 是单个 `nn.Linear`(stitching_deit/snnet.py:10-21),`SNNet.__init__` 接收 `kernel_size/stride/nearest_stitching` 并支持多锚链式缝合(三锚 A→B→C,snnet.py:115-128 逐段执行);swin 版同为 `nn.Linear` 但按 stage 组织、只支持相邻两锚单点缝合(stitching_swin/models/snnet.py:113/254-261);fork 版把缝合层换成 `nn.Conv2d(in,out,1,1)` 适配 CNN 的 (B,C,H,W) 特征,`cnn_to_vit=True` 时顺带展平成 token 序列(stitching_resnet_swin/timm/models/snnet.py:129-146)。注意 stage 范围也不同:swin 版缝 stage 0/1/2(只跳 stage 3,stitching_swin/models/snnet.py:151-155),fork 版只缝 stage 1/2(跳 stage 0 和 3,stitching_resnet_swin/timm/models/snnet.py:174-176)——跨族缝合(ResNet×Swin)时 stage 0 不缝,推断是 stem 与 patch-embed 输出形态差异太大。

**② 缝合配置生成与最小二乘初始化**。deit 线的 `get_stitch_configs` 在 `nearest_stitching=True` 时同时弹出 tiny-base 对和三锚组合(stitching_deit/utils.py:311-316);而 `SNNet.__init__` 里另有一份 `candidate_combinations.pop((0,2))`(stitching_deit/snnet.py:40-42)——两处 nearest 检查作用于不同列表(配置字典 vs 缝合层容器),不是重复代码。`ps_inv` 对增广特征矩阵解 `pinv(x1_ones) @ x2`,返回 W 与 b(stitching_deit/utils.py:357-382),同一个物理缝合层被多条缝合路径共享时取多组解的均值(snnet.py:90-94)。swin/fork/levit 线把这组函数搬进各自 `models/snnet.py` 或 `utils.py`,fork 版还多了 conv 特征的 `np.transpose` 重排(stitching_resnet_swin/timm/models/snnet.py:86-98)。

**③ 训练策略**。冻结:deit 线非 fulltune 时只留参数名含 `stitch_layers` 或 `cls` 的参数可训练(stitching_deit/main.py:142-149);swin/fork 版靠 `set_weight_decay_stitch` 里 `if not param.requires_grad: continue` 尊重冻结(stitching_swin/optimizer.py:81-83)。分层学习率两条路径:swin 线显式传 `config.TRAIN.BASE_LR_SCALE/STITCH_LR_SCALE` 给 `set_weight_decay_stitch` 打 `lr_scale` 标(stitching_swin/optimizer.py:39,93-95),再由 timm Scheduler 基类在每次设 lr 时乘上系数(fork 版同一上游机制见 `timm/scheduler/scheduler.py:95-96`);resnet_swin 线则是 fork 直接把 `create_optimizer_v2` 默认路径替换成 `param_groups_weight_decay_stitch`(stitching_resnet_swin/timm/optim/optim_factory.py:264-265),train.py 里完全看不到 lr_scale 字样——分层是 fork 隐式注入的。蒸馏:`StitchDistillationLoss` 拿 SNNet 单一 logits 直接与教师比(stitching_deit/losses.py:66-110),与 DeiT 原版 `DistillationLoss` 的双头输出协议不同(第8-62行)。

**④ 逐缝合配置评测**。`evaluate_snnet` 的断点续评逻辑:先读完已有 `stitches_res.txt` 取最后一个 cfg_id,从 `last_cfg_id+1` 续评(stitching_deit/engine.py:83-89);每配置 `FlopCountAnalysis` 记 FLOPs(第111-115行),结果行含 cfg_id/acc/flops/params(第140-144行)。三份实现同构:swin 版在 stitching_swin/main.py:274-352,fork 版在 stitching_resnet_swin/train.py:1073-1181,levit 版在 stitching_levit/engine.py:87-145。

**⑤ 内嵌 timm fork 的组织方式**。`stitching_resnet_swin/timm/` 是 vendored fork:SN-Net 新增模块经 barrel 挂进 timm 原有导出(`timm/models/__init__.py:66` 末行 `from .snnet import *`;`timm/loss/__init__.py:5` 导出 StitchDistillationLoss),`version.py:1` 钉 `0.7.0dev0`,`setup.py:15` 包名仍叫 `timm`。**其余三条线的 `from timm…` 在运行时解析到 pip 的 timm 0.6.12**;resnet_swin 线靠「脚本所在目录优先于 site-packages」让 train.py 顶部的 `from timm.data import …`(stitching_resnet_swin/train.py:32-40)吃到仓内 fork——因此必须在 `stitching_resnet_swin/` 目录下运行 train.py。

## 5. 新人第一周路线(按图谱 tour 16 步排 5 天)

- **第 1 天(根 README+DeiT 核心,tour 步 1-2)**:读 README.md:24-30 搞懂「锚切块+缝合层+运行时切换」;精读 stitching_deit/snnet.py(165 行,全部)与 models.py:16-41(ViTAnchor 只加三个缝合接口)。跑不起来:锚权重与 ImageNet-1k 都要自备(models.py:60-69 会先查本地 `pretrained/` 再联网下载)。
- **第 2 天(DeiT 训练/评测链路+配置,tour 步 3-5)**:main.py:127-165(建锚→组装→冻结→ls_init)、engine.py:82-144、params.py:155-173、config/deit_stitching.json(22 行)。README 训练命令需 8 卡 `torch.distributed.launch`(stitching_deit/README.md:34-39);单卡可跑评测但注意 §7 的单卡 bug。
- **第 3 天(Swin 线,tour 步 11-14)**:models/snnet.py 对照 deit 版看 stage 化改造;config.py:157-158 两个 LR_SCALE 与 YAML 覆盖(configs/snnet/stitch_swin_ti_s_b.yaml:11-12);README.md:36-41(8 卡训练)/61-79(Selective Inference 示例)。swin 线 `--local_rank` 为 required 参数(stitching_swin/main.py:72),必须走 launcher。
- **第 4 天(ResNet-Swin 线与 fork,tour 步 6-10)**:先看 train.py:520-550(JSON 锚清单→建锚→延迟导入 fork SNNet),再进 fork:timm/models/snnet.py 全文、resnet.py:722-767 与 swin_transformer.py:573-628 三接口、optim_factory.py:59-89/264-265。README.md:21-32 的 `./distributed_train.sh 8` 是唯一入口;权重表在 README.md:56-59。
- **第 5 天(LeViT 线+三份对照,tour 步 15-16)**:levit.py:457-501 三接口与五档工厂;main.py:255-264(两锚硬编码);对照三份 SNNet 的 `__init__`/forward/initialize 三段,归纳「零件放哪」的三种选择(deit:utils.py 后半;swin/fork:models/snnet.py;levit:utils.py 自持)。README.md:30-38 训练命令(`--epochs 100 --lr 5e-5`)。

四周环坑:所有训练都要 ImageNet-1k + 预训练权重 + GPU;评测权重从 GitHub release 下载(v1.0 deit/swin、v1.1 resnet 系、v1.2 levit)。

## 6. 构建与测试

环境以根 README.md:41-44 为准:`conda create -n snnet python=3.9` + `torch==1.12.1+cu113` + `pip install fvcore` + `timm==0.6.12`。注意:

- 全仓唯一的 requirements 文件是 stitching_resnet_swin/requirements.txt(4 行:torch>=1.7/torchvision/pyyaml/huggingface_hub),**不含 fvcore 与 timm**——但 fvcore 被 stitching_resnet_swin/train.py:69、stitching_swin/main.py:34、stitching_levit/engine.py:84 直接 import。按 requirements 装环境跑不起来,以根 README 为准。
- fork 的 setup.py 包名就叫 `timm`(stitching_resnet_swin/setup.py:15),版本 0.7.0dev0(timm/version.py:1)。在 fork 目录 `pip install .` 会顶替 pip 的 timm 0.6.12,使其余三条线的 `create_model` 注册表发生变化——**不要装**,让 fork 只以「目录内相对 import」方式生效。
- 无任何单元测试;`tox.ini` 只是 flake8 风格配置(stitching_deit/tox.ini:3,ignore F401/E402/F403/W503/W504)。

## 7. 设计哲学与坑

任务书与源码核实汇总的坑(全列表,每条一句+锚):

1. **requirements 缺依赖**:全仓唯一 requirements 不含 fvcore/timm,但三处直接 import(stitching_resnet_swin/train.py:69 等)。
2. **fork 同名顶替**:`pip install .` fork 会以 `timm` 之名顶替 pip timm 0.6.12(stitching_resnet_swin/setup.py:15)。
3. **拼写错 `args.in_chanes`**:stitching_resnet_swin/train.py:515 把 `in_chans` 写成 `in_chanes`,传 `--in-chans` 即 AttributeError(第514行 判断的是正确的 `args.in_chans`)。
4. **死注册项 `stitch_resnet_18_34_50`**:timm/models/resnet.py:1673-1676 的工厂函数体调用未定义的 `AssembleResNets`(全仓仅此一处出现),被 `create_model` 选中即 NameError。实际建 SNNet 走 train.py:549-550 的直接构造,此注册项从未被用。
5. **submitit 结构断裂**:stitching_deit/run_with_submitit.py:54 调 `classification.main(self.args)`,而 stitching_deit/main.py:55 的 `main()` 无参数——上游 SLURM 遗留,调用即 TypeError。
6. **恒假告警 `if C1 != C1:`**:stitching_swin/utils.py:88(本意 `C1 != C2`),相对位置嵌入维度不匹配时永远不会告警,直接走 else 分支。
7. **零调用 v2 函数**:stitching_swin/optimizer.py:98-123 `set_weight_decay_stitch_v2` 全仓零调用,且组名颠倒(一维参数进 `stitching_weights`、多维进 `stitching_bias`)。
8. **可视化目录耦合**:两个 visualize_stitches.py 都读 CWD 相对路径 `results/stitches_res.txt`(stitching_deit/visualize_stitches.py:20、stitching_swin/visualize_stitches.py:22),而写入方写的是 `args.output_dir`/`config.OUTPUT`——要把结果拷到 `results/` 才能画图。
9. **模块级 parse_args**:stitching_deit/params.py:165 在模块层 `parse_args()`,任何 `import params`(直接或经 models.py:10/logger.py:6)都会读 `sys.argv`,不带参数 import 即崩——「副作用式脚本」风格的核心。
10. **argparse `type=bool` 陷阱**(新发现,任务书未提):`--ls_init/--fulltune/--nearest_stitching` 均为 `type=bool`(stitching_deit/params.py:156/160/161),命令行传 `--ls_init False` 解析为 True(非空字符串);想关只能靠 `--config` JSON 覆盖(params.py:166-172 的 setattr 通道)。
11. **logger 副作用改写 output_dir**(新发现):stitching_deit/logger.py:15-21 在 import 时建 `outputs/<exp_name>/`、`setattr(args, 'output_dir', …)` 强制覆盖 params 的 `--output_dir`(params.py:123 默认空串),且 第18-19行 发现旧 checkpoint 时自动置 `args.resume` 断点续训——README.md:58 所说 `outputs/` 目录的机关全在这 8 行。
12. **单卡评测炸 `model.module`**(新发现):stitching_deit/engine.py:143 直接 `model.module.get_model_size(cfg_id)`,无 第98-107行 那样的 hasattr 分支——单卡(非 DDP)跑完第一个配置写结果时 AttributeError。
13. **死 throughput 引用不存在方法**(新发现):stitching_deit/main.py:35-37 的 `throughput()` 调 `model.reset_latency_level(args.latency_level)`,SNNet 无此方法(全仓零定义);好在 main 里从未调用它,纯死代码。
14. **`forward_norm_head` 零消费**(新发现):stitching_deit/models.py:38 定义的第三个接口从未被调用,snnet.py:130 实际用 timm 原生 `forward_head`。
15. **LeViT 线 `--model` 参数无效**(新发现):stitching_levit/README.md:30 命令里的 `--model stitch_levits` 在 main.py 中零消费(grep `args.model` 无命中),锚硬编码于 main.py:255-258。
16. **LeViT 分层学习率函数闲置**(新发现):stitching_levit/utils.py:366 `param_groups_weight_decay_stitch` 全仓零调用,本线实际用 timm `create_optimizer` 全局 lr 5e-5(main.py:314 + README.md:35)——即根 README.md:72 的「全局降 10 倍」路线;其默认参数 stitch_lr_scale=0.1 也与 fork 版 1.0 不同。
17. **空脚本**:stitching_deit/scripts/train.sh 是 0 字节空文件(未入图)。
18. **LeViT README 漏列 timm**(新发现):stitching_levit/README.md:6-12 的 Requirements 只列 PyTorch/CUDA/fvcore,但 main.py:14-19 大量 `from timm import …`——装环境仍需 timm 0.6.12(与其余三线一致)。
19. **LeViT `no_weight_decay` 死名单**(新发现):stitching_levit/snnet.py:72-74 返回 `{'pos_embed', 'cls_token'}`——从 deit 版抄来未改,LeViT 根本没有这两个参数;正确免 decay 集是 `attention_biases`(levit.py:453-455)。默认优化路径不触发,接上分层函数时才会静默漏项。
20. **LeViT 块编址 `stage_id * 10` 是结构常数**(新发现):levit.py:482/489 用 10 进位把扁平 blocks 列表换算成 stage 边界,仅当 X='4_4_4'(每 stage 4 对块+1 对 Subsample=10 块)成立;换缝 LeViT_128S(specification X='2_3_4',levit.py:17)即错位。
21. **同仓 submitit 两态**(新发现):deit 版断在 `get_args_parser` 缺失(stitching_deit/run_with_submitit.py:14 调用 `classification.get_args_parser()`,但 deit 线已被 params.py 模块级 argparse(params.py:165)取代、该线无任何定义,main 模块自然无此属性;全仓仅 stitching_levit/main.py:30 定义它);levit 版因保留函数式结构(main.py:30/185)接口全部对得上(run_with_submitit.py:16/63,推断可用)——多节点需求走 levit 线或自行重构 deit 线。

设计取舍(标注推断者均为从代码/README 推断):缝合层用最小二乘初始化,是为了从随机初始化的「缝合破坏锚表征」冷启动快收敛——README.md:67 明说 "A few samples can be enough",一百个样本一个 batch 即可(stitch_init_bs=100,deit_stitching.json:19);分层学习率是因锚已预训练、缝合层从零(或最小二乘)起步,两者最优步长差一个量级(README.md:73);ResNet 线要 fork timm 而其它线用 pip timm,推断是 CNN 需要在 ResNet stage 内部插 `forward_until/forward_from` 接口且缝合层要 1x1 卷积,这些改动侵入模型定义,而 DeiT/Swin 线只在外面包一层(ViTAnchor 继承 VisionTransformer 只加方法,stitching_deit/models.py:16-41),不需要动 timm 本体。

## 8. 深入索引

explain 七篇(本目录 `../explain/`):

| 文件 | 一句话 |
|---|---|
| explain-01-deit-stitching-core.md | DeiT 线缝合核心三件:StitchingLayer/SNNet 链式缝合、ViTAnchor、两种蒸馏损失 |
| explain-02-deit-training-and-eval.md | DeiT 训练评测链路:main/engine/params 的副作用式脚本风格与逐配置评测 |
| explain-03-resnet-swin-fork-core.md | fork 内缝合核心:1x1 卷积缝合层、三接口、隐式分层学习率机制 |
| explain-04-resnet-swin-training.md | ResNet-Swin 入口配置与 timm fork 的组织打包方式 |
| explain-05-swin-line-core-and-training.md | Swin 线核心与训练:yacs 配置中心、LR_SCALE 双通道、成包数据层之外的主线 |
| explain-06-swin-data-configs-and-deit-periphery.md | Swin 数据装配/配置外围 + DeiT 配置外围(submitit 断裂、可视化耦合) |
| explain-07-levit-line.md | LeViT 线全套:自持模型库、硬编码两锚、无分层学习率的轻量实现 |

图谱:`$REPO/.understand-anything/knowledge-graph.json`(与 onboard-input.json/tour 同目录);批产物在 `intermediate/batch-*.json`。上游文档拷贝:`$OUT/repo-docs/`(四个子目录 README,以仓内源码为准)。
