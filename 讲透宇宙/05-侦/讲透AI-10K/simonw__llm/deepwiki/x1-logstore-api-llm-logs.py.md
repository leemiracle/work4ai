<!-- source: DeepWiki mcp.deepwiki.com · repo simonw/llm · extra page LogStore API (llm/logs.py) · fetched 2026-11-19 -->

# LogStore API (llm/logs.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/logs.py](llm/logs.py)
- [tests/test_chain_callbacks.py](tests/test_chain_callbacks.py)
- [tests/test_incremental_logging.py](tests/test_incremental_logging.py)
- [tests/test_logs_store.py](tests/test_logs_store.py)

</details>



## Purpose and Scope

This document provides a technical deep dive into `llm/logs.py`, which implements content-addressed storage for conversation message trees [llm/logs.py:1-17](). It covers the hashing contract, the `LogStore` class implementation, writing and reading back conversation chains, fragment deduplication, attachment handling, and incremental logging.

Sources: `llm/logs.py:1-17`

---

## 1. The Content-Addressed Hashing Contract

Conversations are modeled as a parent-linked tree of `:class:`llm.Message`` objects [llm/logs.py:3](). Each message is uniquely identified by a cryptographic hash covering its canonical content and its parent's hash [llm/logs.py:3-8](). This ensures that shared conversation prefixes automatically deduplicate to shared database rows without explicit comparison [llm/logs.py:5-8]().

### Hashing Functions

- `canonical_json(obj)`: Serializes an object into a deterministic JSON string with sorted keys, compact separators, and unescaped non-ASCII characters [llm/logs.py:61-73](). This guarantees that equivalent data structures produce identical byte streams.
- `content_hash(obj)`: Produces a tagged BLAKE2b hash (`HASH_PREFIX = "b2:"`, `_DIGEST_SIZE = 16`) over the canonical JSON representation [llm/logs.py:46-83]().
- `_canonical_attachment(attachment)`: Computes the hashed identity of an attachment based on its byte content (via SHA-256), file path, or URL, combined with its resolved media type [llm/logs.py:85-120]().
- `message_hash(message, parent_hash)`: Combines a message's dictionary representation (including its parts and resolved attachments) with the `parent_hash` to generate its unique node identity [llm/logs.py:123-141]().

```mermaid
graph TD
    sub5["Message Object" --> message_hash]
    sub1["MessageContent" --> canonical_json]
    sub2["canonical_json" --> content_hash]
    sub3["content_hash" --> hash_result["b2:... Tagged Hash"]]
    sub4["ParentHash" --> message_hash]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Hashing flow from message objects to content-addressed identifiers (`message_hash`, `content_hash`, `canonical_json`).*

Sources: `llm/logs.py:46-141`, `tests/test_logs_store.py:71-141`

---

## 2. The LogStore Class and Database Schema

The `LogStore` class wraps a `sqlite_utils.Database` instance and applies outstanding database migrations via `migrate(db)` upon initialization [llm/logs.py:143-156](). 

The new content-addressed schema introduces tables such as `messages`, `parts`, `part_attachments`, `part_fragments`, `turns`, `turn_tools`, `turn_fragments`, and `threads`, while leaving pre-existing legacy logging tables (`conversations`, `responses`, etc.) completely untouched to ensure backward compatibility [tests/test_logs_store.py:37-60]().

```mermaid
graph LR
    sub1[LogStore] -->|__init__| migrate["migrate(db)"]
    migrate --> db["sqlite_utils.Database"]
    db --> tables["New Tables: messages, parts, threads, turns"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Architecture mapping: `LogStore` initialization and database migration pipeline.*

Sources: `llm/logs.py:143-156`, `tests/test_logs_store.py:37-65`, `tests/test_logs_store.py:146-164`

---

## 3. Writing Threads, Turns, and Messages

Writing data to the store is handled primarily through `LogStore.ensure_chain()` [llm/logs.py:159-184](). 

### Key Writing Operations

- `LogStore.ensure_chain(messages, parent=None, fragments=None)`: Stores a sequence of messages as a chain, returning the hash of the tip message [llm/logs.py:159-184](). Messages that already exist in the store are skipped, enabling efficient incremental logging and conversation forking [llm/logs.py:165-171]().
- `LogStore._fragment_map(fragments)`: Maps fragment content to its respective database ID, registering any newly introduced fragments [llm/logs.py:186-187](). Fragments allow large context inputs (such as novel texts) to be stored once while being referenced across multiple messages [llm/logs.py:173-178]().

```mermaid
graph TD
    subgraph NaturalLanguage["Conversation History Space"]
        NL_Msgs["List of llm.Message Objects"]
        NL_Frags["Optional Fragments / Context"]
    end

    subgraph CodeSpace["Code Entity Space (llm/logs.py)"]
        NL_Msgs --> EC_Ensure["LogStore.ensure_chain()"]
        NL_Frags --> EC_Frag["LogStore._fragment_map()"]
        EC_Ensure --> EC_Msg["LogStore._ensure_message()"]
        EC_Frag --> EC_Msg
        EC_Msg --> EC_Hash["message_hash()"]
        EC_Hash --> DB["SQLite Database (logs.db)"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Bridging conversation chains to database persistence via `LogStore.ensure_chain()` and `message_hash()`.*

Sources: `llm/logs.py:159-187`, `tests/test_logs_store.py:169-211`

---

##  4. Reading Back Conversations

Conversations stored as content-addressed message trees can be reconstructed back into ordered message chains using `LogStore.load_chain()` [tests/test_logs_store.py:169-179]().

- `LogStore.load_chain(tip_hash)`: Traces backward from the given `tip_hash` through parent links, collecting message rows, parts, and referenced fragments, and instantiating fully hydrated `:class:`llm.Message` objects.
- Passing `None` to `load_chain()` returns an empty list [tests/test_logs_store.py:178-179]().

Sources: `tests/test_logs_store.py:169-211`

---

## 5. Incremental Logging and Verification

The log store supports incremental persistence during multi-turn interactions, tool execution loops, and error/interrupt states [tests/test_incremental_logging.py:14-112](). 

- **Incremental Commits**: Completed rounds in tool chains are committed to `logs.db` prior to executing subsequent steps or tool calls, ensuring that progress is preserved even if a model invocation fails or is interrupted by the user [tests/test_incremental_logging.py:107-111]().
- `LogStore.verify()`: Re-derives message and attachment hashes from the underlying content to detect any external tampering or missing path-backed files [llm/logs.py:15-16](), [llm/logs.py:89-95]().

Sources: `llm/logs.py:15-16`, `llm/logs.py:85-120`, `tests/test_incremental_logging.py:14-158`

---

