<!-- source: DeepWiki mcp.deepwiki.com · repo firefly-iii/firefly-iii · page 4 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Events/Model/TransactionGroup/UserRequestedBatchProcessing.php](app/Events/Model/TransactionGroup/UserRequestedBatchProcessing.php)
- [app/Http/Controllers/Rule/SelectController.php](app/Http/Controllers/Rule/SelectController.php)
- [app/Http/Controllers/RuleGroup/ExecutionController.php](app/Http/Controllers/RuleGroup/ExecutionController.php)
- [app/Http/Controllers/SearchController.php](app/Http/Controllers/SearchController.php)
- [app/TransactionRules/Actions/ActionInterface.php](app/TransactionRules/Actions/ActionInterface.php)
- [app/TransactionRules/Actions/AppendDescriptionToNotes.php](app/TransactionRules/Actions/AppendDescriptionToNotes.php)
- [app/TransactionRules/Actions/AppendNotesToDescription.php](app/TransactionRules/Actions/AppendNotesToDescription.php)
- [app/TransactionRules/Actions/MoveDescriptionToNotes.php](app/TransactionRules/Actions/MoveDescriptionToNotes.php)
- [app/TransactionRules/Actions/MoveNotesToDescription.php](app/TransactionRules/Actions/MoveNotesToDescription.php)
- [app/TransactionRules/Engine/RuleEngineInterface.php](app/TransactionRules/Engine/RuleEngineInterface.php)
- [app/TransactionRules/Engine/SearchRuleEngine.php](app/TransactionRules/Engine/SearchRuleEngine.php)

</details>



Firefly III provides advanced automation, query parsing, recurring scheduling, piggy banks, webhooks, and attachment management to extend basic transaction tracking into a comprehensive personal finance management system. This page offers a high-level architectural overview of these capabilities.

For information about the core financial system, see [Core Financial System](#2).

## Search System

The search system translates natural language queries and operator expressions into complex database queries using a dedicated query parser and collector pipeline.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserQuery["User Search Query String"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SearchController["FireflyIII\Http\Controllers\SearchController"] --> OperatorQuerySearch["FireflyIII\Support\Search\OperatorQuerySearch"]
        OperatorQuerySearch --> QueryParser["FireflyIII\Support\Search\Parser\QueryParserInterface"]
        QueryParser --> GroupCollector["FireflyIII\Helpers\Collector\GroupCollector"]
        GroupCollector --> Database[("Eloquent Database Builder")]
    end

    UserQuery --> SearchController
```
Sources: [app/Http/Controllers/SearchController.php:60-86](), [app/Support/Search/OperatorQuerySearch.php:175-194](), [app/Helpers/Collector/GroupCollector.php:57-171]()

The search request flows through `SearchController::index()` or `SearchController::search()`, where queries are validated and passed to `OperatorQuerySearch` [app/Http/Controllers/SearchController.php:60-156](). The parser extracts operators and terms, which `GroupCollector` subsequently executes against the transaction database.

For details, see [Search System](#4.1).

## Rules and Automation

The rules engine automates transaction modifications by evaluating triggers and executing actions when transactions are created or updated.

```mermaid
classDiagram
    class Rule {
        +string title
        +bool active
        +bool strict
        +bool stop_processing
    }
    class RuleTrigger {
        +string trigger_type
        +string trigger_value
    }
    class RuleAction {
        +string action_type
        +string action_value
    }
    class SearchRuleEngine {
        +find() Collection
        +fire() void
    }
    class ActionFactory {
        +getAction() ActionInterface
    }

    Rule "1" -- "*" RuleTrigger : has
    Rule "1" -- "*" RuleAction : has
    SearchRuleEngine --> Rule : evaluates
    SearchRuleEngine --> ActionFactory : uses
```
Sources: [app/TransactionRules/Engine/SearchRuleEngine.php:49-90](), [app/TransactionRules/Factory/ActionFactory.php:30-50]()

Rules are organized into rule groups and evaluated by `SearchRuleEngine`. When triggers match a transaction journal, `ActionFactory` instantiates and executes the appropriate actions, such as `AppendNotesToDescription` or `MoveNotesToDescription` [app/TransactionRules/Actions/AppendNotesToDescription.php:40-86](), [app/TransactionRules/Actions/MoveNotesToDescription.php:42-87]().

For details, see [Rules and Automation](#4.2).

Sources: [app/TransactionRules/Engine/SearchRuleEngine.php:72-131](), [app/TransactionRules/Actions/AppendNotesToDescription.php:52-86](), [app/TransactionRules/Actions/MoveNotesToDescription.php:53-87]()

## Recurring Transactions and Bills

Recurring transactions allow users to set up templates that automatically generate future transactions on fixed schedules (e.g., monthly rent, subscriptions).

The background scheduling is handled by the `CreateRecurringTransactions` job, which queries active recurrence repetitions and interacts with transaction repositories to instantiate new journal entries without duplication.

For details, see [Recurring Transactions and Bills](#4.3).

Sources: [app/Jobs/CreateRecurringTransactions.php:45-75](), [app/Repositories/Recurring/RecurringRepository.php:62-98]()

## Piggy Banks and Savings Goals

Piggy banks enable virtual allocation of funds within asset accounts toward specific savings targets. The system tracks contributions, withdrawals, and target amounts using dedicated database models and repetition handlers.

For details, see [Piggy Banks and Savings Goals](#4.4).

## Webhooks and Notifications

Firefly III integrates with external services through an event-driven webhook architecture and a multi-channel notification system. 

Dispatched application events (such as transaction creation or updates) trigger listeners that format payloads, generate cryptographic signatures, and enqueue delivery jobs for external webhook endpoints or notification services like Slack, Pushover, and Ntfy.

For details, see [Webhooks and Notifications](#4.5).

## Attachments and File Storage

Files, receipts, and documents can be attached to financial models across Firefly III. The `AttachmentHelper` coordinates file validation, storage streaming, and linking to attachable entities (such as transaction journals or bills) across configured filesystem disks.

For details, see [Attachments and File Storage](#4.6).

---

