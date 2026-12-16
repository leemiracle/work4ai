<!-- source: DeepWiki mcp.deepwiki.com · repo HKUDS/AutoSwarm · page 4 Coordination: Messaging, Approvals, Interactions · fetched 2026-11-19 -->

# Coordination: Messaging, Approvals, Interactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [src/autoswarm/assets/references/communication.md](src/autoswarm/assets/references/communication.md)
- [tests/test_approvals.py](tests/test_approvals.py)

</details>



## Purpose and Scope
This section provides a high-level overview of the host-child coordination surfaces in AutoSwarm. AutoSwarm manages communication, security permissions, and native interactive prompts across diverse AI coding agent processes without requiring a background daemon. 

For deep technical dives, implementation details, and edge cases, refer to the child pages:
- [Messaging and Delivery](#4.1)
- [Approvals and Permissions](#4.2)
- [Native Interactions and Elicitation](#4.3)

---

## 4.1 Messaging and Delivery

AutoSwarm enables bidirectional communication between parent hosts, child agents, and registered peers. Communication rules, contacts, and communication constraints are initialized during task delegation [src/autoswarm/assets/references/communication.md:3-10](). 

Messages support ordinary queueing or urgent interruption (`--interrupt`) via `src/autoswarm/messages.py` and `src/autoswarm/hosts.py`. Ordinary messages wait for native turn boundaries, whereas urgent messages interrupt the execution stream, await cancellation, and continue the conversation context [src/autoswarm/assets/references/communication.md:24-24](). Delivery tracking is maintained via file-backed receipts (`delivery.json`), recording states such as `queued`, `submitted`, `delivered`, and `needs_attention` [src/autoswarm/assets/references/communication.md:30-30]().

For detailed mechanics on peer messaging, thread continuation, delivery receipts, and turn steering, see [Messaging and Delivery](#4.1).

Sources: `src/autoswarm/assets/references/communication.md:1-33`

---

## 4.2 Approvals and Permissions

Agent tool executions that touch sensitive operations trigger interception rules managed by `src/autoswarm/approvals.py` and `src/autoswarm/permissions.py`. When a provider requests tool execution (e.g., executing shell commands or modifying files), AutoSwarm pauses the execution, generates an approval request, and evaluates the `delegate_to_parent` policy [tests/test_approvals.py:51-57]().

Users or parent hosts can inspect pending requests via `approvals.pending()` [tests/test_approvals.py:71-71] and resolve them using `approvals.decide()` (`allow` or `deny`) [tests/test_approvals.py:64-64, 88-88]. Resolutions are persisted in state records (`resolution.json`), and hook-based integrations (such as those for Claude Code) intercept native tool calls seamlessly.

For detailed configurations, permission levels, and cancellation semantics, see [Approvals and Permissions](#4.2).

Sources: `tests/test_approvals.py:1-133`

---

## 4.3 Native Interactions and Elicitation

Beyond binary tool approvals, agents frequently require structured human input, such as clarifying questions, multi-option plan confirmations, or filled forms. `src/autoswarm/interactions.py` normalizes these provider-specific elicitation requests into a unified schema.

The interaction flow validates schema compliance, blocks until an `answer` is supplied, and propagates provider-specific error codes or request shapes back to the coordination runner.

For full schema definitions and the `answer` flow mechanics, see [Native Interactions and Elicitation](#4.3).

Sources: `tests/test_approvals.py:1-133`, `src/autoswarm/assets/references/communication.md:1-33`

---

## Coordination Architecture Overview

The following diagram bridges the natural language coordination concepts to their concrete Python code entities and modules within the AutoSwarm core:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Msg["DirectedPeerMessaging"]
        NL_App["ToolApprovalRequest"]
        NL_Int["InteractiveElicitation"]
    end

    subgraph "CodeEntitySpace"
        CE_Host["autoswarm.hosts"]
        CE_Msg["autoswarm.messages"]
        CE_App["autoswarm.approvals"]
        CE_Perm["autoswarm.permissions"]
        CE_Int["autoswarm.interactions"]
        CE_Eng["autoswarm.engine"]
    end

    NL_Msg --> CE_Msg
    NL_Msg --> CE_Host
    NL_App --> CE_App
    NL_App --> CE_Perm
    NL_Int --> CE_Int
    
    CE_Msg --> CE_Eng
    CE_App --> CE_Eng
    CE_Int --> CE_Eng
```
Title: "Coordination Modules and Entity Mapping"

Sources: `tests/test_approvals.py:14-17`, `src/autoswarm/assets/references/communication.md:1-20`

---

