# explain 03：Global/data/online_dataset_for_old_photos.py —— 域 A 制造车间

## 角色定位
485 行的"数据做旧工厂"。老照片修复缺配对数据（破损版↔干净版），本文件的答案是：拿 VOC 干净图**在线合成**退化版本——域 A 的全部来源。没有它，三域翻译的第一条腿就不存在。

## 内部结构
退化原子操作族：
- `:46` `synthesize_salt_pepper(image, amount, salt_vs_pepper)`：椒盐颗粒。
- `:67` `synthesize_gaussian` / `:81` `synthesize_speckle`：加性高斯（胶片颗粒）与乘性散斑（潮湿霉斑）。
- `:96` `synthesize_low_resolution`：随机下采样再上采样（NEAREST/BILINEAR 二选一）制造失焦。
- `:113` `convertToJpeg(im, quality)`：BytesIO 里存成 JPEG 再读回——压缩伪影的物理仿真。
- `:119` `blur_image_v2`：核尺寸 (3,3)/(5,5)/(7,7) + std 1-5 的 cv2 高斯模糊。
- `:132` `online_add_degradation_v2`：**总编排**——`np.random.permutation(4)` 打乱四类退化顺序，每类 70% 概率命中（噪声分支内部再三选一：高斯/散斑/椒盐）。
- `:156` `irregular_hole_synthesize(img, mask)`：从孔洞 mask 素材库贴白色破洞 `img*(1-mask)+mask*255`，模拟物理缺损。

三个数据集类：
- `:175` `UnPairOldPhotos_SR`（非配对，两域 VAE 训练）：`initialize`（`:176-210`）按 `'domainA' in opt.name` 分流——域 A 载三库（`Real_L_old.bigfile` 灰度真实老照片/`Real_RGB_old.bigfile` 彩色真实老照片/`VOC_RGB_JPEGImages.bigfile` 干净图，`:182-187`），并过滤短边 <256 的 VOC 图（`:193-200`）；`__getitem__`（`:213` 起）域 A 按 `P∈[0,2)` 均匀采样——一半真实老照片（L/RGB 各半）、一半 VOC+`online_add_degradation_v2` 在线退化。
- `:285` `PairOldPhotos`：同一张 VOC 图分别走退化管线与干净管线，产出（破损, 干净）配对喂 mapping 训练。
- `:381` `PairOldPhotos_with_hole`：在退化基础上叠 `:156` 不规则孔洞并返回 mask，对应 `--with_scratch` 线的 mapping 训练（mask 侧与非局部块衔接）。

## 外部连接
`custom_dataset_data_loader.py` 按 `opt.training_dataset` 选项实例化三者；`Global/test.py` 也 import 了 `irregular_hole_synthesize` 在推理侧造破洞输入；mask 素材库是外部图片目录；bigfile 容器由 `Create_Bigfile.py` 打包、`Load_Bigfile.py:BigFileMemoryLoader` 全量驻内存读取。

## 数据流
VOC bigfile 条目 →（UnPair 路径）在线退化 → 域 A 张量；或同一张图双份（干净+退化）→ 配对元组 → DataLoader → 训练循环。

## 设计决策
- **在线而非离线**：退化组合空间巨大（顺序×概率×参数），离线穷举存盘不现实；每个 epoch 每个样本都是新退化，等价无限数据增强。
- 退化顺序也随机（permutation）：真实退化没有因果顺序，避免模型学到伪顺序先验。
- 0.7 命中率：保证一定多样性又不至于每张图都烂到底。
- 域 A 混入 50% **真实**老照片（非纯合成）：让 VAE 见到真实退化的长尾形态（真霉斑/真划痕），弥合合成-真实的域沟——这是很多纯合成退化方案缺的一手。

## 新人提示
- 调退化强度改三处：`:134-151` 的概率阈值、各原子函数的参数区间（如椒盐 `amount∈[0,0.01]`、JPEG `quality∈[40,100]`）、`task_id` 的分支集合。
- `PairOldPhotos` 的"干净版"其实也过了 resize 等轻微变换（走 `base_dataset.get_transform`），不是原始像素——对齐语义时注意。
- 域 B 真实老照片 bigfile 全量驻内存（PIL 对象），训练前确认内存余量；VOC 过滤阈值 256 与 `load_size` 联动，改分辨率档记得同步。
- `initialize` 里 `self.pid = os.getpid()`（`:211`，三个数据集类各一份）与 worker 多进程种子相关，改数据管道时留意可复现性。
