<!-- source: DeepWiki mcp.deepwiki.com · repo ZhangHanDong/harness-engineering-from-cc-to-ai-coding · page 6 Part V — Safety and Permissions: Defense in Depth · fetched 2026-11-13 -->

# Part V — Safety and Permissions: Defense in Depth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/part5/ch16.md](book/src/part5/ch16.md)
- [book/src/part5/ch17.md](book/src/part5/ch17.md)
- [book/src/part5/ch18.md](book/src/part5/ch18.md)
- [book/src/part5/ch19.md](book/src/part5/ch19.md)

</details>



This section provides a high-level overview of Claude Code's security architecture. As an AI agent capable of executing arbitrary shell commands and modifying source code, Claude Code implements a "Defense in Depth" strategy to balance autonomous efficiency with user safety. This model ensures that high-risk operations are intercepted, while routine tasks proceed with minimal friction.

The security model is composed of four primary layers:
1.  **A Granular Permission System**: The core logic that determines if a tool call requires user intervention based on the current mode and predefined rules.
2.  **The YOLO Classifier**: An "AI-auditing-AI" mechanism that uses a separate model instance to make autonomous safety decisions in "auto" mode.
3.  **User-Defined Hooks**: Interception points that allow users to run custom scripts or validation logic before and after tool execution.
4.  **CLAUDE.md Instruction Overlays**: A natural language instruction layer that allows project-specific behavioral overrides.

---

## 6.1 Permission System
The permission system is the primary gatekeeper for all tool execution. It operates on a hierarchy of six permission modes (e.g., `default`, `acceptEdits`, `plan`) defined in `types/permissions.ts`. When a tool is invoked, it passes through a three-layer validation pipeline: **Validate** (hard rules), **Permission** (mode-based logic), and **Classify** (AI-based adjudication).

Key components include:
*   **Mode Cycling**: Logic in `getNextPermissionMode.ts` allows users to toggle between safety levels.
*   **Rule Matching**: A sophisticated matching engine in `shellRuleMatching.ts` that supports exact, prefix, and wildcard patterns for shell commands.
*   **Bash-Specific Checks**: Specialized logic in `bashPermissions.ts` to handle dangerous patterns like `rm -rf` or access to sensitive files like `.ssh/`.

For details, see [Chapter 16 — Permission System](#6.1).

**Sources**: [types/permissions.ts:16-34](), [getNextPermissionMode.ts:34-79](), [shellRuleMatching.ts:25-38](), [permissions.ts:473-500]().

---

## 6.2 YOLO Classifier
The YOLO (You Only Look Once) classifier, implemented in `yoloClassifier.ts`, enables "Graduated Autonomy." When the system is in `auto` mode, instead of prompting the user, it sends the proposed action to a secondary Claude API call. This classifier acts as a safety valve, determining if an action is "safe" within the current context.

Key safety features include:
*   **Safe Tool White-listing**: Tools like `file_read` or `grep` bypass the classifier entirely for efficiency.
*   **Denial Tracking**: The system tracks consecutive and total denials (via `DENIAL_LIMITS`) to prevent the agent from entering a "destructive loop."
*   **Two-Stage Inference**: A fast XML-based check followed by a deeper "thinking" phase for ambiguous actions.

For details, see [Chapter 17 — YOLO Classifier](#6.2).

**Sources**: [yoloClassifier.ts:1012-1018](), [classifierDecision.ts:56-94](), [yoloClassifier.ts:252-258]().

---

## 6.3 Hooks: User-Defined Interception Points
Hooks provide a mechanism for users to inject custom logic into the agent's lifecycle. Defined in `hooks.ts`, these hooks can trigger shell commands or LLM prompts at 26 different event points, such as `PreToolUse` or `PostToolUse`.

Common use cases include:
*   **Pre-execution Audits**: Running a security scanner before allowing a `bash` command.
*   **Environment Setup**: Automatically exporting environment variables during `SessionStart`.
*   **Validation**: Requiring a successful test run before a `PostToolUse` event is considered successful.

For details, see [Chapter 18 — Hooks: User-Defined Interception Points](#6.3).

**Sources**: [hooksConfigManager.ts:28-264](), [types/hooks.ts:72-78](), [hooks.ts:917-926]().

---

## 6.4 CLAUDE.md: User Instructions as an Override Layer
`CLAUDE.md` serves as the "Natural Language Control Plane." It allows users to define project-specific rules (e.g., "Always use TypeScript," "Never delete the `dist` folder") that are injected directly into the system prompt with high priority.

The system uses a 4-layer priority hierarchy:
1.  **Managed Memory**: Global corporate policies (e.g., `/etc/claude-code/CLAUDE.md`).
2.  **User Memory**: Personal global preferences.
3.  **Project Memory**: Repository-specific instructions.
4.  **Local Memory**: Machine-specific overrides (`CLAUDE.local.md`).

For details, see [Chapter 19 — CLAUDE.md: User Instructions as an Override Layer](#6.4).

**Sources**: [claudemd.ts:89-91](), [claudemd.ts:790-1075](), [claudemd.ts:451-535]().

---

## System Relationships: Natural Language to Code Entity Space

The following diagrams illustrate how the high-level security concepts map to specific code entities and how data flows through the permission pipeline.

### Permission Validation Pipeline
This diagram shows how a `ToolUse` request is processed by the permission classes.

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI["User initiates: 'Delete build folder'"]
    end

    subgraph "Code Entity Space (System Logic)"
        TC["ToolCall: Bash(rm -rf build)"]
        HP["hasPermissionsToUseTool() [permissions.ts]"]
        CP["checkPermissions() [BashTool.ts]"]
        RM["matchWildcardPattern() [shellRuleMatching.ts]"]
        YC["classifyYoloAction() [yoloClassifier.ts]"]
        
        UI --> TC
        TC --> HP
        HP --> CP
        CP --> RM
        RM -- "Ask User" --> YC
        YC -- "Auto Mode Only" --> Decision{"Allow?"}
    end
    
    Sources: [permissions.ts:473-500](), [shellRuleMatching.ts:90-154](), [yoloClassifier.ts:1012-1018]()
```

### Instruction Injection Hierarchy
This diagram bridges the `CLAUDE.md` text files to the `SystemPrompt` construction.

```mermaid
graph TD
    subgraph "Natural Language Space (Instruction Files)"
        GMD["Global: ~/.claude/CLAUDE.md"]
        PMD["Project: ./CLAUDE.md"]
        LMD["Local: ./CLAUDE.local.md"]
    end

    subgraph "Code Entity Space (Prompt Construction)"
        GMF["getMemoryFiles() [claudemd.ts]"]
        PMF["processMemoryFile() [claudemd.ts]"]
        SPI["systemPromptSection() [systemPromptSections.ts]"]
        LLM["Claude API Request"]

        GMD & PMD & LMD --> GMF
        GMF --> PMF
        PMF --> SPI
        SPI -- "MEMORY_INSTRUCTION_PROMPT" --> LLM
    end

    Sources: [claudemd.ts:790-850](), [claudemd.ts:89-91](), [systemPromptSections.ts:1-50]()
```

| Component | Key Code Entity | File Path |
| :--- | :--- | :--- |
| **Permission Modes** | `PermissionMode` | `types/permissions.ts` |
| **YOLO Logic** | `classifyYoloAction` | `yoloClassifier.ts` |
| **Hook Registry** | `HooksSettings` | `schemas/hooks.ts` |
| **Instruction Loading** | `getMemoryFiles` | `claudemd.ts` |
| **Rule Matching** | `ShellPermissionRule` | `shellRuleMatching.ts` |

**Sources**: [types/permissions.ts:28-34](), [yoloClassifier.ts:1012-1018](), [schemas/hooks.ts:31-163](), [claudemd.ts:790-800](), [shellRuleMatching.ts:135-140]()

---

