---
unit: unit-mergekit
title: mergekit ONBOARDING（@0f1423ec）
type: audit
source: ../arcee-ai_mergekit/onboarding/ONBOARDING.md
level: 工程
topics: [模型合并, mergekit, 任务图执行, YAML 配方, 词表对齐, out-of-core, TIES DARE SLERP, tokensurgeon, MoE 上变换]
related: [card-01b-compress-merge-context, unit-git-re-basin, unit-openrlhf]
---
# mergekit：权重空间 ETL 管线的模型合并工具包图谱
Arcee AI mergekit（v0.1.5，LGPL-3.0-only）的 understand 图谱单元。要做/选型模型合并（linear/TIES/DARE/SLERP/MoE 上变换/词表外科）时先读这里；「一切皆任务图＋out-of-core」的架构认知与 7 条源码实证坑都在本单元。

## 根本价值
把多个同族 LLM 的权重按数学方法组合成一个模型、产物保持单模型推理成本，定位是「权重空间的 ETL 管线」——不训练不推理、只做张量变换。它是合并谱系里工程化最完整的一端：20 个注册方法、62 份架构 JSON 清单＋auto 反推兜底、纯 CPU 可跑、5115 行测试。

## 关键结论
- 定位：预训练模型合并工具包，把多个同族 LLM 权重按数学方法组合成一个模型、产物保持单模型推理成本（L7）；out-of-core（纯 CPU 可跑、最少 ~8GB VRAM）、三大流派 20 个注册方法、100+ 架构（62 份 JSON＋auto 兜底）（L7）；「权重空间的 ETL 管线」——不训练、不推理（evo 的 lm-eval 评分是唯一例外）、只做张量变换（L9）。
- 规模：主包 60 余文件约 1.6 万行、测试 5115 行、Python 3.10+（L11）；原作者 cg123 后归 Arcee AI、pyproject repository 还指旧 org——改姓痕迹非镜像错（L11）。
- 主链路：run_merge 先经 get_architecture_info 解析架构（JSON 查表→auto 反推），再由 MergePlanner.plan() 为每个输出权重生成「gather→词表对齐→合并→保存」任务链，交给 graph.Executor（线程池、按依赖分层执行），TensorWriter 流式写盘＋生成模型卡（L30）。
- 关键认知三条（L32）：一切皆任务图——方法内核只是 DAG 上的一种节点；out-of-core 优先——任何时刻只在内存保留当前张量与 scratch；架构清单是解耦层——内核只认识「带词表轴的张量」、架构差异被 WeightInfo 清单吸收。
- 方法体系：@merge_method 装饰器从函数签名推导参数表、函数体即内核（L62）；导入期注册 20 个方法值＝12 单例＋GTA 的 8 个实例化变体（L62）；内核四族——加权平均／球面／任务向量（GTA＋sce）／独立族（model_stock/arcee_fusion/ram 等）（L62）。
- 词表对齐：BuildTokenizer 产出置换表 p[新id]=旧id（-1 哨兵）、PermutedVocabulary 逐 token 重排行、缺词填默认嵌入、pad 行填全词平均——内核看到的永远是已对齐的同形张量（L64）。
- 设计哲学五条（L94）：out-of-core 压倒一切；声明式优先（架构 JSON、方法注册、参数作用域全是「数据不是代码」）；优雅降级；数值诚实（--unsafe-truncate-embeddings 显式命名）；兼容层只翻译不扩散。
- 延迟导入破环：merge_methods/__init__ 先 import api.py 而 api/task_adapter 又要调注册表 get()——顶层 import 拿到半初始化模块直接炸，解法是五处函数内延迟导入；勿把 import 提升到模块顶层（L96）。
- 坑精选：tokensurgeon 三处潜在 bug（len(int) 必炸／options 传给 k:int 形参／择优死代码）＋CLI 默认 omp 不一致（L99）；README 方法表漏 ram/ramplus_tl——registry 已注册、YAML 直接写方法名可用（L100）；入口名三坑（multi 命令名实为 multimerge、bakllama 无前缀、fill_missing_params 无入口）（L101）；multimerge lazy 短路只查文件存在不查完整性（L102）；moe 的 monkeypatch 无卸载且 patch lm_eval 类本身（L104）；卡模板两代 org 并存（L105）。
- 环境与测试：安装 pip install -e ".[dev,test]"（L86）；测试核心是 test_basic_merges 数值回归（L87）；lint 仅开 isort（L88）。

## 去哪查
- L1-3 文首：版本与许可、锚口径
- L5-12 §1 这是什么项目：定位／规模／改姓痕迹
- L13-33 §2 五分钟架构：mermaid 主链路＋三条关键认知
- L34-59 §3 目录地图：逐路径职责表
- L60-73 §4 核心子系统深读：方法框架／任务图与 IO／架构清单／数值契约／衍生工具／CLI
- L74-83 §5 新人第一周路线：Day1-5＋日常排错入口
- L84-91 §6 构建与测试：安装／测试／lint／打包
- L92-106 §7 设计哲学与坑：哲学五条＋延迟导入破环＋7 条坑
- L107-122 §8 深入索引：explain 八篇与图谱层对应表
- explain/ 8 篇（01 门面配方／02 主干链路／03 方法框架与数值契约／04 内核／05 架构与 tokenizer／06 token 外科／07 MoE 与进化／08 CLI 与卡）；图谱＝本地克隆 `.understand-anything/knowledge-graph.json`（源件 L122）；DeepWiki 33 页快照（见单元 README）

## 何时来查
- 问「模型合并方法有哪些、怎么写 YAML 配方」→ 先读本 digest，再读 L7＋L62（四族内核）
- 问「合并怎么处理不同 tokenizer／词表」→ L64＋L82（排错入口）
- 问「加新架构/新方法的工作量、tokensurgeon/MoE 能不能用」→ L66＋L80（复制 JSON＋四件套）＋L99/L104（坑）

## 局限与勘误
- 见单元 README：行号锚三格式全查——`文件:行` 323 个全界内、内联标识符锚 472 个逐个内容核验、裸 `:行` 705 个抽验 36 处全中；另做标识符漂移审查、纠正 5 处行号——机械全界内不等于锚对。
- README 另补两条 ONBOARDING 未收的坑：evo 的 None 分数脆弱点、merge.py 收尾删合并目录（见单元 README「精讲里钉下的源码级坑」）。
- 源件标注「已知坑（源码实证）」（L98）。
