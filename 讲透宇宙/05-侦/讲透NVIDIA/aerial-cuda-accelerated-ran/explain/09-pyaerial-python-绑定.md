# 09 · pyaerial：Python 绑定、算法层与 CuPy 生态

## 角色定位

pyaerial 是 aerial 栈的 Python 门面，让算法研究者和 notebook 用户不必写 C++ 就能驱动 cuPHY 的 GPU 算力。它分四层：`src/aerial/pycuphy/` 是 pybind11 绑定的薄封装（`__init__.py:18` 只有一句 `from ._pycuphy import *`，把编译产物 `_pycuphy` 扩展模块的符号全部倾倒出来）；`pybind11/` 目录是绑定本体（`pycuphy_channel_est.cpp`、`pycuphy_channel_eq.cpp`、`pycuphy_cfo_ta_est.cpp`、`pycuphy_crc_check.cpp` 等，每个 cuPHY 模块一个翻译单元）；`src/aerial/phy5g/` 是面向用户的算法层（LDPC/PDSCH/PUSCH/SRS/CSI-RS 按协议域分包）；`src/aerial/util/` 提供流管理与数据工具。

绑定层的桥接技巧在 `cuda_array_interface.cpp`——CuPy 数组通过 `__cuda_array_interface__` 协议零拷贝进入 C++ 侧（`srs_channel_estimator.py:223` 的 `pycuphy.CudaArrayComplexFloat(rx_data)` 包装就是消费端）。类型词汇表在 `pycuphy/types.py`（1117 行），把 cuPHY 的 C 结构一一映射成 Python 类。

## 内部结构

### Demapper=ModulationMapper：别名陷阱

`phy5g/algorithms/demapper.py:26` 的 `ModulationMapper` 类是"QAM 调制映射+软解调"二合一：构造时在 GPU 上按 3GPP TS 38.211 Gray 编码生成星象表（`demapper.py:56`），四种阶数的归一化因子分别是 QPSK √2（`:106-113`）、16QAM √10（`:115-123`）、64QAM √42（`:125-133`）、256QAM √170（`:135-145`）。`demap()`（`demapper.py:183`）实现**exact log-MAP**软解调：把接收符号与全部星象点的距离平方（`:210` 广播计算）经 `exp(-|y-s|²·noise_var_inv)` 后，按每个比特位 0/1 分组求和取对数比（`:220-232`），并用相对 epsilon 防 log(0)（`:227-230`）。

**陷阱在文件末尾**：`demapper.py:239-240` 写着 `# Backward compatibility alias` 与 `Demapper = ModulationMapper`——旧代码里 Demapper 只做解调，重构后合并成一个双向类，名字留作别名。搜"Demapper"找"demap only"的旧实现会扑空；同样注意该类**不是** cuPHY C++ 软解调 kernel 的绑定，而是纯 CuPy 重写（注释 `demapper.py:33-35` 明说 all processing on GPU using CuPy）。

### util/cuda.py：流的所有权协议

`CudaStream`（`util/cuda.py:63`）是 RAII 的 CUDA 流包装：构造即 `cudaStreamCreate`（`:76`），析构 `__del__` 里强制退出 CuPy 流栈再销毁句柄（`:117-131`）。`with stream:` 语义经过精心设计——进入时把裸句柄经 `_CudaStreamProtocol.__cuda_stream__`（`:58`）适配成 CuPy 可识别的外部流（`:105`），退出只换回旧流、**不同步不销毁**，需要同步必须显式调 `synchronize()`（`:133`）。注释还钉死了不可重入（`:84`）。`check_cuda_errors()`（`:31`）把 cuda-python 的返回元组翻译成异常或句柄。

### 算法层的泛型 Array 约定

`phy5g/api.py:29` 定义 `Array = TypeVar("Array", np.ndarray, cp.ndarray)`——所有算法类 `Generic[Array]` 泛型化，运行时按输入是 NumPy 还是 CuPy 决定数据落点，demapper 的 `cpu_copy` 模式（`demapper.py:158`：进来看一眼是不是 ndarray，出去时 `symbols.get()` 拷回主机）是同一约定的典型实现。

### SRS 信道估计

`phy5g/algorithms/srs_channel_estimator.py:141` 的 `SrsChannelEstimator(Generic[Array])` 是绑定层用法范本：构造时把 `chest_algo_idx`、使能标志、滤波系数与 `self._cuda_stream.handle`（`:179` 附近）递给 `pycuphy.SrsChannelEstimator`；`estimate()` 里 `with self._cuda_stream:` 作用域内把 rx_data 转 Fortran 序 complex64（`srs_channel_estimator.py` 的 `cp.array(rx_data, order='F')`），包成 `CudaArrayComplexFloat` 后进 C++，返回的 ch_est 再逐 UE 转回 CuPy 数组。滤波系数文件路径由 `chest_filters.py:29`（estimator 内 `CUPHY_CHEST_COEFF_FILE` 导入）与 `srs_chest_params_from_hdf5`（`chest_filters.py:86`）从 HDF5 测试矢量提取（debias 参数键 `debiasPrms`）。

## 外部连接

- **对 cuPHY**：pybind11 层直接链 cuPHY 静态库；`pycuphy/chest_filters.py:29` 的 `chest_params_from_hdf5`（`:62` 的 pusch 版）让 C++ 端读同一份系数。
- **对 CuPy/NumPy 双生态**：`__cuda_array_interface__` 桥（`pybind11/cuda_array_interface.cpp`）+ 泛型 Array，notebook 用户可以全程不感知数组在哪侧。
- **对 TensorRT**：`model_to_engine/` 子包（`exporters/onnx_exporter.py`、`exporters/tensorrt_exporter.py`、`model/enhanced_channel_estimator.py`）走 PyTorch→ONNX→TRT 的神经网络接收机路线；`phy5g/algorithms/trt_engine.py` 与 `torch.py` 是运行时消费端。
- **对测试矢量库**：tests 以 `TVnr_<n>_SRS_gNB_CUPHY_s*.h5` 模式 glob（`test_algo_srs_channel_estimator.py:59`）读取仓外矢量。
- **notebooks/**：`example_*`（SRS/CSI-RS/LDPC/PUSCH 仿真入门）、`datalake_*`（从 Data Lake 回放真实捕获）、`llrnet_*`（LLRNet 训练）三类；`channel_estimation/` 子目录还带 `channel_est_models.py` 训练代码。

## 数据流

以 SRS 估计为例的典型调用链：HDF5 测试矢量 → `srs_chest_params_from_hdf5` 取滤波系数与参数 → NumPy 组装 `SrsCellPrms`/`UeSrsPrms`（NamedTuple，`srs_channel_estimator.py:34`/`:57`）→ `SrsChannelEstimator.estimate()` → C++ kernel 输出 ch_est/rb_snr/srs_report 三元组。测试的验收口径很有信息量：RB SNR 与信道估计精度都以"等效 SNR ≥ 30 dB"判定（`test_algo_srs_channel_estimator.py:176`、`:193`），wideband SNR/corr ratio 用 `np.isclose` 容差 0.5，且相关比在 50 dB 处截断（`:183`）——高 SNR 区参考值本身不可靠。

## 设计决策

- **绑定薄、算法厚**：pycuphy 层不重新发明接口，`__init__` 一句 star-import 全托底；用户体验的逻辑全在 phy5g 的 Python 类里，pybind11 只做类型搬运。
- **同名双向类替代分裂的 Mapper/Demapper**：合并后 GPU 星象表只建一次，调制解调共享状态；用注释+别名保住旧 API 而不是大动干戈地 deprecate。
- **流不自动同步**：`with stream:` 退出不同步是刻意为之（docstring `util/cuda.py:68-69`）——实时管线里隐式同步等于性能悬崖，把决定权交回调用者。
- **测试参数化而非循环**：百级测试号列成参数表（`test_algo_srs_channel_estimator.py:31-42`），单号失败可精确定位；但整个测试被 `@pytest.mark.skip` 挂起（`:50-51`，理由"全部跑挂、单跑通过，TODO 查明"）——诚实的已知问题标记。
- **跳过表显式化**：`tc_to_skip = [8226]`（`:44`）把已知失败用例从参数表剔除，而不是注释掉断言。

## 新人提示

1. **先看 `pycuphy/types.py` 再写绑定调用**：1117 行的类型映射是 C++ 侧与 Python 侧的契约字典，比试错快得多。
2. **notebook 不能直接 ast 解析**：含 `%matplotlib inline` 等魔法行（`example_ldpc_coding.ipynb` 等 3 个文件实测含 get_ipython 调用），做静态分析须先剥离魔法行再重扫——图谱阶段即如此处理。
3. **找"旧 Demapper"会失望**：如前述，`demapper.py:240` 是别名不是新类；同样 `phy5g/api.py` 的 Array 泛型意味着返回类型跟随输入类型，混合 np/cp 输入时留意。
4. **测试矢量是外部依赖**：`TEST_VECTOR_DIR` 之外的 h5 缺失时测试自动 skip（`test_algo_srs_channel_estimator.py:62-63`），"测试全过"可能只是"矢量没下载"，看 skip 统计别只看绿勾。
5. **SRS 测试整体挂起是已知状态**：别把 `test_algo_srs_channel_estimator.py:50` 的 skip 当作代码坏死的证据，单独跑是过的。
