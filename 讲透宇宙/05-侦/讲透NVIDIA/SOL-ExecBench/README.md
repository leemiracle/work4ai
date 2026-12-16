# 讲透 SOL-ExecBench（NVIDIA）

> NVIDIA SOL-ExecBench——**内核级执行基准框架**：core 三层契约（definition/solution/workload+trace+correctness，frozen+SHA1 状态机）+bench 计时反作弊（CUPTI 发现迭代+LCS 归属+clock_lock 三档预设回滚+ShiftingMemoryPoolAllocator）+CLI/ProblemPackager 装配+**六方言样本群**（triton/cuda_cpp/pytorch/cutlass/cudnn/cute_dsl/cutile）双解范式+四道测试防线（单元/e2e/evil_*/docker 冒烟）。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-17 | 仓内 `.understand-anything/knowledge-graph.json`：**312n/462e/7 层/12 步 tour**，双 validate 0/0，fingerprints 181@a9fa0804 |
| onboarding | ✅ 2026-11-17 | `onboarding/ONBOARDING.md`（8 节 5998 字不计空格，79 锚） |
| explain 6 篇 | ✅ 2026-11-17 | `explain/01-06` 合计 **24695 字符**，229 锚（317 锚实例全量审计修正 8 处） |

## 战况（17 批，跨 1308 一次零损失）

scanner importMap 仅 51 边——AST 重扫补至 80（tests→src 15 条关键边全靠重扫）；tree-sitter 对 .cu 零提取（rmsnorm kernel.cu 人工补）；merge 悬空 0。

## 甄别精选（源码级实证）

1. **"58 单测"口径钉正**：58 个 Test 类 / **361 个测试函数**——图谱 tour 的"58"是类数
2. **run_dataset.py:173-176 注释的"SourceFile stream 检测器"在公开 src/ 无实现**——私有评分管防御（写手新增发现）
3. 四 hack JSON=死资产（旧单数 `language` 字段 vs solution.py:138 现行 `languages`）；test_make_eval_clock_warn docstring 与 eval_driver.py:309-314 实现不符（仅 lock_clocks=True 附加）
4. CONTRIBUTING.md:49-54 残留上游 TensorRT fork 链接；gqa constraints 仅数据集层（Pydantic 无此字段）
5. **rmsnorm 双解 eps 容差活例**（cuda 1e-6 vs triton 1e-5）；jamba cute_dsl mark_layout_dynamic vs cutile ByTarget(sm_100=2) 双解
6. gqa_paged_decode=reference-as-solution 模式；fd 级 stdout 协议（build_ext/eval_driver 模板）
7. CUPTI 发现迭代+LCS 归属的反作弊设计；clock_lock 三档预设与回滚

## 分层速览（7 层，181 文件节点）

治理文档(14) → core 数据模型 → bench 计时反作弊 → CLI 驱动(+6) → 六方言示例群(59) → scripts/docker(8) → 测试防线(63)

*2026-11-17 · cuda-stack-第七轮会话（舰队 · 双仓 VIII）*
