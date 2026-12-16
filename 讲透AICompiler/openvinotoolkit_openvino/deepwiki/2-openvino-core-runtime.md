<!-- source: DeepWiki mcp.deepwiki.com · repo openvinotoolkit/openvino · page 2 OpenVINO Core Runtime · fetched 2026-11-17 -->

# OpenVINO Core Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/util/CMakeLists.txt](src/common/util/CMakeLists.txt)
- [src/common/util/include/openvino/util/file_util.hpp](src/common/util/include/openvino/util/file_util.hpp)
- [src/common/util/include/openvino/util/ov_version.hpp](src/common/util/include/openvino/util/ov_version.hpp)
- [src/common/util/src/file_util.cpp](src/common/util/src/file_util.cpp)
- [src/core/dev_api/openvino/core/so_extension.hpp](src/core/dev_api/openvino/core/so_extension.hpp)
- [src/core/src/graph_util.cpp](src/core/src/graph_util.cpp)
- [src/core/tests/extension.cpp](src/core/tests/extension.cpp)
- [src/core/tests/ov_version.cpp](src/core/tests/ov_version.cpp)
- [src/frontends/common/src/manager.cpp](src/frontends/common/src/manager.cpp)
- [src/frontends/common/src/plugin_loader.hpp](src/frontends/common/src/plugin_loader.hpp)
- [src/frontends/common/src/utils.hpp](src/frontends/common/src/utils.hpp)
- [src/inference/dev_api/openvino/runtime/icache_manager.hpp](src/inference/dev_api/openvino/runtime/icache_manager.hpp)
- [src/inference/dev_api/openvino/runtime/icore.hpp](src/inference/dev_api/openvino/runtime/icore.hpp)
- [src/inference/dev_api/openvino/runtime/internal_properties.hpp](src/inference/dev_api/openvino/runtime/internal_properties.hpp)
- [src/inference/dev_api/openvino/runtime/single_file_storage.hpp](src/inference/dev_api/openvino/runtime/single_file_storage.hpp)
- [src/inference/dev_api/openvino/runtime/tlv_format.hpp](src/inference/dev_api/openvino/runtime/tlv_format.hpp)
- [src/inference/include/openvino/runtime/core.hpp](src/inference/include/openvino/runtime/core.hpp)
- [src/inference/src/cache_manager.hpp](src/inference/src/cache_manager.hpp)
- [src/inference/src/cpp/core.cpp](src/inference/src/cpp/core.cpp)
- [src/inference/src/dev/core_impl.cpp](src/inference/src/dev/core_impl.cpp)
- [src/inference/src/dev/core_impl.hpp](src/inference/src/dev/core_impl.hpp)
- [src/inference/src/dev/iplugin.cpp](src/inference/src/dev/iplugin.cpp)
- [src/inference/src/dev/tlv_format.cpp](src/inference/src/dev/tlv_format.cpp)
- [src/inference/src/model_reader.cpp](src/inference/src/model_reader.cpp)
- [src/inference/src/single_file_storage.cpp](src/inference/src/single_file_storage.cpp)
- [src/inference/tests/functional/caching_test.cpp](src/inference/tests/functional/caching_test.cpp)
- [src/inference/tests/functional/ov_core_test.cpp](src/inference/tests/functional/ov_core_test.cpp)
- [src/inference/tests/unit/single_file_storage.cpp](src/inference/tests/unit/single_file_storage.cpp)
- [src/inference/tests/unit/tlv_format.cpp](src/inference/tests/unit/tlv_format.cpp)
- [src/plugins/intel_gpu/include/intel_gpu/runtime/file_util.hpp](src/plugins/intel_gpu/include/intel_gpu/runtime/file_util.hpp)
- [src/plugins/intel_gpu/src/runtime/file_util.cpp](src/plugins/intel_gpu/src/runtime/file_util.cpp)
- [src/tests/test_utils/common_test_utils/include/common_test_utils/file_utils.hpp](src/tests/test_utils/common_test_utils/include/common_test_utils/file_utils.hpp)
- [src/tests/test_utils/common_test_utils/include/common_test_utils/unicode_utils.hpp](src/tests/test_utils/common_test_utils/include/common_test_utils/unicode_utils.hpp)
- [src/tests/test_utils/common_test_utils/src/file_utils.cpp](src/tests/test_utils/common_test_utils/src/file_utils.cpp)
- [src/tests/test_utils/common_test_utils/src/unicode_utils.cpp](src/tests/test_utils/common_test_utils/src/unicode_utils.cpp)
- [src/tests/test_utils/common_test_utils/tests/file_util_test.cpp](src/tests/test_utils/common_test_utils/tests/file_util_test.cpp)
- [src/tests/test_utils/unit_test_utils/mocks/openvino/runtime/mock_icore.hpp](src/tests/test_utils/unit_test_utils/mocks/openvino/runtime/mock_icore.hpp)

</details>



## Purpose and Scope

This page documents the OpenVINO core runtime layer: the `ov::Core` public class, its internal `ov::CoreImpl` implementation, and the supporting infrastructure for plugin management, model reading, model compilation, property configuration, and model caching.

As a parent page, this section provides a high-level overview of the core architecture and links to detailed child pages for specific subsystems:
- For frontend loading, format detection, and IR serialization, see [Model Reading and Frontend Integration](#2.1).
- For plugin registration, configuration flattening, auto-batching, and cache lookup, see [Plugin Lifecycle and Compilation Flow](#2.2).
- For `ov::Model`, `ov::Node`, opsets, shape inference, and tensor management, see [OpenVINO Core IR and Opset](#2.3).
- For MOC graph transformations and Low Precision Transformations (LPT), see [Common Transformations and Low Precision](#2.4).
- For the `ov::snippets` subgraph JIT tokenization and code generation framework, see [Snippets: Subgraph JIT Tokenization Framework](#2.5).

Sources: [src/inference/include/openvino/runtime/core.hpp:37-620](), [src/inference/src/dev/core_impl.hpp:133-200]()

---

## Architecture Overview

The runtime layer is structured in three tiers:

- **Public API tier** — `ov::Core` is the end-user entry point. It uses a pimpl (`Core::Impl`) that extends `CoreImpl` [src/inference/src/cpp/core.cpp:60-63]().
- **Implementation tier** — `ov::CoreImpl` implements the `ov::ICore` interface, holding the plugin registry, loaded plugin cache, extensions, and global configuration [src/inference/src/dev/core_impl.hpp:156-171]().
- **Plugin interface tier** — `ov::ICore` is the interface exposed back to plugins, allowing them to call `read_model`, `compile_model`, `get_property`, etc. on the core [src/inference/dev_api/openvino/runtime/icore.hpp:36-47]().

Title: "OpenVINO Core Runtime Class Relationships"
```mermaid
classDiagram
    class Core["ov::Core"] {
        "-_impl: shared_ptr~Impl~"
        "+read_model()"
        "+compile_model()"
        "+import_model()"
        "+query_model()"
        "+set_property()"
        "+get_property()"
        "+add_extension()"
        "+register_plugin()"
        "+register_plugins()"
        "+get_available_devices()"
    }
    class CoreImpl["ov::CoreImpl"] {
        "-m_plugins: map~string, ov::Plugin~"
        "-m_core_config: CoreConfig"
        "-m_dev_mutexes: unordered_map~string, mutex~"
        "+get_plugin()"
        "+compile_model()"
        "+read_model()"
        "+import_model()"
        "+query_model()"
    }
    class CoreImpl_Impl["Core::Impl"] {
    }
    class ICore["ov::ICore"] {
        <<interface>>
        "+read_model()"
        "+compile_model()"
        "+import_model()"
        "+query_model()"
        "+get_property()"
        "+get_available_devices()"
    }
    class CoreConfig["ov::CoreConfig"] {
        "-m_cache_config: CacheConfig"
        "-m_devices_cache_config: map"
        "-m_flag_enable_mmap: bool"
        "+set()"
        "+set_and_update()"
        "+get_cache_dir()"
        "+get_cache_config_for_device()"
        "+remove_core()"
    }
    Core --> CoreImpl_Impl : "_impl (pimpl)"
    CoreImpl_Impl --|> CoreImpl : "extends"
    CoreImpl ..|> ICore : "implements"
    CoreImpl --> CoreConfig : "m_core_config"
```
Sources: [src/inference/include/openvino/runtime/core.hpp:37-40](), [src/inference/src/cpp/core.cpp:60-63](), [src/inference/src/dev/core_impl.hpp:134-166](), [src/inference/dev_api/openvino/runtime/icore.hpp:36-47]()

---

## `ov::Core` Public API

`ov::Core` is declared in `src/inference/include/openvino/runtime/core.hpp` and implemented in `src/inference/src/cpp/core.cpp`. It serves as the primary entry point for loading models and compiling them for specific hardware.

### Construction

```cpp
Core(const std::string& xml_config_file = {});
Core(const std::filesystem::path& xml_config_file);
```

The constructor:
1. Creates `Core::Impl` (which inherits from `CoreImpl`) [src/inference/src/cpp/core.cpp:67]().
2. Locates and loads a `plugins.xml` file via `find_plugins_xml` [src/inference/src/cpp/core.cpp:19-47]():
   - If the path has no parent component, searches `<ov_lib_path>/openvino-X.Y.Z/plugins.xml`, then `<ov_lib_path>/plugins.xml` [src/inference/src/cpp/core.cpp:39-43]().
3. Calls `_impl->register_plugins_in_registry(xml_path)` to populate the plugin registry [src/inference/src/cpp/core.cpp:70]().
4. Calls `_impl->register_compile_time_plugins()` to register any plugins linked at build time [src/inference/src/cpp/core.cpp:73]().

Sources: [src/inference/src/cpp/core.cpp:19-74]()

### Key Methods

| Method | Description |
|---|---|
| `read_model(path, bin_path, properties)` | Reads a model from file; delegates to `CoreImpl::read_model` [src/inference/src/cpp/core.cpp:80-85](). |
| `read_model(model_str, weights)` | Reads a model from an in-memory string and weights tensor [src/inference/src/cpp/core.cpp:103-106](). |
| `compile_model(model, device, config)` | Compiles an `ov::Model` for a device [src/inference/src/cpp/core.cpp:113-121](). |
| `compile_model(path, device, config)` | Reads and compiles a model in one call (optimized for caching) [src/inference/src/cpp/core.cpp:128-136](). |
| `import_model(stream, device, config)` | Imports a previously exported compiled model [src/inference/src/cpp/core.cpp:173-176](). |
| `query_model(model, device, config)` | Returns which operations are supported on a device [src/inference/src/cpp/core.cpp:258-261](). |
| `set_property(device, properties)` | Sets properties globally or for a specific device [src/inference/src/cpp/core.cpp:218-221](). |
| `get_property(device, name)` | Reads a property from a device or the core [src/inference/src/cpp/core.cpp:228-231](). |

All public methods wrap implementation calls in `OV_CORE_CALL_STATEMENT`, which catches internal exceptions and translates them to `ov::Exception` [src/inference/src/cpp/core.cpp:51-58]().

Sources: [src/inference/include/openvino/runtime/core.hpp:56-620](), [src/inference/src/cpp/core.cpp:76-330]()

---

## `ov::CoreImpl` Internal Structure

`CoreImpl` manages runtime state, plugin loading, and model processing coordination [src/inference/src/dev/core_impl.hpp:156]().

### Key Data Members

| Member | Type | Purpose |
|---|---|---|
| `m_plugins` | `map<string, ov::Plugin>` | Live, instantiated plugin wrappers [src/inference/src/dev/core_impl.hpp:158](). |
| `m_core_config` | `CoreConfig` | Global properties such as cache directory and mmap flags [src/inference/src/dev/core_impl.hpp:65](). |
| `m_dev_mutexes` | `unordered_map<string, mutex>` | Per-device mutexes for thread-safe configuration [src/inference/src/dev/core_impl.hpp:163](). |

Sources: [src/inference/src/dev/core_impl.hpp:156-171]()

---

## Plugin Lifecycle and Model Compilation

### Plugin Loading (`get_plugin`)

Plugins are lazily instantiated on first use via `get_plugin(name)`.

Title: "Plugin Instantiation Flow in CoreImpl"
```mermaid
flowchart TD
    A["get_plugin(device_name)"] --> B{"Already in\nm_plugins?"}
    B -->|Yes| C["Return cached Plugin"]
    B -->|No| D{"m_plugin_create_func\nset? (static build)"}
    D -->|Yes| E["Call m_plugin_create_func()\ncreate IPlugin directly"]
    D -->|No| F["load_shared_object(m_lib_location)\ncall create_plugin_function symbol"]
    E --> G["Wrap in Plugin{impl, so}"]
    F --> G
    G --> H["plugin.set_device_name(device_name)"]
    H --> I["plugin.set_core(weak_ptr to ICore)"]
    I --> J["plugin.set_property(m_default_config)"]
    J --> K["Store in m_plugins\nReturn Plugin"]
```
Sources: [src/inference/src/dev/core_impl.cpp:647-810](), [src/inference/src/dev/iplugin.cpp:59-71]()

### `compile_model` Flow

`compile_model` handles property normalization, auto-batching, and cache lookup before delegating to the target device plugin.

Title: "Compile Model Sequence in CoreImpl"
```mermaid
sequenceDiagram
    participant User
    participant Core["Core"]
    participant CoreImpl["CoreImpl"]
    participant ParseConfig["parse_device_name_into_config()"]
    participant GetPlugin["get_plugin()"]
    participant Cache["load_model_from_cache()"]
    participant Plugin["IPlugin::compile_model()"]

    User->>Core: compile_model(model, "GPU", config)
    Core->>CoreImpl: compile_model(model, "GPU", config)
    CoreImpl->>ParseConfig: parse_device_name_into_config("GPU", config)
    ParseConfig-->>CoreImpl: Parsed{device_name, flat_config, core_config}
    CoreImpl->>GetPlugin: get_plugin(device_name)
    alt caching enabled
        CoreImpl->>Cache: read_cache_entry(...)
        Cache-->>CoreImpl: Compiled Model
    else cache miss/disabled
        CoreImpl->>Plugin: plugin.compile_model(model, config)
        Plugin-->>CoreImpl: Compiled Model
    end
    CoreImpl-->>Core: Compiled Model
    Core-->>User: CompiledModel
```
Sources: [src/inference/src/dev/core_impl.cpp:325-450]()

---

## Property Configuration System

### Property Flattening and Parsing

`parse_device_name_into_config` normalizes compilation configuration [src/inference/src/dev/core_impl.hpp:91-114]():
1. Resolves nested properties via property flattening [src/inference/src/dev/core_impl.cpp:337]().
2. Extracts core-level properties (cache, mmap) into `CoreConfig` [src/inference/src/dev/core_impl.hpp:44-58]().
3. Strips core properties from hardware plugin configs using `CoreConfig::remove_core` [src/inference/src/dev/core_impl.hpp:61]().

Sources: [src/inference/src/dev/core_impl.hpp:63-107](), [src/inference/src/dev/core_impl.cpp:325-423]()

---

## Subsystem Details and Child Pages

### 2.1. Model Reading and Frontend Integration
`CoreImpl::read_model` leverages `FrontEndManager` to detect model file formats (IR, ONNX, TF, PyTorch) and delegate parsing to the appropriate frontend component. 
For full details, see [Model Reading and Frontend Integration](#2.1).

Sources: [src/inference/src/dev/core_impl.cpp:1-50]()

### 2.2. Plugin Lifecycle and Compilation Flow
Device plugins are managed dynamically through `CoreImpl` using shared libraries or static registration. 
For detailed coverage, see [Plugin Lifecycle and Compilation Flow](#2.2).

Sources: [src/inference/src/dev/core_impl.cpp:647-810]()

### 2.3. OpenVINO Core IR and Opset
OpenVINO models are represented as directed acyclic graphs of `ov::Node` objects within an `ov::Model`. Tensors (`ov::Tensor`) manage data buffers across standard and quantized element types. 
For details, see [OpenVINO Core IR and Opset](#2.3).

Sources: [src/core/include/openvino/op/constant.hpp:31-168]()

### 2.4. Common Transformations and Low Precision
The core runtime applies standard optimization passes (MOC transformations, NOP elimination, SDPA fusion, RoPE, RMS fusion) along with Low Precision Transformations (LPT) for quantized models. 
For details, see [Common Transformations and Low Precision](#2.4).

Sources: [src/inference/src/dev/core_impl.cpp:24-25]()

### 2.5. Snippets: Subgraph JIT Tokenization Framework
The `ov::snippets` framework tokenizes subgraphs, lowers them into `LinearIR`, manages loops, and uses target-specific code generators for high-performance execution. 
For details, see [Snippets: Subgraph JIT Tokenization Framework](#2.5).

Sources: [src/inference/src/dev/core_impl.cpp:1-15]()

---

