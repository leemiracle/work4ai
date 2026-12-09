# explain-07 · LeViT 线:轻量混合架构的缝合全链

## 1 角色定位

`stitching_levit/` 是四条线里最"原生态"的一条(图谱层「LeViT 缝合核心」+「LeViT 训练评测链路」):以 Facebook LeViT 官方仓为底座,平铺目录、纯命令行、无 config 文件无 YAML——缝合核心(`snnet.py` 136 行、`levit.py` 20KB、`levit_c.py` 17KB conv-stem 变体、`losses.py`)、训练评测(`main.py` 416 行、`engine.py`、`datasets.py`、`samplers.py`、`utils.py` 12KB)加外围(run_with_submitit.py、hubconf.py、README)。它缝的是 LeViT-192×LeViT-256(README.md:3),demo 场景是"一次训练覆盖 1G 级 FLOPs 谱系"的轻量端侧选择。**它也是四线中工程化最弱的一条**:锚硬编码、`--model` 参数零消费、分层学习率函数闲置(§5/§6)。

## 2 内部结构

**snnet.py(136 行)**——四线中最小的 SNNet:`StitchingLayer` 第12行 内部多一层 `.transform = nn.Linear(...)`(第15行,其余线 Linear 直接是层本身,权重路径因此多一跳);`SNNet.__init__(anchors)` 第31行 读 `mod.depth`(第35行,属性名是 `depth` 非 depths);单锚配置 第42-47行;**缝 stage 0/1、跳 stage 2**(第49-51行 `for i in range(3): if i == 2: break`)——四线的 stage 裁剪各不相同(deit 无 stage 概念/swin 缝 0/1/2/fork 缝 1/2);每 stage 层构造用 `anchors[front].embed_dim[i]`(第60行,LeViT 的 embed_dim 是三段列表);`stitching_map_id[f'{i}-{front}-{end}']` 第61行 三段键;`self.stitch_layers.append(...)` 第62行(**按 stage 直接 append,容器即 stage 序,无 fork 版的 -1 偏移**)。`reset_stitch_id` 第68行;`@torch.jit.ignore no_weight_decay` 第72-74行 返回 `{'pos_embed', 'cls_token'}`——**这是从 deit 版抄来后忘了改的死名单:LeViT 没有 pos_embed/cls_token**(levit.py:453-455 的正确免 decay 集是 `attention_biases`);`initialize_stitching_weights` 第77-108行(锚特征 第80-81行、end 侧减一 第100行、多解均值 第104-105行、写入 第107行);`forward` 第111-136行(训练随机采样 第113行、单锚透传 第118-119行、`forward_until` 第127行→双层索引取缝合层 第132行→`forward_from` 第134行,**单点缝合、链长恒 1**——无 deit 版三锚链)。

**levit.py(上游模型+缝合接口)**:`specification` 五档 第15-31行(LeViT_192 C='192_288_384' X='4_4_4' 第22-24行、LeViT_256 C='256_384_512' 第25-27行、**LeViT_128S X='2_3_4' 第16-18行 深 stage 不等**);五工厂 `@register_model` 第36-68行;blocks 扁平 Sequential 构建 第395-435行(Subsample 对 第413-434行);`subsample_ids` 扫描 第437-441行(按 `is_subsample_layer` 标志);双分类头 BN_Linear 第444-448行。SN-Net 加的接口:`extract_block_features` 第457-476行——subsample_ids 补总长(第462行),逐 stage 收特征,**只存奇数位 block 输出**(`if i % 2 == 1` 第470-471行,因为 LeViT 的 block 是 attention/ffn 成对,缝合只发生在"对"的边界);`forward_until` 第478-486行——**块编址公式 `idx = stage_id * 10 + (blk_id + 1) * 2`(第482行)**;`forward_from` 第488-501行(`idx = stage_id * 10 + blk_id * 2` 第489行、全局平均 `x.mean(1)` 第494行、distillation 双头推理期取平均 第495-498行);`forward` 第503-514行 原生整网;`model_factory` 第517-550行(down_ops 两条 Subsample 第531-535行、hybrid conv stem `b16` 第538行、pretrained 从 fbaipublicfiles hub 下载 第543-546行、`fuse=True` 时 `utils.replace_batchnorm` 第547-548行);`__main__` 自测块 第553-560行。**levit_c.py**:conv-stem 变体(LeViT_c 族五档 第36-68行,specification 同款 第15-31行),被 main.py:26 导入注册但 main 流程只用 levit.py 的两个锚。

**losses.py**:只有 `DistillationLoss` 第10行(DeiT 原版)——**本线没有 StitchDistillationLoss**,因为 LeViT 原生 forward 就返回 `(head, head_dist)` 二元组(levit.py:509),DeiT 版损失无需改造即可直接消费。

**utils.py(12KB)**:LeViT/DeiT 世家工具+缝合四件套:`replace_batchnorm` 第243-252行(推理融合 BN,fuse 参数的消费点)、`replace_layernorm` 第255-262行(依赖 apex,import 在函数体内 第256行);`unpaired_stitching` 第265-281行(interpolate 对齐)、`paired_stitching` 第283-308行(`j >= k` 过滤 第296-297行、stride 推进 第305行);`get_stitch_configs(depths, stage_id)` 第311-335行(sorted 后相邻锚对 `comb=(i-1, i)` 第324行,配置 dict 带 stage_id 键 第326-331行);`rearrange_activations` 第337-340行;`ps_inv` 第342-363行(`torch.linalg.pinv` 第357行、报错文案拼成 "psuedo" 第347行);**`param_groups_weight_decay_stitch` 第366-396行 全线零调用**(四分组带 lr_scale 第391-395行,默认 anchor/stitch_lr_scale 均 0.1 第370-371行);`save_on_master_eval_res` 第399行。

**main.py(416 行)**:Facebook 版权头 第1行;pip timm 导入 第14-19行;本地导入 第21-28行(`import levit`/`import levit_c` 第25-26行 双注册);`get_args_parser` 第30行(--batch-size 256 第33行、--epochs 1000 第34行、**--model 默认 'LeViT_256' 第37行——main 流程中 grep `args.model` 零命中,纯装饰参数**);`main(args)` 第185行 有参;蒸馏+finetune 互斥 NotImplementedError 第190-192行;val loader 1.5× batch 第240-241行;mixup 第247-253行;**锚清单 `model_cards` 硬编码** 第255-258行([('LeViT_192','pretrained/LeViT-192-92712e41.pth'),('LeViT_256','pretrained/LeViT-256-13b5763e.pth')]),逐锚 `create_model` + `torch.load(checkpoint_path)["model"]` 加载 第260-264行(LeViT 权重是带 'model' 键的 checkpoint dict);`SNNet(anchors)` 第266行;`--finetune` 分支 第268-283行(删 head 四键 第277-281行);**ls_init 临时 loader 第287-293行(batch_size=100 硬编码 第289行)→ `initialize_model_stitching_layer` 第296行 → `del` 第298行**;DDP(find_unused_parameters=True)第303-306行;lr 线性缩放 第311-312行(512 基准);**`create_optimizer(args, model_without_ddp)` 第314行 用 pip timm 工厂——缝合层与锚同 lr,无分层**;criterion 纯 CE 系 第320-328行;教师 第330-347行(`assert args.teacher_path` 第332行、`create_model(global_pool='avg')` 第334-339行、本地 checkpoint 加载 第344-345行);DistillationLoss 包装 第352-354行;resume 第357-369行;`--eval` 短路 第370-372行;训练循环 第377-400行(每 epoch 存 checkpoint.pth 第390-400行);训练毕 `evaluate_snnet` 第406行;`__main__` mkdir 第414-415行。

**engine.py**:`initialize_model_stitching_layer` 第18-28行(for+break 第28行 单 batch);`train_one_epoch` 第30-79行(AMP 第52行、`criterion(samples, outputs, targets)` 第54行、非有限 loss sys.exit 第58-60行、AGC 剪裁 第67-68行——clip_grad 默认 0.01/agc,LeViT 特有);**中段 import 第82-84行**(os/json/fvcore 夹在函数定义之间——tox.ini 式 E402 风格在此没人管);`evaluate_snnet` 第87-145行:断点续评 第89-94行、hasattr module 分支 第103-112行、逐配置 reset 第110/112行、FlopCountAnalysis 第116-117行、acc 循环 第121-134行、结果行含 cfg_id/flops/acc 第142-145行(**注意 log_stats 无 params 字段**——四线中唯一不数参数的评测)。`evaluate` 第150行 起(非 snnet 模型)。**datasets.py**:`INatDataset` 第14行、`build_dataset` 第58行(CIFAR 第61行/IMNET 第65行/FLOWERS 第69-75行——小数据集 ConcatDataset 复制 100 遍/INAT 第76行)。**samplers.py**:RASampler(deit 同款世系)。**hubconf.py**:`from levit import LeViT_128S, ... LeViT_384` 第4行。**run_with_submitit.py**:`classification.get_args_parser()` 第16行、`classification.main(self.args)` 第63行——**levit 版 main.py 确有 get_args_parser(第30行)且 main(args) 带参(第185行),接口全部对得上**(推断可用;对照 deit 版在 第14行 即断,explain-06 §2)。

## 3 外部连接

上游:facebookresearch/LeViT(main.py:1 与 engine.py:1 的版权头、README.md:57 致谢);pip timm(create_optimizer/create_scheduler/Mixup/NativeScaler,main.py:14-19)+ create_model 注册表(levit.py:36-68 的 @register_model 把锚模型挂进 timm)。权重:两个 fbaipublicfiles checkpoint(README.md:21-22 wget,加载在 main.py:262)。教师:任意 timm 模型+本地 path(--teacher-path 必须给,main.py:332)。下游:results/stitches_res.txt(README.md:52 提供作者评测样例,engine.py:145 追加写);release v1.2 的 levit_192_256_release.pth(README.md:42——**四线中唯一不走 v1.0 的发布**,发布时间最晚)。目录内还有 pretrained/(权重落位)与 results/(样例输出)两个数据目录。

## 4 数据流

**建模流**:model_cards 硬编码(main.py:255-258)→ create_model+torch.load → SNNet(anchors)(第266行)→ stage 配置生成(snnet.py:49-55,get_stitch_configs 相邻对)→ ls_init:第287-293行 临时 loader(batch=100)一个 batch → SNNet.initialize_stitching_weights(snnet.py:77,extract_block_features 收奇数位 block 输出 levit.py:470-471)→ ps_inv 解均值写入(snnet.py:104-107)。

**训练流**:RASampler→mixup(可选)→SNNet.forward 随机配置(snnet.py:113)→DistillationLoss(samples, outputs, targets)(engine.py:54;outputs 是 LeViT 二元组,hard 型拿教师 argmax)→AGC 剪裁+NativeScaler(engine.py:67-68)→单一 lr(create_optimizer,main.py:314;lr 先线性缩放 第311行)。无分层学习率、无冻结——全参数同 lr 5e-5(README.md:35)。

**评测流**:`--eval` 短路(main.py:370-372)或训练毕(第406行)→ evaluate_snnet:逐 cfg_id reset(engine.py:110/112)→ FLOPs(第116行)→ 全验证集 → JSONL 追加写 `args.output_dir/stitches_res.txt`(main.py:371)。断点续评同三线(engine.py:89-94)。

## 5 设计决策

- **`stage_id * 10` 编址是 LeViT 结构常数**(levit.py:482/489):X='4_4_4' 时每 stage 恰 4 对块(8 个)+1 对 Subsample 块(2 个)=10 个物理块,扁平 blocks 列表才能用 10 进位换算 stage 边界。**对 X='2_3_4' 的 LeViT-128S(specification 第17行)该公式直接错位**——想缝 128S 必须重写编址。这是"用算术编码代替结构索引"的脆弱性典型。
- **缝合只在"对"边界**(extract_block_features 的 i%2==1,levit.py:470):LeViT 的 attention+ffn 成对构成一个语义 block,缝在 ffn 之后特征更稳定——代价是有效深度减半,4_4_4 只有 4 个可缝位/stage。
- **param_groups_weight_decay_stitch 写了不用**(utils.py:366-396):四线里 deit 靠 JSON 开关、swin 靠 param group lr_scale、fork 靠劫持优化器工厂,唯独 levit 把工具函数抄来了却没接线(main.py:314 用 timm 原生 create_optimizer)——推断是移植时剪掉了分层策略、函数忘删。结果是本线缝合层与锚同 lr,与根 README.md:72-73 的推荐配方(全局降 10 倍或分层)不完全一致,复现时留意。
- **保留 get_args_parser/main(args) 函数式结构**(而非 deit 版模块级 parse_args):这使 run_with_submitit 无需改动即接口兼容(run_with_submitit.py:16/63 vs main.py:30/185)——四线中唯一多节点适配器存活的;副作用是 --model 这类"官方惯性参数"留在 argparse 里却无人消费(第37行)。
- **DistillationLoss 零改造复用**(losses.py:10):LeViT 原生输出二元组,deit 世系的蒸馏损失直接兼容——"选对底座省一层适配"的小样本。

## 6 新人提示

- **README.md:30-38 的 `--model stitch_levits` 是无效参数**:args.model 无人读,锚永远是 main.py:255-258 硬编码的 192/256;换锚(如 128×192)要改 model_cards+补 pretrained 路径,且 128S 会踩 §5 的编址坑。
- **README.md:6-12 的 Requirements 漏了 timm**:只列 PyTorch/CUDA/fvcore,但 main.py:14-19 大量 import timm——实际环境需要 timm 0.6.12(与其余三线一致)。
- **`--finetune` 与蒸馏互斥**(main.py:190-192 直接 NotImplementedError);教师蒸馏必须同时给 `--teacher-model` 与 `--teacher-path`(第332行 的 assert)。
- **评测输出没有 params 列**(engine.py:142-144 只有 cfg_id/loss/acc1/acc5/flops):想画 params-accuracy 散点要用四线中其他线,或自己数。
- **snnet.py:72-74 的 no_weight_decay 名单是错的**(pos_embed/cls_token 不存在于 LeViT)——好在默认优化路径不调用它(timm create_optimizer 只认模型自身的 no_weight_decay 方法,levit.py:453-455 的 attention_biases 版本会被用到);但若未来接上 param_groups_weight_decay_stitch 并传名单,会静默漏掉 attention_biases。
- 预训练权重必须手工 wget 到 pretrained/(README.md:19-23);model_factory 的 pretrained=True 走 hub 下载(levit.py:543-546)但 main.py:261 用 `create_model(name)` 默认 pretrained=False——权重实际来自 main.py:262 的本地 torch.load,别改错地方。
- 目录下 levit_c.py(conv-stem 变体)是被 import levit_c(main.py:26)连带注册的"备用件",当前锚组合不使用;读代码时可先跳过。
