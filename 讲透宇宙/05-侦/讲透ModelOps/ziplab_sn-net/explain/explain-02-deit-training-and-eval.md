# explain-02 · DeiT 训练评测链路(main / engine / params / datasets / samplers / utils / logger / JSON)

## 1 角色定位

这一组文件(图谱层「DeiT 训练评测链路」+ 配置 `stitching_deit/config/deit_stitching.json`)是 DeiT 线的运行主干:把 explain-01 的缝合核心组装成可训练、可逐配置评测的完整脚本。它保留了 DeiT 官方训练脚本的全部惯性——**模块级副作用**(params 导入即解析命令行、logger 导入即建目录)是理解本线的钥匙。`stitching_deit/main.py` 283 行、`engine.py` 177 行、`params.py` 173 行、`utils.py` 382 行。

## 2 内部结构

**params.py(173 行)**:全文件就是一个模块级 argparse。训练参数 `--lr` 默认 5e-4(stitching_deit/params.py:41)、教师 `--teacher-model` 默认 regnety_160(第104行)、`--distillation-type` 默认 none(第107行)、`--output_dir` 默认空串(第123-124行)、分布式 `--world_size` 第141行 / `--dist_url` 第143行。缝合参数段 第155-163行:`--ls_init` 默认 True(第156行)、`--stitch_init_bs` 默认 100(第157行)、`--nearest_stitching` 默认 True(第160行)、`--fulltune` 默认 True(第161行)、`--stitch_stride` 第162行、`--stitch_kernel_size` 第163行。**关键三行在文件尾**:`args = parser.parse_args()`(第165行)——import 即执行;`--config` JSON 覆盖(第166-172行)只写「命令行没显式给过的键」(override_keys 集合 第168-169行);`del args.config`(第173行)。**注意三个开关是 `type=bool`**(第156/160/161行)——argparse 对非空字符串 `'False'` 也返回 True,命令行传 `--ls_init False` 关不掉,唯一的关闭通道是 JSON config(第170-172行 的 setattr 直接赋 Python 布尔)。

**logger.py(30 行)**:不是被动工具而是主动参与者。第6行 `from params import args`;第15行 `output_dir = os.path.join('outputs', args.exp_name)`;第16行 `mkdir(parents=True, exist_ok=True)`;第18-19行 若 `outputs/<exp>/checkpoint.pth` 存在且未显式 resume 则 `setattr(args, 'resume', checkpoint_path)` 自动断点续训;第21行 `setattr(args, 'output_dir', output_dir)` **强制覆盖** params 的 `--output_dir`;第24-25行 顺手把 args dump 成 `args.json`。README.md:58 说的「`stitches_res.txt` 在 outputs/ 目录下」,机关就是这 8 行,而不是 config 文件(deit_stitching.json 里根本没有 output_dir 键)。

**main.py(283 行)**:`throughput()` 第30-52行(死代码,见 §6);`def main()` 第55行 **无参数**(与 levit 线 `main(args)` 不同)。流程:分布式初始化 第56行 → 建 dataset/sampler 第73-98行(评测 batch 是 1.5 倍训练 batch,第110行)→ mixup 第116-122行 → `if args.model == 'snnet':` 分支 第127行:逐锚 `create_model(pretrained=True)` 第131-139行、`SNNet(anchors=..., kernel_size=..., stride=..., nearest_stitching=...)` 第140行;**冻结策略 第142-149行**:非 fulltune 时只有参数名含 `stitch_layers` 或 `cls` 的参数 `requires_grad=True`(注释明说 cls token 必须留给反向传播,第145行);**ls_init 第153-165行**:建 `batch_size=args.stitch_init_bs` 的临时 loader(第156行)喂 `initialize_model_stitching_layer`(第163行,即 engine.py:23)后 `del`。**学习率线性缩放 第187行**:`args.lr = args.lr * args.batch_size * utils.get_world_size() / 512.0`。教师 第204-214行(create_model pretrained=True);criterion 分派 第217-220行(snnet 用 StitchDistillationLoss);resume 第224-237行;`--eval` 短路 第239-244行(输出指向 `args.output_dir` 下的 `stitches_res.txt`,第241行);训练循环 第249-271行(每 epoch 存 checkpoint.pth);训练完再跑一次 evaluate_snnet 第277-278行(同一路径)。

**engine.py(177 行)**:`initialize_model_stitching_layer` 第23-33行(单 batch 喂初始化);`train_one_epoch` 第36-77行(AMP autocast 第53行、loss 非有限即 sys.exit 第59-61行、NativeScaler 反传 第67行);`evaluate_snnet` 第82-144行(见 §4);普通 `evaluate` 第148-177行(非 snnet 模型用)。顶部 第21行 `from fvcore.nn import FlopCountAnalysis`——deit 线 fvcore 依赖在此。

**datasets.py**:`INatDataset`(第11行)+ `build_dataset`(第54行,CIFAR 100 类 第59行 / IMNET 1000 类 第63行)+ `build_transform`(第76行)。数据集选择由 `--data-set` 驱动:IMNET 分支就是 torchvision ImageFolder 挂 transform(第63-67行),CIFAR 走 datasets.CIFAR100(第59-62行);iNaturalist 则用 INatDataset 自解析 json 标注(第11-53行)——三线里只有 deit 线保留了这些非 ImageNet 入口,排查「小数据集冒烟」时优先用 CIFAR。**samplers.py**:`RASampler`(第6行)重复增强采样——每样本 ×3(第27行 `len(dataset) * 3.0`)、按 256 对齐(第30行),配合 transform 里的 RandomResizedCrop/flip 实现同图三次不同增广:DeiT 论文的标配技巧,直接把有效 epoch 长度放大三倍(显存不变、吞吐 ×3,DataLoader 侧的 mixup 输入更稳)。**utils.py(382 行)**:前半是 DeiT 分布式/MetricLogger 工具,后半是缝合四件套 `paired_stitching` 第247行 / `unpaired_stitching` 第273行 / `get_stitch_configs` 第293行 / `rearrange_activations` 第351行 / `ps_inv` 第357行。**config/deit_stitching.json(22 行)**:锚三档 第3行、batch_size 128 第4行、`lr 5e-5` 第10行(=params 默认 5e-4 的 1/10,对应根 README.md:72 的「全局降 10 倍」)、epochs 50 第13行、fulltune/ls_init/nearest_stitching 全 true 第14-16行、stitch_init_bs 100 第19行、distillation_type hard 第20行、teacher regnety_160 第21行、`data_path` 第5行 是作者机器路径占位(README.md:41 要求先改)。

## 3 外部连接

main.py 顶部一次导入全部本地件:engine 的四个函数(main.py:19)、两种损失(第20行)、RASampler(第21行)、models(第22行)、SNNet(第23行)、utils(第24行)、params(第25行)、logger(第26行)。pip timm 侧取 Mixup/create_model/损失/调度器/优化器/NativeScaler(第11-16行)。**副作用导入链**:任何模块 import params(params.py:165)或 logger(logger.py:15-21)都会建 outputs 目录并可能改写 args——main.py:25-26 的导入顺序因此是「先 params 后 logger」,logger 才能读到 args.exp_name。下游:`run_with_submitit.py:51-54` `import main as classification; classification.main(self.args)` 试图复用 main(结构断裂,§6);`scripts/eval.sh` 是单卡评测入口(`--nproc_per_node=1 --dist-eval --eval`);`visualize_stitches.py` 消费 evaluate_snnet 的输出文件。

## 4 数据流

**训练数据流**:ImageFolder → RASampler(main.py:80,分布式重复增强)→ DataLoader(batch 128)→ mixup(可选)→ SNNet.forward(随机采样缝合配置,explain-01 §4)→ StitchDistillationLoss(samples, outputs, targets)(main.py:218;教师前向在 loss 内 no_grad,losses.py:93-94)→ NativeScaler 反传。每 epoch 结束 lr_scheduler.step(main.py:260)+ 存 checkpoint.pth(第262-271行,含 optimizer/lr_scheduler/scaler/args)。

**评测数据流(evaluate_snnet,engine.py:82-144)**:①断点续探测:读输出文件已有行取最后 cfg_id(第83-89行);②对每个 cfg_id:`reset_stitch_id`(第105/107行,hasattr module 分支)→ `FlopCountAnalysis(model, torch.randn(1,3,224,224).cuda())` 记 FLOPs(第111-115行)→ 全验证集循环记 acc1/acc5(第119-132行)→ 结果行 `{'cfg_id', 'acc1', 'acc5', 'loss', 'flops', 'params'}` 追加写文件(第140-144行,`save_on_master_eval_res` 在 utils)。**注意 第143行 `model.module.get_model_size(cfg_id)` 没有 hasattr 分支**(第98-107行 都做了)——单卡非 DDP 跑会在第一个配置收尾时 AttributeError;8 卡 launcher 起的进程有 .module,无恙。

**JSON 覆盖流**:命令行 `--config config/deit_stitching.json`(README.md:37)→ params.py:167 `json.load` → 逐键 setattr,但命令行显式给过的键优先(override_keys 从 sys.argv 收集,第168-169行)→ del args.config(第173行)。最终生效值 = 默认值 ← JSON ← 命令行,三层优先级。

## 5 设计决策

- **模块级 parse_args 是 DeiT 世家惯性与捷径的混合**:DeiT 官方脚本就这么写,作者照搬;好处是任何模块 `from params import args` 都拿到同一份配置(models.py:10 也这么做),坏处是库化复用为零(见 §6 坑)。
- **冻结名单只放行 `stitch_layers` 与 `cls`**(main.py:144):锚 block 的参数全部冻结时,反传梯度仍要穿过锚 blocks 到达缝合层,而 ViT 的 cls token 在 patch_embed/attention 里被使用,不放开则图断裂——第145行 注释原文 "cls token has to be included for backpropagation"。默认配置走 fulltune=true(deit_stitching.json:14),冻结路径是留给快速实验的。
- **评测输出用「追加写 + 读尾续评」**(engine.py:85-89/144):300+ 个缝合配置逐个评测耗时数小时,中断后重跑从 last_cfg_id+1 继续,天然幂等——四条线的 validate 全抄了这个模式(stitching_swin/main.py:280-293、stitching_resnet_swin/train.py:1088-1099、stitching_levit/engine.py:88-94)。
- **lr 线性缩放锚定 512**(main.py:187):继承 DeiT/timm 惯例,batch 128×8 卡=1024 时 lr 翻倍;swin 线同款(stitching_swin/main.py:400)。
- **JSON 键优先级设计**(params.py:168-171):「显式命令行 > JSON > 默认」,让 JSON 承载默认配置、命令行只做微调——但与 type=bool 开关组合后,布尔键事实上只能来自 JSON 或默认值。
- **评测 batch 放大 1.5×**(main.py:110):验证无反向、激活内存小,DeiT 世家惯例是 eval loader 用训练 batch 的 1.5 倍提速逐配置评测——300+ 配置 × 全验证集的评测时长直接受益;单卡复现时注意这也会放大显存峰值。
- **checkpoint 内容五件套**(main.py:262-271):model/optimizer/lr_scheduler/epoch/scaler 全存,配合 logger.py:18-19 的自动 resume,进程被杀后重启即从最近 epoch 续训;args.json(logger.py:24-25 dump)则让每次实验的超参可追溯——这两个小机制是「副作用式脚本」里少数值得继承的设计。

## 6 新人提示

- **不要在 REPL/脚本里 import 这个目录的任何模型模块**:`import params` 即解析当前进程的 argv(params.py:165),不带参数直接 SystemExit;`import logger` 还会在 CWD 建 `outputs/deit/` 目录(logger.py:15-16)。调试请走 `python main.py --config ...`。
- **outputs 目录会自动续训**:outputs/<exp>/ 下有旧 checkpoint.pth 且没传 --resume 时,logger.py:18-19 静默把它设为 resume——改了代码想从头训,先删 outputs 目录。
- **throughput() 是死代码别照抄**:main.py:35-37 调 `model.reset_latency_level(args.latency_level)`,SNNet 无此方法(全仓 grep 零定义),main 里也从未调用;params.py:153 的 `--throughput` 开关同样无人消费。
- **`--in-chans` 类拼写坑在别的线**:本线没有,但同仓 stitching_resnet_swin/train.py:515 有 `args.in_chanes`——复制代码跨线排查时记得这类错别字。
- **单卡评测已知 bug**:engine.py:143 的 `model.module`(§4)——单卡复现请用 `torch.distributed.launch --nproc_per_node=1`(scripts/eval.sh 正是这么写的)而不是裸 `python main.py --eval`。
- **stitch_init_bs 只是初始化 batch**:第153-160行 的临时 loader 只取一个 batch(engine.py:24 的 for+break),100 个样本解最小二乘,不是第二个训练阶段;显存不够可调小(deit_stitching.json:19)。
- 排查「复现数字对不上」的检查顺序:data_path 是否指向正确 ImageNode(第5行 占位路径)→ batch/lr 缩放(main.py:187 的 512 基准)→ outputs/ 是否残留旧 checkpoint(logger.py:18-19 自动 resume 会静默续训)→ teacher 是否联网拉到(regnety_160 首次运行需下载)。四步覆盖了绝大多数漂移源。
