<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright-mcp · page 3 Tool System · fetched 2026-11-13 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/capabilities.spec.ts](tests/capabilities.spec.ts)

</details>



The Playwright MCP tool system exposes browser automation capabilities through a modular, capability-based architecture. Tools are organized into feature sets that can be selectively enabled, leveraging Playwright's accessibility tree to provide structured, deterministic automation without requiring vision models or screenshot analysis.

This page provides a high-level overview of how tools are organized, registered, and executed. For detailed documentation of specific tools, capabilities, and parameters, see the child pages:
- **Tool Architecture and Capabilities**: For details on the capability system, `--caps` flags, and automated documentation generation. See [Tool Architecture and Capabilities](#3.1).
- **Core Browser Automation Tools**: For details on core navigation, clicks, typing, and ref-based targeting. See [Core Browser Automation Tools](#3.2).
- **Capability-Gated Tools**: For details on opt-in vision, PDF, testing assertions, and security implications of `browser_run_code_unsafe`. See [Capability-Gated Tools](#3.3).

## Tool Organization by Capability

The tool system organizes browser automation functions into capability-based feature sets defined by `ToolCapability` [config.d.ts:19-31](). Each capability represents a logical grouping of related tools that can be independently enabled or disabled through configuration [config.d.ts:131-137](). By default, a core set of tools is available, while specialized features like `vision` or `pdf` must be explicitly enabled via the `--caps` flag or configuration file [tests/capabilities.spec.ts:49-56]().

### Tool Registry and Capability Resolution

Diagram: Tool Registry Resolution Flow
```mermaid
graph TB
    Config["Config.capabilities<br/>Array<ToolCapability>"] --> Resolver[CapabilityResolver]
    Args["CLI Arguments<br/>--caps=vision,pdf"] --> Resolver
    
    Resolver --> CoreEnabled[Core Enabled]
    Resolver --> OptionalEnabled[Optional Enabled]
    
    CoreEnabled --> CapCore["core"]
    CoreEnabled --> CapTabs["core-tabs"]
    CoreEnabled --> CapInstall["core-install"]
    
    OptionalEnabled --> CapVision["vision"]
    OptionalEnabled --> CapPdf["pdf"]
    OptionalEnabled --> CapTesting["testing"]
    OptionalEnabled --> CapDevTools["devtools"]
    
    CapCore --> CoreTools[CoreTools]
    CapTabs --> TabTools[TabTools]
    CapInstall --> InstallTools[InstallTools]
    
    CapVision --> VisionTools[VisionTools]
    CapPdf --> PDFTools[PDFTools]
    CapTesting --> TestingTools[TestingTools]
    CapDevTools --> DevToolsTools[DevToolsTools]
    
    CoreTools --> BrowserTools["tools.browserTools[]<br/>Array<Tool>"]
    TabTools --> BrowserTools
    InstallTools --> BrowserTools
    VisionTools --> BrowserTools
    PDFTools --> BrowserTools
    TestingTools --> BrowserTools
    DevToolsTools --> BrowserTools
    
    BrowserTools --> MCPServer["MCPServer<br/>listTools() response"]
```

**Sources:** [config.d.ts:19-31](), [tests/capabilities.spec.ts:19-47](), [tests/capabilities.spec.ts:49-78]()

### Capability Reference Table

| Capability | Purpose | Included Tools (Examples) |
|------------|---------|---------------------------|
| `core` | Core automation | `browser_click`, `browser_navigate`, `browser_type` |
| `core-tabs` | Tab management | `browser_tabs` |
| `core-navigation` | Navigation history | `browser_navigate_back` |
| `core-input` | Form interaction | `browser_fill_form`, `browser_type` |
| `core-install` | Environment setup | `browser_install` |
| `vision` | Coordinate-based interaction | `browser_mouse_click_xy`, `browser_mouse_move_xy` |
| `pdf` | PDF generation | `browser_pdf_save` |
| `testing` | Test assertions & locators | `browser_verify_element_visible`, `browser_generate_locator` |
| `devtools` | Low-level tracing | `browser_start_tracing`, `browser_stop_tracing` |
| `network` | Network control | `browser_network_request`, `browser_network_requests` |
| `storage` | State management | `browser_get_cookies` |

**Sources:** [config.d.ts:19-31](), [tests/capabilities.spec.ts:19-47](), [tests/capabilities.spec.ts:49-78]()

---

## Accessibility Tree-Based Automation

The Playwright MCP tool system's key architectural innovation is using Playwright's accessibility tree instead of screenshots for structured page representation [README.md:15-17](). This approach enables deterministic, text-based automation without requiring vision models.

### From Page to Structured Snapshot

Diagram: Natural Language to Code Entity Space - Accessibility Pipeline
```mermaid
graph LR
    Page[BrowserPage] --> PlaywrightAPI[PlaywrightAPI]
    PlaywrightAPI -->|"page.accessibility.snapshot()"| AccessibilityTree[AccessibilityTree]
    
    AccessibilityTree --> YamlFormat["YAML Snapshot Format"]
    
    YamlFormat --> ElementRefs["Element References<br/>[ref=e1], [ref=e2], ..."]
    YamlFormat --> StateAnnos["State Annotations<br/>[active], [checked], ..."]
    YamlFormat --> TextContent["Text Content<br/>Inline in structure"]
    
    ElementRefs --> ToolParams[ToolParams]
    StateAnnos --> ToolParams
    TextContent --> ToolParams
    
    ToolParams -->|"browser_click({ref: 'e1'})"| ToolExecution[ToolExecution]
```

**Sources:** [README.md:3-9](), [README.md:920-924]()

### Element Reference Pattern

Tools use a dual-reference system to ensure both human readability and deterministic targeting [README.md:763-772]():
1. **`element` parameter (string)**: A human-readable description of the element for audit logs and LLM reasoning.
2. **`ref` parameter (string)**: The precise element reference identifier (e.g., `"e2"`) extracted from the accessibility snapshot.

**Sources:** [README.md:763-772]()

---

## Tool Discovery and Registration

MCP clients discover available tools through the `listTools()` protocol method. The server dynamically generates the tool list based on the `capabilities` array provided in the `Config` object or via CLI flags [config.d.ts:131-137]().

### Tool Discovery Flow

Diagram: Tool Discovery Sequence
```mermaid
sequenceDiagram
    participant MCPClient as "MCP Client (Claude Desktop)"
    participant MCPServer as "MCPServer (@playwright/mcp)"
    participant coreBundle as "coreBundle (playwright-core)"
    participant Config as "Config.capabilities"
    
    MCPClient->>MCPServer: "initialize()"
    MCPServer->>Config: "read capabilities"
    
    MCPClient->>MCPServer: "listTools()"
    MCPServer->>coreBundle: "access tools.browserTools"
    coreBundle-->>MCPServer: "Array of tool definitions"
    MCPServer->>MCPServer: "filter by Config.capabilities"
    MCPServer-->>MCPClient: "JSON schema list of enabled tools"
```

**Sources:** [config.d.ts:131-137](), [tests/capabilities.spec.ts:19-21]()

---

## Tool Execution Model

Every tool execution returns a structured response that typically includes the `code` executed and the resulting `pageState` [README.md:920-924]().

### Tool Response Format

| Field | Type | Description |
|-------|------|-------------|
| `code` | string | The Playwright code generated and executed (e.g., `await page.click(...)`). |
| `pageState` | string | YAML-formatted accessibility snapshot of the resulting page state. |

The `pageState` inclusion behavior is controlled by `snapshot.mode` in the configuration [config.d.ts:225-228]().

**Sources:** [config.d.ts:225-228](), [README.md:920-924]()

---

## Related Child Pages

For more detailed information, please refer to:
- **[Tool Architecture and Capabilities](#3.1)**
- **[Core Browser Automation Tools](#3.2)**
- **[Capability-Gated Tools](#3.3)**

---

