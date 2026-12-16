# 01 ASL 前段：关键帧抽取与三路关键点提取

## 角色定位

ASL Developer Community 管线的"原料车间"：把 S3 上的手语视频变成可标注的关键帧图片，再从帧里提取三类 MediaPipe 关键点。它决定了下游标注平台看到的每一帧、每一个点——前段的质量上限就是整条 SIGNS 数据管线的上限。五阶段中它独占两段：key_frame_extractor 是流水线第一站，hand/pose/face 三个 landmark extractor 是第二、三站与可选支线。README.md:66-82 的四主阶段图把它们画成"Key Frame Extraction → Hand Landmark Extraction → Pose Extraction"，face 在 README.md:81-82 被明确标注为 separate module。

## 内部结构（带行号）

**key_frame_extractor/extractor.py（748 行）** 是唯一以 `InputType.FOLDER` 直吃 S3 目录的组件——构造函数硬校验（extractor.py:68-69），列出输入前缀下的视频文件按扩展名过滤（extractor.py:639-641，默认 webm/mp4/mov/avi 见 models.py:97-100）。单视频处理 `process_video`（extractor.py:411）：下载到临时目录（extractor.py:454-456）→ `extract_keyframes_from_video`（extractor.py:142）逐帧 Farneback 稠密光流（extractor.py:203）得运动分序列 → `find_peaks(prominence=...)` 定活跃区边界并加 buffer（extractor.py:281、292-293）→ 对 `-motion_scores` 找低谷即稳定姿态（extractor.py:224），按活跃/非活跃分桶（extractor.py:227-233）→ `_refine_keyframes_with_sharpness` 在每个低谷的窗口内用 Laplacian 方差挑最清晰帧（extractor.py:306-342，方差计算 128）。帧号 6 位零填充命名上传（extractor.py:512），逐帧生成 ManifestItem（extractor.py:531-536），批末聚合成 manifest.jsonl（extractor.py:707-714）与 job_metadata.json（extractor.py:735-746）。批并行用 ProcessPoolExecutor（extractor.py:669），为此实现了 `__getstate__/__setstate__` 把不可 pickle 的 S3Client 从进程状态剥离、每进程重建（extractor.py:96-107）。配置 `KeyFrameExtractorConfig` 继承 BaseSettings，env 前缀 KEYFRAME_（key_frame_extractor/models.py:57-64），`trough_window_size` 必须奇数（models.py:102-107）。

**三路提取器同构**：HandLandmarkExtractor（343 行）与 PoseExtractor（332 行）均为 MANIFEST-only（hand_landmark_extractor/extractor.py:52-53、pose_extractor/extractor.py:52），各自初始化 MediaPipe Solutions（hand extractor.py:71-75 双手 max_num_hands=2、pose extractor.py:71 model_complexity 默认 2 见 pose_extractor/models.py:54），`process_frame` 从 manifest 条目解析 S3 URI 下载帧图（hand extractor.py:174-187），推理后坐标换算——hand/pose 是像素 int（hand_landmark_extractor/models.py:30-31、pose_extractor/models.py:30-35），label 用 `HandLandmark(i).name`/`PoseLandmark(i).name` 枚举名（hand extractor.py:119、pose extractor.py:119）。越界点过滤是可开关的通用防御（hand extractor.py:132-146，pose extractor.py:133-146，配置项 hand models.py:53）。批处理 ThreadPoolExecutor 并发 process_frame（hand extractor.py:282）。FaceLandmarkExtractor（476 行）是变体：model 自动下载到 `~/.mediapipe/models/face_landmarker.task`（face_landmark_extractor/extractor.py:96-110），FaceLandmarkerOptions 开 blendshapes 与变换矩阵两条可选输出线（extractor.py:83-92），坐标却是归一化 float（face_landmark_extractor/models.py:30-35，landmark_id 0-467）；blendshape 序列化在 extractor.py:272-284、矩阵在 289-293。

## 外部连接

- 上游：AWS S3（经 utils/s3_client.py:36 的 S3Client）；视频旋转元数据由 utils/video_utils.py 的 get_video_rotation 处理（extractor.py:169-181），图像旋转用 utils/image_processing.py 的 rotate_image。
- 下游：关键帧 manifest.jsonl 喂给 hand/pose 提取器与双 SA 转换器（见 02 篇）；测试镜像在 tests/preprocessing/（key_frame_extractor/test_extractor.py、test_out_of_bound_removal.py 专项用多 fixture 验证过滤）。
- 生态：MediaPipe Hands/Pose/FaceLandmarker 三套官方方案； notebooks/asl_data_pipeline.ipynb 是 README.md:415 提到的全流程示例。

## 数据流

S3 视频(FOLDER) → 运动分序列 → 活跃区+低谷 → 清晰度择优 → 000123.jpg 逐帧上传+ManifestItem → manifest.jsonl(MANIFEST) → 三路提取器各自读 manifest 下载帧 → landmarks JSON+annotated 图+metadata JSON 三类产物上传 → 新 manifest.jsonl 交给后段。关键设计：每一站的输出 manifest 就是下一站的输入 URI（scripts/asl_data_pipeline.py:72-86 的 input_uri 指向上一站 output_uri 下的 manifest.jsonl）。

## 设计决策

1. **光流+低谷而非均匀抽帧**：手语的运动语义集中在转换区间与停顿点，低谷=稳定手形，天然是标注友好帧；活跃区/非活跃区分桶让标注员能区分"手势中"与"中性"状态（extractor.py:227-233 的 is_active_region 标记一路写进 KeyFrame 模型 models.py:137）。
2. **ProcessPool vs ThreadPool 的分裂**：Stage 1 用多进程（光流是 CPU 密集 numpy/cv2），Stage 2/3 用多线程（MediaPipe 推理释放 GIL）——两套并发模型按负载性质选择，不是风格漂移。
3. **face 不进主管线**：478 点+52 blendshapes 数据量远超 hand/pose，且 SIGNS 手势识别以手部为主（SIGNS overview (SIGNS External).md:23-24 的架构描述只有 Holistic+模板匹配），face 作为独立模块保留扩展性。
4. **坐标约定不统一是隐患**：hand/pose 像素 int、face 归一化 float，下游转换器 int() 强转（hand_sa_converter/converter.py:110-111）对 face JSON 不适用——好在没有 face 转换器。

## 新人提示

先读 scripts/asl_data_pipeline.py:50-70 看 Step 1 如何构造 S3Config（注意全是占位示例值，直接跑必失败）；调试用 max_videos 限制规模（models.py:78-82）+ enable_charts=True 看运动分析图（extractor.py:344-409 的 matplotlib 图是理解参数效果的最佳入口）；force_write=False 时输出目录非空会整批拒绝（extractor.py:623-632），这是防覆盖设计不是 bug；改抽取参数前先跑 tests/preprocessing/key_frame_extractor/test_extractor.py 的 mock 用例确认产物结构未破坏。
