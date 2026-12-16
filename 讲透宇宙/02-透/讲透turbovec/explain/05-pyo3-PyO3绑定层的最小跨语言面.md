# 05 · turbovec-python/src/lib.rs——PyO3 绑定层的最小跨语言面

## 角色定位

这个 377 行的文件是 Rust 核心与 Python 生态之间唯一的桥：把 TurboQuantIndex 与 IdMapIndex 包成 Python 类，处理 numpy 数组进出与错误翻译。它的存在感刻意压到最低——没有业务逻辑，只有类型转换与签名适配，一切语义都在核心 crate。

## 内部结构

两个 `#[pyclass]`：TurboQuantIndex（`lib.rs:11`）与 IdMapIndex（`lib.rs:172`），各自一个 `#[pymethods]` 块（`:16/:177`）。方法面一一对应 Rust 侧：new（`:24/:184`，dim 可 None 支持惰性）、add/add_with_ids（`:33/:199`）、search（`:50/:231`，返回 (scores, ids) 元组）、write/load（`:103/:110` 与 `:323/:332`，load 是 classmethod 风格 _cls 构造）、prepare（`:120/:318`）、swap_remove（`:131`）、remove（`:216`）、contains/`__contains__`（`:314/:356`）、`__len__`/`__repr__`（`:141/:145`）、dim/bit_width 属性（`:162/:167` 与 `:363/:368`）。文件收尾 `_turbovec` 模块注册函数（`:374`）。顶部 not_contiguous_err 辅助（`:5`）处理非连续 numpy 数组。**注意两个 pyclass 的同名方法（new/search/load/prepare/`__len__`/`__repr__`/dim/bit_width）在 PyO3 宏展开后靠 #2 后缀消歧**——符号表里 search#2 不是重载，是第二个类的同名方法。

## 外部连接

下游链条清晰：本文件 → `python/turbovec/__init__.py`（3 行，仅重导出两个类，`__all__` 收口公开面）→ 四个适配器（langchain/llama_index/haystack/agno 全部 depends_on 本文件的绑定类）→ 267 项 pytest。构建链：`turbovec-python/Cargo.toml` 定 crate-type=cdylib、lib 名 `_turbovec`，以 turbovec-core 别名依赖核心 crate（版本解耦核心 0.8.1 vs Python 包 0.7.1）；build.rs（`turbovec-python/build.rs`）调 pyo3_build_config 注入平台链接参数（macOS 等）。

## 数据流

写入：Python 侧 numpy 2D f32 数组 → PyReadonlyArray2<f32> 零拷贝借用 → Rust &lt;[f32]&gt; → add_2d。检索：查询数组 → 绑定层取行指针 → search → Rust 元组 → 重组为 Python (list[float], list[int])。错误：AddError/ConstructError → PyValueError（带结构化消息），Rust panic 由 PyO3 默认转 SystemError 路径。IO：write/load 直接转发路径字符串。

## 设计决策

- **手写绑定而非 pyo3-stubs/生成器**：两个类十几个方法，手写比生成器依赖更可控，且能精确控制数组语义；
- **list 返回而非 numpy 返回**：检索结果 (scores, indices) 返回 Python list——top-k 的 k 通常很小，list 构造成本低于 numpy 数组头，适配器层再按需转；
- **dim: Option&lt;usize&gt; 暴露惰性语义**：Python 侧 index.dim() 返回 None 表示未锁维，与 Rust dim_opt 对齐——适配器用它实现"首加推断维度"；
- **#[pyo3(signature)] 显式签名**：所有带默认值/Option 的方法显式写签名，避免 PyO3 老版本的参数猜测问题，也保证 stub 可生成。

## 新人提示

改绑定时跑 test_index.py（25 项）+ test_id_map.py（16 项）+ test_filtering.py（14 项）。三个高频坑：①numpy 数组必须 C-连续且 dtype=float32，传错会走 not_contiguous_err/PyValueError 路径——测试里专门有错 dtype 用例；②方法名与 Rust 侧对不上时先查 #2 后缀消歧，别以为符号丢了；③`__repr__` 里输出了 dim/bit_width/n_vectors 摘要，测试依赖这个格式做断言（"参数上报"用例），改格式要先改测试。Python 版本支持 >=3.9（pyproject.toml），用新语法（match 等）前先想清楚。
