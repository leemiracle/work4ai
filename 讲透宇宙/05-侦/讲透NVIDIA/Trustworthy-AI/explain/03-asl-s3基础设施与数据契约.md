# 03 ASL 数据契约与 S3 基础设施：InputType 双形态

## 角色定位

整条 ASL 管线的"类型系统与存储底座"。五个组件能像积木一样任意串联，靠的是两层契约：数据层用 `ManifestItem` JSONL 行定义阶段间交接物，配置层用 `S3Config`+`InputType` 声明每个组件吃什么、往哪写。理解这两个小模型（合计不到 70 行）比读任何一个提取器都更能解释管线的架构——因为组件间的全部耦合就是它们。

## 内部结构（带行号）

**models/s3.py（46 行）**：`InputType(str, Enum)` 只有两个值——FOLDER="folder" 与 MANIFEST="manifest"（s3.py:26-30）。`S3Config` 是 Pydantic BaseModel：`input_uri`/`output_uri` 两个 S3 URI（s3.py:36、41）、`input_type` 默认 FOLDER（s3.py:37-38）、可选显式凭据 `aws_access_key_id`/`aws_secret_access_key`（s3.py:42-43）、`region_name` 默认 us-east-1（s3.py:44）、`aws_profile`（s3.py:45）。

**InputType 的真实语义是"谁在用的检查"**：KeyFrameExtractor 构造函数硬校验 FOLDER（key_frame_extractor/extractor.py:68-69）——它是流水线唯一 FOLDER 消费者，直接 list 输入前缀枚举视频（extractor.py:634-641）；其余四站全部硬校验 MANIFEST（hand_landmark_extractor/extractor.py:52-53、pose_extractor/extractor.py:52、hand_sa_converter/converter.py:47-48、pose_sa_converter/converter.py:59-60），从 input_uri 指向的 manifest.jsonl 逐行反序列化 ManifestItem（hand extractor.py:266-270）。所以 input_type 字段本质是组件自描述的输入形态声明，默认值 FOLDER 只是"第一站视角"。

**models/manifest.py（25 行）**：`ManifestItem` 仅 `file_uri`+`metadata_file` 两字段（manifest.py:21-25）。产出方：KeyFrameExtractor 逐帧构造（extractor.py:531-536，file_uri 指向帧 JPEG、metadata_file 指向该视频 metadata.json），hand/pose 提取器把 file_uri 换成 landmarks JSON（hand extractor.py:234-237）；批末把所有条目 join 成 JSONL 上传 `manifest.jsonl`（extractor.py:707-714）。

**utils/s3_client.py（128 行）**：`S3Client` 构造时解析输入输出 URI 为 bucket/prefix（s3_client.py:42-43）、建 boto3 Session（s3_client.py:46-52，凭据缺失抛 S3ClientError:53-54）。方法面覆盖管线全部 IO 原语：`check_bucket_exists`（s3_client.py:58-67）、`list_files`（s3_client.py:69-75）、`download_file_to_temp_dir`（s3_client.py:77-84）、`download_file_to_bytes`（s3_client.py:86-92）、`upload_data`/`upload_json_as_dict`（s3_client.py:94-111，JSON 带 ContentType）、`upload_file`（s3_client.py:113-118）、`object_exists`（s3_client.py:120-128）。URI 解析在 utils/s3_utils.py 的 `parse_s3_uri`（非法格式抛 S3UriError）。

**import 链陷阱（勘误钉版）**：s3_client.py:26 写的是 `from asl_data_pipeline.preprocessing.key_frame_extractor.models import S3Config`——看似 S3Config 属于 key_frame 模块，实则 key_frame_extractor/models.py:26 只是从 `asl_data_pipeline.models.s3` 转发 re-export，真身在 models/s3.py:33。这是历史演化痕迹（S3Config 最早长在 key_frame 里后来抽公共层），追代码时按 s3.py 读即可，别按 import 语句猜。

## 外部连接

- 依赖 boto3/botocore（s3_client.py:23-24）；Pydantic v2 风格（model_dump/model_validate_json 全线使用）。
- 全部六个业务组件（keyframe/hand/pose/face/双 SA）都持有一个 S3Client 实例；KeyFrameExtractor 为多进程额外实现 pickle 剥离与每进程重建（extractor.py:96-107）。
- 测试普遍 mock S3Client（tests/preprocessing/ 各 test 文件），真实 S3 只在 scripts 层出现——CI 无 AWS 依赖。

## 数据流

配置流：用户构造 S3Config（显式或 env，KeyFrameExtractorConfig 有 KEYFRAME_ 前缀 BaseSettings，models.py:57-64）→ 组件构造函数校验 InputType+探测双桶 → S3Client 就绪。数据流：FOLDER 目录枚举或 MANIFEST 逐行加载 → 组件处理 → 三类上传（数据/JSON/文件）→ 新 manifest.jsonl → 下一站。scripts/asl_data_pipeline.py:55-127 的五段配置就是这条链的具象：每站 input_uri 是上一站 output_uri 下的 manifest.jsonl（如 Step 2 的 input 指向 keyframes 输出前缀，asl_data_pipeline.py:72-86）。

## 设计决策

1. **双形态而非统一 manifest**：第一站没有上游可依赖，目录直读是天然入口；让其余站强制 MANIFEST 则把"处理了哪些文件"变成显式可审计的清单文件——断点续跑、失败统计、跳过重复全部基于它。
2. **ManifestItem 刻意贫血**：只有两个 URI 字段，不内嵌元数据——元数据各自成文件再由 metadata_file 指过去，避免 JSONL 单行膨胀，也允许同视频多帧共享一份 metadata。
3. **force_write 双层防覆盖**：单视频层 `object_exists` 跳过（extractor.py:428-431），批层输出前缀非空直接整批拒绝（extractor.py:623-632）——宁可重跑拒绝也不静默覆盖别人标注。
4. **凭据三通道**：显式 key 对/Profile/环境默认链（s3_client.py:46-51 透传 boto3），README.md:52-64 的 .env 模板对应后两通道；凭据永不进 manifest 或 metadata。

## 新人提示

把 s3.py+manifest.py 两个文件通读一遍（合计 70 行）就掌握了全部契约词汇；接线新组件时先决定 FOLDER 还是 MANIFEST 并在构造函数复制那两行硬校验（extractor.py:68-69 或 hand extractor.py:52-53 的模板）；排查"文件没处理"先看 manifest.jsonl 有没有该条目再看 S3 权限；temp 目录默认在系统 /tmp 下按组件名分仓（s3_client.py 无关，见各组件 extractor.py:63-68），磁盘紧张时可配 temp_dir；改 S3Config 字段要同步 boto3 Session 参数与 README 的 .env 文档。
