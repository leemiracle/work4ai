# 05 · fastai/vision/：视觉应用全线

## 角色定位
vision 是 fastai 最大应用层（9 个直接文件 + models/5 个，图谱 L03/L08 两层），也是"渐进式披露"理念的展窗：ImageDataLoaders.from_name_func 一行起训，augment.py 的 1255 行又容纳了全部可调细节。它回答的问题是：通用数据管线如何特化成图像专用而不失通用性。

## 内部结构
- **core.py**（310 行）：PILImage/PILImageBW/PILMask 的 numpy 数组包装 + `ImageBlock`（open_image→TensorImage 的 TransformBlock）；PILBase 点名 pillow 后端；
- **data.py**：`ImageDataLoaders`（L110）五个工厂 `from_folder`（L114）/`from_name_func`（L140）/from_name_re/from_df/from_path_re——文件夹结构/正则/CSV 列三种数据组织方式各给一个入口；
- **augment.py**（1255 行，全库最大）：`RandTransform`（L26）在基类 level 上做随机强度采样；空间族（flip/rotate/zoom/warp→affine_coord）、光照族（brightness/contrast）、crop 族（RandomResizedCrop）；`aug_transforms`（L1225）是把上面打包成推荐配置的总入口（max_rotate/max_lighting 等参数直通）；Resize 基类有 Squish/Pad/Pixel 三个策略子类；
- **learner.py**：`create_vision_model`（L166）按 `cut`/`n_in`/`pretrained` 从 torchvision 或 timm 骨干切头；`vision_learner`（L220）组合 norm 与 loss 默认（归一化统计内建）；`cnn_learner`（L302）是旧名向后兼容别名；`create_cnn_model`（L296）同理；
- **models/**：`XResNet`（`xresnet.py:28`，xresnet18-152 与 _deep/_deeper 变体 L70-75，"Bag of Tricks" 论文的 ResNet 改版：ResNeXt block+blur pool）；`DynamicUnet`（`unet.py:57`）按任意 backbone 通道自构 decoder（pixel shuffle 上采样+可选 blur）；
- **gan.py**：GANLearner/GANModule（生成判别交替切换）；utils.py 画检测框；widgets 图片分类 UI（课程教学用）。

## 外部连接
- 底座三件套（data/core+block+transforms）+ torch_core 的 TensorImage 类型；增强直接注册为 TensorImage 的坐标方法；
- optimizer 的 split_model 按 backbone/hook 位置切参数组，配合 vision_learner 默认 `lr_mult` 让骨干学习率低一个量级（迁移学习标配）；
- medical/imaging.py 的 PILDicom 继承 PILBase——医学影像搭同一管线；timm 骨干经 `vision_learner(..., arch='resnet26d')` 字符串直通第三方；
- interpret.py 的 plot_top_losses 输出的就是本层 TensorImage。

## 数据流
path 列表 → from_folder 工厂 → ImageBlock open+Resize（item 级）→ ToTensor→Cuda（批级，tensor 化后）→ aug_transforms 的 RandTransform 批级随机增强（affine_coord 矩阵合并后一次 grid_sample，性能关键）→ IntToFloatTensor+Normalize → resnet34 骨干（cut 掉 fc）→ AdaptiveConcatPool+LinBnHead（learner.py 内建头）→ CrossEntropyLossFlat → 指标聚合。decode 反向可还原人类可读图。

## 设计决策
1. **增强在 GPU 批级做**：与 torchvision 的 item 级 CPU 增强相反，吞吐量级差异是 fastai 课程实操速度的来源；代价是随机数与设备绑定、复现要注意 seed；
2. **affine 变换合并**：rotate/zoom/warp 先合成一个仿射矩阵再一次插值，多次重采样误差与耗时双降；
3. **工厂方法按数据组织方式命名**：from_folder/from_name_func 不是选项开关而是语义入口，降低新手查文档负担；
4. **DynamicUnet 不写死结构**：encoder 任意换，decoder 按通道图自动构——模型组合性压过配置便利性；
5. cnn_learner→vision_learner 改名保留旧名，示范了 API 演进的兼容姿势。

## 新人提示
- 迁移学习先把 `learn.freeze()` 理解为"只训 head"，`learn.unfreeze()` 后 fit_one_cycle 挂 discriminate lr 是标准节奏；
- Resize 三策略（裁/压/垫）选错会让精度差好几个点，Squish 通常是坏选择；
- 自定义增强实现 RandTransform 的 encodes 时注意输入已是 TensorImage（GPU），别再走 PIL；
- XResNet 权重不在 torchvision 生态里，pretrained=True 会走 fastai 自家 AZure/HTTP 下载（external.py 管）；
- 正本对照 `nbs/21_vision.learner.ipynb`/`09_vision.augment.ipynb`，教程侧 `23_tutorial.vision.ipynb`/`24_tutorial.siamese.ipynb`。
