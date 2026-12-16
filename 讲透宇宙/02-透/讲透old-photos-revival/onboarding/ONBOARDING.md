# ONBOARDING：Bringing-Old-Photos-Back-to-Life（老照片修复）新人导览

> 图谱：237 节点 / 489 边 / 12 层 / 16 步 tour @ commit 33875ecc · fingerprints 73 文件基线
> 本文所有锚点（`文件:行号`）均从源码逐一核实。

## 1. 项目一句话定位

微软亚洲研究院 CVPR 2020 论文《Bringing Old Photos Back to Life》官方实现：把一张破损老照片（划痕/褪色/噪点/模糊）修复如新。它不是一个单体模型，而是**三条独立子线拼成的四阶段管线**——全图修复（三域翻译 VAE）、划痕检测（UNet）、人脸检测对齐贴回（dlib 几何）、人脸增强（SPADE/GPPFM）——由 `run.py` 用 subprocess 串起来。修图效果三上三下于目录之间，GPU 与 dlib 是硬依赖。

## 2. 总体架构：三条子线 + 三个复制式入口

```
run.py (总控) ──┬─ Stage1 Global/test.py 全图修复（可先 Global/detection.py 出划痕 mask）
                ├─ Stage2 Face_Detection/detect_all_dlib(_HR).py  人脸检测对齐
                ├─ Stage3 Face_Enhancement/test_face.py            人脸增强
                └─ Stage4 Face_Detection/align_warp_back_multiple_dlib(_HR).py 贴回
```

- 阶段间**以目录传递中间产物**（`input/lq`、`old/texture`、`old/hq` 等），没有进程内接口。
- 入口有三个：`run.py:45-197`（命令行四阶段）、`GUI.py:11` 的 `modify()`（PySimpleGUI 界面内**逐字复刻**同样四条命令，`GUI.py:64-164`）、`predict.py:51` 的 `Predictor.predict()`（cog/Replicate 在线 Demo 适配器，`predict.py:95-96` 拼 `--HR` 后缀、`predict.py:137/186` 直接调 HR 版脚本）。**三份复制式实现零共享抽象——改管线必须同步三处**，这是本仓第一维护陷阱。

## 3. 目录地图（对照图谱 12 层）

| 目录 | 内容 | 图谱层 |
|---|---|---|
| `Global/` | 全图修复+划痕检测：models（VAE×2+mapping 三变体）、data（在线退化合成）、options、train_domain_A/B、train_mapping、test.py | L05-L09 |
| `Face_Detection/` | 4 个独立脚本：检测对齐与贴回（标准 256 / HR 512 双档） | L10 |
| `Face_Enhancement/` | SPADE 风格人脸增强：models/networks、data、options、util、test_face.py | L11-L12 |
| 根目录 | 三入口 + README + requirements×2 + Dockerfile/ansible/k8s/cog 部署件 | L01-L04 |

## 4. 核心数据流：一张照片的旅程

1. **（可选）划痕检测** `Global/detection.py:148`：灰度化→宽高对齐 16 的倍数→短边缩 256→UNet 前向 sigmoid→`detection.py:154` 概率 ≥0.4 二值化出 mask。
2. **全图修复** `Global/test.py:59` `parameter_set` 三档预设：`Quality_restore`（`:74`）、`Scratch_and_Quality_restore`（`:78`，带 mask 非局部 mapping）、HR 档（`:88`，`Patch_Attention_4` 大图 patch 推理）。修复本质是三域翻译：域 A（合成退化图）VAE 编码 → mapping 潜空间搬运 → 域 B（干净域）VAE 解码。
3. **人脸检测对齐** `Face_Detection/detect_all_dlib.py:83`：dlib 68 点 landmark 与标准脸模板（`detect_all_dlib.py:37`）做相似变换最小二乘，`:176` warp 成 256×256 对齐脸；HR 版仅 `detect_all_dlib_HR.py:83/176` 两处 256→512。
4. **人脸增强** `Face_Enhancement/test_face.py:36`：`model(data_i, mode="inference")` 前向，GPPFM 生成器（`SPADEGenerator`）吃"逐部位语义 label"。
5. **贴回** `Face_Detection/align_warp_back_multiple_dlib.py`：主循环（`:367-431`）对每张脸先 `match_histograms`（`:62`）直方图匹配消色差，逆 warp 回原坐标（order=3 双三次），`:428` 统一用 `blur_blending_cv2`（`:217`，高斯羽化 mask 线性混合）贴回。**勘误：`seamless_clone`（`:270`）、`Poisson_blending`（`:239`）、`blur_blending`（`:198`）三个"融合策略"函数在两个贴回脚本中全部零调用，是死代码**——生产路径只有 cv2 羽化一条。

## 5. 三条子线深潜

**Global（论文核心）**：训练三阶段对三脚本——`train_domain_A.py`（合成退化域，走 DA 版模型加特征判别）、`train_domain_B.py`（真实老照片域，两脚本逐行近同构仅约 5 处差异）、`train_mapping.py`（载入两域 VAE 权重只训映射）。总装在 `Global/models/mapping_model.py:60` `Pix2PixHDModel_Mapping`：`:88/97` 建两个 `GlobalGenerator_DCDCv2`（`Global/models/networks.py:82`），`:137-138` `load_pretrainA/B` 载入冻结权重，`:139-142` `requires_grad=False` 只训 mapping。mapping 三变体在 `mapping_model.py:109-123` 分支：`Mapping_Model_with_mask_2`（HR）/`Mapping_Model_with_mask`（非局部块吃划痕 mask，`networks.py:401`）/`Mapping_Model`（`mapping_model.py:18` 纯卷积）。域 A 的"老照片"靠在线合成：`online_dataset_for_old_photos.py:132` `online_add_degradation_v2` 随机组合作废（椒盐 `:46`/高斯/散斑/低分辨率/模糊 `:119`/JPEG），`:156` 贴不规则孔洞；三个数据集类 `UnPairOldPhotos_SR:175 / PairOldPhotos:285 / PairOldPhotos_with_hole:381`。

**Face_Detection（几何修复）**：纯传统 CV，无神经网络（dlib 权重是预训练件）。对齐以 5 点标准脸模板（`detect_all_dlib.py:37`）+相似变换最小二乘；贴回=直方图匹配+cv2 羽化混合（生产路径唯一，详见 §4 勘误）。

**Face_Enhancement（SPADE/GPPFM）**：`normalization.py:49` `SPADE` 是核心——语义图经 MLP 出 gamma/beta（`:78-79`），`normalized*(1+gamma)+beta`（`:98`）逐像素调制特征统计；`generator.py:47-75` `injection_layer` 控制哪些残差块注入 parsing map（并非每层都吃语义）；`architecture.py` 提三个 ResnetBlock 变体与 VGG19。模型总装 `pix2pix_model.py` 损失为 GAN+GAN_Feat+VGG（`:139-153`）。**勘误：工人摘要的"KKT 约束损失"实为 KLD（KL 散度）损失**（`pix2pix_model.py:30`、`:182`），且 KLDLoss 类定义不在仓内（见 §6 断链清单）。

## 6. 构建期供给：仓库不完整的真相（新人必读）

本仓**不是自足的**，四类东西靠构建期补齐（`Dockerfile` 全实证）：

1. **sync_batchnorm**：`Dockerfile:6-10`（Face_Enhancement/models/networks/）与 `:12-16`（Global/detection_models/）两处 `git clone vacancy/Synchronized-BatchNorm-PyTorch` 后拷入 `sync_batchnorm` 目录——仓内 0 字节，源码里 `from sync_batchnorm import ...` 在裸仓库上直接 ImportError。
2. **dlib 68 点模型**：`Dockerfile:18-21` wget `shape_predictor_68_face_landmarks.dat` 到 Face_Detection/。
3. **两线 checkpoints**：`Dockerfile:23-31` 从 `facevc.blob.core.windows.net` 下载两份 checkpoints.zip 解压——推理权重的唯一来源。
4. **SPADE 上游**：`Dockerfile` 末尾 `git clone NVlabs/SPADE` 装其 requirements（人脸线上游依赖）。

裸机路径用 `ansible.yaml`（apt→clone 本仓→venv→同套下载）或 `download-weights` 脚本。**断链清单（裸仓库直接跑会撞）**：`Global/models/models.py:16/34` `from .ui_model import UIModel` 指向不存在的 ui_model.py（`opt.model` 默认 `pix2pixHD`（`Global/options/base_options.py:33`）所以主线不踩，改参数即 ImportError）；`Face_Enhancement/models/networks/__init__.py` `define_D` 依赖的 discriminator.py 不在仓内（仅训练路径可达）；`pix2pix_model.py:30` 的 `networks.KLDLoss()` 类定义不在仓内（use_vae=True 时 AttributeError）——训练路径在本仓不完整，推理路径完整。

## 7. 关键设计决策与陷阱

- **复制式实现**：三入口、HR 档（两对脚本逐行近同仅 256→512）、train_domain_A/B 近同构——研究代码典型风格：宁可复制不可抽象。读一份即懂全份，改一处要 grep 三处。
- **在线退化合成**是方法论核心：老照片配对数据不可得，就用 VOC 干净图在线"做旧"，这套退化族是域 A 数据集的全部来源，也解释了域 B（真实老照片 bigfile）为何要单独 VAE。
- **潜空间映射而非像素翻译**：mapping 在冻结 VAE 的潜空间搬运，训练只动 mapping 网络——省算力且保住两域 VAE 的语义结构。
- **贴回只用羽化**（`blur_blending_cv2` 高斯羽化 mask 线性混合）+ 直方图匹配：模型管"修"，几何管"放"；仓里保留的泊松/seamlessClone 是零调用遗产。
- **勘误：仓内没有 Colorization 管线**。README:249 只是把上色指到外部工作 zhangmozhe/video-colorization；两线 util 里的 `Colorize` 只是标签可视化调色板类。
- requirements 多数不锁版本，实际可跑组合由 Dockerfile/cog.yaml 的 torch 1.8/Python 3.8 钉死。

## 8. 新人上手路径

1. 读 `README.md`（259 行）→ 跑通 `python run.py --input_folder ... --output_folder ... --GPU 0`（先跑 `download-weights` 或直接 Docker）。
2. 跟图谱 tour T01→T04 走一遍 run.py 四阶段，在三个中间目录里看每阶段产物。
3. 想懂模型：T07（退化合成）→ T08（VAE 构件）→ T09（mapping 总装）是论文主线；T12-T13 是传统 CV 贴回；T15 是 SPADE 构件。
4. 想改代码：先读 §6 断链清单与 §7 复制式陷阱，任何"删一改一"前先 `grep -rn` 确认兄弟副本。
5. 想部署：`Dockerfile` 是唯一完整事实源；k8s 清单挂载 `/srv/in`/`/srv/out`，cog.yaml 走 Replicate。
