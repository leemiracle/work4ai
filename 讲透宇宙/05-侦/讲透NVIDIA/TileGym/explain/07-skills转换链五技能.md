# 07 · skills 转换链五技能：cuTile→Triton→Julia→Rust 的四语言互转体系

## 角色定位

`skills/` 目录是 TileGym 面向 AI agent 的「可加载专业知识」层，九个技能中五个构成一条完整的语言转换链：`tilegym-cutile-python`（本体语言，SKILL.md 350 行）→ `tilegym-converting-cutile-to-triton`（213 行）→ `tilegym-converting-cutile-to-julia`（114 行）→ `tilegym-converting-cutile-triton-to-cutile-rs`（308 行），外加 `tilegym-adding-cutile-kernel`（276 行）负责把成果注册回 TileGym 仓。这条链让同一份 kernel 资产在 Python DSL、Triton、Julia、Rust 四个生态间流动，是本仓「agent-first」设计——把专家经验编码成 agent 可执行工作流而非人类文档——的集中展示。仓库通过 `.agents/skills` 与 `.claude/skills` 两个符号链接（均指向 `../skills`）让任意 agent harness 直接发现它们；每个技能还带 `skill-card.md`（NVIDIA 统一风险声明卡）与 `evals/evals.json` 回归问答集（cutile-python 3 题、c2t 5 题）。

## 内部结构（带行号）

五技能呈三种递进形态：

1. **cutile-python 是「母技能」**。Step 0 强制先搜样例（SKILL.md:138-143）：先搜 `src/tilegym/ops/cutile/`，无匹配再搜随包 `examples/`（补 conv/pooling/scan/GEMV/split-k）。安装上下文双轨（:55-57）：仓内 checkout 直用，仓外则 clone 到 `${TILEGYM_SKILL_CACHE_DIR:-~/.cache/tilegym}/TileGym`。复杂度分诊（:105-118）：单 kernel 走 Steps 0-6 简单流；3+ 算子/多 `nn.Module` 层/核间依赖则进 Deep Agent Orchestration（:120-128），主 agent 只当编排者，管线为 Op Tracer→Analyzer→Kernel Agents(并行)→Composer。四条硬规则（:276-284）：forward 纯 cuTile 路径（禁 `nn.*`/`F.*` 计算调用）、tile 索引而非元素索引、tile 维度必须 2 的幂、常量必须 `ct.Constant[int]` 注解。Validation Loop 强制真跑代码（:206-237），错误速查表给 `TypeError: missing Constant annotation` 等四类修法（:257-262）。
2. **两个单向转换器是「检查门体系」**。c2t（cutile→triton）以 Pre-flight grep 开局（SKILL.md:66-82：`grep "@ct\.kernel"` 数 kernel、`ct.load|ct.store` 判 TMA、`transpose` 触发双 kernel 模式）；Step 4b 立铁律——2D+ block 形状访存必须 `tl.make_tensor_descriptor`（TMA），裸 `tl.load(ptr+offs,mask)` 是最大回归源（:40、:95、:106）；收尾 4 道强制门（:179-205）：pytest 0 fail、TMA grep 验证、性能 `Triton TFLOPS >= 0.8 * cuTile`（:196）、结果记录表。文首还有个细节：Markdown 里用 Unicode 全角括号写 `kernel［grid］` 防链接检查器误解析（:26）。julia 转换器则强调 Julia 子项目 standalone 无 Python 桥（SKILL.md:28-29），ground-truth 是 `julia/kernels/{add,matmul,softmax}.jl`（:31-45），Top 5 陷阱表（:64-71）如 `ct.full()` 不存在用 `fill()`、tile 上 `max(a,b)` 必须广播 `max.`，环境门槛 CUDA 13.1+ 与 Blackwell CC 10+（:112-114）。
3. **cutile-rs 转换器是「多 agent 编排器」**。它是五个技能里唯一把 skill 写成状态机的：orchestrator 只做路由不写码（SKILL.md:16、:293-307 STOP List 禁止其内联跑 cargo/pytest/编辑文件）；Agent A→B→D→E 主链 + C 诊断 + F 残差分析的 VERDICT 路由表（:156-201），device/host 职责切分是分叉根因——B 只写 kernel.rs，D 独占 ffi.rs/.so/wrapper/正确性（:148-153）；每字母重生上限 A1/B2/C1/D2/E2/F1（:216-227）；纯机械的 `<VALIDATOR_OUTPUT>` 验收门（:229-240）；两条 worked example 代表两族模板——softmax 裸指针 launch 与 bmm tiled-output（`partition_full_mut`，禁 `&mut Tensor`）（:281-291）。开头的安全规则颇具工程味：禁止在 Bash 里拼出 `rm -rf` 字面量，清场用 `mkdir -p X && find X -mindepth 1 -delete`（:14）。
4. **adding-cutile-kernel 是「回路闭合器」**：六步清单（SKILL.md:30-39）从 `ops.py` 的 `@dispatch` 单入口（:47-68）、`@register_impl("my_op", backend="cutile")`（:98）、到最易漏的 Step 3——`ops/cutile/__init__.py` 不注册则后端永不加载（:110-128）；测试铁律「永远从 `tilegym.ops` import，绝不从 `tilegym.ops.cutile.my_op`」（:134）。

## 外部连接

向内依赖 `src/tilegym/ops/`（样例库与注册点）、`julia/` 子项目、`tests/ops/`、`tests/benchmark/`；c2t 的性能门直接调用 `cd tests/benchmark && python bench_{op}.py`（SKILL.md:195）；julia 技能绑定 `julia/Project.toml` 的 `[compat] julia` 版本（:98-104）；cutile-rs 技能读写 `$CUTILE_KERNEL_OUT_ROOT/{kernel_name}/` 工件树并最终改 `src/tilegym/ops/cutile_rs/__init__.py` 与 `backend/selector.py`（:93）。向外锚定官方文档 `docs.nvidia.com/cuda/cutile-python`（cutile-python SKILL.md:41）与 julialang.org 安装源（julia SKILL.md:98）。adding 技能的 benchmark 模板依赖 `triton.testing.Benchmark/perf_report/do_bench` 三件套（:230-254）。

## 数据流

转换链的典型数据流：PyTorch 参考实现 → cutile-python 产出单文件 `composed_foo.py`（含 kernel+验证+测试，强制写 CWD、skill 目录只读、禁源引用注释，SKILL.md:296-302）→ c2t 按 api-mapping 逐算子翻译并跑 4 门 → 需要生态落地时 adding 技能把 op 注册回 dispatch 表获得 pytest+bench 位 → 需要性能考古时 cutile-rs 技能把 Triton-TileIR 转成 Rust 并产出 MLIR IR diff 报告 → julia 侧独立在 `julia/kernels/` 落地并跑 Julia 原生 Test。cutile-rs 管线内部数据流最复杂：A 产出 reference MLIR+analysis.json+基线 perf → B 产出 kernel.rs+kernel-only Cargo 工程+host_launch_contract → D 产出 ffi.rs+cdylib .so+wrapper+后端注册 → E 跑 CUPTI 对比 → 失败时 C 读 IR 对产出 `diff_report.md` 带 `owner: host|kernel` 归属行（:207-212）。

## 设计决策

- **门禁外置于信任**：c2t 的 4 道完成门与 cutile-rs 的机械验收门都假设「agent 会宣布完成但可能没验证」，用 grep/exit code 这类不可伪造信号做闸（c2t SKILL.md:179-205；rs SKILL.md:229-240）。
- **回归量化先行**：把「慢 10-50×」「TMA 缺失 5-20×」写进 description 与 checklist，让 agent 在 benchmark 前就自查高危模式（c2t SKILL.md:127-135）。
- **检查表即状态机**：cutile-rs 用单行 VERDICT + 路由表替代自由文本判断，明言「不从散文推断修复」（:146），并有 `SOFT_VALIDATOR_MISSING` 降级路径防格式主义重试风暴（:236）。
- **Step 0 文件集按 agent 裁剪**：B 读转换文档、D 只读 ffi 模板与待改文件（:43-104），对抗「子 agent 上下文灌满通用参考」的浪费。
- **双安装上下文**：技能既能在仓内运行也能被外部安装者缓存 clone 使用（cutile-python SKILL.md:55-59），这是 skills 作为可分发产品而非仓内脚本的定位。

## 新人提示

读这组技能建议顺序：cutile-python 的 Critical Requirements 与 Validation Loop（SKILL.md:274-302）是全链共同语言；然后按你关心的语言读对应转换器的 checklist 而非全文。踩坑高发区：c2t 忘 TMA（门 2 直接打回）、julia 的 1-indexed/列主序双差异（critical-rules 17 条）、cutile-rs 把 host 故障误路由给 B（路由表明确 ffi.rs 永远 D 所有，:262）。注意 c2t 与 adding 的命名差异：前者产出文件放 `translations/` 与 `references/` 约定位置（file-structure.md），后者必须改动仓内五个注册点。skill-card.md 是 NVIDIA 技能市场元数据（含风险声明），不影响执行逻辑，可后读。
