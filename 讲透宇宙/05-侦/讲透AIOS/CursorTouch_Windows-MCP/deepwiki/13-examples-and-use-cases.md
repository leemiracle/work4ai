<!-- source: DeepWiki mcp.deepwiki.com · repo CursorTouch/Windows-MCP · page 13 Examples and Use Cases · fetched 2026-11-16 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/windows-mcp-tool-tester/SKILL.md](.claude/skills/windows-mcp-tool-tester/SKILL.md)
- [README.md](README.md)
- [manifest.json](manifest.json)

</details>



This document provides practical examples demonstrating common automation workflows with Windows-MCP. Each example shows how to combine MCP tools to accomplish real-world tasks, following the sense-plan-act pattern where the `Screenshot` or `Snapshot` tools capture context before action tools execute operations.

For tool-specific parameter details and API references, see [MCP Tools Reference](). For understanding the underlying architecture that enables these workflows, see [System Architecture]().

---

## Basic Interaction Patterns

### Single-Tool Operations

The simplest workflows involve individual tools executing isolated operations. These are often used for known system states or scripted sequences.

| Tool | Example Use Case | Typical Parameters |
|------|-----------------|-------------------|
| `Wait` | Delay between actions | `duration: 2.0` |
| `Move` | Hover over element | `loc: [500, 300]` |
| `Shortcut` | Copy selected text | `shortcut: "ctrl+c"` |
| `PowerShell` | Query system info | `command: "Get-Process"` |

**Example: Opening Start Menu and Launching Calculator**

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Shortcut as "Shortcut-Tool"
    participant Wait as "Wait-Tool"
    participant Type as "Type-Tool"
    
    LLM->>Shortcut: shortcut(shortcut="win")
    Note over Shortcut: Opens Start Menu
    Shortcut-->>LLM: Success
    
    LLM->>Wait: wait(duration=0.5)
    Note over Wait: Allow menu to render
    Wait-->>LLM: Success
    
    LLM->>Type: type(text="calculator", press_enter=True)
    Note over Type: Search and Launch
    Type-->>LLM: Success
```

**Workflow**: `Shortcut` → `Wait` → `Type`

This pattern demonstrates sequential tool invocation without complex state capture, suitable for standard OS navigation.

**Sources**: [manifest.json:107-108](), [manifest.json:113-115](), [manifest.json:95-97]()

---

### State-Driven Interactions

Most automation workflows follow the **sense-plan-act cycle** where `Snapshot` or `Screenshot` provides coordinates and context.

```mermaid
graph TB
    subgraph "Sense Phase"
        StateCapture["Snapshot/Screenshot<br/>Tools"]
        Vision["Vision (Screenshot)<br/>Image Data"]
        UITree["UI Element Tree<br/>SemanticNode Hierarchy"]
        AppList["Application List<br/>Window Management"]
    end
    
    subgraph "Plan Phase"
        LLMAnalysis["LLM Analysis"]
        CoordExtract["Extract Coordinates<br/>or Labels"]
        ActionSelect["Select Action Tool"]
    end
    
    subgraph "Act Phase"
        ClickTool["Click"]
        TypeTool["Type"]
        ScrollTool["Scroll"]
        MoveTool["Move"]
    end
    
    StateCapture --> Vision
    StateCapture --> UITree
    StateCapture --> AppList
    
    Vision --> LLMAnalysis
    UITree --> LLMAnalysis
    AppList --> LLMAnalysis
    
    LLMAnalysis --> CoordExtract
    LLMAnalysis --> ActionSelect
    
    CoordExtract --> ClickTool
    CoordExtract --> TypeTool
    CoordExtract --> ScrollTool
    CoordExtract --> MoveTool
    
    ActionSelect --> ClickTool
    ActionSelect --> TypeTool
    ActionSelect --> ScrollTool
    ActionSelect --> MoveTool
```

**Example: Clicking a Browser "Submit" Button**

1. **Sense**: Call `Snapshot(use_vision=True)` to capture desktop state with screenshot and element tree.
2. **Plan**: LLM identifies button element with label `id_42` or coordinates `[850, 420]` from the `interactive_nodes` list.
3. **Act**: Call `Click(loc=[850, 420], button="left", clicks=1)`.

The `Snapshot` tool returns structured data including:
- `interactive_nodes`: Clickable elements with labels and coordinates.
- `informative_nodes`: Text content for context.
- `scrollable_nodes`: Scrollable regions.
- `screenshot`: Base64-encoded image (when `use_vision=True`).

**Sources**: [manifest.json:87-89](), [manifest.json:91-93]()

---

## Browser Automation Workflows

### Standard Web Scraping

The `Scrape` tool performs lightweight HTTP requests for web content extraction without needing a visible browser window.

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Scrape as "Scrape-Tool"
    participant HTTP as "HTTP Request"
    participant Markdown as "Markdownify"
    
    LLM->>Scrape: scrape(url="https://example.com")
    Scrape->>HTTP: requests.get(url)
    HTTP-->>Scrape: HTML Response
    Scrape->>Markdown: Convert to Markdown
    Markdown-->>Scrape: Cleaned Text
    Scrape-->>LLM: Markdown Content + Metadata
```

**Use Case: Extracting Product Information**

```
1. scrape(url="https://store.example.com/product/123")
   → Returns: Product title, price, description in markdown.
2. Parse extracted data for relevant fields.
```

**When HTTP Fails**: Some sites block automated requests. In such cases:
1. Use `App(mode="launch")` to open a browser.
2. Call `Scrape(use_dom=True)` to extract content from the active browser tab's DOM.

**Sources**: [manifest.json:121-123](), [README.md:67-69]()

---

### DOM-Mode Browser Automation

For precise browser control, use `Snapshot` with `use_dom=True` to focus exclusively on web page content, filtering out browser UI elements (tabs, address bar).

```mermaid
graph TB
    subgraph "Browser Window State"
        BrowserUI["Browser Chrome<br/>(Tabs, URL Bar)"]
        WebContent["Web Page Content<br/>(DOM Elements)"]
    end
    
    subgraph "Snapshot(use_dom=False)"
        AllElements["Full UI Tree"]
        BrowserUI --> AllElements
        WebContent --> AllElements
    end
    
    subgraph "Snapshot(use_dom=True)"
        DOMFilter["SemanticNode Filtering"]
        WebContent --> DOMFilter
        BrowserUI -.->|Filtered| DOMFilter
    end
```

**Example: Form Submission Workflow**

| Step | Tool Call | Purpose |
|------|-----------|---------|
| 1 | `App(mode="switch", name="Chrome")` | Focus browser window |
| 2 | `Snapshot(use_dom=True)` | Capture web page elements only |
| 3 | `Type(label="first_name_id", text="John")` | Enter name using element ID |
| 4 | `Click(label="submit_id")` | Click "Submit" button |

**Key Benefit**: `use_dom=True` filters out browser chrome, providing cleaner element trees. This reduces token usage and improves LLM accuracy by removing irrelevant UI elements.

**Sources**: [README.md:67-69](), [manifest.json:87-89]()

---

## Multi-Application Workflows

### File Management Scenario

**Use Case**: Search for a file, open it, and save to another location.

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant App as "App-Tool"
    participant Snapshot as "Snapshot-Tool"
    participant Click as "Click-Tool"
    participant Type as "Type-Tool"
    participant FS as "FileSystem-Tool"
    
    LLM->>FS: FileSystem(mode="search", pattern="report.xlsx")
    FS-->>LLM: Returns path: C:\Docs\report.xlsx
    
    LLM->>App: App(mode="launch", name="C:\Docs\report.xlsx")
    Note over App: Opens Excel
    
    LLM->>Snapshot: Snapshot(use_vision=True)
    Note over Snapshot: Identify Save button
    
    LLM->>Click: Click(label="save_btn_id")
    Note over Click: Trigger save dialog
```

**Workflow Breakdown**:
1. **Find File**: Use `FileSystem` search mode for speed.
2. **Launch Application**: Use `App` launch mode.
3. **Navigate Interface**: Call `Snapshot` to get interactive element IDs.
4. **Action**: Use `Click` or `Type` using those IDs.

**Sources**: [manifest.json:79-81](), [manifest.json:71-73](), [manifest.json:87-89]()

---

## Multi-Operation Tools for Efficiency

To reduce LLM round-trips and latency, use `MultiSelect` and `MultiEdit` for batch operations.

### Batch Data Entry

**Scenario**: Filling out a multi-field profile form.

```mermaid
graph LR
    subgraph "Standard Loop"
        S1[Type Field 1] --> S2[Type Field 2]
        S2 --> S3[Type Field 3]
    end
    
    subgraph "MultiEdit Optimization"
        ME[MultiEdit Tool]
        ME -->|Batch 1| F1[Field 1: Name]
        ME -->|Batch 2| F2[Field 2: Email]
        ME -->|Batch 3| F3[Field 3: Phone]
    end
```

**Example Tool Call**:
```json
{
  "tool": "MultiEdit",
  "arguments": {
    "edits": [
      {"label": "name_id", "text": "Alice"},
      {"label": "email_id", "text": "alice@example.com"},
      {"label": "phone_id", "text": "555-0199"}
    ]
  }
}
```

**Sources**: [manifest.json:117-119](), [README.md:64-66]()

---

## Testing and QA Automation

### UI Regression Testing

**Scenario**: Verify that a form validation error appears correctly.

```mermaid
sequenceDiagram
    participant Test as "Test Script"
    participant Snapshot as "Snapshot-Tool"
    participant Click as "Click-Tool"
    participant Type as "Type-Tool"
    
    Test->>Type: Type invalid email
    Test->>Click: Click "Submit"
    
    Test->>Snapshot: Snapshot(use_vision=False)
    Snapshot-->>Test: UI Tree
    
    Note over Test: Check informative_nodes for<br/>"Invalid email format" text
```

**Verification Pattern**:
1. Perform action (e.g., `Click` submit).
2. Call `Snapshot(use_vision=False)` (faster than vision mode).
3. Search `informative_nodes` in the returned state for the expected error message string.

**Sources**: [manifest.json:87-89](), [.claude/skills/windows-mcp-tool-tester/SKILL.md:25-26]()

---

## Workflow Optimization Strategies

### Minimizing State Captures

**Anti-Pattern**: Calling `Snapshot()` after every single action. This increases latency (0.2s - 0.9s per call).

**Optimized Pattern**: Batch actions using labels or coordinates obtained from a single `Snapshot`.

```
✅ Efficient:
1. Snapshot()  # Get all element IDs
2. Click(label="id_1")
3. Type(label="id_2", text="data")
4. Click(label="id_3")
5. Snapshot()  # Final verification
```

**Sources**: [README.md:64-66](), [manifest.json:87-89]()

### Vision vs. Non-Vision Mode Selection

The `use_vision` parameter in `Snapshot` controls screenshot inclusion.

| Mode | Use Case | Performance |
|------|----------|-------------|
| `use_vision=False` | Text-based UI, coordinate lookup via tree | Fast (Structural Path) |
| `use_vision=True` | Visual verification, non-standard UI components | Slower (Visual Path) |

**Sources**: [manifest.json:87-89](), [manifest.json:83-85]()

---

## PowerShell Integration for System Operations

The `PowerShell` tool provides a "fast path" for tasks that don't require UI interaction.

| Task | PowerShell Command |
|------|---------------|
| List Files | `ls -Path C:\Users` |
| Kill Process | `Stop-Process -Name "Notepad"` |
| Read File | `Get-Content config.json` |
| Check Network | `Test-NetConnection -Port 80` |

**Sources**: [manifest.json:75-77](), [.claude/skills/windows-mcp-tool-tester/SKILL.md:138-140]()

---

