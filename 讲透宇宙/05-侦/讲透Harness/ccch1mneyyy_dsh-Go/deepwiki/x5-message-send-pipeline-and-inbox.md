<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · extra page Message Send Pipeline and Inbox · fetched 2026-11-13 -->

# Message Send Pipeline and Inbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt)
- [app/lib/l10n/app_en.arb](app/lib/l10n/app_en.arb)
- [app/lib/l10n/app_zh.arb](app/lib/l10n/app_zh.arb)
- [app/lib/l10n/gen/app_localizations.dart](app/lib/l10n/gen/app_localizations.dart)
- [app/lib/l10n/gen/app_localizations_en.dart](app/lib/l10n/gen/app_localizations_en.dart)
- [app/lib/l10n/gen/app_localizations_zh.dart](app/lib/l10n/gen/app_localizations_zh.dart)
- [app/lib/state/chat_state.dart](app/lib/state/chat_state.dart)
- [app/lib/state/connection_state.dart](app/lib/state/connection_state.dart)
- [app/test/chat/attachments_test.dart](app/test/chat/attachments_test.dart)
- [app/test/chat/chat_host_approval_test.dart](app/test/chat/chat_host_approval_test.dart)
- [app/test/chat/send_controller_test.dart](app/test/chat/send_controller_test.dart)
- [app/test/chat/stop_reconnect_test.dart](app/test/chat/stop_reconnect_test.dart)
- [app/test/remote/local_connection_test.dart](app/test/remote/local_connection_test.dart)
- [app/test/remote/local_http_startup_test.dart](app/test/remote/local_http_startup_test.dart)
- [app/test/remote/support/ready_mux.dart](app/test/remote/support/ready_mux.dart)
- [app/test/state/host_label_l10n_test.dart](app/test/state/host_label_l10n_test.dart)
- [packages/dsh_client/lib/src/session_api.dart](packages/dsh_client/lib/src/session_api.dart)
- [packages/dsh_client/test/support/fake_dsh.dart](packages/dsh_client/test/support/fake_dsh.dart)

</details>



## Purpose and Scope
This page details the message transmission subsystem in DSH Go, governing how user prompts flow from the UI composer through `ChatController.send`, how `SendMode` dictates execution strategies during active agent turns, how `requestId` ensures request idempotency, and how the local agent inbox (`InboxSlot`, `PendingPrompt`) manages queued and incoming messages.

---

## 1. `SendMode` and Core Send Flow (`ChatController.send`)

When a user submits a prompt in the chat interface, the application evaluates the operational state of the current session and dispatches the payload via `ChatClient`. The strategy for injection is determined by `SendMode`, which controls whether a message immediately initiates a turn, steers an ongoing step, waits in a queue, or interrupts the active computation [app/lib/state/chat_state.dart:18-31]().

The available modes are:
- `SendMode.now`: Used on idle sessions to immediately start a new turn.
- `SendMode.steer`: Injects into the running turn at its next execution step using DSH `steer` semantics.
- `SendMode.queue`: Waits for the running turn to finish using DSH `queue` semantics.
- `SendMode.interrupt`: Stops the active turn first, then initiates a new turn with the prompt.

### Mermaid Diagram: Natural Language Space to Code Entity Space — Send Pipeline

```mermaid
graph TD
    "UserComposer" -->|"calls send()"| CC["ChatController.send()"]
    CC -->|inspects state| SM["SendMode (now/steer/queue/interrupt)"]
    SM -->|prepares attachments| DA["DraftAttachment / PromptImage"]
    DA -->|invokes RPC| DC["DshClient.prompt()"]
    DC -->|transmits wire protocol| Wire["DshHttpCarrier / DshMux"]

    subgraph CodeEntitySpace
        CC
        SM
        DA
        DC
    end
```
*Sources: [app/lib/state/chat_state.dart:18-31](), [packages/dsh_client/lib/src/session_api.dart:34-50]()*

---

## 2. Request Idempotency and Optimistic Splicing

To ensure resilience against network disconnections and duplicate transmissions, every outgoing prompt carries a unique identifier (`requestId`). 

- **Optimistic UI Bubbles**: The chat state instantiates a `PendingPrompt` representing the message before DSH writes a corresponding `UserChatItem` to the official session history [app/lib/state/chat_state.dart:79-82]().
- **Idempotency**: DSH tracks messages by `requestId`, preventing duplicate ingestion if a client retry occurs due to transient network failures.

---

## 3. Inbox Splicing and `InboxSlot`

When messages are queued or steered while an agent turn is busy, the Host holds them in an agent inbox. DSH Go models this through `InboxSlot` and `PendingPrompt` structures [app/lib/state/chat_state.dart:33-40]():

- `InboxSlot.nextStep`: Mapped to `next-step`, picked up by the running turn at the next atomic step (steering).
- `InboxSlot.nextTurn`: Mapped to `next-turn`, waiting for the active turn to conclude (queuing).

Additionally, engines populate automatic notes into the agent inbox (such as permission updates, plan mode toggles, working directory changes, or sub-agent events). These are filtered using `engineNoteSources` so they remain hidden from the visual user transcript while remaining tracked by the engine state [app/lib/state/chat_state.dart:49-74]().

### Mermaid Diagram: Natural Language Space to Code Entity Space — Inbox and Queue State

```mermaid
graph TD
    Incoming["Incoming Host Event / Queue Update"] -->|reports status| PP["PendingPrompt"]
    PP -->|assigns slot| Slot["InboxSlot (nextStep / nextTurn)"]
    PP -->|checks source kind| Notes["engineNoteSources (user-approval, plan-mode, etc.)"]
    Slot -->|updates via RPC| Q["ChatController.updateQueue() / session/updateQueue"]

    subgraph CodeEntitySpace
        PP
        Slot
        Notes
        Q
    end
```
*Sources: [app/lib/state/chat_state.dart:33-74](), [app/lib/state/chat_state.dart:83-182]()*

---

## 4. Retries, Fallbacks, and Failure Handling

If a prompt submission fails or is rejected by the backend engine (for example, when a text-only model rejects inline image inputs), the send pipeline executes recovery logic [app/test/chat/send_controller_test.dart:156-172]():

- **Image Fallback**: If an image attachment fails due to model constraints (`MODEL_DOES_NOT_SUPPORT_IMAGES`), the pipeline automatically uploads the file bytes via `uploadFile` and resends the prompt referencing the file receipt IDs instead of inline base64 images [app/test/chat/send_controller_test.dart:156-172]().
- **Failure Tracking**: Unacknowledged submissions or failed claims are marked with a `failureSeq` on the `PendingPrompt`, allowing users to review, edit, or resend their draft text without data loss [app/lib/state/chat_state.dart:122-125]().

Sources:
- [app/lib/state/chat_state.dart]()
- [packages/dsh_client/lib/src/session_api.dart]()
- [app/test/chat/send_controller_test.dart]()

---

