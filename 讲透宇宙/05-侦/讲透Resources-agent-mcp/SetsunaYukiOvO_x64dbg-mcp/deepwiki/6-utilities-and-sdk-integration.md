<!-- source: DeepWiki mcp.deepwiki.com · repo SetsunaYukiOvO/x64dbg-mcp · page 6 Utilities and SDK Integration · fetched 2026-11-16 -->

# Utilities and SDK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/X64DBGBridge.h](src/core/X64DBGBridge.h)
- [src/utils/StringUtils.h](src/utils/StringUtils.h)

</details>



The **Utilities and SDK Integration** layer provides the foundational cross-cutting concerns required for the x64dbg-mcp plugin to operate. This layer is divided into two primary domains: a robust header-only utility library for string and thread management, and a sophisticated bridge layer that abstracts the x64dbg Plugin SDK to support multiple architectures and headless compilation modes.

### System Architecture Overview

The following diagram illustrates how the utility and SDK layers bridge the gap between high-level business logic and the low-level x64dbg debugger core.

**Utility and SDK Integration Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["String Manipulation"]
        B["Async Task Execution"]
        C["Debugger SDK Access"]
    end

    subgraph "Code Entity Space (src/utils/ & src/core/)"
        A --> U1["MCP::StringUtils"]
        B --> U2["MCP::ThreadPool"]
        C --> B1["X64DBGBridge.h"]
        
        subgraph "Bridge Components"
            B1 --> B1a["XDBG_SDK_AVAILABLE (Guard)"]
            B1 --> B1b["XDBG_ARCH_X64 (Typedefs)"]
            B1 --> B1c["XDBGHelper (Static Utils)"]
        end
    end

    U1 -.-> |"Used by"| B1
    U2 -.-> |"Used by"| BusinessLogic["Business Layer Managers"]
    B1 -.-> |"Wraps"| X64DBG["x64dbg/x32dbg SDK"]
```
Sources: [src/utils/StringUtils.h:12-13](), [src/core/X64DBGBridge.h:1-20](), [src/core/X64DBGBridge.h:234-239]()

---

### StringUtils and ThreadPool

The plugin relies heavily on `MCP::StringUtils` for data transformation between the debugger's raw bytes and the JSON-RPC interface's text-based requirements. This header-only library provides critical functions for address parsing, hex encoding, and UTF-8 validation.

Additionally, the `ThreadPool` class manages asynchronous execution for long-running debugger tasks (such as memory scanning or PE unpacking), ensuring the main debugger thread remains responsive.

| Component | Key Functions / Responsibilities |
| :--- | :--- |
| **Address Parsing** | `ParseAddress` handles hex (0x) and decimal auto-detection [src/utils/StringUtils.h:173-192](). |
| **Data Encoding** | `HexToBytes` and `BytesToHex` for memory data transmission [src/utils/StringUtils.h:108-156](). |
| **Pattern Matching** | `WildcardMatch` and `WildcardMatchUtf8` for symbol and permission filtering [src/utils/StringUtils.h:215-250](). |
| **Concurrency** | `ThreadPool` manages worker threads and task queues via the `Enqueue` template. |

For implementation details and API signatures, see **[StringUtils and ThreadPool](#6.1)**.

Sources: [src/utils/StringUtils.h:13-156](), [src/utils/StringUtils.h:173-250]()

---

### x64dbg Plugin SDK Integration

The integration layer, centered around `X64DBGBridge.h`, serves as a hardware abstraction layer for the plugin. It allows the codebase to remain consistent regardless of whether it is targeting x64 (dp64) or x86 (dp32).

#### Key Integration Features:
*   **Architecture Abstraction**: Uses `XDBG_ARCH_X64` to define the `duint` type (uint64_t vs uint32_t) ensuring pointer-size compatibility [src/core/X64DBGBridge.h:32-36]().
*   **Conditional Compilation**: The `XDBG_SDK_AVAILABLE` macro allows the project to be compiled even without the full SDK headers, using mock stub implementations for testing and CI [src/core/X64DBGBridge.h:12-25]().
*   **SDK Wrapping**: Consolidates headers like `_plugins.h`, `_dbgfunctions.h`, and `_scriptapi_*.h` into a single include point [src/core/X64DBGBridge.h:14-20]().

**SDK Bridge Entity Relationship**
```mermaid
classDiagram
    class X64DBGBridge {
        <<header>>
        +XDBG_SDK_AVAILABLE
        +XDBG_ARCH_X64
    }
    class XDBGHelper {
        +IsSDKAvailable() bool
    }
    class duint {
        <<typedef>>
        uint64_t / uint32_t
    }
    class MockStubs {
        +DbgMemRead()
        +DbgCmdExec()
        +DbgSetBreakpoint()
    }

    X64DBGBridge <|-- XDBGHelper
    X64DBGBridge o-- duint
    X64DBGBridge ..> MockStubs : "Fallback if SDK missing"
```
Sources: [src/core/X64DBGBridge.h:12-36](), [src/core/X64DBGBridge.h:98-122](), [src/core/X64DBGBridge.h:234-240]()

For details on the bundled third-party libraries (Jansson, LZ4, XEDParse) and the SDK structure, see **[x64dbg Plugin SDK Integration](#6.2)**.

---

### Sub-pages
*   **[StringUtils and ThreadPool](#6.1)**: Deep dive into string manipulation, UTF-8 fixing, and async task management.
*   **[x64dbg Plugin SDK Integration](#6.2)**: Technical reference for the bridge layer, architecture-specific types, and SDK mock stubs.

---

