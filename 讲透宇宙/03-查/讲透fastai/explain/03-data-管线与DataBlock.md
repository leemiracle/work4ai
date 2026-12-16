# 03 · fastai/data/{core,load,block,transforms}.py：数据管线与 DataBlock

## 角色定位
数据管线是 fastai 第二支柱。`data/core.py`（534 行）定义运行时三件套 Datasets/TfmdDL/DataLoaders；`data/block.py`（约 300 行）是声明式装配 DSL——用户 90% 的时间只写 DataBlock；`data/load.py` 是多进程 DataLoader 引擎；`data/transforms.py`（384 行）提供基础变换与切分器。

## 内部结构
- **TfmdDL**（`data/core.py:65`）：继承 fastcore DataLoader（引擎在 `data/load.py:88`，`_noop_methods` 列表 L89 声明可重写钩子）。两条变换流水线 `after_item`（逐条，PIL 时代）与 `after_batch`（整批，GPU 时代）是核心抽象——`load.py:134` 的 `yield self.after_batch(b)` 是每批数据的最后一站；`load.py:82` 的报错会在 batch 内形状不齐时提示"往 after_item 加个 Resize"（著名的新手友好报错）；
- **FilteredBase/Datasets**（L296/L440）：Datasets 持有 n 个 TfmdLists（L341），`decode`/`decode_batch`（L120/L124）支持反向解码回可读对象；
- **DataLoaders**（L197）：train/valid 两个 TfmdDL 的薄壳，GetAttr 委托 train_dl；
- **DataBlock**（`block.py:79`）：`get_items/splitter/get_y/get_x` 四件套默认 None（L81），`_methods`（L83）约束管道必经步骤；L107-115 的 n_inp 校验会在 get_x/get_y 数量与输入数不匹配时抛带教学文案的 ValueError；`dataloaders()` 把 Datasets 包成 DataLoaders；
- **transforms.py**：ColReader/ColSplitter（pandas 列引用）、IndexSplitter/GrandparentSplitter（文件路径分集）、ToTensor/IntToFloatTensor（批级类型搬运）、range_of 等工具。

## 外部连接
- 上游依赖 fastcore 的 Transform/Pipeline（变换协议本体在 fastcore，fastai 只做数据集侧组织）与 torch_core 的类型系统；
- 下游：vision 的 ImageDataLoaders、text 的 TextBlock、tabular 的 TabularPandas 全部以本层为底座；Learner 持有 DataLoaders 并在 fit 中逐批拉取；
- external.py 的 untar_data/URLs 提供数据下载，404 时有 checksums 防呆。

## 数据流
用户声明 `DataBlock(blocks=(ImageBlock, CategoryBlock), get_items=get_image_files, splitter=RandomSplitter(), get_y=parent_label)` → `.dataloaders(path, bs=64)` 内部：get_items 拉路径列表 → splitter 产出 train/valid 索引 → Datasets 对每条数据依次跑 item 级 encodes（open_image→Resize）→ DataLoader 进程池分批 → batch 级 encodes（ToTensor→Cuda→IntToFloat）。show_batch 沿 decodes 反向走一遍给人看。

## 设计决策
1. **item/batch 两级流水线**：慢变换（磁盘 IO、PIL 解码）放 item 级且多进程，快变换（归一化、GPU 增强）放 batch 级——这是 fastai 性能的骨架，也是与 torchvision DataLoader 最大的结构差异；
2. **声明式 DataBlock 而非命令式 Dataset 子类**：五十行继承变五行声明，教程 `50_tutorial.datablock.ipynb` 演示了跨任务的组合复用；
3. **错误信息即教学**：形状不齐、n_inp 不匹配都抛"告诉你下一步该加什么"的异常，而非裸 traceback——课程化设计渗透到运行时；
4. **校验集中在 block.py 前置**：装配期报错优于训练期崩溃。

## 新人提示
- 看到 `DataLoader: TypeError on decode` 类问题，先检查 after_item 里是否漏了统一尺寸；
- 自定义数据集三步走：写 Transform 子类（encodes 按类型分派）→ 组 DataBlock → dataloaders；直接子类化 Datasets 是少数派路径；
- bs/num_workers/device 全在 TfmdDL 构造参数里，`dls.to('cuda')` 是整体迁移；
- 排查多进程死锁看 `load.py` 的 after_iter/cleanup 钩子顺序，`nbs/02_data.load.ipynb` 有官方渲染的讲解。
