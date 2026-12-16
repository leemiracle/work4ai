# 02 ASL 后段：双 SuperAnnotate 转换器与 pose 33 映射表

## 角色定位

流水线的"出口海关"：Stage 4/5 把 Stage 2/3 产出的关键点 JSON 翻译成 SuperAnnotate 标注平台的原生格式，让 NVIDIA×AWS×SuperAnnotate 合作（get-onboarded-with-superannotate.md:3-5）的最后一环——人工标注与审校——能直接消费机器预标注。两个转换器 hand_sa_converter 与 pose_sa_converter 骨架完全同构，实质差异全部集中在分组策略与一张 33 项映射表。没有它们，MediaPipe 的输出只是孤岛 JSON；有了它们，关键点变成平台里可点选、可编辑、可挂 taxonomy 的 vector 对象。

## 内部结构（带行号）

**HandSAConverter（hand_sa_converter/converter.py，258 行）**：构造时校验 MANIFEST 输入（converter.py:47-48）并探测双桶（converter.py:52-56）。核心 `_convert_landmarks_to_sa_format`（converter.py:73-118）：先按 `hand` 字段把关键点分组成 `{0:[...], 1:[...]}`（converter.py:76-81）——这是双手两手各一组的关键；每组登记进 `table.metadata.groupList`（converter.py:99），组内顶点行依次写入 `table.rows`（converter.py:102-115），行结构含 `step`（取关键点 label 如 WRIST/THUMB_TIP，converter.py:104）、`vertex` 序号、`id` 形如 `group-1-vertex-3`（converter.py:106）、`visibility`、`__sa-group__` 组号与 `points` 像素坐标 int 强转（converter.py:110-112）；最后 `rows_count` 汇总（converter.py:117）。模块级 `TAXONOMY_URL` 指向 S3 上的 hand-landmarks.png 参考图（converter.py:33），写进每个 SA 文件的 taxonomy 字段（converter.py:84-89）。输出路径按 `视频名_帧名.json` 拼接（converter.py:120-129）。`process_landmark_file`（converter.py:131-178）下载 landmarks JSON 与 metadata JSON 双文件（converter.py:143-152），从 metadata 的 `frame_source_s3_key` 反推原图 HTTPS URL 填进 `image_url`（converter.py:155-160）——平台靠它把标注叠回原图。`process_batch`（converter.py:180-258）ThreadPoolExecutor 并发（converter.py:209），批末写 conversion_job_metadata.json（converter.py:242-247）。

**PoseSAConverter（pose_sa_converter/converter.py，296 行）**：同构骨架之外的三点差异——①模块级常量 `MEDIAPIPE_TO_SA_MAPPING`（converter.py:35-68）：33 项 MediaPipe PoseLandmark 枚举名到 `{id, name}` 的映射，NOSE id=1（converter.py:36）一路到 RIGHT_FOOT_INDEX id=33（converter.py:68），name 是人读小写（"left eye (inner)"、converter.py:37）；②全部关键点进单一 "Pose" 组（converter.py:120-128），不再分组——人体骨架天然一体；③查表命中取映射 name/id（converter.py:135-139），未命中 fallback 小写化+下划线转空格+vertex 0 并告警（converter.py:141-144）。输出目录 pose_superannotate/（converter.py:169）。任务书所谓"映射表 L32-69"偏宽：精确区间是 converter.py:35-68（L32 是 TAXONOMY_URL、L34 是注释行）。

两转换器的配置模型同为四字段薄壳（hand_sa_converter/models.py:26-32、pose_sa_converter/models.py:26-32），结果模型 HandSAConversionResult 比 pose 版多一个 `num_hands` 字段（hand models.py:42 vs pose models.py:41 止于 num_landmarks）。

## 外部连接

- 上游：Stage 2/3 的 landmarks manifest.jsonl（scripts/asl_data_pipeline.py:103-114 显示 Step 4 输入指向 hand landmarks 输出前缀）；landmarks JSON 的 schema 由各提取器 models.py 定义。
- 下游：SuperAnnotate 平台（get-onboarded-with-superannotate.md:11-14 说明用它探索/扩展标注）；taxonomy 参考图托管在 superannotatedemo S3 桶（converter.py:32-33）。
- 测试：tests/preprocessing/hand_sa_converter/test_converter.py 与 pose_sa_converter/test_converter.py——后者专门验证 33 点映射正确性，是改映射表前必跑的守门员。

## 数据流

manifest.jsonl 条目 → 双下载（landmarks+metadata）→ 按 hand 分组（hand 版）/单组查表（pose 版）→ SA table/rows/groupList JSON → `hand_superannotate/视频_帧.json` / `pose_superannotate/视频_帧.json` 上传 → conversion_job_metadata.json 汇总。注意 image_url 是从 landmarks 桶拼的 HTTPS 直链（converter.py:160），SA 平台侧须有该桶读权限，这是隐式部署依赖。

## 设计决策

1. **映射表为什么放在 pose 版**：hand 的 21 点 label 本身就是 SA 可直接当 step 用的人类可读名（WRIST/THUMB_TIP），无需翻译；pose 的 MediaPipe 枚举名（LEFT_EYE_INNER）与平台 classList 词汇表（"left eye (inner)"）不一致，必须显式对照——映射表是两种词汇表之间的 adapter，也是两转换器唯一的"领域知识"载体。
2. **fallback 不抛异常**：未映射 label 走小写化降级+warning（converter.py:141-144）而非 fail，因为单点缺失不该毁掉整帧标注——宁可有瑕疵的预标注，不要没有预标注。
3. **坐标 int 强转的隐含契约**：converter.py:110-111 的 `int(landmark["x"])` 默认输入是像素坐标的 hand/pose JSON；face 的归一化 float 若接进来会全部变成 0/1——这就是"无 face 转换器"的深层原因之一。
4. **image_url 引用而非复制**：不搬运原图，只写 URL（converter.py:155-160），避免数据翻倍；代价是桶权限与区域（us-east-1 硬编码在 URL 模板里）成为环境假设。

## 新人提示

读转换器先看 hand 版 converter.py:73-118 一个函数就能懂 SA 格式全貌，再对照 pose 版 converter.py:35-68 的映射表看差异；改映射表只动 MEDIAPIPE_TO_SA_MAPPING 并同步跑 pose_sa_converter/test_converter.py；groupList 的 id 从 1 起（converter.py:95），vertex 序号 hand 版是组内顺序而 pose 版是映射表 id——两者语义不同，别混用；调试时 conversion_job_metadata.json（converter.py:242）里的成功/失败计数比翻日志快。
