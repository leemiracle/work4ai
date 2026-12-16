# 02 TAO 训练生态：75 技能的视觉模型工厂

## 角色定位

TAO 族 75 技能是仓库最大族（图谱 L05，150 文件），覆盖 NVIDIA TAO 工具链全流程：环境起步、能力清单、数据集管理、31 个 train-* 视觉模型、7 个 finetune-*、DEFT 数据飞轮、AutoML 与五种运行平台。定位是"让 agent 代替人跑视觉训练管线"——每个技能都是一份可被 agent 读取并执行的操作契约。

## 内部结构

骨架三件：`tao-setup` 是会话入口——"One-time session setup and orchestration map… Run this first when the TAO skills were installed individually"（`skills/tao-setup/SKILL.md:3`）；`tao-list-capabilities` 从打包的 application/data/model/AutoML/platform manifest 生成"Skill Bank 能做什么"的答案（`skills/tao-list-capabilities/SKILL.md:3-7`）；`tao-launch-workflow` 是全族枢纽——"The mandatory pre-launch gate and four-verb execution contract for every TAO workflow"（`skills/tao-launch-workflow/SKILL.md:3-13`），内分 Non-Negotiable Launch Gate（:36）与 Four-Verb Execution Contract（:75）两大节，submit/status/logs/cancel 四动词统一一切平台的作业语义。

模型面 31 个 train-*：检测（DETR 系 deformable/codetr/rtdetr、Grounding-DINO）、分割（SegFormer/Mask2Former/OneFormer/Visual ChangeNet，`skills/tao-train-visual-changenet/SKILL.md:3`）、骨干（DINO/DINOv3/NVDINOv2/Mask AutoEncoder，`skills/tao-train-dino/SKILL.md:3`）、3D（PointPillars/BEVFusion/Sparse4D）、OCR（OCDNet/OCRNet）、位姿（CenterPose）、识别（ReID/metric-learning）等，入口范式统一（`skills/tao-train-image-classification/SKILL.md:3`）。数据技能族配套：tao-data-io 通用读写（`skills/tao-data-io/SKILL.md:3`）、convert/validate dataset format 双向格式化。数据飞轮 DEFT：tao-run-deft-pas 属性检索迭代（`skills/tao-run-deft-pas/SKILL.md:3`）、tao-run-deft-aoi 挖 AOI 图像、tao-mine-nearest-neighbors/tao-mine-od-images 挖难例。AutoML 双技能（`skills/tao-run-automl/SKILL.md:3` 起 AutoMLRunner 容器化 HPO）。

## 外部连接

两条 HF 通道打通生态：`tao-finetune-huggingface-model` 微调 HF 模型（`skills/tao-finetune-huggingface-model/SKILL.md:3`）、`tao-port-huggingface-model` 移植 HF 模型进 TAO。运行平台五件是"同一工作流、五种地基"：K8s Job+GPU 调度（`skills/tao-run-on-kubernetes/SKILL.md:3`）、SLURM+Pyxis/Enroot+Lustre（`skills/tao-run-on-slurm/SKILL.md:3`）、Brev 云实例（`skills/tao-run-on-brev/SKILL.md:3`）、本地 virtualenv 免容器（`skills/tao-run-on-virtualenv/SKILL.md:3`）、docker。

## 数据流

标准闭环：setup 检查凭据与环境 → list-capabilities 报能力 → 数据集技能就位（convert/validate dataset format、generate anomalies/embeddings/grounding）→ launch-workflow 过发射门（平台选择→凭据→镜像确认→数据集摄入→preflight→launch review，`skills/tao-launch-workflow/SKILL.md:183-237`）→ train/finetune/AutoML → analyze 族诊断（changenet-rca/detection-kpi/gaps-* 差距分析）→ 循环回 DEFT 挖掘。整个循环里 agent 只被允许经四动词操作作业，防副作用失控。

## 设计决策

①**门先于动词**：任何副作用操作前强制过 launch gate，把"平台选择/凭据/镜像/数据"四个易错点前置成 checklist——这是技能层面复刻 SRE 的 preflight 纪律；②**契约统一平台抽象**：五平台技能都实现同一四动词契约，上层 train-* 不感知平台差异；③**版本策略梯度**：多数技能 v0.1.0（frontmatter，NOTES-DIGEST 批 31-36 全录），但 cosmos-reason v0.3.6、nv-tesseract-ad-diffusion/forecasting v0.2.0、launch-workflow/run-automl/run-on-slurm/setup-nvidia-gpu-host v0.1.1-0.1.2——迭代频率直接暴露各技能的实际使用热度；④**能力自描述**：list-capabilities 不靠文档而靠打包 manifest 生成答案，避免能力漂移。

## 新人提示

不要从 train-* 读起——先读 tao-launch-workflow 的 Quick Start（:31）与四动词节（:75），这是全族语法。DEFT 与 analyze 族是 TAO 区别于普通训练脚本的灵魂（数据飞轮而非单次训练）。75 技能中 12 个非 PASS 技能 TAO 占 0 个——TAO 族评测卫生良好；但引用深层 references/ 前记得图谱白名单没扫它们（`/.understandignore`），须回仓核实。
