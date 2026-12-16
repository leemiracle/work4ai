# 讲透huggingface/candle — 全链收官（2026-11-18）
| 环节 | 产物 | 规模 |
|---|---|---|
| understand 图谱 | 仓内 knowledge-graph.json | **3237n/5290e/16层/16步**，validator 0/0，fingerprints 1130@5ba5d5b4 |
| ONBOARDING | onboarding/ | 5985 字 47 锚（纠口径：tensor.rs 实 3152 行/CHANGELOG 八版本脱节/voxtral≡whisper 是引用复用） |
| explain | explain/01..12 | **12 篇 75,034 字符**（不计空格） |

勘误精选：三大巨文件全 llama.cpp 血统（quantized.metal 7741/quantized.cu 4845/mmq_gguf.cuh 3957）；六处死副本（inference/cuda≡cuda、encodec≡mimi、voxtral≡whisper melfilters、CHANGELOG 停更、mmdit BLIP 僵尸注释、t5 README 笔误）；FA2(11 API/自动生成) vs FA3(6 API/sm90 手写) 断代；'candle'=candle-core 依赖重命名闭环（pyo3 Cargo.toml lib name）；candle-book 完成度分层（apps/cuda 占位）；mdBook ANCHOR 宿主；FA3 kernel 矩阵 hdim×dtype×GQA 三轴。
