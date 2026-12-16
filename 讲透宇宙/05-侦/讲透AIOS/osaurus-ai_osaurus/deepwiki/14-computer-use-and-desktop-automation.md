<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 14 Computer Use and Desktop Automation · fetched 2026-11-16 -->

# Computer Use and Desktop Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/AppleScript/AppleScriptModelCatalog.swift](Packages/OsaurusCore/AppleScript/AppleScriptModelCatalog.swift)
- [Packages/OsaurusCore/AppleScript/Loop/AppleScriptLoop.swift](Packages/OsaurusCore/AppleScript/Loop/AppleScriptLoop.swift)
- [Packages/OsaurusCore/AppleScript/Tool/AppleScriptToolDispatch.swift](Packages/OsaurusCore/AppleScript/Tool/AppleScriptToolDispatch.swift)
- [Packages/OsaurusCore/AppleScript/Tool/MacQueryTool.swift](Packages/OsaurusCore/AppleScript/Tool/MacQueryTool.swift)
- [Packages/OsaurusCore/Subagent/Kinds/AppleScriptKind.swift](Packages/OsaurusCore/Subagent/Kinds/AppleScriptKind.swift)
- [Packages/OsaurusCore/Subagent/Kinds/BrowserUseKind.swift](Packages/OsaurusCore/Subagent/Kinds/BrowserUseKind.swift)
- [Packages/OsaurusCore/Subagent/Kinds/ComputerUseKind.swift](Packages/OsaurusCore/Subagent/Kinds/ComputerUseKind.swift)
- [Packages/OsaurusCore/Subagent/SubagentCore.swift](Packages/OsaurusCore/Subagent/SubagentCore.swift)
- [Packages/OsaurusCore/Tests/AppleScript/AppleScriptModelAssignmentTests.swift](Packages/OsaurusCore/Tests/AppleScript/AppleScriptModelAssignmentTests.swift)
- [Packages/OsaurusCore/Tests/AppleScript/AppleScriptStringContentsPromotionTests.swift](Packages/OsaurusCore/Tests/AppleScript/AppleScriptStringContentsPromotionTests.swift)
- [Packages/OsaurusCore/Tests/AppleScript/AppleScriptTests.swift](Packages/OsaurusCore/Tests/AppleScript/AppleScriptTests.swift)
- [Packages/OsaurusCore/Tests/ComputerUse/Loop/ComputerUseLoopRunTests.swift](Packages/OsaurusCore/Tests/ComputerUse/Loop/ComputerUseLoopRunTests.swift)
- [Packages/OsaurusCore/Tests/Subagent/SubagentScopeReasoningTests.swift](Packages/OsaurusCore/Tests/Subagent/SubagentScopeReasoningTests.swift)
- [Packages/OsaurusCore/Views/Model/AppleScriptModelsView.swift](Packages/OsaurusCore/Views/Model/AppleScriptModelsView.swift)
- [docs/AGENT_COMPUTER_USE_APPLESCRIPT_PROOF_2026-07-16.md](docs/AGENT_COMPUTER_USE_APPLESCRIPT_PROOF_2026-07-16.md)

</details>



The **Computer Use** subsystem enables Osaurus to autonomously control the macOS desktop and browsers. It provides the perception mechanisms ("eyes") and execution engines ("hands") for agents, allowing them to inspect the screen state via the Accessibility (AX) tree and execute native desktop actions, AppleScripts, or browser operations governed by a multi-tier autonomy policy.

Computer Use operates through structured loops such as **Perceive → Decide → Gate → Act → Verify**. It bridges natural language intent with low-level macOS system events and application-specific automations.

### Subsystem Architecture

The following diagram illustrates the relationship between the perception components, the execution loop, and the native macOS drivers, bridging natural language requests to code entities.

**Computer Use Entity Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["UserRequest"]
        AgentResponse["AgentNarrative"]
    end

    subgraph "Perception"
        SCD["ScreenContextDistiller"]
        SCS["ScreenContextSnapshot"]
        FAT["FrontmostAppTracker"]
    end

    subgraph "ExecutionLoop"
        CUL["ComputerUseLoop"]
        StepInput["AgentStepInput"]
        RunLimits["RunLimits"]
        ASL["AppleScriptLoop"]
    end

    subgraph "DriverLayer"
        MD["MacDriver"]
        NMD["NativeMacDriver"]
        MMD["MockMacDriver"]
        AXM["AccessibilityManager"]
        SCSC["ScreenshotController"]
    end

    UserIntent --> SCD
    SCD --> SCS
    SCS --> CUL
    CUL --> StepInput
    StepInput --> MD
    MD --> NMD
    MD --> MMD
    NMD --> AXM
    AXM -- "AXEvents" --> MacOS["macOSDesktop"]
    CUL -- "StatusFeed" --> AgentResponse
    CUL -.-> ASL
    ASL --> ASES["AppleScriptExecutor"]
    ASES -- "OSA" --> MacOS
```
Sources: [Packages/OsaurusCore/ComputerUse/Loop/ComputerUseLoop.swift:5-12](), [Packages/OsaurusCore/ComputerUse/Driver/Mac/Accessibility.swift:208-215](), [Packages/OsaurusCore/ComputerUse/Perception/ScreenContextDistiller.swift:20-53]()

---

## Screen Perception and Context

Osaurus uses "Screen Context" to provide agents with an ambient understanding of what the user is doing. Rather than dumping raw pixels, the primary perception engine leverages the macOS Accessibility tree to produce a text-only, privacy-safe representation of the screen state [Packages/OsaurusCore/ComputerUse/Perception/ScreenContextSnapshot.swift:5-10]().

*   **ScreenContextDistiller**: Samples the working application, focused input elements, open window lists, and ranked on-screen text [Packages/OsaurusCore/ComputerUse/Perception/ScreenContextDistiller.swift:20-53]().
*   **FrontmostAppTracker**: Monitors app activations via `NSWorkspace` notifications to track the last non-Osaurus application in use [Packages/OsaurusCore/ComputerUse/Perception/FrontmostAppTracker.swift:20-38]().
*   **ScreenContextSnapshot**: Serializes the perceived state into a structured block bounded by `[Screen Context]` tags for prompt injection [Packages/OsaurusCore/ComputerUse/Perception/ScreenContextSnapshot.swift:17-107]().

For details, see [Screen Perception and Context](#14.1).

Sources: [Packages/OsaurusCore/ComputerUse/Perception/ScreenContextDistiller.swift:20-53](), [Packages/OsaurusCore/ComputerUse/Perception/FrontmostAppTracker.swift:20-38](), [Packages/OsaurusCore/ComputerUse/Perception/ScreenContextSnapshot.swift:17-107]()

---

## Action Execution and Policy

Desktop interaction is managed by deterministic control loops enforcing safety policies. The subsystem coordinates low-level coordinate and element-addressed interactions through the `MacDriver` protocol [Packages/OsaurusCore/ComputerUse/Driver/MacDriver.swift:5-12]().

### Execution Loops and Limits
*   **ComputerUseLoop**: Implements the perceive-decide-act-verify cycle with strict termination knobs defined in `RunLimits` (max steps, wall-clock limits, consecutive invalid attempts, and change verification) [Packages/OsaurusCore/ComputerUse/Loop/ComputerUseLoop.swift:22-74](). The `ComputerUseKind` subagent wraps this loop, handling model resolution, policy enforcement, and residency planning [Packages/OsaurusCore/Subagent/Kinds/ComputerUseKind.swift:5-24]().
*   **NativeMacDriver & MockMacDriver**: Provide the production implementation over `AccessibilityManager` and `ScreenshotController`, alongside mock conformers for testing [Packages/OsaurusCore/ComputerUse/Driver/NativeMacDriver.swift:22-35](), [Packages/OsaurusCore/ComputerUse/Driver/MockMacDriver.swift:13-20](), [Packages/OsaurusCore/ComputerUse/Driver/Mac/Accessibility.swift:208-215](), [Packages/OsaurusCore/ComputerUse/Driver/Mac/Screenshot.swift:114-116]().

### Action Control Flow
```mermaid
graph TD
    Proposal["AgentActionProposal"] --> Classifier["EffectClassifier"]
    Classifier --> Policy["AutonomyPolicy"]
    Policy --> Gate{"UserPermissionGate"}
    
    Gate -- "Approved" --> Exec["NativeMacDriver"]
    Gate -- "Declined" --> Feedback["ToolResultDeclined"]
    
    Exec --> Verify["VerificationEngine"]
    Verify --> Outcome["RunOutcome"]
```
Sources: [Packages/OsaurusCore/ComputerUse/Loop/ComputerUseLoop.swift:78-98](), [Packages/OsaurusCore/ComputerUse/Driver/NativeMacDriver.swift:22-35]()

For details, see [Action Execution and Policy](#14.2).

Sources: [Packages/OsaurusCore/ComputerUse/Loop/ComputerUseLoop.swift:22-74](), [Packages/OsaurusCore/Subagent/Kinds/ComputerUseKind.swift:5-24](), [Packages/OsaurusCore/ComputerUse/Driver/NativeMacDriver.swift:22-35](), [Packages/OsaurusCore/ComputerUse/Driver/MockMacDriver.swift:13-20](), [Packages/OsaurusCore/ComputerUse/Driver/Mac/Accessibility.swift:208-215](), [Packages/OsaurusCore/ComputerUse/Driver/Mac/Screenshot.swift:114-116]()

---

## AppleScript and Browser Automation

Beyond native UI actions, Osaurus supports high-level application scripting and browser orchestration.

### AppleScript Subsystem
The AppleScript subsystem allows agents to generate and execute AppleScript to interact with macOS applications.
*   **AppleScriptLoop**: This is the core controller for the AppleScript subagent, managing the generate → classify → gate → execute → feed-back cycle [Packages/OsaurusCore/AppleScript/Loop/AppleScriptLoop.swift:5-16](). It handles script execution, error reporting, and accumulates a per-step transcript [Packages/OsaurusCore/AppleScript/Loop/AppleScriptLoop.swift:39-72]().
*   **AppleScriptModelCatalog**: Defines the curated set of on-device AppleScript models, which are specialized MLX bundles for generating AppleScript [Packages/OsaurusCore/AppleScript/AppleScriptModelCatalog.swift:5-14](). It also manages the `AppleScriptExecutionMode` policy, determining how generated scripts are gated (e.g., `confirmEach` or `autoRunWithWarning`) [Packages/OsaurusCore/AppleScript/AppleScriptModelCatalog.swift:25-31]().
*   **AppleScriptKind**: The subagent kind that serves the `applescript` tool, resolving and driving the `AppleScriptLoop` [Packages/OsaurusCore/Subagent/Kinds/AppleScriptKind.swift:5-8](). It also handles the `mac_query` tool for read-only AppleScript interactions [Packages/OsaurusCore/AppleScript/Tool/MacQueryTool.swift:5-10]().
*   **AppleScriptToolDispatch**: Provides shared argument parsing and dispatch logic for both `applescript` and `mac_query` tools, including normalization of arguments [Packages/OsaurusCore/AppleScript/Tool/AppleScriptToolDispatch.swift:5-10]().

**AppleScript Subsystem Architecture**
```mermaid
graph TD
    Agent["Agent"] --> AppleScriptTool["applescript / mac_query Tool"]
    AppleScriptTool --> AppleScriptToolDispatch["AppleScriptToolDispatch"]
    AppleScriptToolDispatch --> AppleScriptKind["AppleScriptKind (SubagentKind)"]
    AppleScriptKind --> AppleScriptModelCatalog["AppleScriptModelCatalog"]
    AppleScriptKind --> AppleScriptLoop["AppleScriptLoop"]
    AppleScriptLoop --> AppleScriptExecutor["AppleScriptExecutor"]
    AppleScriptExecutor -- "NSAppleScript" --> MacOSApps["macOS Applications"]

    AppleScriptModelCatalog -- "MLXModel" --> ModelManager["ModelManager"]
    ModelManager -- "Download/Install" --> HuggingFaceService["HuggingFaceService"]

    AppleScriptKind -- "Policy" --> AutonomyPolicy["AutonomyPolicy"]
    AppleScriptLoop -- "ExecutionMode" --> AppleScriptExecutionMode["AppleScriptExecutionMode"]
    AppleScriptLoop -- "StepRecord" --> SubagentFeed["SubagentFeed"]
```
Sources: [Packages/OsaurusCore/AppleScript/Loop/AppleScriptLoop.swift:5-16](), [Packages/OsaurusCore/AppleScript/AppleScriptModelCatalog.swift:5-14](), [Packages/OsaurusCore/AppleScript/AppleScriptModelCatalog.swift:25-31](), [Packages/OsaurusCore/Subagent/Kinds/AppleScriptKind.swift:5-8](), [Packages/OsaurusCore/AppleScript/Tool/MacQueryTool.swift:5-10](), [Packages/OsaurusCore/AppleScript/Tool/AppleScriptToolDispatch.swift:5-10](), [Packages/OsaurusCore/AppleScript/Loop/AppleScriptLoop.swift:39-72](), [Packages/OsaurusCore/Tests/AppleScript/AppleScriptTests.swift:106-112]()

### Browser Automation
Browser automation is handled by the `BrowserUseKind` subagent, which provides tools for interacting with web content.
*   **BrowserUseKind**: This subagent manages the `browser_use` capability, running a bounded text loop with a private toolset for browser primitives like navigation, snapshotting, and input [Packages/OsaurusCore/Subagent/Kinds/BrowserUseKind.swift:5-11](). It enforces safety through the `AutonomyPolicy` and the agent's autonomy ceiling [Packages/OsaurusCore/Subagent/Kinds/BrowserUseKind.swift:13-17]().

For details, see [AppleScript and Browser Automation](#14.3).

Sources: [Packages/OsaurusCore/AppleScript/Loop/AppleScriptLoop.swift:5-16](), [Packages/OsaurusCore/AppleScript/AppleScriptModelCatalog.swift:5-14](), [Packages/OsaurusCore/Subagent/Kinds/BrowserUseKind.swift:5-11](), [Packages/OsaurusCore/Subagent/Kinds/BrowserUseKind.swift:13-17]()

---

