# 讲透 Trustworthy-AI（NVIDIA）

> NVIDIA Trustworthy-AI——**AI 信任三件套**：①ASL Developer Community 手语标注五阶段 S3 管线（Farneback 光流关键帧→hand 21/pose 33/face 478 三路提取→双 SuperAnnotate 转换）②Audio-BBQ 音频偏见评测引擎（asyncio 三级流水线+checkpoint 断点续跑→LangChain 重抽→指标；11 类偏见×6 音色×3 口音=3672 LFS 音频）③透明度卡模板体系（Model Card+++七类部署物卡+SIGNS 实例+CycloneDX）+skill-card-generator（sigstore 签名离线可验）。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-18 | 仓内 `.understand-anything/knowledge-graph.json`：**3957n/347e/14 层/16 步 tour**，双 validate 0/0，fingerprints 3814@e05c45d1 |
| onboarding | ✅ 2026-11-18 | `onboarding/ONBOARDING.md`（8 节 6980 字不计空格，86 锚） |
| explain 6 篇 | ✅ 2026-11-18 | `explain/01-06` 合计 **22546 字符**，241 锚 |

## 战况（162 批，双 worker 跨 1308/1302×3/宿主重启零损失）

78+68 个 wav LFS 指针批（文件名解析语义）+双手工构造尾批；/tmp 清空一次后 wav_node 模块断点重建。

## 甄别精选（源码级实证）

1. **L141 "Python2 死代码"推翻——实为 PEP 758（Python 3.14+）无括号多异常语法**：仓钉 `>=3.15,<3.16`（pyproject:19）下合法且语义正确；3.13- 解释器视为 SyntaxError——**版本地雷非死代码**（写手推翻批阶段结论）
2. **3672 非 3671 音频**（11 类逐类计数）；**discover_assets 27 顶层函数非 18**；pose 映射表精确区间 converter.py:35-68
3. InputType 真值 **FOLDER（默认）/MANIFEST**（s3.py:29-30）——图谱 hub 摘要 VIDEO 口径有误；KeyFrameExtractor 唯一 FOLDER
4. **face 坐标归一化 float 与 hand/pose 像素 int 并存且无 face SA 转换器**（管线断头）；坐标 int 强转契约
5. ASL（Python 3.11）与 BBQ（3.15）**解释器互斥**——同仓双 Python 版本
6. S3Config re-export 链（真身 models/s3.py）；ManifestItem 贫血模型
7. SIGNS 卡诚实缺失（"not approved" L9）；VERIFY/SELECT 人审闭环；CycloneDX 八命名空间
8. LFS 指针 3 行文本形态（scanner 误计 1734 个为 code）

## 分层速览（14 层，3814 文件节点）

治理模板(17) → SIGNS 实例(6) → ASL 骨架(15)+契约 S3(9)+前段(13)+后段(6)+测试(16) → BBQ 引擎(13)+配置测试(13) → 音频资产 I/II/III(1584/2088/19) → skill-card(14) → CI(2)

*2026-11-18 · cuda-stack-第七轮会话（舰队 · 四仓 X 终局）*
