# 讲透huggingface/transformers — 全链收官（2026-11-18）
| 环节 | 产物 | 规模 |
|---|---|---|
| understand 图谱 | 仓内 knowledge-graph.json | **23,976n/70,795e/16层/16步**，validator 0/0，fingerprints 3213@f339035b（全集群最大图谱，超 vLLM 14.5k） |
| ONBOARDING | onboarding/ | 2026-11-18 02:01 新版（锚定 23,976n 图谱） |
| explain | explain/01..12 | 12 篇（2026-11-11 首轮产物，架构稳定主题：包入口/Auto矩阵/modeling_utils/分词四系/连续批处理/modular 范式/llama 家族/MoE 群/Trainer/pipelines+quantizers/exporters） |

批分析总账（两实例协同）：116 批全落盘；AMBIG 消歧规则十一战（gemma 五代双亲/qwen 十二变体三源四源混血/GLM 五源/granite 三源等）；十五大派生枢纽网络（llama/qwen2 系/llava/mamba2/mistral/mixtral/sam2/roberta/siglip/t5/wav2vec2/whisper/rt_detr/xlm_roberta/ViT）；TYPE_CHECKING 镜像不发边/桶 depends_on 0.6/POLLUTED 守卫/heredoc 三件套等钉版沉淀。
