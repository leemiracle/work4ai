# explain-06 · Swin 数据装配与两线的外围配置

## 1 角色定位

本篇覆盖图谱层「Swin 数据装配」(`stitching_swin/data/` 八件)、「Swin 配置与外围」(`configs/snnet/stitch_swin_ti_s_b.yaml`、scripts/train.sh、scripts/eval.sh、visualize_stitches.py、README)与「DeiT 配置与外围」(`config/deit_stitching.json`、scripts/eval.sh、run_with_submitit.py、hubconf.py、tox.ini、visualize_stitches.py、README)。数据装配几乎原样继承 Microsoft Swin 官方仓(ZIP/CACHE 两种加速模式全套),SN-Net 的唯一功能性增量是 `build_loader_init_stitch`——为最小二乘初始化单独造的 batch_size=100 装载器(explain-05 §2 已从 main.py 侧看过调用)。外围件则集中了本仓「文档与代码不一致」的多处坑。

## 2 内部结构

**data/__init__.py(15 行)**:`build_loader(config, simmim=False, is_pretrain=False, init_stitch=False)` 第7行 分发器——`init_stitch=True` 走 `build_loader_init_stitch`(第8-9行,SN-Net 唯一新增分支),否则 第10-15行 按 simmim/is_pretrain 分流到 `build_loader`/`build_loader_simmim`/`build_loader_finetune`(第1-4行 的四个导入)。simmim 两分支(data_simmim_pt.py / data_simmim_ft.py)是 Swin 官方仓的预训练遗产,本仓无人调用(main.py 只用 simmim=False)。

**data/build.py(约 180 行)**:头部版权署名 Microsoft(data/build.py:1-6);pip timm 导入 第13-15行;本地导入三件 第17-19行(CachedImageFolder/IN22KDATASET/SubsetRandomSampler)。**monkey-patch 段 第21-41行**:try 块里自定义 `_pil_interp`(第25-34行)后 `timm_transforms._pil_interp = _pil_interp`(第37-39行)——把 pip timm 的插值枚举补丁掉(torchvision 新版 API 兼容),except 兜底直接 import 旧名(第40-41行)。`build_loader` 第44行 起是标准五元组生产线,return 五件套 `dataset_train, dataset_val, data_loader_train, data_loader_val, mixup_fn`(第95行)。**`build_loader_init_stitch` 第97-122行 是 SN-Net 增量**:同样先建 train/val dataset(第99-103行,print 进度 第101行/第103行),sampler 选择与主 loader 同款(第107-113行,ZIP+part 模式用 SubsetRandomSampler 第109行),DataLoader **硬编码 `batch_size=100`**(第116行)、`drop_last=True`(第119行),return 单个 loader(第122行)——与 deit 线 `--stitch_init_bs` 可配(params.py:157)不同,swin 线写死 100。`build_dataset` 第125行 起:`DATASET == 'imagenet'` 时 ZIP_MODE 走 ann_file(第129-130行)。

**data/cached_image_folder.py**:`CachedImageFolder(DatasetFolder)` 第209行——ImageFolder 的缓存版,`__init__` 多 `ann_file/img_prefix/cache_mode` 三参(第228-229行,cache_mode 默认 "no"),`self.imgs = self.samples` 第234行 保持旧 API;文件级 `has_file_allowed_extension` 第18行 / `find_classes` 第29行 / `default_img_loader` 第201行(accimage 后端自适应 第203-204行)。**data/zipreader.py**:`is_zip_path` 第18行 判 `.zip@` 分隔符(第20行);`ZipReader` 第23行 类级 `zip_bank = dict()`(第25行)缓存已开 zip 句柄,`get_zipfile` 第30-35行 惰性打开。**data/samplers.py**:`SubsetRandomSampler` 第11行(`__iter__` 第23行 对 indices 做 randperm;`set_epoch` 第28行 空实现)。**data/imagenet22k_dataset.py + map22kto1k.txt**:22k→1k 类映射的 IN22KDATASET(build.py:18 导入,仅 `DATASET: imagenet22k` 时启用)。八件里还有一个非 py 资产 `map22kto1k.txt`(5KB 映射表)。

**configs/snnet/stitch_swin_ti_s_b.yaml(18 行)**:`MODEL.TYPE: snnet` 第2行、`NAME: stitch_swin_ti_s_b` 第3行(直接决定输出目录名,explain-05 §2)、`DROP_PATH_RATE: 0.2` 第4行、三个预训练权重路径 第5-7行(tiny/small 22kto1k_finetune + base 22kto1k);`TRAIN.EPOCHS: 50` 第9行、`WARMUP_EPOCHS: 5` 第10行、**`STITCH_LR_SCALE: 1.0` 第11行、`BASE_LR_SCALE: 0.1` 第12行**(覆盖 config.py:157-158 的库默认 0.5/0.1,缝合层学习率抬满);`BATCH_SIZE: 128` 第15行、`DATA_PATH: /home/datasets/imagenet` 第16行(作者机器路径,README.md:41 提醒改)、`TEACHER_MODEL: regnety_160` 第18行。**scripts/train.sh(3 行)**:`--nproc_per_node 1`(scripts/train.sh:1)——README.md:36 的 8 卡命令才是复现配置,sh 脚本只是冒烟入口;**scripts/eval.sh(4 行)**:同一命令加 `--eval`(scripts/eval.sh:4),与 train.sh 只差一个 flag。

**visualize_stitches.py(swin 版 61 行)**:读 CWD 相对路径 `results/stitches_res.txt`(visualize_stitches.py:22,与 deit 版 第20行 同款),cfg_id→dict(第25行);取 acc1/flops/params 三列(第29-31行);**前三个条目视为锚点**(第32-33行 `acc1[:3]`/`flops[:3]`,依赖「评测先写锚后写缝合」的顺序约定);`np.argsort(flops)` 排序后重排三列(第35-39行,deit 版无此排序);`sns.scatterplot(flops, acc1, size=params, ...)` 第41-42行 **位置参数传数据——seaborn 旧式 API**(推断:seaborn≥0.12 需改 x=/y= 关键字才能跑,未运行验证);锚点星标 `plt.scatter(..., marker='*', s=200, facecolor='orange')` 第44-45行;`anchor_names = ['Swin-Ti', 'Swin-S', 'Swin-B']` 第47行 硬编码(换锚必须改这里)。README.md:84-92 说明了用途(论文 Figure 6 复现)与成品图 results/swin_res.jpg。

**DeiT 外围五件**:`config/deit_stitching.json` 22 键——锚三档 第3行、`batch_size: 128` 第4行、`data_path` 第5行 占位、`lr: 5e-5` 第10行(params 默认 5e-4 的 1/10)、`epochs: 50` 第13行、`fulltune/ls_init/nearest_stitching` 全 true 第14-16行、`stitch_init_bs: 100` 第19行、`distillation_type: hard` 第20行、teacher regnety_160 第21行;README.md:85-90 把六个缝合超参逐条注释,README.md:92 称此文件为 default setting。**scripts/eval.sh(4 行)**:`--nproc_per_node=1 --use_env --dist-eval --eval`(scripts/eval.sh:1-4)——单卡 launcher 正是绕开 engine.py:143 单卡 `model.module` 崩溃的正解(explain-02 §6);**scripts/train.sh 是 0 字节空文件**(ls 实证 0 B)。**run_with_submitit.py**:Slurm 多节点适配器残骸——第9行 `import main as classification`,但 第14行 `classification_parser = classification.get_args_parser()` 引用的 `get_args_parser` 定义在 params.py、main.py 里既未定义也未导入(grep 全目录仅此一处调用)→ **第14行 即 AttributeError**,比 第54行 `classification.main(self.args)` 的签名不匹配(main() 无参 vs 传参)更早断裂;且 `import main` 本身会触发 params.py:165 的模块级 parse_args,submitit 进程的 argv 根本不是合法参数。**hubconf.py(3 行)**:`from models import *` 第1行 + `dependencies = ["torch", "torchvision", "timm"]` 第3行——torch.hub 入口,暴露 explain-01 的三个 DeiT 工厂。**tox.ini(3 行)**:flake8 配置,`max-line-length = 120`(tox.ini:2)、`ignore = F401,E402,F403,W503,W504`(tox.ini:3——为 barrel 的 `import *` 与模块级副作用放行)。

**deit 版 visualize_stitches.py(52 行)**:与 swin 版同构但不排序:读文件 第20行、三列 第25-27行、`sns.scatterplot(flops, acc1, size=params, ...)` 第30行(同样位置参数旧 API;`my_border_color` 在 第12行 已定义,不是未定义名)、锚点星标 第34-35行、labels 硬编码 `['DeiT-Ti', 'DeiT-S', 'DeiT-B']` 第37行。

## 3 外部连接

data/ 的上游是 microsoft/Swin-Transformer 官方仓的 data 目录(build.py:1-6 署名;cached_image_folder/zipreader/samplers 三件是官方 accelerators 方案);pip timm 被 monkey-patch(build.py:37-39)。消费方:`stitching_swin/main.py:102` `build_loader(config)` 与 第125行 `build_loader(config, init_stitch=True)`。YAML 消费方:main.py:44 `get_config(args.cfg)`;权重文件消费方:main.py:119-122 `torch.load(config.MODEL.WEIGHTS[i])`。DeiT 侧:JSON 消费方 params.py:167;visualize 消费方=evaluate_snnet 的输出文件(engine.py:140-144 追加写的 stitches_res.txt);hubconf 消费方=torch.hub.load(仓外)。README 各自给出 wget 三连(deit README.md:22-24 从 fbaipublicfiles、swin README.md:24-26 从 SwinTransformer storage)。

## 4 数据流

**主训练装载流**(swin):YAML `DATA_PATH/BATCH_SIZE/NUM_WORKERS` → build_dataset(第125行,按 DATASET/ZIP_MODE 分流)→ DistributedSampler → DataLoader → main.py:102 返回五件套;mixup_fn 在 build.py:90-93 由 AUG 组参数构造。

**初始化装载流**(SN-Net 独有):main.py:125 `build_loader(config, init_stitch=True)` → data/__init__.py:8-9 → build_loader_init_stitch:同一份 train dataset、batch_size 硬编码 100(build.py:116)→ main.py:89-99 `initialize_model_stitching_layer` 取一个 batch 解 ps_inv → loader 丢弃。**与评测共用的 val dataset 也被建了一遍**(build.py:102)但 init_stitch 路径不用它——纯冗余构造。

**评测结果流**:evaluate_snnet(explain-05)逐行追加 JSONL → visualize_stitches.py 读入(cfg_id 去重索引)→ 按 flops 升序散点 → 锚点(前三行)星标叠加 → 保存/展示。整条链的隐含契约:**输出文件前三行必须是三个锚的裸模型评测**(deit/swin 两版 visualize 都用 `[:3]` 取锚,swin 版 第32-33行、deit 版 第31-32行)——如果手工删过行,锚点星标会标错位置。

## 5 设计决策

- **init loader 硬编码 batch_size=100 而不复用主 loader**:主 loader batch=128 且被 DistributedSampler 包过,init 只需要一个"够大"的 batch 解最小二乘;单写一个轻量 loader 还能 drop_last、免 mixup(结构上就不经过 build_loader 的 mixup 段)。代价是 swin 线想调 init batch 必须改源码,而 deit 线有 `--stitch_init_bs` 参数(params.py:157)——四线里参数化程度最差的一条。
- **monkey-patch `_pil_interp`**(build.py:37-39):torchvision≥0.9 移除字符串插值后 timm 旧版内部调 `_pil_interp('bicubic')` 会挂;patch 掉比升级 timm 便宜——典型的「钉住旧 timm 0.6.12 + 补丁适配新 torchvision」组合。
- **YAML 只放三组值**(模型身份/双 lr scale/数据路径):缝合结构参数(缝哪些 stage、kernel/stride)全在代码里(models/snnet.py:151-155)——与 deit 线 JSON 放六个缝合开关(params.py:155-163)形成对照;swin 线的 YAML 负责-paper 复现所需的最小集合。
- **scripts 用 1 卡、README 用 8 卡**:脚本显然只是「最快跑通冒烟」,真复现走 README 命令(deit README.md:34-38、swin README.md:36-38)——读脚本学结构、读 README 学超参,别混。
- **run_with_submitit/hubconf/tox.ini 三件上游遗留物**:submitit 断裂(§2)、hubconf 仅对 deit 线有意义(只有它有 @register_model 工厂,explain-01 §3)、tox.ini 为 barrel 与模块级副作用放行 lint——三件都属「从 DeiT 官方仓拷贝时顺手带上的」,不是 SN-Net 的活代码。

## 6 新人提示

- **换数据集路径只改两处**:YAML `DATA_PATH`(stitch_swin_ti_s_b.yaml:16)或 deit JSON `data_path`(第5行);README.md:41(swin)/README.md:41(deit)都提醒了。
- **跑 visualize 前**把 `results/stitches_res.txt` 放到 CWD(deit/swin 两版都读相对路径,visualize_stitches.py:20/22);swin 版还要注意 seaborn 版本(§2)与 anchor_names 硬编码(第47行)。
- **train.sh(deit)是空文件**,别以为是权限问题——0 字节实证;swin train.sh 只有 1 卡冒烟命令。
- **run_with_submitit.py 修不好就删**:它需要的 `get_args_parser` 接口在本仓已被 params.py 模块级 argparse 取代(run_with_submitit.py:14 vs params.py:165),复活它要同时重构 params 的副作用设计,不值得。
- **swin 线换锚三步**:models/build.py 第118-176行 加锚构造 → YAML 改 WEIGHTS/NAME → visualize_stitches.py 第47行 改 anchor_names;漏第三步图会画错锚标签。
- 评测结果对照:deit 官方数字 id24=2.76G/75.63%、id56=10.05G/81.25%(README.md:69-77);swin id13=7.38G/82.93%、id28=12.94G/84.13%(README.md:70-78)——自跑结果与这些数字差 1-2 个点先查 data_path 与 epoch 数。
- swin README.md:58 说结果在 `outputs/[name]/default/`,实际由 config.py:344 拼出 `output/[name]/default/`(少个 s);deit README.md:58 说 `outputs/` 与 logger.py:15 一致——同一段落两个线,一个对一个错,查路径时以代码为准。
