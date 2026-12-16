# 01 · core 数据模型层：definition / solution / workload 三层契约

> 路径均在 src/sol_execbench/core/data/ 下；docs/{definition,solution,workload,trace}.md 是对应的 schema 文档。

## 角色定位

这是整个评测框架的「宪法层」：把一道 kernel 题拆成**题面（Definition）/答卷（Solution）/一次考试（Workload）/成绩单（Trace）**四个正交 Pydantic v2 模型。所有上层（CLI、driver 模板、数据集脚本）只通过这四个类型交换信息；schema 级校验让非法数据在构造期就报错，而不是跑到 GPU 上才炸。Definition 的 docstring 自述为 kernel 开发的 single source of truth（definition.py:137-143）。

## 内部结构（带行号）

**Definition**（definition.py:136）：
- 轴体系三分类：AxisConst 编译期定值（definition.py:35-48）、AxisVar 运行时由输入张量维度绑定（definition.py:51-62）、AxisExpr 数学表达式（definition.py:65-78，支持 `+ - * / // % **` 与括号）；表达式经 shapes.py:35 的 `resolve_shape_expression` 求值——它用 ast.parse(mode='eval')+节点类型查表（shapes.py:19-34 的 _BIN_OPS/_UNARY_OPS）替代 eval，Call/Attribute/Subscript 等节点直接 TypeError（shapes.py:70-71），这是安全求值底座。
- TensorSpec：shape 为轴名列表、None 表示标量，纯数字轴名内联放行（definition.py:117-130、definition.py:326-327）。
- reference 三重校验链：①ast.parse 语法+顶层 run 存在（definition.py:169-191）；②run() 参数名与 inputs 键**数量、顺序、名字**逐一匹配（definition.py:193-247，posonlyargs 也计入 definition.py:226-228）；③custom_inputs_entrypoint 必须是 reference 里真实定义的顶层函数（definition.py:249-279）。另有输入名不得撞轴（definition.py:281-293）、输入输出名不重叠（definition.py:295-306）、张量引用的轴必须已定义（definition.py:308-336）。
- 派生管线：cached_property 缓存 const/var/expr 轴分类（definition.py:343-378）；get_axes_values 从实际输入 shape 反推 var 轴值并检查跨张量一致性（definition.py:380-426，冲突即 ValueError definition.py:412-417）；get_resolved_axes_values 解析 expr 轴（definition.py:446-463）；torch_input/output_dtypes 惰性转 torch dtype（definition.py:555-575）。

**Solution**（solution.py:234）：SupportedLanguages 九语言枚举——Python 侧 pytorch/triton/cute_dsl/cutile/cudnn_frontend、C++ 侧 cutlass/cudnn/cublas/cuda_cpp（solution.py:28-54）；SupportedHardware 仅 B200/LOCAL（solution.py:57-66）。BuildSpec（solution.py:131-156）：entry_point 必须 `{file}::{function}` 且 `::` 恰一个（solution.py:158-172）；Python 与 C++ 语言禁止混用且入口后缀须匹配 .py/.cu 等（solution.py:174-231）；destination_passing_style 默认 true（solution.py:148-151）。SourceFile 拒绝绝对路径与 `..` 穿越（solution.py:95-113）。Solution frozen=True（solution.py:243）+PrivateAttr 哈希缓存（solution.py:246），model_post_init 一次算 SHA1（solution.py:326-328），__hash__/__eq__ 复用（solution.py:346-371）——内容变则哈希变，供构建缓存判定。

**Workload**（workload.py:102）：axes 全 var 轴具体值（workload.py:110）、inputs 四类规格 Random/Scalar/Safetensors/Custom 联合（workload.py:27-77）、uuid 标识；Custom 要求全有或全无（workload.py:120-136）。ToleranceSpec（workload.py:81-99）：max_atol/max_rtol 默认 1e-2、required_matched_ratio 默认 0.99、max_error_cap 硬顶、allow_negative_inf 双侧 -inf 豁免（+inf/NaN 不受此旗影响）。

**Trace**（trace.py:176）：Correctness 带非负校验（trace.py:50-55）；Performance 三指标 ge=0（trace.py:58-70）；EvaluationStatus 九态（trace.py:86-110）；Evaluation 状态机——PASSED 必带 correctness+performance、INCORRECT_NUMERICAL 只带 correctness、其余状态两者皆无（trace.py:133-173）。

## 外部连接

- 上游消费：cli/main.py 四个 loader 直接 `Model(**json.loads(...))`；eval_driver 模板在子进程里重新构造同套模型（eval_driver.py:159-166）。
- 下游依赖：base_model.py 提供 BaseModelWithDocstrings（attribute docstrings 进 JSON schema，base_model.py:25-26）与 NonEmptyString/NonNegativeInt 约束类型；dtypes.py 用 functools.cache 惰性建映射避免导入期依赖 torch（dtypes.py:27-28、dtypes.py:56-57）。
- correctness.py 的 compute_error_stats 消费 ToleranceSpec 判定 exceed（correctness.py:91-149）。

## 数据流

definition.json → Definition（轴/张量/参考代码全量校验）→ 与 workload.jsonl 的 axes 一起经 get_resolved_axes_values 产出具体 shape → io.gen_inputs 按规格造输入；solution.json → Solution（哈希身份）→ driver 决定编译/直跑路径；评测结果按 Evaluation 状态机组装成 Trace JSONL 落盘。命名流转全程保持：inputs/outputs 的键序就是 kernel 接口参数序（definition.py:155-159）。

## 设计决策

1. **reference 内嵌字符串而非外链文件**：definition 单文件自包含，数据集分发只拷一个 JSON；代价是需要 AST 校验兜底，换来「跑不了的题面进不了库」。
2. **Python/C++ 语言互斥**：两种执行路径（import vs 编译 .so）完全不同，混用会让 driver 分派歧义，索性 schema 层禁止（solution.py:204-207）。
3. **frozen+SHA1**：解内容做缓存键是编译缓存复用的前提；frozen 保证哈希不会事后失效。
4. **状态机而非自由字段**：Trace 的 correctness/performance 可空性由 status 决定，下游统计（如 sol_score）不必防御坏组合。
5. 表达式轴用 AST 白名单而非 eval：数据集是外部输入，eval 即远程代码执行面。

## 新人提示

- 写新题先抄 examples/triton/rmsnorm/definition.json 改；reference 的 run() 参数名拼错会在校验器 2 处得到极明确的错误（definition.py:232-245）。
- 想让输入由自己生成：reference 里加函数并把 custom_inputs_entrypoint 指过去，Workload 所有 inputs 都得标 `"type":"custom"`。
- 加新 dtype：dtypes.py 与 DType 枚举（definition.py:81-113）两处都要动，float4_e2m1 会规范化为 torch.float4_e2m1fn_x2。
- 验证模型小工具：`python -c "from sol_execbench.core import Definition; Definition(**__import__('json').load(open('x.json')))"` 无 GPU 也能跑（torch 延迟导入）。
