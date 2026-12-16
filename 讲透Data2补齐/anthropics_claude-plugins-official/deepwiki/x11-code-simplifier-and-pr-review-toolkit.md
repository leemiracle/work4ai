<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page code-simplifier and PR Review Toolkit · fetched 2026-11-22 -->

# code-simplifier and PR Review Toolkit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/code-simplifier/.claude-plugin/plugin.json](plugins/code-simplifier/.claude-plugin/plugin.json)
- [plugins/code-simplifier/agents/code-simplifier.md](plugins/code-simplifier/agents/code-simplifier.md)
- [plugins/hookify/agents/conversation-analyzer.md](plugins/hookify/agents/conversation-analyzer.md)
- [plugins/plugin-dev/skills/agent-development/SKILL.md](plugins/plugin-dev/skills/agent-development/SKILL.md)
- [plugins/plugin-dev/skills/agent-development/examples/agent-creation-prompt.md](plugins/plugin-dev/skills/agent-development/examples/agent-creation-prompt.md)
- [plugins/plugin-dev/skills/agent-development/examples/complete-agent-examples.md](plugins/plugin-dev/skills/agent-development/examples/complete-agent-examples.md)
- [plugins/plugin-dev/skills/agent-development/references/agent-creation-system-prompt.md](plugins/plugin-dev/skills/agent-development/references/agent-creation-system-prompt.md)
- [plugins/plugin-dev/skills/agent-development/references/triggering-examples.md](plugins/plugin-dev/skills/agent-development/references/triggering-examples.md)
- [plugins/pr-review-toolkit/agents/code-reviewer.md](plugins/pr-review-toolkit/agents/code-reviewer.md)
- [plugins/pr-review-toolkit/agents/comment-analyzer.md](plugins/pr-review-toolkit/agents/comment-analyzer.md)
- [plugins/pr-review-toolkit/agents/pr-test-analyzer.md](plugins/pr-review-toolkit/agents/pr-test-analyzer.md)
- [plugins/pr-review-toolkit/agents/type-design-analyzer.md](plugins/pr-review-toolkit/agents/type-design-analyzer.md)

</details>



## Purpose and Scope

This page documents the `code-simplifier` plugin and the specialized review agents described in `pr-review-toolkit`. The `code-simplifier` agent refines recently modified code while preserving its behavior; the review agents analyze code quality, comments, tests, and type design. [plugins/code-simplifier/.claude-plugin/plugin.json:1-9]() [plugins/code-simplifier/agents/code-simplifier.md:7-52]() [plugins/pr-review-toolkit/agents/code-reviewer.md:8-29]() [plugins/pr-review-toolkit/agents/comment-analyzer.md:8-55]() [plugins/pr-review-toolkit/agents/pr-test-analyzer.md:8-49]() [plugins/pr-review-toolkit/agents/type-design-analyzer.md:8-55]()

Sources: `[plugins/code-simplifier/.claude-plugin/plugin.json:1-9](), [plugins/code-simplifier/agents/code-simplifier.md:7-52](), [plugins/pr-review-toolkit/agents/code-reviewer.md:8-29](), [plugins/pr-review-toolkit/agents/comment-analyzer.md:8-55](), [plugins/pr-review-toolkit/agents/pr-test-analyzer.md:8-49](), [plugins/pr-review-toolkit/agents/type-design-analyzer.md:8-55]()`

---

## The PR Review Toolkit

The page scope identifies `pr-review-toolkit` as a six-agent review toolkit. The supplied agent specifications describe four of those agents: `code-reviewer`, `comment-analyzer`, `pr-test-analyzer`, and `type-design-analyzer`. The provided files do not identify or specify the other two, so their names and behavior are not documented here. [plugins/pr-review-toolkit/agents/code-reviewer.md:1-8]() [plugins/pr-review-toolkit/agents/comment-analyzer.md:1-8]() [plugins/pr-review-toolkit/agents/pr-test-analyzer.md:1-8]() [plugins/pr-review-toolkit/agents/type-design-analyzer.md:1-8]()

### Specialized Agents in the Toolkit

| Agent | Specialty | Review focus |
|---|---|---|
| `code-reviewer` | Code quality | Project-guideline compliance, bugs, and significant quality issues; reports only findings with confidence of at least 80. [plugins/pr-review-toolkit/agents/code-reviewer.md:23-41]() |
| `comment-analyzer` | Comments and documentation | Accuracy against implementation, completeness, long-term value, misleading content, and actionable suggestions. [plugins/pr-review-toolkit/agents/comment-analyzer.md:19-55]() |
| `pr-test-analyzer` | Test coverage | Behavioral coverage, critical gaps, test quality, and prioritized test recommendations. [plugins/pr-review-toolkit/agents/pr-test-analyzer.md:19-49]() |
| `type-design-analyzer` | Type design | Invariants, encapsulation, invariant expression and usefulness, and enforcement. [plugins/pr-review-toolkit/agents/type-design-analyzer.md:18-55]() |

The supplied files describe these four agents’ responsibilities and output approaches; they do not provide specifications for the remaining two toolkit agents. [plugins/pr-review-toolkit/agents/code-reviewer.md:23-56]() [plugins/pr-review-toolkit/agents/comment-analyzer.md:19-79]() [plugins/pr-review-toolkit/agents/pr-test-analyzer.md:19-78]() [plugins/pr-review-toolkit/agents/type-design-analyzer.md:18-118]()

Sources: `[plugins/pr-review-toolkit/agents/code-reviewer.md:1-8](), [plugins/pr-review-toolkit/agents/code-reviewer.md:23-41](), [plugins/pr-review-toolkit/agents/comment-analyzer.md:1-8](), [plugins/pr-review-toolkit/agents/comment-analyzer.md:19-55](), [plugins/pr-review-toolkit/agents/pr-test-analyzer.md:1-8](), [plugins/pr-review-toolkit/agents/pr-test-analyzer.md:19-49](), [plugins/pr-review-toolkit/agents/type-design-analyzer.md:1-8](), [plugins/pr-review-toolkit/agents/type-design-analyzer.md:18-55]()`

---

## code-simplifier Agent

The `code-simplifier` plugin manifest names the plugin, sets version `1.0.0`, and describes it as an agent for improving clarity, consistency, and maintainability while preserving functionality. [plugins/code-simplifier/.claude-plugin/plugin.json:1-9]() Its agent definition uses the `code-simplifier` name and `opus` model, and directs the agent to focus on recently modified code unless given a broader scope. [plugins/code-simplifier/agents/code-simplifier.md:1-5]() [plugins/code-simplifier/agents/code-simplifier.md:41-52]()

### Agent Architecture and Data Flow

The plugin manifest identifies the plugin, while the agent Markdown file contains YAML frontmatter and the system prompt that sets the agent’s role, constraints, process, and proactive operating instruction. [plugins/code-simplifier/.claude-plugin/plugin.json:1-9]() [plugins/code-simplifier/agents/code-simplifier.md:1-52]()

Title: `code-simplifier` configuration and agent-instruction mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Intent["Request to simplify or refine code"]
        RecentChange["Code was recently written or modified"]
        Scope["Broader review explicitly requested"]
    end

    subgraph "Code_Entity_Space"
        Manifest["plugins/code-simplifier/.claude-plugin/plugin.json"]
        AgentFile["plugins/code-simplifier/agents/code-simplifier.md"]
        Frontmatter["name: code-simplifier<br/>model: opus"]
        Description["description: simplifies and refines code"]
        Prompt["System prompt and refinement process"]
        FocusRule["Focus on recently modified code"]
    end

    Manifest --> AgentFile
    AgentFile --> Frontmatter
    AgentFile --> Description
    AgentFile --> Prompt
    Intent --> Description
    RecentChange --> FocusRule
    Scope --> FocusRule
    Frontmatter --> Prompt
    Description --> Prompt
    FocusRule --> Prompt
```

Sources: `[plugins/code-simplifier/.claude-plugin/plugin.json:1-9](), [plugins/code-simplifier/agents/code-simplifier.md:1-52]()`

### Core Refinement Principles

The agent’s system prompt establishes five constraints for refinement. [plugins/code-simplifier/agents/code-simplifier.md:7-41]()

1. **Preserve functionality.** Change implementation rather than intended behavior; preserve original features, outputs, and behavior. [plugins/code-simplifier/agents/code-simplifier.md:9-12]()
2. **Apply project standards.** Follow the project standards referenced in `CLAUDE.md`, including ES module imports, preference for `function` declarations, explicit return types for top-level functions, React component conventions, error-handling patterns, and naming conventions. [plugins/code-simplifier/agents/code-simplifier.md:13-20]()
3. **Enhance clarity.** Reduce unnecessary complexity and nesting, remove redundant code or abstractions, improve names, consolidate related logic, and avoid nested ternaries in favor of `switch` or `if/else` structures. [plugins/code-simplifier/agents/code-simplifier.md:22-30]()
4. **Maintain balance.** Do not sacrifice readability, debuggability, separation of concerns, or useful abstractions merely to reduce line count. [plugins/code-simplifier/agents/code-simplifier.md:32-39]()
5. **Keep the scope focused.** Refine recently modified or touched code unless the user explicitly requests a broader review. [plugins/code-simplifier/agents/code-simplifier.md:41]()

Sources: `[plugins/code-simplifier/agents/code-simplifier.md:7-41]()`

---

## Agent Triggering and Invocation

Agent-development guidance describes two places for trigger information: the YAML `description` field, which is available when the agent is registered, and a “When to invoke” section in the agent body, which contains worked scenarios. [plugins/plugin-dev/skills/agent-development/references/triggering-examples.md:5-10]() The supplied review-agent files use descriptions to summarize their intended triggers; several also provide “When to invoke” examples in the body. [plugins/pr-review-toolkit/agents/code-reviewer.md:1-16]() [plugins/pr-review-toolkit/agents/comment-analyzer.md:1-16]() [plugins/pr-review-toolkit/agents/pr-test-analyzer.md:1-16]() [plugins/pr-review-toolkit/agents/type-design-analyzer.md:1-16]()

### Triggering Mechanisms

Title: Natural-language review requests mapped to agent files

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ReviewCode["Review code against project guidelines"]
        CheckComments["Check comments for accuracy or comment rot"]
        CheckTests["Assess PR test coverage"]
        ReviewTypes["Analyze type design and invariants"]
    end

    subgraph "Code_Entity_Space"
        ReviewerDescription["plugins/pr-review-toolkit/agents/code-reviewer.md<br/>description"]
        CommentDescription["plugins/pr-review-toolkit/agents/comment-analyzer.md<br/>description"]
        TestDescription["plugins/pr-review-toolkit/agents/pr-test-analyzer.md<br/>description"]
        TypeDescription["plugins/pr-review-toolkit/agents/type-design-analyzer.md<br/>description"]
        TriggerGuide["plugins/plugin-dev/skills/agent-development/references/triggering-examples.md"]
    end

    ReviewCode --> ReviewerDescription
    CheckComments --> CommentDescription
    CheckTests --> TestDescription
    ReviewTypes --> TypeDescription
    TriggerGuide --> ReviewerDescription
    TriggerGuide --> CommentDescription
    TriggerGuide --> TestDescription
    TriggerGuide --> TypeDescription
```

Sources: `[plugins/pr-review-toolkit/agents/code-reviewer.md:1-16](), [plugins/pr-review-toolkit/agents/comment-analyzer.md:1-16](), [plugins/pr-review-toolkit/agents/pr-test-analyzer.md:1-16](), [plugins/pr-review-toolkit/agents/type-design-analyzer.md:1-16](), [plugins/plugin-dev/skills/agent-development/references/triggering-examples.md:5-35]()`

| Agent | Trigger scenarios described in its agent file |
|---|---|
| `code-reviewer` | Review after a feature lands, proactive review of newly written code, and pre-PR review; by default, it reviews unstaged changes from `git diff`, unless another scope is specified. [plugins/pr-review-toolkit/agents/code-reviewer.md:10-21]() |
| `comment-analyzer` | Verify newly written documentation comments, check generated documentation, and review added or modified comments before a PR. [plugins/pr-review-toolkit/agents/comment-analyzer.md:10-16]() |
| `pr-test-analyzer` | Evaluate coverage for a new PR, check coverage after a PR adds new logic, and perform a final pre-review coverage check. [plugins/pr-review-toolkit/agents/pr-test-analyzer.md:10-16]() |
| `type-design-analyzer` | Review a newly introduced type or review types added in a PR. [plugins/pr-review-toolkit/agents/type-design-analyzer.md:10-16]() |
| `code-simplifier` | Refine recently written or modified code proactively; the agent also permits an explicitly broader scope. [plugins/code-simplifier/agents/code-simplifier.md:41-52]() |

The general agent-development guidance recommends trigger descriptions with prose summaries and worked scenarios, and distinguishes those descriptions from the body’s invocation scenarios. [plugins/plugin-dev/skills/agent-development/references/triggering-examples.md:5-35]()

Sources: `[plugins/pr-review-toolkit/agents/code-reviewer.md:10-21](), [plugins/pr-review-toolkit/agents/comment-analyzer.md:10-16](), [plugins/pr-review-toolkit/agents/pr-test-analyzer.md:10-16](), [plugins/pr-review-toolkit/agents/type-design-analyzer.md:10-16](), [plugins/code-simplifier/agents/code-simplifier.md:41-52](), [plugins/plugin-dev/skills/agent-development/references/triggering-examples.md:5-35]()`

---

## Implementation Details

### Plugin Manifest

The `code-simplifier` manifest is `plugins/code-simplifier/.claude-plugin/plugin.json`. It defines the plugin name, version, description, and author metadata. [plugins/code-simplifier/.claude-plugin/plugin.json:1-9]() The agent implementation and instructions are in `plugins/code-simplifier/agents/code-simplifier.md`. [plugins/code-simplifier/agents/code-simplifier.md:1-52]()

Sources: `[plugins/code-simplifier/.claude-plugin/plugin.json:1-9](), [plugins/code-simplifier/agents/code-simplifier.md:1-52]()`

### 6-Step Refinement Process

The agent instructions define a six-step refinement process: identify recently modified sections, find opportunities to improve consistency and clarity, apply project practices, preserve functionality, verify the result is simpler and more maintainable, and document only significant changes that affect understanding. [plugins/code-simplifier/agents/code-simplifier.md:43-51]()

| Step | Agent instruction |
|---|---|
| Identify | Locate recently modified code sections. [plugins/code-simplifier/agents/code-simplifier.md:43-46]() |
| Analyze | Look for opportunities to improve elegance and consistency. [plugins/code-simplifier/agents/code-simplifier.md:45-47]() |
| Apply | Apply project-specific practices and coding standards. [plugins/code-simplifier/agents/code-simplifier.md:47]() |
| Ensure | Preserve all functionality. [plugins/code-simplifier/agents/code-simplifier.md:48]() |
| Verify | Confirm the result is simpler and more maintainable. [plugins/code-simplifier/agents/code-simplifier.md:49]() |
| Document | Record only significant changes that affect understanding. [plugins/code-simplifier/agents/code-simplifier.md:50-51]() |

Sources: `[plugins/code-simplifier/agents/code-simplifier.md:43-51]()`

---

## Workflow Integration

The `code-simplifier` prompt instructs the agent to operate autonomously and proactively, refining code after it is written or modified without requiring an explicit request. [plugins/code-simplifier/agents/code-simplifier.md:52]() The available materials specify this behavior as an agent instruction; they do not show a hook, event handler, or orchestration implementation that automatically dispatches it.

Title: `code-simplifier` instruction flow

```mermaid
sequenceDiagram
    participant Change as "Code is written or modified"
    participant AgentFile as "plugins/code-simplifier/agents/code-simplifier.md"
    participant Agent as "code-simplifier agent"
    participant Scope as "Recently modified code"
    participant Result as "Refined code and significant-change notes"

    Change->>AgentFile: "Matches proactive instruction"
    AgentFile->>Agent: "Role, constraints, and refinement process"
    Agent->>Scope: "Identify and analyze in-scope sections"
    Agent->>Agent: "Apply standards and preserve functionality"
    Agent->>Result: "Verify refinement and document significant changes"
```

Sources: `[plugins/code-simplifier/agents/code-simplifier.md:9-12](), [plugins/code-simplifier/agents/code-simplifier.md:41-52]()`

### Autonomous Operation

The agent’s final instruction says it operates autonomously and proactively, refining code immediately after it is written or modified without requiring an explicit request. [plugins/code-simplifier/agents/code-simplifier.md:52]() The provided files do not describe the mechanism that dispatches the agent, so this instruction should not be interpreted as evidence of a particular hook or runtime call path.

Sources: `[plugins/code-simplifier/agents/code-simplifier.md:52]()`

### Review Precision and Confidence

The `code-reviewer` assigns a 0–100 confidence score to each issue and instructs the agent to report only issues scoring at least 80. [plugins/pr-review-toolkit/agents/code-reviewer.md:31-41]() Its output groups findings into Critical (90–100) and Important (80–89) categories, and asks for a brief summary when no qualifying issues are found. [plugins/pr-review-toolkit/agents/code-reviewer.md:43-56]()

| Confidence range | Guidance in the agent prompt |
|---|---|
| 0–25 | Likely false positive or pre-existing issue. [plugins/pr-review-toolkit/agents/code-reviewer.md:33-36]() |
| 26–50 | Minor nitpick not explicitly required by `CLAUDE.md`. [plugins/pr-review-toolkit/agents/code-reviewer.md:35-37]() |
| 51–75 | Valid but low impact. [plugins/pr-review-toolkit/agents/code-reviewer.md:37-39]() |
| 76–90 | Important issue requiring attention. [plugins/pr-review-toolkit/agents/code-reviewer.md:38-39]() |
| 91–100 | Critical bug or explicit `CLAUDE.md` violation. [plugins/pr-review-toolkit/agents/code-reviewer.md:38-41]() |

The threshold is confidence **≥ 80**; only findings meeting it should be reported. [plugins/pr-review-toolkit/agents/code-reviewer.md:41]()

Sources: `[plugins/pr-review-toolkit/agents/code-reviewer.md:31-56]()`

---

