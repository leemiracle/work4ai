<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · extra page Attachments and Compose Intake · fetched 2026-11-13 -->

# Attachments and Compose Intake

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/lib/l10n/parts/state_en.arb](app/lib/l10n/parts/state_en.arb)
- [app/lib/l10n/parts/state_zh.arb](app/lib/l10n/parts/state_zh.arb)
- [app/lib/state/attachments.dart](app/lib/state/attachments.dart)
- [app/lib/state/compose_inbox.dart](app/lib/state/compose_inbox.dart)
- [app/lib/ui/chat/chat_screen.dart](app/lib/ui/chat/chat_screen.dart)
- [app/lib/ui/shell/system_entry_host.dart](app/lib/ui/shell/system_entry_host.dart)
- [app/lib/ui/web/web_home.dart](app/lib/ui/web/web_home.dart)
- [app/test/chat/attachment_file_budget_test.dart](app/test/chat/attachment_file_budget_test.dart)
- [app/test/chat/attachment_owner_test.dart](app/test/chat/attachment_owner_test.dart)
- [app/test/chat/session_creation_scope_test.dart](app/test/chat/session_creation_scope_test.dart)
- [app/test/chat/support/harness.dart](app/test/chat/support/harness.dart)
- [app/test/remote/ssh_key_callback_lifetime_test.dart](app/test/remote/ssh_key_callback_lifetime_test.dart)
- [app/test/system_entry/launcher_icon_geometry_test.dart](app/test/system_entry/launcher_icon_geometry_test.dart)
- [packages/dsh_client/test/upload_file_test.dart](packages/dsh_client/test/upload_file_test.dart)

</details>



## Purpose and Scope
This document details the attachment management subsystem and system-level compose intake mechanisms in DSH Go. It covers how files and images are modeled via `DraftAttachment` [app/lib/state/attachments.dart:18-36](), subjected to strict byte budgets [app/lib/state/attachments.dart:47-64](), analyzed via binary type sniffing [app/lib/state/attachments.dart:67-85](), picked through system integrations [app/lib/state/attachments.dart:124-134](), and ingested from external platform intents via `SystemEntryHost` [app/lib/ui/shell/system_entry_host.dart:37-167]() and `ComposeInbox` [app/lib/state/compose_inbox.dart:163-176]().

Sources: [app/lib/state/attachments.dart:18-85](), [app/lib/state/compose_inbox.dart:163-176](), [app/lib/ui/shell/system_entry_host.dart:37-167]()

---

## 1. Attachment Representation and Byte Budgets
The client stages media and files in memory prior to transmission. The core class representing an un-sent file or image in the composer tray is `DraftAttachment` [app/lib/state/attachments.dart:18-36]().

```
+-------------------------------------------------------+
|                   "DraftAttachment"                   |
|-------------------------------------------------------|
| - id: int                                             |
| - name: String                                        |
| - bytes: Uint8List                                    |
| - mediaType: String?                                  |
|-------------------------------------------------------|
| + isImage: bool                                       |
| + size: int                                           |
+-------------------------------------------------------+
```

### Key Constants and Limits
To protect the local application heap and prevent protocol overflows with the DSH Engine, several global byte budget ceilings are enforced in `app/lib/state/attachments.dart`:
* `maxImageBytes`: `20 * 1024 * 1024` (20 MB limit for inline images) [app/lib/state/attachments.dart:48]().
* `maxFileBytes`: `200 * 1024 * 1024` (200 MB limit per file streamed via `/api/session/uploadFileBinary`) [app/lib/state/attachments.dart:55]().
* `maxAttachments`: `9` maximum items per message [app/lib/state/attachments.dart:58]().
* `maxMessageBytes`: `400 * 1024 * 1024` (400 MB total aggregate budget across all attachments in a single draft) [app/lib/state/attachments.dart:64]().

Budget violations are caught prior to insertion using `attachmentBudgetProblem()` [app/lib/state/attachments.dart:120-121]() and `attachmentProblem()` [app/lib/state/attachments.dart:96-105]().

Sources: [app/lib/state/attachments.dart:18-121]()

---

## 2. Type Sniffing and Pickers
DSH Go inspects file headers using magic byte signatures rather than relying solely on file extensions or metadata.

```mermaid
graph TD
    A["DeviceAttachmentPicker.pickImages"] -->|Reads Bytes| B["inlineImageType(Uint8List bytes)"]
    C["DeviceAttachmentPicker.pickFiles"] -->|Streams Chunks| B
    B -->|0x89 50 4E 47| D["image/png"]
    B -->|0xFF D8 FF| E["image/jpeg"]
    B -->|0x47 49 46 38| F["image/gif"]
    B -->|RIFF + WEBP| G["image/webp"]
    B -->|No Match| H["null (File)"]
```
Sources: [app/lib/state/attachments.dart:67-182]()

The abstract `AttachmentPicker` interface [app/lib/state/attachments.dart:124-134]() defines methods for image picking, camera capture, file picking, and text file import. `DeviceAttachmentPicker` implements these using the `image_picker` and `file_picker` plugins [app/lib/state/attachments.dart:136-182](). Photos taken via the camera are compressed to `_maxSide = 2560.0` pixels with a quality setting of `88` to optimize bandwidth [app/lib/state/attachments.dart:139-168]().

Sources: [app/lib/state/attachments.dart:124-182]()

---

## 3. System Intake: `ComposeInbox` and `SystemEntryHost`
External shares, files opened directly with the app, launcher shortcuts, and Quick Settings tiles enter the application flow through `SystemEntryHost` [app/lib/ui/shell/system_entry_host.dart:37-167]() and are queued in `ComposeInbox` [app/lib/state/compose_inbox.dart:163-176]().

```mermaid
graph TD
    A["IncomingShare / LauncherEntry / File Intent"] -->|Captured by| B["SystemEntryHost"]
    B -->|Calls fromShare / fromFile| C["ComposeRequest"]
    C -->|Pushed to| D["ComposeInbox"]
    D -->|Consumed by| E["ChatScreen / New Chat Composer"]
```
Sources: [app/lib/state/compose_inbox.dart:30-176](), [app/lib/ui/shell/system_entry_host.dart:53-151]()

### Processing Incoming Shares
`ComposeRequest.fromShare()` parses incoming payload structures, reads cached file paths, validates file size against remaining message budgets (`heldBytes` + `length`), and converts them into `DraftAttachment` objects [app/lib/state/compose_inbox.dart:67-106](). Unreadable or oversized elements are captured in `ComposeRequest.problems` [app/lib/state/compose_inbox.dart:51]().

Sources: [app/lib/state/compose_inbox.dart:67-106]()

---

## 4. Web Interop and Fallback Routing
When running in web/SSH browser-backed sessions (`WebHome`), attachments are transformed into base64 structures constrained by `maxWebComposeBytes` (`16 * 1024 * 1024`) before passing over the JavaScript bridge (`dsh_web_launcher.dart`) [app/lib/ui/web/web_home.dart:52-134]().

Sources: [app/lib/ui/web/web_home.dart:52-134]()

---

