<!-- source: DeepWiki mcp.deepwiki.com · repo openvinotoolkit/openvino · page 10 Virtual and Utility Plugins · fetched 2026-11-19 -->

# Virtual and Virtual/Utility Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sphinx_setup/api/ie_python_api/api.rst](docs/sphinx_setup/api/ie_python_api/api.rst)
- [src/bindings/python/tests/test_transformations/test_pattern_ops.py](src/bindings/python/tests/test_transformations/test_pattern_ops.py)
- [src/core/include/openvino/op/ops.hpp](src/core/include/openvino/op/ops.hpp)
- [src/core/include/openvino/op/util/attr_types.hpp](src/core/include/openvino/op/util/attr_types.hpp)
- [src/core/include/openvino/opsets/opset.hpp](src/core/include/openvino/opsets/opset.hpp)
- [src/core/include/openvino/opsets/opset15_tbl.hpp](src/core/include/openvino/opsets/opset15_tbl.hpp)
- [src/core/include/openvino/opsets/opset16_tbl.hpp](src/core/include/openvino/opsets/opset16_tbl.hpp)
- [src/core/reference/include/openvino/reference/segment_max.hpp](src/core/reference/include/openvino/reference/segment_max.hpp)
- [src/core/shape_inference/include/segment_max_shape_inference.hpp](src/core/shape_inference/include/segment_max_shape_inference.hpp)
- [src/core/src/opsets/opset.cpp](src/core/src/opsets/opset.cpp)
- [src/core/tests/op.cpp](src/core/tests/op.cpp)
- [src/core/tests/opset.cpp](src/core/tests/opset.cpp)
- [src/core/tests/type_prop/segment_max.cpp](src/core/tests/type_prop/segment_max.cpp)
- [src/frontends/common/include/openvino/frontend/extension/op.hpp](src/frontends/common/include/openvino/frontend/extension/op.hpp)
- [src/inference/include/openvino/runtime/auto/properties.hpp](src/inference/include/openvino/runtime/auto/properties.hpp)
- [src/plugins/auto/src/auto_compiled_model.cpp](src/plugins/auto/src/auto_compiled_model.cpp)
- [src/plugins/auto/src/auto_schedule.cpp](src/plugins/auto/src/auto_schedule.cpp)
- [src/plugins/auto/src/auto_schedule.hpp](src/plugins/auto/src/auto_schedule.hpp)
- [src/plugins/auto/src/common.hpp](src/plugins/auto/src/common.hpp)
- [src/plugins/auto/src/plugin.cpp](src/plugins/auto/src/plugin.cpp)
- [src/plugins/auto/src/plugin.hpp](src/plugins/auto/src/plugin.hpp)
- [src/plugins/auto/src/schedule.cpp](src/plugins/auto/src/schedule.cpp)
- [src/plugins/auto/src/schedule.hpp](src/plugins/auto/src/schedule.hpp)
- [src/plugins/auto/src/utils/device_telemetry.cpp](src/plugins/auto/src/utils/device_telemetry.cpp)
- [src/plugins/auto/src/utils/device_telemetry.hpp](src/plugins/auto/src/utils/device_telemetry.hpp)
- [src/plugins/auto/tests/functional/behavior/caching_test.cpp](src/plugins/auto/tests/functional/behavior/caching_test.cpp)
- [src/plugins/auto/tests/unit/auto_unit_test.cpp](src/plugins/auto/tests/unit/auto_unit_test.cpp)
- [src/plugins/auto/tests/unit/device_telemetry_test.cpp](src/plugins/auto/tests/unit/device_telemetry_test.cpp)
- [src/plugins/auto/tests/unit/include/gmock_plugin.hpp](src/plugins/auto/tests/unit/include/gmock_plugin.hpp)
- [src/plugins/auto/tests/unit/select_device_test.cpp](src/plugins/auto/tests/unit/select_device_test.cpp)
- [src/plugins/auto/tests/unit/sources.cmake](src/plugins/auto/tests/unit/sources.cmake)
- [src/plugins/template/backend/ops/ops_evaluates.hpp](src/plugins/template/backend/ops/ops_evaluates.hpp)
- [src/plugins/template/backend/ops/rms_norm.cpp](src/plugins/template/backend/ops/rms_norm.cpp)
- [src/plugins/template/backend/ops/segment_max.cpp](src/plugins/template/backend/ops/segment_max.cpp)
- [src/plugins/template/backend/opset_int_tbl.hpp](src/plugins/template/backend/opset_int_tbl.hpp)
- [src/plugins/template/src/compiled_model.cpp](src/plugins/template/src/compiled_model.cpp)
- [src/plugins/template/src/config.cpp](src/plugins/template/src/config.cpp)
- [src/plugins/template/src/config.hpp](src/plugins/template/src/config.hpp)
- [src/plugins/template/src/plugin.cpp](src/plugins/template/src/plugin.cpp)
- [src/plugins/template/tests/functional/op_reference/rms_norm.cpp](src/plugins/template/tests/functional/op_reference/rms_norm.cpp)
- [src/plugins/template/tests/functional/op_reference/segment_max.cpp](src/plugins/template/tests/functional/op_reference/segment_max.cpp)
- [src/tests/functional/plugin/conformance/test_runner/op_conformance_runner/src/op_impl_check/single_op_graph.cpp](src/tests/functional/plugin/conformance/test_runner/op_conformance_runner/src/op_impl_check/single_op_graph.cpp)

</details>



Virtual and utility plugins in OpenVINO provide orchestration, automatic device selection, model partitioning, request batching, and reference evaluation without being tied to specific physical hardware. These plugins act as an orchestration layer between the OpenVINO Core runtime and hardware-specific plugins (such as CPU, GPU, or NPU), enabling features like automatic device fallback, heterogeneous multi-device execution, transparent request batching, and canonical reference backends for testing.

### Architecture Overview

Virtual plugins implement the standard `ov::IPlugin` interface [src/plugins/auto/src/plugin.hpp:27-29](), allowing the `ov::Core` runtime to treat them uniformly like physical hardware devices. Internally, they coordinate compilation and execution tasks by delegating to one or more underlying hardware plugins via the `ov::ICore` interface.

The following diagram illustrates the relationship between the Core runtime, virtual/utility plugins, and hardware plugins:

**Virtual Plugin Orchestration Flow**
```mermaid
graph TD
    subgraph "OpenVINO_Core_Space"
        Core[""ov::Core""] --> CoreImpl[""ov::CoreImpl""]
    end

    subgraph "Virtual_Plugin_Space"
        AUTO[""ov::auto_plugin::Plugin""]
        HETERO[""ov::hetero::Plugin""]
        BATCH[""ov::autobatch::Plugin""]
        TEMPLATE[""ov::template_plugin::Plugin""]
    end

    subgraph "Hardware_Plugin_Space"
        CPU[""ov::cpu::Plugin""]
        GPU[""ov::gpu::Plugin""]
        NPU[""ov::npu::Plugin""]
    end

    CoreImpl -- "compile_model('AUTO:...')" --> AUTO
    CoreImpl -- "compile_model('HETERO:...')" --> HETERO
    CoreImpl -- "compile_model('BATCH:...')" --> BATCH
    CoreImpl -- "compile_model('TEMPLATE')" --> TEMPLATE

    AUTO -- "Delegates to" --> CPU
    AUTO -- "Delegates to" --> GPU
    HETERO -- "Splits model across" --> CPU
    HETERO -- "Splits model across" --> NPU
    BATCH -- "Wraps" --> GPU
    TEMPLATE -- "Evaluates via" --> ov_backend[""ov::runtime::Backend""]
```
Sources: [src/plugins/auto/src/plugin.hpp:27-105](), [src/plugins/auto/src/plugin.cpp:124-165](), [src/plugins/template/src/plugin.cpp:94-112]()

---

### AUTO Plugin

The **AUTO** plugin (Automatic Device Selection) simplifies user deployment by dynamically selecting the optimal hardware device for inference based on user-defined device priorities, availability, and performance hints (`ov::hint::PerformanceMode`).

*   **Device Selection**: It inspects available system devices using `parse_meta_devices` [src/plugins/auto/src/plugin.cpp:127-165]() and ranks them via selection heuristics. It supports meta-devices (such as `AUTO` or `MULTI`) for nested orchestration [src/plugins/auto/src/plugin.hpp:117-125]().
*   **Execution Scheduling**: Manages execution via `AutoSchedule` [src/plugins/auto/src/auto_schedule.cpp:13-136]() for latency-sensitive workloads and `CumulativeSchedule` [src/plugins/auto/src/cumulative_schedule.cpp:1-13]() for throughput-oriented multi-device execution.
*   **Resilience & Fallback**: Provides runtime error handling and device fallback through `select_other_device`, automatically redirecting inference requests if a target hardware device fails [src/plugins/auto/src/auto_schedule.cpp:16-80]().

For details, see [AUTO Plugin](#10.1).

Sources: [src/plugins/auto/src/plugin.hpp:27-105](), [src/plugins/auto/src/plugin.cpp:127-165](), [src/plugins/auto/src/auto_schedule.cpp:13-136]()

---

### HETERO, AUTO_BATCH, and Proxy Plugins

Utility plugins extend OpenVINO's execution capabilities across heterogeneous boundaries and batching requirements:

*   **HETERO Plugin**: Partitions a single model across multiple hardware devices using `SubgraphCollector` [src/plugins/hetero/src/subgraph_collector.cpp:65-77](). It analyzes node affinities (assigned via `rt_info` or `query_model`) and manages cross-device tensor transfers during execution within `ov::hetero::CompiledModel` [src/plugins/hetero/src/compiled_model.cpp:129-147]().
*   **AUTO_BATCH Plugin**: Transparently groups multiple asynchronous inference requests into batched compiled models to maximize hardware utilization (especially on throughput accelerators like GPUs) without requiring model re-export.
*   **Proxy Plugin**: Provides a transparent abstraction layer for multi-vendor backends, property management (aliases, priorities, fallbacks), and implicit heterogeneous routing.

For details, see [HETERO, AUTO_BATCH, and Proxy Plugins](#10.2).

Sources: [src/plugins/hetero/src/subgraph_collector.cpp:65-77]()

---

### Template Plugin and Reference Implementations

The **TEMPLATE** plugin (`src/plugins/template`) serves as the canonical reference plugin and developer template for implementing custom OpenVINO device backends.

*   **Skeleton Architecture**: Implements the standard `Plugin` [src/plugins/template/src/plugin.cpp:94-112](), `CompiledModel` [src/plugins/template/src/compiled_model.cpp:1-10](), and `SyncInferRequest` classes.
*   **Evaluation Engine**: Leverages the OpenVINO reference evaluation backend (`ov::runtime::Backend`) driven by dispatch tables (`ops_evaluates.hpp`, `opset_int_tbl.hpp`) [src/plugins/template/backend/ops/ops_evaluates.hpp:1-115](), [src/plugins/template/backend/opset_int_tbl.hpp:1-191]().
*   **Testing Infrastructure**: Drives operational conformance and `op_reference` tests against `src/core/reference` implementations to validate core operator correctness.

For details, see [Template Plugin and Reference Implementations](#10.3).

Sources: [src/plugins/template/src/plugin.cpp:94-112](), [src/plugins/template/backend/ops/ops_evaluates.hpp:1-115](), [src/plugins/template/backend/opset_int_tbl.hpp:1-191]()

---

### Summary of Plugin Interactions

The table below summarizes how virtual and utility plugins interact with the core and hardware layers:

| Plugin | Primary Role | Key Code Entity | Logic Location |
| :--- | :--- | :--- | :--- |
| **AUTO** | Device selection & Fallback | `ov::auto_plugin::AutoSchedule` | [src/plugins/auto/src/auto_schedule.cpp]() |
| **MULTI** | Cumulative throughput | `ov::auto_plugin::CumulativeSchedule` | [src/plugins/auto/src/cumulative_schedule.cpp]() |
| **HETERO** | Model partitioning | `ov::hetero::SubgraphCollector` | [src/plugins/hetero/src/subgraph_collector.cpp]() |
| **BATCH** | Request grouping | `ov::autobatch::CompiledModel` | `src/plugins/auto_batch/` |
| **TEMPLATE** | Reference backend & sample | `ov::template_plugin::Plugin` | [src/plugins/template/src/plugin.cpp]() |

**Virtual Plugin Code Entity Mapping**
```mermaid
classDiagram
    class IPlugin {
        <<interface>>
        +compile_model()
        +query_model()
    }
    class AutoPlugin[""ov::auto_plugin::Plugin""] {
        -m_plugin_config
        +select_device()
        +parse_meta_devices()
    }
    class AutoCompiledModel[""ov::auto_plugin::AutoCompiledModel""] {
        -m_scheduler
        +get_property()
    }
    class AutoSchedule[""ov::auto_plugin::AutoSchedule""] {
        -m_compile_context
        +select_other_device()
        +init()
    }
    class HeteroPlugin[""ov::hetero::Plugin""] {
        +split_graph()
        +compile_model()
    }
    class SubgraphCollector[""ov::hetero::SubgraphCollector""] {
        -init()
        +split_cyclic_dependencies()
    }
    class TemplatePlugin[""ov::template_plugin::Plugin""] {
        -m_backend
        +compile_model()
    }

    IPlugin <|-- AutoPlugin
    IPlugin <|-- HeteroPlugin
    IPlugin <|-- TemplatePlugin
    AutoPlugin ..> AutoCompiledModel : creates
    AutoCompiledModel o-- AutoSchedule : uses
    HeteroPlugin ..> SubgraphCollector : uses for partitioning
```
Sources: [src/plugins/auto/src/plugin.hpp:27-105](), [src/plugins/auto/src/auto_compiled_model.cpp:18-26](), [src/plugins/auto/src/auto_schedule.cpp:16-82](), [src/plugins/hetero/src/subgraph_collector.cpp:65-123](), [src/plugins/template/src/plugin.cpp:94-112]()

---

