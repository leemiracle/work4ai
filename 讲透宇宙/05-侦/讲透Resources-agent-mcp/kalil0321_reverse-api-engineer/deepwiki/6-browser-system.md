<!-- source: DeepWiki mcp.deepwiki.com · repo kalil0321/reverse-api-engineer · page 6 Browser System · fetched 2026-11-16 -->

# Browser System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [chrome-extension/src/shared/capture.ts](chrome-extension/src/shared/capture.ts)
- [src/reverse_api/action_recorder.py](src/reverse_api/action_recorder.py)
- [src/reverse_api/auto_engineer.py](src/reverse_api/auto_engineer.py)
- [src/reverse_api/browser.py](src/reverse_api/browser.py)
- [src/reverse_api/collector.py](src/reverse_api/collector.py)
- [src/reverse_api/collector_ui.py](src/reverse_api/collector_ui.py)
- [src/reverse_api/playwright_codegen.py](src/reverse_api/playwright_codegen.py)

</details>



The Browser System provides the browser automation and traffic capture layer for reverse-api-engineer. It supports three distinct control paradigms: user-driven manual browsing, AI-driven agent browsing, and LLM+MCP-driven auto mode. All session types produce HAR files as their primary output, which are then processed by the Engineering System ([#5](#5)).

This page provides a high-level overview of the browser automation architecture, session types, and traffic capture mechanisms. For detailed implementation information, see:
- [ManualBrowser](#6.1) for user-driven sessions
- [AgentBrowser](#6.2) for AI agent sessions  
- [Stealth Mechanisms](#6.3) for bot detection evasion
- [HAR Capture](#6.4) for traffic recording details

## Architecture Overview

The browser system is organized around three primary classes in [src/reverse_api/browser.py]() and integrates with the MCP server for auto mode:

```mermaid
graph TB
    subgraph "Browser Session Classes"
        ManualBrowser["ManualBrowser<br/>(browser.py:192-678)"]
        AgentBrowser["AgentBrowser<br/>(browser.py:792-1260)"]
    end
    
    subgraph "Auto Mode Integration"
        ClaudeAutoEngineer["ClaudeAutoEngineer<br/>(auto_engineer.py:30-366)"]
        OpenCodeAutoEngineer["OpenCodeAutoEngineer<br/>(auto_engineer.py:368-580)"]
        MCPServer["rae-playwright-mcp<br/>(npx package)"]
    end
    
    subgraph "Launch Strategies"
        RealChrome["_start_with_real_chrome()<br/>(browser.py:433-499)"]
        StealthChromium["_start_with_stealth_chromium()<br/>(browser.py:501-588)"]
    end
    
    subgraph "Agent Providers"
        BrowserUse["browser-use<br/>_run_with_browser_use()"]
        Stagehand["Stagehand<br/>_run_with_stagehand()"]
    end
    
    subgraph "Stealth Components"
        StealthJS["STEALTH_JS<br/>(browser.py:53-178)"]
        UserAgents["USER_AGENTS<br/>(browser.py:45-50)"]
        ChromeArgs["chrome_args<br/>(browser.py:504-534)"]
    end
    
    subgraph "Recording Outputs"
        HARFile["recording.har"]
        ActionsJSON["actions.json"]
        MetadataJSON["metadata.json"]
    end
    
    subgraph "Action Recording"
        ActionRecorder["ActionRecorder<br/>(action_recorder.py:21-51)"]
        PlaywrightCodegen["PlaywrightCodeGenerator<br/>(playwright_codegen.py:9-131)"]
    end
    
    ManualBrowser --> RealChrome
    ManualBrowser --> StealthChromium
    ManualBrowser --> ActionRecorder
    
    AgentBrowser --> BrowserUse
    AgentBrowser --> Stagehand
    
    ClaudeAutoEngineer --> MCPServer
    OpenCodeAutoEngineer --> MCPServer
    
    RealChrome --> StealthJS
    RealChrome --> UserAgents
    StealthChromium --> StealthJS
    StealthChromium --> UserAgents
    StealthChromium --> ChromeArgs
    
    ManualBrowser --> HARFile
    ManualBrowser --> ActionsJSON
    ManualBrowser --> MetadataJSON
    
    AgentBrowser --> HARFile
    AgentBrowser --> MetadataJSON
    
    MCPServer --> HARFile
    
    ActionRecorder --> ActionsJSON
    ActionsJSON --> PlaywrightCodegen
```

**Sources:** [src/reverse_api/browser.py](), [src/reverse_api/action_recorder.py](), [src/reverse_api/playwright_codegen.py](), [src/reverse_api/auto_engineer.py]()

## Session Types Comparison

The browser system supports three session types, each with different control models and use cases:

| Feature | Manual Mode | Agent Mode | Auto Mode |
|---------|-------------|------------|-----------|
| **Control** | Human user | AI agent (browser-use/Stagehand) | LLM via MCP |
| **Primary Class** | `ManualBrowser` | `AgentBrowser` | MCP server + Auto Engineers |
| **Launch Method** | `ManualBrowser.start()` | `AgentBrowser.start()` | `browser_navigate()` MCP tool |
| **Interaction** | User clicks/types | Agent executes tasks | LLM sends browser commands |
| **HAR Recording** | Playwright context | Agent provider's capture | MCP server closes browser |
| **Action Recording** | Optional via `ActionRecorder` | Not supported | Not supported |
| **Use Case** | Explore + capture traffic | Autonomous task completion | Integrated browse + reverse engineer |
| **Engine Integration** | Post-capture with Engineer mode | Post-capture with Engineer mode | Real-time during session |

**Sources:** [src/reverse_api/browser.py:192-678](), [src/reverse_api/browser.py:792-1260](), [src/reverse_api/auto_engineer.py:30-580]()

## Browser Launch Modes

Both `ManualBrowser` and agent providers support two browser launch strategies with different stealth characteristics:

### Real Chrome Mode

Uses the actual Chrome browser binary with a temporary copy of the user's profile:

```mermaid
graph LR
    UserProfile["User Chrome Profile<br/>(~/Library/.../Chrome)"]
    TempProfile["Temporary Profile<br/>(tempfile.mkdtemp)"]
    ChromeBinary["Real Chrome Binary<br/>(channel='chrome')"]
    
    UserProfile -->|"copied to"| TempProfile
    TempProfile --> ChromeBinary
    
    ChromeBinary --> PersistentContext["launch_persistent_context()"]
    PersistentContext --> MaxStealth["Maximum Stealth<br/>- Real browser fingerprint<br/>- Existing cookies/sessions<br/>- Genuine user agent"]
```

Configured in [src/reverse_api/browser.py:433-499]() via `_start_with_real_chrome()`:
- Uses `chromium.launch_persistent_context()` with `channel="chrome"`
- Copies user's profile to temp directory for isolation
- Disables automation flags: `--disable-blink-features=AutomationControlled`
- Best for avoiding bot detection on strict sites

**Limitations:**
- Only first tab is recorded (multi-tab HAR capture not supported)
- User profile must exist (macOS: `~/Library/Application Support/Google/Chrome`)
- Falls back to Stealth Chromium if Chrome not found

### Stealth Chromium Mode

Uses Playwright's bundled Chromium with extensive evasions:

```mermaid
graph LR
    PlaywrightChromium["Playwright Chromium<br/>(chromium.launch)"]
    
    PlaywrightChromium --> StealthLayers
    
    subgraph StealthLayers["Stealth Layers"]
        ChromeArgs["Chrome Arguments<br/>(browser.py:504-534)"]
        PlaywrightStealth["playwright-stealth<br/>(Stealth.apply_stealth_sync)"]
        CustomJS["STEALTH_JS Injection<br/>(browser.py:53-178)"]
    end
    
    StealthLayers --> Evasions["Evasions Applied<br/>- navigator.webdriver hidden<br/>- WebGL spoofed<br/>- Plugins realistic<br/>- Chrome runtime added<br/>- User agent rotated"]
```

Configured in [src/reverse_api/browser.py:501-588]() via `_start_with_stealth_chromium()`:
- Launches with 30+ Chrome arguments to disable automation flags
- Applies `playwright-stealth` library evasions
- Injects custom `STEALTH_JS` script (175 lines) on every page load
- Rotates user agents from `USER_AGENTS` list

**Sources:** [src/reverse_api/browser.py:192-199](), [src/reverse_api/browser.py:433-588]()

## Traffic Capture Pipeline

All session types produce HAR files through different capture mechanisms:

```mermaid
sequenceDiagram
    participant User
    participant Session as "Browser Session"
    participant Playwright as "Playwright Context"
    participant HAR as "recording.har"
    participant Engineer as "Engineer Classes"
    
    User->>Session: start()
    Session->>Playwright: record_har_path=har_path
    
    rect rgb(245, 245, 245)
        Note over Session,Playwright: BROWSING PHASE
        loop User/Agent Interactions
            Session->>Playwright: navigate/click/type
            Playwright->>Playwright: Buffer network traffic
        end
    end
    
    rect rgb(245, 245, 245)
        Note over Session,HAR: FINALIZATION PHASE
        Session->>Playwright: context.close()
        Playwright->>HAR: Write buffered entries
        Session->>HAR: Verify file exists
    end
    
    HAR->>Engineer: Read for analysis
```

### Manual Mode Capture

[src/reverse_api/browser.py:590-678]() implements the capture lifecycle:

1. **Initialization** (`start()`): Creates browser context with `record_har_path` parameter
2. **Recording**: Playwright automatically captures all network traffic in background
3. **Finalization** (`close()`): Context closure triggers HAR write with 1-second flush delay
4. **Metadata**: Saves `metadata.json` with run_id, timestamps, prompt

### Agent Mode Capture

Agent providers handle HAR recording differently:

- **browser-use**: Built-in HAR capture via CDP, returns HAR data in `result.model_output`
- **Stagehand**: Uses `route_from_har` to reconstruct traffic from internal logging

Implemented in [src/reverse_api/browser.py:858-1111]() and [src/reverse_api/browser.py:1113-1260]()

### MCP Server Capture

Auto mode uses the `rae-playwright-mcp` server which:
1. Receives `--run-id` flag during MCP server registration
2. Creates browser context with HAR recording enabled
3. Closes browser on `browser_close()` tool call
4. Writes HAR to expected path: `har/<run_id>/recording.har`

Configured in [src/reverse_api/auto_engineer.py:235-244]() (Claude) and [src/reverse_api/auto_engineer.py:430-446]() (OpenCode)

**Sources:** [src/reverse_api/browser.py:590-678](), [src/reverse_api/browser.py:851-1260](), [src/reverse_api/auto_engineer.py:230-366]()

## Action Recording System

`ManualBrowser` supports optional action recording for generating Playwright automation scripts via the `@codegen` tag. This is separate from HAR recording and captures user interactions.

### Recording Architecture

```mermaid
graph TB
    subgraph "Browser Page"
        DOMEvents["DOM Events<br/>(click, input, keydown)"]
        RecorderScript["recorder_js<br/>(browser.py:237-381)"]
        ConsoleAPI["console.log('__ACTION__' + json)"]
    end
    
    subgraph "Python Side"
        ConsoleListener["page.on('console')<br/>(browser.py:406)"]
        ActionRecorder["ActionRecorder<br/>(action_recorder.py:21-40)"]
        ActionsJSON["actions.json"]
    end
    
    subgraph "Code Generation"
        PlaywrightCodeGenerator["PlaywrightCodeGenerator<br/>(playwright_codegen.py:9-131)"]
        AutomationScript["automation.py"]
    end
    
    DOMEvents --> RecorderScript
    RecorderScript --> ConsoleAPI
    ConsoleAPI --> ConsoleListener
    ConsoleListener --> ActionRecorder
    ActionRecorder --> ActionsJSON
    ActionsJSON --> PlaywrightCodeGenerator
    PlaywrightCodeGenerator --> AutomationScript
```

### Selector Priority Strategy

The injected JavaScript builds selectors with the following priority (from [src/reverse_api/browser.py:244-316]()):

1. **data-testid**: Element or ancestor (up to 3 levels) with `data-testid` attribute
2. **element.id**: Short IDs (< 20 characters) directly on element
3. **parent ID + path**: Ancestor ID with descendant path (e.g., `#container > button`)
4. **name attribute**: `[name="fieldname"]` for form inputs
5. **aria-label**: `[aria-label="Submit"]` for accessibility-labeled elements
6. **role + text**: `button:has-text("Login")` for buttons with visible text
7. **link text**: `a:has-text("Learn More")` for hyperlinks
8. **tag + class**: `button.primary-btn` with nth-index if needed
9. **tag name**: Fallback to element tag only

### Action Types

[src/reverse_api/action_recorder.py:9-18]() defines `RecordedAction` dataclass with four action types:

- **click**: `{type: "click", selector: string, timestamp: number}`
- **fill**: `{type: "fill", selector: string, value: string, timestamp: number}`
- **press**: `{type: "press", selector: string, value: "Enter", timestamp: number}`
- **navigate**: `{type: "navigate", url: string, timestamp: number}`

### Code Generation

[src/reverse_api/playwright_codegen.py:48-130]() generates complete Playwright scripts:

- **Deduplication**: Removes redundant fills for same selector ([line 16-38]())
- **Stealth settings**: Includes Chrome arguments and user agent ([line 59-80]())
- **Navigation filtering**: Skips duplicate navigations to same base URL ([line 106-111]())
- **Timing**: Adds 1-second delays between actions for stability ([line 114]())

**Sources:** [src/reverse_api/browser.py:227-409](), [src/reverse_api/action_recorder.py](), [src/reverse_api/playwright_codegen.py]()

## Stealth Mechanisms

The browser system implements three layers of bot detection evasion:

### Layer 1: STEALTH_JS Injection

[src/reverse_api/browser.py:53-178]() defines a 175-line JavaScript payload injected via `page.add_init_script()`:

| Evasion Technique | Code Reference | Purpose |
|-------------------|----------------|---------|
| `navigator.webdriver = undefined` | [line 54-57]() | Hide automation flag |
| Fake plugin list | [line 60-72]() | Mimic real browser plugins |
| `navigator.languages` | [line 75-77]() | Set realistic locale |
| Chrome runtime properties | [line 99-106]() | Add authentic Chrome API objects |
| WebGL vendor/renderer spoofing | [line 118-139]() | Consistent hardware fingerprint |
| Hardware concurrency/memory | [line 154-161]() | Realistic system specs (8 cores, 8GB) |
| Delete CDC properties | [line 89-94]() | Remove Chrome DevTools artifacts |

### Layer 2: Chrome Launch Arguments

[src/reverse_api/browser.py:504-534]() specifies 30+ arguments to disable automation features:

```python
chrome_args = [
    "--disable-blink-features=AutomationControlled",  # Primary automation flag
    "--disable-infobars",                              # "Chrome is being controlled" banner
    "--disable-extensions",                            # Prevent extension conflicts
    "--disable-webrtc-hw-encoding",                    # WebRTC fingerprinting
    "--force-webrtc-ip-handling-policy=disable_non_proxied_udp",
    # ... 25 more flags
]
```

### Layer 3: playwright-stealth Library

[src/reverse_api/browser.py:563-564]() applies the `playwright-stealth` library:

```python
stealth = Stealth()
stealth.apply_stealth_sync(self._context)
```

This library patches additional fingerprinting vectors beyond custom injections.

### User Agent Rotation

[src/reverse_api/browser.py:45-50]() defines realistic user agents:

- Chrome 130 and 131 (latest as of late 2024/2025)
- macOS 10.15.7 and Windows 10 variants
- Randomly selected per session

**Sources:** [src/reverse_api/browser.py:45-178](), [src/reverse_api/browser.py:504-567]()

## Agent Provider Integration

`AgentBrowser` supports two agent providers with different model ecosystems:

### browser-use Provider

[src/reverse_api/browser.py:858-1111]() implements integration with the browser-use library:

**Supported Models** (via [line 680-731]()):
- `bu-llm`: Browser-Use's hosted LLM service (requires `BROWSER_USE_API_KEY`)
- `openai/{model}`: OpenAI models (requires `OPENAI_API_KEY`)
- `google/{model}`: Google models (requires `GOOGLE_API_KEY`)
- `anthropic/{model}`: Anthropic models (requires `ANTHROPIC_API_KEY`)

**Initialization** ([line 918-943]()):
```python
if provider == "bu-llm":
    llm = ChatBrowserUse(api_key=api_key)
elif provider == "openai":
    llm = ChatOpenAI(model=model_name, api_key=api_key)
elif provider == "google":
    llm = ChatGoogle(model=model_name, api_key=api_key)
```

**Task Execution** ([line 980-1021]()):
- Creates `Agent` with task string and LLM
- Runs with timeout (default 300 seconds)
- Returns `AgentResult` with actions taken and HAR data

### Stagehand Provider

[src/reverse_api/browser.py:1113-1260]() implements Stagehand integration:

**Supported Models** (via [line 705-727]()):
- OpenAI Computer Use models: `openai/computer-use-preview-2025-03-11`
- Anthropic Computer Use models: `anthropic/claude-sonnet-4-5-20250929`, `claude-haiku-4-5-20251001`, `claude-opus-4-5-20251101`

**Execution Flow** ([line 1183-1234]()):
1. Launch browser with CDP enabled on port 9222
2. Create `Stagehand` instance with `act()` method
3. Execute task with streaming logger (suppressed via `_null_logger`)
4. Reconstruct HAR from Stagehand's internal request tracking

**Sources:** [src/reverse_api/browser.py:680-731](), [src/reverse_api/browser.py:858-1260]()

## Chrome Extension Integration

The browser system also includes a Chrome extension for HAR capture in regular browser usage (WIP/Beta):

```mermaid
graph LR
    ChromeExtension["Chrome Extension<br/>(chrome-extension/)"]
    DebuggerAPI["Chrome Debugger API<br/>(chrome.debugger)"]
    HarManager["HarCaptureManager<br/>(capture.ts:94-444)"]
    
    ChromeExtension --> HarManager
    HarManager --> DebuggerAPI
    
    DebuggerAPI --> NetworkEvents["Network Events<br/>- requestWillBeSent<br/>- responseReceived<br/>- loadingFinished"]
    
    NetworkEvents --> HARFile["recording.har"]
```

[chrome-extension/src/shared/capture.ts:94-444]() implements `HarCaptureManager`:

- **Debugger Attachment** ([line 105-132]()): Attaches to tab with `chrome.debugger.attach()`
- **Network Monitoring** ([line 152-174]()): Listens to `Network.*` events
- **HAR Building** ([line 359-382]()): Constructs standard HAR 1.2 format
- **Restricted URL Handling** ([line 415-424]()): Blocks capture on `chrome:`, `chrome-extension:`, etc.

**Run ID Generation** ([line 5-10]()): Uses format `crx-{8-hex-chars}` to distinguish extension captures

**Sources:** [chrome-extension/src/shared/capture.ts:1-446]()

## Integration with Engineers

The browser system is the first phase of the reverse engineering pipeline. All session types produce HAR files that feed into the Engineering System:

### Standard Flow (Manual/Agent → Engineer)

1. Browser session captures traffic to `har/<run_id>/recording.har`
2. CLI dispatches to `ClaudeEngineer` or `OpenCodeEngineer` ([#5.2](#5.2), [#5.3](#5.3))
3. Engineer reads HAR and generates API client code
4. Output saved to `scripts/<run_id>/` directory

### Auto Flow (MCP → Integrated)

1. Auto engineer starts MCP server with `--run-id` flag
2. LLM controls browser via MCP tools (`browser_navigate`, `browser_click`, etc.)
3. LLM calls `browser_close()` → HAR saved automatically
4. Same LLM session reads HAR and generates code (no separate engineer dispatch)

**Coordination via run_id**: The `run_id` parameter links all artifacts:
- Browser session: `ManualBrowser(run_id=...)`
- HAR path: `har/{run_id}/recording.har`
- Output directory: `scripts/{run_id}/`
- Session history: `history.json[run_id]`

**Sources:** [src/reverse_api/browser.py:192-825](), [src/reverse_api/auto_engineer.py:30-580]()

---

