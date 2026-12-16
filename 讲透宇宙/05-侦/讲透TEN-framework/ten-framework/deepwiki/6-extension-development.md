<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-framework · page 6 Extension Development · fetched 2026-11-25 -->

# Extension Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_agents/agents/integration_tests/asr_guarder/tests/test_multi_language.py](ai_agents/agents/integration_tests/asr_guarder/tests/test_multi_language.py)
- [ai_agents/agents/integration_tests/asr_guarder/tests/test_reconnection.py](ai_agents/agents/integration_tests/asr_guarder/tests/test_reconnection.py)
- [ai_agents/agents/ten_packages/extension/assemblyai_asr_python/extension.py](ai_agents/agents/ten_packages/extension/assemblyai_asr_python/extension.py)
- [ai_agents/agents/ten_packages/extension/aws_asr_python/extension.py](ai_agents/agents/ten_packages/extension/aws_asr_python/extension.py)
- [ai_agents/agents/ten_packages/extension/aws_asr_python/manifest.json](ai_agents/agents/ten_packages/extension/aws_asr_python/manifest.json)
- [ai_agents/agents/ten_packages/extension/azure_asr_python/const.py](ai_agents/agents/ten_packages/extension/azure_asr_python/const.py)
- [ai_agents/agents/ten_packages/extension/azure_asr_python/extension.py](ai_agents/agents/ten_packages/extension/azure_asr_python/extension.py)
- [ai_agents/agents/ten_packages/extension/azure_asr_python/manifest.json](ai_agents/agents/ten_packages/extension/azure_asr_python/manifest.json)
- [ai_agents/agents/ten_packages/extension/azure_asr_python/property.json](ai_agents/agents/ten_packages/extension/azure_asr_python/property.json)
- [ai_agents/agents/ten_packages/extension/azure_asr_python/reconnect_manager.py](ai_agents/agents/ten_packages/extension/azure_asr_python/reconnect_manager.py)
- [ai_agents/agents/ten_packages/extension/azure_asr_python/requirements.txt](ai_agents/agents/ten_packages/extension/azure_asr_python/requirements.txt)
- [ai_agents/agents/ten_packages/extension/azure_asr_python/tests/test_connection_delay_metrics.py](ai_agents/agents/ten_packages/extension/azure_asr_python/tests/test_connection_delay_metrics.py)
- [ai_agents/agents/ten_packages/extension/azure_asr_python/tests/test_invalid_params.py](ai_agents/agents/ten_packages/extension/azure_asr_python/tests/test_invalid_params.py)
- [ai_agents/agents/ten_packages/extension/azure_asr_python/tests/test_unlimited_reconnect.py](ai_agents/agents/ten_packages/extension/azure_asr_python/tests/test_unlimited_reconnect.py)
- [ai_agents/agents/ten_packages/extension/coze_llm2_python/extension.py](ai_agents/agents/ten_packages/extension/coze_llm2_python/extension.py)
- [ai_agents/agents/ten_packages/extension/dify_llm2_python/extension.py](ai_agents/agents/ten_packages/extension/dify_llm2_python/extension.py)
- [ai_agents/agents/ten_packages/extension/oceanbase_powerrag_python/extension.py](ai_agents/agents/ten_packages/extension/oceanbase_powerrag_python/extension.py)
- [ai_agents/agents/ten_packages/extension/openai_llm2_python/extension.py](ai_agents/agents/ten_packages/extension/openai_llm2_python/extension.py)
- [ai_agents/agents/ten_packages/extension/polly_tts/property.json](ai_agents/agents/ten_packages/extension/polly_tts/property.json)
- [ai_agents/agents/ten_packages/extension/polly_tts/tests/conftest.py](ai_agents/agents/ten_packages/extension/polly_tts/tests/conftest.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/README.md](ai_agents/agents/ten_packages/extension/soniox_asr_python/README.md)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/config.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/config.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/dumper.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/dumper.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/extension.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/extension.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/manifest.json](ai_agents/agents/ten_packages/extension/soniox_asr_python/manifest.json)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/conftest.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/conftest.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_audio_config.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_audio_config.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_confidence.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_confidence.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_connection_delay_metrics.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_connection_delay_metrics.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_default_finalize_silence.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_default_finalize_silence.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_finalize.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_finalize.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_invalid_params.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_invalid_params.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_multilang.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_multilang.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_soniox_asr.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_soniox_asr.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_vendor_error.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_vendor_error.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/websocket.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/websocket.py)
- [ai_agents/agents/ten_packages/extension/tencent_asr_python/config.py](ai_agents/agents/ten_packages/extension/tencent_asr_python/config.py)
- [ai_agents/agents/ten_packages/extension/tencent_asr_python/extension.py](ai_agents/agents/ten_packages/extension/tencent_asr_python/extension.py)
- [ai_agents/agents/ten_packages/extension/tencent_asr_python/manifest.json](ai_agents/agents/ten_packages/extension/tencent_asr_python/manifest.json)
- [ai_agents/agents/ten_packages/extension/tencent_asr_python/property.json](ai_agents/agents/ten_packages/extension/tencent_asr_python/property.json)
- [ai_agents/agents/ten_packages/extension/tencent_asr_python/tencent_asr_client/client.py](ai_agents/agents/ten_packages/extension/tencent_asr_python/tencent_asr_client/client.py)
- [ai_agents/agents/ten_packages/extension/tencent_asr_python/tencent_asr_client/schemas.py](ai_agents/agents/ten_packages/extension/tencent_asr_python/tencent_asr_client/schemas.py)
- [ai_agents/agents/ten_packages/extension/tencent_asr_python/tencent_asr_client/ws_client.py](ai_agents/agents/ten_packages/extension/tencent_asr_python/tencent_asr_client/ws_client.py)
- [ai_agents/agents/ten_packages/extension/tencent_asr_python/tests/configs/property_en.json](ai_agents/agents/ten_packages/extension/tencent_asr_python/tests/configs/property_en.json)
- [ai_agents/agents/ten_packages/extension/tencent_asr_python/tests/configs/property_en_hotwords.json](ai_agents/agents/ten_packages/extension/tencent_asr_python/tests/configs/property_en_hotwords.json)
- [ai_agents/agents/ten_packages/extension/tencent_asr_python/tests/configs/property_invalid.json](ai_agents/agents/ten_packages/extension/tencent_asr_python/tests/configs/property_invalid.json)
- [ai_agents/agents/ten_packages/extension/tencent_asr_python/tests/configs/property_zh.json](ai_agents/agents/ten_packages/extension/tencent_asr_python/tests/configs/property_zh.json)
- [ai_agents/agents/ten_packages/extension/tencent_asr_python/tests/test_config.py](ai_agents/agents/ten_packages/extension/tencent_asr_python/tests/test_config.py)

</details>



This page provides an overview of extension development in the TEN Framework. Extensions are the fundamental building blocks that implement specific functionality (e.g., ASR, TTS, LLM) and can be composed into complex agent graphs. The TEN Framework supports extension development in C++, Go, Python, and Node.js, each with its own language binding and build system.

For specific topics, see:
- [6.1](#6.1) for detailed extension development guides including templates and project structure
- [6.2](#6.2) for language binding architecture and usage patterns
- [6.3](#6.3) - [6.5](#6.5) for domain-specific extension development (ASR, TTS, LLM)
- [6.6](#6.6) for extension testing strategies

## Extension Architecture

Extensions in TEN Framework are dynamically loadable modules that process messages (commands, data, audio frames, video frames) and communicate with other extensions through the `ten_runtime` core. Each extension:

1. Implements a lifecycle with initialization, start, message handling, and cleanup phases
2. Declares its capabilities and dependencies in `manifest.json`
3. Exposes configurable properties via `property.json`
4. Registers itself through an addon loader specific to its implementation language

### Extension in the TEN Runtime Context

```mermaid
graph TB
    subgraph App["Application Process"]
        Runtime["ten_runtime<br/>(Message Routing Engine)"]
        
        subgraph ExtA["Extension A"]
            AddonA["Addon Loader<br/>(python_addon_loader)"]
            ExtImplA["Extension Implementation<br/>(Python)"]
        end
        
        subgraph ExtB["Extension B"]
            AddonB["Addon Loader<br/>(nodejs_addon_loader)"]
            ExtImplB["Extension Implementation<br/>(Node.js)"]
        end
        
        subgraph ExtC["Extension C"]
            AddonC["Addon Loader<br/>(Native C++)"]
            ExtImplC["Extension Implementation<br/>(C++)"]
        end
    end
    
    Runtime --> AddonA
    Runtime --> AddonB
    Runtime --> AddonC
    
    AddonA --> ExtImplA
    AddonB --> ExtImplB
    AddonC --> ExtImplC
    
    ExtImplA -->|"send_cmd/send_data"| Runtime
    ExtImplB -->|"send_cmd/send_data"| Runtime
    ExtImplC -->|"send_cmd/send_data"| Runtime
```

**Extension Lifecycle in ten_runtime:**

```mermaid
stateDiagram-v2
    [*] --> Created: "Addon creates instance"
    Created --> Initialized: "on_init(ten_env)"
    Initialized --> Started: "on_start(ten_env)"
    Started --> Processing: "Ready to process messages"
    Processing --> Processing: "on_cmd/on_data/on_audio_frame/on_video_frame"
    Processing --> Stopping: "on_stop(ten_env)"
    Stopping --> Deinitialized: "on_deinit(ten_env)"
    Deinitialized --> [*]
```

Sources:
- [core/src/ten_runtime/binding/python/interface/ten_runtime/extension.py]()
- [core/src/ten_runtime/binding/python/interface/ten_runtime/async_extension.py]()
- [docs/development/how_to_develop_with_ext.md:163-191]()

## Multi-Language Extension Support

The TEN Framework supports four primary languages for extension development, each with different build systems and runtime integration:

| Language | Extension Base Class | Addon Loader | Build System | Use Cases |
|----------|---------------------|--------------|--------------|-----------|
| C++ | `ten::extension_t` | Native (direct linking) | GN + tgn | High-performance processing, real-time audio/video |
| Go | `ten.DefaultExtension` | `ten_runtime_go` (CGO bridge) | `go build` | Network services, concurrent processing |
| Python | `AsyncExtension` / `Extension` | `python_addon_loader` | pip + optional Cython | AI/ML integration, rapid prototyping |
| Node.js | TypeScript classes | `nodejs_addon_loader` (N-API) | TypeScript + npm/bun | Web services, async I/O |

### Language Binding Architecture

```mermaid
graph TB
    subgraph RuntimeCore["ten_runtime (C++)"]
        Engine["Extension Engine<br/>ten::extension_engine_t"]
        MsgSys["Message System<br/>cmd_t, data_t, audio_frame_t"]
        AddonMgr["Addon Manager<br/>Dynamic Loading"]
    end
    
    subgraph CppExt["C++ Extensions"]
        CppBase["ten::extension_t"]
        CppImpl["Custom C++ Extension"]
    end
    
    subgraph PythonStack["Python Stack"]
        PyAddon["python_addon_loader<br/>libten_runtime_python.so"]
        PyBinding["ten_runtime Python Package<br/>Extension, AsyncExtension"]
        PyExt["Custom Python Extension"]
    end
    
    subgraph GoStack["Go Stack"]
        GoRuntime["ten_runtime_go<br/>CGO Bridge"]
        GoBinding["ten_runtime Go Package<br/>DefaultExtension"]
        GoExt["Custom Go Extension"]
    end
    
    subgraph NodeStack["Node.js Stack"]
        NodeAddon["nodejs_addon_loader<br/>N-API Bridge"]
        NodeBinding["ten_runtime TypeScript/JS<br/>Extension Classes"]
        NodeExt["Custom Node.js Extension"]
    end
    
    Engine --> AddonMgr
    
    AddonMgr --> CppBase
    AddonMgr --> PyAddon
    AddonMgr --> GoRuntime
    AddonMgr --> NodeAddon
    
    CppBase --> CppImpl
    
    PyAddon --> PyBinding
    PyBinding --> PyExt
    
    GoRuntime --> GoBinding
    GoBinding --> GoExt
    
    NodeAddon --> NodeBinding
    NodeBinding --> NodeExt
    
    CppImpl -->|"Direct C++ API"| MsgSys
    PyExt -->|"Python Binding"| PyAddon
    GoExt -->|"CGO + Go Binding"| GoRuntime
    NodeExt -->|"N-API Binding"| NodeAddon
```

Sources:
- [.github/workflows/from_scratch.yml:377-788]()
- [core/src/ten_runtime/binding/python/interface/ten_runtime/__init__.py:1-197]()
- [docs/development/how_to_develop_with_ext.md:1-7]()

## Extension Development Workflow

The standard workflow for developing an extension across all languages follows these steps:

```mermaid
flowchart TD
    Start([Developer])
    
    Create["tman create extension &lt;name&gt;<br/>--template &lt;template_name&gt;"]
    
    InstallDeps["tman install --standalone<br/>(Installs ten_runtime + dependencies)"]
    
    Develop["Implement Extension Logic:<br/>- Lifecycle hooks<br/>- Message handlers<br/>- Business logic"]
    
    Build["tman run build<br/>(Language-specific compilation)"]
    
    Test["tman run test<br/>(Execute unit tests)"]
    
    Debug["Debug if needed:<br/>- VSCode debugger<br/>- GDB/LLDB (C++)<br/>- Go/Python debuggers"]
    
    Publish["tman publish<br/>(Upload to Cloud Store)"]
    
    Start --> Create
    Create --> InstallDeps
    InstallDeps --> Develop
    Develop --> Build
    Build --> Test
    Test --> Debug
    Debug --> Develop
    Test --> Publish
```

### Creating an Extension

Extensions are created using the `tman create` command with language-specific templates:

**Available Templates:**
- `default_extension_cpp` - Synchronous C++ extension
- `default_extension_go` - Go extension with CGO support
- `default_async_extension_python` - Async Python extension (recommended)
- `default_extension_python` - Synchronous Python extension
- `default_extension_nodejs` - TypeScript/Node.js extension

**Example Commands:**

```bash
# C++ extension
tman create extension my_ext_cpp --template default_extension_cpp

# Go extension
tman create extension my_ext_go --template default_extension_go --template-data class_name_prefix=MyExt

# Python async extension
tman create extension my_ext_python --template default_async_extension_python --template-data class_name_prefix=MyExt

# Node.js extension
tman create extension my_ext_nodejs --template default_extension_nodejs --template-data class_name_prefix=MyExt
```

Sources:
- [.github/workflows/from_scratch.yml:490-727]()
- [docs/development/how_to_develop_with_ext.md:42-49]()

### Extension Project Structure

All extensions share a common structure regardless of implementation language:

```mermaid
graph TD
    Root["Extension Root Directory"]
    
    Manifest["manifest.json<br/>(Metadata, API, Dependencies)"]
    Property["property.json<br/>(Default Configuration)"]
    
    Src["Source Files<br/>(Language-specific)"]
    Tests["tests/<br/>(Unit Tests)"]
    
    TenDir[".ten/app/ten_packages/<br/>(Installed Dependencies)"]
    
    Root --> Manifest
    Root --> Property
    Root --> Src
    Root --> Tests
    Root --> TenDir
    
    Src -->|"C++"| CppSrc["src/main.cc<br/>BUILD.gn"]
    Src -->|"Go"| GoSrc["extension.go<br/>go.mod"]
    Src -->|"Python"| PySrc["extension.py<br/>addon.py<br/>__init__.py"]
    Src -->|"Node.js"| NodeSrc["index.ts<br/>package.json"]
```

**File Purposes:**

| File | Purpose |
|------|---------|
| `manifest.json` | Extension metadata: type, name, version, API definitions, dependencies |
| `property.json` | Default property values, configuration schema |
| `extension.*` | Main extension implementation (lifecycle hooks, message handlers) |
| `addon.py` | Python addon registration (Python only) |
| `BUILD.gn` | GN build configuration (C++ only) |
| `go.mod` | Go module dependencies (Go only) |
| `package.json` | Node.js dependencies (Node.js only) |
| `tests/` | Unit tests using TEN test framework |

Sources:
- [docs/development/how_to_develop_with_ext.md:51-66]()
- [.github/workflows/from_scratch.yml:490-788]()

## Extension Base Classes and Lifecycle

### Class Hierarchy

**C++ Extension Classes:**

```mermaid
classDiagram
    class extension_t {
        +on_init(ten_env_t &)
        +on_start(ten_env_t &)
        +on_cmd(ten_env_t &, cmd_t)
        +on_data(ten_env_t &, data_t)
        +on_audio_frame(ten_env_t &, audio_frame_t)
        +on_video_frame(ten_env_t &, video_frame_t)
        +on_stop(ten_env_t &)
        +on_deinit(ten_env_t &)
    }
    
    class custom_extension_t {
        +on_init(ten_env_t &)
        +on_start(ten_env_t &)
        +on_cmd(ten_env_t &, cmd_t)
        +on_stop(ten_env_t &)
    }
    
    extension_t <|-- custom_extension_t
```

**Python Extension Classes:**

```mermaid
classDiagram
    class Extension {
        +on_init(ten_env: TenEnv)
        +on_start(ten_env: TenEnv)
        +on_cmd(ten_env: TenEnv, cmd: Cmd)
        +on_data(ten_env: TenEnv, data: Data)
        +on_audio_frame(ten_env: TenEnv, frame: AudioFrame)
        +on_video_frame(ten_env: TenEnv, frame: VideoFrame)
        +on_stop(ten_env: TenEnv)
        +on_deinit(ten_env: TenEnv)
    }
    
    class AsyncExtension {
        +async on_init(ten_env: AsyncTenEnv)
        +async on_start(ten_env: AsyncTenEnv)
        +async on_cmd(ten_env: AsyncTenEnv, cmd: Cmd)
        +async on_data(ten_env: AsyncTenEnv, data: Data)
        +async on_audio_frame(ten_env: AsyncTenEnv, frame: AudioFrame)
        +async on_video_frame(ten_env: AsyncTenEnv, frame: VideoFrame)
        +async on_stop(ten_env: AsyncTenEnv)
        +async on_deinit(ten_env: AsyncTenEnv)
    }
    
    class CustomAsyncExtension {
        +async on_start(ten_env: AsyncTenEnv)
        +async on_cmd(ten_env: AsyncTenEnv, cmd: Cmd)
    }
    
    AsyncExtension <|-- CustomAsyncExtension
```

**Go Extension Classes:**

```mermaid
classDiagram
    class DefaultExtension {
        +OnInit(tenEnv TenEnv)
        +OnStart(tenEnv TenEnv)
        +OnCmd(tenEnv TenEnv, cmd Cmd)
        +OnData(tenEnv TenEnv, data Data)
        +OnAudioFrame(tenEnv TenEnv, frame AudioFrame)
        +OnVideoFrame(tenEnv TenEnv, frame VideoFrame)
        +OnStop(tenEnv TenEnv)
        +OnDeinit(tenEnv TenEnv)
    }
    
    class CustomExtension {
        +OnStart(tenEnv TenEnv)
        +OnCmd(tenEnv TenEnv, cmd Cmd)
        +OnStop(tenEnv TenEnv)
    }
    
    DefaultExtension <|-- CustomExtension
```

### Lifecycle Hook Responsibilities

| Hook | Phase | Responsibility | Must Call |
|------|-------|----------------|-----------|
| `on_init` | Initialization | Load configuration, initialize resources | `ten_env.on_init_done()` |
| `on_start` | Startup | Start background tasks, connect to services | `ten_env.on_start_done()` |
| `on_cmd` | Message Processing | Handle command messages, return results | `ten_env.return_result()` |
| `on_data` | Message Processing | Handle data messages | N/A |
| `on_audio_frame` | Message Processing | Process audio frames | N/A |
| `on_video_frame` | Message Processing | Process video frames | N/A |
| `on_stop` | Shutdown | Stop background tasks, disconnect services | `ten_env.on_stop_done()` |
| `on_deinit` | Cleanup | Release resources, final cleanup | `ten_env.on_deinit_done()` |

Sources:
- [docs/development/how_to_develop_with_ext.md:163-191]()
- [core/src/ten_runtime/binding/python/interface/ten_runtime/__init__.py:135-197]()

## Extension Configuration Files

### manifest.json Structure

The `manifest.json` file declares extension metadata and capabilities:

```json
{
  "type": "extension",
  "name": "my_extension",
  "version": "0.1.0",
  "dependencies": [
    {
      "type": "system",
      "name": "ten_runtime",
      "version": "0.11.0"
    }
  ],
  "api": {
    "property": {
      "my_config_param": {
        "type": "string",
        "default": "default_value"
      }
    },
    "cmd_in": [
      {
        "name": "process_command",
        "property": {}
      }
    ],
    "cmd_out": [
      {
        "name": "result_command",
        "property": {}
      }
    ],
    "data_in": [
      {
        "name": "input_data"
      }
    ],
    "data_out": [
      {
        "name": "output_data"
      }
    ]
  }
}
```

### property.json Structure

The `property.json` file provides default configuration values:

```json
{
  "my_config_param": "production_value",
  "api_key": "${API_KEY}",
  "processing_mode": "async",
  "buffer_size": 1024
}
```

**Environment Variable Substitution:** Values like `${API_KEY}` are replaced at runtime from environment variables.

Sources:
- [.github/workflows/from_scratch.yml:198-209]()
- [docs/development/how_to_develop_with_ext.md:51-66]()

## Addon Registration and Loading

Extensions are loaded into `ten_runtime` through **addon loaders**. Each language has a specific addon loader mechanism:

### Addon Loader Architecture

```mermaid
graph TB
    subgraph RuntimeCore["ten_runtime Core"]
        AddonRegistry["Addon Registry<br/>_AddonManager"]
        ExtensionFactory["Extension Factory<br/>Creates Extension Instances"]
    end
    
    subgraph CppAddon["C++ Native Addon"]
        CppRegister["TEN_CPP_REGISTER_ADDON<br/>Macro Registration"]
        CppFactory["C++ Factory Function"]
    end
    
    subgraph PythonAddon["Python Addon"]
        PyLoader["python_addon_loader.so"]
        PyRegister["@register_addon_as_extension<br/>Decorator"]
        PyAddonClass["Addon Class<br/>on_create_instance()"]
    end
    
    subgraph GoAddon["Go Addon"]
        GoLoader["ten_runtime_go (CGO)"]
        GoRegister["Go Addon Registration"]
        GoFactory["Go Factory Function"]
    end
    
    subgraph NodeAddon["Node.js Addon"]
        NodeLoader["nodejs_addon_loader (N-API)"]
        NodeRegister["Node.js Addon Registration"]
        NodeFactory["Node.js Factory Function"]
    end
    
    AddonRegistry --> CppRegister
    AddonRegistry --> PyLoader
    AddonRegistry --> GoLoader
    AddonRegistry --> NodeLoader
    
    CppRegister --> CppFactory
    PyLoader --> PyRegister
    PyRegister --> PyAddonClass
    GoLoader --> GoRegister
    GoRegister --> GoFactory
    NodeLoader --> NodeRegister
    NodeRegister --> NodeFactory
    
    CppFactory --> ExtensionFactory
    PyAddonClass --> ExtensionFactory
    GoFactory --> ExtensionFactory
    NodeFactory --> ExtensionFactory
```

### Python Addon Registration Example

Python extensions use the `@register_addon_as_extension` decorator to register an addon:

```python
# addon.py
from ten_runtime import Addon, register_addon_as_extension, TenEnv
from .extension import MyExtension

@register_addon_as_extension("my_extension")
class MyExtensionAddon(Addon):
    def on_create_instance(self, ten_env: TenEnv, name: str, context) -> None:
        ten_env.log_info("Creating extension instance")
        ten_env.on_create_instance_done(MyExtension(name), context)
```

The `python_addon_loader` dynamically imports this module and instantiates the extension when requested by `ten_runtime`.

### Go Addon Registration Example

Go extensions register using the `ten_runtime_go` binding:

```go
package main

import (
    "ten_framework/ten_runtime"
)

type MyExtension struct {
    ten.DefaultExtension
}

func newExtension(name string) ten.Extension {
    return &MyExtension{}
}

func init() {
    // Register addon with ten_runtime_go
    ten.RegisterAddonAsExtension("my_extension", ten.NewDefaultExtensionAddon(newExtension))
}
```

Sources:
- [core/src/ten_runtime/binding/python/interface/ten_runtime/__init__.py:135-139]()
- [core/src/ten_runtime/binding/python/interface/ten_runtime/addon_manager.py]()
- [docs/development/how_to_develop_with_ext.md:518-531]()

## Building and Testing Extensions

### Build Process by Language

**C++ Extensions:**

1. Generate build configuration: `tgn gen <os> <arch> <build_type> -- ten_enable_standalone_test=true`
2. Compile: `tgn build <os> <arch> <build_type>` or `tman run build`
3. Output: Compiled test binary in `bin/` directory

**Go Extensions:**

1. `tman run test` automatically runs `go test` with CGO environment variables set
2. No separate build step needed (Go compiles on test)

**Python Extensions:**

1. No compilation needed for pure Python
2. Optional: Cythonize `.pyx` files using [core/src/ten_runtime/binding/python/tools/cython_compiler.py]()
3. Tests run directly with pytest

**Node.js Extensions:**

1. Compile TypeScript: `tsc` or `bun build`
2. Output: Compiled JavaScript in build directory
3. Tests run with Node.js test framework

### Running Tests

All extensions support `tman run test`:

```bash
# Install dependencies first
tman install --standalone

# Run tests
tman run test
```

This executes language-specific test frameworks:
- C++: GoogleTest via compiled test binary
- Go: `go test` with proper CGO flags
- Python: pytest with TEN test framework
- Node.js: Node.js test runner

Sources:
- [.github/workflows/from_scratch.yml:526-585]()
- [docs/development/how_to_develop_with_ext.md:108-158]()
- [tests/ten_runtime/integration/python/go_app_cythonize/test_case.py:25-91]()

## Extension Testing Framework

### TEN Test Framework Architecture

```mermaid
graph TB
    TestRunner["Test Runner<br/>(pytest/go test/gtest)"]
    
    Tester["ExtensionTester<br/>Test Orchestrator"]
    
    TestEnv["TenEnvTester<br/>Test Environment"]
    
    Extension["Extension Under Test"]
    
    MockRuntime["Mock ten_runtime<br/>(Test Mode)"]
    
    TestRunner --> Tester
    Tester --> TestEnv
    TestEnv --> MockRuntime
    MockRuntime --> Extension
    Extension -->|"Messages"| MockRuntime
    MockRuntime -->|"Results"| TestEnv
    TestEnv -->|"Assertions"| Tester
```

### Test Framework Classes

**Python:**
- `ExtensionTester` / `AsyncExtensionTester`: Base test class
- `TenEnvTester` / `AsyncTenEnvTester`: Test environment for sending messages and verifying results

**C++:**
- `extension_tester_t`: Base test class
- `ten_env_tester_t`: Test environment

**Go:**
- `DefaultExtensionTester`: Base test class
- `TenEnvTester`: Test environment

### Example Test Structure (Python)

```python
from ten_runtime import AsyncExtensionTester, AsyncTenEnvTester, Cmd, StatusCode

class MyExtensionTester(AsyncExtensionTester):
    async def on_start(self, ten_env: AsyncTenEnvTester) -> None:
        # Send test command
        cmd = Cmd.create("test_command")
        result, err = await ten_env.send_cmd(cmd)
        
        # Verify result
        if err or result.get_status_code() != StatusCode.OK:
            ten_env.stop_test(TenError(...))
        else:
            ten_env.stop_test()

def test_my_extension():
    tester = MyExtensionTester()
    tester.set_test_mode_single("my_extension")
    err = tester.run()
    assert err is None
```

Sources:
- [docs/development/how_to_develop_with_ext.md:533-567]()
- [core/src/ten_runtime/binding/python/interface/ten_runtime/__init__.py:150-151]()
- [tests/ten_runtime/integration/pytest.ini:1-11]()

## Common Development Patterns

### Environment Variable Configuration

Extensions commonly use environment variables for sensitive configuration (API keys, endpoints):

```python
# In on_start()
async def on_start(self, ten_env: AsyncTenEnv) -> None:
    api_key = ten_env.get_property_string("api_key")  # From property.json
    # api_key resolves ${API_KEY} from environment
```

### Message Flow Pattern

```mermaid
sequenceDiagram
    participant Sender as "Extension A"
    participant Runtime as "ten_runtime"
    participant Receiver as "Extension B"
    
    Sender->>Runtime: send_cmd(cmd, callback)
    Runtime->>Receiver: on_cmd(ten_env, cmd)
    Receiver->>Receiver: Process command
    Receiver->>Runtime: return_result(cmd_result)
    Runtime->>Sender: callback(cmd_result)
```

### Async Extension Pattern (Python)

Python's `AsyncExtension` enables efficient I/O-bound operations:

```python
class MyAsyncExtension(AsyncExtension):
    async def on_cmd(self, ten_env: AsyncTenEnv, cmd: Cmd) -> None:
        # Can use async libraries directly
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                data = await response.json()
        
        result = CmdResult.create(StatusCode.OK, cmd)
        await ten_env.return_result(result)
```

Sources:
- [docs/development/how_to_develop_with_ext.md:487-516]()
- [core/src/ten_runtime/binding/python/interface/ten_runtime/async_extension.py]()

## Deployment and Distribution

### Local Development

Extensions under development are installed locally using:

```bash
tman install --standalone
```

This installs the extension and its dependencies in `.ten/app/ten_packages/` for testing.

### Publishing to Cloud Store

After development and testing, extensions can be published:

```bash
tman publish
```

This uploads the extension to the TEN Cloud Store, making it available for `tman install extension <name>`.

### Using Published Extensions

Other developers can install published extensions:

```bash
tman install extension my_extension
```

This downloads the extension from the cloud store and integrates it into the current project's `ten_packages/` directory.

Sources:
- [.github/workflows/from_scratch.yml:213-232]()
- [docs/getting-started/quick-start.md:267-274]()

## Platform and Compiler Considerations

### Python Binding DLL Loading (Windows)

On Windows, Python 3.8+ requires explicit DLL directory registration. The `ten_runtime_python` binding handles this automatically in `__init__.py`:

[core/src/ten_runtime/binding/python/interface/ten_runtime/__init__.py:37-111]()

Key aspects:
- Adds `ten_runtime_python/lib` and `ten_runtime/lib` to DLL search path
- Detects and adds MinGW bin directories for `libgcc_s_seh-1.dll` and `libwinpthread-1.dll`
- Uses `os.add_dll_directory()` to make DLLs discoverable

### Cython Compilation for Python Extensions

Python extensions can optionally use Cython for performance. The compilation script handles platform-specific concerns:

[core/src/ten_runtime/binding/python/tools/cython_compiler.py:1-241]()

Key features:
- Auto-detects MinGW vs MSVC on Windows
- Adds `-DMS_WIN64` for MinGW to fix `SIZEOF_VOID_P` mismatch
- Uses short temp directory on Windows to avoid path length limits
- Patches MinGW linker to avoid `.def` file issues

### Virtual Environment Integration

For Go/C++ apps with Python extensions, tests activate the virtual environment:

```python
venv_path = os.path.join(app_root_path, ".venv")
if os.path.exists(venv_path):
    my_env["VIRTUAL_ENV"] = venv_path
    if sys.platform == "win32":
        venv_bin_dir = os.path.join(venv_path, "Scripts")
        site_packages = os.path.join(venv_path, "Lib", "site-packages")
        my_env["PYTHONPATH"] = site_packages + os.pathsep + my_env.get("PYTHONPATH", "")
    else:
        venv_bin_dir = os.path.join(venv_path, "bin")
    my_env["PATH"] = venv_bin_dir + os.pathsep + my_env["PATH"]
```

Sources:
- [tests/ten_runtime/integration/python/go_app_cythonize/test_case.py:135-163]()
- [tests/ten_runtime/integration/python/go_app_python/test_case.py:65-92]()

## CI/CD Integration

The TEN Framework CI/CD pipeline validates extension development workflows across platforms:

### Extension Creation and Testing Flow (CI)

```mermaid
flowchart TD
    Setup["Setup Environment:<br/>- Python 3.10<br/>- Go 1.20+<br/>- Node.js 22<br/>- tman via package manager"]
    
    InstallTGN["Install tgn<br/>(for C++ extensions)"]
    
    CreateCpp["Create C++ Extension<br/>tman create extension test_ext_cpp"]
    CreateGo["Create Go Extension<br/>tman create extension test_ext_go"]
    CreatePy["Create Python Extension<br/>tman create extension test_ext_python"]
    CreateNode["Create Node.js Extension<br/>tman create extension test_ext_nodejs"]
    
    InstallDeps["tman install --standalone"]
    
    BuildCpp["Build C++ Extension<br/>tman run build"]
    TestCpp["Test C++ Extension<br/>tman run test"]
    
    TestGo["Test Go Extension<br/>tman run test"]
    
    TestPy["Test Python Extension<br/>tman run test"]
    
    BuildNode["Build Node.js Extension<br/>tman run build (tsc)"]
    TestNode["Test Node.js Extension<br/>tman run test"]
    
    Setup --> InstallTGN
    
    InstallTGN --> CreateCpp
    InstallTGN --> CreateGo
    InstallTGN --> CreatePy
    InstallTGN --> CreateNode
    
    CreateCpp --> InstallDeps
    CreateGo --> InstallDeps
    CreatePy --> InstallDeps
    CreateNode --> InstallDeps
    
    InstallDeps --> BuildCpp
    InstallDeps --> TestGo
    InstallDeps --> TestPy
    InstallDeps --> BuildNode
    
    BuildCpp --> TestCpp
    BuildNode --> TestNode
```

The `from_scratch` workflow validates the complete extension development experience on Linux (x64/ARM64) and macOS (x64/ARM64):

[.github/workflows/from_scratch.yml:100-484]()

Key validation steps:
1. Install `tman` via package manager (apt/Homebrew)
2. Install `tgn` build tool for C++ support
3. Create extensions in all four languages
4. Install dependencies with `tman install --standalone`
5. Build compiled extensions (C++, Node.js)
6. Run tests with `tman run test`

Sources:
- [.github/workflows/from_scratch.yml:1-806]()
- [.github/workflows/tman_full_linux_arm64.yml:1-308]()

---

