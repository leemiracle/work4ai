# 讲透 RAD-MMM-phonemizer（NVIDIA）

> NVIDIA RAD-MMM-phonemizer——**GPL phonemizer 的"只使用不修改"辅助仓**（MIT 主仓为避 GPL 传染剥离出的独立仓）：两大 CLI 工具（phonemize_text.py 数据集批量音素化=主仓 README 步骤 4 引用的同名脚本本体+generate_language_dict.py wikidict 词典生成）+tts_text_processing 精简副本+15 配置。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-16 | 仓内 `.understand-anything/knowledge-graph.json`：**88n/121e/4 层/8 步 tour**，双 validate 0/0，fingerprints 34@bf6aacdc |
| README（自含微仓口径） | ✅ 2026-11-16 | 本文件（34 文件微仓，NvPipe 先例） |

## 甄别精选（源码级实证）

1. **GPL 剥离机制的代码实证**：text_processing.py L125-141 遍历 _phonemizer_language_map 为 20 语言实例化 EspeakBackend(with_stress=True)——GPL phonemizer 直接 import 点，MIT 主仓因此剥离本仓；Dockerfile pip install phonemizer 明示 GPL 依赖入运行时
2. **两大工具闭环**：phonemize_text.py（主仓引用脚本真身）+generate_language_dict.py（生成主仓推理 phonemizer_cfg 消费的 assets/{lang}_word_ipa_map.txt 词典）
3. **proprietary 配置揭示内部规模**：RADMMM_proprietary_{44khz_data,model}_config.yaml 主仓未含——n_speakers=51 vs 开源版 7（RIVA-TTS 内部 Lindy/Rodney/Sally/Bill/TJ+HUI 德语+SpanishHQ+IndicTTS 训练证据）
4. filelist_basdir 拼写笔误与主仓同源；generate_language_dict.py L39 引用未定义 word（空 seq 分支 print bug 不影响主流程）
5. text_processor_config.json 在仓根非 configs/（路径辨析实证）；heteronyms 413 行与主仓同文件

## 分层速览（4 层，34 文件节点）

治理构建(3) → 两大 GPL 工具(5) → 15 配置 YAML(15) → tts_text_processing 精简副本(11)

*2026-11-16 · cuda-stack-第七轮会话（舰队 · 三连 VII）*
