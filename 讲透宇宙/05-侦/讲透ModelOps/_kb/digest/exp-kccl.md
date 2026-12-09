---
unit: exp-kccl
title: 经验卡 · kccl 多厂商混合域集合通信库三门面与真机矩阵（工程）
type: card
source: experience/exp-kccl.md
level: 工程
topics: [集合通信, 混合域, NCCL, MCCL, gloo, 异构 GPU, dlopen 门面, 真机测试矩阵, RDMA peermem, vLLM 接管, FEATURES 门禁]
related: [exp-hetero-inference, card-06-deploy-acquire, exp-offline-vllm-deploy, doc-00-overview]
---
# gloo 之上给四家 GPU 厂栈做统一集合通信门面的真机长跑经验

麒麟上的多厂商（天数/沐曦/NVIDIA/海光）混合域集合通信库：gloo 封装＋dlopen 原厂库＋`nccl*`/`mccl*`/`ixccl*` 三门面，配 nccl-tests 同款真机矩阵与 FEATURES 三元组门禁。回答「异构 GPU 集合通信怎么做、真机坑长什么样」时一步定位。

## 根本价值

一条从 10 月底跑到 12 月初、以 exit code 为唯一事实源的工程线：混合域分组编排、原厂缺陷定责分离（XFAIL 账）、逐位对拍与符号对账双闸，所有结论可按线内锚回 README/FEATURES/PROGRESS 原文（L8）。

## 关键结论

- 架构＝gloo（IB/TCP）封装＋按厂商分组：组内走原厂库、组间 gloo 转发；dlopen 动态加载不改上游源码（L13-14、L27）。
- 原厂栈口径：天数 ixccl 2.28.9／沐曦 MCCL 2.30.4／NV NCCL 2.23.4；新算子需 2.28+，符号缺席即 SKIPPED 绝不假成功（L22-23）。
- 真机战绩：.13 沐曦 suite 980/980→1183/1183 全绿、.14 天数 1053 全绿（余 49＝fp64 原厂族）、AR busbw 51.4/17.7 GB/s（L38-39）。
- 逐位对拍铁证：compare_origin 双臂 240 cases 全部逐位一致＝门面与直连原厂数值零差异；vLLM 三 arm kcclfile 6.0/46.7 tok/s（+24%/+22%）（L40-41）。
- 两起原厂级缺陷定责：天数 ixccl fp64 全族缺陷；CoreX peermem RDMA 写→SM 读视图不一致（<4B dtype 自动降级 host staging 防护）（L48-49）。
- 三起测试侧假错翻案：own-block 拷槽 bug、want 漏乘 nranks（精确 7/8 假错率）、strtok 写穿 .rodata——工具先于结论（L51-52）。
- torch 接管双路＝LD_PRELOAD 抢占＋文件级 ixccl 门面；会合键/拆除 barrier 两修各解一种 torch 集成死法（L31、L33-34）。
- 跨厂商推理收益：PP 三对 η′＝海光×沐曦 95%／天数×沐曦 87%／海光×天数 37%（L43）。
- 验收基线 @718d13b（tag accept-20261201）三端复验七项 PASS（L42）。

## 去哪查

- L8 标题行：定位与读法（锚相对 line_root）
- L12-17 §1 目标与约束：双 API/三门面、四栈覆盖、Kylin 约束、门禁方法论
- L19-24 §2 模型与引擎：gloo/dlopen、原厂栈版本、torch/vLLM 上层
- L26-34 §3 关键决策：分组、XFAIL 三级账、接管双路、会合键、barrier
- L36-43 §4 结果与证据：矩阵战绩、逐位对拍、vLLM 三 arm、η′、验收基线
- L46-56 §5 坑与教训：原厂缺陷、peermem、假错翻案、rsync/ssh/竞态
- L58-65 §6 可复用资产：test 五件套、FEATURES 门禁、符号对账、hetero_infer
- L67-73 §7 未决与边界：device API blocked、pending 项、矛盾采信

## 何时来查

- 问「异构 GPU 混合域集合通信怎么组织、torch/vLLM 怎么接管」→ 先读本 digest，再读 L26-34
- 问「多厂商真机测试矩阵怎么设计、原厂缺陷怎么定责不被计败」→ L36-43、L48-52
- 问「kccl 现在到哪一步、还有什么没做」→ L67-73

## 局限与勘误

- 卡为台账提炼，未运行线内脚本；节点以别名记录、内网地址不写（L10）。
- 台账矛盾两处：simmix 11-25「五配置三零」超报（采信 11-30 勘误）、.13 probe ABSENT 与 symem 15 pass 待查（L73）。
- vLLM kcclfile 领先幅度单轮波动大（+0~+60%），只可引用方向与 3 轮口径（L41）。
- 跨线勘误：卡 §4 的 vLLM 接管「+24%/+22%」经国产异构推理研究线终判为测量伪影主导、不可作结构性增益引用（残余 +5~9% 且含 0；见 `exp-hetero-inference`）（L74）。
