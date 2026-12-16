<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 11 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/server/server-chat.cpp](tools/server/server-chat.cpp)
- [tools/server/server-chat.h](tools/server/server-chat.h)
- [tools/server/tests/conftest.py](tools/server/tests/conftest.py)
- [tools/server/tests/requirements.txt](tools/server/tests/requirements.txt)
- [tools/server/tests/tests.sh](tools/server/tests/tests.sh)
- [tools/server/tests/unit/test_compat_anthropic.py](tools/server/tests/unit/test_compat_anthropic.py)
- [tools/server/tests/unit/test_mcp_servers.py](tools/server/tests/unit/test_mcp_servers.py)
- [tools/server/tests/unit/test_slot_save.py](tools/server/tests/unit/test_slot_save.py)
- [tools/server/tests/unit/test_template.py](tools/server/tests/unit/test_template.py)
- [tools/server/tests/unit/test_tool_call.py](tools/server/tests/unit/test_tool_call.py)
- [tools/server/tests/unit/test_vision_api.py](tools/server/tests/unit/test_vision_api.py)

</details>



This document covers the testing infrastructure and development workflows for KoboldCpp. It explains the Python-based test framework, test organization, logging systems, and performance testing approaches. For information about the build system and compilation, see [Build System and Deployment](#9). For API endpoint specifications, see [API Reference](#10).

## Overview

KoboldCpp uses a Python-based testing framework built on `pytest` to validate server endpoints, backend functionality, and multi-modal capabilities. The testing infrastructure provides server lifecycle management, parallel test execution, and comprehensive assertion utilities. The logging system supports multiple verbosity levels with color-coded output for debugging and monitoring.

```mermaid
graph TB
    subgraph "Test Framework"
        PYTEST["pytest Test Runner"]
        UTILS["tools/server/tests/utils.py<br/>ServerProcess Class"]
        PRESETS["ServerPreset Factory<br/>Model Configurations"]
    end

    subgraph "Test Suites"
        UNIT_CHAT["test_chat_completion.py<br/>Chat API Tests"]
        UNIT_VISION["test_vision_api.py<br/>Vision & Multi-modal Tests"]
        UNIT_ROUTER["test_router.py<br/>Router Mode Tests"]
        UNIT_EMBED["test_embeddings.py<br/>Embeddings Tests"]
        UNIT_TOOL["test_tool_call.py<br/>Tool Call Tests"]
        UNIT_MCP["test_mcp_servers.py<br/>MCP Server Tests"]
        UNIT_SLOT["test_slot_save.py<br/>Slot Save/Restore Tests"]
        UNIT_TEMPLATE["test_template.py<br/>Chat Template Tests"]
        UNIT_COMPAT_ANTHROPIC["test_compat_anthropic.py<br/>Anthropic API Compatibility"]
        UNIT_OTHER["Other Unit Tests"]
    end

    subgraph "Server Under Test"
        KCPP_PY["koboldcpp.py<br/>Python Orchestrator"]
        SERVER_HTTP["server-http.cpp<br/>HTTP Server Context"]
        KCPP_SO["koboldcpp_default.so<br/>C++ Shared Library"]
    end

    subgraph "Logging System"
        LOGAPI["common/log.h<br/>LOG_* Macros"]
        LOGIMPL["common/log.cpp<br/>common_log"]
        WORKER["Worker Thread<br/>Ring Buffer"]
    end

    PYTEST --> UTILS
    UTILS --> PRESETS
    PRESETS --> KCPP_PY

    PYTEST --> UNIT_CHAT
    PYTEST --> UNIT_VISION
    PYTEST --> UNIT_ROUTER
    PYTEST --> UNIT_EMBED
    PYTEST --> UNIT_TOOL
    PYTEST --> UNIT_MCP
    PYTEST --> UNIT_SLOT
    PYTEST --> UNIT_TEMPLATE
    PYTEST --> UNIT_COMPAT_ANTHROPIC
    PYTEST --> UNIT_OTHER

    UNIT_CHAT --> UTILS
    UNIT_VISION --> UTILS
    UNIT_ROUTER --> UTILS
    UNIT_EMBED --> UTILS
    UNIT_TOOL --> UTILS
    UNIT_MCP --> UTILS
    UNIT_SLOT --> UTILS
    UNIT_TEMPLATE --> UTILS
    UNIT_COMPAT_ANTHROPIC --> UTILS
    UNIT_OTHER --> UTILS

    UTILS --> KCPP_PY
    KCPP_PY --> SERVER_HTTP
    SERVER_HTTP --> KCPP_SO

    KCPP_SO --> LOGAPI
    LOGAPI --> LOGIMPL
    LOGIMPL --> WORKER
```

**Sources:** [tools/server/tests/utils.py:1-40](), [common/log.h:1-119](), [common/log.cpp:1-465]()

## Test Framework Architecture

### ServerProcess Class

The `ServerProcess` class in `utils.py` provides complete lifecycle management for test server instances. It handles server startup, configuration, HTTP communication, and cleanup. It is the core harness used to spawn `koboldcpp.py` or the underlying `llama-server` for integration testing.

**Sources:** [tools/server/tests/utils.py:45-316]()

### ServerPreset Factory

The `ServerPreset` class provides pre-configured server instances for common test scenarios, such as loading specific small models from HuggingFace for CI/CD efficiency.

| Preset | Model Source | Capabilities Tested |
|--------|--------------|---------------------|
| `tinyllama2()` | `tinyllama2` | Basic text completion [tools/server/tests/unit/test_basic.py:5-5]() |
| `tinygemma3()` | `ggml-org/tinygemma3-GGUF` | Vision, Multi-modal [tools/server/tests/unit/test_vision_api.py:41-41]() |
| `router()` | N/A | Multi-model routing [tools/server/tests/utils.py:560-569]() |

**Sources:** [tools/server/tests/utils.py:436-569](), [tools/server/tests/unit/test_vision_api.py:37-41]()

## Test Suite Organization

### Vision and Multi-modal Tests
The `test_vision_api.py` suite validates the integration of vision models (e.g., LLaVA, Gemma 3) and ensures that image data passed via Base64 or URL is correctly processed by the backend.

**Key Components:**
- **Capability Check:** Validates that the `/models` endpoint correctly reports `multimodal` capability when a vision model is loaded [tools/server/tests/unit/test_vision_api.py:43-51]().
- **Vision Chat:** Tests `/chat/completions` with image payloads [tools/server/tests/unit/test_vision_api.py:77-99]().
- **Vision Embeddings:** Ensures that multimodal embeddings are stable and distinct from text-only embeddings [tools/server/tests/unit/test_vision_api.py:140-161]().

**Sources:** [tools/server/tests/unit/test_vision_api.py:1-162]()

### Router Mode Tests
Validates the orchestration of multiple model processes. Tests include model autoloading, LRU (Least Recently Used) unloading logic, and tag-based routing.

**Sources:** [tools/server/tests/unit/test_router.py:1-50]()

### Tool Call Tests
The `test_tool_call.py` suite verifies the server's ability to handle tool definitions and generate tool calls in responses. It includes tests for various tool types and ensures correct parsing of tool arguments.

**Key Components:**
- **Tool Definition:** Defines `TEST_TOOL`, `PYTHON_TOOL`, and `WEATHER_TOOL` for testing different tool call scenarios [tools/server/tests/unit/test_tool_call.py:46-98]().
- **Completion with Required Tool:** Tests that the model correctly invokes a tool when `tool_choice` is set to "required" [tools/server/tests/unit/test_tool_call.py:100-127]().

**Sources:** [tools/server/tests/unit/test_tool_call.py:1-166]()

### MCP Server Tests
The `test_mcp_servers.py` suite focuses on the Multi-tool Chat Protocol (MCP) integration, ensuring that external tool servers can be correctly configured, discovered, and invoked by the `llama-server`.

**Key Components:**
- **Tool Listing:** Verifies that MCP tools appear in the `/tools` endpoint with the correct naming convention (e.g., `echo_echo`) [tools/server/tests/unit/test_mcp_servers.py:47-80]().
- **Tool Invocation:** Tests the successful invocation of MCP tools via `POST /tools` and validates their return values [tools/server/tests/unit/test_mcp_servers.py:84-115]().
- **Error Handling:** Ensures that misconfigured MCP servers do not crash the main `llama-server` [tools/server/tests/unit/test_mcp_servers.py:119-143]().

**Sources:** [tools/server/tests/unit/test_mcp_servers.py:1-204]()

### Slot Save/Restore Tests
The `test_slot_save.py` suite validates the functionality of saving and restoring context slots, including handling legacy token list formats and multimodal contexts.

**Key Components:**
- **Basic Save/Restore:** Tests saving a slot's state and restoring it, verifying that cached prompts are correctly utilized after restoration [tools/server/tests/unit/test_slot_save.py:20-77]().
- **Legacy Format Support:** Ensures compatibility with older slot save formats by rewriting and restoring a legacy token list [tools/server/tests/unit/test_slot_save.py:79-130]().
- **Multimodal Slot Save/Restore:** Verifies that slots containing image data can also be saved and restored correctly [tools/server/tests/unit/test_slot_save.py:188-191]().

**Sources:** [tools/server/tests/unit/test_slot_save.py:1-191]()

### Chat Template Tests
The `test_template.py` suite verifies the correct application of chat templates, including reasoning modes, date insertion, and generation prompts.

**Key Components:**
- **Reasoning Mode:** Tests how different `reasoning` settings (`on`, `off`, `auto`) affect the generated prompt's ending for various chat templates [tools/server/tests/unit/test_template.py:26-58]().
- **Date Insertion:** Validates that chat templates correctly insert the current date into the prompt based on specified formats [tools/server/tests/unit/test_template.py:60-82]().
- **Generation Prompt:** Checks if the `add_generation_prompt` flag correctly appends the assistant's turn prompt to the generated output [tools/server/tests/unit/test_template.py:84-106]().

**Sources:** [tools/server/tests/unit/test_template.py:1-106]()

### Anthropic API Compatibility Tests
The `test_compat_anthropic.py` suite ensures that the KoboldCpp server's `/v1/messages` endpoint correctly emulates the Anthropic Messages API.

**Key Components:**
- **Basic Messages:** Verifies the structure and content of responses for basic text messages, including `type`, `role`, `content`, `stop_reason`, and `usage` fields [tools/server/tests/unit/test_compat_anthropic.py:42-73]().
- **System Prompts and Multipart Content:** Tests handling of system prompts and messages with multiple content blocks [tools/server/tests/unit/test_compat_anthropic.py:75-113]().
- **Streaming Messages:** Validates the streaming behavior, ensuring correct event types (`message_start`, `content_block_delta`, `message_stop`) and their content [tools/server/tests/unit/test_compat_anthropic.py:135-183]().
- **Vision Integration:** Includes tests for multimodal messages with image data, ensuring proper processing and response structure [tools/server/tests/unit/test_compat_anthropic.py:206-240]().

**Sources:** [tools/server/tests/unit/test_compat_anthropic.py:1-183]()

## Continuous Integration (CI)

KoboldCpp utilizes GitHub Actions for automated building and testing across Windows, Linux, and macOS.

```mermaid
graph TB
    subgraph "CI Pipelines"
        LINUX["kcpp-build-release-linux.yaml"]
        WIN["kcpp-build-release-win.yaml"]
        MAC["kcpp-build-release-macos.yaml"]
        ROCM["kcpp-build-release-linux-rocm.yaml"]
    end

    subgraph "Build Tasks"
        MAKE["make LLAMA_PORTABLE=1"]
        CMAKE["cmake -DLLAMA_CUBLAS=ON"]
        PYINST["PyInstaller Packaging"]
    end

    LINUX --> MAKE
    WIN --> CMAKE
    WIN --> PYINST
    MAC --> MAKE
    MAC --> PYINST
    ROCM --> MAKE
```

**Key CI Workflows:**
- **Linux:** Builds CUDA 12.1 and No-CUDA variants [ .github/workflows/kcpp-build-release-linux.yaml:11-14]().
- **Windows:** Builds with MSVC/CMake for CUDA and `win64devkit` (MinGW) for Vulkan/CPU [.github/workflows/kcpp-build-release-win.yaml:96-108]().
- **Legacy Support:** Specific workflows for "OldPC" (No-AVX2) and CUDA 11 compatibility [.github/workflows/kcpp-build-release-win-oldpc.yaml:93-108]().
- **macOS:** Builds with `LLAMA_METAL=1` and packages for ARM64 [.github/workflows/kcpp-build-release-macos.yaml:34-40]().

**Sources:** [.github/workflows/kcpp-build-release-linux.yaml:1-82](), [.github/workflows/kcpp-build-release-win.yaml:1-130](), [.github/workflows/kcpp-build-release-macos.yaml:1-59]()

## Performance Profiling and Benchmarking

For detailed guidance on performance metrics, benchmarking tools like `llama-bench`, and the `fit-params` utility, see [Performance Profiling and Benchmarking](#11.2).

### fit-params Utility
The `fit-params` tool is used to calculate optimal memory distribution across multiple GPUs and determine if a model will fit within available VRAM before execution.

### llama-bench
Native benchmarking tool included in the `tools` target. It measures prompt processing (PP) and token generation (TG) throughput.

**Sources:** [.github/workflows/kcpp-build-release-win.yaml:155-185](), [.github/workflows/kcpp-build-release-macos.yaml:42-46]()

## Testing Framework Details

For a deep dive into the `ServerProcess` test harness, integration tests, and executing the suite via `pytest`, see [Testing Framework](#11.1).

---

