<!-- source: DeepWiki mcp.deepwiki.com · repo fcavallarin/wirebrowser · page 13 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/BDHS-Origin-Trace.md](docs/BDHS-Origin-Trace.md)
- [docs/index.md](docs/index.md)

</details>



This section covers advanced features and usage patterns that combine multiple Wirebrowser subsystems or require deep understanding of internal mechanisms. These topics build on the foundational concepts covered in the core module documentation ([Network Interceptor](#4), [Memory Analysis](#5), [Automation](#6)).

For detailed guides on individual systems, see:
- Basic memory analysis modes: [Memory Analysis](#5)
- Network interception rules: [Interception Rules](#4.2)
- Script execution basics: [Automation](#6)

The advanced topics covered here include:
- **Combined Investigation Workflows** ([#13.1](#13.1)): Multi-system debugging patterns that leverage BDHS, Live Object Search, and runtime patching together
- **Framework Blackboxing** ([#13.2](#13.2)): How BDHS identifies and bypasses framework internals to focus on user-land code
- **Variable Substitution System** ([#13.3](#13.3)): The template variable mechanism used across requests, automation scripts, and API collections

---

## Advanced Feature Overview

Wirebrowser's advanced capabilities emerge from the interaction between its three core modules (Network, Memory, Automation) and shared infrastructure (Settings Manager, Pages Manager, UI Events bus). While basic usage involves operating each module independently, advanced workflows leverage cross-system integration to solve complex debugging scenarios.

### Key Advanced Capabilities

| Feature | Primary Systems | Technical Complexity |
|---------|----------------|---------------------|
| Temporal value tracing | Memory (BDHS) + Live Search | High - multi-snapshot analysis with debugger control |
| Runtime object patching | Memory (Live Search) | Medium - requires understanding heap access patterns |
| Cross-modal correlation | Network + Memory | Medium - linking HTTP payloads to heap objects |
| Dynamic script execution | Automation + Browser Control | Medium - dual-context (browser/Node.js) execution |
| Variable interpolation | Settings + All modules | Low - template substitution in multiple contexts |

Sources: [README.md:1-185](), [docs/BDHS-Origin-Trace.md:1-448]()

---

## Multi-System Integration Architecture

The advanced features rely on coordination between modules through shared infrastructure. The following diagram shows how systems interact during complex investigations:

```mermaid
graph TB
    subgraph "Investigation Entry Points"
        UserAction["User Action<br/>(click, navigation)"]
        NetworkEvent["Network Event<br/>(request/response)"]
        ConsoleInspection["Console Inspection<br/>(manual search)"]
    end
    
    subgraph "Memory Analysis Chain"
        LiveSearch["Live Object Search<br/>Runtime.evaluate"]
        BDHS["BDHS Origin Trace<br/>Debugger.stepOut"]
        SnapshotSearch["Heap Snapshot Search<br/>HeapProfiler.takeHeapSnapshot"]
        SimilarityEngine["Hybrid Similarity Engine<br/>Jaccard + Dice + SimHash"]
    end
    
    subgraph "Coordination Layer"
        UIEvents["UI Events Bus<br/>IPC communication"]
        PagesMgr["Pages Manager<br/>tabId mapping"]
        SettingsMgr["Settings Manager<br/>lowdb persistence"]
    end
    
    subgraph "Action Systems"
        LivePatch["Live Object Patching<br/>Runtime.callFunctionOn"]
        AutomationScript["Automation Scripts<br/>page.evaluate"]
        NetworkReplay["Request Replay<br/>fetch modifications"]
    end
    
    UserAction --> BDHS
    NetworkEvent --> LiveSearch
    ConsoleInspection --> SnapshotSearch
    
    LiveSearch --> SimilarityEngine
    BDHS --> SimilarityEngine
    SnapshotSearch --> SimilarityEngine
    
    BDHS --> UIEvents
    LiveSearch --> UIEvents
    
    UIEvents --> LivePatch
    UIEvents --> AutomationScript
    UIEvents --> NetworkReplay
    
    PagesMgr --> LiveSearch
    PagesMgr --> BDHS
    PagesMgr --> LivePatch
    
    SettingsMgr --> BDHS
    SettingsMgr --> AutomationScript
    
    SimilarityEngine -.feeds results.-> LivePatch
    BDHS -.identifies origin.-> AutomationScript
```

**Title**: Cross-System Investigation Flow

This architecture enables workflows where:
1. Network interception identifies suspicious payloads
2. Live Search locates those values in memory
3. BDHS traces their origins to user-land functions
4. Automation scripts reproduce or test hypotheses
5. Live patching validates behavioral changes

Sources: [docs/BDHS-Origin-Trace.md:270-287](), [README.md:108-126]()

---

## BDHS Execution Pipeline

Breakpoint-Driven Heap Search (BDHS) represents Wirebrowser's most complex technical feature. Unlike traditional debugging, BDHS performs automated temporal analysis by capturing multiple heap snapshots during step-out execution.

### BDHS vs. Traditional Debugging

| Aspect | Traditional DevTools | BDHS (Wirebrowser) |
|--------|---------------------|-------------------|
| Pause mechanism | Manual breakpoints | Automatic step-out at function returns |
| Heap visibility | Single snapshot at arbitrary time | Multiple snapshots at semantic boundaries |
| Framework handling | Shows all framework internals | Heuristic blackboxing of vendor code |
| Value tracing | Stack inspection only | Full heap search across time |
| Primitive detection | Globals and closures only | All primitives via `HeapProfiler` |

### BDHS Technical Flow

```mermaid
sequenceDiagram
    participant UI as "Memory UI"
    participant BDHS as "BDHS Module"
    participant Debugger as "CDP Debugger"
    participant HeapProfiler as "CDP HeapProfiler"
    participant HandlerDetect as "Handler Detection<br/>Heuristics"
    participant Search as "Snapshot Search<br/>Engine"
    
    UI->>BDHS: "Start Origin Trace"<br/>target value + tabId
    BDHS->>Debugger: "Debugger.enable"
    BDHS->>Debugger: "Debugger.setBreakpointByUrl"<br/>on user event
    
    Note over Debugger: User triggers event
    
    Debugger->>BDHS: "Debugger.paused"<br/>at event
    BDHS->>HandlerDetect: "Identify actual handler"
    HandlerDetect-->>BDHS: "Handler function location"
    BDHS->>Debugger: "Debugger.setBreakpoint"<br/>at handler
    BDHS->>Debugger: "Debugger.resume"
    
    loop Step-Out Execution
        Debugger->>BDHS: "Debugger.paused"<br/>at function return
        BDHS->>HeapProfiler: "HeapProfiler.takeHeapSnapshot"
        HeapProfiler-->>BDHS: "Snapshot data stream"
        BDHS->>Search: "Search snapshot for target"
        
        alt Target found
            Search-->>BDHS: "Match at snapshot N"
            BDHS->>HeapProfiler: "Capture tolerance window"<br/>N-5 to N+15
            BDHS->>UI: "Origin identified"
            Note over BDHS: Stop execution
        else Target not found
            Search-->>BDHS: "No match"
            BDHS->>Debugger: "Debugger.stepOut"
        end
    end
```

**Title**: BDHS Debugger and Snapshot Capture Pipeline

The key CDP methods used by BDHS:
- `Debugger.setBreakpointByUrl` - initial event breakpoint
- `Debugger.stepOut` - step-out execution at function boundaries
- `HeapProfiler.takeHeapSnapshot` - full V8 heap capture
- `Debugger.paused` event - pause notifications with call frame data

Sources: [docs/BDHS-Origin-Trace.md:76-103](), [docs/BDHS-Origin-Trace.md:105-132]()

---

## Variable Substitution Architecture

The variable substitution system provides template-based dynamic values across Network, Automation, and API Collection modules. Variables are stored in `settings.global.variables` and resolved at runtime using `Utils.getVar()`.

### Variable Resolution Flow

```mermaid
graph TB
    subgraph "Variable Storage"
        SettingsDB["Settings Manager<br/>lowdb storage"]
        GlobalVars["settings.global.variables<br/>{key: value} map"]
    end
    
    subgraph "Usage Contexts"
        RequestEditor["Request Editor<br/>URL, headers, body"]
        AutoBrowser["Browser-Side Scripts<br/>page.evaluate context"]
        AutoNode["Node-Side Scripts<br/>Puppeteer context"]
        APICollection["API Collection<br/>stored requests"]
    end
    
    subgraph "Resolution Engine"
        UtilsGetVar["Utils.getVar(key)<br/>variable accessor"]
        TemplateParser["Template Parser<br/>{{varName}} syntax"]
    end
    
    SettingsDB --> GlobalVars
    GlobalVars --> UtilsGetVar
    
    RequestEditor --> TemplateParser
    APICollection --> TemplateParser
    TemplateParser --> UtilsGetVar
    
    AutoBrowser --> UtilsGetVar
    AutoNode --> UtilsGetVar
    
    UtilsGetVar -.returns value.-> RequestEditor
    UtilsGetVar -.returns value.-> AutoBrowser
    UtilsGetVar -.returns value.-> AutoNode
    UtilsGetVar -.returns value.-> APICollection
```

**Title**: Variable Substitution System Architecture

### Variable Usage Examples

**In Network Requests (template syntax)**:
```javascript
// URL with variable substitution
https://api.example.com/users/{{userId}}

// Header with variable
Authorization: Bearer {{authToken}}

// Body with variable
{"user_id": "{{userId}}", "session": "{{sessionId}}"}
```

**In Automation Scripts (direct access)**:
```javascript
// Browser-side script
const userId = Utils.getVar("userId");
console.log(`Current user: ${userId}`);

// Node-side Puppeteer script
const page = Utils.getPage(1);
const token = Utils.getVar("authToken");
await page.goto(`https://example.com?token=${token}`);
```

The template parser (`{{varName}}`) is used in declarative contexts (Request Editor, API Collection) where the system automatically interpolates values before execution. Direct `Utils.getVar()` access is used in imperative contexts (automation scripts) where the code controls resolution timing.

Sources: [README.md:119-126](), [docs/BDHS-Origin-Trace.md:296-310]()

---

## Framework Blackboxing Mechanism

BDHS uses heuristic-based framework detection to filter out vendor and framework code during origin tracing. This ensures that identified origins point to user-land logic rather than React internals, Angular framework code, or bundler boilerplate.

### Blackboxing Heuristics

The framework detection system examines:

| Heuristic | Detection Method | Purpose |
|-----------|-----------------|---------|
| Script URL patterns | Matches `node_modules/`, `vendor/`, known CDN domains | Filter external dependencies |
| Function name patterns | Identifies `react-dom`, `angular.js`, framework-specific prefixes | Skip framework internals |
| Call stack depth | Analyzes ratio of framework vs. user-land frames | Identify framework boundaries |
| Minification indicators | Detects single-letter variable names, mangled identifiers | Distinguish bundler output |

### Handler Detection Flow

```mermaid
graph TB
    EventBreakpoint["User Event Triggered<br/>(e.g., click)"]
    
    subgraph "Handler Detection Phase"
        InspectTarget["Inspect Event Target<br/>element properties"]
        CheckListeners["Check Event Listeners<br/>getEventListeners()"]
        InspectReact["React Fiber Detection<br/>__reactProps, _reactInternals"]
        InspectAngular["Angular Detection<br/>ng-* attributes"]
        InspectVue["Vue Detection<br/>__vue__ property"]
    end
    
    subgraph "Heuristic Analysis"
        FrameworkCheck["Is handler in<br/>framework code?"]
        WrapperCheck["Is handler a<br/>framework wrapper?"]
        UnwrapHandler["Unwrap to find<br/>user callback"]
    end
    
    subgraph "Result"
        UserLandHandler["User-Land Handler<br/>Function Location"]
        FallbackHandler["Fallback: First<br/>Non-Framework Frame"]
    end
    
    EventBreakpoint --> InspectTarget
    InspectTarget --> CheckListeners
    CheckListeners --> InspectReact
    CheckListeners --> InspectAngular
    CheckListeners --> InspectVue
    
    InspectReact --> FrameworkCheck
    InspectAngular --> FrameworkCheck
    InspectVue --> FrameworkCheck
    
    FrameworkCheck -->|"Framework code"| WrapperCheck
    FrameworkCheck -->|"User code"| UserLandHandler
    
    WrapperCheck -->|"Wrapper detected"| UnwrapHandler
    WrapperCheck -->|"Cannot unwrap"| FallbackHandler
    
    UnwrapHandler --> UserLandHandler
```

**Title**: Framework Handler Detection and Unwrapping Logic

The handler detection attempts to resolve the *actual* user-defined callback that will process the event, rather than the framework's event system wrapper. This is not fully deterministic but works reliably in most SPA architectures by:

1. Inspecting framework-specific properties on DOM elements (`__reactProps`, `__vue__`, Angular scope)
2. Following framework event delegation patterns to locate user callbacks
3. Filtering out functions defined in `node_modules` or vendor bundles
4. Selecting the first user-land frame in the call stack as a fallback

When BDHS begins step-out execution from this resolved handler, subsequent snapshots are more likely to capture meaningful user-land state transitions rather than framework internal operations.

Sources: [docs/BDHS-Origin-Trace.md:76-103](), [docs/BDHS-Origin-Trace.md:133-151]()

---

## Tolerance Window Implementation

The tolerance window extends BDHS by capturing a configurable range of snapshots before and after the first match. This provides temporal context that reveals how values are prepared, created, and evolved across multiple function calls.

### Snapshot Sampling Strategy

When BDHS identifies the first snapshot containing the target value:
1. **Before window**: Capture N previous snapshots (default: 5)
2. **Origin point**: The first matching snapshot
3. **After window**: Capture M subsequent snapshots (default: 15)

The asymmetric window (more after than before) reflects the typical pattern where objects are created and then immediately mutated or passed through multiple functions. The "after" snapshots reveal the object's initial lifecycle, while "before" snapshots show preparatory state.

### Temporal Context Visualization

```mermaid
graph LR
    S1["Snapshot -5<br/>No match"]
    S2["Snapshot -4<br/>No match"]
    S3["Snapshot -3<br/>No match"]
    S4["Snapshot -2<br/>Precursor data"]
    S5["Snapshot -1<br/>Precursor data"]
    S6["Snapshot 0<br/>FIRST MATCH<br/>Origin Function"]
    S7["Snapshot +1<br/>Initial mutation"]
    S8["Snapshot +2<br/>Property added"]
    S9["Snapshot +3<br/>Passed to handler"]
    
    S1 --> S2 --> S3 --> S4 --> S5 --> S6
    S6 --> S7 --> S8 --> S9
    
    style S6 stroke-width:3px
```

**Title**: Tolerance Window Snapshot Timeline

The UI displays this timeline as a table with:
- Function name/location for each snapshot
- Match status (empty, first match, subsequent matches)
- Structural deltas when available
- Links to inspect individual snapshots

This temporal context is especially valuable when:
- Objects are assembled over multiple function calls
- Async operations introduce the value incrementally  
- Framework code prepares state before user code receives it
- Multiple components participate in the value's creation

Sources: [docs/BDHS-Origin-Trace.md:153-176](), [docs/BDHS-Origin-Trace.md:318-329]()

---

## Cross-Modal Investigation Patterns

Advanced debugging scenarios combine multiple Wirebrowser systems in sequence. The most powerful pattern is the **find → trace → patch → validate** cycle described in the BDHS technical documentation.

### Investigation Workflow Pattern

```mermaid
flowchart TD
    Start["Observe suspicious<br/>behavior or value"]
    
    subgraph "Phase 1: Discovery"
        NetworkCapture["Capture via<br/>Network Interceptor"]
        ConsoleInspect["Inspect via<br/>Console/DevTools"]
        UIObserve["Observe in UI<br/>behavior"]
    end
    
    subgraph "Phase 2: Location"
        LiveSearch["Live Object Search<br/>Find in heap"]
        SnapshotSearch["Snapshot Search<br/>Find in dump"]
    end
    
    subgraph "Phase 3: Origin Analysis"
        ReloadPage["Reload page<br/>clear memory"]
        StartBDHS["Start BDHS<br/>with target value"]
        BDHSResult["Origin function<br/>identified"]
    end
    
    subgraph "Phase 4: Validation"
        LivePatch["Patch live object<br/>to test hypothesis"]
        AutoScript["Run automation<br/>to reproduce"]
        Verify["Verify behavior<br/>change"]
    end
    
    Start --> NetworkCapture
    Start --> ConsoleInspect
    Start --> UIObserve
    
    NetworkCapture --> LiveSearch
    ConsoleInspect --> LiveSearch
    UIObserve --> SnapshotSearch
    
    LiveSearch --> ReloadPage
    SnapshotSearch --> ReloadPage
    
    ReloadPage --> StartBDHS
    StartBDHS --> BDHSResult
    
    BDHSResult --> LivePatch
    BDHSResult --> AutoScript
    
    LivePatch --> Verify
    AutoScript --> Verify
    
    Verify -->|"Hypothesis confirmed"| End["Investigation<br/>complete"]
    Verify -->|"Hypothesis rejected"| LiveSearch
```

**Title**: Combined Multi-System Investigation Workflow

### Real-World Usage Example

**Scenario**: A JWT-like token appears in an `Authorization` header. You need to identify where it's generated and how to manipulate it.

**Phase 1 - Discovery**: Network Interceptor shows the request with token `eyJhbGc...`

**Phase 2 - Location**:
```javascript
// Live Object Search (regex mode)
// Search pattern: eyJhbGc
// Result: Found in object at path: window.state.auth.accessToken
```

**Phase 3 - Origin Analysis**:
```
1. Copy token value
2. Reload page (clears memory)
3. Start BDHS with token string as target
4. Trigger login action
5. BDHS captures snapshots during step-out execution
6. First match at snapshot 12
7. Origin: getUserAuthToken() in app.bundle.js:12045
8. Tolerance window shows token assembled from userId + timestamp + signature
```

**Phase 4 - Validation**:
```javascript
// Live Object Search -> Find state.auth object
// Live Patch: 
state.auth.accessToken = "modified_token_here"

// Verify: Trigger API call, check Network Interceptor
// Result: Modified token appears in Authorization header
```

This pattern combines systems that would be separate in traditional tools (DevTools network tab, memory profiler, debugger) into a unified investigation flow.

Sources: [docs/BDHS-Origin-Trace.md:275-287](), [docs/BDHS-Origin-Trace.md:296-310]()

---

## Advanced Settings and Configuration

Advanced features require specific configuration through the Settings Manager. These settings control behavior that affects multiple systems or enables complex features.

### Critical Advanced Settings

| Setting Path | Type | Purpose | Default |
|-------------|------|---------|---------|
| `settings.global.variables` | Object | Variable substitution key-value pairs | `{}` |
| `settings.memory.showHelp` | Boolean | Display BDHS help/guidance in UI | `true` |
| `settings.automation.scripts.files` | Array | Browser-side script configurations | `[]` |
| `settings.automation.pptrscripts.files` | Array | Node-side Puppeteer script configurations | `[]` |
| `settings.network.scope` | Object | Global network interception scope | `{}` |

### Script Auto-Execution Configuration

Browser-side automation scripts support three injection points that determine when they execute relative to page lifecycle:

```javascript
// Example script configuration in settings
{
  "name": "inject-utils",
  "code": "window.DEBUG = { enabled: true };",
  "exec": "before-load",  // Options: "created", "before-load", "after-load"
  "autoExec": true
}
```

**Injection Points**:
- `"created"`: Immediate execution on page object creation (earliest possible)
- `"before-load"`: Via `page.evaluateOnNewDocument()` before any page scripts run
- `"after-load"`: On page load event, after DOM ready

The `"before-load"` injection is most useful for advanced scenarios like:
- Instrumenting browser APIs before frameworks initialize
- Injecting hooks into `XMLHttpRequest` or `fetch` before app code runs  
- Overriding global objects that frameworks depend on
- Setting up debugging proxies before user code executes

Sources: [README.md:116-126](), [docs/BDHS-Origin-Trace.md:119-126]()

---

## Performance Considerations

Advanced features, particularly BDHS, have performance implications due to their extensive use of CDP and heap analysis.

### BDHS Performance Characteristics

| Operation | Typical Duration | Impact |
|-----------|-----------------|--------|
| Single heap snapshot capture | 100-500ms | Pauses JavaScript execution |
| Snapshot search (10MB heap) | 50-200ms | Background processing |
| Step-out pause | 1-10ms | Minimal overhead |
| Handler detection heuristics | 5-20ms | One-time per BDHS session |
| Tolerance window capture (20 snapshots) | 2-10 seconds | Extended pause duration |

**Optimization Strategies**:

1. **Scope BDHS to specific pages**: Use `tabId` parameter to limit snapshots to target tab
2. **Reduce tolerance window**: Smaller before/after ranges = fewer snapshots
3. **Use specific search patterns**: Regex or structural similarity is faster than broad searches
4. **Limit snapshot retention**: Clear old snapshots from memory after analysis
5. **Prefer Live Object Search for simple queries**: BDHS is overkill for static value lookups

### Memory Usage

Each heap snapshot consumes memory proportional to the target page's heap size:
- Small page (5MB heap) → ~8MB snapshot
- Medium page (50MB heap) → ~70MB snapshot  
- Large SPA (200MB heap) → ~280MB snapshot

With default tolerance window (5 before + 15 after = 20 snapshots), memory requirements multiply accordingly. Monitor Wirebrowser's own memory usage during extended BDHS sessions.

Sources: [docs/BDHS-Origin-Trace.md:105-132]()

---

## Summary

Advanced Wirebrowser features enable investigation patterns impossible with traditional tooling:

**Cross-System Workflows**: Combining Network Interceptor, Live Object Search, BDHS, and automation scripts creates powerful debugging cycles (find → trace → patch → validate).

**Temporal Heap Analysis**: BDHS provides visibility into *when* and *where* values appear in JavaScript memory, even through framework abstractions and async boundaries.

**Variable Substitution**: The global variable system unifies dynamic values across Network, Automation, and API Collection modules.

**Framework Blackboxing**: Heuristic-based handler detection and vendor code filtering ensure BDHS results point to user-land logic rather than framework internals.

**Tolerance Windows**: Contextual snapshot sampling around origin points reveals how values are prepared, created, and evolved across multiple function calls.

For detailed implementation guides, see the subsection pages:
- [Combined Investigation Workflows](#13.1)
- [Framework Blackboxing](#13.2)  
- [Variable Substitution System](#13.3)

Sources: [docs/BDHS-Origin-Trace.md:1-448](), [README.md:1-185]()

---

