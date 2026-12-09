# explain-04 · ResNet-Swin 入口与配置 + timm fork 的组织与打包

## 1 角色定位

本篇覆盖图谱层「ResNet-Swin 入口与配置」(`stitching_resnet_swin/train.py` 1186 行——全仓最大训练入口、`distributed_train.sh`、两个锚 JSON、README、requirements.txt)与「timm fork 包入口与打包」(七个 `__init__.py` barrel、version.py、setup.py、setup.cfg)。前者是这条线的运行主干,后者回答「一个 vendored fork 是怎么把自己伪装成 pip 包的」。缝合核心模型侧已在 explain-03 讲过,本篇聚焦入口与组织。

## 2 内部结构

**train.py(1186 行)**:以 timm 官方 ImageNet 训练脚本为底座——头部 docstring 原封保留上游署名(stitching_resnet_swin/train.py:15 "Hacked together by / Copyright 2020 Ross Wightman"),SN-Net 的改动集中在:①顶部 import 换成 fork 相对解析的 `from timm import utils` 第32行 / `from timm.data import …` 第33行 / `from timm.loss import … StitchDistillationLoss` 第34-35行 / `from timm.models import …` 第36-37行 / `from timm.optim import create_optimizer_v2` 第38行 / `from timm.scheduler import create_scheduler_v2` 第39行,外加 `import yaml` 第29行(上游遗留);②三个可选依赖 try-import 块:wandb 第42-48行、apex 第57-61行、functorch 第63-67行——缺库静默降级不报错,「日志没上 wandb/apex 没生效」先查这三段;③fvcore 第69行;④`--stitch_config` 参数默认 `configs/resnet18_swin_ti.json` 第361行;⑤main 流程:第513-517行 读 in_chans(**拼写坑:第514行 判断 `args.in_chans is not None` 而 第515行 取值写成 `args.in_chanes`,传 `--in-chans` 即 AttributeError**)→第520-521行 `json.load(args.stitch_config)`→第523-547行 逐锚 create_model+打印参数/FLOPs(锚名含 'swin' 时置 cnn_to_vit=True,第526-527行)→第549-550行 延迟导入并构造 SNNet→第557-558行 可选 grad checkpointing;⑥优化器 第624行 `create_optimizer_v2(model, **optimizer_kwargs(cfg=args))`(分层学习率经 explain-03 §3 的 fork 替换路径隐式生效);⑦lr 线性/开方缩放 第612-622行(`args.lr = args.lr_base * batch_ratio`);⑧训练循环+`validate` 收尾;⑨`validate` 第1073-1181行:断点续评(第1088-1094行 读已有 stitches_res.txt 尾行)→逐 cfg_id reset_stitch_id(第1101-1105行)→FlopCountAnalysis(第1114-1115行)→全验证集循环→结果行含 cfg_id/acc1/acc5/flops(第1174-1178行,rank 0 追加写 第1179-1181行)。**注意 第1086行 `output_dir = os.path.join(save_dir, f'stitches_res.txt')` 变量名叫 output_dir 实际是完整文件路径**——读代码时别被骗。数据管线走 fork 的 timm.data(train.py:33):create_dataset/create_loader 原班上游实现,SN-Net 未改;训练编排用的 CheckpointSaver/ModelEma/AverageMeter 全来自 `from timm import utils`(train.py:32→fork utils)。收尾杂项:output_dir 建目录与 exp_name 第820-830行(args.yaml dump 第843行)、`--eval` 短路直接 validate 后 return 第847-854行、create_scheduler_v2 第859-863行。

**distributed_train.sh(5 行)**:`python3 -m torch.distributed.launch --nproc_per_node=$NUM_PROC --master_port 12345 train.py "$@"`(stitching_resnet_swin/distributed_train.sh:4)——统一启动包装,README 两组训练命令与评测命令全走它(README.md:21-32/37-48/67-79),超参一致:`--epochs 30 --lr 0.05`(README.md:26-27/42-43)。

**两个 JSON**:`configs/resnet18_resnet50.json:2` 锚 `["resnet18", "resnet50"]`(同族 CNN×CNN);`configs/resnet18_swin_ti.json:2` 锚 `["resnet18", "swin_tiny_patch4_window7_224"]`(跨族 CNN×ViT)。整个配置文件只有 anchors 一个键——与 deit 线 22 键 JSON 形成两极(deit 线超参走 config,本线超参全在命令行)。

**requirements.txt(4 行)**:torch>=1.7/torchvision/pyyaml/huggingface_hub(stitching_resnet_swin/requirements.txt:1-4),全仓唯一 requirements;**不含 fvcore**(train.py:69 实际 import)也**不含 timm**(刻意——本线用仓内 fork,不装 pip timm;README.md:7-11 的 Requirements 节同样不列 timm)。

**fork 组织(图谱层「timm fork 包入口与打包」,10 文件)**:包根 `timm/__init__.py:1-4` 四行——`from .version import __version__` + 从 models 重导出 create_model 族;六个子包 barrel:`timm/models/__init__.py`(SN-Net 改动在末行 第66行 `from .snnet import *`,即「上游 barrel 末尾追加」模式)、`timm/loss/__init__.py:5`(`from .stitch_loss import StitchDistillationLoss`,同样追加在尾部)、`timm/data/__init__.py`(13 行,无 SN-Net 新增,纯上游)、`timm/optim/__init__.py`(15 行,无新增导出——param_groups_weight_decay_stitch 是内部函数不外抛)、`timm/scheduler/__init__.py`(8 行)、`timm/utils/__init__.py`(15 行)。版本钉在 `timm/version.py:1` `__version__ = '0.7.0dev0'`(介于上游 0.6.12 与正式 0.7 之间的 dev 快照)。打包三件:`setup.py:13` `exec(open('timm/version.py').read())` 取版本、`setup.py:15` `name='timm'`、`setup.py:17` 描述 "(Unofficial) PyTorch Image Models"、`setup.py:48` install_requires 四项与 requirements.txt 一致;`setup.cfg`(5 行)是 `[dist_conda]` conda 部署配置(setup.cfg:1-5)。

## 3 外部连接

train.py↔fork:所有 timm import 在 `stitching_resnet_swin/` CWD 下解析到 fork(explain-03 §3);fork↔pip timm:其余三条线(deit/swin/levit)的 timm 是 pip 0.6.12——**同名包两套实现并存于一个仓**是本仓最独特的依赖形态。上游溯源:train.py 与 fork 主体来自 rwightman/pytorch-image-models(train.py:15 的署名、setup.py:20 的 url);README.md:89 致谢 timm。权重:release v1.1 的 resnet_18_50.pth 与 resnet18_swin_ti.pth(README.md:58-59)。yaml/stdout 配套:train.py:29 import yaml(上游遗留,args.yaml dump 在 第843行)。wandb/apex/functorch 三可选依赖 try-import(第42-48/57-61/63-67行),无则静默降级。

## 4 数据流

**主流程**:distributed_train.sh 8 卡 → train.py main:argparse(timm 全家桶参数+--stitch_config)→ 建数据集/装载器(上游 create_dataset/create_loader,第33行 的接口)→ 读锚 JSON → 逐锚 create_model(pretrained=True 经 huggingface_hub 下载——requirements.txt:4 的用途在此)→ SNNet 组装(explain-03 §4 初始化流)→ create_optimizer_v2(隐式四分组+lr_scale)→ create_scheduler_v2(train.py:859-863)→ epoch 循环(train_one_epoch + CheckpointSaver)→ 训练毕 validate 逐配置写 `<output>/<exp>/default/` 下的 stitches_res.txt——README.md:81 说结果在 `outputs/[name]/default/`,实际路径由 `utils.get_outdir(args.output or './output/train', exp_name)` 拼出(train.py:830),README 把 `output/train` 误写成 `outputs/`(以代码为准)。

**评测流(--eval)**:第847-854行 直接 validate(save_dir=output_dir)后 return——与训练结束后的 validate 共用断点续评逻辑。

**锚 JSON 数据流**:第520-521行 读 dict→第525行 遍历 `stitch_configs['anchors']`→第526-527行 swin 检测→第528-541行 create_model。JSON 只有 anchors 键意味着换锚组合零代码改动、但锚必须都在 fork 注册表里。

## 5 设计决策

- **为什么 fork 而非 pip timm+外包装**(标注:推断):ResNet 线要在模型类内部(stage 循环、forward_head 之前)插截断接口,且优化器工厂的默认路径要替换;deit 线能靠继承(ViTAnchor)是因为 ViTAnchor 只需「在外面包方法」,ResNet 的 forward_until 要打断 stage 循环,继承改不动——只能改本体。代价是 1600+ 行的上游文件整块入仓、维护断连。
- **「barrel 末尾追加」的 fork 最小侵入策略**:六个 __init__ 里只有 models/loss 两处有新增(各一行),其余 barrel 原样——diff 面积最小,后续想同步上游也容易(这一策略使 fork 与上游 0.7.0dev0 的 diff 集中在 models/{snnet,resnet,swin_transformer}.py、loss/stitch_loss.py、optim/optim_factory.py 五个文件)。
- **train.py 不写死任何锚/超参**:锚在 JSON、超参在命令行——与 deit 线「都塞 config JSON」相反;好处是复现实验的完整命令就是 README 里的代码块,坏处是默认值跑不出论文结果(必须带全 --epochs 30 --lr 0.05 那串)。
- **setup.py 存在但不该用**:fork 打包配置齐全(name='timm'),但安装即顶替 pip timm 0.6.12;正确用法是「不装,靠 CWD 相对 import」——setup.py 的存在只是上游文件的自然保留(推断:作者无意让人安装)。
- **死注册项与延迟导入并存**(resnet.py:1673-1676 vs train.py:549):注册项是「把 SNNet 伪装成 timm 模型」的未竟方案残骸,延迟导入是现行方案——两代方案同仓,读码时以延迟导入为准。
- **JSON 只装锚、命令行装超参的复现学**:本线 README 的训练命令块(README.md:21-32)就是完整实验记录——超参全在命令里,换实验=换命令;代价是没有「默认能跑」的配置,漏抄一个 flag(如 --resplit --split-bn)结果就漂。与 deit 线「JSON 是 default setting」(README.md:92)互为镜像,选哪种取决于实验管理习惯。
- **`initiailize_stitching_layer` 的拼写**(train.py:365):函数名拼错但调用点一致,不影响运行;只是 grep `initialize` 找不到时要换 `initiailize`——同仓拼写坑两连(train.py:515 的 in_chanes 与此)。

## 6 新人提示

- 复现训练:进 `stitching_resnet_swin/` 目录,`./distributed_train.sh 8 [imagenet] -b 128 --stitch_config configs/resnet18_resnet50.json --sched cosine --epochs 30 --lr 0.05 --amp --remode pixel --reprob 0.6 --aa rand-m9-mstd0.5-inc1 --resplit --split-bn -j 10 --dist-bn reduce`(README.md:21-32 原文);评测同命令加 `--resume [权重] --eval`(README.md:67-79)。
- **不要传 `--in-chans`**(第513-517行 拼写坑,传了即崩);默认 in_chans=3 走得通。
- README.md:81 的输出目录写 `outputs/[name]/default/`,实际是 `./output/train/<exp_name>/`(train.py:830)——找 stitches_res.txt 按代码路径找。
- **作者自述本线超参未充分调优**(README.md:83 原文:Hyperparameters were barely tuned),某些缝合子网性能差属预期,选 Pareto 前沿即可;这解释了为何本线与 deit/swin 线超参风格完全不同(lr 0.05 SGD 系 vs 5e-5 AdamW 系)。
- 读 1186 行 train.py 的地图:第317-362行 参数定义、第505-660行 main 前半(锚+SNNet+优化器)、第660-950行 训练编排、第950-1070行 train_one_epoch、第1073-1181行 validate——缝合相关的只有加粗的那几处,其余是上游样板。
- fork 里 models/__init__.py 是全上游模型清单(第60-65行 还有 volo/xcit 等),grep 'snnet' 只命中末行——判断「SN-Net 改了哪些上游文件」用 `git log`/对照上游仓,别靠 barrel。
- 快速定位 train.py 里「属于 SN-Net」的代码就 grep 四个词:`stitch`(锚/配置/初始化/评测)、`SNNet`、`cnn_to_vit`、`StitchDistillationLoss`——命中行集中在 第513-560行/第612-624行/第1073-1181行 三段,其余千行是上游训练样板,可以按需跳读。
- 两个 JSON 是可互换的实验变量:同一命令把 `--stitch_config` 从 resnet18_resnet50.json 换成 resnet18_swin_ti.json 即切换同族/跨族实验,输出目录名也会随 exp 变化(第820-830行);注意跨族时锚 FLOPs 打印(第542-546行)会显示 Swin 的 4.5G 档,用于 sanity check cnn_to_vit 是否生效。
