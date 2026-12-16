<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · page 6 Terminal Interface · fetched 2026-11-16 -->

# Terminal Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/storage/filesystem/lsfs.py](aios/storage/filesystem/lsfs.py)
- [aios/storage/filesystem/vector_db.py](aios/storage/filesystem/vector_db.py)
- [aios/terminal/__init__.py](aios/terminal/__init__.py)
- [aios/terminal/intent_router.py](aios/terminal/intent_router.py)
- [runtime/run_terminal.py](runtime/run_terminal.py)
- [scripts/run_terminal.py](scripts/run_terminal.py)

</details>



This page describes the AIOS Terminal: an interactive shell that accepts natural language commands and translates them into operations on the LSFS (Local Semantic File System). It covers the entry point script, the `AIOSTerminal` class, the **Intent Router** for multi-mode interaction, and the dependencies on the Cerebrum SDK.

For details on the LSFS itself (file versioning, vector indexing, Redis-backed history), see the Storage Management section [LSFS Architecture](#3.3.1). For information on how `llm_operate_file` routes through the kernel, see Agent Framework Integration [Agent Framework Integration](#5.4).

---

## Purpose and Scope

The terminal provides a human-facing interface to AIOS capabilities. Rather than issuing structured API calls, users can type natural language instructions. The terminal features a two-stage classification system (Keyword + LLM) to distinguish between general conversation and file system operations.

It is launched as a standalone script — not as part of the kernel process — and communicates with the kernel over HTTP via the Cerebrum SDK.

---

## Entry Point

The terminal is started by running:

```bash
python scripts/run_terminal.py
```

The script instantiates `AIOSTerminal` and calls `run()` [scripts/run_terminal.py:177-192]().

---

## Component Overview

**Class and file relationships**

```mermaid
flowchart TD
    script["scripts/run_terminal.py"]
    cls["AIOSTerminal"]
    router["IntentRouter\naios/terminal/intent_router.py"]
    llmapi["cerebrum.llm.apis\nllm_operate_file, llm_chat"]
    storapi["cerebrum.storage.apis\nmount"]
    kernel["AIOS Kernel\n(FastAPI process)"]
    lsfs["LSFS\naios/storage/filesystem/lsfs.py"]

    script --> cls
    cls --> router
    cls -->|"intent: chat"| llmapi
    cls -->|"intent: file_operation"| llmapi
    cls -->|"mount on startup"| storapi
    llmapi -->|"HTTP syscall"| kernel
    storapi -->|"HTTP syscall"| kernel
    kernel --> lsfs
```

Sources: [scripts/run_terminal.py:22-30](), [aios/terminal/intent_router.py:30-58]()

---

## Intent Routing

The terminal supports three modes [scripts/run_terminal.py:46-49]():
1.  **Auto**: Uses the `IntentRouter` to automatically classify input.
2.  **Chat**: Forwards all input to `llm_chat`.
3.  **File**: Forwards all input to `llm_operate_file`.

### IntentRouter Class
The `IntentRouter` [aios/terminal/intent_router.py:30-81]() uses a two-stage classification:
-   **Keyword Heuristic**: Matches input against `FILE_VERBS` (create, delete, rollback, etc.) and `FILE_NOUNS` (file, folder, path) vs `CHAT_GREETINGS` [aios/terminal/intent_router.py:39-57]().
-   **LLM Fallback**: If keywords are ambiguous, it calls `llm_chat` with a `LLM_CLASSIFY_SYSTEM_PROMPT` to determine the intent [aios/terminal/intent_router.py:179-193]().

---

## Startup Sequence

When `run()` is called, the terminal performs a mount step before entering the main command loop.

**Startup flow**

```mermaid
sequenceDiagram
    participant U as "User"
    participant T as "AIOSTerminal.run()"
    participant S as "cerebrum.storage.apis.mount"
    participant K as "AIOS Kernel"

    U->>T: "python scripts/run_terminal.py"
    T->>U: "Mount AIOS Semantic File System? [y/n]"
    U->>T: "y (optionally provide path)"
    T->>S: "mount(agent_name='terminal', root_dir=root_dir)"
    S->>K: "POST /query (StorageSyscall: mount)"
    K-->>T: "mount success"
    T->>U: "Semantic file system mounted"
```

The `mount` call [scripts/run_terminal.py:184-187]() ensures the `LSFS` [aios/storage/filesystem/lsfs.py:34-64]() is initialized for the session.

---

## Built-in Commands

| Command | Method | Behavior |
|---|---|---|
| `help` | `display_help()` | Prints a Rich table of commands [scripts/run_terminal.py:75-92]() |
| `exit` | inline | Breaks the loop and exits |
| `/chat` | `handle_slash_command()` | Force switches to Chat mode [scripts/run_terminal.py:96-99]() |
| `/file` | `handle_slash_command()` | Force switches to File mode [scripts/run_terminal.py:100-103]() |
| `/auto` | `handle_slash_command()` | Force switches to Auto routing [scripts/run_terminal.py:104-107]() |
| `list agents --online`| `handle_list_agents()` | Queries agenthub for available agents [scripts/run_terminal.py:168-172]() |

---

## Natural Language → LSFS Operation Flow

When a `file_operation` intent is detected, the terminal invokes `llm_operate_file`.

**Full dispatch path for a file command**

```mermaid
flowchart LR
    user["User: 'rollback notes.txt'"]
    router["IntentRouter\nClassify: FILE_OPERATION"]
    llm_api["llm_operate_file()\ncerebrum.llm.apis"]
    kernel["AIOS Kernel\nPOST /query"]
    lsfs["LSFS.address_request()\naios/storage/filesystem/lsfs.py"]
    redis["Redis\n(Version History)"]
    resp["Response console"]

    user --> router
    router --> llm_api
    llm_api --> kernel
    kernel --> lsfs
    lsfs --> redis
    redis --> resp
```

The `LSFS` handles operations by checking the `operation_type` in the request [aios/storage/filesystem/lsfs.py:189-191](). It uses `ChromaDB` or `QdrantDB` [aios/storage/filesystem/vector_db.py:10-184]() for semantic retrieval and `redis` [aios/storage/filesystem/lsfs.py:43-58]() for version history.

Sources: [aios/storage/filesystem/lsfs.py:189-200](), [scripts/run_terminal.py:148-155](), [aios/terminal/intent_router.py:13-28]()

---

## Prompt Format

The prompt is assembled by `get_prompt()` [scripts/run_terminal.py:53-73]() and renders as:

```text
[auto] 🚀 <username> ⟹  <basename of cwd> ≫
```

The mode indicator `[auto]`, `[chat]`, or `[file]` updates dynamically as the user switches modes or the router classifies input.

---

## Child Pages
- [Using the Terminal](#6.1) — Practical guide to the AIOSTerminal: mounting a directory, issuing natural language file commands via `llm_operate_file`, and how commands are translated to LSFS operations.

---

