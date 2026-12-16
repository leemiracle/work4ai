<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/beads · page 3 CLI Command Reference · fetched 2026-11-13 -->

# CLI Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/comment.go](cmd/bd/comment.go)
- [cmd/bd/comment_test.go](cmd/bd/comment_test.go)
- [cmd/bd/comments.go](cmd/bd/comments.go)
- [cmd/bd/comments_proxied_server.go](cmd/bd/comments_proxied_server.go)
- [cmd/bd/flags.go](cmd/bd/flags.go)
- [cmd/bd/flags_test.go](cmd/bd/flags_test.go)
- [cmd/bd/human.go](cmd/bd/human.go)
- [cmd/bd/human_embedded_test.go](cmd/bd/human_embedded_test.go)
- [cmd/bd/human_proxied_integration_test.go](cmd/bd/human_proxied_integration_test.go)
- [cmd/bd/human_proxied_server.go](cmd/bd/human_proxied_server.go)
- [cmd/bd/human_test.go](cmd/bd/human_test.go)
- [cmd/bd/note.go](cmd/bd/note.go)
- [cmd/bd/note_test.go](cmd/bd/note_test.go)
- [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)

</details>



The `bd` (Beads) CLI provides a dependency-aware issue tracking system designed for both human users and AI agents [docs/CLI_REFERENCE.md:1-5](). The application is structured using the [Cobra](https://github.com/spf13/cobra) command-line library [docs/CLI_REFERENCE.md:1-5](), organizing functionality into logical command groups that map directly to underlying functional packages and storage operations.

---

## Overview of CLI Structure and Global Flags

Beads exposes its operations through the `bd` binary. Global flags control execution behavior, logging verbosity, output formatting (such as `--json`), and database targeting across all commands. Common flags for issue formatting and text inputs are managed via shared flag registration helpers [cmd/bd/flags.go:12-36]().

### Global Flags & Execution Modes

| Flag / Variable | Description | Source / Code Reference |
|-----------------|-------------|-------------------------|
| `--json` | Outputs command results in JSON format for automation and scripts | [docs/CLI_REFERENCE.md:68]() |
| `--body-file` / `--description-file` | Reads issue descriptions or comments from files (or `-` for stdin) [cmd/bd/flags.go:20-21]() | [cmd/bd/flags.go:38-83]() |
| `--author` | Sets the author identity for comments and updates | [cmd/bd/comments.go:200-203]() |
| `--local-time` | Formats timestamps in local time instead of UTC | [cmd/bd/comments.go:21-22]() |

Sources: [cmd/bd/flags.go:12-36](), [docs/CLI_REFERENCE.md:1-5]()

---

### Natural Language Space to Code Entity Mapping (Part 1)

The CLI architecture bridges user-facing functional domains with concrete Cobra command definitions and storage handler functions inside `cmd/bd/` and `internal/storage/`.

```mermaid
%% Title: "CLI Domain to Code Entity Mapping"
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["IssueLifecycle"]
        NL2["DependenciesAndMetadata"]
        NL3["MoleculesAndFormulas"]
        NL4["SyncAndTransport"]
        NL5["AdminAndMaintenance"]
    end

    subgraph "CodeEntitySpace"
        CE1["cmd/bd/init.go:initCmd"]
        CE2["cmd/bd/dolt.go:doltCmd"]
        CE3["internal/storage/dolt/store.go:DoltStore"]
        CE4["github.com/spf13/cobra:Command"]
    end

    NL1 --> CE4
    NL2 --> CE4
    NL3 --> CE4
    NL4 --> CE2
    NL5 --> CE1
    CE4 --> CE3
```

Sources: [cmd/bd/dolt.go:31-64](), [internal/storage/dolt/store.go:1-14]()

---

### Natural Language Space to Code Entity Mapping (Part 2: Comments & Human Workflow)

This second bridge diagram associates specific natural language command features (such as adding comments or listing human workflow beads) directly with their implementation structs and handlers in `cmd/bd/`.

```mermaid
%% Title: "Command Routing and Execution Code Entities"
graph TD
    subgraph "NaturalLanguageSpace"
        NL6["CommentAndNoteManagement"]
        NL7["HumanWorkflowCommands"]
    end

    subgraph "CodeEntitySpace"
        CE5["cmd/bd/comment.go:commentCmd"]
        CE6["cmd/bd/note.go:noteCmd"]
        CE7["cmd/bd/human.go:humanCmd"]
        CE8["cmd/bd/comments_proxied_server.go:runCommentsProxiedServer"]
        CE9["cmd/bd/human_proxied_server.go:proxiedHumanIssues"]
    end

    NL6 --> CE5
    NL6 --> CE6
    NL6 --> CE8
    NL7 --> CE7
    NL7 --> CE9
```

Sources: [cmd/bd/comment.go:51-145](), [cmd/bd/note.go:99-205](), [cmd/bd/human.go:19-99](), [cmd/bd/comments_proxied_server.go:20-70](), [cmd/bd/human_proxied_server.go:29-41]()

---

## Command Group References (Child Pages)

As a parent page, this reference provides high-level context. Detailed parameters, options, and workflows are documented in the respective child pages:

- **3.1 Issue Lifecycle Commands** — Reference for issue creation (`bd create`), listing (`bd list`), viewing (`bd show`), updating, closing, reopening, deleting, readiness checking, blocking, deferring, and interactive forms (`bd create-form`). For details, see [Issue Lifecycle Commands](#3.1) [docs/CLI_REFERENCE.md:7-58]().
- **3.2 Dependency, Label, and Comment Commands** — Reference for `bd dep` (add, remove, tree, cycles), `bd label`, `bd comment`/`note`, `bd epic`, `bd graph`, and the gate/kv coordination system. For details, see [Dependency, Label, and Comment Commands](#3.2) [docs/CLI_REFERENCE.md:28-41](), [cmd/bd/comment.go:51-139](), [cmd/bd/note.go:99-199]().
- **3.3 Molecule and Formula Commands** — The `bd mol` family (`pour`, `wisp`, `bond`, `squash`, `burn`, `current`, `progress`, `show`, `ready --gated`), `bd cook` formula execution, and `bd template`. For details, see [Molecule and Formula Commands](#3.3) [docs/CLI_REFERENCE.md:89-94]().
- **3.4 Sync, Import, and Export Commands** — `bd sync`, JSONL import/export (`bd import`, `bd export`), Dolt push/pull/commit operations (`bd vc`), backup/restore, and portability formats. For details, see [Sync, Import, and Export Commands](#3.4) [docs/CLI_REFERENCE.md:95-112]().
- **3.5 Maintenance and Admin Commands** — `bd compact`, `bd migrate`, cleanup routines, rename-prefix, renumbering, duplicate merging, graph validation, history inspection, and diagnostic repair tools. For details, see [Maintenance and Admin Commands](#3.5) [docs/CLI_REFERENCE.md:61-94]().

Sources: [docs/CLI_REFERENCE.md:1-115](), [cmd/bd/comment.go:51-139](), [cmd/bd/note.go:99-199]()

---

## Execution Routing: Direct vs. Proxied Server

Beads commands dynamically inspect whether they are running against an active daemon/proxied server or a direct local storage store. Handlers such as `commentCmd`, `noteCmd`, and `humanCmd` evaluate `usesProxiedServer()` to delegate requests to specialized unit-of-work (UoW) providers or proxied server execution functions [cmd/bd/comments.go:87-89](), [cmd/bd/note.go:137-139](), [cmd/bd/human.go:156-158]().

```mermaid
%% Title: "Command Execution Dispatch Flow"
sequenceDiagram
    participant CLI as "Cobra Command RunE"
    participant Proxy as "usesProxiedServer()"
    participant Direct as "Local DoltStore"
    participant Srv as "Proxied Server UoW"

    CLI->>Proxy: Check execution mode
    alt Proxied Mode
        Proxy->>Srv: Dispatch to run*ProxiedServer()
        Srv-->>CLI: Return proxied mutation result
    else Direct Mode
        Proxy->>Direct: ensureStoreActive() & execute store method
        Direct-->>CLI: Return local store result
    end
    CLI-->>User: Render output (JSON or human-readable)
```

Sources: [cmd/bd/comments.go:87-96](), [cmd/bd/note.go:137-150](), [cmd/bd/human.go:155-172]()

---

## Sources

- [docs/CLI_REFERENCE.md:1-115]()
- [cmd/bd/flags.go:12-36]()
- [cmd/bd/comment.go:51-145]()
- [cmd/bd/note.go:99-205]()
- [cmd/bd/human.go:19-172]()
- [cmd/bd/comments_proxied_server.go:20-70]()
- [cmd/bd/human_proxied_server.go:29-41]()
- [internal/storage/dolt/store.go:1-14]()

---

