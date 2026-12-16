<!-- source: DeepWiki mcp.deepwiki.com · repo lss233/kirara-ai · extra page Dispatch Rules · fetched 2026-11-19 -->

# Dispatch Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/logger.py](kirara_ai/logger.py)
- [kirara_ai/workflow/core/dispatch/__init__.py](kirara_ai/workflow/core/dispatch/__init__.py)
- [kirara_ai/workflow/core/dispatch/dispatcher.py](kirara_ai/workflow/core/dispatch/dispatcher.py)
- [kirara_ai/workflow/core/dispatch/exceptions.py](kirara_ai/workflow/core/dispatch/exceptions.py)
- [kirara_ai/workflow/core/dispatch/models/dispatch_rules.py](kirara_ai/workflow/core/dispatch/models/dispatch_rules.py)
- [kirara_ai/workflow/core/dispatch/registry.py](kirara_ai/workflow/core/dispatch/registry.py)
- [kirara_ai/workflow/core/dispatch/rules/base.py](kirara_ai/workflow/core/dispatch/rules/base.py)
- [kirara_ai/workflow/core/dispatch/rules/sender_rules.py](kirara_ai/workflow/core/dispatch/rules/sender_rules.py)
- [kirara_ai/workflow/core/dispatch/rules/system_rules.py](kirara_ai/workflow/core/dispatch/rules/system_rules.py)
- [kirara_ai/workflow/core/execution/executor.py](kirara_ai/workflow/core/execution/executor.py)

</details>



This page documents the dispatching subsystem in `kirara-ai`, which is responsible for routing incoming instant messaging (IM) messages from various platforms to the appropriate automation workflows.

---

## 1. Purpose and Scope
The dispatch system acts as the bridge between the IM adapter layer (`kirara_ai.im`) and the workflow execution engine (`kirara_ai.workflow`). When a message arrives from Telegram, WeChat, QQ, or another supported IM source, the dispatcher evaluates registered rules against the message context, metadata, and system states. Once a matching rule is found, the associated workflow is instantiated and executed via the `WorkflowExecutor`.

Sources:
- `kirara_ai/workflow/core/dispatch/dispatcher.py:16-62` [kirara_ai/workflow/core/dispatch/dispatcher.py]()

---

## 2. Architecture and Data Flow
The message dispatch workflow involves the `WorkflowDispatcher`, `DispatchRuleRegistry`, `CombinedDispatchRule`, and a scoped IoC container. 

### Data Flow Diagram

```mermaid
graph TD
    A["IMAdapter"] -->|IMMessage| B["WorkflowDispatcher.dispatch"]
    B -->|Creates| C["ScopedContainer"]
    C -->|Queries active rules| D["DispatchRuleRegistry"]
    D -->|Returns sorted active rules| E["CombinedDispatchRule.match"]
    E -->|Evaluates conditions| F{"Match Successful?"}
    F -->|Yes| G["CombinedDispatchRule.get_workflow"]
    G -->|Returns Workflow| H["WorkflowExecutor.run"]
    F -->|No| I["Next Rule"]
```
Sources:
- `kirara_ai/workflow/core/dispatch/dispatcher.py:32-62` [kirara_ai/workflow/core/dispatch/dispatcher.py]()
- `kirara_ai/workflow/core/dispatch/models/dispatch_rules.py:34-86` [kirara_ai/workflow/core/dispatch/models/dispatch_rules.py]()

---

## 3. Core Components

### 3.1 WorkflowDispatcher
`WorkflowDispatcher` is defined in `kirara_ai/workflow/core/dispatch/dispatcher.py`. It is responsible for orchestrating the matching process and handling execution scoping.

- **`__init__(self, container: DependencyContainer)`**: Resolves `WorkflowRegistry` and `DispatchRuleRegistry` from the dependency container `kirara_ai/workflow/core/dispatch/dispatcher.py:19-26` [kirara_ai/workflow/core/dispatch/dispatcher.py]().
- **`dispatch(self, source: IMAdapter, message: IMMessage)`**: Creates a scoped container, injects the `IMAdapter` and `IMMessage`, fetches active rules sorted by priority, evaluates matches, and triggers workflow execution upon success `kirara_ai/workflow/core/dispatch/dispatcher.py:32-62` [kirara_ai/workflow/core/dispatch/dispatcher.py]().

Sources:
- `kirara_ai/workflow/core/dispatch/dispatcher.py:16-62` [kirara_ai/workflow/core/dispatch/dispatcher.py]()

### 3.2 DispatchRuleRegistry
`DispatchRuleRegistry` manages the storage, file persistence, and lifecycle states of dispatch rules.

- **Storage Path**: Rules are stored under `data/dispatch_rules` as YAML files (`kirara_ai/workflow/core/dispatch/registry.py:25`) [kirara_ai/workflow/core/dispatch/registry.py]().
- **Active Rules Selection**: `get_active_rules()` filters enabled rules and sorts them descending by their `priority` integer property (`kirara_ai/workflow/core/dispatch/registry.py:42-46`) [kirara_ai/workflow/core/dispatch/registry.py]().
- **Backward Compatibility**: Supports automatic conversion of legacy flat rule definitions into the modern `CombinedDispatchRule` structure via `_convert_old_rule()` (`kirara_ai/workflow/core/dispatch/registry.py:89-115`) [kirara_ai/workflow/core/dispatch/registry.py]().

Sources:
- `kirara_ai/workflow/core/dispatch/registry.py:17-184` [kirara_ai/workflow/core/dispatch/registry.py]()

---

## 4. Rule Models and Structure

Rules are structured hierarchically using Pydantic models in `kirara_ai.workflow.core.dispatch.models.dispatch_rules`:

- **`SimpleDispatchRule`**: Represents an individual atomic condition type and its config mapping (`kirara_ai/workflow/core/dispatch/models/dispatch_rules.py:13-17`) [kirara_ai/workflow/core/dispatch/models/dispatch_rules.py]().
- **`RuleGroup`**: Contains a list of `SimpleDispatchRule` objects combined with a logical operator (`"and"` or `"or"`, defaulting to `"or"`) (`kirara_ai/workflow/core/dispatch/models/dispatch_rules.py:18-22`) [kirara_ai/workflow/core/dispatch/models/dispatch_rules.py]().
- **`CombinedDispatchRule`**: The top-level entity containing rule metadata (`rule_id`, `name`, `priority`, `enabled`) and a collection of `rule_groups` connected by an implicit `AND` relation (`kirara_ai/workflow/core/dispatch/models/dispatch_rules.py:23-86`) [kirara_ai/workflow/core/dispatch/models/dispatch_rules.py]().

### Rule Evaluation Logic

```mermaid
graph TD
    A["CombinedDispatchRule.match"] -->|Check enabled| B{"Is Enabled?"}
    B -->|No| C["Return False"]
    B -->|Yes| D["Iterate rule_groups (AND)"]
    D -->|For each group| E["Evaluate group.rules"]
    E -->|Apply operator: AND / OR| F{"Group Matched?"}
    F -->|No| G["Return False"]
    F -->|Yes| H["Next Group"]
    H -->|All groups pass| I["Return True"]
```
Sources:
- `kirara_ai/workflow/core/dispatch/models/dispatch_rules.py:23-86` [kirara_ai/workflow/core/dispatch/models/dispatch_rules.py]()

---

## 5. Built-in Rule Types

All rule types inherit from the abstract base class `DispatchRule` (`kirara_ai.workflow.core.dispatch.rules.base.DispatchRule`) and are registered via `DispatchRule.register_rule_type()` (`kirara_ai/workflow/core/dispatch/registry.py:175-184`) [kirara_ai/workflow/core/dispatch/registry.py]().

| Category | Rule Class Name | Type Identifier (`type_name`) | Description | Source File |
| :--- | :--- | :--- | :--- | :--- |
| **Message** | `RegexMatchRule` | `regex` | Matches message text against a regular expression pattern. | `kirara_ai/workflow/core/dispatch/rules/message_rules.py` |
| **Message** | `PrefixMatchRule` | `prefix` | Checks if the message content starts with a specified prefix. | `kirara_ai/workflow/core/dispatch/rules/message_rules.py` |
| **Message** | `KeywordMatchRule` | `keyword` | Determines if specific keywords appear within the message text. | `kirara_ai/workflow/core/dispatch/rules/message_rules.py` |
| **Message** | `BotMentionMatchRule` | `mention` | Verifies whether the bot identifier was mentioned in the message. | `kirara_ai/workflow/core/dispatch/rules/message_rules.py` |
| **Sender** | `ChatSenderMatchRule` | `sender` | Filters messages by specific user ID or group chat ID. | `kirara_ai/workflow/core/dispatch/rules/sender_rules.py` |
| **Sender** | `ChatSenderMismatchRule`| `sender_mismatch` | Ensures the message sender is *not* a specific user or group. | `kirara_ai/workflow/core/dispatch/rules/sender_rules.py` |
| **Sender** | `ChatTypeMatchRule` | `chat_type` | Matches the interaction scope (e.g., `"私聊"` / private or `"群聊"` / group). | `kirara_ai/workflow/core/dispatch/rules/sender_rules.py` |
| **System** | `RandomChanceMatchRule` | `random` | Evaluates a random probability percentage (`0` to `100`). | `kirara_ai/workflow/core/dispatch/rules/system_rules.py` |
| **System** | `IMInstanceMatchRule` | `im_instance` | Restricts triggering to messages originating from a named IM adapter instance. | `kirara_ai/workflow/core/dispatch/rules/system_rules.py` |
| **System** | `FallbackMatchRule` | `fallback` | Always matches (`priority = 0`), acting as a default catch-all rule. | `kirara_ai/workflow/core/dispatch/rules/system_rules.py` |

Sources:
- `kirara_ai/workflow/core/dispatch/rules/base.py:15-68` [kirara_ai/workflow/core/dispatch/rules/base.py]()
- `kirara_ai/workflow/core/dispatch/rules/sender_rules.py:20-127` [kirara_ai/workflow/core/dispatch/rules/sender_rules.py]()
- `kirara_ai/workflow/core/dispatch/rules/system_rules.py:20-90` [kirara_ai/workflow/core/dispatch/rules/system_rules.py]()
- `kirara_ai/workflow/core/dispatch/registry.py:175-184` [kirara_ai/workflow/core/dispatch/registry.py]()

---

## 6. Exceptions

When a dispatch rule matches but the targeted workflow cannot be resolved, a `WorkflowNotFoundException` is raised (`kirara_ai/workflow/core/dispatch/exceptions.py:1-6`) [kirara_ai/workflow/core/dispatch/exceptions.py](). Timeout errors during execution are caught and wrapped by `WorkflowExecutionTimeoutException` from the workflow execution layer (`kirara_ai/workflow/core/dispatch/dispatcher.py:55-57`) [kirara_ai/workflow/core/dispatch/dispatcher.py]().

Sources:
- `kirara_ai/workflow/core/dispatch/exceptions.py:1-6` [kirara_ai/workflow/core/dispatch/exceptions.py]()
- `kirara_ai/workflow/core/dispatch/dispatcher.py:55-57` [kirara_ai/workflow/core/dispatch/dispatcher.py]()

---

