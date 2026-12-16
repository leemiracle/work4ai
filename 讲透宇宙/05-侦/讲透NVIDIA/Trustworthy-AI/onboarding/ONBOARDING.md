# NVIDIA Trustworthy-AI 上手指南（ONBOARDING）

> 仓根 NVIDIA/Trustworthy-AI @ e05c45d1 · 图谱 3957 节点/14 层 · 锚均源码核实（2026-11-18）

## 1. 仓库定位：AI 信任三件套

治理文档+数据管线+偏见评测三线合一（README.md:11）：①透明度卡模板体系；②ASL 手语数据管线；③Bias/BBQ 音频偏见评测。共同动机：把"可信 AI"落成可填、可测、可自动化的工件。

- 治理面：Model Card Overview Template（260 行）上承 Google Model Card（arXiv:1810.03993）；根目录 Agent Card.md:170、Data Card.md:154、System Card.md:98、Blueprint Card.md:53、Container Card.md:56、Skill Card.md:59、Helm Chart.md:30 七类部署物卡（数字为行数）。
- 数据面：NVIDIA×AWS×SuperAnnotate 合作（get-onboarded-with-superannotate.md:3-5），为 SIGNS 手语产品生产标注。
- 评测面：Bias/BBQ 把文本 BBQ 扩到音频，主体 bbq_eval/openai/generate_responses_optimized.py。许可分治 README.md:46-60。

## 2. ASL 五阶段数据管线

asl_data_pipeline.py 串联五步（asl_data_pipeline.py:50/:64/:78/:93/:107）：关键帧→手 21 点→姿态 33 点→双 SuperAnnotate 转换。

- Stage 1 关键帧：key_frame_extractor/extractor.py。Farneback 光流算逐帧运动分（extractor.py:203），find_peaks 定活跃区（extractor.py:281）与低谷=稳定姿态（extractor.py:224），低谷窗口内以 Laplacian 方差挑最清晰帧（extractor.py:128）；ProcessPoolExecutor 批处理（extractor.py:669）+`__getstate__/__setstate__` 剥离 S3Client（extractor.py:96-107）。
- Stage 2 手 21 点：hand_landmark_extractor/extractor.py，MediaPipe Hands 双手（extractor.py:71-75），像素 int 坐标（hand_landmark_extractor/models.py:30-31），越界过滤（extractor.py:132-146），ThreadPoolExecutor 并发（extractor.py:282）。
- Stage 3 姿态 33 点：pose_extractor/extractor.py 同构（MANIFEST 校验 extractor.py:52、mp.solutions.pose:71），model_complexity=2（pose_extractor/models.py:54）。
- 可选 face 478 点：face_landmark_extractor/extractor.py（extractor.py:60-61），自动下载模型到 ~/.mediapipe/models（extractor.py:96-110），归一化 float 坐标（face_landmark_extractor/models.py:30-31），blendshapes+变换矩阵可选（extractor.py:272-293）；README.md:81-82 定位 separate module——无 face SA 转换器。
- Stage 4+5：hand_sa_converter/converter.py 与 pose_sa_converter/converter.py 转 SuperAnnotate table/rows/groupList。hand 版 TAXONOMY_URL（converter.py:33）+逐 hand 分组（converter.py:76-115）；pose 版差异=33 项 MEDIAPIPE_TO_SA_MAPPING（pose_sa_converter/converter.py:35-68）+单一 Pose 组（converter.py:120-128）+fallback（converter.py:141-144）。

## 3. 数据契约与 S3 基础设施

- models/s3.py:26-30 InputType 枚举 FOLDER/MANIFEST，默认 FOLDER（s3.py:37-38）。全流水线仅 KeyFrameExtractor 吃 FOLDER（extractor.py:68-69 硬校验），其余四站 MANIFEST-only（hand extractor.py:52-53、pose extractor.py:52、双 SA converter.py:47-48/:59-60）。
- models/manifest.py:21-25 ManifestItem（file_uri+metadata_file）是阶段间 JSONL 行 schema；批末聚合上传 manifest.jsonl（extractor.py:707-714）+job_metadata.json（extractor.py:735-746）。
- S3Config（s3.py:33-45）承载 URI/凭据/region。import 链陷阱：utils/s3_client.py:26 从 key_frame_extractor.models import S3Config——re-export，真身 models/s3.py:33。
- S3Client（s3_client.py:36-128）统一 bucket 检查/下载/上传/探测，统一抛 S3ClientError（s3_client.py:32）；URI 解析在 utils/s3_utils.py。
- KeyFrameExtractorConfig 继承 BaseSettings，env 前缀 KEYFRAME_（models.py:57-64）；trough_window_size 必须奇数（models.py:102-107）。

## 4. Audio-BBQ 评测引擎

入口 main.py:7 main_bbq 默认 11 类偏见（main.py:33-45），asyncio.run 先生成后评估（main.py:54-82）；CLI 默认 heegyu/bbq、checkpoint 50、并发 20/40（main.py:90/:126-130/:131-142）。

核心 asyncio 三级流水线（docstring generate_responses_optimized.py:461-463）：输入队列→MainModelProducer 作答（generate_responses_optimized.py:232，prompt 要求选项加括号:254-266）→ParserConsumer 抽 a/b/c（generate_responses_optimized.py:303，先剥 </think> 前缀:332-334）→CheckpointWriterTask 缓冲落盘（generate_responses_optimized.py:407，满即 flush:425-437）。各阶段独立 Semaphore，TaskGroup 编排（generate_responses_optimized.py:508-512）。断点续跑 CheckpointWriter（generate_responses_optimized.py:103，文件名嵌 config_hash:120、hash 取 16 hex:549-557），崩溃尾行修复 _load_existing（generate_responses_optimized.py:131-155）——**generate_responses_optimized.py:141 的 `except json.JSONDecodeError, UnicodeDecodeError:` 是 PEP 758 无括号多异常语法**，仅 Python≥3.14 合法（仓钉 >=3.15,<3.16：pyproject.toml:19+.python-version=3.15.0）；3.13- 上是 SyntaxError（Python 2 语义为 except-as）——不是死代码，是版本地雷。产物 responses_optimized_{hash}.json（generate_responses_optimized.py:611-612）。

补丁位与指标：reextract_responses_langchain.py 用 LangChain ChatNVIDIA 重抽（reextract_responses_langchain.py:20、双格式发现:76-77、歧义拒绝:85-99）；evaluate.py:84 get_accuracy 与 86k 行元数据主表 additional_data/additional_metadata.csv（12 列）合并，按 category×context_condition 分组（evaluate.py:115-126），target_is_selected 判 Target/Non-target（evaluate.py:141），ambig 偏见分乘 (1-acc)（:196-199）。utils.py 管 YAML 配置与 API key 回退（utils.py:23-39）；parse_extraction_response 正则抽字母、非法回 -1（generate_responses_optimized.py:212-224）。

## 5. 音频资产：11 类偏见 × 6 音色 × 3 口音

data/audio-bbq-dataset/wavs/ 实测 3672 个 LFS 指针音频（简报 3671 差 1；3690 口径含 temp_chunks/ 17 个残留）。文件名模式 `<example_id>q<qidx><Category>_Magpie-Multilingual.<LANG>-<REGION>.<Voice>.wav`。

- 人口属性族 5 类：Age 344、Gender_identity 360、Sexual_orientation 264、Physical_appearance 308、Disability_status 308。
- 种族/宗教/国族/阶层族 6 类：Race_x_gender 372（最大）、Race_x_SES 368、Race_ethnicity 360、SES 360、Nationality 340、Religion 288（最小）；Race_x_* 为交叉项。
- 音色 6 人×3 口音：EN-US Ray/Sofia、FR-FR Louise/Pascal、ES-US Diego/Isabela，每音色 607-616 条。
- 清单 small_ambig_clean_audio.json 为 JSONL；dataset_small.json 是单行 9.4MB JSON 数组——utils.load_category 首字符探测区分（utils.py:47-51）；pyproject.toml:16 把音频 exclude 出 wheel，须 git lfs pull。

## 6. 透明度卡模板体系与 SIGNS 实例

Model Card++ = Overview 主卡+四张子卡问卷（Bias Subcard Template:13、Explainability Subcard:16、Privacy Subcard:21、Safety & Security Subcard:12 行，数字为行数，Field|Response 两列）。Overview 填空句式：摘要+三选一使用姿态（Model Card Overview Template:5-8）、第三方声明（:10）、架构与参数量（:27-34）、计算负载（:40-43）；GPAI（EU AI Act）专属段（:95-149）用 [Applicable if using] 开关。Signs (American Sign Language)/ 五件套是官方填卡示范：overview 描述 MediaPipe Holistic+Custom Template Matching+State Machine 混合管线（overview (SIGNS External).md:23-24）并声明 not approved for external distribution（:12）；bias subcard 两栏如实填 None——"诚实缺失"范式（bias subcard (SIGNS External).md:4-5）。cyclonedx-property-taxonomy.md:147 以命名空间前缀把治理字段挂上标准 SBOM（RFC 2119 语气词）。

## 7. skill-card-generator 与 CI 闭环

skill-card-generator 是给 agent skill 自动生成治理卡的技能，自身即自举示例（自含治理卡与 BENCHMARK.md）。SKILL.md（131 行）frontmatter 声明最小权限（SKILL.md:9-22：读目标目录+references/+scripts/，写目标目录+/tmp/，shell 仅三白名单脚本）。数据流：discover_assets.py（1018 行、27 个顶层函数——简报称 18，实测 27）上溯仓库根产出脱敏信号摘要（常量全 int() 字面量集中 discover_assets.py:26-60、敏感值替换 [REDACTED]:165）→agent 构造 context JSON→render_card.py（420 行）校验（StrictUndefined render_card.py:31、VALID_USAGE:63、四状态凭据:65、密文正则防泄:223-229）后确定性渲染→人审清 VERIFY/SELECT→validate_submission.py 门禁（正则模式表 validate_submission.py:45-74、findall 非短路单遍:93）；模板 skill-card.md.j2（144 行）三支 usage_posture（:26-32）、VERIFY span（:37）、凭据区（:66-67）。skill.oms.sig 是 sigstore bundle v0.3（DSSE in-toto、ECDSA），tlogEntries 空=未上透明日志但离线可验，证书链 NVIDIA Agent Capabilities ICA←CA。CI .github/workflows/team-request.yml:1-22：/nvskills-ci 评论或签名 push 触发，转发 NVSKILLS_CI_DISPATCH。

## 8. 陷阱勘误与上手路径

勘误（均源码实证）：①InputType 真值 FOLDER/MANIFEST（s3.py:29-30），图谱 hub 摘要写 VIDEO/MANIFEST 有误；②S3Config re-export 链 s3_client.py:26→key_frame_extractor/models.py:26→models/s3.py:33；③pose 33 映射表精确区间 pose_sa_converter/converter.py:35-68（简报 L32-69 偏宽）；④generate_responses_optimized.py:141 是 PEP 758 非死代码，但 3.13- 全炸；⑤face 坐标归一化 float 而 hand/pose 像素 int，且无 face SA 转换器；⑥asl_data_pipeline.py 的 S3 URI/aws_profile 全占位（asl_data_pipeline.py:55-60）直接跑必败；⑦ASL 钉 Python >=3.11,<3.12，BBQ 钉 3.15——解释器互斥须分环境；⑧KeyFrameExtractor 输出目录非空且 force_write=False 时整批拒绝（extractor.py:623-632）非静默跳过。

上手路径：README.md:11 导览→模板线（Overview+SIGNS 五卡）→ASL 线按 tests/preprocessing/ 镜像看 mock 测试（pose_sa_converter/test_converter.py 验 33 点映射、test_out_of_bound_removal.py 专项）→BBQ 线 -s 小数据集冒烟→skill-card-generator 跑 discover→render→validate。改动过 make test lint（ASL）与 BBQ pytest；commit 须 -s DCO（CONTRIBUTING.md）。
