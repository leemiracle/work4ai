<!-- source: DeepWiki mcp.deepwiki.com · repo we-promise/sure · page 7 Automation & Intelligence · fetched 2026-11-12 -->

# Automation & Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/chats_controller.rb](app/controllers/chats_controller.rb)
- [app/controllers/concerns/oauth_base.rb](app/controllers/concerns/oauth_base.rb)
- [app/controllers/mcp_controller.rb](app/controllers/mcp_controller.rb)
- [app/controllers/oauth/authorizations_controller.rb](app/controllers/oauth/authorizations_controller.rb)
- [app/controllers/oauth_metadata_controller.rb](app/controllers/oauth_metadata_controller.rb)
- [app/controllers/oauth_registration_controller.rb](app/controllers/oauth_registration_controller.rb)
- [app/controllers/settings/mcp_controller.rb](app/controllers/settings/mcp_controller.rb)
- [app/javascript/controllers/clipboard_controller.js](app/javascript/controllers/clipboard_controller.js)
- [app/jobs/assistant_response_job.rb](app/jobs/assistant_response_job.rb)
- [app/jobs/enhance_provider_merchants_job.rb](app/jobs/enhance_provider_merchants_job.rb)
- [app/models/assistant.rb](app/models/assistant.rb)
- [app/models/assistant/base.rb](app/models/assistant/base.rb)
- [app/models/assistant/builtin.rb](app/models/assistant/builtin.rb)
- [app/models/assistant/configurable.rb](app/models/assistant/configurable.rb)
- [app/models/assistant/external.rb](app/models/assistant/external.rb)
- [app/models/assistant/function/get_budget.rb](app/models/assistant/function/get_budget.rb)
- [app/models/assistant/function/month_resolvable.rb](app/models/assistant/function/month_resolvable.rb)
- [app/models/assistant/function/update_budget.rb](app/models/assistant/function/update_budget.rb)
- [app/models/assistant/function/update_transaction.rb](app/models/assistant/function/update_transaction.rb)
- [app/models/assistant/responder.rb](app/models/assistant/responder.rb)
- [app/models/message.rb](app/models/message.rb)
- [app/models/provider/llm_concept.rb](app/models/provider/llm_concept.rb)
- [app/models/provider/openai.rb](app/models/provider/openai.rb)
- [app/models/provider/openai/auto_categorizer.rb](app/models/provider/openai/auto_categorizer.rb)
- [app/models/provider/openai/auto_merchant_detector.rb](app/models/provider/openai/auto_merchant_detector.rb)
- [app/models/provider/openai/provider_merchant_enhancer.rb](app/models/provider/openai/provider_merchant_enhancer.rb)
- [app/models/user_message.rb](app/models/user_message.rb)
- [app/views/budgets/_budget_header.html.erb](app/views/budgets/_budget_header.html.erb)
- [app/views/budgets/_picker.html.erb](app/views/budgets/_picker.html.erb)
- [app/views/invite_codes/_invite_code.html.erb](app/views/invite_codes/_invite_code.html.erb)
- [app/views/invite_codes/index.html.erb](app/views/invite_codes/index.html.erb)
- [app/views/reports/_period_picker.html.erb](app/views/reports/_period_picker.html.erb)
- [app/views/settings/hostings/_assistant_settings.html.erb](app/views/settings/hostings/_assistant_settings.html.erb)
- [app/views/settings/mcp/show.html.erb](app/views/settings/mcp/show.html.erb)
- [config/locales/defaults/en.yml](config/locales/defaults/en.yml)
- [config/locales/views/invite_codes/en.yml](config/locales/views/invite_codes/en.yml)
- [db/migrate/20260218120001_add_assistant_type_to_families.rb](db/migrate/20260218120001_add_assistant_type_to_families.rb)
- [test/controllers/mcp_controller_test.rb](test/controllers/mcp_controller_test.rb)
- [test/controllers/oauth_registration_controller_test.rb](test/controllers/oauth_registration_controller_test.rb)
- [test/models/assistant/function/get_budget_test.rb](test/models/assistant/function/get_budget_test.rb)
- [test/models/assistant/function/get_transactions_test.rb](test/models/assistant/function/get_transactions_test.rb)
- [test/models/assistant/function/update_budget_test.rb](test/models/assistant/function/update_budget_test.rb)
- [test/models/assistant/function/update_transaction_test.rb](test/models/assistant/function/update_transaction_test.rb)
- [test/models/assistant_test.rb](test/models/assistant_test.rb)
- [test/models/provider/openai_test.rb](test/models/provider/openai_test.rb)
- [test/models/provider/registry_test.rb](test/models/provider/registry_test.rb)
- [test/vcr_cassettes/openai/chat/basic_response.yml](test/vcr_cassettes/openai/chat/basic_response.yml)
- [test/vcr_cassettes/openai/chat/basic_streaming_response.yml](test/vcr_cassettes/openai/chat/basic_streaming_response.yml)
- [test/vcr_cassettes/openai/chat/function_calls.yml](test/vcr_cassettes/openai/chat/function_calls.yml)
- [test/vcr_cassettes/openai/chat/streaming_function_calls.yml](test/vcr_cassettes/openai/chat/streaming_function_calls.yml)

</details>



This page documents the automation and intelligence features that reduce manual data entry and improve financial insights. These features include rule-based automation for transaction categorization, AI-powered classification, a natural language chat interface supporting multiple backends, and external agents via the Model Context Protocol (MCP).

For details on specific rule configurations and auto-categorization behavior, see [Rules & Auto-Categorization](#7.1). For AI chat assistant capabilities, Langfuse observability, and the wealth agent harness, see [AI Chat Assistant](#7.2). For vector store and document processing, see [Vector Store & Document Intelligence](#7.3). For the proactive insight generation system, see [Financial Insights](#5.9).

## Overview

The application provides two layers of automation:

1.  **Rule-based automation**: Deterministic pattern matching for transaction categorization, merchant detection, and data modification based on user-defined rules [app/models/rule.rb:1-10]().
2.  **AI-powered features**: Machine learning classification via LLMs (OpenAI/Anthropic), a natural language chat interface, and document intelligence for processing bank statements.

Both systems utilize the `Enrichable` concern to manage data updates, ensuring that user-modified attributes are "locked" and never overwritten by automated processes [app/models/concerns/enrichable.rb:1-12]().

## Automation Architecture

The automation system processes transactions through a pipeline that applies rules and optionally invokes AI-based classification. Rules are evaluated against a `matching_resources_scope` defined in the `Rule` model [app/models/rule.rb:131-145](). AI tasks like categorization and merchant detection are routed through the `Provider::Registry` [app/models/provider/registry.rb:1-30]().

### High-Level Automation Flow

The following diagram illustrates how a transaction moves from creation to classification, highlighting the transition from the "Natural Language Space" (descriptions/AI logic) to "Code Entity Space" (Jobs/Models).

```mermaid
graph TB
    NEW_TXN["New Transaction<br/>(Entry Model)"]
    RULE_CHECK{"Rules<br/>Exist?"}
    APPLY_RULES["Rule#apply<br/>(app/models/rule.rb)"]
    AUTO_CAT_JOB["AutoCategorizeJob<br/>(Background Job)"]
    AUTO_CAT["Provider::Openai#auto_categorize<br/>(app/models/provider/openai.rb)"]
    MERCHANT_JOB["AutoDetectMerchantsJob<br/>(Background Job)"]
    MERCHANT_DETECT["Provider::Openai#auto_detect_merchants<br/>(app/models/provider/openai.rb)"]
    COMPLETE["Transaction<br/>Classified"]

    NEW_TXN --> RULE_CHECK
    RULE_CHECK -->|"Yes"| APPLY_RULES
    RULE_CHECK -->|"No"| AUTO_CAT_JOB
    APPLY_RULES --> MERCHANT_JOB
    AUTO_CAT_JOB --> AUTO_CAT
    AUTO_CAT --> MERCHANT_JOB
    MERCHANT_JOB --> MERCHANT_DETECT
    MERCHANT_DETECT --> COMPLETE
```

**Sources:** [app/models/rule.rb:78-103](), [app/models/rule.rb:131-145](), [app/models/provider/openai.rb:132-166]()

## Rule System

Rules allow users to automate actions (like setting categories or tags) based on conditions. Rules are managed via the `RulesController` [app/controllers/rules_controller.rb:1]() and utilize `Rule::ConditionFilter` and `Rule::ActionExecutor` registries to define behavior.

### Rule Components

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Rule** | `Rule` | Top-level container for logic and resource type [app/models/rule.rb:1](). |
| **Condition** | `Rule::Condition` | Criteria for matching (e.g., `transaction_name`) [app/models/rule/condition.rb:1](). |
| **Action** | `Rule::Action` | Operation to perform (e.g., `set_transaction_category`) [app/models/rule/action.rb:1](). |
| **Run** | `RuleRun` | Execution history tracking processed counts [app/controllers/rules_controller.rb:17-23](). |

The system supports compound logic (AND/OR) for complex filtering [app/models/rule.rb:162-172]() and provides cost estimations for AI-based rule actions before they are applied [app/controllers/rules_controller.rb:74-79]().

**Sources:** [app/models/rule.rb:1-170](), [app/controllers/rules_controller.rb:66-81]()

## AI Chat Assistant & MCP

The AI chat assistant provides conversational financial insights and can be extended to external agents via the Model Context Protocol (MCP).

### Assistant Implementation & MCP Integration

The system uses an assistant implementation determined by the `Assistant` module's registry [app/models/assistant.rb:4-7](). External agents (like Claude Desktop) can connect via the `McpController`, which implements the JSON-RPC 2.0 protocol [app/controllers/mcp_controller.rb:18-38](). Dynamic client registration for MCP is handled by `OauthRegistrationController` [app/controllers/oauth_registration_controller.rb:17-77]().

```mermaid
classDiagram
    class Assistant {
        <<module>>
        +for_chat(chat)
        +function_classes(user)
    }
    class Assistant_Function ["Assistant::Function"] {
        +GetTransactions
        +GetAccounts
        +ImportBankStatement
        +CreateGoal
    }
    class McpController {
        +handle()
        +handle_tools_list()
        +handle_tools_call()
    }
    class OauthRegistrationController {
        +create()
    }
    Assistant --> Assistant_Function : "defines tools for"
    McpController --> Assistant : "queries function_classes"
    McpController ..> Doorkeeper : "authenticates via OAuth"
    OauthRegistrationController ..> Doorkeeper : "registers dynamic clients"
```

**Sources:** [app/models/assistant.rb:1-77](), [app/controllers/oauth_registration_controller.rb:1-94](), [app/controllers/mcp_controller.rb:1-116]()

### Function Calling & Tools
The assistant executes specific tools to interact with the ledger. These tools are shared between the built-in chat and the `/mcp` endpoint [app/models/assistant.rb:38-42]().
*   **Standard Tools**: `GetTransactions`, `GetAccounts`, `GetBudget`, `ImportBankStatement`, `CreateGoal` [app/models/assistant.rb:43-63]().
*   **Preview Tools**: `UploadAccountStatement`, `RecordValuation`, `GetInsights` (gated by `preview_features_enabled?`) [app/models/assistant.rb:14-22]().
*   **External Access**: Authentication is handled via Doorkeeper bearer tokens [app/controllers/mcp_controller.rb:128-138]() or the `MCP_API_TOKEN` environment variable [app/controllers/mcp_controller.rb:140-157]().

**Sources:** [app/models/assistant.rb:38-67](), [app/controllers/mcp_controller.rb:82-112](), [test/models/assistant_test.rb:6-20]()

## Usage & Cost Monitoring

The application tracks LLM usage to provide transparency into costs and token consumption across different operations (chat, auto-categorization, insights).

*   **Token Budgeting**: Providers like OpenAI calculate context windows and max response tokens to prevent API truncation [app/models/provider/openai.rb:71-96]().
*   **Batch Processing**: Operations like `auto_categorize` slice transaction lists to fit within LLM input token limits [app/models/provider/openai.rb:124-130]().
*   **Observability**: Langfuse traces are created for core AI operations to monitor input/output and performance [app/models/provider/openai.rb:142-162]().

**Sources:** [app/models/provider/openai.rb:71-166](), [app/models/assistant/responder.rb:27-57]()

## Configuration

### LLM & Assistant Settings
Users can configure AI behavior via environment variables or the application settings UI.

| Setting | Source | Description |
| :--- | :--- | :--- |
| **Assistant Type** | `ASSISTANT_TYPE` | Choice between `builtin` or `external` [app/models/assistant.rb:73](). |
| **MCP Token** | `MCP_API_TOKEN` | Bearer token for environment-based agent access [app/controllers/mcp_controller.rb:141](). |
| **MCP User** | `MCP_USER_EMAIL` | Maps external agent requests to a specific user [app/controllers/mcp_controller.rb:148](). |
| **OpenAI Model** | `OPENAI_MODEL` | The effective model used for OpenAI calls [app/models/provider/openai.rb:13-15](). |

**Sources:** [app/models/assistant.rb:71-76](), [app/controllers/mcp_controller.rb:118-157](), [app/models/provider/openai.rb:7-15]()

---

