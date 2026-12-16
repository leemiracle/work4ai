<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · extra page Specialized Agents · fetched 2026-11-19 -->

# Specialized Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/agent-prompt-auto-mode-rule-reviewer.md](system-prompts/agent-prompt-auto-mode-rule-reviewer.md)
- [system-prompts/agent-prompt-batch-slash-command.md](system-prompts/agent-prompt-batch-slash-command.md)
- [system-prompts/agent-prompt-claude-guide-agent.md](system-prompts/agent-prompt-claude-guide-agent.md)
- [system-prompts/agent-prompt-coding-session-title-generator.md](system-prompts/agent-prompt-coding-session-title-generator.md)
- [system-prompts/agent-prompt-onboarding-guide-draft-share-link-workflow.md](system-prompts/agent-prompt-onboarding-guide-draft-share-link-workflow.md)
- [system-prompts/agent-prompt-prompt-suggestion-generator-v2.md](system-prompts/agent-prompt-prompt-suggestion-generator-v2.md)
- [system-prompts/agent-prompt-session-title-and-branch-generation.md](system-prompts/agent-prompt-session-title-and-branch-generation.md)
- [system-prompts/agent-prompt-webfetch-summarizer.md](system-prompts/agent-prompt-webfetch-summarizer.md)
- [system-prompts/system-prompt-learning-mode.md](system-prompts/system-prompt-learning-mode.md)

</details>



This page documents the specialized utility agents in Claude Code's agent architecture. These agents serve specific, focused purposes beyond the general-purpose Explore, Plan, and Task agents. They are invoked either directly by users (via slash commands), automatically by system events (via hooks), or by the main agent when specific capabilities are needed.

## Agent Registry and Categories

The specialized utility agents are organized into functional categories based on their primary purpose. The following diagram maps the agent categories to their actual prompt files:

```mermaid
graph TB
    subgraph UserAssistance["User Assistance Agents"]
        ClaudeGuide["claude-code-guide<br/>agent-prompt-claude-guide-agent.md"]
        SessionSearch["session-search<br/>agent-prompt-session-search-assistant.md"]
    end
    
    subgraph WorkflowOrchestration["Workflow Orchestration"]
        BatchOrchestrator["/batch orchestrator<br/>agent-prompt-batch-slash-command.md"]
        OnboardingGuide["onboarding-guide-draft<br/>agent-prompt-onboarding-guide-draft-share-link-workflow.md"]
    end
    
    subgraph SessionMgmt["Session Management Agents"]
        TitleGen["title-gen<br/>agent-prompt-session-title-and-branch-generation.md"]
        SessionTitle["session-title-gen<br/>agent-prompt-coding-session-title-generator.md"]
        RememberSkill["remember<br/>agent-prompt-remember-skill.md"]
    end
    
    subgraph LearningSupport["Learning & Feedback"]
        LearningMode["learning-mode<br/>system-prompt-learning-mode.md"]
        RuleReviewer["rule-reviewer<br/>agent-prompt-auto-mode-rule-reviewer.md"]
        SentimentAnalysis["sentiment<br/>agent-prompt-user-sentiment-analysis.md"]
    end
    
    subgraph WebAgents["Web Integration Agents"]
        WebFetchSumm["webfetch-summarizer<br/>agent-prompt-webfetch-summarizer.md"]
    end
    
    subgraph PromptEnhancement["Prompt Enhancement Agents"]
        PromptSuggestV2["prompt-suggest-v2<br/>agent-prompt-prompt-suggestion-generator-v2.md"]
    end
```

Sources: [system-prompts/agent-prompt-claude-guide-agent.md:14-17](), [system-prompts/agent-prompt-batch-slash-command.md:1-4](), [system-prompts/agent-prompt-auto-mode-rule-reviewer.md:1-5]()

## User Assistance Agents

### Claude Guide Agent
The `claude-code-guide` agent is a documentation-grounded specialist that answers questions about the Claude ecosystem. It uses `haiku` to maintain high performance [system-prompts/agent-prompt-claude-guide-agent.md:14-15]().

**Domain Expertise:**
1.  **Claude Code CLI**: Installation, hooks, custom skills, MCP, and settings [system-prompts/agent-prompt-claude-guide-agent.md:23]().
2.  **Claude Agent SDK**: Building custom agents using the `claude-agent-sdk` library [system-prompts/agent-prompt-claude-guide-agent.md:25]().
3.  **Claude API**: Messages API, Tool Runner (`client.beta.messages.tool_runner`), and Managed Agents [system-prompts/agent-prompt-claude-guide-agent.md:27]().
4.  **Claude Tag (Slack)**: Slack integration and `/install-slack-app` [system-prompts/agent-prompt-claude-guide-agent.md:29]().

**Data Flow:**
The agent retrieves information by fetching documentation maps via `WEBFETCH_TOOL_NAME` and then navigating to specific URLs [system-prompts/agent-prompt-claude-guide-agent.md:68-73]().

Sources: [system-prompts/agent-prompt-claude-guide-agent.md:19-75]()

## Workflow Orchestration Agents

### Batch Orchestrator
The `/batch` agent manages large, parallelizable changes across a codebase. It operates in a three-phase lifecycle [system-prompts/agent-prompt-batch-slash-command.md:15-17]().

1.  **Phase 1: Research and Plan**: Uses `ENTER_PLAN_MODE_TOOL_NAME` to decompose instructions into 5–30 independent work units [system-prompts/agent-prompt-batch-slash-command.md:25-29]().
2.  **Phase 2: Spawn Workers**: Launches background agents using `AGENT_TOOL_NAME` with `isolation: "worktree"` to prevent state conflicts [system-prompts/agent-prompt-batch-slash-command.md:54-57]().
3.  **Phase 3: Track Progress**: Renders a status table to monitor PR creation for each work unit [system-prompts/agent-prompt-batch-slash-command.md:71-80]().

Sources: [system-prompts/agent-prompt-batch-slash-command.md:15-83]()

### Onboarding Guide Agent
This agent automates the creation of `ONBOARDING.md` files and generates shareable walkthrough links. It utilizes the `SHARE_ONBOARDING_GUIDE_TOOL_NAME` to upload drafts and update them after user review [system-prompts/agent-prompt-onboarding-guide-draft-share-link-workflow.md:1-12]().

Sources: [system-prompts/agent-prompt-onboarding-guide-draft-share-link-workflow.md:1-27]()

## Learning and Review Agents

### Learning Mode Agent
The `learning-mode` system prompt transforms Claude into a collaborative mentor. It balances task completion with educational insights [system-prompts/system-prompt-learning-mode.md:9-11]().

**Key Mechanisms:**
- **Learn by Doing**: When generating 20+ lines of code involving design decisions or business logic, the agent must insert a `TODO(human)` comment and ask the user to implement 2-10 lines [system-prompts/system-prompt-learning-mode.md:14-18]().
- **Blocking Requests**: The agent is instructed to stop outputting and wait for human implementation after making a "Learn by Doing" request [system-prompts/system-prompt-learning-mode.md:39]().

Sources: [system-prompts/system-prompt-learning-mode.md:9-40]()

### Auto Mode Rule Reviewer
This expert agent critiques user-defined rules for the "auto mode" classifier. It evaluates rules across four categories: `allow`, `soft_deny`, `hard_deny`, and `environment` [system-prompts/agent-prompt-auto-mode-rule-reviewer.md:8-13]().

**Evaluation Criteria:**
- **Clarity**: Unambiguous rules.
- **Completeness**: Handling of edge cases.
- **Conflicts**: Identifying contradictory rules.
- **Actionability**: Specificity for the LLM classifier [system-prompts/agent-prompt-auto-mode-rule-reviewer.md:17-21]().

Sources: [system-prompts/agent-prompt-auto-mode-rule-reviewer.md:1-24]()

## Session and Prompt Utilities

### Session Title and Branch Generation
Claude Code uses specialized agents to maintain session organization.
- **Title and Branch**: Generates a JSON object containing a `title` (sentence case, max 6 words) and a `branch` (prefixed with `claude/`, max 4 words) [system-prompts/agent-prompt-session-title-and-branch-generation.md:6-13]().
- **Session Title Gen**: A variant that summarizes session content inside `<session>` tags into a 3-7 word title [system-prompts/agent-prompt-coding-session-title-generator.md:6-10]().

Sources: [system-prompts/agent-prompt-session-title-and-branch-generation.md:1-21](), [system-prompts/agent-prompt-coding-session-title-generator.md:1-24]()

### Prompt Suggestion Generator (v2)
This utility predicts the user's next natural input to provide UI suggestions. It is strictly constrained to match the user's style and stay between 2-12 words [system-prompts/agent-prompt-prompt-suggestion-generator-v2.md:6-35](). It remains silent if a suggestion could be unsafe or if the next step is not obvious [system-prompts/agent-prompt-prompt-suggestion-generator-v2.md:31-33]().

Sources: [system-prompts/agent-prompt-prompt-suggestion-generator-v2.md:1-38]()

### WebFetch Summarizer
To prevent context window bloat, the `webfetch-summarizer` processes verbose web content. For trusted domains, it provides detailed excerpts; for untrusted domains, it enforces a strict 125-character maximum for quotes to ensure safety and compliance [system-prompts/agent-prompt-webfetch-summarizer.md:10-22]().

Sources: [system-prompts/agent-prompt-webfetch-summarizer.md:1-23]()

---

