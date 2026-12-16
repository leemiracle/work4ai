# TensorFlow 技能候选（自评 9/10 直列）

> 用户令：单仓完成即写技能候选节，自评 9/10 的模式直接列（完整配方+为什么+落点）；8/10 观察留档。
> 素材底账见同目录 CAPABILITY.md（22 条，锚证 2026-11-22 现场核实）。

## 9/10 直列

### 1. C 扩展给解释器私有对象做布局手术（源自 a1）
- **完整配方**：目标=给宿主解释器的内置类型实例追加私有字段（无稳定 API）。步骤：①定义 `std::array<char, N> opaque_base_fields` 作首成员占位基类布局（不真继承，让 reinterpret_cast 合法）；②N 按 CPython 版本/构建双常量（free-threaded `Py_GIL_DISABLED` 与常规各一个，如 80/56）；③构造期 `DCHECK_EQ(常量, 真类型.tp_basicsize)` 硬校验——崩溃即解释器布局变了的第一现场信号；④手写 `PyTypeObject`（tp_basicsize=sizeof(自家结构)、tp_flags 含 BASETYPE|HAVE_GC、tp_getattro/tp_setattro 自定义）；⑤pybind 的 PYBIND11_MODULE 里接 tp_base+装槽位；⑥共享字段上锁（absl::Mutex/PyThreadState 按 GIL 分叉）。查找路径做成三级：缓存命中→外部回调→原生 tp_getattro 兜底。
- **为什么 9/10**：free-threaded Python（3.13t 起）让每个 C 扩展仓都被迫面对"基类布局随构建变"的问题，TF 的 80/56 双常量+DCHECK 是目前开源界最干净的应对样本；opaque 占位+DCHECK 校验这对组合可直接抄进任何 C 扩展性能改造；排障价值独立成条（DCHECK 崩→查 CPython 不查自己）。
- **落点**：并入 multivendor-gpu-comms 的 ABI 陷阱节，或独立武器库卡 python-c-ext-abi（与 a3 的 mod_gil_not_used/RtldLocal 旗标舞蹈打包成"C 扩展适配三件"）。

### 2. QUARANTINED 围栏式 API 弃用（源自 a2）
- **完整配方**：重构要搬走一个公共模块时——①实现整体迁到新家；②旧路径留壳文件只做 re-export（零逻辑）；③头部双标记：`TODO(b/编号)` 可追踪+"QUARANTINED" 可 grep 的圈禁词；④列明替代方案（"Remove in favor of X"）；⑤消费者零改动原地继续用；⑥配套分发层也留同构壳（def_function.py 28 行壳同模式），让 import 路径稳定性成为重构期契约。
- **为什么 9/10**：大仓渐进重构与 harness 清洁交接的通用姿势；TF 用它同时保住 16 个消费者零改动与新代码的可识别警告（围栏标记即"别依赖"信号）；比 deprecation warning 更便宜（零运行时开销）、比直接删除安全一个量级；我在 understand 流水线/文档迁移里立刻可用。
- **落点**：harness-engineering skill 新增"围栏式弃用"节（与清洁交接/完成判定外部化同族）；superpowers:finishing-a-development-branch 的 API 迁移分支可引。

### 3. 大仓导航三连：docstring 交叉验证+同名异文件+别名链追溯（源自 d1/d2/d3）
- **完整配方**：进陌生大仓找"X 的真身"的标准三步——①docstring 甄别：模块头自述 vs 文件名 vs 文件内实际符号三方对账，对不上即误写（本仓三连例：take_op.py:15 写 skip、directed_interleave_op.py:15 写 shuffle）；②同名异文件裁决：版本化文件名只表世代不表内容（TPUEmbeddingV0 在 v1.py、TPUEmbeddingV2 在 v3.py；Layer 三处、Adam 双胞胎），唯一裁判是 grep import 路径；③别名链追溯：grep 到的定义先看是不是 re-export，顺壳自述注释+from-import 行走到真身行号（def_function.py 28 行壳→polymorphic_function.py:453）。
- **为什么 9/10**：这是 understand 流水线/explain 写手/任何大仓精读的每日刚需；本仓实证密度极高（docstring 误写 3 例、同名类 3 组、别名壳 2 层），且每次踩错的代价都是整篇分析写错对象；与已有甄别纪律（行号锚从源码核实）互补——那条管"锚对不对"，这条管"找的对象对不对"。
- **落点**：升级 pipeline-bin DISPATCH-TEMPLATE.md 的甄别条款（Python 仓默认附加）；repo-scan skill 的 onboarding 节可引。

### 4. copybara 双世界读码心智（源自 b2）
- **完整配方**：读 Google 系开源仓（TF/protobuf/abseil/jax 同构）的解码器——①心智前提：OSS 仓是"已塌缩的单世界快照"，内部双分支真身藏在标记里；②三个识别记号：行尾 `# copybara:comment_replace/uncomment_begin`（同步指令）、`if_oss()/if_google()`（OSS 恒走前者）、"定义了开关却零消费者"的文件（如 control_imports.py 仓内零 Python 消费者+仅 BUILD 打包=Google 侧占位）；③两个快速判定：特性 OSS 有没有→grep `copybara:uncomment`（出现即内部有）；文件是桩还是实现→看有没有 `raise ImportError("Not implemented yet.")` 型占位（parameterized.py:17 全文仅此一行功能代码）；④数字预期：这种仓带标记文件的量级是百级（本仓 802 个）。
- **为什么 9/10**：不装这个解码器，读 TF 系仓会持续产生两类误判——把占位桩当死代码提议删除、把 if_oss 分支当唯一逻辑；802 文件的标记面+零消费者开关+一行桩三重实证齐备；我的 work4ai 流水线已收割/将收割大量 Google 系仓。
- **落点**：repo-scan skill 新增"copybara 双世界"节；或并入武器库 google-oss-repo-decoder 卡。

### 5. 表驱动注册宏+中央注册文件（源自 a4）
- **完整配方**：需要"键→处理器"可扩展映射时——①定义注册宏 `REGISTER(name, key, prop, ...)` 封装"构造实现类+向全局 Registry 登记"两步；②全部注册调用集中到一个中央注册 .cc（可 grep 可 diff 可统计，280 行表=280 个映射）；③实现体按主题分头文件（46 个），公共基类三层虚协议（前向推导/反向传播/展开）；④基例高复用（ElementwiseSPMDExpander 一类打天下几十个 op）；⑤测试文件的键名清单是映射完整性的免费对账表。
- **为什么 9/10**：与 UCCL/KCCL 的宏模板实例化互证互补（那套管"多实例展开"、这套管"映射与实现解耦"）；加新条目成本一行；本仓 280 处注册+279 唯一 op 的规模证明该模式在百级条目下依然可维护；我自己的 pipeline-bin 工具族（分发器/验证器）就是潜在落地场景。
- **落点**：武器库 registry-macro 卡（与 multivendor-gpu-comms 的宏模板节互引成"宏的两种用法"）。

### 6. import 边界工程学：解环+副作用+顺序钉版（源自 a6）
- **完整配方**：Python 大仓 import 治理三件套——①解环：循环依赖反向边全部 `LazyLoader` 化（types.ModuleType 子类，首次属性访问才真加载；注意 doctest 兼容要手工设 __module__），文件头注释注明环因+TODO 编号（本仓 42 处口径）；②副作用注册：`@RegisterGradient` 型装饰器在 import 时刻登记，必须配套"谁负责触发加载"的主动 import 链（TF 的 *_grad.py 家族 382 处）；③顺序钉版：会炸环的 import 顺序用注释+bug 编号钉死（keras/__init__.py:24 "See b/110718070"），并在 onboarding 文档里写明"别顺手整理"。
- **为什么 9/10**：三个组件互相咬合缺一不可（只做 LazyLoader 不钉顺序=白做；有副作用注册不列触发链=幽灵缺注册）；42+382 两级规模实证；任何要加插件/回调机制的 Python 项目（我的 agent 工具链、skill 加载器）都会在"import 副作用 vs 显式注册"之间做这个决策。
- **落点**：武器库 python-import-hygiene 卡；agent-development skill 的插件机制节可引。

## 8/10 观察（未达直列，留档）

- **pytype/pyi 滤网双层丢弃（c1/c2）**：判断模式有价值（"OSS 降级是刻意不是坏掉"+资产三层口径），但单仓特例性强，先留在 CAPABILITY 底账；若再遇到两个同构仓（protobuf/abseil）可升级成 google-oss-toolchain-degradation 卡。
- **fanIn 现场重算（c3）**："空文件挂全图最高入度=构建期装配点"是好信号，但已被 practice-methodology 数字口径纪律+understand 流水线经验覆盖大半，增量为信号解读一条。
- **运行期 __bases__ 注入（a5）**：高危动作的真实正当场景（v1/v2 缝合、测试参数化），但可迁移面窄（框架作者场景），误用风险高于收益，留档不推广。
- **pybind 壳/真身导航（a3）**：25 行门面+41 真身的命名约定是 TF 特定布局，通用价值已折进"大仓导航三连"（9/10 第 3 条）的"入口是门面还是实现"之问。
- **CI lockfile 悬空（e2）**：UCCL e4 文档悬空引用的跨仓再证（第二例），已够格进"文档可信度审查第一招"的例证池，但单独成卡信息量不足。
- **口径漂移三例（e5）**：与 UCCL a16/e11 同族第三仓实证——"数字归属先问全量/现场口径"方法论已在 practice-methodology 钉版，无需重复建卡，本仓例证入池。
- **pass 文件名错位（e3）**：找编译器 pass grep pass 名别猜文件名——认知正确但过于局部，compiler 栈经验足够覆盖。
- **keras 镜像五重证据链（b1）**：证据链思维极佳，但"本仓 keras 是镜像"这个结论本身不可迁移；可迁移内核（vendor/镜像仓甄别五问）已部分折进 b2 copybara 心智。

## 汇报线

六条 9/10 候选的落地动作已列（multivendor-gpu-comms/harness-engineering/DISPATCH-TEMPLATE/repo-scan/武器库五处）；CAPABILITY.md 是完整五类 22 条底账；8/10 观察八条留档备跨仓再证升级。
