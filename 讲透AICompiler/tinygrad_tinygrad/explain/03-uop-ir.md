# 03 · UOp IR：单节点方言、同文件重写引擎与形式规范

> 锚点基于 commit `8e4d972b` 核实；路径省略 `tinygrad/` 前缀。

## 一、角色定位

`uop/ops.py`（1920 行）是整个仓库的心脏：IR 节点 UOp、模式语言 UPat、重写路由 PatternMatcher、重写入口 graph_rewrite 四件套**装在同一个文件里**（UPat:1427、PatternMatcher:1570、graph_rewrite:1875、exec_alu:1408）。图谱给它 75 条扇入——全仓每个做图变换的地方都在消费它。配套的 `spec/tinyspec.tex`（473 行）标题即纲领（:30）："a single dialect from Tensor programs to Command Buffers"——从张量程序到命令缓冲只有一种方言，没有 MLIR 式的多级 IR 逐级翻译。

与心脏文件成对的是 `uop/__init__.py`（142 行）：`class Ops(FastEnum)` 在 `:13`，注释钉死 "the order of these Ops controls the order of the toposort"（操作码枚举顺序即拓扑序权重）；`GroupOp`（:100）提供操作码分组代数（如 `GroupOp.Defines`、`GroupOp.All - GroupOp.Defines` 这样的集合运算，是 UPat 选码的表达力来源）。**勘误（ONBOARDING §7）**：按文件名找"ops 定义"极易找错——词表在 `__init__.py`，引擎在 `ops.py`。

## 二、内部结构

**UOp 节点**（ops.py:232，`@dataclass(eq=False, slots=True)`）：字段只有三个——`op: Ops`（:233）、`src: tuple[UOp, ...]`（:234）、`arg: Any`（:235）。注意 ONBOARDING 写的"四元组 (op,src,arg,tag)"在当前 commit 已不成立：tag 字段不存在，真正的四元组是 `UOpMetaClass.ucache` 的缓存键 `(op, src, arg, type(arg))`（:189，`__del__` 里同款键删除在 :238）——这是 hash-consing 的查表键，不是节点成员。

**hash-consing**：`UOpMetaClass`（:185）拦截所有构造，`ucache: dict[tuple, weakref.ReferenceType[UOp]]` 让结构相同的节点是同一个对象，于是 `__hash__ = tuple.__hash__`（:222）配 `__eq__` 直接比身份（:223，注释解释这避免深相等前缀的 O(n) 重扫）。`SPEC > 1` 时构造即过 `spec_full.rewrite` 校验，`SPEC > 2` 连 shape 一起算（:193-199）——**非法节点在诞生那一刻被拒绝**，而不是等 pass 跑完再报错。

**派生属性**：dtype（:237，`dtype_from_uop(op, src, arg)` 按规范表推导）、shape（:433，`recursive_property` 防递归爆栈）、device（:861）、addrspace（:882）。没有一个是存储字段——属性即规范表的查询结果，这正是 tinyspec "types are derived, not declared" 的工程化。

**UPat**（:1427，注意它也继承 RandMixin——双塔第三成员）：`op` 收单码/元组/集合，`dtype` 同理，`arg` 中 float 会被包成 weakfloat const 以对齐 CONST 的 nan==nan 语义（:1436）；`name` 用于捕获绑定，`allow_any_len` 放宽 src 长度，`custom_early_reject` 是性能钩子，还有 `assert self.name != "ctx"`（:1439）防和重写上下文撞名。

**PatternMatcher**（:1570）：构造时把 `(UPat, fxn)` 列表按 `uop.op` 分桶进 `pdict`（:1579-1581），每条 pattern 预编译——`UPAT_COMPILE`（默认开，:1571）把匹配闭包编译成字节码级 `upat_deferred_compile`，否则解释执行 `upat_interpret`。`rewrite`（:1589-1595）三步查：桶里取 patterns → `early_reject.issubset(ler)` 先用 src 操作码集合剪枝（ler 缓存在 `uop.__dict__['_src_ops']`）→ 调 match。`__add__` 被 `functools.cache`（:1586），表合并零重复开销；`__reduce__` 支持把 lambda 拆成 pickle 友好形态（:1585）——worker 池并行编译的前提。

**graph_rewrite**（:1875）：统一入口，`bottom_up`/`walk`/`enter_calls`/`init_ctx` 控制遍历策略，返回重写到不动点的图。它不持有任何 pass 语义——语义全在调用方组装的表里（04 篇的十余张表、06 篇 HCQ 的 q_rewrite、本篇的 spec 表）。

**折叠执行器** `exec_alu`（:1408）：常量折叠时直接在 Python 语义层算 `python_alu`——同函数被 `runtime/ops_python.py` 复用，后者头注释（:3-4）自称 "this is the (living) definition of uops"：**模拟器即规范**。

## 三、外部连接

- **spec 校验**（uop/spec.py）：`type_verify`（:34）对 toposort 出的每个节点跑 `check_spec.rewrite(u)`，非 True 即报错（`Context(TRACK_MATCH_STATS=0)` 关掉统计防污染）。校验表本身就是 PatternMatcher 的并集组装——`spec_full = PatternMatcher([...中间码规则...]) + spec_tensor + spec_program + spec_hcq`（:241-253），另有 `spec_kernel_graph`（:257）。**规范即重写表**，形式系统与引擎共用一套机制。
- **z3 证明**（uop/validate.py）：`import z3`（:5）且版本硬闸 `>= 4.12.4`（:9 ImportError 提示 CHECK_OOB=0 可关）；:11-13 的 `z3_cdiv/z3_floordiv` 注释直面 IDIV 截断除法与 z3 欧几里得除法的语义差——边界检查逐节点可机器证明。
- **上游**：01 篇的 mixin 塔经 ops.py:227 的延迟 import 挂进 UOp；02 篇调度引擎消费 toposort。
- **下游**：04 篇 codegen 全部表、05 篇 renderer 的 `extra_matcher`、06 篇 `hcq2.py:12-13` import 清单（PatternMatcher/exec_alu/pm_flatten_linear 全来自这里）。`uop/` 其余文件是方言的扩展包：symbolic.py（493 行符号化简表 sym/symbolic）、uir.py（222 行中间表示打印）、render.py、movement.py、divandmod.py、upat.py（UPatCompileError 等 UPat 支撑件）、weak.py（04 篇专讲）。

## 四、数据流

一条重写的生命周期：`graph_rewrite(sink, pm, ctx=..., name="...")` → RewriteContext 依 Ops 枚举序 toposort → 逐节点 `pm.rewrite(uop)`：pdict 桶 → early_reject 剪枝 → 编译后的 match 闭包命中 → 返回替换节点 → 子图重建直到不动点。表与表的串接（04 篇的表序）只是把不同 PatternMatcher 按语义阶段依次喂给同一个引擎。常量子图在 symbolic 阶段被 `exec_alu` 直接算掉；SPEC 开着时每个新节点出世即验；CHECK_OOB 开着时除法/访存边界交 z3。VIZ 模式（`TRACK_MATCH_STATS`，:1601）把每次尝试记入 match_stats——重写树可视化的数据源。

## 五、设计决策

- **单文件心脏 vs pass 框架**：不搞 PassManager/IR 对象树，四件套同文件可整读，语法上 `pm_a + pm_b` 直接拼表。代价是 ops.py 1920 行、"IR 定义"与"重写机制"在物理上不可分割——但 tinyspec.tex 给了理论切面，spec.py 给了机器切面。
- **hash-consing + 身份相等**：把图相等的代价推到构造期一次，此后全仓的 dict 键、缓存 key（02 篇 `ast.key`）都吃到 O(1) 身份比较红利；代价是构造路径上必须全走 `UOpMetaClass.__call__`，且 `__del__` 与弱引用的组合在 BEAM 超时 SIGALRM 半构造对象上要 getattr 兜底（:237-239 注释）。
- **校验内嵌构造**（SPEC>1）而不是事后 pass：错误定位到节点诞生点，但也让"违规中间态"无处存在——表写错立即炸，调试体验两极。
- **枚举序即拓扑序**：Ops 顺序参与 toposort 意味着加操作码不是纯词表动作，会改变重写遍历序——新人最容易踩的隐性契约（`__init__.py:12` 注释是唯一提示）。

## 六、新人提示

1. 精读顺序建议：tinyspec.tex 全文 → ops.py 的 UOpMetaClass:185 与 UOp:232 → UPat:1427 → PatternMatcher:1570 → graph_rewrite:1875，配 docs/developer/uop.md。
2. 写 UPat 先看 `uop/__init__.py` 的 GroupOp 分组——多数 pattern 用组而不是裸枚举，`GroupOp.All - GroupOp.Defines` 这类差集是惯用法。
3. 拿不准某算子语义时，查 `runtime/ops_python.py` 的对应实现比查文档可靠（"living definition"，ONBOARDING §7 勘误）。
4. pattern 命中率低时用 VIZ 跑 `python -m tinygrad.viz.serve` 看重写树与 match_stats，比瞎猜表序快一个数量级。
5. 改 Ops 枚举会影响拓扑序与所有缓存 key，属于全仓地震级改动；process replay（CI 机制）大概率会拦下你。

---
*understand 流水线 explain 工人 · 核心链路组 3/6 · 2026-11-17*
