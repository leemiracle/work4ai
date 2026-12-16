<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-ai-integrations · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [crates/ai-client/src/folders.rs](crates/ai-client/src/folders.rs)
- [crates/ai-client/src/lib.rs](crates/ai-client/src/lib.rs)
- [crates/ai-client/tests/folders.rs](crates/ai-client/tests/folders.rs)
- [crates/ai-comfy-env/src/detect.rs](crates/ai-comfy-env/src/detect.rs)
- [crates/ai-comfy-env/src/extra_paths.rs](crates/ai-comfy-env/src/extra_paths.rs)
- [crates/ai-comfy-env/src/lib.rs](crates/ai-comfy-env/src/lib.rs)
- [crates/ai-comfy-env/src/model_folder_scan.rs](crates/ai-comfy-env/src/model_folder_scan.rs)
- [crates/ai-comfy-env/src/model_folder_scan_tests.rs](crates/ai-comfy-env/src/model_folder_scan_tests.rs)
- [crates/ai-comfy-env/tests/download.rs](crates/ai-comfy-env/tests/download.rs)
- [crates/ai-media/src/lib.rs](crates/ai-media/src/lib.rs)
- [crates/ai-media/src/store.rs](crates/ai-media/src/store.rs)
- [crates/ai-media/src/url_rules.rs](crates/ai-media/src/url_rules.rs)
- [crates/ai-vertex/tests/provider.rs](crates/ai-vertex/tests/provider.rs)
- [docs/LAYOUT.md](docs/LAYOUT.md)
- [docs/STATUS.md](docs/STATUS.md)
- [tools/mutation/README.md](tools/mutation/README.md)
- [tools/mutation/mutation_check.py](tools/mutation/mutation_check.py)

</details>



This page defines terms specific to the `storytold/craft-ai-integrations` codebase. It aims to clarify concepts, data structures, and components for developers working within this AI integration layer.

## Role

A `Role` represents a specific AI capability an application wants to use, such as "rewrite text" or "generate image." It defines the `CapabilityId` (e.g., `text.complete`), a human-readable `label`, and the expected `inputs` [crates/ai-client/src/lib.rs:10-18](). Roles are declared by applications to interact with the `AiClient` [crates/ai-client/src/lib.rs:12-13]().

Sources:
* [crates/ai-client/src/lib.rs:10-18]()

## AppId

An `AppId` is a unique identifier for an application using the AI integration layer. It's used to scope certain operations, such as consent, to a specific application [crates/ai-client/src/lib.rs:12-13]().

Sources:
* [crates/ai-client/src/lib.rs:12-13]()

## ToolDesk

The `ToolDesk` is a central component within `craft-ai-client` that manages the mapping between declared tools (roles) and the models that fulfill them [crates/ai-client/src/lib.rs:25](). It allows applications to query which models are available for a given tool and to establish bindings. A person's choice for the entire suite is managed by `ToolDesk::choose`, while `AiClient::bind` allows an app to override this for its own specific use [docs/LAYOUT.md:44-46]().

Sources:
* [crates/ai-client/src/lib.rs:25]()
* [docs/LAYOUT.md:44-46]()

## binding

A "binding" refers to the association between a `Role` (a tool's capability) and a specific `ModelId` or `ConnectionId` that can fulfill that role. This allows the `AiClient` to route requests for a given tool to the appropriate provider and model. The `ToolDesk` manages these bindings [crates/ai-client/src/lib.rs:75]().

Sources:
* [crates/ai-client/src/lib.rs:75]()

## Consent Ledger

The `ConsentLedger` is a record of user consent for various AI operations. It tracks what data can be used, for which purpose, by which application, and for how long. Before starting a job, the `AiClient` checks if the `Plan` for that job `needs_consent` against the current `ConsentLedger` [crates/ai-client/src/lib.rs:27-29](). Consent is scoped to the app, connection, destination, and capability [docs/STATUS.md:23]().

Sources:
* [crates/ai-client/src/lib.rs:27-29]()
* [docs/STATUS.md:23]()

## FolderDesk

The `FolderDesk` in `craft-ai-client` manages user-defined model folders. It allows adding, rescanning, removing, and setting a default folder for model files. It integrates with the `extra_model_paths.yaml` rendering and folder scan functionalities [crates/ai-client/src/lib.rs:63]().

Sources:
* [crates/ai-client/src/lib.rs:63]()

## Basis

The `Basis` enum in `craft-ai-comfy-env` describes the origin or type of a model file, such as whether it's a checkpoint, a LoRA, or a VAE. This helps in categorizing and managing model files within `model_folder_scan` [crates/ai-comfy-env/src/lib.rs:28]().

Sources:
* [crates/ai-comfy-env/src/lib.rs:28]()

## KnownFile

A `KnownFile` represents a model file that has been identified and categorized during a folder scan. It includes information like its `Basis` (type), path, and other metadata. This is used by `model_folder_scan` to build an inventory of available models [crates/ai-comfy-env/src/lib.rs:28]().

Sources:
* [crates/ai-comfy-env/src/lib.rs:28]()

## SharedStore

The `SharedStore` is a mechanism for shared persistence across Craft applications. It uses a locked atomic writer to ensure safe concurrent access to configuration and data files, such as the catalog and history files. This is part of the `craft-ai-native` crate [docs/LAYOUT.md:12]().

Sources:
* [docs/LAYOUT.md:12]()

## SecretRef/SecretString

`SecretString` is a type used to hold sensitive information, such as API keys, ensuring it is handled securely and not accidentally logged or exposed. `SecretRef` is a reference to such a string. The codebase uses these to manage API keys and other credentials, often redacting them from error messages [tools/mutation/mutation_check.py:76]().

Sources:
* [tools/mutation/mutation_check.py:76]()

## slot

In the context of `craft-ai-sam3`, a "slot" refers to a resource or state associated with a SAM 3 segmentation session. This could involve managing concurrent requests or specific session data. The mutation testing for SAM 3 includes cases related to slots [tools/mutation/README.md:14]().

Sources:
* [tools/mutation/README.md:14]()

## Plan/Job/Finished

These terms describe the lifecycle of an AI request within the `AiClient`:
*   **Plan**: Represents the proposed execution of an AI request, including which model will be used, estimated costs, and any consent requirements. The `AiClient::plan` method generates this [crates/ai-client/src/lib.rs:26]().
*   **Job**: Once a `Plan` is approved (and consent granted if needed), `AiClient::start` initiates a `Job`. A `Job` represents an ongoing AI operation [crates/ai-client/src/lib.rs:29-30]().
*   **Finished**: The final state of a `Job`, indicating completion (success or failure) and containing the results [crates/ai-client/src/lib.rs:60]().

Sources:
* [crates/ai-client/src/lib.rs:26]()
* [crates/ai-client/src/lib.rs:29-30]()
* [crates/ai-client/src/lib.rs:60]()

## express key

An "express key" refers to a specific type of API key, particularly mentioned in the context of Vertex AI. For Gemini images, an express-mode key is noted as not being a full-project Vertex credential and lacking a free key probe [docs/STATUS.md:15](). This implies a more limited scope or functionality compared to a standard API key.

Sources:
* [docs/STATUS.md:15]()

## auth_host

The `auth_host` parameter in `DownloadConfig` specifies a host for which authentication tokens are scoped. This ensures that tokens are only sent to the intended host during model downloads, preventing accidental leakage to other hosts [crates/ai-comfy-env/tests/download.rs:48]().

Sources:
* [crates/ai-comfy-env/tests/download.rs:48]()

## .part file

A `.part` file is a temporary file used during downloads to store partially downloaded content. The `Downloader` in `craft-ai-comfy-env` can resume interrupted downloads from these `.part` files, making the download process more robust [crates/ai-comfy-env/tests/download.rs:146-152]().

Sources:
* [crates/ai-comfy-env/tests/download.rs:146-152]()

## node pack

A "node pack" refers to a collection of custom nodes for ComfyUI. The `craft-ai-comfy-env` crate is responsible for inventorying these node packs and managing their installation status [docs/LAYOUT.md:16](). Mutation testing also covers node pack status [tools/mutation/README.md:11]().

Sources:
* [docs/LAYOUT.md:16]()
* [tools/mutation/README.md:11]()

## recipe

A "recipe" in `craft-ai-features` describes how a specific AI tool can run on a machine. It includes details about model files (size, SHA-256, source, license), setup steps, options, and engine requirements. This forms part of the Wasm-safe tool catalogue [docs/LAYOUT.md:12]().

Sources:
* [docs/LAYOUT.md:12]()

## declarative adapter

A "declarative adapter" is a provider whose behavior is described by a small data file rather than being hardcoded in Rust. The `craft-ai-declarative` crate implements this, supporting request/response and queue flows for prompt-only inputs [docs/LAYOUT.md:31]().

Sources:
* [docs/LAYOUT.md:31]()

## PayloadHandle

A `PayloadHandle` is a reference to a piece of data, often a URI, that represents the input or output of an AI operation. In `craft-ai-media`, `PayloadHandle`s are used to identify remote media links that need to be downloaded and persisted locally [crates/ai-media/src/lib.rs:73-76]().

Sources:
* [crates/ai-media/src/lib.rs:73-76]()

## Notice event

A `Notice` event is an `Event` type used to communicate non-critical information or warnings during an AI job. For example, if `PersistingProvider` fails to save a local copy of media, it adds a `Notice` event to the job snapshot, indicating that no local copy was saved without failing the entire job [crates/ai-media/src/lib.rs:81-83]().

Sources:
* [crates/ai-media/src/lib.rs:81-83]()

## GroupState

`GroupState` is a component within the `ai-egui` crate, specifically used in model picker widgets. It manages the state of groups of models or choices, facilitating the display and interaction with different categories of AI models [crates/ai-client/src/lib.rs:70]().

Sources:
* [crates/ai-client/src/lib.rs:70]()

## SetupLink

`SetupLink` is another element found in the `ai-egui` crate's model picker widgets. It likely provides a way for users to initiate setup processes or navigate to configuration options related to missing or unconfigured models [crates/ai-client/src/lib.rs:70]().

Sources:
* [crates/ai-client/src/lib.rs:70]()

## mutant/caught/survivor

These terms are used in the context of mutation testing:
*   **Mutant**: A deliberately introduced bug or change in the source code [tools/mutation/README.md:3]().
*   **Caught**: A mutant is "caught" if the mutated code compiles and the relevant test fails, indicating that the test successfully detected the introduced bug [tools/mutation/README.md:4]().
*   **Survivor**: A mutant that is "not caught" (either because it didn't compile or the test still passed). A survivor indicates either a test gap (the test needs to be improved) or a bad mutant (the introduced bug was not meaningful) [tools/mutation/README.md:5]().

Sources:
* [tools/mutation/README.md:3]()
* [tools/mutation/README.md:4]()
* [tools/mutation/README.md:5]()

## loopback rule

The "loopback rule" refers to specific URL validation logic that determines if a given URL points to the local machine (e.g., `localhost` or `127.0.0.1`). This rule is crucial for security, as it dictates whether `http` links are allowed (only if `allow_loopback` is true) and prevents private addresses from being accessed by untrusted links [crates/ai-media/src/url_rules.rs:28-29](). It also influences proxy behavior, ensuring that loopback requests do not use an external proxy [crates/ai-media/src/url_rules.rs:121-123]().

Sources:
* [crates/ai-media/src/url_rules.rs:28-29]()
* [crates/ai-media/src/url_rules.rs:121-123]()

## bounded response

A "bounded response" refers to the practice of limiting the size of data received from external sources, particularly for media downloads. The `MediaStore` ensures that downloaded media bodies are bounded to a maximum size (default 1 GiB) to prevent resource exhaustion or malicious large file transfers [crates/ai-media/src/store.rs:8]().

Sources:
* [crates/ai-media/src/store.rs:8]()

## feature catalogue

The "feature catalogue" (implemented in `craft-ai-features`) is a Wasm-safe collection of AI tools. It describes what each tool is, how it would appear, how it can run on a machine (including model files, their sizes, SHA-256 hashes, sources, and licenses), and what additional components a machine might need. This catalogue is a curated decision and is currently empty in the codebase [docs/STATUS.md:42-43]().

Sources:
* [docs/STATUS.md:42-43]()

## Natural Language to Code Entity Mapping

### Diagram: AI Client Lifecycle

```mermaid
graph TD
    subgraph "Application (Natural Language)"
        A[Declare AI Role] --> B(Check Status)
        B --> C{Is Role Available?}
        C -- Yes --> D(Plan Request)
        C -- No --> E(Show Unavailable Reason)
        D --> F{Needs Consent?}
        F -- Yes --> G(Show Consent Prompt)
        G --> H(Grant Consent)
        F -- No / H --> I(Start Job)
        I --> J(Poll Job Progress)
        J --> K(Receive Finished Job)
    end

    subgraph "Code Entities (craft-ai-client)"
        AiClient_standard[AiClient::standard()]
        Role_struct[Role struct]
        AiClient_status[AiClient::status(&Role)]
        RoleStatus_enum[RoleStatus::Unavailable]
        Request_new[Request::new()]
        AiClient_plan[AiClient::plan(&Role, Request)]
        Plan_struct[Plan struct]
        ConsentLedger_default[ConsentLedger::default()]
        Plan_needs_consent[Plan::needs_consent(&ConsentLedger)]
        ConsentLedger_grant[ConsentLedger::grant(Disclosure)]
        AiClient_start[AiClient::start(&Plan, &ConsentLedger)]
        Job_struct[Job struct]
        Job_poll[Job::poll()]
        Finished_struct[Finished struct]
    end

    A --> Role_struct
    Role_struct --> AiClient_status
    AiClient_status --> RoleStatus_enum
    B --> AiClient_status
    D --> AiClient_plan
    AiClient_plan --> Plan_struct
    F --> Plan_needs_consent
    G --> ConsentLedger_grant
    I --> AiClient_start
    AiClient_start --> Job_struct
    J --> Job_poll
    Job_poll --> Finished_struct
```
Sources:
* [crates/ai-client/src/lib.rs:10-33]()
* [crates/ai-client/src/lib.rs:60]()

### Diagram: Media Persistence Flow

```mermaid
graph TD
    subgraph "Provider Interaction (Natural Language)"
        A[Provider Returns Media Link] --> B(Client Polls Job)
        B --> C(Media Link Detected)
        C --> D(Attempt Local Save)
        D --> E{Save Successful?}
        E -- Yes --> F(Replace Link with File Handle)
        E -- No --> G(Keep Original Link)
        G --> H(Add Notice Event)
        F --> I(Job Continues)
        H --> I
    end

    subgraph "Code Entities (craft-ai-media)"
        Provider_trait[craft_ai_core::Provider trait]
        PersistingProvider_struct[PersistingProvider struct]
        PersistingProvider_poll[PersistingProvider::poll()]
        JobSnapshot_struct[craft_ai_core::JobSnapshot]
        Event_Output[Event::Output]
        Payload_Handle[Payload::Handle]
        PayloadHandle_struct[craft_ai_core::PayloadHandle]
        MediaStore_is_remote[MediaStore::is_remote(&PayloadHandle)]
        MediaStore_save[MediaStore::save(&PayloadHandle)]
        Payload_Handle_file[Payload::Handle (file:)]
        Event_Notice[Event::Notice]
    end

    Provider_trait -- wraps --> PersistingProvider_struct
    PersistingProvider_poll -- calls --> Provider_trait.poll()
    PersistingProvider_poll -- processes --> JobSnapshot_struct
    JobSnapshot_struct -- contains --> Event_Output
    Event_Output -- contains --> Payload_Handle
    Payload_Handle -- is --> PayloadHandle_struct
    PayloadHandle_struct -- checked by --> MediaStore_is_remote
    MediaStore_is_remote -- if remote --> MediaStore_save
    MediaStore_save -- success --> Payload_Handle_file
    MediaStore_save -- failure --> Event_Notice
```
Sources:
* [crates/ai-media/src/lib.rs:38-93]()
* [crates/ai-media/src/lib.rs:73-76]()
* [crates/ai-media/src/lib.rs:81-83]()
* [crates/ai-media/src/store.rs:107-112]()