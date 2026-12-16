<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/wordcraft · extra page Zotero Citation Bridge · fetched 2026-11-16 -->

# Zotero Citation Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/collate.rs](crates/doc/src/collate.rs)
- [crates/doc/src/fields.rs](crates/doc/src/fields.rs)
- [crates/doc/src/locale_number.rs](crates/doc/src/locale_number.rs)
- [crates/engine/src/cmd/citations.rs](crates/engine/src/cmd/citations.rs)
- [crates/engine/src/cmd/index.rs](crates/engine/src/cmd/index.rs)
- [crates/zotero/src/bridge.rs](crates/zotero/src/bridge.rs)
- [crates/zotero/src/client.rs](crates/zotero/src/client.rs)
- [crates/zotero/src/fields.rs](crates/zotero/src/fields.rs)
- [crates/zotero/src/lib.rs](crates/zotero/src/lib.rs)
- [crates/zotero/src/peer.rs](crates/zotero/src/peer.rs)
- [crates/zotero/src/rich.rs](crates/zotero/src/rich.rs)
- [crates/zotero/src/tests.rs](crates/zotero/src/tests.rs)
- [crates/zotero/src/tests/limits.rs](crates/zotero/src/tests/limits.rs)
- [docs/zotero.md](docs/zotero.md)

</details>



This page details the integration of WordCraft with Zotero, focusing on the `wordcraft-zotero` crate. It covers the peer-to-peer protocol, the mapping of rich-text fields, limitations of the integration, and the testing workflow. The goal is to allow WordCraft documents to be seamlessly edited in Zotero, similar to how Zotero interacts with Microsoft Word.

## Zotero Protocol and Peer Communication

The `wordcraft-zotero` crate implements Zotero's word-processor wire protocol, which operates over TCP on port `127.0.0.1:23116` [crates/zotero/src/lib.rs:2-3](). WordCraft acts as a client, initiating commands to Zotero, and then as a server, responding to Zotero's subsequent calls to manipulate the document.

The communication flow begins with WordCraft sending an integration command (e.g., `addEditCitation`, `addEditBibliography`, `refresh`) [crates/zotero/src/client.rs:18-31](). Zotero then displays its own dialogs and interacts with WordCraft by sending calls like `Document_insertField` and `Field_setText` [crates/zotero/src/lib.rs:6-7](). The session concludes when Zotero sends a `Document_complete` call or closes the connection [crates/zotero/src/client.rs:118-130]().

### Security Checks

A critical aspect of the `wordcraft-zotero` integration is ensuring that only the legitimate Zotero application can interact with the document. Zotero's protocol lacks a handshake mechanism to verify the identity of the peer [crates/zotero/src/peer.rs:1-2](). To mitigate this, WordCraft implements several security checks:

1.  **Loopback Address Enforcement**: WordCraft only connects to loopback addresses (e.g., `127.0.0.1`), refusing any other IP address [crates/zotero/src/peer.rs:21-26](). This ensures that communication is restricted to the local machine.
2.  **Linux-Specific User Check**: On Linux and Android, WordCraft inspects the kernel's socket tables (`/proc/net/tcp`, `/proc/net/tcp6`) to verify that the program listening on the Zotero port belongs to the same user as WordCraft [crates/zotero/src/peer.rs:39-46](). If the listener is owned by a different user, the connection is refused. This prevents other users on a shared system from manipulating the document.
3.  **Unreadable Socket Tables**: If the socket tables cannot be read (e.g., due to sandbox restrictions or I/O errors), the connection is refused [crates/zotero/src/peer.rs:69-70]().

On Windows, macOS, and BSDs, the same-user check is not performed due to the absence of readily accessible socket tables without using `unsafe` code [crates/zotero/src/peer.rs:50-53](). In these cases, only the loopback address rule applies.

```mermaid
graph TD
    subgraph "WordCraft Application"
        WC_UI[UI Thread: `ui.zotero.*` Commands]
        WC_Zotero_Thread[Zotero Integration Thread]
        WC_Session[Engine Session (`wordcraft_engine::Session`)]
        WC_Bridge[Zotero Bridge (`crates/zotero/src/bridge.rs`)]
        WC_Peer[Peer Security (`crates/zotero/src/peer.rs`)]
        WC_Client[Client Logic (`crates/zotero/src/client.rs`)]
    end

    subgraph "Zotero Desktop Application"
        Zotero_UI[Zotero UI Dialogs]
        Zotero_Protocol[Zotero Wire Protocol Implementation]
    end

    WC_UI -- "Initiate Zotero Command (e.g., `ui.zotero.addEditCitation`)" --> WC_Zotero_Thread
    WC_Zotero_Thread -- "Call `client::run_command`" --> WC_Client
    WC_Client -- "1. `peer::check_addr` (Loopback check)" --> WC_Peer
    WC_Client -- "2. `TcpStream::connect_timeout`" --> Zotero_Protocol
    WC_Client -- "3. `peer::check` (Linux user check)" --> WC_Peer
    WC_Client -- "Send Command Frame (`wire::command_payload`)" --> Zotero_Protocol
    Zotero_Protocol -- "Display Dialogs, Generate Calls" --> Zotero_UI
    Zotero_Protocol -- "Send Call Frames (e.g., `Document_insertField`)" --> WC_Client
    WC_Client -- "Receive Call Frame, Call `bridge::handle`" --> WC_Bridge
    WC_Bridge -- "Manipulate `Session`" --> WC_Session
    WC_Bridge -- "Return Reply Value" --> WC_Client
    WC_Client -- "Send Reply Frame" --> Zotero_Protocol
    Zotero_Protocol -- "Receive Reply, Continue/Complete" --> Zotero_UI
    Zotero_Protocol -- "Send `Document_complete` or Close Connection" --> WC_Client
    WC_Client -- "Return `Outcome`" --> WC_Zotero_Thread
    WC_Zotero_Thread -- "Update UI/Status" --> WC_UI

    style WC_UI fill:#ace,stroke:#333,stroke-width:2px
    style WC_Zotero_Thread fill:#ace,stroke:#333,stroke-width:2px
    style WC_Session fill:#ace,stroke:#333,stroke-width:2px
    style WC_Bridge fill:#ace,stroke:#333,stroke-width:2px
    style WC_Peer fill:#ace,stroke:#333,stroke-width:2px
    style WC_Client fill:#ace,stroke:#333,stroke-width:2px
    style Zotero_UI fill:#f9f,stroke:#333,stroke-width:2px
    style Zotero_Protocol fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram 1: Zotero Integration Protocol Flow**
Sources: [crates/zotero/src/lib.rs:2-7](), [crates/zotero/src/peer.rs:1-26](), [crates/zotero/src/peer.rs:39-53](), [crates/zotero/src/peer.rs:69-70](), [crates/zotero/src/client.rs:18-31](), [crates/zotero/src/client.rs:118-130]()

## Rich-Text Field Mapping

WordCraft stores citations and bibliographies in a way that is compatible with Zotero's Word plugin. This allows documents to be edited interchangeably between WordCraft and Microsoft Word [docs/zotero.md:49-56]().

### Citation and Bibliography Fields

Citations are stored as range fields with the instruction `ADDIN ZOTERO_ITEM CSL_CITATION {…}`. Bibliographies are stored as `ADDIN ZOTERO_BIBL {…} CSL_BIBLIOGRAPHY` [crates/zotero/src/lib.rs:10-12](). Document preferences are saved in custom document properties named `ZOTERO_PREF_1` through `ZOTERO_PREF_n` [crates/zotero/src/lib.rs:12-13]().

The `crates/zotero/src/fields.rs` module is responsible for managing these Zotero-specific fields within the `wordcraft_doc::Document` structure. It provides functions to list existing Zotero fields and to parse their instruction codes.

### Rich Text Conversion

When Zotero sends rich text (either RTF or HTML) for citation or bibliography entries, WordCraft converts it into its internal document model. The `crates/zotero/src/rich.rs` module handles this conversion.

The `rich::fragment` function [crates/zotero/src/rich.rs:89-111]() takes the raw text, a boolean indicating if it's rich text, and a base `CharProps` for styling.
- If the text is RTF (`{\rtf ...}`), it attempts to import it using `wordcraft_formats::rtf::import` [crates/zotero/src/rich.rs:91-94]().
- If it's HTML (`<...`), it uses `wordcraft_formats::html::import` [crates/zotero/src/rich.rs:99-100]().
- Otherwise, it treats the text as plain text [crates/zotero/src/rich.rs:101-103]().

The `rich::from_doc` function [crates/zotero/src/rich.rs:46-75]() processes the imported document, applying character formatting (italic, bold, underline, etc.) on top of the base properties. It limits the number of paragraphs to `MAX_PARAS` (100,000) and formatting runs to `MAX_RUNS` (1,000,000) to prevent excessive memory usage [crates/zotero/src/rich.rs:10-12](). Objects within the rich text are dropped during this conversion [crates/zotero/src/rich.rs:46-75]().

```mermaid
graph TD
    Zotero_RTF_HTML[Zotero Rich Text (RTF/HTML)] -- "Sent via `Field_setText`" --> WC_Bridge_Handle[Bridge::handle (`crates/zotero/src/bridge.rs`)]
    WC_Bridge_Handle -- "Calls `rich::fragment`" --> Rich_Fragment[rich::fragment (`crates/zotero/src/rich.rs`)]

    subgraph "Rich Text Processing"
        Rich_Fragment -- "Detects RTF (`{\rtf`)?" --> RTF_Import[wordcraft_formats::rtf::import]
        Rich_Fragment -- "Detects HTML (`<`)?" --> HTML_Import[wordcraft_formats::html::import]
        Rich_Fragment -- "Otherwise" --> Plain_Text_Processing[rich::plain]

        RTF_Import -- "Creates `wordcraft_doc::Document`" --> From_Doc[rich::from_doc]
        HTML_Import -- "Creates `wordcraft_doc::Document`" --> From_Doc
        Plain_Text_Processing -- "Creates `Vec<Paragraph>`" --> Rich_Fragment_Output

        From_Doc -- "Iterates `Document` blocks" --> Process_Paragraphs[Process Paragraphs]
        Process_Paragraphs -- "Applies `style_props`" --> Apply_CharProps[Apply Character Properties (bold, italic, underline, etc.)]
        Apply_CharProps -- "Limits `MAX_PARAS`, `MAX_RUNS`" --> Rich_Fragment_Output[Fragment (`wordcraft_doc::edit::Fragment`)]
    end

    Rich_Fragment_Output -- "Inserts into `Session`" --> WC_Session[Engine Session (`wordcraft_engine::Session`)]

    style Zotero_RTF_HTML fill:#f9f,stroke:#333,stroke-width:2px
    style WC_Bridge_Handle fill:#ace,stroke:#333,stroke-width:2px
    style Rich_Fragment fill:#ace,stroke:#333,stroke-width:2px
    style RTF_Import fill:#ace,stroke:#333,stroke-width:2px
    style HTML_Import fill:#ace,stroke:#333,stroke-width:2px
    style Plain_Text_Processing fill:#ace,stroke:#333,stroke-width:2px
    style From_Doc fill:#ace,stroke:#333,stroke-width:2px
    style Process_Paragraphs fill:#ace,stroke:#333,stroke-width:2px
    style Apply_CharProps fill:#ace,stroke:#333,stroke-width:2px
    style Rich_Fragment_Output fill:#ace,stroke:#333,stroke-width:2px
    style WC_Session fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram 2: Rich Text Field Mapping Process**
Sources: [crates/zotero/src/bridge.rs](), [crates/zotero/src/rich.rs:10-12](), [crates/zotero/src/rich.rs:46-75](), [crates/zotero/src/rich.rs:89-111]()

## Limits and Tests

### Limitations

The Zotero integration has a few known limitations [docs/zotero.md:58-63]():
-   Zotero's "Bookmarks" field type is not supported.
-   Zotero's document transfer (Export/Import Document) is not needed and not supported.
-   The web version of WordCraft cannot reach Zotero because browsers restrict socket access.

### Testing

The `crates/zotero/src/tests.rs` module contains unit tests for the Zotero integration.
The `Z` struct [crates/zotero/src/tests.rs:19-23]() provides a convenient wrapper for a `Bridge` and `Session` to simulate Zotero interactions.
Tests cover scenarios such as:
-   Adding citations and bibliographies [crates/zotero/src/tests.rs:67-101](), including rich text formatting and undo functionality.
-   Ensuring citations survive DOCX round-trips and are re-discoverable by Zotero [crates/zotero/src/tests.rs:103-123]().
-   Verifying that bibliographies correctly span paragraphs and apply styles [crates/zotero/src/tests.rs:125-153]().
-   The `crates/zotero/src/tests/limits.rs` module specifically tests the `MAX_PARAS` and `MAX_RUNS` limits during rich text conversion.

### Undo/Redo Integration

Each Zotero command (e.g., `addEditCitation`, `refresh`) is treated as a single undo step in WordCraft. The `Bridge::begin_edit` function [crates/zotero/src/bridge.rs:172-176]() creates an undo checkpoint labeled "Zotero" at the start of a transaction. This ensures that all changes made by Zotero during a single interaction can be undone or redone as a cohesive unit [crates/zotero/src/tests.rs:96-100]().

## `docs/zotero.md` Workflow

The `docs/zotero.md` file serves as user-facing documentation for the Zotero integration. It outlines the available commands, their functionality, and how they map to the Zotero tab in the WordCraft ribbon [docs/zotero.md:1-6]().

### Commands

The document lists the following Zotero-related commands:
-   `ui.zotero.addEditCitation`: Adds or edits a citation.
-   `ui.zotero.addEditBibliography`: Adds or edits the bibliography.
-   `ui.zotero.refresh`: Updates all citations and the bibliography.
-   `ui.zotero.setDocPrefs`: Sets citation style, language, and note type.
-   `ui.zotero.removeCodes`: Unlinks citations, keeping text but removing Zotero's codes.
-   `ui.zotero.addNote`: Inserts a Zotero note.
-   `ui.zotero.status`: Provides status information about the Zotero connection.
-   `ui.zotero.answer`: Allows answering questions posed by Zotero dialogs.

These commands are executed in the app and can also be bridged via the control channel or MCP [docs/zotero.md:22-23](). The `wordcraft-cli zotero` subcommand allows running Zotero commands from the terminal [docs/zotero.md:29-31]().

### Word Compatibility

The documentation emphasizes Word compatibility, stating that citations are stored using Word's Zotero plugin format, allowing documents to be edited in both WordCraft and Word [docs/zotero.md:49-56]().

### Security Details

The `docs/zotero.md` also includes a detailed explanation of the security measures implemented to prevent unauthorized access to the document via the Zotero port, mirroring the technical details in `crates/zotero/src/peer.rs` [docs/zotero.md:65-87]().

Sources: [docs/zotero.md:1-6](), [docs/zotero.md:10-20](), [docs/zotero.md:22-23](), [docs/zotero.md:29-31](), [docs/zotero.md:49-56](), [docs/zotero.md:65-87]()

---

