<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT · page 4 Plugin System · fetched 2026-11-17 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/NvInfer.h](include/NvInfer.h)
- [include/NvInferImpl.h](include/NvInferImpl.h)
- [include/NvInferLegacyDims.h](include/NvInferLegacyDims.h)
- [include/NvInferPlugin.h](include/NvInferPlugin.h)
- [include/NvInferPluginUtils.h](include/NvInferPluginUtils.h)
- [include/NvInferRuntime.h](include/NvInferRuntime.h)
- [include/NvInferRuntimeCommon.h](include/NvInferRuntimeCommon.h)
- [include/NvInferRuntimePlugin.h](include/NvInferRuntimePlugin.h)
- [plugin/CMakeLists.txt](plugin/CMakeLists.txt)
- [plugin/README.md](plugin/README.md)
- [plugin/api/inferPlugin.cpp](plugin/api/inferPlugin.cpp)
- [plugin/multiscaleDeformableAttnPlugin/CMakeLists.txt](plugin/multiscaleDeformableAttnPlugin/CMakeLists.txt)
- [plugin/multiscaleDeformableAttnPlugin/README.md](plugin/multiscaleDeformableAttnPlugin/README.md)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.cu](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.cu)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.h](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.h)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh)
- [plugin/scatterPlugin/scatterPlugin.cpp](plugin/scatterPlugin/scatterPlugin.cpp)

</details>



## Purpose and scope

TensorRT’s plugin system lets applications extend network functionality with plugin layers, represented in the layer-type API as `kPLUGIN`, `kPLUGIN_V2`, and `kPLUGIN_V3`. This page summarizes the plugin interfaces, registry, libraries, and build layout. It is a parent page: for implementation and plugin-family details, see [Creating Custom Plugins](#4.2) and the category pages below. [include/NvInfer.h:57-81]()

Sources: [include/NvInfer.h:57-81]()

## Architecture overview

Plugins connect TensorRT network construction to custom implementations. The public API exposes `IPluginRegistry` and `IPluginV3` declarations, while the plugin library provides registration entry points and built-in plugin creators. In the build, plugin sources are collected into object libraries and then composed into shared or static targets. [include/NvInferImpl.h:101-114]()[plugin/api/inferPlugin.cpp:77-108]()[plugin/CMakeLists.txt:22-32]()[plugin/CMakeLists.txt:113-124]()

**Plugin system: API entities to build targets**

```mermaid
flowchart LR
    App["Application"] --> Init["initLibNvInferPlugins()"]
    Init --> CreatorRegistry["PluginCreatorRegistry"]
    CreatorRegistry --> Registry["IPluginRegistry"]
    Registry --> NetworkLayer["IPluginV3Layer"]
    NetworkLayer --> PluginAPI["IPluginV3"]
    PluginAPI --> PluginSources["plugin/* plugin sources"]
    PluginSources --> Objects["trt_plugins / trt_vc_plugins"]
    Objects --> MainTarget["tensorrt_plugins"]
    Objects --> VCTarget["tensorrt_vc_plugins"]
    MainTarget --> Library["libnvinfer_plugin.so"]
```

Sources: [include/NvInferImpl.h:101-114]()[plugin/api/inferPlugin.cpp:77-108]()[plugin/api/inferPlugin.cpp:170-180]()[plugin/CMakeLists.txt:22-32]()[plugin/CMakeLists.txt:113-124]()[plugin/CMakeLists.txt:150-165]()

## Plugin interfaces and versioning

TensorRT’s layer type enumeration distinguishes plugin layers using `kPLUGIN`, `kPLUGIN_V2`, and `kPLUGIN_V3`; the API also declares `IPluginV3` and `IPluginV3Layer`. This reflects the interface evolution from the V2 family toward V3. The supplied plugin documentation gives a concrete migration example: `MultiscaleDeformableAttnPlugin` version 1 uses `IPluginV2DynamicExt` and is deprecated in favor of version 2, which uses `IPluginV3`. [include/NvInfer.h:57-81]()[include/NvInfer.h:99-106]()[include/NvInferImpl.h:101-114]()[plugin/multiscaleDeformableAttnPlugin/README.md:12-16]()[plugin/multiscaleDeformableAttnPlugin/README.md:58-62]()

| API marker | Role in the codebase |
|---|---|
| `kPLUGIN` | Plugin layer type |
| `kPLUGIN_V2` | V2 plugin layer type |
| `kPLUGIN_V3` | V3 plugin layer type |
| `IPluginV3` | V3 plugin interface declaration |
| `IPluginRegistry` | Registry interface declaration |

Sources: [include/NvInfer.h:57-81]()[include/NvInfer.h:99-106]()[include/NvInferImpl.h:101-114]()

The V3 example implements the core, build, and runtime capability interfaces through `getCapabilityInterface()`. For interface implementation guidance, see [Creating Custom Plugins](#4.2). [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:37-57]()

**V3 capability routing in `MultiscaleDeformableAttnPlugin`**

```mermaid
flowchart TD
    Plugin["MultiscaleDeformableAttnPlugin"] --> Dispatch["getCapabilityInterface(type)"]
    Dispatch --> BuildCheck["PluginCapabilityType::kBUILD"]
    Dispatch --> RuntimeCheck["PluginCapabilityType::kRUNTIME"]
    Dispatch --> CoreCheck["PluginCapabilityType::kCORE"]
    BuildCheck --> BuildInterface["IPluginV3OneBuild"]
    RuntimeCheck --> RuntimeInterface["IPluginV3OneRuntime"]
    CoreCheck --> CoreInterface["IPluginV3OneCore"]
    BuildInterface --> PluginV3["IPluginV3"]
    RuntimeInterface --> PluginV3
    CoreInterface --> PluginV3
```

Sources: [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:32-57]()

## Registration and initialization

The plugin API declares `initLibNvInferPlugins(void* logger, char const* libNamespace)` as the initialization entry point for registering TensorRT-provided plugins. Its implementation uses `PluginCreatorRegistry`, a singleton that guards registration with a mutex and tracks registered plugin identifiers; creators are registered through `getPluginRegistry()->registerCreator(...)`. For initialization, namespaces, and the registered plugin set, see [Plugin Registration and Initialization](#4.1). [include/NvInferPlugin.h:29-38]()[plugin/api/inferPlugin.cpp:77-108]()

Sources: [include/NvInferPlugin.h:29-38]()[plugin/api/inferPlugin.cpp:77-108]()

## Build system and libraries

`plugin/CMakeLists.txt` defines two object libraries, `trt_plugins` and `trt_vc_plugins`, and plugin-specific source-registration functions. It adds the `api`, `vc`, and `common` directories, then iterates through `TRT_PLUGIN_NAMES` to add plugin subdirectories. The object libraries feed shared and static targets; the main shared target is named `tensorrt_plugins` in CMake and has the output name `nvinfer_plugin`. [plugin/CMakeLists.txt:22-32]()[plugin/CMakeLists.txt:34-80]()[plugin/CMakeLists.txt:113-124]()[plugin/CMakeLists.txt:150-165]()

The CMake file also defines a `TRT_BUILD_INCLUDE_BERT_QKV_PLUGIN` option, enabled by default in the shown configuration, that controls whether the BERT QKV, embedding layer-normalization, fully connected, and skip-layer-normalization plugin directories are added to the plugin-name list. For the version-compatibility plugin subset and library details, see [Plugin Registration and Initialization](#4.1). [plugin/CMakeLists.txt:20-20]()[plugin/CMakeLists.txt:65-72]()

| Build entity | High-level role |
|---|---|
| `trt_plugins` | Main plugin object library |
| `trt_vc_plugins` | Version-compatibility plugin object library |
| `tensorrt_plugins` | Shared target with output name `nvinfer_plugin` |
| `tensorrt_plugins_static` | Static plugin target |
| `tensorrt_vc_plugins` | Shared target for the VC plugin objects |
| `tensorrt_vc_plugins_static` | Static target for VC plugin composition |

Sources: [plugin/CMakeLists.txt:22-32]()[plugin/CMakeLists.txt:113-124]()[plugin/CMakeLists.txt:150-165]()[plugin/CMakeLists.txt:180-202]()[plugin/CMakeLists.txt:206-212]()

**Plugin source composition**

```mermaid
flowchart TD
    Root["plugin/CMakeLists.txt"] --> Api["plugin/api"]
    Root --> VC["plugin/vc"]
    Root --> Common["plugin/common"]
    Root --> Names["TRT_PLUGIN_NAMES"]
    Names --> Subdirs["plugin/<plugin-name> subdirectories"]
    Api --> MainObjects["trt_plugins"]
    Common --> MainObjects
    Subdirs --> MainObjects
    VC --> VCObjects["trt_vc_plugins"]
    Subdirs --> VCObjects
    MainObjects --> Shared["tensorrt_plugins"]
    MainObjects --> Static["tensorrt_plugins_static"]
    VCObjects --> VCShared["tensorrt_vc_plugins"]
    VCObjects --> VCStatic["tensorrt_vc_plugins_static"]
```

Sources: [plugin/CMakeLists.txt:22-32]()[plugin/CMakeLists.txt:34-80]()[plugin/CMakeLists.txt:113-124]()

## Plugin directory layout

The top-level plugin directory groups shared API and common code alongside individual plugin directories. `TRT_PLUGIN_NAMES` provides the list used to add plugin subdirectories. The plugin README catalogs plugin names, creator names, versions, and deprecation markers; use it to orient within the library before following a category page. [plugin/CMakeLists.txt:34-80]()[plugin/README.md:1-48]()

| Area | Examples |
|---|---|
| Shared API and support | `plugin/api`, `plugin/vc`, `plugin/common` |
| Language and attention | `bertQKVToContextPlugin`, `embLayerNormPlugin`, `disentangledAttentionPlugin` |
| Detection and spatial operations | `efficientNMSPlugin`, `priorBoxPlugin`, `roiAlignPlugin`, `cropAndResizePlugin` |
| 3D perception | `voxelGeneratorPlugin`, `pillarScatterPlugin`, `decodeBbox3DPlugin` |
| Tensor utilities | `scatterPlugin`, `scatterElementsPlugin`, `topkLastDimPlugin` |

Sources: [plugin/CMakeLists.txt:34-80]()[plugin/README.md:5-48]()

## Plugin categories and child pages

The built-in plugin set spans language and attention, detection, ROI and Mask R-CNN, 3D perception, normalization, and general tensor operations. The links below lead to the detailed pages; this parent page does not describe individual plugin kernels or their implementation contracts. [plugin/README.md:5-48]()[plugin/CMakeLists.txt:34-63]()

| Topic | Details |
|---|---|
| Registration and initialization | For `initLibNvInferPlugins()`, `PluginCreatorRegistry`, namespaces, CMake object libraries, export maps, and the VC subset, see [Plugin Registration and Initialization](#4.1). |
| Custom plugin development | For V3 interfaces, shared helpers, build conventions, and Python plugin options, see [Creating Custom Plugins](#4.2). |
| BERT and NLP | For QKV-to-context, embedding and skip layer normalization, and related plugins, see [BERT and NLP Plugins](#4.3). |
| Detection and NMS | For EfficientNMS, detection utilities, and related plugins, see [Detection and NMS Plugins](#4.4). |
| Mask R-CNN and ROI | For proposal, crop, ROI-align, and detection pipeline plugins, see [Mask R-CNN and ROI Plugins](#4.5). |
| 3D perception | For voxel, pillar-scatter, and bounding-box decode plugins, see [3D Perception Plugins](#4.6). |
| Normalization, attention, and miscellaneous | For normalization, attention, and other tensor-operation plugins, see [Normalization, Attention and Misc Plugins](#4.7). |

Sources: [plugin/README.md:5-48]()[plugin/CMakeLists.txt:34-63]()

## Plugin lifecycle at a glance

At a high level, applications initialize the built-in plugin library before relying on its registered creators. A creator registers with TensorRT’s plugin registry; during network construction, TensorRT can use registered plugin types as plugin layers. The exact implementation and runtime lifecycle vary by interface and plugin, so consult the relevant child page for details. [include/NvInferPlugin.h:29-38]()[plugin/api/inferPlugin.cpp:77-108]()[include/NvInfer.h:57-81]()

Sources: [include/NvInferPlugin.h:29-38]()[plugin/api/inferPlugin.cpp:77-108]()[include/NvInfer.h:57-81]()

---

