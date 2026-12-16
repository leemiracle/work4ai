# 讲透 When2Call（NVIDIA）

> NVIDIA When2Call——**工具调用决策基准（NAACL 2025）**：评测"何时调工具/何时直接回答/何时追问"——MCQ 主评测集 3652 条+LLM-as-a-Judge 300 条双轨（lm-eval-harness 七模板：functionary/hermes/llama3_2/qwen2_5/xlam）+幻觉率附加指标+SFT 15000/PREF 9000 训练集（全 LFS）+合成数据生成线。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-18 | 仓内 `.understand-anything/knowledge-graph.json`：**54n/68e/4 层/8 步 tour**，双 validate 0/0，fingerprints 26@ecc8d423 |
| README（自含微仓口径） | ✅ 2026-11-18 | 本文件（26 文件微仓） |

## 甄别精选（源码级实证）

1. **`convert_raw_train_data_to_sft` 的 cannot_answer 分支误取 `answers['tool_call']` 作监督答案**——疑似真 bug（训练信号污染）
2. **PREF 转换器硬上限 1000 条与发布 9000 条不符**；create_eval_data 两处 `[:1]` 调试切片残留
3. 幻觉率指标定义：正解 cannot_answer 且无工具时仍预测调用
4. JUDGE_PROMPT 四分类（direct_answer/tool_call/request_for_info/cannot_answer）
5. requirements.txt 空占位（零依赖钉版）；process_docs_nemotron 有函数无 yaml 任务；aggregate --results_path 未使用
6. batch-1 曾被协作实例增强（双实例互补又一例）

## 分层速览（4 层，26 文件节点）

治理许可(6) → 四数据资产(4) → 评测双轨(13) → 合成数据线(5)

*2026-11-18 · cuda-stack-第七轮会话（舰队 · 四仓 X）*
