<!-- source: DeepWiki mcp.deepwiki.com · repo SetsunaYukiOvO/x64dbg-mcp · extra page Permission System and Security · fetched 2026-11-16 -->

# Permission System and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/MethodDispatcher.cpp](src/core/MethodDispatcher.cpp)
- [src/core/PermissionChecker.cpp](src/core/PermissionChecker.cpp)
- [src/core/ServerManager.cpp](src/core/ServerManager.cpp)
- [src/core/ServerManager.h](src/core/ServerManager.h)
- [src/handlers/BreakpointHandler.cpp](src/handlers/BreakpointHandler.cpp)
- [src/utils/StringUtils.h](src/utils/StringUtils.h)

</details>



The x64dbg-mcp plugin implements a multi-layered security model designed to protect the host debugger and the debugged process from unauthorized or accidental destructive operations. This system is centered around the `PermissionChecker` singleton, which validates every incoming JSON-RPC request before it reaches the business logic handlers.

## PermissionChecker Architecture

The `PermissionChecker` acts as a gatekeeper within the `MethodDispatcher` pipeline. It evaluates permissions based on two criteria: method-level access (via wildcard patterns) and capability-level access (fine-grained write permissions).

### Key Functions and Data Flow

1.  **Initialization**: During `ServerManager::Initialize`, the `PermissionChecker::Initialize` function is called [src/core/ServerManager.cpp:52-52](). It loads allowed method patterns from the `permissions.allowed_methods` configuration key [src/core/PermissionChecker.cpp:24-24]().
2.  **Method Validation**: When `MethodDispatcher::Dispatch` receives a request, it calls `IsMethodAllowed` [src/core/MethodDispatcher.cpp:36-36](). If this returns `false`, a `PermissionDeniedException` is thrown [src/core/MethodDispatcher.cpp:37-37]().
3.  **Propagation**: The `PermissionDeniedException` is caught by the `MethodDispatcher`, which uses `ResponseBuilder` to generate a JSON-RPC error response with the appropriate error code and message [src/core/MethodDispatcher.cpp:46-48]().

### Security Model Overview
The following diagram illustrates how a request from a client is gated by the security infrastructure before execution.

**Security Gating Pipeline**
```mermaid
graph TD
    subgraph "Client Space"
        A["MCP Client Request"]
    end

    subgraph "Core Infrastructure"
        B["MethodDispatcher::Dispatch"]
        C["PermissionChecker::IsMethodAllowed"]
        D["PermissionChecker::MatchesPattern"]
        E["StringUtils::WildcardMatch"]
    end

    subgraph "Business Layer"
        F["MethodHandler (e.g., BreakpointHandler::Set)"]
        G["Capability Check (e.g., IsBreakpointModificationAllowed)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E -- "Match Result" --> C
    C -- "Allowed" --> F
    C -- "Denied" --> H["Throw PermissionDeniedException"]
    F --> G
    G -- "Allowed" --> I["Execute SDK Operation"]
    G -- "Denied" --> H
```
Sources: [src/core/MethodDispatcher.cpp:31-54](), [src/core/PermissionChecker.cpp:59-74](), [src/core/PermissionChecker.cpp:123-129](), [src/utils/StringUtils.h:215-241]().

## Wildcard Matching for Methods

The system supports flexible method filtering using wildcard patterns (`*` and `?`). This allows administrators to restrict clients to specific subsets of functionality (e.g., read-only access to symbols and disassembly).

*   **Implementation**: Patterns are stored in a `std::set<std::string>` called `m_allowedMethods` [src/core/PermissionChecker.cpp:19-34]().
*   **Logic**: The `MatchesPattern` function handles the comparison [src/core/PermissionChecker.cpp:123-129]().
    *   If the pattern is exactly `*`, all methods are allowed [src/core/PermissionChecker.cpp:124-126]().
    *   Otherwise, it delegates to `StringUtils::WildcardMatch` [src/core/PermissionChecker.cpp:128-128]().
*   **Performance**: The system first checks for an exact match in the set before iterating through patterns to ensure high-performance dispatching [src/core/PermissionChecker.cpp:62-70]().

Sources: [src/core/PermissionChecker.cpp:59-74](), [src/utils/StringUtils.h:215-241]().

## Fine-Grained Capability Checks

Beyond method names, the system enforces specific permissions for sensitive debugger operations. These are often checked inside the `Handler` layer before invoking the `Business` managers.

| Permission Check | Configuration Key | Usage Context |
| :--- | :--- | :--- |
| `IsMemoryWriteAllowed` | `permissions.allow_memory_write` | Gating `memory.write`, `memory.allocate` |
| `IsRegisterWriteAllowed` | `permissions.allow_register_write` | Gating `register.set` |
| `IsScriptExecutionAllowed` | `permissions.allow_script_execution` | Gating `script.execute` |
| `IsBreakpointModificationAllowed`| `permissions.allow_breakpoint_modification` | Gating `breakpoint.set`, `breakpoint.delete` |

### Implementation Example: Breakpoint Modification
In `BreakpointHandler::Set`, the handler explicitly verifies the capability before proceeding:
```cpp
if (!PermissionChecker::Instance().IsBreakpointModificationAllowed()) {
    throw PermissionDeniedException("Setting breakpoint requires write permission");
}
```
[src/handlers/BreakpointHandler.cpp:28-30]()

## Exception Propagation and Error Handling

Security violations are handled through a specialized exception hierarchy.

1.  **Throwing**: When a check fails, the system throws a `PermissionDeniedException` [src/core/MethodDispatcher.cpp:37-37]().
2.  **Catching**: The `MethodDispatcher::Dispatch` catch block intercepts `MCPException` types [src/core/MethodDispatcher.cpp:46-46]().
3.  **Reporting**: The `ResponseBuilder::CreateErrorResponseFromMCPException` converts the exception into a standard JSON-RPC 2.0 error object [src/core/MethodDispatcher.cpp:48-48]().

**Permission System Entity Mapping**
```mermaid
classDiagram
    class PermissionChecker {
        +Instance() PermissionChecker$
        +Initialize()
        +IsMethodAllowed(method: string) bool
        +IsMemoryWriteAllowed() bool
        +IsBreakpointModificationAllowed() bool
        -m_allowedMethods: set<string>
        -MatchesPattern(pattern: string, method: string) bool
    }

    class MethodDispatcher {
        +Dispatch(request: JSONRPCRequest) JSONRPCResponse
    }

    class ConfigManager {
        +IsMemoryWriteAllowed() bool
        +Get(key: string, default: T) T
    }

    class BreakpointHandler {
        +Set(params: json) json
    }

    MethodDispatcher ..> PermissionChecker : "calls IsMethodAllowed"
    PermissionChecker ..> ConfigManager : "queries settings"
    BreakpointHandler ..> PermissionChecker : "calls IsBreakpointModificationAllowed"
    PermissionChecker ..> StringUtils : "uses WildcardMatch"
```
Sources: [src/core/PermissionChecker.cpp:11-14](), [src/core/MethodDispatcher.cpp:36-37](), [src/handlers/BreakpointHandler.cpp:28-30](), [src/core/ConfigManager.cpp:1-50]().

## Security Configuration

The security model is primarily configured via `config.json`. If the configuration fails to load, `PermissionChecker` falls back to a safe default state defined in `ConfigManager::GetDefaultConfig` to prevent accidental "allow-all" scenarios [src/core/PermissionChecker.cpp:41-56]().

*   **Default Behavior**: By default, `permissions.allow_breakpoint_modification` is `true` [src/core/PermissionChecker.cpp:89-89](), but general write access (`permissions.allow_write`) defaults to `false` [src/core/PermissionChecker.cpp:95-95]().
*   **Compatibility**: The `CanWrite()` method provides backward compatibility, returning `true` if the legacy `allow_write` is enabled OR if any specific write capability is granted [src/core/PermissionChecker.cpp:92-103]().

Sources: [src/core/PermissionChecker.cpp:16-57](), [src/core/PermissionChecker.cpp:92-103]().

---

