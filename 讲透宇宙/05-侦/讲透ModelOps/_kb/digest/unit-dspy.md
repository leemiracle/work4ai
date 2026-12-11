---
unit: unit-dspy
title: DSPy ONBOARDING（stanfordnlp/dspy @ccf375e）
type: audit
source: ../stanfordnlp_dspy/onboarding/ONBOARDING.md
level: 工程
topics: [DSPy, 提示编译, Signature 签名, Teleprompter 优化器, 全局配置单例, 适配器, litellm 客户端, 源码级坑]
related: [card-05-automation-management, doc-00-overview]
---
# DSPy ONBOARDING（stanfordnlp/dspy @ccf375e）
「Programming—not prompting」的 LLM 程序框架精讲：签名声明输入输出、模块组合成程序、优化器自动改提示／演示／权重（L7）；源码钉版 ccf375e、版本 3.3.0b1（L3）。三个最常用入口：§2 五分钟架构＝L11-24；§4 核心子系统＝L38-53；§7 哲学与坑＝L76-95。

## 根本价值
把提示词手艺变成可编译工程：签名是「函数类型」、模块是「函数体」、Teleprompter 是「编译器」，compile 协议即编译入口（L78）；配置走全局单例＋context 覆盖，让「换模型重编译」不碰程序代码（L78）。图谱 1054 节点／1880 边／16 步导览、explain 12 篇（L98-99）。

## 关键结论
- 定位三件事：Signature 声明一次调用的输入输出、Module/Predict 家族把签名组合成程序、Teleprompter 家族拿训练集与指标自动改进提示、少样本演示乃至微调权重（L7）；名字＝Declarative Self-improving Python（L7）；安装只有 pip 与 git+主干两条路（L9）。
- Predict 同步主链（L15-21）：门面星号导入五子包（L15）→ Settings 是 __new__ 单例、configure 仅属主线程可调、context 是 ContextVar 级线程局部覆盖（L16）→ Module.__call__ 压 caller_modules 链转 forward（L17）→ 取 LM 优先级「本次 kwargs→self.lm→settings.lm」、无 LM 抛带修复建议的 ValueError（L18）→ Adapter 六步 preprocess→format→render_request→call_lm→legacy_outputs→postprocess（L19）→ LM 走 litellm 按 model_type 分 chat／text／responses 三路（L20）→ 输出包成 Prediction 且 (模块,输入,输出) 记进全局 trace 供优化器自举（L21）。
- 硬编码采样策略：温度未设或 ≤0.15 且 n>1 时强制 temperature=0.7（L18）。
- 优化器统一 compile 协议：Teleprompter 只有 compile 一个契约方法；BootstrapFewShot.compile 四步＝师生副本→_bootstrap 按 metric 过滤→_train 装演示→_compiled=True；MIPROv2／GEPA／GRPO 都直接或间接继承该协议（L23）。
- 优化器三族：少样本引导、指令优化（MIPROv2／COPRO／桥接的 GEPA）、微调（BootstrapFinetune／GRPO）；指令候选由 GroundedProposer 生产、仓内只有 MIPROv2 消费（L52）。
- 原语与签名：SignatureMeta 把类式与串式写法归一到 Signature（L42）；InputField／OutputField 是函数不是类、isinstance 判断会踩空（L85）。
- 坑精选（L82-94）：ReAct docstring 写 max_iters 缺省 10、签名实际 20（L82）；docstring 引的 signature_to_template 全仓没有（L83）；dump_state 只按精确键名剥 api_key、api_base 这类键会进状态（L86）；Example.copy() 不带 _input_keys、再调 .inputs() 抛 ValueError（L88）；空 Completions 取长度抛 StopIteration（L89）；fail_count 实际是 fail_count or N、连续失败容忍不到 N 次（L90）；Avatar 的 max_iters=3 没被 forward 读到、循环无轮数上限（L91）；ChatAdapter 的 JSON 回退以 LMError 为界、LM 自身错误不被吞（L92）；retry.py 整文件是注释掉的历史实现（L94）。
- 构建面：setuptools 后端（L68）；运行依赖 14 项含 gepa[dspy]==0.1.1、tenacity 是 litellm 的未声明运行时依赖（L70）；ruff line-length 120 且禁一切相对导入（L72）；pre-commit 的 types_or 列了 pyi 但 files 正则只认 .py、类型存根不会被钩子命中（L73）。
- 图谱口径：14 层 155 个文件级节点归并六组（L27）；1054 节点／1880 边／14 层／16 步导览、validator 0 issues（L99）。

## 去哪查
- L1-4 头部：源码钉版／版本／行锚相对仓根／未入图范围
- L5-10 §1 这是什么项目：定位、安装、引用论文
- L11-24 §2 五分钟架构：Predict 七步主链＋优化器入口
- L25-37 §3 目录地图：六组 155 文件（门面配置／基础工具／声明原语／LM 适配／检索数据预测／评测流式优化）
- L38-53 §4 核心子系统深读：七个子系统
- L54-65 §5 新人第一周路线：五天排程＋动手验证
- L66-75 §6 构建与测试：依赖／ruff／pre-commit／版本替换标记
- L76-95 §7 设计哲学与坑：哲学三条＋坑 13 条（全部源码可证）
- L96-100 §8 深入索引：explain 12 篇＋图谱位置；DeepWiki 54 页快照只作背景

## 何时来查
- 问「DSPy 一次调用内部怎么走、配置怎么生效」→ L15-21
- 问「用哪个优化器、compile 协议长什么样」→ L23、L52
- 问「全局 lm 怎么换、为什么换模型不用改程序」→ L16、L78
- 问「有哪些源码级坑、哪些参数名不可信」→ L82-94

## 局限与勘误
- 本单元行锚相对仓根；tests／docs／.github、notebook 与图片未入知识图谱，引用须标「未入图」（L3）。
- 单元 README（次源，不挂行锚）载验收口径：11 批 26 片全落盘、文档锚 1,146 个全界内；ONBOARDING 12,380 不计空格字符、explain 12 篇 4,560–9,497。
- 次源另钉 ONBOARDING 未写的坑：Avatar 线在本提交是断的（dspy.TypedPredictor 包内不存在）、GRPO 须模块路径导入、BetterTogether 无 valset 返回最新而非最高分（见单元 README）。
- 本 digest 只据 ONBOARDING 正文；既有 DeepWiki 单元只作背景、不复制其断言（L100）。
