<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · extra page Commands, Models and Bots · fetched 2026-11-13 -->

# Commands, Models and Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/skills/dsh-go-guide/en-02-models.md](app/assets/skills/dsh-go-guide/en-02-models.md)
- [app/assets/skills/dsh-go-guide/zh-02-models.md](app/assets/skills/dsh-go-guide/zh-02-models.md)
- [app/lib/l10n/parts/engine_en.arb](app/lib/l10n/parts/engine_en.arb)
- [app/lib/l10n/parts/engine_zh.arb](app/lib/l10n/parts/engine_zh.arb)
- [app/lib/state/commands_state.dart](app/lib/state/commands_state.dart)
- [app/lib/state/model_defaults_state.dart](app/lib/state/model_defaults_state.dart)
- [app/lib/state/models_state.dart](app/lib/state/models_state.dart)
- [app/lib/state/settings_state.dart](app/lib/state/settings_state.dart)
- [app/lib/ui/bots/bot_chat_page.dart](app/lib/ui/bots/bot_chat_page.dart)
- [app/lib/ui/bots/room_chat_page.dart](app/lib/ui/bots/room_chat_page.dart)
- [app/lib/ui/chat/model_sheet.dart](app/lib/ui/chat/model_sheet.dart)
- [app/lib/ui/chat/slash_palette.dart](app/lib/ui/chat/slash_palette.dart)
- [app/test/chat/chat_features_test.dart](app/test/chat/chat_features_test.dart)
- [app/test/chat/usage_commands_test.dart](app/test/chat/usage_commands_test.dart)

</details>



This page provides full technical documentation for the chat subsystem components under section 2.1.4: the slash command palette and commands state, the model selection sheet, model catalogs and new-chat defaults, as well as the specialized Bot and Room chat pages.

---

## 1. Slash Palette and Commands State

The slash command subsystem processes user input starting with `/` inside the chat composer, merging host-provided commands with app-level utilities and plugin-contributed command overrides.

### Command Parsing and Merging Architecture

The command catalog is managed via `mergeSlashCommands` and filtered through prefix, substring, and subsequence matchers (`filterSlashCommands`). Input string inspection is handled by `parseSlashInput` to tokenize the command token and its trailing arguments.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User types '/per read-only'"] --> Matcher["Slash Input Parser"]
    end
    subgraph "Code Entity Space"
        Matcher -->|parseSlashInput| Parsed["ParsedCommand{token: 'permission', rest: ' read-only'}"]
        HostCmds["testHostCommands / Host Registry"] --> Merge["mergeSlashCommands()"]
        Parsed --> Resolve["resolveSlashCommand()"]
        Merge --> Resolve
        Resolve --> Action["Command Execution / UI Notice"]
    end
```
**Sources:** `app/test/chat/usage_commands_test.dart:22-117`

### Palette Display States

The palette state machine uses `PaletteContent` to switch between hidden, suggestion matches (`PaletteMatches`), and argument hints (`PaletteHint`):
- When typing a command prefix (e.g., `/p`), `PaletteMatches` displays all filtered commands.
- When space follows a valid command token (e.g., `/permission `), the state transitions to `PaletteHint` to prompt for required arguments.

Sources: `app/test/chat/usage_commands_test.dart:22-117`

---

## 2. Model Sheet, Catalog, and New Chat Defaults

The model selection sheet (`ModelChip` and `ModelSheet`) provides a glass-morphic bottom sheet fed by `session/modelCatalog` streams from the active host connection.

### Model Selection Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTap["Tap Model Capsule in ChatHeader"] --> OpenSheet["Open Choose Model Sheet"]
    end
    subgraph "Code Entity Space"
        OpenSheet --> ModelChip["ModelChip widget (app/lib/ui/chat/model_sheet.dart)"]
        ModelChip --> CatalogProvider["modelCatalogProvider (app/lib/state/models_state.dart)"]
        CatalogProvider --> ActiveConn["readListLiveConnectionProvider"]
        ActiveConn --> ClientListModels["Client.listModels()"]
        ClientListModels --> ModelSelectionScope["modelSelectionScopeProvider"]
        ModelSelectionScope --> PendingModel["pendingModelProvider"]
    end
```
**Sources:** `app/lib/ui/chat/model_sheet.dart:32-165`, `app/lib/state/models_state.dart:21-115`, `app/assets/skills/dsh-go-guide/en-02-models.md:7-27`

### New Chat Defaults and Persistence

Model defaults for new sessions are retrieved and saved via engine parameters stored under `agent-default-model` (`defaultModelSettingsNs`). 

- **Last Choice vs Fixed Default**: When `rememberLastSelection` is enabled, changes made during active chats automatically update the host default. Fixed defaults lock the preference against transient mid-chat modifications.
- **Validation**: `isValidModelSelection` verifies that the active model and reasoning effort (`reasoningEffort`) exist within the fresh adapter definitions returned by the host catalog.

Sources: `app/lib/state/model_defaults_state.dart:6-47`, `app/lib/state/models_state.dart:70-152`, `app/assets/skills/dsh-go-guide/en-02-models.md:16-28`, `app/lib/l10n/parts/engine_en.arb:1-13`

---

## 3. Bot and Room Chat Pages

The bot ecosystem divides interactions into individual bot chats (`BotChatPage`) and group room sessions (`RoomChatPage`).

### Bot Chat Architecture and Lifecycle

`BotChatPage` manages a bot's dedicated session, rendering its transcript items, active questions, views, and pending tool operations via `botChatProvider`.

- **Viewing Controller**: `DsBotViewingController` tracks which bot or room is currently active in the foreground (`app/lib/ui/bots/bot_chat_page.dart`).
- **Stop Guards**: `BotStopGuard` handles abrupt connection termination or teardown during active streaming turns.

Sources: `app/lib/ui/bots/bot_chat_page.dart:34-170`, `app/lib/state/settings_state.dart:11-107`

### Room Chats and Mentions

`RoomChatPage` implements group interactions where multiple bots collaborate within a single room:
- **Mention Parsing**: `BotMentionController` binds to the chat composer input (`_input`), providing `@` member autocompletion for room participants and admins (`app/lib/ui/bots/room_chat_page.dart`).
- **Continuation Control**: `_continue` handles paused execution rounds by dispatching `continueRoom` requests to the active bot API scope.

Sources: `app/lib/ui/bots/room_chat_page.dart:34-184`

---

