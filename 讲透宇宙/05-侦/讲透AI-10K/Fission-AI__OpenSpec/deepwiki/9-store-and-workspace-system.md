<!-- source: DeepWiki mcp.deepwiki.com · repo Fission-AI/OpenSpec · page 9 Store and Workspace System · fetched 2026-11-19 -->

# Store and Workspace System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/multi-repo/stores.md](docs-lab/multi-repo/stores.md)
- [src/core/id.ts](src/core/id.ts)
- [src/core/root-selection.ts](src/core/root-selection.ts)
- [src/core/store/git.ts](src/core/store/git.ts)
- [test/commands/declared-store-fallback.test.ts](test/commands/declared-store-fallback.test.ts)
- [test/core/root-selection.test.ts](test/core/root-selection.test.ts)
- [test/core/store/git-repo-name.test.ts](test/core/store/git-repo-name.test.ts)
- [test/init-store-docs-claims.test.ts](test/init-store-docs-claims.test.ts)

</details>



The **Store and Workspace System** provides a coordination layer for planning changes across multiple repositories or folders. This system enables standalone OpenSpec repositories (**Stores**) to house shared specs and changes, supports personal worksets for local user views, and facilitates cross-root references for layered planning contexts. It offers a consistent identity and discovery model while preserving local roots and enabling commands to operate transparently across diverse planning environments [docs-lab/multi-repo/stores.md:1-25](), [src/core/root-selection.ts:1-23]().

For details, refer to the child pages listed at the end of this document.

---

## Store and Root Model Overview

OpenSpec distinguishes between conventional project roots (`openspec/` folders inside code repositories) and standalone OpenSpec repositories called **Stores** [docs-lab/multi-repo/stores.md:5-26](). Stores contain their own identity metadata file (`.openspec-store/store.yaml`) and serve as centralized planning sources shared via Git [docs-lab/multi-repo/stores.md:10-24](). 

Depending on project configuration, setups can be `repo-local`, `store-only`, or `store-optional`, determining where specs, changes, and configurations reside [docs-lab/multi-repo/stores.md:128-182]().

### Diagram: Store Identity to Code Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        StoreConcept["Standalone Store Repository"]
        IdentityMeta["Store Identity Metadata"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        StoreYaml[".openspec-store/store.yaml"]
        RegistryModule["readStoreRegistryState() [src/core/store/foundation.ts:28-35]()"]
        GitInit["isGitRepositoryAtRoot() [src/core/store/git.ts:71-78]()"]
    end

    StoreConcept --> StoreYaml
    IdentityMeta --> RegistryModule
    StoreYaml --> GitInit
```
*Sources: [docs-lab/multi-repo/stores.md:1-26](), [src/core/store/foundation.ts:28-35](), [src/core/store/git.ts:71-78]()*

For details on the store model, identities, and setup flows, see [Store Concepts and Setup](#9.1).

---

## Store Commands Overview

The `openspec store` command suite manages lifecycle operations for standalone Stores. Subcommands include `setup`, `register`, `unregister`, `remove`, `list`, and `doctor` [docs-lab/multi-repo/stores.md:60-120](). 

These commands interact with local Git repositories, verifying commit identities via `assertGitCommitIdentity()` [src/core/store/git.ts:105-131]() and probing repository states safely using bounded timeouts (`GIT_EXEC_OPTIONS`) [src/core/store/git.ts:18-23]().

### Diagram: Store Execution Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserSetup["User Setup Command"]
        GitCheck["Git Identity Probing"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        InitGit["initGitRepository() [src/core/store/git.ts:80-99]()"]
        AssertIdent["assertGitCommitIdentity() [src/core/store/git.ts:105-131]()"]
        CommitFiles["commitStoreFiles() [src/core/store/git.ts:138-171]()"]
    end

    UserSetup --> InitGit
    GitCheck --> AssertIdent
    InitGit --> CommitFiles
```
*Sources: [src/core/store/git.ts:18-171](), [docs-lab/multi-repo/stores.md:60-120]()*

For detailed options, git probing mechanics, and state effects, see [Store Commands](#9.2).

---

## Cross-Root References

Cross-root references allow project roots to declare dependencies on external Stores inside `openspec/config.yaml` [test/commands/declared-store-fallback.test.ts:134-143](). Referenced Stores are indexed as read-only upstream context during instruction generation and agent sessions [test/commands/declared-store-fallback.test.ts:150-156]().

For specifics on reference syntax, budget limits, and warnings, see [Cross-Root References](#9.3).

*Sources: [test/commands/declared-store-fallback.test.ts:134-156]()*

---

## context and doctor Commands

The CLI provides inspection commands to verify workspace relationships and supply agent briefs:
- `openspec context`: Assembles the current working context, including the resolved root, referenced stores, and workspace layout. It can also generate multi-root VS Code `.code-workspace` files.
- `openspec doctor`: Performs a read-only health check evaluating metadata validity, Git tracking drift, and relationship integrity [src/core/root-selection.ts:16-23]().

For JSON schemas, agent usage patterns, and error diagnostics, see [context and doctor Commands](#9.4).

*Sources: [src/core/root-selection.ts:16-23]() *

---

## Personal Worksets

Personal worksets are local, user-configured groupings of stores and roots used to manage combined multi-root views without modifying repository source control files [docs-lab/multi-repo/stores.md:168-188](). They streamline IDE navigation across decoupled component repositories sharing a common plan, relying on helper functions like `folderStyleNameProblem()` to validate member labels [src/core/id.ts:40-57]().

For detailed opener styles, workspace generation parameters, and differences from legacy workspaces, see [Personal Worksets](#9.5).

*Sources: [docs-lab/multi-repo/stores.md:168-188](), [src/core/id.ts:40-57]() *

---

## Using `--store` Flag with Normal Commands

Normal commands (`new change`, `status`, `instructions`, `validate`, `archive`, etc.) resolve OpenSpec roots through a centralized module [src/core/root-selection.ts:1-23](). The resolver evaluates options in a strict precedence order:
1. Explicit `--store <id>` or `--store-path` flag.
2. Nearest ancestor directory containing `openspec/`.
3. Declared store pointer inside `openspec/config.yaml`.
4. Global `defaultStore` fallback [src/core/root-selection.ts:7-15]().

### Diagram: Root Resolution Precedence
```mermaid
graph LR
    Command["CLI Command Execution"] --> Resolver["resolveOpenSpecRoot() [src/core/root-selection.ts:57-61]()"]
    
    Resolver --> Flag["--store flag"]
    Resolver --> Nearest["Nearest Ancestor openspec/"]
    Resolver --> Declared["Project config store pointer"]
    Resolver --> Default["Global config defaultStore"]

    Flag --> Registry["readStoreRegistryState() [src/core/store/foundation.ts:32-35]()"]
    Declared --> Registry
    Default --> Registry
```
*Sources: [src/core/root-selection.ts:25-71](), [src/core/store/foundation.ts:32-35]() *

For comprehensive resolution precedence rules and JSON root banners, see [Using --store Flag with Normal Commands](#9.6).

---

## Child Pages

For in-depth technical details on each topic, consult the child pages:
- [Store Concepts and Setup](#9.1)
- [Store Commands](#9.2)
- [Cross-Root References](#9.3)
- [context and doctor Commands](#9.4)
- [Personal Worksets](#9.5)
- [Using --store Flag with Normal Commands](#9.6)

*Sources: [docs-lab/multi-repo/stores.md:1-188](), [src/core/root-selection.ts:1-212](), [src/core/store/git.ts:1-200]() *

---

