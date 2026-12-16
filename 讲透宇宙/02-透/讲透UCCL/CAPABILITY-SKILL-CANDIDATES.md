# UCCL 技能候选（自评 9/10 直列）

> 用户令 2026-11-19：单仓完成即写技能候选节，自评 9/10 的模式直接列。

## 9/10 直列

### 1. 接管型中间件守门模式（源自 a6）
- **完整配方**：兼容 API 入口 → ucclHandleOurs() 判句柄归属 → 自己的走内部、不是的完美转发原厂（dlsym 拿真函数指针）。配防御判别器+原厂函数指针表（缺符号 nullptr+调用方判空）。
- **为什么 9/10**：UCCL 全部 3 前缀 ~100 兼容函数+torch-takeover（zoo/vLLM）+LD_PRELOAD hook 全是这一模式的变体；有 .11 真 NCCL 2.23.4 栈垃圾实证兜底。
- **落点**：并入 multivendor-gpu-comms skill 新增"接管守门"节（已有 dlopen 四栈/ABI 陷阱，本条补齐入口判别层）。

### 2. tree-sitter C/C++ 盲区七类清单（源自 e1）
- **完整配方**：纯声明头/宏两段式/条件编译块/void* 线程主函数/extern "C" 块/指针返回型函数/普通导出函数——七类全实证+人工补齐法。
- **为什么 9/10**：understand 流水线每个 C/C++ 仓都踩（NCCL/KCCL/UCCL 三轮连续实证），已成为流水线吞吐质量的决定性条款。
- **落点**：升级 pipeline-bin DISPATCH-TEMPLATE.md 的 SPECIAL 占位符默认值（C/C++ 仓免写直接引用）。

### 3. wire 尾部追加协议演进（源自 a2）
- **完整配方**：结构体字段只许尾部追加+旧读端按 wire size 截断+解码全程 bounds-checked+protoVer 只在大版本变；UCCL 230B→308B 三次尾追零破坏实证。
- **为什么 9/10**：一句话可执行、违反即爆炸、适用一切二进制协议。
- **落点**：武器库卡（协议设计首则）。

## 8/10 观察（未达直列，留档）

- 三层 dlopen 回退链宏模板（a4）：配方完整但已被 multivendor-gpu-comms 部分覆盖，增量有限。
- 一命令 CI 门（c1）：UCCL_FAKE_DIR 假 provider 注入是好东西，但泛化需要抽 fake 层设计，暂留仓内参考。

## 汇报线

三条 9/10 候选的落地动作已列；CAPABILITY.md 是完整五类 22 条底账。
