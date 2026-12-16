<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · page 9 Skills and Workflow Guides · fetched 2026-11-13 -->

# Skills and Workflow Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/chrome-devtools-cli/SKILL.md](skills/chrome-devtools-cli/SKILL.md)
- [skills/chrome-devtools/SKILL.md](skills/chrome-devtools/SKILL.md)
- [src/config/cli-options.ts](src/config/cli-options.ts)
- [src/tools/css.ts](src/tools/css.ts)
- [tests/tools/css.test.ts](tests/tools/css.test.ts)

</details>



The `chrome-devtools-mcp` server includes a set of structured guide files (found in the `skills/` directory) designed to provide AI agents with specific prompts, mental models, and step-by-step patterns for complex DevTools tasks. These skills bridge the gap between raw tool capabilities and high-level engineering workflows like performance optimization, accessibility auditing, and CLI automation.

As a parent section, this page provides a high-level overview of the pre-built `SKILL.md` guides shipped with the codebase. For detailed breakdowns, refer to the child pages:
- [General DevTools and CLI Skills](#9.1)
- [Performance and Accessibility Skills](#9.2)
- [Memory Leak Debugging Skill](#9.3)
- [Troubleshooting and Cookie Debugging Skills](#9.4)

## Overview of Skills

Skills are defined as `SKILL.md` files that instruct the AI on how to combine multiple tools to achieve a goal. They often include references to JavaScript snippets that can be executed via `evaluate_script` to extract data not natively available in the Chrome DevTools Protocol (CDP) summaries.

### General DevTools and CLI Skills
The baseline skill for general browser automation and debugging establishes the core "Navigate → Wait → Snapshot → Interact" pattern [skills/chrome-devtools/SKILL.md:18-25](). It emphasizes the use of `take_snapshot` to retrieve element `uid`s from the accessibility tree, which is more robust for AI interaction than raw DOM paths [skills/chrome-devtools/SKILL.md:16](). It also covers the `chrome-devtools-cli` daemon-based workflow where a background process manages browser state [skills/chrome-devtools-cli/SKILL.md:14-16]().

For details, see [General DevTools and CLI Skills](#9.1).

### Performance and Accessibility Skills
These guides focus on semantic HTML, ARIA compliance, keyboard navigation, and Largest Contentful Paint (LCP) optimization. They leverage `take_snapshot` to expose the accessibility tree [skills/a11y-debugging/SKILL.md:8-9]() and guide agents through parsing Lighthouse reports and trace insights like `LCPBreakdown` across its four subparts: TTFB, Resource Load Delay, Resource Load Duration, and Element Render Delay [skills/debug-optimize-lcp/SKILL.md:16-26]().

For details, see [Performance and Accessibility Skills](#9.2).

### Memory Leak Debugging Skill
This workflow outlines capturing heap snapshots using `take_heapsnapshot` [skills/memory-leak-debugging/SKILL.md:25](). It recommends using MCP memory tools to analyze `.heapsnapshot` files [skills/memory-leak-debugging/SKILL.md:12]() and highlights common leak patterns such as detached DOM nodes, closures, and event listeners [skills/memory-leak-debugging/SKILL.md:14-15]().

For details, see [Memory Leak Debugging Skill](#9.3).

### Troubleshooting and Cookie Debugging Skills
These diagnostic guides provide a state machine for resolving connection, configuration, and target issues [skills/troubleshooting/SKILL.md:10-50]() as well as auditing cookie security attributes (`SameSite`, `CHIPS/Partitioned`) and client-side manipulation via the `cookieStore` API [skills/cookie-debugging/SKILL.md:13-15]().

For details, see [Troubleshooting and Cookie Debugging Skills](#9.4).

## Workflow Architecture

The following diagram illustrates how these skills translate natural language requests into specific tool sequences and code-level interactions.

### From Natural Language to Code Entities
"This diagram shows how a user intent is routed through a Skill definition to invoke specific tools defined in the MCP server."

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A11yIntent["UserIntent: 'CheckAccessibility'"]
        MemIntent["UserIntent: 'FindMemoryLeak'"]
        LCPIntent["UserIntent: 'OptimizeLCP'"]
    end

    subgraph "SkillLayer"
        A11y_Skill["a11y-debugging/SKILL.md"]
        Mem_Skill["memory-leak-debugging/SKILL.md"]
        LCP_Skill["debug-optimize-lcp/SKILL.md"]
    end

    subgraph "CodeEntitySpace"
        SnapTool["take_snapshot"]
        EvalTool["evaluate_script"]
        HeapTool["take_heapsnapshot"]
        PerfTraceTool["performance_start_trace"]
        PerfAnalyzeTool["performance_analyze_insight"]
        McpCtx["McpContext"]
    end

    A11yIntent --> A11y_Skill
    MemIntent --> Mem_Skill
    LCPIntent --> LCP_Skill

    A11y_Skill --> SnapTool
    A11y_Skill --> EvalTool
    Mem_Skill --> HeapTool
    LCP_Skill --> PerfTraceTool
    LCP_Skill --> PerfAnalyzeTool
    LCP_Skill --> EvalTool

    SnapTool --> McpCtx
    HeapTool --> McpCtx
    PerfTraceTool --> McpCtx
    PerfAnalyzeTool --> McpCtx
```
Sources: [skills/a11y-debugging/SKILL.md:41-49](), [skills/memory-leak-debugging/SKILL.md:20-26](), [skills/debug-optimize-lcp/SKILL.md:36-54]()

## Skill-Tool Interaction Matrix

The table below maps common workflows defined in the skills to the primary tools they utilize.

| Workflow Step | Primary Tool(s) | Skill Context |
| :--- | :--- | :--- |
| **Initial Discovery** | `list_pages`, `take_snapshot` | [General DevTools and CLI Skills](#9.1) |
| **A11y Audit** | `lighthouse_audit`, `list_console_messages` | [Performance and Accessibility Skills](#9.2) |
| **State Interaction** | `click`, `fill`, `press_key` | [General DevTools and CLI Skills](#9.1) |
| **Memory Capture** | `take_heapsnapshot` | [Memory Leak Debugging Skill](#9.3) |
| **Custom Inspection** | `evaluate_script` | [Performance and Accessibility Skills](#9.2) |
| **LCP Performance Trace** | `performance_start_trace`, `performance_analyze_insight` | [Performance and Accessibility Skills](#9.2) |
| **Cookie Inspection** | `evaluate_script` (using `cookieStore`) | [Troubleshooting and Cookie Debugging Skills](#9.4) |

Sources: [skills/chrome-devtools/SKILL.md:18-39](), [skills/a11y-debugging/SKILL.md:25-30](), [skills/debug-optimize-lcp/SKILL.md:16-26]()

## Diagnostic Workflow

When a tool fails, agents transition to troubleshooting workflows to resolve connection or configuration issues.

### Troubleshooting State Machine
"This diagram maps the diagnostic steps defined in the Troubleshooting Skill to the system's configuration and logging entities."

```mermaid
stateDiagram-v2
    [*] --> FindConfig: "Trigger: Tool Failure"
    FindConfig --> CheckCommonErrors: "Read .mcp.json / .claude/settings.json"
    
    state CheckCommonErrors {
        direction LR
        PortError["Could not find DevToolsActivePort"] --> RemoteDebug: "Action: chrome://inspect"
        EmptyList["Empty list_pages"] --> CheckTypos: "Verify --autoConnect flags"
        ReadOnly["Only 9 tools available"] --> CheckMode: "Disable Read-Only in Client"
        TargetClosed["Target closed"] --> CheckChromeState: "Ensure Chrome is not crashing"
    }

    CheckCommonErrors --> ReadKnownIssues: "Error persists, check docs/troubleshooting.md"
    ReadKnownIssues --> RunDiagnostics: "Test server directly"
    RunDiagnostics --> InspectLogs: "Use --logFile"
    InspectLogs --> [*]: "Resolve or Escalate"
```
Sources: [skills/troubleshooting/SKILL.md:10-50](), [docs/troubleshooting.md:42-127]()

## Related Resources
- **[Tool Reference](#4)**: Detailed parameter documentation for every tool mentioned in these guides.
- **[Troubleshooting](#8)**: The comprehensive guide for manual resolution of server issues.
- **[Architecture](#3)**: Details on how `McpContext` and collectors manage data.

---
Sources:
- [skills/chrome-devtools/SKILL.md:1-73]()
- [skills/a11y-debugging/SKILL.md:1-90]()
- [skills/memory-leak-debugging/SKILL.md:1-51]()
- [skills/troubleshooting/SKILL.md:1-99]()
- [skills/chrome-devtools-cli/SKILL.md:1-125]()
- [skills/debug-optimize-lcp/SKILL.md:1-121]()

---

