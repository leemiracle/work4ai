<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/executorch · extra page Arm Runtime: Ethos-U, VGF and Baremetal Runner · fetched 2026-11-17 -->

# Arm Runtime: Ethos-U, VGF and Baremetal Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/detect_ci.sh](.ci/scripts/detect_ci.sh)
- [backends/arm/CMakeLists.txt](backends/arm/CMakeLists.txt)
- [backends/arm/cmake/ArmEthosUSDK.cmake](backends/arm/cmake/ArmEthosUSDK.cmake)
- [backends/arm/cmake/ArmRunnerUtilsInternal.cmake](backends/arm/cmake/ArmRunnerUtilsInternal.cmake)
- [backends/arm/requirements-arm-vgf-runtime.txt](backends/arm/requirements-arm-vgf-runtime.txt)
- [backends/arm/requirements-arm-vgf.txt](backends/arm/requirements-arm-vgf.txt)
- [backends/arm/runtime/EthosUBackend.cpp](backends/arm/runtime/EthosUBackend.cpp)
- [backends/arm/runtime/EthosUBackend_CoreDriver.cpp](backends/arm/runtime/EthosUBackend_CoreDriver.cpp)
- [backends/arm/runtime/EthosUBackend_Internal.h](backends/arm/runtime/EthosUBackend_Internal.h)
- [backends/arm/runtime/VGFBackend.cpp](backends/arm/runtime/VGFBackend.cpp)
- [backends/arm/runtime/VGFExecutionStats.h](backends/arm/runtime/VGFExecutionStats.h)
- [backends/arm/runtime/VGFSetup.cpp](backends/arm/runtime/VGFSetup.cpp)
- [backends/arm/runtime/VGFSetup.h](backends/arm/runtime/VGFSetup.h)
- [backends/arm/runtime/VGFVulkanFeatures.h](backends/arm/runtime/VGFVulkanFeatures.h)
- [backends/arm/runtime/VGFZeroCopy.h](backends/arm/runtime/VGFZeroCopy.h)
- [backends/arm/runtime/VelaBinStream.cpp](backends/arm/runtime/VelaBinStream.cpp)
- [backends/arm/runtime/VelaBinStream.h](backends/arm/runtime/VelaBinStream.h)
- [backends/arm/runtime/targets.bzl](backends/arm/runtime/targets.bzl)
- [backends/arm/scripts/build_executor_runner.sh](backends/arm/scripts/build_executor_runner.sh)
- [backends/arm/scripts/build_executorch.sh](backends/arm/scripts/build_executorch.sh)
- [backends/arm/scripts/corstone_utils.cmake](backends/arm/scripts/corstone_utils.cmake)
- [backends/arm/scripts/fvp_utils.sh](backends/arm/scripts/fvp_utils.sh)
- [backends/arm/scripts/mlsdk_utils.sh](backends/arm/scripts/mlsdk_utils.sh)
- [backends/arm/scripts/run_fvp.sh](backends/arm/scripts/run_fvp.sh)
- [backends/arm/scripts/run_vkml.sh](backends/arm/scripts/run_vkml.sh)
- [backends/arm/scripts/setup-mlsdk-from-source.sh](backends/arm/scripts/setup-mlsdk-from-source.sh)
- [backends/arm/scripts/toolchain_utils.sh](backends/arm/scripts/toolchain_utils.sh)
- [backends/arm/scripts/utils.sh](backends/arm/scripts/utils.sh)
- [backends/arm/scripts/vulkan_utils.sh](backends/arm/scripts/vulkan_utils.sh)
- [backends/arm/test/modules/test_moe.py](backends/arm/test/modules/test_moe.py)
- [backends/arm/test/setup_testing.sh](backends/arm/test/setup_testing.sh)
- [backends/arm/test/targets.bzl](backends/arm/test/targets.bzl)
- [backends/arm/test/test_arm_backend.sh](backends/arm/test/test_arm_backend.sh)
- [backends/arm/test/test_arm_baremetal.sh](backends/arm/test/test_arm_baremetal.sh)
- [backends/arm/test/test_ethos_u_sdk_cmake.py](backends/arm/test/test_ethos_u_sdk_cmake.py)
- [backends/arm/test/test_model.py](backends/arm/test/test_model.py)
- [backends/arm/test/test_run_fvp.py](backends/arm/test/test_run_fvp.py)
- [backends/arm/test/vela_external_blocks_test.cpp](backends/arm/test/vela_external_blocks_test.cpp)
- [backends/arm/test/vgf_execution_stats_test.cpp](backends/arm/test/vgf_execution_stats_test.cpp)
- [backends/arm/test/vgf_vulkan_features_test.cpp](backends/arm/test/vgf_vulkan_features_test.cpp)
- [backends/arm/test/vgf_zero_copy_test.cpp](backends/arm/test/vgf_zero_copy_test.cpp)
- [examples/arm/ethos-u-setup/aarch64-linux-musl-toolchain.cmake](examples/arm/ethos-u-setup/aarch64-linux-musl-toolchain.cmake)
- [examples/arm/ethos-u-setup/core_platform/0001-Remove-hello_world-from-26.08-applications.patch](examples/arm/ethos-u-setup/core_platform/0001-Remove-hello_world-from-26.08-applications.patch)
- [examples/arm/ethos-u-setup/ethos-u/0001-Remove-unused-projects-from-26.08-manifest.patch](examples/arm/ethos-u-setup/ethos-u/0001-Remove-unused-projects-from-26.08-manifest.patch)
- [examples/arm/executor_runner/CMakeLists.txt](examples/arm/executor_runner/CMakeLists.txt)
- [examples/arm/executor_runner/arm_executor_runner.cpp](examples/arm/executor_runner/arm_executor_runner.cpp)
- [examples/arm/executor_runner/arm_perf_monitor.cpp](examples/arm/executor_runner/arm_perf_monitor.cpp)
- [examples/arm/executor_runner/arm_perf_monitor.h](examples/arm/executor_runner/arm_perf_monitor.h)
- [examples/arm/run.sh](examples/arm/run.sh)
- [examples/arm/setup.sh](examples/arm/setup.sh)

</details>



This page documents the low-level execution runtimes, binary stream parsers, Vulkan-based VGF/VKML runtimes, standalone baremetal runners (`arm_executor_runner`), Corstone Fixed Virtual Platform (FVP) execution flows, and the developer setup and toolchain scripts for the ExecuTorch Arm backend family.

---

## 1. EthosUBackend Runtime and VelaBinStream Parsing

The Ethos-U runtime delegates model execution to Arm Ethos-U NPUs (such as Cortex-M with Ethos-U55, U65, or U85). The core backend interface is implemented by `EthosUBackend`, which subclasses `executorch::runtime::BackendInterface` [backends/arm/runtime/EthosUBackend.cpp:129-143]().

### Initialization and Stream Validation

When an exported program containing an Ethos-U delegate is loaded, `EthosUBackend::init()` receives a `FreeableBuffer` containing the Vela compiler output stream (`vela_bin`) [backends/arm/runtime/EthosUBackend.cpp:140-158](). 

1. **Validation**: The raw buffer is passed to `vela_bin_validate()` to ensure the Vela binary stream format is well-formed [backends/arm/runtime/EthosUBackend.cpp:160-163]().
2. **Allocation**: An `ExecutionHandle` instance is allocated from the runtime allocator [backends/arm/runtime/EthosUBackend.cpp:165-170]().
3. **Parsing**: `vela_bin_read()` parses the binary stream, associating network weights and command streams with the runtime's `named_data_map` [backends/arm/runtime/EthosUBackend.cpp:176-182]().

```mermaid
graph TD
    A["FreeableBuffer"] --> B["EthosUBackend::init()"]
    B --> C["vela_bin_validate()"]
    C -->|Valid| D["MemoryAllocator::allocateInstance()"]
    D --> E["vela_bin_read()"]
    E --> F["ExecutionHandle"]
    
    subcodes["Code Entities"]
    style subcodes fill:none,stroke:none
```
*Sources: [backends/arm/runtime/EthosUBackend.cpp:140-182](), [backends/arm/runtime/targets.bzl:33-56]()*

### VelaBinStream Structure

The `vela_bin_stream` library provides streaming parsers for Vela-generated command streams, input/output tensors (`VelaIO`, `VelaIOs`), and constant memory areas [backends/arm/runtime/targets.bzl:20-32](). Tensor shapes, element sizes, and byte alignments are validated against ExecuTorch tensors prior to execution [backends/arm/runtime/EthosUBackend.cpp:63-90]().

*Sources: [backends/arm/runtime/EthosUBackend.cpp:63-90](), [backends/arm/runtime/targets.bzl:20-32]()*, [backends/arm/runtime/VelaBinStream.h]()

---

## 2. VGF/VKML Vulkan Runtime (`VGFBackend`) & Zero-Copy

For Arm ML SDK targets leveraging Vulkan graph extensions (VKML), `VGFBackend` implements `BackendInterface` to process VGF format representations [backends/arm/runtime/targets.bzl:57-101](), [backends/arm/runtime/VGFBackend.cpp]().

### VgfRepr and Setup Pipeline

The VGF runtime translates flatbuffer-encoded VGF graphs into Vulkan data graph pipelines and dispatches them via VKML extensions (`vkCreateTensorARM`, `vkCmdDispatchDataGraphARM`) [backends/arm/runtime/VGFBackend.cpp:79-93](). 

- **`VGFSetup.cpp`**: Prepares graphs by allocating Vulkan structures, parsing resource tables, and handling tensor rank-0/scalar sentinel dimensions (`kScalarSentinelDimension = 1`) [backends/arm/runtime/VGFSetup.cpp:9-58]().
- **`VGFExecutionStats.h` / `VGFNeuralStatistics.h`**: Track neural execution performance metrics and hardware statistics when profiling is enabled [backends/arm/runtime/VGFExecutionStats.h](), [backends/arm/runtime/VGFNeuralStatistics.h]().

### Zero-Copy Execution and Cleanup

To maximize efficiency on supported hardware, `VGFBackend` supports zero-copy tensor importing controlled by `ET_VGF_ZERO_COPY` or the `EXECUTORCH_VGF_ZERO_COPY_IO` build option [backends/arm/runtime/VGFBackend.cpp:112-117](), [backends/arm/runtime/targets.bzl:14-17]().

The `VgfZeroCopyExecutionCleanup` RAII helper guarantees that caller-owned `EValue` storage imported into Vulkan is properly released upon completion or abnormal error returns [backends/arm/runtime/VGFBackend.cpp:121-159]().

```mermaid
graph TD
    A["VGFBackend::execute()"] --> B["VgfZeroCopyExecutionCleanup"]
    B --> C["Import Host Tensors (Zero-Copy)"]
    C --> D["vkCmdDispatchDataGraphARM()"]
    D --> E["VgfZeroCopyExecutionCleanup::finish()"]
    E --> F["release_execution_zero_copy_imports()"]

    subcodes["Code Entities"]
    style subcodes fill:none,stroke:none
```
*Sources: [backends/arm/runtime/VGFBackend.cpp:121-159](), [backends/arm/runtime/targets.bzl:14-17]()*

---

## 3. Standalone Baremetal Runner (`arm_executor_runner`)

The `arm_executor_runner` is a reference C++ application designed to run ExecuTorch programs on Arm Cortex-M and Ethos-U baremetal environments or Corstone FVPs [examples/arm/executor_runner/arm_executor_runner.cpp:9-102]().

### Configuration Macros

The runner behavior is configured via preprocessor definitions and CMake cache options [examples/arm/executor_runner/arm_executor_runner.cpp:14-102](), [examples/arm/executor_runner/CMakeLists.txt:50-110]():

* `ET_MODEL_PTE_ADDR` / `ET_MODEL_PTE_SIZE`: Specifies the flash/memory address and size of an external PTE model [examples/arm/executor_runner/arm_executor_runner.cpp:16-18]().
* `ET_COMPILED_PTE`: Embeds the model as a C array (`model_pte.h`) in the network model linker section [examples/arm/executor_runner/arm_executor_runner.cpp:20-28]().
* `ET_BUNDLE_IO`: Enables Devtools BundleIO to test models with bundled input and reference output validation (`ET_ATOL`, `ET_RTOL`) [examples/arm/executor_runner/arm_executor_runner.cpp:36-43]().
* `ET_EVENT_TRACER_ENABLED`: Integrates ETDump event tracing to generate cycle data and benchmark execution [examples/arm/executor_runner/arm_executor_runner.cpp:46-53]().

### Memory Pools and Linker Integration

Memory management in baremetal targets avoids standard dynamic `malloc` via `et_pal_allocate()`, instead relying on explicit allocator pools [examples/arm/executor_runner/arm_executor_runner.cpp:82-102]():

* `ET_ARM_BAREMETAL_METHOD_ALLOCATOR_POOL_SIZE`: Setup pool size for the model [examples/arm/executor_runner/arm_executor_runner.cpp:85-87]().
* `ET_ARM_BAREMETAL_SEMIHOSTING_FILE_ALLOCATOR_POOL_SIZE`: Pool for semihosted files and input tensors [examples/arm/executor_runner/arm_executor_runner.cpp:88-95]().
* `ET_ARM_BAREMETAL_FAST_SCRATCH_TEMP_ALLOCATOR_POOL_SIZE`: Temporary scratch allocator size during inference [examples/arm/executor_runner/arm_executor_runner.cpp:96-98]().

The CMake build configures target link options, selective operator libraries (`arm_portable_ops_lib`, `arm_quantized_ops_lib`, `arm_cortex_m_ops_lib`), and links against `executorch_delegate_ethos_u` [examples/arm/executor_runner/CMakeLists.txt:175-225]().

*Sources: [examples/arm/executor_runner/arm_executor_runner.cpp:9-102](), [examples/arm/executor_runner/CMakeLists.txt:50-225]()*

---

## 4. Corstone FVP Execution & Developer Scripts

Development and CI validation rely on command-line helper scripts located in `examples/arm/` and `backends/arm/test/` [examples/arm/setup.sh](), [examples/arm/run.sh](), [backends/arm/test/test_arm_baremetal.sh]().

### Setup and Toolchain Provisioning (`setup.sh`)

`setup.sh` provides an interface to download, configure, and install toolchains, FVP models, Vela compiler tools, and MLSDK dependencies [examples/arm/setup.sh:20-67]:

* `--target-toolchain`: Selects between GNU baremetal (`arm-none-eabi`), Zephyr, or Linux musl toolchains [examples/arm/setup.sh:53]().
* `--enable-fvps` / `--enable-vela`: Provisions Arm Fixed Virtual Platforms and the Vela compiler [examples/arm/setup.sh:54-55]().
* `--enable-emulation-layer`: Sets up the Vulkan ML emulation layer and SDK dependencies for VGF testing [examples/arm/setup.sh:58-61]().

### Build and Run Automation (`run.sh`)

`run.sh` wraps the compilation of models (via `aot_arm_compiler`), CMake configuration of `arm_executor_runner`, and execution on Corstone FVPs or local runtimes [examples/arm/run.sh:62-97]:
* `--model_name=<MODEL>` specifies the input model [examples/arm/run.sh:66]().
* `--target=<TARGET>` selects the target architecture (e.g., `ethos-u55-128`) [examples/arm/run.sh:75]().
* `--bundleio` and `--etdump` inject profiling and validation toolhooks [examples/arm/run.sh:77-78]().

### Baremetal Testing and Vulkan Validation (`test_arm_baremetal.sh`)

Test execution scripts configure Khronos Vulkan validation layers (`VkLayer_khronos_validation.json`) and filter known validation VUID workarounds for VKML/VGF testing environments [backends/arm/test/test_arm_baremetal.sh:24-119]().

*Sources: [examples/arm/setup.sh:20-67](), [examples/arm/run.sh:62-97](), [backends/arm/test/test_arm_baremetal.sh:24-119]()*

---

