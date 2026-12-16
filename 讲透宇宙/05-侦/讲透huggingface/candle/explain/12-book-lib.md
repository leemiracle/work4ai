# 12 · candle-book/src/lib.rs —— 不是库的库：mdBook 代码宿主（205 行）

## ① 角色定位

candle-book 是 mdBook 文档站（book.toml 标题 "Candle Documentation"，作者 Nicolas Patri），而 lib.rs 是它的**代码抽片段仓库**：整个文件被 `#[cfg(test)]` 包裹（:1-5），只在 `cargo test` 时编译——它的存在不是为了被依赖，而是让书里的代码块**先被编译器验证、再被 mdBook 按锚点抽进 markdown**。这解决了技术写作的经典死局："文档示例代码无人编译必然腐烂"。锚语法是 `// ANCHOR: book_hub_1` … `// ANCHOR_END: book_hub_1`（:14/:25），书侧用 `{{#include ../lib.rs:book_training_3}}`（training/mnist.md:6 实证）引用。同目录 simplified.rs（6 个锚标记）是第二宿主。图谱 L16 层（测试与文档），tour 步 16。

## ② 内部结构

205 行四块：

1. **模块声明（:1-2）**：`#[cfg(test)] pub mod simplified;`——第二个锚宿主。
2. **book_hub_1（:12-27）**：#[tokio::test] 异步下载 bert-base-uncased 权重（HFClient 新 API + split_id），锚内代码演示 `candle::safetensors::load`；锚外 assert weights.len()==206（:26）——bert 的张量数作为活体校验。注释 :10 注明在等 mdBook PR#1856（锚机制的已知缺陷跟踪）。
3. **book_hub_2/3（:29-110）**：hub_2 是同步版+mmap 变体（:44-46 Mmap→load_buffer）；hub_3 最有料——safetensors **分片读取**教学：SafeTensors::deserialize 拿 view，按 rank/world_size 手工切 [start..stop]（:79-96），`Tensor::from_raw_buffer` 零头重组，演示张量并行（TP）的权重切分原理。注意 :51-53 **测试本体被注释掉**，但锚块包在裸 `{}`（:54-110）里仍参与编译——"编译通过但不作为测试跑"（网络依赖+断言重），这是锚宿主对 CI 的妥协。
4. **book_training_1/2/3（:112-204）**：`#[allow(unused)] fn book_training_1`（:112-114）——**根本不是 #[test]**，纯死函数专职当锚：1=hf_hub 下载 mnist parquet（:116-134），2=遍历 parquet 行列（:137-143），3=完整预处理管线（parquet→image::load_from_memory→luma8→Tensor 归一化 /255→candle_datasets::vision::Dataset 组装 :148-198）。尾部 assert 校验 [10000,784]/[60000,784] 形状（:199-202）。

## ③ 外部连接（图谱查证）

出边仅 2 条：candle-core/src/lib.rs（用 Tensor/Device/DType）与 simplified.rs。入边 3 条：Cargo.toml（crate 配置）、training/mnist.md 与 training/training.md（两个引用锚的文档页）。真实引用面比图谱宽：所有 `{{#include ../lib.rs:*}}` 的 markdown 都是其消费者（mdBook 的 include 是文本预处理，图谱静态分析看不见）。依赖面值得注意的是 hf_hub（新版 HFClient API——本文件是仓内最早跟进新 hub API 的代码之一）、parquet、image、tokio——candle-book 的 dev-dependencies 是文档示例的"存在证明"。

## ④ 数据流：一段书文如何诞生与保鲜

1. **写作期**：作者在 guide/*.md 写概念，遇到代码不内联，改为在 lib.rs 加锚块。
2. **编译验证**：`cargo test -p candle-book`（book_hub_1/2 真跑、hub_3 只编译）——hub API 改名、Tensor 构造签名变化会在 CI 第一时间打爆文档。
3. **抽片段**：mdBook 构建（book.toml 无特殊配置，标准 include 语法）把锚区间文本注入页面——读者看到的 mnist.md 第 6 行就是 lib.rs:148-198 的 verbatim。
4. **反哺闭环**：本书示例同时是 API 迁移的试金石——hub_hub_1 的 HFClient/split_id 新写法（:15-22）一旦 HF 官方 API 再变，最先红的是这里而不是任何示例仓。

生命周期视角：lib.rs 与 ONBOARDING 揭示的两处"文档债"同源——src/apps/ 与 src/cuda/ 共 **7 个文件全部 1 行占位**（apps/{README,desktop,rest,wasm}.md + cuda/{README,writing,porting}.md，实测 wc -l 全为 1，比 ONBOARDING 记的"六文件"多一处——口径按目录分集合计 7）——占位章节没等到锚块填充，而 src/inference/cuda/ 与 src/cuda/ 两目录 diff 完全相同（死副本实证）：改 CUDA 文档只改 src/cuda/。

## ⑤ 设计决策（Rust 惯用法权衡）

**cfg(test) 宿主 crate**：让"文档代码"享有与生产代码同级的编译保证，却不向任何下游发布——这是 Rust 社区 mdBook 工程的成熟模式（对照 rust-embedded/book 等）。代价：读者在书里看到的是片段，失去完整上下文（imports 在锚外，如 :56-61 的 use 簇其实也在锚内特意包进去了——锚边界选取本身是门学问：hub_3 把 use 语句含进锚（:55-62），保证片段自洽可复制）。

**#[rustfmt::skip] 护体**（:11/:29/:113）：锚内代码缩进要配合 markdown 嵌套层级（测试函数内再缩进），rustfmt 会破坏精心排的缩进——skip 属性锁住格式，是"机器格式化"与"人眼排版"的停战协议。

**死函数当锚**（:112-114）：book_training_1 不加 #[test]——mnist 下载+全量预处理要分钟级且依赖外网，做成测试会拖垮 CI；但保留 fn 形态让 cargo 仍编译它（比注释掉强）。三种状态（真测试/编译不跑/死函数）构成文档代码的分级保鲜体系。

**断言即校准**：206 个张量（:26）、[192,768] 切片形状（:108）、mnist 六万/一万样本数（:199-202）——文档示例的 assert 是对上游数据格式的活体监控，bert 权重结构变化会先红这里。

## ⑥ 新人提示

- **坑：别在正式代码里 use candle_book**。它是纯文档 crate，cfg(test) 意味着非测试编译产不出任何符号。
- **坑：改 lib.rs 锚内代码必须同步意识到书页会变**——锚边界（ANCHOR/ANCHOR_END 配对，本文件 12 个标记=6 块）移动会静默改变 markdown 引用范围；改前先 grep 哪些 md include 了这个锚。
- **勘误三连（ONBOARDING 第 8 条的细化）**：①apps+cuda 占位文件实测 7 个非 6 个；②inference/cuda 是 cuda 的完整死副本（改文档去 src/cuda/）；③hub_3 测试被注释（:51-53）但锚仍编译——CI 不跑它，示例可能"编译过但运行过时"。
- 学习路径：book 的 guide/ 与 training/ 是实文（SUMMARY.md 为目录），比 README 深入；simplified.rs（6 锚）是简化模型示例，配合 guide 阅读最佳。
- 想给书贡献代码示例：在 lib.rs 加锚块 → cargo test 过 → md 里 include → 本地 `mdbook serve` 验证渲染，三步缺一不可。
