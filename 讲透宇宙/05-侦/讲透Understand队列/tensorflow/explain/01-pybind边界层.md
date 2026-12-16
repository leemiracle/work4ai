# 01 · pybind 边界层：TF Python 与 C++ 内核之间的 25 行门面与 41 个真身

## 角色定位

任何 `import tensorflow as tf` 的第一毫秒都归这一层管：把 C++ 编译出的 `.so` 扩展模块挂进 Python 解释器。本仓的 pybind 面有个著名的反直觉结构：名为 `pywrap_tensorflow_internal.cc` 的"总入口"只有 **25 行**（`grep -c ""` 现场计数），`PYBIND11_MODULE(_pywrap_tensorflow_internal, m, pybind11::mod_gil_not_used())` 在 pywrap_tensorflow_internal.cc:22，模块体只注册一个依赖检查符号 `pywrap_library_dependency_symbol`（pywrap_tensorflow_internal.cc:23-24）。真正的算子/上下文/监控绑定**不在同名文件里**，而是分散在 41 个 `*_wrapper.cc` 单元（现场 `find` 计数），最大的 `tfe_wrapper.cc`（2035 行）持有 `PYBIND11_MODULE(_pywrap_tfe, m)`（tfe_wrapper.cc:671）与一串 `PYBIND11_MAKE_OPAQUE(TFE_Executor)`、`TFE_ContextOptions`、`TFE_Monitoring*` 声明（tfe_wrapper.cc:70-79）。找绑定实现按 `*_wrapper.cc` 搜，别被 `pywrap_tensorflow_internal` 名字骗去翻空壳。

## 内部结构

**三层装配**：

1. **25 行壳**（pywrap_tensorflow_internal.cc）。存在理由写在注释里："This logic allows Python to import _pywrap_tensorflow_internal.so ... It is required in opensource only"（pywrap_tensorflow_internal.cc:19-21）。Bazel 的 `py_extension` 没有开源等价物，开源侧必须靠 pybind 显式暴露 `PyInit` 符号；第三参数 `pybind11::mod_gil_not_used()`（pywrap_tensorflow_internal.cc:22）标记模块在 free-threaded 构建下不依赖 GIL。2. **Python 装载器**（tensorflow/python/pywrap_tensorflow.py，自述 "A Python wrapper that loads _pywrap_tensorflow_internal.so"，pywrap_tensorflow.py:15）。装载前做 dlopen 旗标手术：优先 import `pywrap_dlopen_global_flags`（pywrap_tensorflow.py:45-48），否则在支持 `setdlopenflags` 的平台强制 `RTLD_LOCAL`（pywrap_tensorflow.py:52-64，注释点明 macOS 非 0 默认、Linux 是 no-op）；随后 `from tensorflow.python._pywrap_tensorflow_internal import *`（pywrap_tensorflow.py:68），`finally` 无条件恢复旗标（pywrap_tensorflow.py:77-86），Windows 失败接 `windows_lib_diagnostics`（pywrap_tensorflow.py:88-91）。
3. **fast_module_type：手搓 PyTypeObject 的性能外挂**（tensorflow/python/util/fast_module_type.cc，447 行）。`tf.*` 巨型命名空间的属性查找慢，TF 造了一个继承 `PyModule_Type` 的自定义模块类型：`FastModuleObject` 在模块对象尾部挂 `absl::flat_hash_map` 属性缓存 + 两个回调指针 + 一把 `absl::Mutex`（fast_module_type.cc:40-57）；查找路径 `FastTpGetattro` 先查缓存（fast_module_type.cc:271-282），miss 再走回调 `cb_getattribute`，最后兜底 `PyModule_Type.tp_getattro`（fast_module_type.cc:292-297）。类型对象是手写 lambda 初始化的 `PyTypeObject`（fast_module_type.cc:345-358），`tp_basicsize = sizeof(FastModuleObject)`（fast_module_type.cc:348），`tp_flags` 含 `BASETYPE | HAVE_GC`（fast_module_type.cc:352）；`PYBIND11_MODULE(fast_module_type, m)` 里才接 `tp_base` 并装 `tp_setattro`（fast_module_type.cc:380-382）。最凶险的是 `PY_MODULE_TYPE_TP_BASIC_SIZE`：free-threaded 构建（`Py_GIL_DISABLED`）取 **80**（注释 "Under Python 3.13t"），常规取 **56**（fast_module_type.cc:34-38），构造时 `DCHECK_EQ(PY_MODULE_TYPE_TP_BASIC_SIZE, PyModule_Type.tp_basicsize)` 硬校验（fast_module_type.cc:61）——CPython 私有结构体 `PyModuleObject` 布局一变，这里就是第一现场。配套线程检查也分叉：`DCheckPyGilState` 在 `Py_GIL_DISABLED` 下查 `PyThreadState_GetUnchecked()`，否则 `PyGILState_Check()`（lib/core/py_util.h:35-43）。Python 消费端在 util/module_wrapper.py:26。

## 外部连接

- **构建规则**：`tf_python_pybind_extension_opensource` 定义在 tensorflow.bzl:3503，签名带 `enable_stub_generation = False` 默认值（tensorflow.bzl:3515）与 `pytype_srcs = []`（tensorflow.bzl:3518）；对外别名 `tf_python_pybind_extension = pybind_extension if use_pywrap_rules() else ..._opensource`（tensorflow.bzl:3557-3558）。
- **pyi stubs 滤网**：python 树下 74 个 `.pyi` 桩（现场 `find | wc -l`）。典型接线如 tensorflow/python/BUILD:499 的 `enable_stub_generation = True` 配 `pytype_srcs = ["_pywrap_tfcompile.pyi"]`（BUILD:500-502）。但 OSS 侧**显式丢弃类型检查**：`pytype.default.bzl:23-25` 的 `pytype_library` 把 `pytype_deps`/`pytype_srcs` 赋给下划线变量扔掉（`_ = (pytype_deps, pytype_srcs)  # @unused`，pytype.default.bzl:24），退化为普通 `py_library`；tensorflow.bzl:2736-2739 同名规则注释更直白："Types not enforced in OSS"（tensorflow.bzl:2737）。pyi 只在 Google 内部强校验，开源侧仅作 IDE 提示。
- **反向通道**：`lib/core/py_func.cc`（436 行）实现 C++ 调 Python 回调的注册表，Python 侧在 script_ops.py:296 把蹦床灌进 C++（详见第 6 篇）。

## 数据流

`import tensorflow` 的时序：`tensorflow/python/__init__.py` 链条触发 pywrap_tensorflow.py → dlopen 旗标设置（:45-64）→ `_pywrap_tensorflow_internal` 扩展加载（:68）→ 25 行壳的 `PyInit` 注册依赖检查符号 → 旗标恢复（:83-86）→ 各子系统按需 import 各自的 `_pywrap_tfe`、`_pywrap_utils` 等扩展。运行期属性流量走 fast_module_type：`tf.nn.relu` 这类查找先撞 `attr_map` 缓存（hash 命中直接 `Py_INCREF` 返回，fast_module_type.cc:277-281），miss 才进 Python 层 `__getattr__` 兜底（module_wrapper.py 的 deprecation 警告与改名逻辑都在这条慢路径上）。写操作 `tp_setattro` 同步维护缓存（fast_module_type.cc:382 起），GC 经 `FastModule_traverse` 防泄漏（fast_module_type.cc:71-87）。

## 设计决策

- **为什么壳与真身分离**：开源/内部双构建形态不同，内部用 Google 的 py_extension 机制不需要显式 `PyInit`，壳"required in opensource only"（pywrap_tensorflow_internal.cc:20-21）。把这 25 行当成"TF 绑定总入口"是新人第一大误读。
- **为什么手搓 PyTypeObject**：要对模块对象内存布局做手术（尾部追加字段），官方没有稳定 API；`opaque_base_fields` 用 `std::array<char, 80|56>` 占位而非真继承（fast_module_type.cc:40-43），就是让 `reinterpret_cast` 合法。80/56 双常量是 free-threaded 时代（3.13t）的适配成本，意味着**每次 CPython 小版本升级都要人工核对 `PyModule_Type.tp_basicsize`**。
- **为什么 pyi 在 OSS 不生效**：stub 生成依赖内部 pytype 工具链，OSS 保留参数只为 BUILD 双向兼容——"滤网"是刻意的，不是坏掉了。锁同理服务 free-threaded：`attr_map` 用 `absl::Mutex` 保护（fast_module_type.cc:45）。

## 新人提示

1. 找某个 `tf.` 符号的 C++ 实现：`grep -rn "PYBIND11_MODULE" tensorflow/python --include="*_wrapper.cc"` 按模块名定位；`pywrap_tensorflow_internal.cc` 里没有业务绑定。
2. pyi 桩与实际签名可能漂移（OSS 不校验），签名疑问以 wrapper.cc 的 `def(...)` 注册为准。
3. 遇到 `DCHECK_EQ(PY_MODULE_TYPE_TP_BASIC_SIZE, PyModule_Type.tp_basicsize)` 崩溃，先怀疑 CPython 版本布局变化而非自己的代码。
4. 调 dlopen 符号冲突（RTLD_GLOBAL 污染）时，入口在 pywrap_tensorflow.py:45-64 的旗标舞蹈，别去改 C++。
5. 本图谱裁掉了 `tensorflow/core/` 与 `tensorflow/c/`：wrapper.cc 背后的 C++ 实现体回磁盘原树读。
