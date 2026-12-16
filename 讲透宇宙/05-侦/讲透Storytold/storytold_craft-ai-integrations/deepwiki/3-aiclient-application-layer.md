<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-ai-integrations · page 3 AiClient Application Layer · fetched 2026-11-16 -->

# AiClient Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [crates/ai-client/src/client.rs](crates/ai-client/src/client.rs)
- [crates/ai-client/src/lib.rs](crates/ai-client/src/lib.rs)
- [docs/STATUS.md](docs/STATUS.md)

</details>



The `crates/ai-client` crate serves as the app-facing entry point and in-process coordination layer for all Craft AI integrations [crates/ai-client/src/lib.rs:1-7](). It unifies connection persistence, secret management, tool declarations, model pickers, local routing, and provider execution into a single coherent client API (`AiClient`) [crates/ai-client/src/lib.rs:3-6](). 

An application declares its required capabilities and roles, instantiates an `AiClient`, and interacts with the AI layer through a standardized lifecycle (`status`, `plan`, `consent`, `start`, and job polling) [crates/ai-client/src/lib.rs:3-6](). Everything underneath—including the shared store, secret backends, and provider adapters—is coordinated directly through this layer [crates/ai-client/src/lib.rs:5-6]().

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0_app["App Feature Request"] --> sub1_client["AiClient::status / plan / start"]
    sub0_conn["User Connections & Secrets"] --> sub1_mgr["ConnectionManager"]
    sub0_tools["Tool-to-Model Mappings"] --> sub1_desk["ToolDesk"]
    sub0_routing["Local & Hosted Engine Routing"] --> sub1_factory["ProviderFactory / LocalRoute"]
    sub0_folders["Model File Directories"] --> sub1_folders["FolderDesk"]

    sub1_client --> sub1_mgr
    sub1_client --> sub1_desk
    sub1_client --> sub1_factory
    sub1_client --> sub1_folders

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Bridging natural language application requirements to concrete `AiClient` subsystem components.*

Sources: `crates/ai-client/src/lib.rs:1-7`, `crates/ai-client/src/client.rs:1-18`

---

## 3.1 Execution Flow: Status, Plan, Consent, Job

The core execution flow managed by `AiClient` follows a strict four-step contract designed to ensure safety, predictability, and user consent before any data leaves the local machine [crates/ai-client/src/client.rs:3-17](). First, apps query `AiClient::status()` to verify if a role is usable or if it lacks configuration (such as a missing model or switched-off connection) [crates/ai-client/src/client.rs:5-7](). Second, `AiClient::plan()` inspects the request against the chosen model and generates a `Disclosure` object detailing what will be transmitted [crates/ai-client/src/client.rs:8-9](). Third, the app checks the `ConsentLedger` via `Plan::needs_consent()` and prompts the user if required [crates/ai-client/src/client.rs:10-11](). Finally, `AiClient::start()` re-verifies consent, retrieves secrets securely for the duration of adapter creation, and returns a pollable `Job` [crates/ai-client/src/client.rs:12-17]().

For deep technical details on the lifecycle methods, `RoleStatus`, `Plan`, `Job`, `Finished` states, history recording, and end-to-end flow integration tests, see [Execution Flow: Status, Plan, Consent, Job](#3.1).

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0_check["Feature Usability Check"] --> sub1_status["AiClient::status"]
    sub0_inspect["Request Inspection & Disclosure"] --> sub1_plan["AiClient::plan"]
    sub0_consent["User Agreement Check"] --> sub1_needs["Plan::needs_consent"]
    sub0_execute["Job Execution & Polling"] --> sub1_start["AiClient::start -> Job"]

    sub1_status --> sub1_plan
    sub1_plan --> sub1_needs
    sub1_needs --> sub1_start

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Mapping high-level request lifecycle states to execution methods in `client.rs`.*

Sources: `crates/ai-client/src/client.rs:1-190`, `crates/ai-client/src/lib.rs:60`

---

## 3.2 Connection Management and Secrets

The `ConnectionManager` component handles the persistence, validation, and lifecycle testing of user connections and their associated credentials [crates/ai-client/src/lib.rs:65-68](). It coordinates saving, deleting, and testing connection targets while managing slot generation and `KeyState` tracking [crates/ai-client/src/lib.rs:65-68](). To maintain security, `ConnectionManager` implements race-safety guarantees between operating system keychains and shared file stores.

For implementation details regarding the connection pipeline, slot generation, `KeyState`, and shared store concurrency safety, see [Connection Management and Secrets](#3.2).

Sources: `crates/ai-client/src/lib.rs:65-68`

---

## 3.3 Tool Desk, Bindings and Picker Logic

The `ToolDesk` provides global tool-to-model mapping capabilities, enforcing binding rules and single-binding constraints across the application layer [crates/ai-client/src/lib.rs:75](). Working alongside `ToolDesk`, the picker modules provide views, groups, and presets that power user interface model selectors and handle missing-model popup states (`MissingModel`) [crates/ai-client/src/lib.rs:69-73]().

For further information on global tool mappings, single-binding rules, picker state management, and missing-model popups, see [Tool Desk, Bindings and Picker Logic](#3.3).

Sources: `crates/ai-client/src/lib.rs:69-75`

---

## 3.4 Provider Factory and Local Routing

The `ProviderFactory` and its registry of `BuildFn` builders decouple concrete provider instantiations from the client core [crates/ai-client/src/lib.rs:62](). Local execution routing (`LocalRoute` and `engines.rs`) handles local-first model execution paths and integrates declarative adapter wiring directly into the client runtime [crates/ai-client/src/lib.rs:46-48,64]().

For details on the provider factory registry, local routing configuration, and declarative adapter bindings, see [Provider Factory and Local Routing](#3.4).

Sources: `crates/ai-client/src/lib.rs:46-48,62,64`

---

## 3.5 Model Folders and Folder Desk

The `FolderDesk` manages local model file directories, providing operations to add, rescan, remove, and designate default search paths [crates/ai-client/src/lib.rs:63](). It handles the rendering of `extra_model_paths.yaml` configurations and integrates folder scanning capabilities with downstream engine environments [docs/STATUS.md:21-22]().

For complete details on folder management operations, schema rendering, and folder scan integration tests, see [Model Folders and Folder Desk](#3.5).

Sources: `crates/ai-client/src/lib.rs:63`, `docs/STATUS.md:21-22`

---

