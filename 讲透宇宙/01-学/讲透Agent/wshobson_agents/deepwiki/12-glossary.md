<!-- source: DeepWiki mcp.deepwiki.com · repo wshobson/agents · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/agent-skills.md](docs/agent-skills.md)
- [docs/agents.md](docs/agents.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/plugin-eval.md](docs/plugin-eval.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/usage.md](docs/usage.md)
- [plugins/block-no-verify/.claude-plugin/plugin.json](plugins/block-no-verify/.claude-plugin/plugin.json)
- [plugins/block-no-verify/commands/block-no-verify.md](plugins/block-no-verify/commands/block-no-verify.md)
- [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md](plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md)
- [plugins/functional-programming/agents/haskell-pro.md](plugins/functional-programming/agents/haskell-pro.md)
- [plugins/plugin-eval/src/plugin_eval/engine.py](plugins/plugin-eval/src/plugin_eval/engine.py)
- [plugins/plugin-eval/src/plugin_eval/layers/judge.py](plugins/plugin-eval/src/plugin_eval/layers/judge.py)
- [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py](plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py)
- [plugins/plugin-eval/tests/test_engine.py](plugins/plugin-eval/tests/test_engine.py)
- [plugins/plugin-eval/tests/test_judge.py](plugins/plugin-eval/tests/test_judge.py)
- [plugins/plugin-eval/tests/test_monte_carlo.py](plugins/plugin-eval/tests/test_monte_carlo.py)
- [plugins/protect-mcp/hooks/hooks.json](plugins/protect-mcp/hooks/hooks.json)
- [plugins/protect-mcp/test/run-tests.sh](plugins/protect-mcp/test/run-tests.sh)
- [plugins/review-agent-governance/.claude-plugin/plugin.json](plugins/review-agent-governance/.claude-plugin/plugin.json)
- [plugins/review-agent-governance/README.md](plugins/review-agent-governance/README.md)
- [plugins/review-agent-governance/agents/review-policy-author.md](plugins/review-agent-governance/agents/review-policy-author.md)
- [plugins/review-agent-governance/commands/approve-review.md](plugins/review-agent-governance/commands/approve-review.md)
- [plugins/review-agent-governance/commands/list-pending.md](plugins/review-agent-governance/commands/list-pending.md)
- [plugins/review-agent-governance/hooks/hooks.json](plugins/review-agent-governance/hooks/hooks.json)
- [plugins/review-agent-governance/policies/review-agent-governance.cedar](plugins/review-agent-governance/policies/review-agent-governance.cedar)
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md](plugins/review-agent-governance/skills/review-agent-setup/SKILL.md)

</details>



This page provides definitions for codebase-specific terminology, architectural patterns, and domain concepts used throughout the `claude-code-workflows` repository. It serves as a technical reference for engineers to understand the implementation details and data flow of the system's core components.

## Core Architecture Terms

### Plugin
A self-contained, granular unit of functionality. Each plugin is isolated with its own set of agents, commands, and skills [README.md:32-37](). Plugins are registered in the global `marketplace.json` [/.claude-plugin/marketplace.json:12-13]().

### Agent
A domain-specific AI persona defined by a markdown file. Agents are assigned to specific models (Opus, Sonnet, or Haiku) based on task complexity [README.md:3]().
*   **Implementation**: Defined in `agents/` directories within a plugin (e.g., `plugins/backend-development/agents/backend-architect.md`) [docs/agents.md:13]().
*   **Data Structure**: Represented by the `ParsedAgent` class [plugins/plugin-eval/src/plugin_eval/parser.py:37-48]().

### Skill
A modular knowledge package used to extend an agent's capabilities. Skills use **Progressive Disclosure** to minimize token usage by loading detailed information only when a specific trigger is met [README.md:38]().
*   **Structure**: Each skill resides in its own directory with a `SKILL.md` file and optional `references/` or `assets/` [plugins/plugin-eval/src/plugin_eval/parser.py:59-118]().
*   **Data Structure**: Represented by the `ParsedSkill` class [plugins/plugin-eval/src/plugin_eval/parser.py:14-34]().

### Orchestrator
A specialized agent or command designed to coordinate multiple "worker" agents to complete complex, multi-phase workflows [README.md:18]().
*   **Example**: `eval-orchestrator` coordinates the `eval-judge` agent and the Python CLI [plugins/plugin-eval/agents/eval-orchestrator.md:1-17]().

### Natural Language Space to Code Entity Mapping

The following diagram illustrates how conceptual terms in natural language map to specific code entities and file structures.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Install a Plugin'"]
        B["'Agent Expert'"]
        C["'Specialized Skill'"]
    end

    subgraph "Code Entity Space"
        A1["marketplace.json entry"]
        A2["plugin.json metadata"]
        B1["ParsedAgent Class"]
        B2["Agent Markdown File"]
        C1["ParsedSkill Class"]
        C2["SKILL.md + references/"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
```
**Sources**: [/.claude-plugin/marketplace.json:1-12](), [plugins/plugin-eval/src/plugin_eval/parser.py:14-48](), [README.md:84-101]()

---

## PluginEval Framework Terms

### Evaluation Layers
The three-tier pipeline used to certify plugin quality [README.md:142]().
1.  **Layer 1: Static Analysis**: Instant checks for structural completeness and anti-patterns [plugins/plugin-eval/src/plugin_eval/engine.py:76-78]().
2.  **Layer 2: LLM Judge**: Semantic evaluation of skill quality using Claude (typically Sonnet or Haiku) [plugins/plugin-eval/src/plugin_eval/layers/judge.py:119-124]().
3.  **Layer 3: Monte Carlo**: Statistical reliability testing via repeated simulated runs [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:105-110]().

### Anti-Pattern
A detectable flaw in plugin or skill design that results in a score penalty [README.md:145]().
*   **Implementation**: Penalties are applied during the composite score calculation in `StaticAnalyzer` [plugins/plugin-eval/src/plugin_eval/engine.py:9]().

### Composite Score
The final quality metric (0-100) calculated by blending scores from different layers using specific weights per dimension [plugins/plugin-eval/agents/eval-orchestrator.md:35-52]().

### Quality Dimensions
The 10 specific categories evaluated by PluginEval [plugins/plugin-eval/src/plugin_eval/engine.py:22-33]():
*   `triggering_accuracy`: Reliability of activation.
*   `orchestration_fitness`: How well it fits into multi-agent flows.
*   `progressive_disclosure`: Efficiency of knowledge loading.
*   `token_efficiency`: Minimal context usage.

**Evaluation Data Flow**
```mermaid
sequenceDiagram
    participant CLI as "plugin-eval CLI"
    participant Engine as "EvalEngine"
    participant Static as "StaticAnalyzer"
    participant Judge as "JudgeAnalyzer (Claude)"
    participant MC as "MonteCarloAnalyzer"

    CLI->>Engine: evaluate_skill(path)
    Engine->>Static: analyze_skill(ParsedSkill)
    Static-->>Engine: LayerResult (Static)
    
    Note over Engine: If depth >= Standard
    Engine->>Judge: assess_all(ParsedSkill)
    Judge-->>Engine: LayerResult (Judge)
    
    Note over Engine: If depth >= Deep
    Engine->>MC: run_simulations(n_runs)
    MC-->>Engine: LayerResult (Monte Carlo)
    
    Engine->>Engine: _build_composite(layers)
    Engine-->>CLI: PluginEvalResult
```
**Sources**: [plugins/plugin-eval/src/plugin_eval/engine.py:60-129](), [plugins/plugin-eval/src/plugin_eval/layers/judge.py:130-168](), [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:116-169]()

---

## Statistical Methods

### Wilson Score CI
A binomial proportion confidence interval used to determine the reliability of a skill's activation rate [plugins/plugin-eval/src/plugin_eval/stats.py:10-31]().

### Bootstrap CI
A method for estimating the confidence interval of a mean by resampling data with replacement. Used for quality scores in Monte Carlo simulations [plugins/plugin-eval/src/plugin_eval/stats.py:34-61]().

### Cohen's Kappa
A statistical measure of inter-rater agreement. Used to compare the consistency between different LLM judges [plugins/plugin-eval/src/plugin_eval/stats.py:94-111]().

### Coefficient of Variation (CV)
The ratio of the standard deviation to the mean. In PluginEval, a lower CV indicates higher consistency in a skill's output [plugins/plugin-eval/src/plugin_eval/stats.py:83-91]().

**Sources**: [plugins/plugin-eval/src/plugin_eval/stats.py:1-111](), [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:13-18]()

---

## Workflow & Tooling Terms

### Conductor
A plugin implementing **Context-Driven Development**. It manages the lifecycle of a feature through "tracks" (Context → Spec → Plan → Implement) [plugins/conductor/.claude-plugin/plugin.json:1-10]().

### Slash Commands
Explicit tools invoked by the user (e.g., `/eval`, `/plugin install`).
*   **Implementation**: Defined in `.md` files within a plugin's `commands/` directory [plugins/plugin-eval/commands/eval.md:1-4]().

### Four-Tier Model Strategy
The logic for assigning agents to specific Anthropic models [README.md:3]():
*   **Opus 4.6**: Complex reasoning, architecture, and system design.
*   **Sonnet 4.6**: General development, coding, and review tasks.
*   **Haiku 4.5**: Fast classification, synthetic data generation, and simple utilities.
*   **Inherit**: Uses the parent agent's model setting.

**Sources**: [README.md:3-9](), [docs/agents.md:11-22](), [plugins/conductor/.claude-plugin/plugin.json:4]()

---

## Governance and Security Hook Terminology

### PreToolUse Hook
A mechanism that allows custom logic to be executed *before* an AI agent's tool call. This hook can inspect the tool and its input, and either allow, warn, or block the execution [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:34-54]().
*   **Implementation**: Configured in `.claude/settings.json` under the `hooks.PreToolUse` array. Each entry specifies a `matcher` (e.g., "Bash", "Read") and a `command` to execute [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:43-54]().
*   **Exit Codes**: The hook's exit code determines the outcome: `0` (allow), `1` (warning, proceed), `2` (block) [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:66-71]().

### PostToolUse Hook
A mechanism that allows custom logic to be executed *after* an AI agent's tool call has completed. This is typically used for auditing, logging, or generating signed receipts [plugins/protect-mcp/hooks/hooks.json:14-23]().
*   **Implementation**: Configured in `.claude/settings.json` under the `hooks.PostToolUse` array, similar to `PreToolUse` hooks [plugins/protect-mcp/hooks/hooks.json:14-23]().

### Cedar
AWS's open-source authorization policy language. It is used to define fine-grained access control policies for AI agent actions [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:187]().
*   **Usage**: Policies are written in `.cedar` files (e.g., `review-governance.cedar`) and evaluated by the `protect-mcp` utility [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:37-40]().

### Ed25519
A high-performance elliptic curve digital signature algorithm (RFC 8032) used for cryptographically signing receipts of AI agent actions. This ensures the integrity and authenticity of audit trails [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:185]().

### Receipt Chain
A hash-chained sequence of cryptographically signed records (receipts) that document every AI agent action. Each receipt contains details about the tool call, its input, output, and a signature, linking it to the previous receipt to form an immutable audit trail [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:145-146]().
*   **Verification**: The chain can be verified offline using tools like `@veritasacta/verify` [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:106-108]().

### Approval Window
A temporary state, typically indicated by a flag file (e.g., `.review-approved`), that bypasses certain governance policies for a specific set of AI agent actions. This allows for human-in-the-loop approval of sensitive operations [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:60-62]().
*   **Management**: Opened by commands like `/approve-review` [plugins/review-agent-governance/commands/approve-review.md:1-2](), and closed by manually removing the flag file.

### `protect-mcp`
A utility (often invoked via `npx`) that evaluates Cedar policies against AI agent tool calls and generates Ed25519-signed receipts. It acts as the core enforcement and auditing component for agent governance [plugins/protect-mcp/hooks/hooks.json:9-10]().

**Governance Hook Data Flow**
```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant ClaudeCode as "Claude Code Runtime"
    participant PreToolUseHook as "PreToolUse Hook (protect-mcp)"
    participant CedarPolicy as "Cedar Policy (e.g., review-governance.cedar)"
    participant ApprovalWindow as "Approval Window (.review-approved)"
    participant PostToolUseHook as "PostToolUse Hook (protect-mcp)"
    participant ReceiptChain as "Receipt Chain (review-receipts/)"

    Agent->>ClaudeCode: Proposes Tool Call (Tool, Input)
    ClaudeCode->>PreToolUseHook: Execute PreToolUse Hook
    PreToolUseHook->>ApprovalWindow: Check for Approval Flag
    alt Approval Flag Present
        ApprovalWindow-->>PreToolUseHook: Flag Found (Bypass Policy)
        PreToolUseHook-->>ClaudeCode: Exit 0 (Allow)
    else No Approval Flag
        ApprovalWindow-->>PreToolUseHook: Flag Not Found
        PreToolUseHook->>CedarPolicy: Evaluate Policy (Tool, Input)
        alt Policy Denies
            CedarPolicy-->>PreToolUseHook: Decision: Deny
            PreToolUseHook-->>ClaudeCode: Exit 2 (Block)
            ClaudeCode-->>Agent: Tool Call Blocked
        else Policy Permits
            CedarPolicy-->>PreToolUseHook: Decision: Permit
            PreToolUseHook-->>ClaudeCode: Exit 0 (Allow)
        end
    end
    
    opt If Allowed
        ClaudeCode->>ClaudeCode: Execute Tool (produces Output)
        ClaudeCode->>PostToolUseHook: Execute PostToolUse Hook
        PostToolUseHook->>ReceiptChain: Sign & Append Receipt (Tool, Input, Output)
        ReceiptChain-->>PostToolUseHook: Receipt Added
        PostToolUseHook-->>ClaudeCode: Hook Completed
        ClaudeCode-->>Agent: Tool Call Succeeded (Output)
    end
```
**Sources**: [plugins/protect-mcp/hooks/hooks.json:1-27](), [plugins/review-agent-governance/hooks/hooks.json:1-26](), [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:60-62](), [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:34-54]()