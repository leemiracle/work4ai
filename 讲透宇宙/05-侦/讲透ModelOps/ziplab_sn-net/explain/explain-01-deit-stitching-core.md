# explain-01 · DeiT 缝合核心(snnet.py / models.py / losses.py)

## 1 角色定位

这三个文件是 SN-Net 全仓的「原型核心」:`stitching_deit/snnet.py`(165 行)定义论文的两个主角类 `StitchingLayer` 与 `SNNet`;`stitching_deit/models.py`(110 行)提供锚网络容器 `ViTAnchor` 与 DeiT 三档工厂;`stitching_deit/losses.py`(110 行)给出 DeiT 原版 `DistillationLoss` 与适配 SNNet 单输出的 `StitchDistillationLoss`。对应图谱层「DeiT 缝合核心」。其余三条线(Swin/ResNet-Swin/LeViT)的缝合实现都是从这三个文件出发的变体——读懂这里,后面三线只是「换形状」。

## 2 内部结构

**snnet.py** 分三段。头段导入(注意 `from logger import logger` stitching_deit/snnet.py:5 与 `from utils import get_stitch_configs, ps_inv` 第8行——import snnet 就会连带触发 params/logger 的模块级副作用,见 explain-02)。中段 `class StitchingLayer(nn.Module)`(第10行):构造只有一个 `nn.Linear(in_dim, out_dim)`(第13行),外加 `init_stitch_weights_bias`(第15-17行,`copy_` 写入最小二乘解)与 `forward`(第19-21行)——这是全仓最简缝合层,连激活函数都没有。尾段 `class SNNet(nn.Module)`(第24行):

- `__init__(anchors, kernel_size=2, stride=1, nearest_stitching=True)`(第29行):从各锚 `len(anchor.blocks)` 取深度(第36行),`get_stitch_configs` 产出配置与缝合层数(第37行);`candidate_combinations = list(combinations(..., 2))` 生成全部两两锚对(第40行),`nearest_stitching=True` 时 `pop((0, 2))` 剔除 tiny→base 跨档对(第41-42行);随后为每个锚对建 `num_stitches` 个 StitchingLayer 的 ModuleList(第46-51行),`stitching_map_id[f'{front}-{end}'] = i` 登记锚对→容器序号(第51行)。
- `reset_stitch_id`(第57-58行):推理期切换缝合配置的唯一入口,就是改一个整数属性。
- `initialize_stitching_weights`(第61-95行):最小二乘初始化(见 §4)。
- `forward`(第98-132行):训练期 `np.random.randint` 随机采样配置(第100行),推理期用 `stitch_config_id`(第102行);单锚配置直接透传锚网络(第108-110行);缝合路径:patch_embed 起步(第112行)→逐段跑锚 blocks(第115-121行)→按 `stitching_map_id` 找缝合层投影(第122-125行)→尾锚跑完剩余 blocks + `forward_head`(第127-130行)。
- `get_model_size`(第135-165行):按配置逐段数参数,单锚时直接 `sum(p.numel())`(第141-142行)。

**models.py**:`class ViTAnchor(VisionTransformer)`(第16行)继承 pip timm 的 VisionTransformer,只加三个缝合接口:`extract_block_features`(第22-31行,dict 记录每个 block 输出,键 -1 是 pos_embed 后)、`forward_patch_embed`(第33-36行)、`forward_norm_head`(第38-41行,**注意:此接口全仓零调用**,SNNet.forward 实际用的是 timm 原生 `forward_head`,snnet.py:130)。三个工厂 `deit_tiny_patch16_224`(第55行,embed_dim=192/depth=12/num_heads=3)、`deit_small_patch16_224`(第74行,384/12/6)、`deit_base_patch16_224`(第93行,768/12/12)都 `@register_model` 进 timm 注册表(第54/73/92行),权重优先本地 `pretrained/` 目录、缺失则 `torch.hub.load_state_dict_from_url` 下载(第60-69行)。三档的 token 数与 patch 粒度完全一致(224/16=196+1),深度也同为 12——**SN-Net 的 DeiT 缝合前提就是三锚同构、只差宽度**;宽度差(192/384/768)正是每个缝合层 Linear 的 in/out 维度来源(snnet.py:46-51 按锚对逐层构造时从 anchors 的 embed_dim 取维)。

**get_model_size 专段**(snnet.py:135-165):评测输出的 params 列由它数出。单锚配置直接 `sum(p.numel() for p in anchor.parameters())`(第141-142行);缝合配置则按「实际动用的段」累加——前锚 patch_embed+参与 blocks 的参数、缝合层、尾锚参与 blocks+head,未参与路径的锚参数不计入。这与 FLOPs 的口径一致:配置 cfg_id 越靠后(前段用大锚越多),params/flops 单调涨,构成 Pareto 曲线的一个点;README.md:70-77 的 Selective Inference 示例数字即来自这条曲线。

**losses.py**:`DistillationLoss`(第8行)是 DeiT 原版——期望模型输出 `(outputs, outputs_kd)` 二元组(第33-35行),否则抛 ValueError(第40-43行);soft 型走 KL+温度(第52-57行),hard 型拿教师 argmax 当标签(第58-59行)。`StitchDistillationLoss`(第66行)是 SN-Net 改版:不再拆元组,直接拿 SNNet 单一 logits 与教师比(第89行, 第101行, 第107行),其余公式同源;最终 `loss = base*(1-alpha) + distill*alpha`(第109行)。

## 3 外部连接

上游:`models.py:6-8` 从 pip timm 取 DropPath/VisionTransformer/register_model;`snnet.py:8` 从本目录 utils 取配置生成与最小二乘;`snnet.py:5` 从 logger 取全局 logger。下游:`stitching_deit/main.py:23` `from snnet import SNNet` 组装(第140行 传入 kernel_size/stride/nearest_stitching);`stitching_deit/engine.py:31` 在 ls_init 时调 `model.initialize_stitching_weights`;评测期 `engine.py:105/107` 调 `reset_stitch_id`、第143行 调 `get_model_size`;`stitching_deit/main.py:218` 用 StitchDistillationLoss 包 criterion;`hubconf.py:1` `from models import *` 暴露三工厂。横向:swin/fork/levit 三线的 snnet.py 是本文件的 stage 化/卷积化/轻量化副本(对照见 explain-05/03/07)。同目录的依赖闭环值得画一遍:snnet→utils(配置生成+ps_inv,均为纯函数),snnet→logger→params(副作用链,explain-02 §3),models→params(第10行 取 args 判 pretrained)——除 params/logger 这对「全局态」外,缝合核心本身只依赖 utils 的纯函数,这也解释了它为什么能被三条线近乎原样复制。

## 4 数据流

**初始化流**(ls_init,一个 batch):`engine.py:23-33` 从临时 loader 取一个 batch(经 mixup_fn,可 None)→ `SNNet.initialize_stitching_weights(x)`(snnet.py:61):先收集「每个物理缝合层要服务哪些缝合位置」`stitching_dicts[stitch_layer_id].add(stitch_cfg)`(第62-68行,共享缝合层的多路径合并);对每个锚对 `torch.no_grad()` 下取两个锚的全部 block 特征(第74-76行);对每层每个位置 `(front_id, end_id)` 取 `front_features[front_id]` 与 `end_features[end_id-1]`(第82-83行,注意 end 侧要减一——缝合层的输出对齐的是目标锚第 end_id 个 block 的**输入**,即前一个 block 的输出),`ps_inv` 解最小二乘得 w/b(第86行);同层多组解 `torch.stack().mean(dim=0)` 取均值(第91-92行)后 `init_stitch_weights_bias` 写入(第94行)。

**前向流**(训练):图片 → `anchors[comb[0]].forward_patch_embed`(第112行)→ 循环:锚 i 的 blocks[front_id:end_id] 逐块执行(第118-119行)→ 缝合层把 embed_dim 从锚 i 映射到锚 i+1(第123-125行,键形如 `'0-1'`)→ 尾锚剩余 blocks(第127-128行)→ `forward_head` 出 logits(第130行)。三锚链(A→B→C)时循环体执行两次,两个缝合层接力(第115-125行)。以 tiny→base 单点缝合(默认被 nearest_stitching 弹掉,但结构最能说明问题)为例:锚 0 跑 blocks[0:front_id](192 维 token),StitchingLayer 把 192→768,锚 2 跑 blocks[end_id:12] 全部剩余块再过 head——一次前向里 12 个 block 的「所有权」被 front_id/end_id 切给两个不同宽度的锚,这正是论文图 1 的动态路由。

**ps_inv 细节**(`stitching_deit/utils.py:351-382`):`rearrange_activations` 把 (B, N, C) 展平成 (B*N, C)(第351-354行);增广一列 1(第374-375行),`pinv(x1_ones) @ x2` 再转置(第376行),最后一列切出 bias(第379-380行)。注释标明来源为 renyi-ai/drfrankenstein 的 ps_inv(第360行)。数值上,这等价于对「前锚特征→后锚特征」的最小二乘拟合:196×100 个样本对 192×768 的映射矩阵超定,一个 batch 的 100 张图即可稳定求解——比梯度下降初始化快五个数量级,且不污染锚权重。

## 5 设计决策

- **缝合层为何是一个裸 Linear**:两锚在同粒度(同为 224/patch16、同 token 数)下,block 边界的激活只差通道数与坐标系,线性映射足够把前锚表征「搬运」进后锚空间;swin 线因 stage 间分辨率变化仍能用 Linear(token 通道语义不变),fork 线因 CNN 的 (B,C,H,W) 才换 1x1 卷积(stitching_resnet_swin/timm/models/snnet.py:132)。
- **最小二乘初始化而非随机**:锚已预训练,随机缝合层的输出落在后锚从未见过的分布上;`pinv` 解直接给出「前锚特征→后锚特征」的最优线性映射,一个 batch 就够(根 README.md:67)。均值化处理(第91-92行)承认共享缝合层无法同时最优服务多条路径,取折中。
- **nearest_stitching 双重出现**:`get_stitch_configs` 里弹 (0,2) 与三锚组合(utils.py:311-316),`SNNet.__init__` 又 pop 一次 (0,2)(snnet.py:41-42)。前者作用于「配置空间」(决定评测哪些子网),后者作用于「缝合层容器空间」(决定建哪些层的权重)——两份列表不同步的话要么评测到不存在的层、要么建了没人用的层,这里靠同一布尔开关保持一致。
- **`end_id-1` 的 off-by-one**:初始化对齐目标锚 block 的输入而非输出,保证缝合层输出可直接喂给目标锚的第 end_id 个 block——与 forward 的执行边界(第116行 `end_id = cfg[0] + 1` 切片含头不含尾)严格对齐。
- **forward_norm_head 定义未用**(models.py:38):推断是迭代遗留——早期版本可能显式过 norm,现在直接用 timm `forward_head`(snnet.py:130),接口留着但没了调用方。
- **本地权重优先的下载策略**(models.py:60-69):工厂先探测 `pretrained/` 本地文件,命中就不联网——三线复现实验的网络环境往往受限,这个顺序让「手工 wget + 断网训练」成为一等公民;swin 线干脆全部走本地 torch.load(explain-05),levit 线同理(explain-07),只有这里的 fallback 会碰网。
- **register_model 注册表级替换**:SN-Net 版 DeiT 工厂以同名 `deit_tiny_patch16_224` 等注册进 timm(第54/73/92行),`create_model` 取到的是带缝合接口的 ViTAnchor 而非 pip timm 原版 VisionTransformer——与 fork 线的「目录级顶替」(explain-03)解决同一个问题的两种手段:这里靠注册顺序(后注册者覆盖),那里靠 import 路径顺序。

## 6 新人提示

- 读 forward 时盯住三张表:`stitch_configs`(cfg_id→路径描述)、`stitching_map_id`(锚对→层容器)、`stitch_config_id`(当前选中)。三个名字只差一两个词,打印一次 `model.stitch_configs` 比盯代码快。
- 想复现「Selective Inference」:训练后 `model.reset_stitch_id(24)` 即是 2.76G/75.63% 档,stitching_deit/README.md:70-77 有现成数字。
- 别在 Python 里裸 `import snnet` 调试:snnet.py:5 的 logger 导入链会先解析命令行参数、建 outputs 目录(params/logger 副作用,详见 explain-02 §6)。
- `get_model_size` 数的是该配置实际动用的参数(stitching_deit/snnet.py:135-165),与 FLOPs 一起构成评测输出的 params/flops 两列;它不含未参与路径的锚参数,单锚配置除外(第141-142行)。
- 三锚链缝合(A→B→C)只存在于 deit 线(utils.py:336-346 的双 cfg 展开),且默认被 nearest_stitching 弹掉(第316行)——想看三锚链要把 `nearest_stitching` 设 false,但注意命令行 `type=bool` 陷阱(params.py:160),只能经 JSON config 关。
- **动手实验建议**:交互式探索时先 `model.eval()` 再 `reset_stitch_id(n)`(训练态会走 randint 分支,snnet.py:100,设的 id 不生效——最常见的「设了没反应」);配合 `model.stitch_configs[n]` 打印路径描述,能把 cfg_id 与「哪段用哪个锚」对上。
- 想单独验证缝合层质量:冻结路径(main.py:142-149 的 stitch_layers/cls 白名单)训练几个 epoch,只动缝合层——acc 不涨说明 ps_inv 初始化或 lr 有问题,涨到瓶颈说明锚本身需要微调,这是区分两类问题的最快实验。
- 读 losses.py 时先分清两个类的消费协议:DistillationLoss 要 `(outputs, outputs_kd)` 二元组(losses.py:33-35),StitchDistillationLoss 要单一 logits——给 SNNet 套错类会在第一个 batch 抛 ValueError(losses.py:40-43);main.py:217-220 的分派逻辑就是按 args.model 是否 'snnet' 选类,自定义新锚家族时记得同步这里。
