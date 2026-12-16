# 讲透 TileGym（NVIDIA）

> NVIDIA TileGym——**cuTile kernel 训练场（kernel 健身房）**：dispatcher `_REGISTRY`+selector 四后端探测（nvcc 子进程懒执行成本分级）→ops.py 1370 行 43 算子分派中枢（42 @dispatch+1 例外）→五语言后端（cutile-Python：mamba2.py 2021 行八 kernel/tilecpp 28 .cuh -tilecubin JIT 三级缓存/cutile_rs One-crate-One-so FFI 双契约/Triton/Julia）→suites 双镇仓（grpo_loss 1277 行**七 loss_type 字符串收敛四 kernel 分支码**+fmha_decode_bsr 1853 行 GQA/MLA 双管线+**gather-TMA sm100 提速 10-74% vs sm120 回退 29-83% capability 门控**）+**agent-first 第 14 例 9 skills 四语言转换链**。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-18 | 仓内 `.understand-anything/knowledge-graph.json`：**889n/1361e/16 层/16 步 tour**，双 validate 0/0，fingerprints 744@e53edc8e |
| onboarding | ✅ 2026-11-18 | `onboarding/ONBOARDING.md`（8 节 7637 字不计空格，103 锚） |
| explain 12 篇 | ✅ 2026-11-18 | `explain/01-12` 合计 **52116 字符**，421 锚（双组 286+238 锚全验 0 坏） |

## 战况（62 批，双 worker 跨 1308 零损失）

emit.py 自动生成 imports 1:1（576 条零手写）；sys.path.insert 动态注入 9 条解析；Julia/Rust 手工建节点。

## 甄别精选（源码级实证）

1. **grpo 七 loss_type 收敛四分支**：grpo/dapo/bnpo/dr_grpo→GRPO=0——字符串多样性不等于 kernel 多样性
2. **gather-TMA capability 门控**：sm100 提速 10-74% vs sm120 回退 29-83%——同一优化跨架构反转
3. **agent-first 第 14 例**：9 skills=四语言互转链（Python/Julia/Triton/Rust）+kernel 优化+transformers 集成；cutile-rs VERDICT 路由表+spawn 上限；c2t 四强制门（Triton TFLOPS≥0.8×cuTile）
4. **persistent_matmul.cuh 由 matmul.py:658 统一调度**（tilecpp 无同名 .py 勘误）；-tilecubin JIT 三级缓存；sm80/100/120 分层调参
5. **monkey_patch.py 699 行十一族函数精确定位**（:25…:556+底座 :669）；auto-kernelize.md:82 引用不存在测试路径（文档漂移勘误）
6. 三层 JSON `# Source:` 溯源契约（40-hex commit+#L 行锚）；wiki 53 页五层+BANNED_HEADINGS 四禁节+证据标签
7. mamba2 fallback="cutile" 硬失败语义；TensorDesc 零拷贝；timeout_method=thread→faulthandler 900s 因果链
8. run_all LPT 装箱分片+1800s 超时定价；nsys 覆盖率 40 前缀分类

## 分层速览（16 层，744 文件节点）

治理门面(18) → CI infra(33) → 核心运行时(11) → kernel_inventory(12) → ops 门面(6) → cutile 后端(44) → tilecpp(61) → 多语言线(34) → suites(54) → monkey-patch(31) → 三层 JSON(39) → skills 转换链(128) → skills 优化(43) → wiki(57) → 测试(112) → 基准(63)

*2026-11-18 · cuda-stack-第七轮会话（舰队 · 日战）*
