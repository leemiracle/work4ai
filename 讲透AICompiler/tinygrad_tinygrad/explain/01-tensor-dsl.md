# 01 · Tensor DSL：七层 mixin 塔与双塔结构

> 锚点均基于本地仓 commit `8e4d972b` 逐行核实；文件路径省略前缀 `tinygrad/`。

## 一、角色定位

这一层是 tinygrad 的"PyTorch 脸面"：用户写下的每一行张量代码都落在 `tensor.py` 与 `mixin/` 的八个文件里（合计约 5100 行，其中 `mixin/op.py` 2022 行、`mixin/elementwise.py` 1094 行是两大厚块）。它的全部职责可以压缩成一句话：**把 Python 运算符重载翻译成惰性 UOp 图**。

`tensor.py:101` 只有一行类定义 `class Tensor(RandMixin):`，`__slots__` 仅三个字段 `"uop", "is_param", "grad"`——Tensor 本身几乎不存任何状态，真正的数据结构是它包装的那个 UOp（IR 节点，见 03 篇）。图谱上本层 11 个文件构成 L03 层，向下全部汇入 `uop/ops.py`（扇入 75 的心脏）。

值得先记住一个反直觉事实：**这套 mixin 塔不是 Tensor 专用的**。`uop/ops.py:231-232` 的 IR 节点 `class UOp(RandMixin, metaclass=UOpMetaClass):` 同样站在塔尖，模式语言 `UPat`（`ops.py:1427`）也继承 `RandMixin`——Tensor 与 UOp 共享同一座塔，是本仓最核心的结构决策。

## 二、内部结构：七层塔逐层看

继承链自底向上七层（行号即 class 定义行）：

| 层 | 类 | 位置 | 行数 | 职责 |
|---|---|---|---|---|
| 1 | `DTypeMixin` | mixin/dtype.py:8 | 142 | dtype/cast/标量提升契约 |
| 2 | `MovementMixin` | mixin/movement.py:12 | 651 | reshape/permute/slice/pad 等形状操作 |
| 3 | `CreationMixin` | mixin/creation.py:10 | 171 | arange/zeros/full 等构造（继承 1+2） |
| 4 | `ElementwiseMixin` | mixin/elementwise.py:23 | 1094 | 逐元素算子（继承 3） |
| 4' | `ReduceMixin` | mixin/reduce.py:9 | 138 | sum/max/mean 归约（继承 1+2，与 4 平行） |
| 5 | `OpMixin` | mixin/op.py:19 | 2022 | item/tolist/numpy/pad 等顶层 API（继承 4+4'） |
| 6 | `RandMixin` | mixin/rand.py:9 | 326 | threefry counter-based 随机数 |
| 7 | `Tensor` / `UOp` | tensor.py:101 / ops.py:232 | 627 | 塔的两个实例化端点 |

塔的粘合剂是 `DTypeMixin` 顶部声明的三个"必须实现"抽象点（dtype.py:8-16）：`dtype` property、`_uop` property、`_wrap_uop` classmethod。Tensor 端 `_wrap_uop(u)` 返回 `Tensor(u)`，UOp 端直接返回自身。于是塔内所有方法只写一遍：`elementwise.py:29` 的 `ufix` 里那句 `self._wrap_uop(self._uop.ufix(x))`——同一个实现在两个端点各自成型，这就是"零转发"的含义：Tensor 的算子方法不需要把调用转发给内部的 uop 再包回来，方法体直接在"当前端点"上运算并返回当前端点类型。

`ElementwiseMixin` 是塔的样板间：它只要求子类实现 `alu(self, op, *src)`（elementwise.py:25 抽象），其余全是"great functions you get!"（源码原注释，:28）——`_binop` 拆成 `_broadcasted`（dtype 提升用 `least_upper_dtype`，:35）+ `alu`，加减乘除、比较、逻辑全部由这一个抽象推导。`detach()` 也在这层（:48，`self.alu(Ops.DETACH)`）。

注意 `mixin/gradient.py`（142 行）**不在塔中**：它没有类定义，是一组自动微分规则函数（`reduce_gradient` 在 gradient.py:8），被 `function.py` 的 backward 追踪消费，与塔的继承体系无关——按文件名想当然归塔会读错结构。

`RandMixin` 顶部即是 threefry 密码学散列的纯张量实现（rand.py:11 `_threefry_random_bits`）：随机数不是运行时调用 C 库，而是**counter-based RNG 展开成 IR 算子**——同一份代码让 Tensor.randn 和 UOp 图内随机数语义完全一致，这也是 UOp 必须继承 RandMixin 的直接原因。

## 三、外部连接

- **向下**：塔的一切终点是 `UOp.new_buffer` / `alu` / movement 方法，即 `uop/ops.py` 的 IR 构造器。图谱中 L03→L05 是最粗的一条边。
- **反向环**：`uop/ops.py:226-228` 有注释 "we import this late so we can use resolve/smax in mixins"——`ops.py:227` 在文件中部才 `from tinygrad.mixin.rand import RandMixin`。这是刻意的延迟 import 解环：mixin 塔要用 ops.py 里的符号，ops.py 又要继承塔尖，靠"文件内晚绑定"而非分层拆包解决（同类手法见 05 篇 cstyle）。
- **向上**：`nn/__init__.py`（层库 34 个扇出）、`llm/model.py`（52 扇出，编译栈最大客户）、`function.py` 的自动微分全部以 Tensor 为货币。
- **横向**：`tensor.py:279` `schedule_linear` 与 `:294` `realize` 是通往 02 篇调度引擎的门；`:284` `Tensor.run` 静态方法处理 JIT 捕获期 (`capturing and CAPTURING`) 的分流。

## 四、数据流

一次 `(a*b).sum()` 的前端旅程：

1. 构造：`Tensor(...)` 把 list/numpy/UOp 统一成 UOp（构造器里 `isinstance(data, UOp)` 直接沿用其 device，tensor.py:117-119；pathlib.Path 则落 DISK 设备）。
2. 运算：`__mul__` → `ElementwiseMixin._binop(Ops.MUL, ...)` → `_broadcasted` 提升 → `self.alu(Ops.MUL, other._uop)` 返回**新 Tensor**，旧图不动（UOp 不可变）。
3. `.sum()` → `ReduceMixin` 构造 `Ops.REDUCE` 节点。
4. 触发：`.realize()`（tensor.py:294）过滤出 `needs_storage()` 的张量，经 `Tensor.export` → `create_linear` → `Tensor.run`，把控制权交给调度引擎（02 篇）。

期间没有任何计算发生——除了一处例外：`OpMixin.data`（op.py:20）与 `item()` 明说"data requires Tensor realization to host memory"，即取值才强制 realize。README 的 laziness demo（`DEBUG=3`）演示的正是这条链最终融合成单 kernel 的结果。

## 五、设计决策

- **双塔优于包装转发**：若 Tensor 只是"持有 UOp 的代理类"，每个方法都要写 `return Tensor(self.uop.op(...))` 的样板；让 UOp 自己也长在塔上，则 `llm/` 或 codegen 内部需要"带 dtype 语义的节点"时直接复用整套 API。代价是 mixin 文件必须严格只用 `_uop/_wrap_uop/dtype` 三个契约访问宿主，阅读时要把 `self` 想成"Tensor 或 UOp 皆可"。
- **抽象点选在 `alu` 而非每个算子**：Elementwise 层用最小接口换最大推导面，新加后端/新端点只需实现 `alu`。这是"mixin 塔"与"abstract base class"的实质区别——塔卖的是派生函数集。
- **随机数进 IR**：threefry 写成张量算子使 RNG 可融合、可 JIT、可被 spec 校验（tinyspec.tex 对应算子有形式定义），代价是 rand kernel 展开后不小。
- **autograd 放塔外**：`function.py:102-107` 的 `@function` 三重载装饰器把用户函数追踪成 `Ops.CALL`，梯度规则集中在 gradient.py 的函数表——微分是"对图的变换"而非"节点的方法"，与 03 篇 PatternMatcher 哲学一致。

## 六、新人提示

1. 先读 `mixin/dtype.py:8-16` 的三个抽象点，再读 elementwise.py 的 `_binop` 链，塔就通了；不要从 op.py 2022 行开始啃。
2. 找"Ops 枚举定义"时会撞到两个文件：词表在 `uop/__init__.py`（142 行），引擎在 `uop/ops.py`（1920 行）——ONBOARDING 勘误钉过这条，`uop/__init__.py:13` 才是 `class Ops(FastEnum)`。
3. mixin docstring 里嵌着 `python exec="true"` 的 doctest 块（dtype.py:22 起），是 mkdocs 构建时真实执行的示例——读代码时它们是最好的用法样例。
4. 改塔内方法时记住它同时改变 Tensor 和 UOp 的行为；只在 Tensor 端生效的 API 应写在 tensor.py 而非 mixin。
5. 想验证"双塔"，最快的实验：`python -c "from tinygrad.uop.ops import UOp; u=UOp.const(3)+1; print(type(u), u.dtype)"`——返回值类型仍是 UOp，加法走的就是 ElementwiseMixin。

---
*understand 流水线 explain 工人 · 核心链路组 1/6 · 2026-11-17*
