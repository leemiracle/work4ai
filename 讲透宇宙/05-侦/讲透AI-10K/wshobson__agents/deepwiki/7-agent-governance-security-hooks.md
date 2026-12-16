<!-- source: DeepWiki mcp.deepwiki.com · repo wshobson/agents · page 7 Agent Governance & Security Hooks · fetched 2026-11-19 -->

# Agent Governance & Security Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/block-no-verify/.claude-plugin/plugin.json](plugins/block-no-verify/.claude-plugin/plugin.json)
- [plugins/block-no-verify/commands/block-no-verify.md](plugins/block-no-verify/commands/block-no-verify.md)
- [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md](plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md)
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
- [plugins/signed-audit-trails/.claude-plugin/plugin.json](plugins/signed-audit-trails/.claude-plugin/plugin.json)
- [plugins/signed-audit-trails/README.md](plugins/signed-audit-trails/README.md)
- [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md](plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md)

</details>



This page provides a comprehensive guide to the agent governance and security hook plugins within the codebase. These plugins are designed to enforce policies, generate cryptographic audit trails, and gate AI agent actions, ensuring secure and compliant operation. This document offers a high-level overview of each governance plugin, with links to dedicated child pages for in-depth technical details.

The system leverages `PreToolUse` and `PostToolUse` hooks [plugins/review-agent-governance/hooks/hooks.json:3-24]() to intercept and act upon agent tool calls. `PreToolUse` hooks evaluate policies before an action is executed, potentially blocking it, while `PostToolUse` hooks record and sign the outcome of an action, creating an immutable audit trail.

## Protect-MCP: Cedar Policy Enforcement

The `protect-mcp` plugin is a foundational component for enforcing granular policies on AI agent actions. It utilizes AWS's Cedar policy language to define rules that govern which tools an agent can use and under what conditions. This allows for declarative and auditable control over agent behavior. For example, a policy can forbid an agent from executing destructive commands like `rm -rf` [plugins/protect-mcp/test/run-tests.sh:77-85]().

Beyond policy enforcement, `protect-mcp` also generates Ed25519-signed receipts for every tool call. These receipts form a hash-chained audit trail, providing cryptographic proof of agent actions and policy decisions. This ensures that all agent activities are transparent and verifiable, even offline.

For details on Cedar policy authoring, `PreToolUse`/`PostToolUse` hook configuration, Ed25519 signed receipts, hash-chained audit trails, offline verification, and the `policy-enforcer`/`receipt-verifier` agents, see [Protect-MCP: Cedar Policy Enforcement](#7.1).

Sources:
- [plugins/protect-mcp/hooks/hooks.json:1-26]()
- [plugins/protect-mcp/test/run-tests.sh:77-85]()

## Review Agent Governance

The `review-agent-governance` plugin specifically addresses the critical need for human oversight on AI agent actions that interact with review surfaces, such as pull request comments, approvals, merges, or modifications to CI configurations [plugins/review-agent-governance/README.md:1-21](). This plugin prevents AI agents from making unauthorized or erroneous changes that could impact codebase integrity or team collaboration.

It operates by enforcing a Cedar policy that, by default, forbids review-surface actions unless a human explicitly opens an "approval window" [plugins/review-agent-governance/README.md:29-32](). This approval mechanism can be triggered by creating a flag file (`.review-approved`) or using the `/approve-review` slash command [plugins/review-agent-governance/commands/approve-review.md:1-17](). Every attempt, whether approved or denied, results in an Ed25519-signed receipt, ensuring a cryptographically auditable trail of all review-related actions. The `/list-pending` command allows users to view recent denied actions, providing visibility into what the agent attempted to do that was blocked [plugins/review-agent-governance/commands/list-pending.md:1-12]().

For a comprehensive guide to the `review-agent-governance` plugin, including protecting PR review surfaces, the approval window mechanism, Cedar `forbid-unless-permit` policy structure, receipt chain auditing, and the `/approve-review` and `/list-pending` commands, see [Review Agent Governance](#7.2).

Sources:
- [plugins/review-agent-governance/README.md:1-21]()
- [plugins/review-agent-governance/README.md:29-32]()
- [plugins/review-agent-governance/commands/approve-review.md:1-17]()
- [plugins/review-agent-governance/commands/list-pending.md:1-12]()
- [plugins/review-agent-governance/hooks/hooks.json:3-24]()
- [plugins/review-agent-governance/policies/review-agent-governance.cedar:1-104]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:1-189]()

### Agent Governance Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[User Prompt] --> B{Agent Decides Action};
        B --> C{Action: "gh pr review..."};
        C --> D{Action: "git commit --no-verify..."};
    end

    subgraph "Code Entity Space"
        B -- Calls --> E(Tool Call);
        E -- Intercepted by --> F(PreToolUse Hook);
        F -- Policy Evaluation --> G{Cedar Policy Engine};
        G -- Decision --> H{Allow or Deny?};
        H -- Deny --> I(Block Tool Call);
        H -- Allow --> J(Execute Tool);
        J --> K(PostToolUse Hook);
        K -- Signs --> L(Ed25519 Receipt);
        L --> M(Receipt Chain);
        I --> K;
    end

    C --> E;
    D --> E;

    subgraph "Review Agent Governance Specifics"
        G -- Policy: review-agent-governance.cedar --> G_CEDAR[plugins/review-agent-governance/policies/review-agent-governance.cedar];
        F -- Checks for --> FLAG_FILE[.review-approved file];
        FLAG_FILE -- If present --> H_ALLOW[Allow (bypass policy)];
        H_ALLOW --> J;
        G_CEDAR -- Forbids --> GH_PR_REVIEW["gh pr review", "gh pr comment", "git push to main"];
        GH_PR_REVIEW --> I;
        K -- Generates --> RECEIPT_JSON[review-receipts/*.json];
        RECEIPT_JSON -- Verified by --> VERIFY_CMD["npx @veritasacta/verify"];
        VERIFY_CMD --> AUDIT[Auditable Trail];
        B -- User Command --> APPROVE_CMD[/approve-review];
        APPROVE_CMD -- Creates --> FLAG_FILE;
        B -- User Command --> LIST_PENDING_CMD[/list-pending];
        LIST_PENDING_CMD -- Reads --> RECEIPT_JSON;
        LIST_PENDING_CMD -- Shows --> DENIED_ACTIONS[Denied Actions];
    end

    style G_CEDAR fill:#f9f,stroke:#333,stroke-width:2px
    style FLAG_FILE fill:#f9f,stroke:#333,stroke-width:2px
    style RECEIPT_JSON fill:#f9f,stroke:#333,stroke-width:2px
    style VERIFY_CMD fill:#f9f,stroke:#333,stroke-width:2px
    style APPROVE_CMD fill:#f9f,stroke:#333,stroke-width:2px
    style LIST_PENDING_CMD fill:#f9f,stroke:#333,stroke-width:2px

```
Sources:
- [plugins/review-agent-governance/hooks/hooks.json:3-24]()
- [plugins/review-agent-governance/policies/review-agent-governance.cedar:1-104]()
- [plugins/review-agent-governance/commands/approve-review.md:1-17]()
- [plugins/review-agent-governance/commands/list-pending.md:1-12]()
- [plugins/review-agent-governance/README.md:29-32]()

## Block-No-Verify & Signed Audit Trails

The `block-no-verify` plugin is a specialized `PreToolUse` hook designed to prevent AI agents from bypassing critical development safeguards. It specifically targets `git` commands that include flags like `--no-verify` or `--no-gpg-sign`, which can circumvent pre-commit hooks, GPG signing policies, and other quality gates [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:6-9](). By blocking these flags, the plugin ensures that all code committed by agents adheres to established project standards for linting, formatting, testing, and security.

The concept of "Signed Audit Trails" is a broader teaching skill that explains the cryptographic model underpinning these governance plugins. It details how JSON Canonicalization Scheme (JCS) is used to create a deterministic representation of data, which is then signed using Ed25519 digital signatures. These signatures, combined with hash-chaining, create an immutable and verifiable record of all agent actions, crucial for compliance and security auditing.

For details on the `block-no-verify` plugin (PreToolUse hook blocking `--no-verify` and `--no-gpg-sign` git flags) and the `signed-audit-trails` teaching skill (cryptographic model walkthrough, JCS canonicalization, Ed25519 signatures, hash chains, CI/CD integration), see [Block-No-Verify & Signed Audit Trails](#7.3).

Sources:
- [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:6-9]()
- [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:42-50]()
- [plugins/block-no-verify/commands/block-no-verify.md:1-19]()

### Hook Configuration Diagram
```mermaid
graph TD
    subgraph "Agent Execution Flow"
        A[Agent Decides Tool Call] --> B(Tool Call Request);
        B -- Intercepted by --> C(PreToolUse Hooks);
        C -- If all pass --> D(Execute Tool);
        C -- If any fail (exit 2) --> E(Block Tool Call);
        D --> F(PostToolUse Hooks);
        E --> F;
        F --> G(Tool Call Result);
    end

    subgraph "PreToolUse Hook Details"
        C --> C1(protect-mcp evaluate);
        C1 -- Policy: protect.cedar --> C1_POLICY[plugins/protect-mcp/hooks/hooks.json:9];
        C --> C2(review-agent-governance evaluate);
        C2 -- Policy: review-governance.cedar --> C2_POLICY[plugins/review-agent-governance/hooks/hooks.json:9];
        C2 -- Checks for --> C2_FLAG[./.review-approved file];
        C2_FLAG -- If present --> C2_BYPASS[Bypass Policy Evaluation];
        C --> C3(block-no-verify hook);
        C3 -- Regex check --> C3_REGEX[plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:49];
        C3_REGEX -- Blocks --> C3_FLAGS["--no-verify", "--no-gpg-sign"];
    end

    subgraph "PostToolUse Hook Details"
        F --> F1(protect-mcp sign);
        F1 -- Generates --> F1_RECEIPT[plugins/protect-mcp/hooks/hooks.json:20];
        F --> F2(review-agent-governance sign);
        F2 -- Generates --> F2_RECEIPT[plugins/review-agent-governance/hooks/hooks.json:20];
    end

    style C1_POLICY fill:#f9f,stroke:#333,stroke-width:2px
    style C2_POLICY fill:#f9f,stroke:#333,stroke-width:2px
    style C2_FLAG fill:#f9f,stroke:#333,stroke-width:2px
    style C3_REGEX fill:#f9f,stroke:#333,stroke-width:2px
    style C3_FLAGS fill:#f9f,stroke:#333,stroke-width:2px
    style F1_RECEIPT fill:#f9f,stroke:#333,stroke-width:2px
    style F2_RECEIPT fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [plugins/protect-mcp/hooks/hooks.json:1-26]()
- [plugins/review-agent-governance/hooks/hooks.json:1-26]()
- [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:42-50]()

---

