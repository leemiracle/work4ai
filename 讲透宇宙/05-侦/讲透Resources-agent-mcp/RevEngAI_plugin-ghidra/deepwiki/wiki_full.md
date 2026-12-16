# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java)
- [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java)

</details>



The RevEng.AI Ghidra Plugin integrates the RevEng.AI binary analysis platform directly into the Ghidra reverse engineering suite [README.md:9-14](). It bridges local Ghidra program state with cloud-hosted AI models, enabling features such as binary similarity matching, AI-powered code decompilation, conversational agent assistance, and bidirectional portal synchronization [README.md:33-42]().

## Core Feature Set

The plugin provides a comprehensive toolset for analyzing stripped and unstripped binaries:
* **Binary Similarity & Matching:** Upload binaries to the RevEng.AI portal, compute function embeddings, and perform individual or batch function matching against a global dataset to recover function names and signatures [README.md:35-37, 114-144]().
* **AI Decompilation:** Request natural language explanations, summary tokens, and semantic insights for target functions [README.md:38]().
* **Agent Chat:** Interact with an LLM-powered conversational agent that can query analysis context, rename functions, and re-type symbols directly within the workspace [README.md:39]().
* **Portal Synchronization & Auto-Unstrip:** Pull server-side names, function signatures, and data types from portal analyses, or push local edits upstream [README.md:40-41]().

Sources: [README.md:9-42](), [README.md:114-144]()

## High-Level Architecture and Plugin Layout

The extension is structured around five core Ghidra plugins that share a common package infrastructure and communicate through the centralized `GhidraRevengService` [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java:27-64](). Configuration is persisted locally in `reai.json` or managed via Ghidra tool preferences under the `RevEngAI Options` category [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java:44-55](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java:27-29]().

### Diagram: Feature-to-Code Entity Mapping
This diagram maps the high-level user features of the RevEng.AI plugin to their underlying Ghidra plugin classes and service implementations in the codebase.

```mermaid
graph TD
    UserFeature["User Feature Space"] -->|Binary Analysis| AnalysisManagementPlugin["AnalysisManagementPlugin"]
    UserFeature -->|Similarity & Matching| BinarySimilarityPlugin["BinarySimilarityPlugin"]
    UserFeature -->|Conversational Agent| AgentChatPlugin["AgentChatPlugin"]
    UserFeature -->|API & Credentials| ReaiAPIServicePlugin["ReaiAPIServicePlugin"]
    UserFeature -->|Event Logging| LoggingPlugin["LoggingPlugin"]

    AnalysisManagementPlugin --> GhidraRevengService["GhidraRevengService"]
    BinarySimilarityPlugin --> GhidraRevengService
    AgentChatPlugin --> GhidraRevengService
    ReaiAPIServicePlugin -->|Provides Service| GhidraRevengService

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [README.md:33-42](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java:27-34]()

### Diagram: Configuration and Setup Lifecycle
This diagram illustrates the control flow when initializing API credentials and persistence through `ReaiAPIServicePlugin` and `ReaiPluginPackage`.

```mermaid
graph TD
    Start["Ghidra Tool Launch"] --> Init["ReaiAPIServicePlugin(PluginTool tool)"]
    Init --> CheckConfig["getApiInfoFromConfig()"]
    CheckConfig -->|Found ~/.reai/reai.json| LoadConfig["ApiInfo.fromConfig(DEFAULT_CONFIG_PATH)"]
    CheckConfig -->|Not Found| CheckOptions["getApiInfoFromToolOptions()"]
    CheckOptions -->|Missing| RunWizard["runSetupWizard()"]
    RunWizard --> SetupDialog["SetupWizardManager"]
    SetupDialog --> SaveState["Persist to reai.json & Tool Options"]
    LoadConfig --> BuildService["new GhidraRevengService(apiInfo)"]
    CheckOptions -->|Valid| BuildService
    SaveState --> BuildService
    BuildService --> Register["registerServiceProvided(GhidraRevengService.class)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java:41-64](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java:27-30]()

## Child Pages

For detailed documentation on specific subsystems, refer to the following child pages:
* **[Getting Started and Configuration](#1.1)** — Installation into Ghidra, enabling the five required plugins, setup wizard flow, API key and host configuration, and `reai.json` persistence.
* **[Plugin Architecture and Registration](#1.2)** — Technical details on how the plugins (`ReaiAPIServicePlugin`, `LoggingPlugin`, `AnalysisManagementPlugin`, `BinarySimilarityPlugin`, `AgentChatPlugin`) declare services, handle tool events, and structure package metadata.

Sources: [README.md:43-80](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java:27-34]()

---

# Page: Getting Started and Configuration

# Getting Started and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_scripts/RevEngExamplePostScript.java](ghidra_scripts/RevEngExamplePostScript.java)
- [screenshots/configuration-window.png](screenshots/configuration-window.png)
- [screenshots/plugins-configuration-window.png](screenshots/plugins-configuration-window.png)
- [src/main/java/ai/reveng/toolkit/ghidra/core/models/ReaiConfig.java](src/main/java/ai/reveng/toolkit/ghidra/core/models/ReaiConfig.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/ApiInfo.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/ApiInfo.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/CredentialValidator.java](src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/CredentialValidator.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/SetupWizardManager.java](src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/SetupWizardManager.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/SetupWizardStateKey.java](src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/SetupWizardStateKey.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/panels/UserCredentialsPanel.java](src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/panels/UserCredentialsPanel.java)
- [src/main/resources/images/icon_50.png](src/main/resources/images/icon_50.png)
- [src/test/java/ai/reveng/SetupWizardTest.java](src/test/java/ai/reveng/SetupWizardTest.java)

</details>



## Purpose and Scope
This page details the installation, activation, and initial configuration workflow of the RevEng.AI Ghidra plugin. It covers the setup wizard execution, credential validation mechanics, backend connectivity configuration, and the persistence lifecycle of local configuration files (`reai.json`). 

---

## 1. Extension Installation and Plugin Activation

The RevEng.AI Ghidra toolkit is distributed as a Ghidra extension package. Once loaded into a Ghidra installation directory, the tool registers a plugin package (`ReaiPluginPackage`) that encompasses five core plugins responsible for API communication, logging, analysis management, binary similarity, and conversational agent features.

When a user opens Ghidra for the first time with the extension installed, or when configuration options are uninitialized, the plugin prompts for setup parameters.

*Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/SetupWizardManager.java:13-25]()*

---

## 2. Configuration Data Model and Persistence (`reai.json`)

The plugin stores user configuration in two locations: Ghidra tool options (`PluginTool` options under `ReaiPluginPackage.REAI_OPTIONS_CATEGORY`) and a persistent JSON file located on disk (defaulting to `~/.reai/reai.json` or a path defined by `ReaiPluginPackage.DEFAULT_CONFIG_PATH`).

### Configuration Models
* `ReaiConfig`: The root data model representing plugin settings, containing a nested `PluginSettings` record. Defined in `ai.reveng.toolkit.ghidra.core.models.ReaiConfig` [src/main/java/ai/reveng/toolkit/ghidra/core/models/ReaiConfig.java:3-43]().
* `ApiInfo`: An immutable Java record encapsulating the validated `URI hostURI`, `URI portalURI`, and `String apiKey`. It provides factory methods such as `ApiInfo.fromConfig(Path)` to load settings from disk. Defined in `ai.reveng.toolkit.ghidra.core.services.api.types.ApiInfo` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/ApiInfo.java:12-40]().

### Diagram: Configuration Loading Pipeline
```mermaid
graph TD
    A["UserDiskConfig (~/.reai/reai.json)"] -->|reads via FileReader| B[ReaiConfig]
    B -->|extracts PluginSettings| C[ApiInfo]
    C -->|provides hostURI, portalURI, apiKey| D[TypedApiImplementation]
    D -->|authenticates requests| E[RevEngAIBackendServer]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/models/ReaiConfig.java:3-43](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/ApiInfo.java:12-40]()*

---

## 3. Setup Wizard Flow and Credential Validation

The setup wizard guides the user through providing their API key, API hostname, and Portal hostname. It is managed by `SetupWizardManager` and utilizes `UserCredentialsPanel` for UI input rendering.

### Wizard Components and Lifecycle
1. **`SetupWizardManager`**: Manages the wizard dialog panels, handles completion logic (`doFinish()`), writes options to the Ghidra tool options store, serializes the configuration to disk using Google Gson, and cleans up resources `[src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/SetupWizardManager.java:26-104]()`.
2. **`UserCredentialsPanel`**: Renders text input fields (`tfApiKey`, `tfApiHostname`, `tfPortalHostname`), document listeners to track dirty state, and a validation action button `[src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/panels/UserCredentialsPanel.java:26-188]()`.
3. **`CredentialValidator`**: A functional strategy interface used to test credentials against the backend. Its default implementation (`CredentialValidator.defaultValidator()`) instantiates a `TypedApiImplementation` and executes a lightweight authenticated request (`api.getConfig()`) `[src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/CredentialValidator.java:13-31]()`.

### Diagram: Setup Wizard Lifecycle and Persistence
```mermaid
sequenceDiagram
    participant User as User
    participant Panel as UserCredentialsPanel
    participant Validator as CredentialValidator
    participant Manager as SetupWizardManager
    participant Disk as reai.json

    User->>Panel: Input API Key & Hostnames
    User->>Panel: Click "Validate Credentials"
    Panel->>Validator: validate(ApiInfo)
    Validator->>TypedApiImplementation: getConfig()
    TypedApiImplementation-->>Validator: Success / Exception
    Validator-->>Panel: Validation Result
    User->>Manager: Click "Finish"
    Manager->>PluginTool: Store Options (REAI_OPTIONS_CATEGORY)
    Manager->>Disk: Write Gson ReaiConfig to reai.json
    Manager-->>Panel: dispose()
```
*Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/SetupWizardManager.java:26-104](), [src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/panels/UserCredentialsPanel.java:26-188](), [src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/CredentialValidator.java:13-31]()*

---

## 4. Programmatic Configuration and Headless Execution

In headless or scripted environments (such as Ghidra post-scripts), GUI wizards are bypassed. Services instantiate directly by reading the persisted configuration file from disk.

For example, `RevEngExamplePostScript` illustrates initializing `GhidraRevengService` using `ApiInfo.fromConfig(ReaiPluginPackage.DEFAULT_CONFIG_PATH)`:

```java
var ghidraRevengService = new GhidraRevengService(ApiInfo.fromConfig(ReaiPluginPackage.DEFAULT_CONFIG_PATH));
ghidraRevengService.upload(currentProgram);
```

*Sources: [ghidra_scripts/RevEngExamplePostScript.java:8-19](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/ApiInfo.java:21-40]()*

---

## 5. Integration Testing

The setup wizard behavior is verified via integration tests in `SetupWizardTest`. The test harness injects mock validation strategies (`CredentialValidator`) and temporary file paths to prevent overwriting local user configurations during test execution:

* `testWizardCompletesSuccessfully()`: Simulates filling out text fields, successful validation, clicking finish, and asserting options/file persistence `[src/test/java/ai/reveng/SetupWizardTest.java:23-84]()`.
* `testValidationFailurePreventsFinish()`: Injects a failing validator and ensures the finish button remains disabled `[src/test/java/ai/reveng/SetupWizardTest.java:90-125]`.

*Sources: [src/test/java/ai/reveng/SetupWizardTest.java:23-142]*

---

# Page: Plugin Architecture and Registration

# Plugin Architecture and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisResultsLoaded.java](src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisResultsLoaded.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisStatusChangedEvent.java](src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisStatusChangedEvent.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java](src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java)
- [src/main/java/ai/reveng/toolkit/ghidra/plugins/AgentChatPlugin.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/AgentChatPlugin.java)
- [src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java)
- [src/main/java/ai/reveng/toolkit/ghidra/plugins/LoggingPlugin.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/LoggingPlugin.java)
- [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java)
- [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java)

</details>



## Purpose and Scope
This page details the architectural design, service registration mechanisms, package metadata structure, and event-driven communication protocols used across the RevEng.AI Ghidra plugin suite. It covers how individual plugins (`ReaiAPIServicePlugin`, `LoggingPlugin`, `BinarySimilarityPlugin`, and `AgentChatPlugin`) declare dependencies, provision services, and interact with Ghidra's plugin tool lifecycle.

Sources: `src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java:1-44`()

---

## Package Metadata and Global Organization (`ReaiPluginPackage`)

All RevEng.AI Ghidra plugins are organized under a common package hierarchy rooted in `ReaiPluginPackage` [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java:10-44](). This class extends Ghidra's `PluginPackage` to provide shared UI elements, branding assets, option categories, and configuration defaults.

| Constant | Value / Path | Description |
| :--- | :--- | :--- |
| `NAME` | `"RevEng.AI"` | Top-level package name displayed in the Ghidra plugin manager. |
| `REAI_OPTIONS_CATEGORY` | `"RevEngAI Options"` | Category key for tool-level configuration preferences. |
| `DEFAULT_CONFIG_PATH` | `~/.reai/reai.json` | Default location for persistent API keys and host configurations [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java:29](). |
| `MENU_GROUP_NAME` | `"RevEng.AI"` | Top-level menu group for tool actions. |
| `REVENG_16` | `images/reveng_16.png` | 16x16 icon resource for actions and windows [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java:35](). |

Sources: `src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java:12-43`()

---

## Service Provisioning Architecture

Plugins communicate and share core infrastructure by registering and consuming services via Ghidra's `PluginTool` registry.

### Core Services

1. **`GhidraRevengService`**: Provided by `ReaiAPIServicePlugin`, this service exposes the typed API wrapper (`TypedApiInterface`) for interacting with the RevEng.AI backend [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java:27-34]().
2. **`ReaiLoggingService`**: Provided by `LoggingPlugin`, this service abstracts logging through `ReaiLoggingToConsole`, routing messages to the Ghidra console service [src/main/java/ai/reveng/toolkit/ghidra/plugins/LoggingPlugin.java:13-22]().

```mermaid
Title: "RevEng.AI Service Provisioning Architecture"
graph TD
    subgraph "NaturalLanguageSpace"
        NSAPI["API Service Provisioning"]
        NSLOG["Logging Service Provisioning"]
        NSCONS["Consuming Feature Plugins"]
    end

    subgraph "CodeEntitySpace"
        APIPlugin["ReaiAPIServicePlugin"] -->|"registerServiceProvided"| RevengService["GhidraRevengService"]
        LogPlugin["LoggingPlugin"] -->|"registerServiceProvided"| LogService["ReaiLoggingService"]
        
        SimPlugin["BinarySimilarityPlugin"] -->|"tool.getService"| RevengService
        SimPlugin -->|"tool.getService"| LogService
        ChatPlugin["AgentChatPlugin"] -->|"tool.getService"| RevengService
        ChatPlugin -->|"tool.getService"| LogService
    end

    NSAPI -.-> APIPlugin
    NSLOG -.-> LogPlugin
    NSCONS -.-> SimPlugin
    NSCONS -.-> ChatPlugin
```
Sources: `src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java:27-64`(), `src/main/java/ai/reveng/toolkit/ghidra/plugins/LoggingPlugin.java:13-38`(), `src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:49-57`(), `src/main/java/ai/reveng/toolkit/ghidra/plugins/AgentChatPlugin.java:21-30`()

---

## Plugin Declarations (`@PluginInfo`)

Each plugin uses Ghidra's `@PluginInfo` annotation to declare its metadata, stability status, required services, provided services, and consumed events.

### Plugin Summary Table

| Plugin Class | Status | Provided Services | Required Services | Consumed Events |
| :--- | :--- | :--- | :--- | :--- |
| `ReaiAPIServicePlugin` | `STABLE` | `GhidraRevengService.class` | None | None |
| `LoggingPlugin` | `RELEASED` | `ReaiLoggingService.class` | `ConsoleService.class` | None |
| `BinarySimilarityPlugin` | `RELEASED` | None | `GhidraRevengService.class`, `ProgramManager.class`, `ReaiLoggingService.class` | `RevEngAIAnalysisResultsLoaded.class` |
| `AgentChatPlugin` | `RELEASED` | None | `GhidraRevengService.class`, `ReaiLoggingService.class`, `ProgramManager.class` | None |

Sources: `src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java:27-34`(), `src/main/java/ai/reveng/toolkit/ghidra/plugins/LoggingPlugin.java:13-22`(), `src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:49-57`(), `src/main/java/ai/reveng/toolkit/ghidra/plugins/AgentChatPlugin.java:21-30`()

---

## Event-Driven Communication

Plugins coordinate background execution and UI updates by firing and consuming subclasses of Ghidra's `PluginEvent`.

```mermaid
Title: "Plugin Event Flow and Dispatch"
graph TD
    subgraph "NaturalLanguageSpace"
        EVSTART["Analysis Initiation"]
        EVLOAD["Analysis Results Integration"]
    end

    subgraph "CodeEntitySpace"
        Task["StartAnalysisTask"] -->|"fires"| StatusEvent["RevEngAIAnalysisStatusChangedEvent"]
        SyncService["Analysis Management & Sync"] -->|"fires"| ResultsEvent["RevEngAIAnalysisResultsLoaded"]
        ResultsEvent -->|"consumed by"| SimPlugin["BinarySimilarityPlugin"]
    end

    EVSTART -.-> StatusEvent
    EVLOAD -.-> ResultsEvent
```

### Key Event Types

- **`RevEngAIAnalysisStatusChangedEvent`**: Fired when an analysis transitions through states (e.g., `Queued`, `Running`, `Completed`) or when a binary ID is initially associated with a Ghidra program [src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisStatusChangedEvent.java:8-20]().
- **`RevEngAIAnalysisResultsLoaded`**: Fired after remote analysis results (such as function hashes and function IDs) have been fully reconciled and mapped to Ghidra `Function` objects [src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisResultsLoaded.java:6-10]().

Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisStatusChangedEvent.java:1-54`(), `src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisResultsLoaded.java:1-22`(), `src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java:77-81`()

---

# Page: API Integration Layer

# API Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java)
- [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java](src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java)

</details>



The API Integration Layer provides the abstraction and implementation for communication between the RevEng.AI Ghidra plugin and the RevEng.AI backend portal. It isolates Ghidra-specific UI logic from network operations by offering a strictly typed Java interface (`TypedApiInterface`), a concrete HTTP client wrapper (`TypedApiImplementation`), a rich set of domain records and enums, and comprehensive stubs for testing.

For detailed information, refer to the child pages:
- [TypedApiInterface Contract](#2.1)
- [TypedApiImplementation (HTTP/SDK Client)](#2.2)
- [API Domain Types](#2.3)
- [Mock and Test API Implementations](#2.4)

```mermaid
graph TD
    sub5["Code Entity Space"]
        sub5 --> A[TypedApiInterface]
        sub5 --> B[TypedApiImplementation]
        sub5 --> C[SdkSchemaTest]
        sub5 --> D[AnalysisID]
        sub5 --> E[FunctionID]
        sub5 --> F[BinaryHash]
    sub6["Natural Language Space"]
        sub6 --> G["API Contract"]
        sub6 --> H["HTTP Client"]
        sub6 --> I["Schema Tests"]
        sub6 --> J["Boxed ID Records"]
    G --> A
    H --> B
    I --> C
    J --> D
    J --> E
    J --> F
```
Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:32-46](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:42-106](), [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:18-68]()

---

## 2.1 TypedApiInterface Contract

The `TypedApiInterface` defines the complete API surface exposed to core services. It avoids primitive obsession by enforcing boxed type records (such as `AnalysisID`, `FunctionID`, and `BinaryHash`) for identifiers and parameters. 

For complete details on operation signatures, default methods, and SDK schema validation tests, see [TypedApiInterface Contract](#2.1).

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:32-144](), [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:18-68]()

---

## 2.2 TypedApiImplementation (HTTP/SDK Client)

`TypedApiImplementation` provides the concrete implementation of `TypedApiInterface` utilizing the generated `ai.reveng:sdk` client libraries (`AnalysesCoreApi`, `ConfigApi`, `SearchApi`, etc.). It configures timeouts, User-Agent headers mirroring Ghidra runtime details, and logging interceptors for debugging network traffic.

For endpoint-by-endpoint mappings, pagination limits, timeout configurations, and error handling specifics, see [TypedApiImplementation (HTTP/SDK Client)](#2.2).

```mermaid
graph TD
    sub3["Code Entity Space"]
        sub3 --> A[TypedApiImplementation]
        sub3 --> B[AnalysesCoreApi]
        sub3 --> C[FunctionsCoreApi]
        sub3 --> D[DataTypesApi]
        sub3 --> E[LoggingInterceptor]
    sub4["Natural Language Space"]
        sub4 --> F["HTTP Client Wrapper"]
        sub4 --> G["Core Analysis SDK"]
        sub4 --> H["Functions SDK"]
        sub4 --> I["Data Types SDK"]
        sub4 --> J["Request/Response Logger"]
    F --> A
    G --> B
    H --> C
    I --> D
    J --> E
```
Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:42-106]()

---

## 2.3 API Domain Types

The API integration layer defines several lightweight Java records and enums to represent backend entities safely. These include `AnalysisID`, `FunctionID`, `BinaryHash`, along with higher-level structures like `FunctionInfo`, `FunctionDetails`, `FunctionMatch`, and `AnalysisStatus`.

For a complete catalogue of domain records, helper classes, and custom exceptions, see [API Domain Types](#2.3).

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:34-46]()

---

## 2.4 Mock and Test API Implementations

To facilitate unit and integration testing without requiring a live RevEng.AI backend connection, the plugin supplies mock implementations such as `MockApi` and `UnimplementedAPI`. These stubs allow deterministic test execution for dialogs, windows, and synchronization workflows.

For details on test stubs and test harness integration, see [Mock and Test API Implementations](#2.4).

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:32-144]()

---

# Page: TypedApiInterface Contract

# TypedApiInterface Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java)
- [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/GetAnalysisBasicInfoTest.java](src/test/java/ai/reveng/toolkit/ghidra/core/services/api/GetAnalysisBasicInfoTest.java)
- [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/ListAnalysesForHashTest.java](src/test/java/ai/reveng/toolkit/ghidra/core/services/api/ListAnalysesForHashTest.java)
- [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java](src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java)

</details>



## Purpose and Scope

The `TypedApiInterface` provides the decoupled API contract for communicating with the RevEng.AI backend services. Operating as a pure Java interface [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:21-32](), it intentionally avoids any dependencies on Ghidra-specific classes. It enforces strong typing through boxed ID records (`AnalysisID`, `FunctionID`, `BinaryHash`) [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:27](), ensuring type safety across binary similarity analyses, function signatures, data types, AI decompilation pipelines, and portal searches.

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:21-32]()

---

## Boxed ID Records and Domain Primitives

To prevent primitive obsession and type confusion across network calls, `TypedApiInterface` defines immutable record types representing distinct server-side entities:

*   `AnalysisID(int id)`: Enforces that an integer parameter specifically represents an authorized analysis identifier [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:37-40]().
*   `FunctionID(long value)`: Represents a unique function identifier within the RevEng.AI platform [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:35]().
*   `BinaryHash(String sha256)`: Encapsulates a SHA-256 binary hash, guaranteeing that a corresponding binary artifact exists on the server [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:43-45]().

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:32-45]()

---

## Core Operations and Interface Contract

The interface mirrors RESTful operations offered by the RevEng.AI platform, grouping them by domain functionality. Default method implementations throw `UnsupportedOperationException`, allowing partial stubs or tailored implementations like `TypedApiImplementation` or test mocks.

### Analysis & Search Operations
*   `analyse(AnalysisOptionsBuilder options)`: Initiates a binary analysis task [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:47-49]().
*   `status(AnalysisID analysisID)`: Retrieves the execution status of an ongoing analysis [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:51-53]().
*   `search(BinaryHash hash)`: Queries `/v3/analyses` filtered by binary hash across scopes, handling pagination tokens [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:59-63](); tested extensively in `ListAnalysesForHashTest.java` [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/ListAnalysesForHashTest.java:12-73]().
*   `upload(Path binPath)`: Uploads a binary file for analysis [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:66-68]().

### Function, Signature, and Data Type Operations
*   `getFunctionInfo(AnalysisID analysisID)`: Fetches metadata for all functions in an analysis [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:55-57]().
*   `listFunctionSignatures(List<FunctionID> functionIDs, boolean includeDataTypes)`: Fetches batch signatures and referenced data types [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:73-80]().
*   `listAnalysisDataTypes(AnalysisID analysisID, long offset, long limit)`: Retrieves paged data type catalogues for an analysis [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:82-88]().
*   `getFunctionSignatureHistory(AnalysisID analysisID, FunctionID functionID)`: Retrieves version revision histories for function signatures [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:90-93]().

### AI Decompilation & Token Operations
*   `triggerAIDecompilationForFunctionID(FunctionID functionID)`: Queues AI decompilation [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:95-97]().
*   `pollAIDecompileStatus(FunctionID functionID)`: Polls progress for AI decompilation [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:99-101]().
*   `getAIDecompilationTokens(FunctionID functionID)`: Retrieves the tokenized decompilation view with stable identifiers and override maps [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:111-119]().
*   `applyAIDecompilationOverrides(FunctionID functionID, Map<String, String> overrides)`: Submits variable and type renames keyed by tokens [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:121-127]().

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:47-144](), [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/ListAnalysesForHashTest.java:12-73]()

---

## SDK Schema Validation and Drift Testing

To ensure the generated `ai.reveng:sdk` dependency remains compatible with the plugin's usage expectations, `SdkSchemaTest` runs reflection-based assertions against the classpath [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:18-68]().

```
+---------------------------------------------------------+
|                    SdkSchemaTest                        |
|   (Reflectively inspects ai.reveng:sdk classes/methods) |
+---------------------------------------------------------+
                             |
         +-------------------+-------------------+
         v                                       v
+-----------------------------+         +-----------------------------+
|    installedSdkIsAtLeast    |         |  apiClientsExposeMethods    |
|   (Pins SDK version >= 4.4.0) |         |  (Validates Api client      |
|                             |         |   method signatures)        |
+-----------------------------+         +-----------------------------+
```

*   **Version Pinning**: Asserts that the installed SDK satisfies or exceeds `[4, 4, 0]` [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:20-29]().
*   **API Surface Verification**: Validates presence of client methods across `ConfigApi`, `SearchApi`, `CollectionsApi`, `AnalysesCoreApi`, `FunctionsCoreApi`, `DataTypesApi`, and `FunctionsAiDecompilationApi` [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:31-62]().
*   **Model Accessor Verification**: Confirms required getters and setters on request/response body models (such as `BatchFunctionSignatureEntry`, `CreateAnalysisDataTypesInputBody`, and `AnalysisCreateRequest`) [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:71-120]().

Sources: [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:18-120]()

---

## Architecture Bridges: Natural Language to Code Entity Space

### Bridge 1: API Contract Request Lifecycle

This diagram bridges conceptual analysis requests from users/services to the concrete methods declared in `TypedApiInterface` and executed by `TypedApiImplementation`.

```mermaid
graph TD
    UserQuery[""UserBinarySearchRequest""] -->|Calls| TI[""TypedApiInterface.search(BinaryHash)""]
    TI -->|ImplementedBy| IMPL[""TypedApiImplementation.search()""]
    IMPL -->|InvokesSdk| SDK[""ai.reveng.api.SearchApi.searchBinaries()""]
    SDK -->|HTTPGET| Server[""RevEngAIBackendServer_/v3/analyses""]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class UserQuery,TI,IMPL,SDK,Server default;
```

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:59-63](), [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/ListAnalysesForHashTest.java:35-52]()

### Bridge 2: Type Boxing and Validation Pipeline

This diagram illustrates how raw inputs from Ghidra services are wrapped into typed records before interacting with backend validation and schema checks.

```mermaid
graph TD
    RawInput[""RawIntegerOrStringInput""] -->|EncapsulatedInto| Box[""TypedApiInterface.AnalysisID_or_BinaryHash""]
    Box -->|PassedTo| Contract[""TypedApiInterface_ContractMethods""]
    Contract -->|ValidatedBy| SchemaTest[""ai.reveng.toolkit.ghidra.core.services.api.SdkSchemaTest""]
    SchemaTest -->|AssertsAgainst| SdkModel[""ai.reveng.model_GeneratedModels""]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class RawInput,Box,Contract,SchemaTest,SdkModel default;
```

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:35-45](), [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:71-120]()

---

# Page: TypedApiImplementation (HTTP/SDK Client)

# TypedApiImplementation (HTTP/SDK Client)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/LoggingInterceptor.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/LoggingInterceptor.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java)
- [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/GetFunctionInfoPaginationTest.java](src/test/java/ai/reveng/toolkit/ghidra/core/services/api/GetFunctionInfoPaginationTest.java)

</details>



## Purpose and Scope
The `TypedApiImplementation` class serves as the concrete HTTP and SDK client layer for the RevEng.AI Ghidra plugin. It implements the `TypedApiInterface` contract by wrapping the auto-generated `ai.reveng:sdk` OpenAPI client library (`ai.reveng.api.*` and `ai.reveng.invoker.*`). This page details its client initialization, underlying generated SDK wrappers, pagination limits, timeout configurations, logging interceptors, and error-handling strategies.

Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:42-42`

---

## SDK Client Initialization and Configuration
When instantiated with a base URL and an API key, `TypedApiImplementation` configures the global `ai.reveng.invoker.Configuration` default API client. It sets up custom headers, a Ghidra-specific user agent string, connection timeouts, and authentication mechanisms.

```java
var apiClient = Configuration.getDefaultApiClient();
apiClient.setBasePath(baseUrl);
...
apiClient.setConnectTimeout(5000);
apiClient.setReadTimeout(15000);
apiClient.setWriteTimeout(15000);

ApiKeyAuth APIKey = (ApiKeyAuth) apiClient.getAuthentication("APIKey");
APIKey.setApiKey(apiKey);
```

The user agent string incorporates the Ghidra application name, version, platform, release name, and the plugin version read from the resource file `reai_ghidra_plugin_version.txt`.

### Initialization Architecture

```mermaid
graph TD
    Constructor[""TypedApiImplementation(String baseUrl, String apiKey)""] --> GetClient[""Configuration.getDefaultApiClient()""]
    GetClient --> Version[""ResourceManager.getResourceAsStream(reai_ghidra_plugin_version.txt)""]
    Version --> UserAgent[""apiClient.setUserAgent(userAgent)""]
    UserAgent --> Interceptor[""apiClient.setHttpClient(...addInterceptor(ghidraLogger(false)))""]
    Interceptor --> Timeouts[""apiClient.setConnectTimeout(5000)<br/>apiClient.setReadTimeout(15000)<br/>apiClient.setWriteTimeout(15000)""]
    Timeouts --> Auth[""ApiKeyAuth APIKey = (ApiKeyAuth) apiClient.getAuthentication(APIKey)""]
    Auth --> InstantiateAPIs[""Initialize Core API Wrappers""]
```

Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:64-106`

---

## Generated OpenAPI API Wrappers
`TypedApiImplementation` encapsulates several generated OpenAPI service classes from the `ai.reveng.api` SDK package, routing high-level plugin requests to specific backend endpoints.

| Field Name | SDK Class | Primary Responsibility |
| :--- | :--- | :--- |
| `analysisCoreApi` | `AnalysesCoreApi` | Binary uploads, listing analyses, and analysis lifecycle management [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:52](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:97]() |
| `configApi` | `ConfigApi` | Server configuration retrieval [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:53](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:104]() |
| `searchApi` | `SearchApi` | Function and binary similarity search operations [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:54](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:98]() |
| `collectionsApi` | `CollectionsApi` | Managing collections of binaries/analyses [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:55](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:99]() |
| `functionsCoreApi` | `FunctionsCoreApi` | Fetching function metadata and boundaries [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:56](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:100]() |
| `functionsRenamingHistoryApi` | `FunctionsRenamingHistoryApi` | Tracking function renaming history [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:57](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:101]() |
| `functionsAiDecompilationApi` | `FunctionsAiDecompilationApi` | AI decompilation generation and status checks [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:58](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:102]() |
| `dataTypesApi` | `DataTypesApi` | Server data type management and pushing [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:59](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:103]() |
| `iamUsersApi` | `IamUsersApi` | User identity and access management [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:60](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:105]() |

Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:52-60`, `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:97-105`

---

## Pagination Limits and Strategies
To prevent payload overflow and handle large datasets (such as analyses and function lists), pagination constants and walking strategies are enforced:

* **Analysis Lists (`/v3/analyses`)**: Capped at a page size of `50` (`ANALYSIS_LIST_PAGE_SIZE`), utilizing opaque page tokens to page forward [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:43-44].
* **Function Lists (`/v3/analyses/{id}/functions`)**: Capped at `500` per request (`FUNCTION_LIST_PAGE_SIZE`), as larger values risk HTTP 422 validation rejections [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:46-47].
* **Analysis Scopes**: Requests explicitly specify `ALL_ANALYSIS_SCOPES` (`PRIVATE`, `TEAM`, `PUBLIC`) to prevent the server from defaulting exclusively to `PRIVATE` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:49-50].

### Pagination Flow for Functions

```mermaid
graph TD
    Start[""TypedApiImplementation.getFunctionInfo(AnalysisID)""] --> SetOffset[""offset = 0, limit = 500""]
    SetOffset --> Request[""FunctionsCoreApi.v3ListAnalysesFunctions(offset, limit)""]
    Request --> Accumulate[""Append results to collection""]
    Accumulate --> CheckTotal[""Have we reached total_count or empty page?""]
    CheckTotal -->|No| Advance[""offset += actual_returned_count""]
    Advance --> Request
    CheckTotal -->|Yes| Return[""Return List<FunctionInfo>""]
```

Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:43-50`, `src/test/java/ai/reveng/toolkit/ghidra/core/services/api/GetFunctionInfoPaginationTest.java:20-97`

---

## HTTP Interception and Logging
All outgoing requests pass through `LoggingInterceptor`, which calculates roundtrip latency in milliseconds and formats log entries [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/LoggingInterceptor.java:17-48].

* **Execution Timing**: Measures execution time using `System.nanoTime()` and converts it to milliseconds [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/LoggingInterceptor.java:33-35].
* **Ghidra Integration**: Static factory method `LoggingInterceptor.ghidraLogger(boolean withBody)` routes intercepted messages directly into Ghidra's logging subsystem via `Msg.info()` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/LoggingInterceptor.java:101-107].
* **Body Truncation**: When `withBody` is enabled, request and response bodies are captured for text-based media types (JSON, XML, plain text, HTML, form) and truncated at 2048 characters (`maxBodyLength`) [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/LoggingInterceptor.java:18-26], [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/LoggingInterceptor.java:49-61], [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/LoggingInterceptor.java:96-99].

Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/LoggingInterceptor.java:17-107`, `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:88-88`

---

## Error Handling and API Exceptions
When communicating with the backend, SDK-level `ApiException` instances are intercepted and wrapped or described for user presentation. For instance, search and listing routines catch `ApiException`, extract diagnostic details via `describeApiException(e)`, and rethrow them as unchecked `RuntimeException` instances to align with Ghidra task execution models [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:147-150].

Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:147-150`, `ai.reveng.invoker.ApiException`

---

# Page: API Domain Types

# API Domain Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AnalysisScope.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AnalysisScope.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AnalysisStatus.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AnalysisStatus.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/ApiException.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/ApiException.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionBoundary.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionBoundary.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionDetails.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionDetails.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionInfo.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionInfo.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatch.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatch.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatchWithSignature.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatchWithSignature.java)
- [src/test/java/ai/reveng/SyncMarkingTest.java](src/test/java/ai/reveng/SyncMarkingTest.java)
- [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilderTest.java](src/test/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilderTest.java)

</details>



## Purpose and Scope

This page details the domain models, value objects, records, enums, and exception structures defined within the `ai.reveng.toolkit.ghidra.core.services.api.types` package. These types represent the typed interface contract between Ghidra state and the RevEng.AI backend, shielding internal plugin services from raw JSON structures and underlying transport implementations.

Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/ApiException.java:1-15`()

---

## Boxed Identifiers and Primitives

To prevent type-safety errors (such as confusing an analysis ID integer with a function ID or a binary hash string), the plugin relies on strong boxed record wrappers defined within or alongside the typed interface layer (`TypedApiInterface`).

- **`AnalysisID`**: Represents a unique portal analysis session identifier.
- **`FunctionID`**: Represents an individual function identifier assigned by the backend.
- **`BinaryHash`**: Represents a SHA-256 hash string verifying binary payload identity.

Sources:
- `src/test/java/ai/reveng/SyncMarkingTest.java:27-38`()
- `src/test/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilderTest.java:17-23`()

---

## Analysis and Binary Metadata Enums and Structs

### AnalysisStatus
The `AnalysisStatus` enum models the lifecycle states reported by the backend API. It maps raw wire strings to strongly-typed constants and safely falls back to an `Unknown` state if unrecognised values are returned.

```java
public enum AnalysisStatus {
    Uploaded,
    Queued,
    Processing,
    Complete,
    Error,
    Unknown;
}
```

- **`fromApiValue(String value)`**: Resolves a status string case-insensitively, preventing runtime exceptions on backend protocol additions [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AnalysisStatus.java:25-35]().

### AnalysisScope
The `AnalysisScope` enum governs the visibility or accessibility scope of an analysis task on the portal.

```java
public enum AnalysisScope {
    PRIVATE("PRIVATE"),
    PUBLIC("PUBLIC");
}
```
- **Scope Constants**: Exposes string values matching portal expectations [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AnalysisScope.java:3-11]().

### FunctionBoundary
The `FunctionBoundary` record encapsulates symbol boundary definitions (mangled name, start address, end address, and analysis inclusion flag) when submitting binaries for analysis.

```java
public record FunctionBoundary(
        String function_name_mangled,
        long start,
        long end,
        boolean includeInAnalysis
) {}
```
- **JSON Serialization**: Implements `toJSON()` to transform boundaries into payload objects for `AnalysisOptionsBuilder` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionBoundary.java:16-23]().

Diagram: Domain Mapping of Analysis Options to Payload
```mermaid
graph TD
    A["AnalysisOptionsBuilder"] -->|builds| B["FunctionBoundary"]
    B -->|toJSON| C["JSONObject"]
    C -->|payload| D["AnalysisCreateRequest"]

    subsch "Code Entity Space"
        A
        B
        C
        D
    end
```
Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AnalysisStatus.java:13-36`()
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AnalysisScope.java:3-11`()
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionBoundary.java:5-24`()

---

## Function Information and Matching Domain Objects

### FunctionInfo
The `FunctionInfo` record represents basic function attributes retrieved during analysis polling or listing operations [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionInfo.java:6-13]().
- **`fromJSONObject(JSONObject json)`**: Parses raw JSON API responses into immutable record instances [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionInfo.java:14-22]().

### FunctionDetails
The `FunctionDetails` record models comprehensive metadata for a specific function, bridging SDK response bodies (`FunctionDetailsOutputBody`) with plugin domain types [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionDetails.java:9-17]().
- **`fromServerResponse(...)`**: Maps SDK generator outputs to `FunctionID`, virtual address, size, and demangled names [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionDetails.java:19-28]().

### GhidraFunctionMatch & GhidraFunctionMatchWithSignature
These wrapper records combine backend match responses with local Ghidra database `Function` objects, facilitating stream processing and UI signature attachment [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatch.java:12-25](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatchWithSignature.java:16-20]().

Diagram: Function Match Domain Flow
```mermaid
graph TD
    ServerResponse["FunctionMatch"] -->|combined| GhidraMatch["GhidraFunctionMatch"]
    GhidraFn["Function"] -->|combined| GhidraMatch
    GhidraMatch -->|withSignature| MatchSig["GhidraFunctionMatchWithSignature"]
    SigDataType["FunctionDefinitionDataType"] -->|withSignature| MatchSig

    subsch "Code Entity Space"
        ServerResponse
        GhidraMatch
        GhidraFn
        MatchSig
        SigDataType
    end
```

Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionInfo.java:6-23`()
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionDetails.java:9-29`()
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatch.java:12-26`()
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatchWithSignature.java:16-20`()

---

## Exceptions and Error Handling

### ApiException
`ApiException` serves as the base checked exception class for errors resulting from incorrect usage of the RevEng.AI API or upstream communication failures [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/ApiException.java:3-8]().

- **Fields**: Encapsulates an integer error code (`errorcode`) alongside the standard exception message [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/ApiException.java:9-14]().
- **Subclassing**: Endpoint-specific clients extend this exception to expose granular failure modes for callers [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/ApiException.java:3-8]().

Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/ApiException.java:1-15`()

---

# Page: Mock and Test API Implementations

# Mock and Test API Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/MockApi.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/MockApi.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/UnimplementedAPI.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/UnimplementedAPI.java)
- [src/test/java/ai/reveng/TestableReaiAPIServicePlugin.java](src/test/java/ai/reveng/TestableReaiAPIServicePlugin.java)

</details>



The Mock and Test API Implementations module provides stubbed and test-oriented implementations of the `TypedApiInterface` contract (`src/main/java/ai/reveng/toolkit/ghid/core/services/api/TypedApiInterface.java` - implied). These classes—specifically `MockApi` and `UnimplementedAPI`—allow the Ghidra plugin to execute integration tests, headless environments, and local plugin validation checks without requiring a live connection to a RevEng.AI backend portal.

---

## 1. Role of API Stubs in Testing Architecture

When running automated tests or headless Ghidra instances, initializing a live `TypedApiImplementation` client would require valid network routes, authentication tokens, and a seeded database backend. To decouple tests from network topology, mock APIs intercept network-bound operations and supply deterministic responses, computed local hashes, or silent write acks.

### Natural Language to Code Entity Mapping

The following diagram maps high-level testing concepts (Natural Language Space) directly to the concrete classes and methods in the codebase (Code Entity Space).

```mermaid
graph TD
    A["Headless Test Runner"] --> B["TestableReaiAPIServicePlugin"]
    B --> C["TypedApiInterface"]
    C --> D["MockApi"]
    C --> E["UnimplementedAPI"]
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        B -->|Overrides config & wizard| F["ai.reveng.TestableReaiAPIServicePlugin"]
        D -->|Hardcoded json function list| G["ai.reveng.toolkit.ghidra.core.services.api.mocks.MockApi"]
        E -->|SHA256 & stubbed write paths| H["ai.reveng.toolkit.ghidra.core.services.api.mocks.UnimplementedAPI"]
    end

    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```

*Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/MockApi.java:1-162` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/MockApi.java:1-162](), `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/UnimplementedAPI.java:1-91` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/UnimplementedAPI.java:1-90](), `src/test/java/ai/reveng/TestableReaiAPIServicePlugin.java:1-45` [src/test/java/ai/reveng/TestableReaiAPIServicePlugin.java:1-44]() *

---

## 2. `MockApi`: Legacy Hardcoded Responses

The `MockApi` class implements `TypedApiInterface` with hardcoded fixtures [`src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/MockApi.java:14-162`](). It is marked `@Deprecated` [`src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/MockApi.java:14-14`] but serves legacy test suites that expect a fixed set of analysis records and pre-parsed function payloads.

### Key Behavioral Methods in `MockApi`

| Method Signature | Return Type | Description | Citation |
| :--- | :--- | :--- | :--- |
| `upload(Path binPath)` | `BinaryHash` | Returns a fixed mock SHA-256 hash `b04c1259...` | `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/MockApi.java:17-19]()` |
| `search(BinaryHash hash)` | `List<AnalysisRecordBody>` | Checks against the fixed hash and returns a single mocked analysis record (`analysisId=1234L`) | `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/MockApi.java:23-38]()` |
| `getFunctionInfo(AnalysisID analysisID)` | `List<FunctionInfo>` | Parses an inline JSON string containing 16 mock functions (e.g., `_DT_INIT`, `entry`) and returns instantiated `FunctionInfo` objects | `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/MockApi.java:51-161]()` |

```java
@Override
public BinaryHash upload(Path binPath) throws FileNotFoundException {
    return new BinaryHash("b04c1259718dd16c0ffbd0931aeecf07746775cc2f1cda76e46d51af165f3ba6");
}
```
*Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/MockApi.java:15-19` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/MockApi.java:15-19]()*

---

## 3. `UnimplementedAPI`: Dynamic Stubbing and Write-Path Acceptance

`UnimplementedAPI` provides a more flexible stub implementation for modern integration tests [`src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/UnimplementedAPI.java:21-91`](). Rather than failing on unsupported endpoints or requiring extensive test fixtures, `UnimplementedAPI` computes real local hashes from binary paths, simulates status transitions, and acknowledges write operations silently.

### Key Features of `UnimplementedAPI`

* **Local Hash Computation**: Instead of returning a static hash, `upload(Path binPath)` calculates the actual SHA-256 digest of the file specified by the `Path` argument using `MessageDigest` [`src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/UnimplementedAPI.java:45-56`]().
* **Analysis Status Progression**: Provides `getNextStatus(AnalysisStatus previousStatus)` to simulate the lifecycle of an analysis (`Uploaded` -> `Queued` -> `Processing` -> `Complete`) [`src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/UnimplementedAPI.java:22-32`]().
* **Permissive Write Path**: Methods like `updateFunctionSignature`, `createAnalysisDataTypes`, and `updateAnalysisDataTypes` accept requests without performing network calls, preventing tests from needing stubs for every intermediate schema operation [`src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/UnimplementedAPI.java:65-90`]().

```mermaid
sequenceDiagram
    participant Test as "Test Execution"
    participant API as "UnimplementedAPI"
    participant FS as "FileSystem"

    Test->>API: upload(Path binPath)
    API->>FS: Files.readAllBytes(binPath)
    FS-->>API: byte[] fileData
    API->>API: MessageDigest.getInstance("SHA256")
    API-->>Test: BinaryHash(hexString)
    
    Test->>API: updateFunctionSignature(...)
    Note over API: Accepts payload and<br/>returns silently
    API-->>Test: void (Success)
```
*Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/UnimplementedAPI.java:21-91` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/mocks/UnimplementedAPI.java:21-90]()*

---

## 4. Test Harness Integration: `TestableReaiAPIServicePlugin`

To support testing plugin interactions within Ghidra's framework, `TestableReaiAPIServicePlugin` subclasses `ReaiAPIServicePlugin` to remove external filesystem and modal dialog dependencies [`src/test/java/ai/reveng/TestableReaiAPIServicePlugin.java:15-45`]().

### Configuration and Setup Overrides

* **Config Path Override**: Uses a thread-safe volatile static field `configPathOverride` to direct configuration persistence to temporary test directories rather than user home folders [`src/test/java/ai/reveng/TestableReaiAPIServicePlugin.java:17-38`]().
* **Wizard Suppression**: Overrides `runSetupWizard()` to be a no-op, preventing blocking graphical modal dialogs during automated headless test runs [`src/test/java/ai/reveng/TestableReaiAPIServicePlugin.java:40-44`]().

```java
public class TestableReaiAPIServicePlugin extends ReaiAPIServicePlugin {
    private static volatile Path configPathOverride;

    public static void setConfigPathOverride(Path path) {
        configPathOverride = path;
    }
    // ...
    @Override
    protected void runSetupWizard() {
        // No-op in tests
    }
}
```
*Sources: `src/test/java/ai/reveng/TestableReaiAPIServicePlugin.java:15-44` [src/test/java/ai/reveng/TestableReaiAPIServicePlugin.java:15-44]()*

---

# Page: Core Services and Program State

# Core Services and Program State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java)

</details>



The Core Services and Program State module serves as the primary bridge between Ghidra's internal program representations and the RevEng.AI portal backend analyses. At the center of this layer is `GhidraRevengService`, which translates Ghidra objects (such as `Program`, `Function`, and address spaces) into domain entities understood by the RevEng.AI API, manages local property maps, and coordinates synchronization state between the static analysis workspace and remote portal analyses `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:61-74]()`.

```mermaid
graph TD
    UI["Plugin User Interface"] -->|Invokes Methods| Service["GhidraRevengService"]
    Service -->|Translates to REST| ApiClient["TypedApiImplementation"]
    ApiClient -->|HTTP Requests| Backend["RevEng.AI Portal"]
    Service -->|Persists State| ProgramOptions["Program Options & Property Maps"]

    sub-title["Core Architecture Bridge"]
```
Sources: `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:74-128]()`

---

## 3.1 GhidraRevengService

`GhidraRevengService` is the core orchestrator class that wraps the REST API client and provides high-level operations for registered Ghidra programs (`AnalysedProgram`, `ProgramWithID`, and `FunctionWithID`). It manages internal property maps such as `RevEngAI_FunctionID_Map` to maintain persistent associations between Ghidra functions and remote function IDs, handles signature and data type fetching, and monitors analysis statuses `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:74-128]`.

For complete details on program wrappers, status caching, and signature/data type handling, see [GhidraRevengService](#3.1).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:74-149]()`

---

## 3.2 Synchronisation Services

Synchronization services maintain consistency between local edits made inside the Ghidra disassembler/decompiler and remote analyses hosted on the RevEng.AI portal. Services like `AutoUnstripSyncService` and `LocalEditSyncService` handle polling, name reconciliation, canonicalisation, and prevent infinite update loops using suppression guards such as `pushbackSuppressed` `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:81-88]`.

```mermaid
graph TD
    LocalEdits["Ghidra Local Edits"] -->|Captured By| LocalEditSync["LocalEditSyncService"]
    LocalEditSync -->|Pushes Updates| RevengService["GhidraRevengService"]
    PortalUpdates["Remote Portal Analysis"] -->|Polled By| AutoUnstripSync["AutoUnstripSyncService"]
    AutoUnstripSync -->|Pulls Updates| RevengService
    RevengService -->|Guarded By| Guard["pushbackSuppressed AtomicBoolean"]

    sub-title["Synchronization and State Flow"]
```
Sources: `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:74-88]()`

For details on polling architectures, conflict resolution, and `SyncSummary` semantics, see [Synchronisation Services](#3.2).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:74-88]()`

---

## 3.3 Logging and Utilities

The core layer also provides diagnostic support and utility functions through services like `ReaiLoggingService`, console log consumers, and various helper classes. These utilities standardize logging behavior across plugin components and dispatch plugin-level events to update the UI.

For details on logging configurations, helper utilities, and event management, see [Logging and Utilities](#3.3).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:1-40]()`

---

# Page: GhidraRevengService

# GhidraRevengService

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java)
- [src/test/java/ai/reveng/GhidraRevengServiceTest.java](src/test/java/ai/reveng/GhidraRevengServiceTest.java)

</details>



`GhidraRevengService` acts as the central integration service bridging Ghidra's local program structures (such as `Program`, `Function`, addresses, and property maps) with the RevEng.AI REST API (`TypedApiInterface`) [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:74-74](). It encapsulates domain-specific abstractions like `AnalysedProgram`, `ProgramWithID`, and `FunctionWithID`, handles local property maps for persisting analysis links, manages background analysis polling, and orchestrates signature and data type synchronization.

---

## Service Architecture and State Wrappers

`GhidraRevengService` maintains references to the underlying typed API client (`TypedApiInterface`) and connection metadata (`ApiInfo`) [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:82-83](). All core operations are blocking and designed to be wrapped within Ghidra `Task` monitors when asynchronous execution is required [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:66-66]().

To prevent reactive update loops when applying server-sourced changes locally (such as during pull operations or analysis sync), the service utilizes an atomic boolean guard named `pushbackSuppressed` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:88-88](). This design mirrors the IDA plugin's `analysis_sync_service.is_worker_running()` mechanism [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:88-88]().

```mermaid
graph TD
  sub5["GhidraRevengService"] --> apiInt["TypedApiInterface"]
  apiInt --> typedImpl["TypedApiImplementation"]
  apiInt --> mockApi["MockApi"]
  sub5 --> sigServ["FunctionSignatureService"]
  sub5 --> typeServ["AnalysisDataTypesService"]
  sub5 --> ghidraProg["ghidra.program.model.listing.Program"]
  sub5 --> propMaps["Ghidra Property Maps"]
```
Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:74-137`

---

## Property Maps and Local Persistence

To associate Ghidra database entities with RevEng.AI remote identifiers without modifying the immutable binary file on disk, `GhidraRevengService` uses Ghidra's internal property maps and program options:

* `REAI_FUNCTION_PROP_MAP` (`RevEngAI_FunctionID_Map`): Maps Ghidra function entry point addresses or internal IDs to remote `FunctionID` records [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:75-75]().
* `REAI_FUNCTION_MANGLED_MAP` (`RevEngAI_FunctionMangledNames_Map`): Stores mangled symbol names for reconciliation [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:76-76]().
* `REVENGAI_FUNCTION_TAG` (`REVENGAI_SYNCED`): Marks functions that have been successfully synchronized with the portal [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:77-77]().
* `REVENG_BOOKMARK_TYPE` and `REVENG_BOOKMARK_CATEGORY`: Used for placing analytical bookmarks on synced code entities [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:78-79]().

Local state lookup tests verify that looking up a known program or an analysed program can occur completely network-free using stored program options and property maps [src/test/java/ai/reveng/GhidraRevengServiceTest.java:23-43]().

```mermaid
graph TD
  subGraphCode["Code Entity Space"] -->|"Registers Analysis ID"| progOpts["Program Options"]
  subGraphCode -->|"Maps FunctionID"| funcPropMap["REAI_FUNCTION_PROP_MAP"]
  subGraphCode -->|"Stores Mangled Names"| mangledMap["REAI_FUNCTION_MANGLED_MAP"]
  subGraphCode -->|"Tags Synced Functions"| tagSynced["REVENGAI_FUNCTION_TAG"]
```
Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:75-79`, `src/test/java/ai/reveng/GhidraRevengServiceTest.java:23-43`

---

## Sub-Services: Signatures and Data Types

`GhidraRevengService` delegates specialized domain logic to dedicated sub-services:

* **Function Signatures (`FunctionSignatureService`)**: Accessed via `signatures()`, this service reads function signatures and the dependent data types they reference [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:101-106]().
* **Analysis Data Types (`AnalysisDataTypesService`)**: Accessed via `analysisDataTypes()`, this service retrieves an analysis's data-type catalogue, which owns its isolated `data_type_id` namespace [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:108-114]().
* **Server Data Type Decoder**: `decoderFor(...)` instantiates or retrieves a `ServerDataTypeDecoder` scoped to a specific `AnalysisID` to properly resolve `data_type_id` references within batch function signature entries [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:116-123]().

Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:97-123`

---

## Analysis Registration and Polling

Analyses are attached to Ghidra `Program` instances by registering an `AnalysisID` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:143-145](). The service tracks analysis progression using an internal `statusCache` map keyed by `AnalysisID` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:80-80]().

When registering a finished analysis via `registerFinishedAnalysisForProgram(...)`, the service asserts that the remote `AnalysisStatus` is `Complete` before wrapping the program into an `AnalysedProgram` instance [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:147-151]().

Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:80-80, 143-151`

---

# Page: Synchronisation Services

# Synchronisation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AnalysisScope.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AnalysisScope.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionBoundary.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionBoundary.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/LocalEditSyncService.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/LocalEditSyncService.java)
- [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java)
- [src/test/java/ai/reveng/AutoUnstripSyncTest.java](src/test/java/ai/reveng/AutoUnstripSyncTest.java)
- [src/test/java/ai/reveng/SyncMarkingTest.java](src/test/java/ai/reveng/SyncMarkingTest.java)
- [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilderTest.java](src/test/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilderTest.java)
- [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/NameReconciliationTest.java](src/test/java/ai/reveng/toolkit/ghidra/core/services/api/NameReconciliationTest.java)

</details>



This page documents the synchronisation services responsible for bridging local Ghidra workspace state with remote RevEng.AI portal analyses. The two primary services, `AutoUnstripSyncService` and `LocalEditSyncService`, operate in tandem with core state mechanisms inside `GhidraRevengService` to automate background polling for auto-unstrip processes, push local user modifications back to the backend, handle name canonicalisation and conflict resolution, and report synchronisation metrics via `SyncSummary`.

---

## 1. AutoUnstripSyncService Mechanics

The `AutoUnstripSyncService` monitors the server-side auto-unstrip process after an analysis completes [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:20-29](). Because server-side auto-unstrip routines execute asynchronously immediately following initial binary analysis completion, their results are omitted from the initial pull and require background polling [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:21-24]().

### Polling Lifecycle and Scheduling
Managed by a single-thread daemon scheduled executor (`RevEng.AI-AutoUnstripSync`), the service queries the portal's auto-unstrip status endpoint every 5 seconds (`POLL_INTERVAL_SECONDS`) [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:32-51](). 

The polling workflow is illustrated below, mapping high-level states to internal service routines:

```mermaid
graph TD
    Start["pollAndSync(AnalysedProgram, boolean)"] --> Stop["stopPolling(AnalysisID)"]
    Stop --> Schedule["scheduler.schedule(poll, delaySeconds)"]
    Schedule --> GetStatus["revengService.getAutoUnstripStatus(AnalysisID)"]
    
    GetStatus --> CheckStatus{Status}
    CheckStatus -->|"COMPLETED"| Complete["runSync(AnalysedProgram)"]
    CheckStatus -->|"FAILED"| Fail["announce('auto-unstrip failed', warning=true)"]
    CheckStatus -->|"RUNNING / PENDING"| Wait["schedule(..., POLL_INTERVAL_SECONDS)"]

    Complete --> Sync["revengService.syncAnalysisUpdates(...)"]

    classDef default stroke:#000,fill:#fff;
    class Start,Stop,Schedule,GetStatus,CheckStatus,Complete,Fail,Wait,Sync default;
```
*Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:62-132]()*, [src/test/java/ai/reveng/AutoUnstripSyncTest.java:102-148]()

When status resolves to `COMPLETED`, `AutoUnstripSyncService` executes `runSync`, which invokes `GhidraRevengService#syncAnalysisUpdates(...)` to pull recovered names and data types, updating the Ghidra database and notifying status listeners [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:120-132]().

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:20-143](), [src/test/java/ai/reveng/AutoUnstripSyncTest.java:27-150]()

---

## 2. LocalEditSyncService and Reactive Push-Back

The `LocalEditSyncService` provides reactive push-back of local workspace edits to the RevEng.AI portal [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/LocalEditSyncService.java:31-40](). It registers a `DomainObjectListener` on analysed programs to capture changes such as function renames, signature updates, variable edits, and data type modifications [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/LocalEditSyncService.java:32-101]().

### Event Filtering and Debouncing
To prevent flooding the backend with rapid successive edits (such as typing character-by-character or batch refactoring), `LocalEditSyncService` coalesces updates per function using a debounce interval of 400 milliseconds (`DEBOUNCE_MS`) [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/LocalEditSyncService.java:43-53](). 

Furthermore, push-back is guarded by `GhidraRevengService#isPushbackSuppressed()`. When the plugin applies server-sourced updates locally, pushback suppression ensures that incoming synchronisation changes are not echoed back to the portal as local edits [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/LocalEditSyncService.java:36-40,88-90]().

```mermaid
graph TD
    ProgramEvt["ProgramEvent (SYMBOL_RENAMED / SYMBOL_ADDED / FUNCTION_CHANGED)"] --> Listener["DomainObjectListenerBuilder"]
    Listener --> SuppressCheck{"isPushbackSuppressed()?"}
    
    SuppressCheck -->|Yes| Ignore["Ignore Event"]
    SuppressCheck -->|No| UserCheck{"User-Defined Source?"}
    
    UserCheck -->|No| Ignore
    UserCheck -->|Yes| Schedule["scheduleRename / scheduleTypes (Debounce: 400ms)"]
    
    Schedule --> Push["Push Artifacts to Portal API"]

    classDef default stroke:#000,fill:#fff;
    class ProgramEvt,Listener,SuppressCheck,Ignore,UserCheck,Schedule,Push default;
```
*Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/LocalEditSyncService.java:87-116]()*, [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:101-105]()

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/LocalEditSyncService.java:31-150](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:81-105]()

---

## 3. Name Reconciliation and Canonicalisation

When names are synchronized between Ghidra and the remote portal, naming conflicts or invalid characters must be addressed to ensure compatibility with Ghidra's symbol system.

### Validation and Deduplication Helpers
`GhidraRevengService` provides helper utilities for name canonicalisation and conflict resolution:
* **`isInvalidGhidraName(String name)`**: Rejects `null`, blank, or whitespace-only strings, as well as names containing invalid characters (such as spaces or invalid symbol tokens) [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/NameReconciliationTest.java:29-38]().
* **`deduplicateName(String baseName, Set<String> existingNames)`**: Appends sequential numeric suffixes (e.g., `foo_1`, `foo_2`) to colliding identifiers until a free namespace slot is located within the given `existingNames` set [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/NameReconciliationTest.java:18-26]().

Sources: [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/NameReconciliationTest.java:11-45]()

---

## 4. SyncSummary Semantics

The result of a synchronization pass is summarized via `SyncSummary`, which tracks transactional metrics across portal interactions and local database updates. 

Key metrics tracked by `SyncSummary` include:
* **Names Modified Remotely**: The count of function names pulled and updated from the portal into the local Ghidra listing.
* **Applied Signatures**: The count of function signatures and data types successfully applied to local functions.
* **Pushed Type Sets**: The count of local type definitions and modified data type structures pushed back to the portal storage.

Additionally, synchronised functions are marked in Ghidra via tags (such as `REVENGAI_SYNCED`) and bookmarks under the `RevEng.AI` category to visually denote analysis coverage [src/test/java/ai/reveng/SyncMarkingTest.java:20-71]().

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:120-127](), [src/test/java/ai/reveng/SyncMarkingTest.java:19-76]()

---

# Page: Logging and Utilities

# Logging and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/Utils.java](src/main/java/ai/reveng/toolkit/ghidra/Utils.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisResultsLoaded.java](src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisResultsLoaded.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisStatusChangedEvent.java](src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisStatusChangedEvent.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/logging/ReaiLoggingService.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/logging/ReaiLoggingService.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/logging/ReaiLoggingToConsole.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/logging/ReaiLoggingToConsole.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java](src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java)

</details>



## Purpose and Scope

This section details the logging architecture, utility helper methods, and event broadcasting mechanisms used across the RevEng.AI Ghidra plugin. The logging subsystem decouples plugin components from Ghidra's native UI logging console via the `ReaiLoggingService` interface and its buffered console implementation (`ReaiLoggingToConsole`). Additionally, the `Utils` class provides table column configuration helpers for docking widgets, while core plugin events coordinate state changes and result integrations between independent plugin services.

Sources: 
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/logging/ReaiLoggingService.java:1-10`
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/logging/ReaiLoggingToConsole.java:1-53`
- `src/main/java/ai/reveng/toolkit/ghidra/Utils.java:1-65`

---

## 1. Logging Service Architecture

The plugin defines a clean logging contract through the `ReaiLoggingService` service interface, annotated with Ghidra's `@ServiceInfo` metadata. 

```java
@ServiceInfo(description = "Service for writing plugin messages to the Ghidra console")
public interface ReaiLoggingService {
	public void info(String message);
	public void warn(String message);
	public void error(String message);
}
```
Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/logging/ReaiLoggingService.java:1-10`

### Console Logging Implementation

`ReaiLoggingToConsole` implements `ReaiLoggingService` by routing log messages to Ghidra's `ConsoleService`. To handle initialization timing issues where the console service might not be immediately available when background tasks execute, `ReaiLoggingToConsole` maintains an internal `logBuffer`. 

```mermaid
graph TD
    subgraph "Code Entity Space"
        StartAnalysisTask["StartAnalysisTask"] -->|calls| ReaiLoggingService["ReaiLoggingService"]
        ReaiLoggingToConsole["ReaiLoggingToConsole"] -.implements.-> ReaiLoggingService
        ReaiLoggingToConsole -->|checks state| ConsoleService["ConsoleService"]
    end
    
    subgraph "Natural Language Space"
        TaskExecution["Background Task Execution"] -->|Writes Log| BufferedQueue["Internal logBuffer List"]
        BufferedQueue -->|Flushed when set| GhidraConsole["Ghidra Console Window"]
    end

    StartAnalysisTask ==> TaskExecution
    ReaiLoggingToConsole ==> BufferedQueue
    ConsoleService ==> GhidraConsole
```
Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/logging/ReaiLoggingToConsole.java:9-53`, `src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java:46-82`

If `consoleService` is null when `info()`, `warn()`, or `error()` is invoked, the message is stored in `logBuffer`. Once `setConsoleService(ConsoleService)` is called, all buffered entries are flushed to the console and the buffer is cleared.

Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/services/logging/ReaiLoggingToConsole.java:17-53`

---

## 2. Utility Helpers (`Utils`)

The `Utils` class provides static helper methods to simplify Ghidra UI development, specifically focusing on dynamic table column configuration for Docking tables.

### Table Column Descriptor Injection

Because dynamic table creation in Ghidra requires boilerplate anonymous classes, `Utils.addRowToDescriptor(...)` wraps `AbstractDynamicTableColumn` creation for table column descriptors.

```java
public static <ROW_TYPE, COLUMN_TYPE> void addRowToDescriptor(
        TableColumnDescriptor<ROW_TYPE> descriptor,
        String columnName,
        boolean visible,
        Class<COLUMN_TYPE> columnTypeClass,
        RowObjectAccessor<ROW_TYPE, COLUMN_TYPE> rowObjectAccessor)
```
Sources: `src/main/java/ai/reveng/toolkit/ghidra/Utils.java:14-48`

An overloaded variant defaults the visibility parameter to `true`. The functional interface `RowObjectAccessor` provides a lambda-friendly accessor contract:

```java
@FunctionalInterface
public interface RowObjectAccessor<ROW_TYPE, COLUMN_TYPE> {
    public COLUMN_TYPE access(ROW_TYPE rowObject) throws IllegalArgumentException;
}
```
Sources: `src/main/java/ai/reveng/toolkit/ghidra/Utils.java:60-63`

Sources: `src/main/java/ai/reveng/toolkit/ghidra/Utils.java:1-65`

---

## 3. Plugin Events

Plugin events allow services and UI components to communicate asynchronously within Ghidra's plugin tool architecture.

### RevEngAIAnalysisStatusChangedEvent

Fired whenever a binary ID is associated with a program or analysis status changes (e.g., when an analysis starts, when a stored binary ID is loaded from session state, or when an analysis completes on the backend).

```java
public class RevEngAIAnalysisStatusChangedEvent extends PluginEvent {
    private final AnalysisStatus status;
    private final GhidraRevengService.ProgramWithID programWithID;
    // ...
}
```
Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisStatusChangedEvent.java:21-32`

Note that this event does *not* indicate that analysis results have been loaded into the program workspace (such as function metadata or signatures); for results integration, `RevEngAIAnalysisResultsLoaded` should be used instead.

Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisStatusChangedEvent.java:8-20`

### RevEngAIAnalysisResultsLoaded

Indicates that remote analysis metadata and function identifiers have been fully integrated into the Ghidra program listing (e.g., associating function IDs with Ghidra `Function` objects).

```java
public class RevEngAIAnalysisResultsLoaded extends PluginEvent {
    public static final String NAME = "RevEngAIAnalysisResultsLoaded";
    private final GhidraRevengService.AnalysedProgram programWithBinaryID;
    // ...
}
```
Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisResultsLoaded.java:6-21`

Sources: 
- `src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisStatusChangedEvent.java:1-54`
- `src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisResultsLoaded.java:1-22`

---

## 4. Integration in Background Tasks

Background operations such as `StartAnalysisTask` tie together logging services, API calls, and plugin event broadcasting.

```mermaid
graph TD
    subgraph "Code Entity Space"
        StartAnalysisTask["StartAnalysisTask.run()"] -->|1. Uploads binary| GhidraRevengServiceUpload["GhidraRevengService.upload()"]
        StartAnalysisTask -->|2. Requests analysis| GhidraRevengServiceStart["GhidraRevengService.startAnalysis()"]
        StartAnalysisTask -->|3. Logs success/failure| ReaiLoggingService["ReaiLoggingService"]
        StartAnalysisTask -->|4. Broadcasts event| PluginTool["PluginTool.firePluginEvent()"]
        PluginTool --> RevEngAIAnalysisStatusChangedEvent["RevEngAIAnalysisStatusChangedEvent"]
    end

    subgraph "Natural Language Space"
        BinaryUpload["Upload Binary to Backend"] --> StartAnalysis["Trigger Remote Analysis"]
        StartAnalysis --> LogSuccess["Record Info in Log Service"]
        LogSuccess --> NotifyUI["Notify Listeners of Queued Status"]
    end

    GhidraRevengServiceUpload ==> BinaryUpload
    GhidraRevengServiceStart ==> StartAnalysis
    ReaiLoggingService ==> LogSuccess
    RevEngAIAnalysisStatusChangedEvent ==> NotifyUI
```
Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java:46-82`

When an analysis fails, `StartAnalysisTask` delegates to `describe(Throwable)` to format API exceptions (including HTTP status codes and response bodies) before writing to both the logging service and Ghidra's modal error dialogs.

Sources: `src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java:84-110`

---

# Page: Analysis Management

# Analysis Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java)
- [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java)
- [src/test/java/ai/reveng/AutoUnstripSyncTest.java](src/test/java/ai/reveng/AutoUnstripSyncTest.java)

</details>



This page provides an overview of creating, attaching, detaching, and monitoring RevEng.AI platform analyses directly from Ghidra. The analysis management subsystem coordinates user-initiated workflows such as uploading binaries, configuring analysis options, tracking background progress, and synchronizing recovered metadata (including auto-unstrip results).

As a parent page, this document outlines the high-level architecture and component relationships. For detailed technical implementations, refer to the following child pages:
- [AnalysisManagementPlugin Actions and Lifecycle](#4.1) — Menu actions, program open/close hooks, status events, portal links, detach behaviour.
- [Analysis Creation Options and Recent Analyses](#4.2) — `RevEngAIAnalysisOptionsDialog`, `AnalysisOptionsBuilder`, recent analyses browsing and attaching.
- [Analysis Logs and Progress UI](#4.3) — `AnalysisLogComponent`, `AnalysisLogConsumer` and `StartAnalysisTask` progress reporting.

---

## 4.1 AnalysisManagementPlugin Actions and Lifecycle

The [`AnalysisManagementPlugin`](ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:75-75) acts as the primary orchestrator for user actions and program lifecycle events within Ghidra. Registered as a Ghidra `ProgramPlugin` [`ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:75`]() with `PluginStatus.RELEASED` [`ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:66`]() and consuming `RevEngAIAnalysisStatusChangedEvent` [`ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:72`]() alerts, it injects context-sensitive menu items into the Ghidra tool container.

When a binary program is opened or closed, the plugin evaluates whether an active RevEng.AI analysis is associated with the program workspace. It handles registration hooks, background task triggers, and lifecycle transitions such as detaching local program states from remote portal sessions.

For detailed information on menu hooks, event consumption, and detach behaviors, see [AnalysisManagementPlugin Actions and Lifecycle](#4.1).

```mermaid
graph TD
    User["User"] -->|ClicksMenu| Amp[AnalysisManagementPlugin]
    Amp -->|ChecksProgram| Pmgr[ProgramManager]
    Amp -->|OpensDialog| OptDlg[RevEngAIAnalysisOptionsDialog]
    OptDlg -->|BuildsOptions| Task[StartAnalysisTask]
    Task -->|UpdatesState| RevSvc[GhidraRevengService]
    RevSvc -->|FiresEvent| StatusEvt[RevEngAIAnalysisStatusChangedEvent]
    StatusEvt -->|ConsumedBy| Amp

    subclass DefaultNode fill:none,stroke:none;
```
*Figure 4.1: High-level action and event flow managed by `AnalysisManagementPlugin`.*

**Sources:**
- `src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:50-75`

---

## 4.2 Analysis Creation Options and Recent Analyses

Creating a new analysis or attaching to an existing portal session requires parameter selection, such as architecture configurations, model choices, and embedding options. The plugin uses dialog components like `RevEngAIAnalysisOptionsDialog` and `AnalysisOptionsBuilder` to gather these parameters from the user prior to job submission [ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:134-136]().

Additionally, users can browse recent portal analyses to attach previously completed or running backend jobs to the current Ghidra program session via `RecentAnalysisDialog` [ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:22]().

For detailed coverage of options building, server-backed model population, and recent analysis selection workflows, see [Analysis Creation Options and Recent Analyses](#4.2).

```mermaid
graph TD
    CreateAction["Create New Action"] -->|Invokes| OptDialog[RevEngAIAnalysisOptionsDialog]
    OptDialog -->|FetchesModels| Server[RevEng.AI Server]
    OptDialog -->|ReturnsOptions| OptionsBuilder[AnalysisOptionsBuilder]
    OptionsBuilder -->|ConfiguresTask| StartTask[StartAnalysisTask]
    
    RecentAction["Recent Analyses Action"] -->|Opens| RecentDlg[RecentAnalysisDialog]
    RecentDlg -->|AttachesAnalysis| GhidraRevengSvc[GhidraRevengService]

    subclass DefaultNode fill:none,stroke:none;
```
*Figure 4.2: Interaction topology for analysis creation options and recent analysis browsing.*

**Sources:**
- `src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:126-149`

---

## 4.3 Analysis Logs and Progress UI

Long-running binary uploads and server-side analysis jobs execute in background threads using Ghidra's task infrastructure. The `StartAnalysisTask` coordinates binary packaging and remote submission, while the `AnalysisLogComponent` provides a dedicated console sink for real-time diagnostic output and progress monitoring [ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:98-144]().

Progress reporting and asynchronous notifications are handled via task consumers, status bar updaters, and background auto-unstrip polling services like `AutoUnstripSyncService`, which monitors server completion states and pulls recovered metadata back into the Ghidra database [ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:30-65]().

For detailed breakdowns of progress UI components, log consumers, and polling implementations, see [Analysis Logs and Progress UI](#4.3).

```mermaid
graph TD
    StartTask[StartAnalysisTask] -->|StreamsLogs| LogComp[AnalysisLogComponent]
    StartTask -->|ReportsProgress| TaskMon[TaskMonitor]
    TaskMon -->|UpdatesUI| Tool[PluginTool Status]
    AnalysisComplete[Analysis Completed] -->|Triggers| UnstripSync[AutoUnstripSyncService]
    UnstripSync -->|PollsStatus| Api[TypedApiInterface]
    Api -->|ReturnsComplete| SyncUpdate[GhidraRevengService syncAnalysisUpdates]

    subclass DefaultNode fill:none,stroke:none;
```
*Figure 4.3: Background execution pipeline from analysis task launching to post-completion auto-unstrip synchronization.*

**Sources:**
- `src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:98-148`
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:30-65`

---

# Page: AnalysisManagementPlugin Actions and Lifecycle

# AnalysisManagementPlugin Actions and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java)
- [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java)
- [src/test/java/ai/reveng/AutoUnstripSyncTest.java](src/test/java/ai/reveng/AutoUnstripSyncTest.java)
- [src/test/java/ai/reveng/DetachProgramAssociationTest.java](src/test/java/ai/reveng/DetachProgramAssociationTest.java)

</details>



## Purpose and Scope

The `AnalysisManagementPlugin` acts as the core controller plugin for accessing the RevEng.AI platform within Ghidra [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:50-58](). It subclasses Ghidra's `ProgramPlugin` [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:75]() to manage program-specific actions, lifecycle events, UI component provisioning (such as the `AnalysisLogComponent` [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:80]()), and background synchronization services like `AutoUnstripSyncService` [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:82]() and `LocalEditSyncService` [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:81]().

Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:50-85`()

---

## Plugin Metadata and Registration

The plugin is declared using Ghidra's `@PluginInfo` annotation [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:65-73](). It registers under the `ReaiPluginPackage.NAME` package within the `PluginCategoryNames.COMMON` category [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:67-68](). 

Key metadata attributes include:
- **Status**: `PluginStatus.RELEASED` [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:66]()
- **Required Services**: `OptionsService.class`, `ReaiLoggingService.class`, and `GhidraRevengService.class` [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:71]()
- **Consumed Events**: `RevEngAIAnalysisStatusChangedEvent.class` [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:72]()

Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:65-75`()

---

## Initialization and Lifecycle Hooks

When the plugin is instantiated by the Ghidra `PluginTool`, its `init()` method sets up core UI components, retrieves the singleton `GhidraRevengService`, and initializes background synchronization mechanisms [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:94-109]().

```mermaid
graph TD
    A["PluginTool"] -->|calls constructor| B["AnalysisManagementPlugin.AnalysisManagementPlugin"]
    B -->|invokes| C["AnalysisManagementPlugin.init"]
    C -->|fetches service| D["ReaiLoggingService"]
    C -->|instantiates| E["AnalysisLogComponent"]
    C -->|fetches service| F["GhidraRevengService"]
    C -->|instantiates| G["LocalEditSyncService"]
    C -->|instantiates| H["AutoUnstripSyncService"]
    C -->|registers menu actions| I["AnalysisManagementPlugin.setupActions"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
        G
        H
        I
    end
```
Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:87-109`()

---

## Menu Actions and "Create New" Workflow

The plugin provisions user-facing menu items under the group `RevEng.AI Analysis Management` [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:76] via `setupActions()` [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:111](). 

The **"Create new"** action is governed by an enablement check [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:117-125]():
1. Verifies that a valid program is currently open via `ProgramManager` [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:119-122]().
2. Confirms the program is not already registered as an analyzed program (`revengService.getKnownProgram(currentProgram).isEmpty()`) [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:124]().

When triggered:
- It checks whether Ghidra's auto-analysis has completed (`GhidraProgramUtilities.isAnalyzed(program)`) [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:128]().
- Displays the `RevEngAIAnalysisOptionsDialog` fetched from the server [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:134-135]().
- If options are confirmed, it constructs and launches a `StartAnalysisTask` via `TaskBuilder` in a background thread, displaying progress within the `AnalysisLogComponent` [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:139-148]().

Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:111-150`()

---

## Detach Behavior and Program Associations

Programs associated with RevEng.AI analyses can be disassociated (detached) from within Ghidra. Detachment clears the portal mapping for the active `Program` instance [src/test/java/ai/reveng/DetachProgramAssociationTest.java:16-24]().

As verified in integration tests, invoking `service.removeProgramAssociation(program)` inside a program transaction removes the known program record even if no functions were explicitly marked or modified locally [src/test/java/ai/reveng/DetachProgramAssociationTest.java:20-24]().

Sources:
- `src/test/java/ai/reveng/DetachProgramAssociationTest.java:9-25`()

---

## Status Events and Auto-Unstrip Synchronization

Once an analysis completes on the remote backend, server-side auto-unstrip runs asynchronously to recover function names and data types [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:21-28](). The `AutoUnstripSyncService` polls the auto-unstrip status endpoint and coordinates name reconciliation [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:30-40]().

```mermaid
graph TD
    A["AutoUnstripSyncService.pollAndSync"] -->|schedules thread| B["AutoUnstripSyncService.schedule"]
    B -->|calls| C["AutoUnstripSyncService.poll"]
    C -->|calls API| D["GhidraRevengService.getAutoUnstripStatus"]
    C -->|status is COMPLETED| E["AutoUnstripSyncService.runSync"]
    E -->|syncs updates| F["GhidraRevengService.syncAnalysisUpdates"]
    F -->|updates listing| G["Ghidra Program Listings"]

    subgraph "Code Entity Space"
        A
        B
        C
        D
        E
        F
        G
    end
```
Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:62-132`()
- `src/test/java/ai/reveng/AutoUnstripSyncTest.java:101-115`()

---

# Page: Analysis Creation Options and Recent Analyses

# Analysis Creation Options and Recent Analyses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/analysiscreation/RevEngAIAnalysisOptionsDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/analysiscreation/RevEngAIAnalysisOptionsDialog.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/recentanalyses/RecentAnalysesTableModel.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/recentanalyses/RecentAnalysesTableModel.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/recentanalyses/RecentAnalysisDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/recentanalyses/RecentAnalysisDialog.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilder.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilder.java)
- [src/test/java/ai/reveng/AnalysisOptionsDialogTest.java](src/test/java/ai/reveng/AnalysisOptionsDialogTest.java)

</details>



## Purpose and Scope

This section details the implementation of analysis creation and discovery mechanisms within the RevEng.AI Ghidra plugin. Specifically, it covers the configuration UI provided by `RevEngAIAnalysisOptionsDialog` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/analysiscreation/RevEngAIAnalysisOptionsDialog.java:36-70] and the payload construction utilities implemented in `AnalysisOptionsBuilder` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilder.java:17-25]. Furthermore, it documents the recent analyses browsing workflow via `RecentAnalysisDialog` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/recentanalyses/RecentAnalysisDialog.java:28-47] and `RecentAnalysesTableModel` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/recentanalyses/RecentAnalysesTableModel.java:21-30], which query existing server-side analyses by binary hash and attach them to the active Ghidra program session.

---

## 1. Analysis Configuration and Creation Dialog

The `RevEngAIAnalysisOptionsDialog` class serves as the modal interface for configuring a new binary analysis before submission to the RevEng.AI platform [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/analysiscreation/RevEngAIAnalysisOptionsDialog.java:36-70]. It extends `RevEngDialogComponentProvider` and coordinates asynchronous server configuration checks and user tier resolution [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/analysiscreation/RevEngAIAnalysisOptionsDialog.java:60-70].

### Key Components and UI Elements
* **Analysis Scope Selection**: Radio buttons (`privateScope` and `publicScope`) allow users to set the visibility of the analysis [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/analysiscreation/RevEngAIAnalysisOptionsDialog.java:93-96]. For instance, user tiers such as `ENTHUSIAST` have private scope disabled programmatically [src/test/java/ai/reveng/AnalysisOptionsDialogTest.java:114-135].
* **Architecture Selection**: A drop-down (`architectureComboBox`) specifies instruction set architecture (ISA) overrides such as `Auto`, `x86`, `x86_64`, or `arm` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/analysiscreation/RevEngAIAnalysisOptionsDialog.java:43,120-122].
* **Custom Tags**: A text field (`tagsTextBox`) accepts a comma-separated list of tags to associate with the analysis [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/analysiscreation/RevEngAIAnalysisOptionsDialog.java:42,133-136].
* **Function Selection Table**: A embedded table model (`FunctionSelectionTableModel`) permits fine-grained control over which entry points and function boundaries are included in the analysis payload [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/analysiscreation/RevEngAIAnalysisOptionsDialog.java:49-51,154].

```mermaid
graph TD
    User["User Interaction"] -->|Opens Dialog| Dialog["RevEngAIAnalysisOptionsDialog"]
    Dialog -->|Fetches Tier & Config| Service["GhidraRevengService"]
    Dialog -->|Extracts Selections| Builder["AnalysisOptionsBuilder"]
    Builder -->|Generates Payload| Request["AnalysisCreateRequest"]
    
    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:none
    class Dialog RevEngAIAnalysisOptionsDialog;
    class Service GhidraRevengService;
    class Builder AnalysisOptionsBuilder;
    class Request AnalysisCreateRequest;
```
*Sources: [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/analysiscreation/RevEngAIAnalysisOptionsDialog.java:36-70](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilder.java:115-184]()*, [src/test/java/ai/reveng/AnalysisOptionsDialogTest.java:37-70]()

---

## 2. Analysis Options Builder Pattern

The `AnalysisOptionsBuilder` class encapsulates configuration parameters inside a `JSONObject` and serializes them into strongly-typed SDK request objects (`AnalysisCreateRequest`) [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilder.java:17-25,115-120].

### Payload Construction Flow
1. **Hashing and Metadata**: Binds the executable SHA-256 hash (`TypedApiInterface.BinaryHash`) and file name to the request [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilder.java:38-51,70-72].
2. **Function Boundaries**: Translates Ghidra functions into SDK `FunctionBoundary` entities via `GhidraRevengService.exportFunctionBoundaries` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilder.java:26-36,69-76].
3. **Configuration Flags**: Configures analysis settings such as `skip_capabilities`, `advanced_analysis`, and binary scope (`AnalysisScope`) [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilder.java:43-57,79-82,168-184].

```mermaid
graph TD
    UI["RevEngAIAnalysisOptionsDialog"] -->|Calls Methods| AOB["AnalysisOptionsBuilder"]
    AOB -->|Puts Options| JSON["JSONObject options"]
    AOB -->|Transforms to SDK| ACR["AnalysisCreateRequest"]
    ACR -->|Contains| Config["AnalysisConfig & BinaryConfig"]
    ACR -->|Contains| Syms["Symbols & FunctionBoundaries"]

    sub6["Code Entity Space"]
    style sub6 fill:none,stroke:none
    class AOB AnalysisOptionsBuilder;
    class ACR AnalysisCreateRequest;
    class UI RevEngAIAnalysisOptionsDialog;
```
*Sources: [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/analysiscreation/RevEngAIAnalysisOptionsDialog.java:164-168](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/AnalysisOptionsBuilder.java:17-184]()*

---

## 3. Recent Analyses Browsing and Attaching

When a binary has been previously analyzed on the RevEng.AI platform, users can discover and attach to these existing records using `RecentAnalysisDialog` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/analysiscreation/RevEngAIAnalysisOptionsDialog.java:36-47] and its associated table model `RecentAnalysesTableModel` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/analysiscreation/RevEngAIAnalysisOptionsDialog.java:42,src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/recentanalyses/RecentAnalysesTableModel.java:21-30].

### Table Filtering and Data Loading
`RecentAnalysesTableModel.doLoad` queries the backend via `GhidraRevengService.searchForHash` and applies client-side filters [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/recentanalyses/RecentAnalysesTableModel.java:32-56]:
* **Status Filter**: Discards any analysis whose status is not equal to `AnalysisStatus.Complete` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/recentanalyses/RecentAnalysesTableModel.java:39-43].
* **Base Address Validation**: Ensures the remote analysis base address matches the local Ghidra program's image base offset (`imageBase.getOffset()`) [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/recentanalyses/RecentAnalysesTableModel.java:45-51].

```mermaid
graph TD
    Trigger["User Opens Recent Analyses"] -->|Initializes Table| Dialog["RecentAnalysisDialog"]
    Dialog -->|Constructs Model| Model["RecentAnalysesTableModel"]
    Model -->|Queries Hash| Service["GhidraRevengService"]
    Service -->|Returns Records| Filter["Filter by Status & Base Address"]
    Filter -->|Accumulates Valid Rows| Table["GhidraFilterTable"]
    Table -->|User Picks Analysis| Attach["GhidraRevengService.registerAnalysisForProgram"]
    Attach -->|Fires Event| Event["RevEngAIAnalysisStatusChangedEvent"]

    sub7["Code Entity Space"]
    style sub7 fill:none,stroke:none
    class Dialog RecentAnalysisDialog;
    class Model RecentAnalysesTableModel;
    class Service GhidraRevengService;
    class Table GhidraFilterTable;
    class Event RevEngAIAnalysisStatusChangedEvent;
```
*Sources: [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/recentanalyses/RecentAnalysisDialog.java:28-135](), [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/recentanalyses/RecentAnalysesTableModel.java:21-116]()*, [src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisStatusChangedEvent.java]()

---

# Page: Analysis Logs and Progress UI

# Analysis Logs and Progress UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/misc/AnalysisLogComponent.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/misc/AnalysisLogComponent.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/AnalysisLogConsumer.java](src/main/java/ai/reveng/toolkit/ghidra/core/AnalysisLogConsumer.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisResultsLoaded.java](src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisResultsLoaded.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisStatusChangedEvent.java](src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisStatusChangedEvent.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java](src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java)
- [src/test/java/ai/reveng/PortalAnalysisIntegrationTest.java](src/test/java/ai/reveng/PortalAnalysisIntegrationTest.java)
- [src/test/java/ai/reveng/TestAnalysisLogComponent.java](src/test/java/ai/reveng/TestAnalysisLogComponent.java)

</details>



This page documents the implementation of the analysis progress UI and backend log streaming components in the RevEng.AI Ghidra plugin. It covers `AnalysisLogComponent`, the `AnalysisLogConsumer` contract, and background execution via `StartAnalysisTask`.

## Purpose and Scope

The analysis tracking system bridges asynchronous backend operations (binary upload, analysis queueing, execution, and polling) with Ghidra's user interface. It provides users with real-time feedback through task monitors, console logs, and a dedicated log component viewer (`AnalysisLogComponent`) that tracks remote progress per open program.

---

## 1. Core Components and Architecture

The progress and logging mechanism consists of three main entities:
1. **`StartAnalysisTask`**: A background Ghidra `Task` that handles binary uploading and analysis triggering without locking the Swing UI thread [src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java:19-24]().
2. **`AnalysisLogComponent`**: A `ComponentProviderAdapter` that implements `AnalysisLogConsumer` to display server-side logs and render a `TaskMonitorComponent` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/misc/AnalysisLogComponent.java:22-29]().
3. **`RevEngAIAnalysisStatusChangedEvent`**: A plugin event fired when analysis states transition (e.g., `Queued`, `Processing`, `Complete`, `Error`) [src/main/java/ai/reveng/toolkit/ghidra/core/RevEngAIAnalysisStatusChangedEvent.java:8-16]().

### Component Interaction Flow

```mermaid
graph TD
    A["StartAnalysisTask"] -->|"Upload & Start"| B["GhidraRevengService"]
    B -->|"Fire Status Event"| C["PluginTool"]
    C -->|"RevEngAIAnalysisStatusChangedEvent"| D["AnalysisLogComponent"]
    D -->|"Launch AnalysisMonitoringTask"| E["TaskBuilder"]
    E -->|"waitForFinishedAnalysis"| B
    B -->|"consumeLogs"| D
    D -->|"Update JTextArea"| F["User Interface"]
```
Sources: [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/misc/AnalysisLogComponent.java:83-105](), [src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java:47-82]()

---

## 2. Analysis Log Component & Consumer

### `AnalysisLogConsumer` Interface
The `AnalysisLogConsumer` functional interface decouples log receivers from backend polling routines, allowing services to push log updates directly to registered UI components [src/main/java/ai/reveng/toolkit/ghidra/core/AnalysisLogConsumer.java:5-8]().

```java
public interface AnalysisLogConsumer {
    void consumeLogs(String logs, GhidraRevengService.ProgramWithID programWithID);
}
```
Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/AnalysisLogConsumer.java:5-8]()

### `AnalysisLogComponent` Implementation
`AnalysisLogComponent` extends `ComponentProviderAdapter` and manages logs per open Ghidra `Program` using concurrent maps (`trackedPrograms` and `storedLogs`) [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/misc/AnalysisLogComponent.java:22-28](). 

Key features include:
* **Per-Program State Isolation**: Stores logs independently for each open program tab, updating the active view on program activation [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/misc/AnalysisLogComponent.java:71-81]().
* **Automatic Background Monitoring**: Listens to `RevEngAIAnalysisStatusChangedEvent`. If an analysis is active (not complete or errored), it automatically instantiates an `AnalysisMonitoringTask` via `TaskBuilder` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/misc/AnalysisLogComponent.java:83-103]().
* **Scroll Management**: Automatically pins the vertical scroll bar to the bottom when new log chunks are consumed [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/misc/AnalysisLogComponent.java:60-64]().

```mermaid
classDiagram
    class ComponentProviderAdapter {
        <<Ghidra>>
    }
    class AnalysisLogConsumer {
        <<interface>>
        +consumeLogs(String logs, ProgramWithID programWithID)
    }
    class AnalysisLogComponent {
        -JTextArea textArea
        -TaskMonitorComponent taskMonitorComponent
        -Map~Program, Task~ trackedPrograms
        -Map~Program, String~ storedLogs
        +setLogs(String logs)
        +getTaskMonitor() TaskMonitor
        +programActivated(Program program)
        +processEvent(RevEngAIAnalysisStatusChangedEvent event)
        +consumeLogs(String logs, ProgramWithID programWithID)
    }
    ComponentProviderAdapter <|-- AnalysisLogComponent
    AnalysisLogConsumer <|-- AnalysisLogComponent
```
Sources: [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/misc/AnalysisLogComponent.java:22-115]()

---

## 3. Background Progress Reporting: `StartAnalysisTask`

`StartAnalysisTask` handles binary uploads and analysis initiation asynchronously [src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java:19-24](). It inherits from Ghidra's `Task` framework and updates progress messages via `TaskMonitor` [src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java:47-82]().

### Execution Sequence
1. **Upload Phase**: Calls `reService.upload(program)`, updating monitor message to `"Uploading Binary"` [src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java:50-52]().
2. **Submission Phase**: Calls `reService.startAnalysis(program, options)`, updating monitor message to `"Sending Analysis Request"` [src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java:58-61]().
3. **Event Dispatch**: Fires a `RevEngAIAnalysisStatusChangedEvent` with `AnalysisStatus.Queued` upon successful start [src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java:77-81]().
4. **Error Handling**: Catches `ApiException` and `RuntimeException`, logging failures through `ReaiLoggingService` and displaying modal alerts via `Msg.showError` [src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java:84-97]().

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/tasks/StartAnalysisTask.java:47-110]()

---

## 4. Testing Progress and Log Workflows

Integration tests in `TestAnalysisLogComponent` and `PortalAnalysisIntegrationTest` verify that active analyses correctly register monitoring tasks and transition states correctly [src/test/java/ai/reveng/TestAnalysisLogComponent.java:38-120](), [src/test/java/ai/reveng/PortalAnalysisIntegrationTest.java:40-125]().

```mermaid
sequenceDiagram
    participant Test as TestAnalysisLogComponent
    participant Tool as PluginTool
    participant Component as AnalysisLogComponent
    participant Service as GhidraRevengService

    Test->>Tool: firePluginEvent(RevEngAIAnalysisStatusChangedEvent(Processing))
    Tool->>Component: processEvent(event)
    Component->>Component: Check trackedPrograms map
    Component->>Tool: Launch AnalysisMonitoringTask via TaskBuilder
    Component->>Service: waitForFinishedAnalysis(...)
    Service-->>Component: Analysis Complete
    Component->>Component: Remove program from trackedPrograms
    Component->>Component: Hide TaskMonitorComponent
```
Sources: [src/test/java/ai/reveng/TestAnalysisLogComponent.java:38-120](), [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/misc/AnalysisLogComponent.java:83-140]()

---

# Page: Binary Similarity Features

# Binary Similarity Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java)

</details>



The Binary Similarity Features module provides core code comparison, function matching, AI-assisted decompilation, and similarity-driven auto-renaming capabilities within the RevEng.AI Ghidra plugin. Centered around the `BinarySimilarityPlugin` class (`[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:49-59]()`), this feature set bridges local Ghidra program analyses with RevEng.AI portal intelligence via the `GhidraRevengService` API client.

This page serves as a high-level parent overview of the binary similarity subsystem. Detailed technical breakdowns are maintained in dedicated child pages.

Similarity Feature Subsystem Component Architecture
```mermaid
graph TD
    BSP["BinarySimilarityPlugin"] --> AIDW["AIDecompilationdWindow"]
    BSP --> SFW["SimilarFunctionsWindow"]
    BSP --> BLFMD["BinaryLevelFunctionMatchingDialog"]
    BSP --> FLFMD["FunctionLevelFunctionMatchingDialog"]
    BSP --> GRS["GhidraRevengService"]
```
Sources: `[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:59-67]()`

---

## 5.1 Function Matching Dialogs

The plugin provides comprehensive function matching interfaces built on top of a shared polling and rendering architecture. Users can execute binary-level comparisons using `BinaryLevelFunctionMatchingDialog` (`[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:137-138]()`) or inspect specific functions using function-level subclasses. These dialogs handle similarity filtering, side-by-side assembly diff rendering, and score normalization. 

For detailed technical descriptions of the underlying polling architecture, filters, and diff engines, see [Function Matching Dialogs](#5.1).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:19-21](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:137-138]()`

---

## 5.2 Applying Matches and Renaming

To accelerate reverse engineering, matched functions and signatures can be applied directly to Ghidra's program database. The `SimilarFunctionsWindow` (`[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:61](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:107-108]()`) tracks active locations and surfaces similar functions in real time, while `ApplyMatchCmd` executes batch renaming and signature applications safely within Ghidra transaction boundaries. 

For details on batch renaming execution, command structures, and data classes, see [Applying Matches and Renaming](#5.2).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:61](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:107-108]()`

---

## 5.3 AI Decompilation Window

The `AIDecompilationdWindow` (`[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:60](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:104-105]()`) offers an advanced AI-driven decompilation environment. It coordinates asynchronous job polling via `AIDecompilationStatus`, renders clean decompiled views, supports inline commenting, handles token-level overrides, and captures user feedback ratings. 

For deep technical details on its rendering pipeline and status polling lifecycle, see [AI Decompilation Window](#5.3).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:60](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:104-105]()`

---

## 5.4 Shared UI Components

Various dialogs and windows across the binary similarity feature set leverage a robust collection of reusable UI components. These include generalized selection panels, autocomplete input fields, standardized dialog base classes, and integrated help/about components. 

For documentation on these reusable widgets and UI utilities, see [Shared UI Components](#5.4).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:41-59]()`

---

## Interaction Overview

Plugin Event Flow and Location Tracking
```mermaid
sequenceDiagram
    participant GhidraTool as "PluginTool"
    participant Plugin as "BinarySimilarityPlugin"
    participant API as "GhidraRevengService"
    participant AIWin as "AIDecompilationdWindow"
    participant SimWin as "SimilarFunctionsWindow"

    GhidraTool->>Plugin: "locationChanged(ProgramLocation loc)"
    Plugin->>API: "getAnalysedProgram(program)"
    API-->>Plugin: "Optional<AnalysedProgram>"
    Plugin->>AIWin: "locationChanged(loc)"
    Plugin->>SimWin: "locationChanged(loc)"
```
Sources: `[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:69-91]()`

---

# Page: Function Matching Dialogs

# Function Matching Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AssemblyDiffPanel.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AssemblyDiffPanel.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/BinaryLevelFunctionMatchingDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/BinaryLevelFunctionMatchingDialog.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionMatch.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionMatch.java)
- [src/test/java/ai/reveng/FunctionLevelFunctionMatchingDialogTest.java](src/test/java/ai/reveng/FunctionLevelFunctionMatchingDialogTest.java)

</details>



## Purpose and Scope
This page details the function matching architecture within the RevEng.AI Ghidra plugin. It covers the abstract polling base class (`AbstractFunctionMatchingDialog`), the binary- and function-level specialized subclasses, filtering mechanisms, percentage-based similarity rendering, and the side-by-side assembly diff panel (`AssemblyDiffPanel`).

---

## 1. AbstractFunctionMatchingDialog Architecture and Polling

The `AbstractFunctionMatchingDialog` class extends `RevEngDialogComponentProvider` to provide a generalized, asynchronous worker framework for executing similarity searches against the RevEng.AI backend [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java:32-68](). Because function matching operations involve heavy database lookups and nearest-neighbor calculations on the server, all network operations are offloaded from the Swing Event Dispatch Thread (EDT) to a dedicated background daemon thread.

### Polling Workflow
When a user triggers a similarity search, `startFunctionMatching()` spawns a background thread named `"RevEngAI function matching"` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java:98-109](). The background loop initiates the match job via an abstract `startMatching()` method, then polls the server every 2 seconds (`POLL_INTERVAL_MS = 2000`) using `pollMatchingStatus()` until a terminal state (`COMPLETED` or `FAILED`) is reached [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java:112-146]().

```mermaid
graph TD
    UserAction["User Clicks Match Functions"] --> StartThread["AbstractFunctionMatchingDialog.startFunctionMatching()"]
    StartThread --> SpawnThread["Spawn Daemon Thread: RevEngAI function matching"]
    SpawnThread --> CallStart["AbstractFunctionMatchingDialog.startMatching()"]
    CallStart --> PollLoop{"MatchingProgress status"}
    PollLoop -- "IN_PROGRESS / QUEUED" --> WaitSleep["Thread.sleep(POLL_INTERVAL_MS)"]
    WaitSleep --> CallPoll["AbstractFunctionMatchingDialog.pollMatchingStatus()"]
    CallPoll --> PollLoop
    PollLoop -- "COMPLETED" --> FetchMatches["AbstractFunctionMatchingDialog.fetchMatches()"]
    PollLoop -- "FAILED" --> HandleError["Handle Error Status & Display Message"]
    FetchMatches --> LoadSignatures["Resolve Type Information & Render Table"]

    subgraph "Code Entities"
        StartThread
        SpawnThread
        CallStart
        PollLoop
        WaitSleep
        CallPoll
        FetchMatches
        LoadSignatures
    end
```
**Sources:** `[src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java:64-152]()`

---

## 2. Binary-Level vs. Function-Level Subclasses

`AbstractFunctionMatchingDialog` is specialized into two distinct implementations depending on whether matching is requested for an entire binary analysis or an isolated single function.

### Subclass Comparison

| Subclass | Scope | Request Body Type | Table Selection Mode | Key Methods Overridden |
| :--- | :--- | :--- | :--- | :--- |
| `BinaryLevelFunctionMatchingDialog` | Whole binary | `StartMatchingForAnalysisInputBody` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/BinaryLevelFunctionMatchingDialog.java:23]() | `MULTIPLE_INTERVAL_SELECTION` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/BinaryLevelFunctionMatchingDialog.java:92]() | `startMatching()`, `pollMatchingStatus()`, `fetchMatches()`, `getTableColumnNames()`, `getTableRowData()` |
| `FunctionLevelFunctionMatchingDialog` | Single function | `StartMatchingForFunctionsInputBody` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java:35]() | `SINGLE_SELECTION` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java:103]() | `startMatching()`, `pollMatchingStatus()`, `fetchMatches()`, `getTableColumnNames()`, `getTableRowData()`, `createRenameButtonsPanel()` |

```mermaid
graph TD
    DialogBase["AbstractFunctionMatchingDialog"] --> BinarySub["BinaryLevelFunctionMatchingDialog"]
    DialogBase --> FuncSub["FunctionLevelFunctionMatchingDialog"]

    BinarySub --> ReqBin["StartMatchingForAnalysisInputBody"]
    FuncSub --> ReqFunc["StartMatchingForFunctionsInputBody"]

    subgraph "Code Entities"
        DialogBase
        BinarySub
        FuncSub
        ReqBin
        ReqFunc
    end
```
**Sources:** `[src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java:32-35](), [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/BinaryLevelFunctionMatchingDialog.java:14-48](), [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java:16-61]()`

---

## 3. Filters and Similarity Rendering

Both matching dialogs incorporate multi-faceted filtering options and color-coded table cells to help analysts interpret similarity metrics at a glance.

### Match Filters Construction
Users can scope similarity queries by collections, binary IDs, and debug symbol visibility [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java:62-78](). The `MatchFilters` object is populated dynamically from UI components:
* **Collection Selection**: Extracted via `collectionSelector.getSelectedCollectionIds()` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java:64]().
* **Binary Selection**: Extracted via `binarySelector.getSelectedBinaryIds()` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java:66]().
* **Debug Symbols**: Toggled via `isDebugSymbolsEnabled()` and `isUserSubmittedDebugSymbolsEnabled()` to include `SYSTEM` and `USER` debug types [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java:69-76]().

### Table Formatting and Color Rendering
Results tables format floating-point similarity and confidence values using `PercentageColorCellRenderer` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java:110-113](). Automatic column sorting is configured to sort percentage columns correctly [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java:116](). In binary-level views, entry point virtual addresses are rendered in monospace font [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/BinaryLevelFunctionMatchingDialog.java:98-107]().

**Sources:** `[src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java:62-132](), [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/BinaryLevelFunctionMatchingDialog.java:49-136]()`

---

## 4. Assembly Diff and Side-By-Side Comparison

When a function match row is selected, the dialog updates the `AssemblyDiffPanel` to render a side-by-side assembly comparison [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AssemblyDiffPanel.java:24-70]().

### Implementation Details
* **Text Areas**: Uses `RSyntaxTextArea` configured with `SyntaxConstants.SYNTAX_STYLE_ASSEMBLER_X86` for syntax highlighting [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AssemblyDiffPanel.java:72-76]().
* **Scroll Synchronization**: `setupSynchronizedScrolling()` binds the vertical and horizontal scrollbars of the local and matched assembly scroll panes so that scrolling one pane moves the other in lockstep [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AssemblyDiffPanel.java:83-102]().
* **Background Fetching**: Assembly retrieval is dispatched asynchronously via `AssemblyFetchWorker` to prevent EDT blocking when querying remote disassembly [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AssemblyDiffPanel.java:118-132]().
* **Diff Engine**: Leverages the `com.github.difflib` library (`DiffUtils`) to calculate line-by-line deltas and highlight insertions, deletions, and modifications [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AssemblyDiffPanel.java:7-10]().

**Sources:** `[src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AssemblyDiffPanel.java:24-132]()`

---

# Page: Applying Matches and Renaming

# Applying Matches and Renaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatch.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatch.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatchWithSignature.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatchWithSignature.java)
- [src/test/java/ai/reveng/ApplyMatchCmdTest.java](src/test/java/ai/reveng/ApplyMatchCmdTest.java)
- [src/test/java/ai/reveng/SimilarFunctionsWindowTest.java](src/test/java/ai/reveng/SimilarFunctionsWindowTest.java)

</details>



## Purpose and Scope

This section covers the mechanism for taking similarity match results returned by the RevEng.AI backend and applying them to the local Ghidra workspace. This includes updating function names, applying function signatures, organizing renamed items into structured namespaces, and synchronizing these changes back to the portal. The core components involved are `ApplyMatchCmd`, `SimilarFunctionsWindow`, and the composite records `GhidraFunctionMatch` and `GhidraFunctionMatchWithSignature`.

Sources: 
- `[src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java)`
- `[src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java)`

---

## Match Representation and Data Types

Before matches can be applied, they are wrapped in domain records that bind raw server-side search responses (`FunctionMatch`) to local Ghidra listing structures (`Function` and optional `FunctionDefinitionDataType`).

### `GhidraFunctionMatch` and `GhidraFunctionMatchWithSignature`
- `GhidraFunctionMatch`: Combines a Ghidra `Function` instance with a server `FunctionMatch` record [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatch.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatch.java:12-15). It exposes helper accessors like `nearest_neighbor_id()` and builds signed variants [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatch.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatch.java:18-24).
- `GhidraFunctionMatchWithSignature`: A record holding the local `Function`, the remote `FunctionMatch`, and an optional `FunctionDefinitionDataType` signature [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatchWithSignature.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatchWithSignature.java:16-20).

Sources:
- `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatch.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatch.java)`
- `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatchWithSignature.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/GhidraFunctionMatchWithSignature.java)`

---

## The `ApplyMatchCmd` Command

`ApplyMatchCmd` implements Ghidra's `Command<Program>` interface to centralize product design decisions when applying a match [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java:20-25).

### Validation and Guardrails
Before modifying program state, `shouldApplyMatch()` validates:
1. The function exists and is not user-defined (`SourceType.USER_DEFINED`) to prevent overwriting manual analyst naming [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java:46-50).
2. The function is neither a thunk nor an external function [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java:51-53).
3. Neither mangled nor demangled names contain invalid characters like spaces [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java:54-56).
4. The local function ID boundaries match [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java:57-58).

### Namespace Organization and Transaction Handling
- **Namespaces**: Applied functions are placed under the `RevEng.AI` namespace (or grouped by library name if `includeBinaryNameInNameSpace` is enabled) [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java:71-81).
- **Signatures & Labels**: If a signature is present, `ApplyFunctionSignatureCmd` is invoked; otherwise, `RenameLabelCmd` is used [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java:85-93).
- **Server Sync**: If a `GhidraRevengService` instance is provided, the rename is immediately pushed back to the RevEng.AI backend via the API client [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java:94-102).
- **Transaction Safety**: `applyWithTransaction()` opens a program transaction (`RevEng.AI: Apply Match`), guarantees cleanup in a `finally` block, and prevents transaction leaks even if server communication fails [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java:108-117).

```mermaid
sequenceDiagram
    participant User as "User / UI"
    participant Cmd as "ApplyMatchCmd"
    participant Prog as "Program"
    background as "Ghidra Listing"
    participant Svc as "GhidraRevengService"

    User->>Cmd: "applyWithTransaction()"
    Cmd->>Prog: "startTransaction(\"RevEng.AI: Apply Match\")"
    Cmd->>Cmd: "shouldApplyMatch()"
    alt Valid Match
        Cmd->>Prog: "setParentNamespace(revengMatchNamespace)"
        Cmd->>Prog: "ApplyFunctionSignatureCmd / RenameLabelCmd"
        opt Service Available
            Cmd->>Svc: "renameFunction(originID, name, mangled)"
        end
    end
    Cmd->>Prog: "endTransaction(tID, status)"
```

Sources:
- `[src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java)`
- `[src/test/java/ai/reveng/ApplyMatchCmdTest.java](src/test/java/ai/reveng/ApplyMatchCmdTest.java)`

---

## Batch Renaming and `SimilarFunctionsWindow`

The `SimilarFunctionsWindow` component provides a table of matches on the left and an assembly diff view on the right for the currently selected function [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java:45-55).

### UI Layout & Caching
- **Caching**: Matches are cached in a concurrent map (`matchCache`) keyed by the local `Function` to prevent redundant network calls when navigating back and forth between functions [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java:60-61).
- **Context Actions**: Includes actions like "View Match in Portal" which queries the nearest neighbor ID and opens the browser/portal view [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java:130-149).

Sources:
- `[src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java)`
- `[src/test/java/ai/reveng/SimilarFunctionsWindowTest.java](src/test/java/ai/reveng/SimilarFunctionsWindowTest.java)`

---

## System Mapping: Natural Language Space to Code Entity Space

The following diagram bridges conceptual user-facing actions regarding matching/renaming to their exact code implementations in the plugin architecture.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Apply Match to Function"]
        B["View Match in Portal"]
        C["Batch Rename Functions"]
    end

    subgraph "Code Entity Space"
        D["ApplyMatchCmd.applyTo(Program)"]
        E["ApplyMatchCmd.applyWithTransaction()"]
        F["SimilarFunctionsWindow.openInPortalAction"]
        G["GhidraRevengService.openFunctionInPortal"]
        H["SimilarFunctionsTableModel"]
    end

    A --> D
    A --> E
    B --> F
    F --> G
    C --> H
    C --> D
```

Sources:
- `[src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/cmds/ApplyMatchCmd.java)`
- `[src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/SimilarFunctionsWindow.java)`

---

# Page: AI Decompilation Window

# AI Decompilation Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AIDecompilationStatus.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AIDecompilationStatus.java)
- [src/test/java/ai/reveng/AIDecompilerComponentTest.java](src/test/java/ai/reveng/AIDecompilerComponentTest.java)
- [src/test/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompTokenResolutionTest.java](src/test/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompTokenResolutionTest.java)

</details>



## Purpose and Scope
The `AIDecompilationdWindow` component provider is the primary interface for rendering AI-generated deconstructions of binary functions within the Ghidra plugin framework [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:46-46](). It bridges the RevEng.AI backend's v3 decompilation pipelines with the Ghidra user workspace. 

This page details the component's rendering architecture, asynchronous status polling via `AIDecompilationStatus`, token resolution and override mechanics, inline comment integrations, and feedback rating workflows.

---

## 1. UI Architecture and Rendering Pipeline

`AIDecompilationdWindow` extends Ghidra's `ComponentProviderAdapter` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:46-46]() and embeds an `RSyntaxTextArea` wrapped within an `RTextScrollPane` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:49-50]() to present C-style pseudocode with syntax highlighting. 

The window maintains local state maps to cache compilation outcomes (`cache`) and guard against redundant execution threads (`inFlightDecompilations`) [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:58-63](). A `RenderModel` instance maps displayed lines back to source identifiers for inline comment editing and variable/type renaming [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:68-68]().

```mermaid
graph TD
    subCode["Code Entity Space"]
    subNL["Natural Language Space"]

    subNL -->|"User Selects Function"| A["AIDecompilationdWindow"]
    A -->|"Checks Cache & In-Flight Set"| B["inFlightDecompilations"]
    A -->|"Triggers Poll Request"| C["GhidraRevengService"]
    C -->|"Fetches v3 Pipeline State"| D["AIDecompilationStatus"]
    D -->|"Returns Completed Data"| E["RSyntaxTextArea"]
    E -->|"Maps Line/Identifier"| F["RenderModel"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for the rendering and polling pipeline.*

Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:46-72]()

---

## 2. `AIDecompilationStatus` Polling

The RevEng.AI v3 backend splits decompilation metadata across distinct endpoints (decompilation code, summary generation, predicted function names, and inline comments). The `AIDecompilationStatus` record aggregates these scattered responses into a unified polling model [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AIDecompilationStatus.java:9-21]().

```java
public record AIDecompilationStatus(
        DecompilationData.StatusEnum status,
        @Nullable String decompilation,
        @Nullable String summary,
        @Nullable String predictedFunctionName,
        @Nullable WorkflowProgress.StatusEnum summaryStatus,
        @Nullable WorkflowProgress.StatusEnum inlineCommentsStatus,
        List<InlineCommentEntry> inlineComments,
        @Nullable WorkflowProgress decompilationProgress
) {
    public record InlineCommentEntry(long line, String comment) {}
}
```
[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AIDecompilationStatus.java:22-33]()

Polling tasks coordinate with `GhidraRevengService` to verify that summary workflows reach `COMPLETED` status prior to triggering dependent requests like inline comments retrieval [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AIDecompilationStatus.java:17-21]().

Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AIDecompilationStatus.java` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AIDecompilationStatus.java:9-33]()
- `src/test/java/ai/reveng/AIDecompilerComponentTest.java` [src/test/java/ai/reveng/AIDecompilerComponentTest.java:65-90]()

---

## 3. Token Overrides and Identifier Resolution

To support variable renaming and type overriding, the window extracts identifiers directly from the rendered text using regex patterns (`IDENTIFIER = Pattern.compile("[A-Za-z_]\\w*")`) [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:70-70](). 

Unit tests validate that identifier extraction properly handles complex names containing underscores (such as `__rustc_debug_gdb_scripts_section__`) and truncates correctly at punctuation boundaries (such as `lang_start<()>`) [src/test/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompTokenResolutionTest.java:25-52]().

```mermaid
graph TD
    subCode["Code Entity Space"]
    subNL["Natural Language Space"]

    subNL -->|"Double-Click Token"| A["AIDecompilationdWindow.identifierAt"]
    A -->|"Tokenizes Line"| B["GetTokensResponse"]
    B -->|"Unwraps Metadata"| C["RenderedToken"]
    C -->|"Resolves Overrides"| D["AIDecompilationdWindow.effectiveValues"]
    D -->|"Matches Position"| E["AIDecompilationdWindow.resolveToken"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 2: Natural Language Space to Code Entity Space mapping for token overrides and identifier resolution.*

The resolution engine reconciles user overrides against predicted backend values using `effectiveValues()` and `resolveToken()` [src/test/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompTokenResolutionTest.java:81-140]().

Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:70-70]()
- `src/test/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompTokenResolutionTest.java` [src/test/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompTokenResolutionTest.java:20-158]()

---

## 4. Feedback Ratings and Actions

`AIDecompilationdWindow` registers local docking actions that allow analysts to submit qualitative ratings on decompilation quality [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:78-134](). 

- **Positive Feedback**: Dispatches a `POSITIVE` rating action immediately via background task execution (`sendFeedbackInBackground`) [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:78-87]().
- **Negative Feedback**: Prompts the user via `InputDialog` for descriptive failure details before transmitting a `NEGATIVE` rating payload [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:98-115]().
- **Refresh Action**: Forces a cache invalidation and re-pulls decompilation state for the currently focused function [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:124-134]().

Both feedback mechanisms invoke `service.getApi().aiDecompRating(...)` through `GhidraRevengService` after resolving the active function's internal portal identifier [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:137-160]().

Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:78-160]()

---

# Page: Shared UI Components

# Shared UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [screenshots/ai-decompilation.png](screenshots/ai-decompilation.png)
- [screenshots/binary-function-matching-window.png](screenshots/binary-function-matching-window.png)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/about/AboutDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/about/AboutDialog.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/BinarySelectionPanel.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/BinarySelectionPanel.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/CollectionSelectionPanel.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/CollectionSelectionPanel.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/ItemSelectionPanel.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/ItemSelectionPanel.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/SimpleAutocompleteField.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/SimpleAutocompleteField.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/dialog/RevEngDialogComponentProvider.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/dialog/RevEngDialogComponentProvider.java)
- [src/main/java/docking/wizard/WizardManager.java](src/main/java/docking/wizard/WizardManager.java)

</details>



## Purpose and Scope
This section details the reusable UI components, layout base classes, autocomplete fields, selection panels, and informational dialogs used across the RevEng.AI Ghidra plugin. These components ensure a consistent user experience adhering to Ghidra's docking window framework while handling asynchronous tasks, dynamic search queries, and structured item tagging.

---

## 1. Dialog Base Classes and Standardized Headers

The plugin establishes consistent dialog framing through custom subclasses of Ghidra's docking dialog providers.

### `RevEngDialogComponentProvider`
`RevEngDialogComponentProvider` serves as the base class for modal and non-modal dialogs within the plugin [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/dialog/RevEngDialogComponentProvider.java:10-13](). It provides a standardized title generation method `createTitlePanel(String title)` which loads the plugin icon (`images/icon_50.png`) and builds an etched, padded header containing a bold title label (`GDLabel`) centered horizontally [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/dialog/RevEngDialogComponentProvider.java:15-50]().

### `WizardManager`
For multi-step workflows, `WizardManager` extends Ghidra's `ReusableDialogComponentProvider` and implements `WizardPanelListener` [src/main/java/docking/wizard/WizardManager.java:42-42](). It manages step transition logic, navigation state (`NEXT`, `BACK`, `FINISH`), validation status updates (`validityChanged()`), and container panel sizing [src/main/java/docking/wizard/WizardManager.java:99-195]().

```mermaid
graph TD
    sub54_NatLang1["Ghidra Dialog Framework"] --> sub54_Code1[docking.DialogComponentProvider]
    sub54_Code1 --> sub54_Code2[ai.reveng.toolkit.ghidra.binarysimilarity.ui.dialog.RevEngDialogComponentProvider]
    sub54_Code2 --> sub54_Code3[ai.reveng.toolkit.ghidra.binarysimilarity.ui.about.AboutDialog]
    
    sub54_NatLang2["Wizard Workflow Manager"] --> sub54_Code4[docking.ReusableDialogComponentProvider]
    sub54_Code4 --> sub54_Code5[docking.wizard.WizardManager]
    sub54_Code5 --> sub54_Code6[docking.wizard.WizardPanel]
    
    sub54_Code2 -->|"creates header with icon"| sub54_Code7[resources.ResourceManager.loadImage]
```
*Diagram 1: Dialog Component Hierarchy and Base Classes mapping natural language concepts to exact class implementations.*

Sources: 
- `src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/dialog/RevEngDialogComponentProvider.java`
- `src/main/java/docking/wizard/WizardManager.java`

---

## 2. Autocomplete and Item Selection Panels

Filtering and selecting backend resources (such as binaries or collections) is implemented via a decoupled autocomplete field and a tag-based multi-selection panel.

### `SimpleAutocompleteField`
`SimpleAutocompleteField` encapsulates a `JTextField` combined with a popup suggestion list (`JList`, `JPopupMenu`) [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/SimpleAutocompleteField.java:21-27](). 
* **Debounced Search:** Uses a Swing `Timer` with a `300ms` delay to prevent excessive API calls while typing [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/SimpleAutocompleteField.java:28-31]().
* **Dynamic Loader:** Queries suggestions asynchronously via a `Function<String, CompletableFuture<List<String>>>` contract [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/SimpleAutocompleteField.java:28-28]().
* **Keyboard Navigation:** Intercepts `VK_DOWN`, `VK_UP`, `VK_ENTER`, and `VK_ESCAPE` events to navigate and select list entries [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/SimpleAutocompleteField.java:93-121]().

### `ItemSelectionPanel`, `BinarySelectionPanel`, and `CollectionSelectionPanel`
`ItemSelectionPanel` provides a generic container for multi-item selection with tag rendering [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/ItemSelectionPanel.java:17-23](). Selected items are displayed as removable tag panels inside a scrollable `WrapLayout` container [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/ItemSelectionPanel.java:52-62,107-129]().

Specialized wrappers extend this component for specific domain types:
* `BinarySelectionPanel`: Configures `ItemSelectionPanel` with a `"Binary"` title border and provides `getSelectedBinaryIds()` and `getSelectedBinaryNames()` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/BinarySelectionPanel.java:12-46]().
* `CollectionSelectionPanel`: Configures `ItemSelectionPanel` with a `"Collection"` title border and provides collection-specific ID/name retrieval [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/CollectionSelectionPanel.java:12-46]().

```mermaid
sequenceDiagram
    participant User as User
    participant TextField as ai.reveng.toolkit.ghidra.binarysimilarity.ui.components.SimpleAutocompleteField
    participant Timer as javax.swing.Timer (300ms)
    participant Loader as Function<String, CompletableFuture<List<String>>>
    participant Popup as javax.swing.JPopupMenu

    User->>TextField: Types query characters
    TextField->>Timer: restart()
    Timer->>Loader: apply(query)
    Loader-->>TextField: CompletableFuture<List<String>> results
    TextField->>Popup: update JList model & show suggestions
    User->>TextField: Presses VK_ENTER or clicks suggestion
    TextField->>ItemSelectionPanel: Triggers selection action
```
*Diagram 2: Asynchronous Autocomplete and Selection Data Flow.*

Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/SimpleAutocompleteField.java`
- `src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/ItemSelectionPanel.java`
- `src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/BinarySelectionPanel.java`
- `src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/components/CollectionSelectionPanel.java`

---

## 3. Help and About Dialogs

### `AboutDialog`
`AboutDialog` extends `RevEngDialogComponentProvider` to display plugin version metadata [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/about/AboutDialog.java:17-19](). 
* **Plugin Version Resolution:** Attempts to read `reai_ghidra_plugin_version.txt` from resources via `ResourceManager.getResourceAsStream()`. If absent (e.g., in a local development build), it gracefully falls back to `"unknown"` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/about/AboutDialog.java:25-40]().
* **SDK Version Resolution:** Directly references `ai.reveng.invoker.Configuration.VERSION` to display the underlying RevEng.AI SDK build version [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/about/AboutDialog.java:71-74]().

Sources:
- `src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/about/AboutDialog.java`
- `src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/dialog/RevEngDialogComponentProvider.java`

---

# Page: Agent Chat

# Agent Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java](src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java)
- [src/test/java/ai/reveng/AgentChatWindowTest.java](src/test/java/ai/reveng/AgentChatWindowTest.java)

</details>



The Agent Chat module provides an interactive, conversational AI interface embedded directly within Ghidra. It bridges natural language queries with binary analysis contexts, allowing users to ask questions about functions, request AI-driven refactoring or renames, and execute automated tool calls against the active Ghidra program. 

The architecture follows a strict Model-View-Controller (MVC) pattern, decoupling conversation state management, network streaming services, and the Ghidra dockable UI window.

Sources: [`src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:44-50`](), [`src/test/java/ai/reveng/AgentChatWindowTest.java:36-81`]()

---

## High-Level Architecture

The Agent Chat subsystem is partitioned into three principal layers:
1. **Model Layer**: Immutable state containers, message types, and Server-Sent Events (SSE) stream parsers.
2. **Service Layer**: Backend communication contracts and asynchronous execution handlers.
3. **UI and Rendering Layer**: Dockable panel windows, controllers, and HTML/Markdown transcript renderers.

Title: Agent Chat MVC and Pipeline Flow
```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserQuery["User Prompt / Query"]
    end

    subgraph Controller_And_UI ["UI & Controller Layer"]
        Window["AgentChatWindow"]
        Controller["ChatController"]
    end

    subgraph Service_Layer ["Service Layer"]
        Service["ChatService / ConversationsApiChatService"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        ChatState["ChatState & ChatReducer"]
        GhidraProgram["Ghidra Program & Functions"]
    end

    UserQuery -->|Input text| Window
    Window -->|Dispatches actions| Controller
    Controller -->|Invokes API| Service
    Service -->|Streams events| Controller
    Controller -->|Updates| ChatState
    ChatState -->|Renders transcript| Window
    Controller -->|Applies renames/jumps| GhidraProgram
```
Sources: [`src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:44-84`](), [`src/test/java/ai/reveng/AgentChatWindowTest.java:36-116`]()

---

## 6.1 Chat State Model and SSE Streaming

The chat state architecture manages immutable snapshots of conversation history, active tool confirmations, and streaming token chunks received over Server-Sent Events (SSE). Incoming raw byte streams from the RevEng.AI backend are normalized into discrete event types and processed through pure reducer functions to update the active transcript state.

For details, see [Chat State Model and SSE Streaming](#6.1).

Sources: [`src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:3-7`]()

---

## 6.2 Chat Service Layer

The chat service layer abstracts communication with the RevEng.AI conversation endpoints. It defines a clean API contract for creating conversations, posting user messages, streaming responses, and managing tool execution approvals.

For details, see [Chat Service Layer](#6.2).

Sources: [`src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:9-10`]()

---

## 6.3 Chat UI and Rendering

The user interface is anchored by `AgentChatWindow`, a dockable Ghidra component adapter implementing `ChatView`. It maintains background worker threads for asynchronous communication, coordinates rendering updates through `ChatController`, and handles rich HTML/Markdown transcript rendering along with interactive link resolution.

For details, see [Chat UI and Rendering](#6.3).

Title: Agent Chat Tool Execution and Code Entity Mapping
```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        AgentResponse["Agent Tool Call (rename / analysis)"]
    end

    subgraph UI_And_Controller ["UI & Controller Layer"]
        ChatWin["AgentChatWindow"]
        ConfirmBar["Confirm Bar UI"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        ApplyRenames["AgentChatWindow.applyRenames"]
        GhidraListing["Ghidra Listing & Functions"]
    end

    AgentResponse -->|Triggers confirm| ConfirmBar
    ConfirmBar -->|User approves| ChatWin
    ChatWin -->|Calls static helper| ApplyRenames
    ApplyRenames -->|Updates program symbols| GhidraListing
```
Sources: [`src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:50-84`](), [`src/test/java/ai/reveng/AgentChatWindowTest.java:118-157`]()

---

# Page: Chat State Model and SSE Streaming

# Chat State Model and SSE Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatEvent.java](src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatEvent.java)
- [src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatItem.java](src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatItem.java)
- [src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatReducer.java](src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatReducer.java)
- [src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatState.java](src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatState.java)
- [src/main/java/ai/reveng/toolkit/ghidra/chat/model/Conversations.java](src/main/java/ai/reveng/toolkit/ghidra/chat/model/Conversations.java)
- [src/main/java/ai/reveng/toolkit/ghidra/chat/model/SseParser.java](src/main/java/ai/reveng/toolkit/ghidra/chat/model/SseParser.java)

</details>



## Purpose and Scope

This page documents the chat state model, Server-Sent-Events (SSE) parsing, and pure state reduction logic for the Agent Chat feature within the RevEng.AI Ghidra plugin. The architecture maintains a strict separation of concerns by keeping core data models, parsing routines, and state reduction logic entirely free of Ghidra and SDK dependencies, allowing them to be fully unit-tested in isolation.

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatEvent.java:1-173]`, `[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatReducer.java:1-68]`, `[src/main/java/ai/reveng/toolkit/ghidra/chat/model/SseParser.java:1-82]()`

---

## 1. SSE Parsing and Frame Normalisation (`SseParser` & `ChatEvent`)

The agent chat backend streams incremental updates using Server-Sent-Events (SSE). The parsing layer reads raw text streams and normalizes them into structured domain events.

*   `SseParser`: Provides line-based SSE frame parsing (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/SseParser.java:18-50]()`). It inspects `data:` lines (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/SseParser.java:52-72]()`), skips `[DONE]` sentinels and empty frames, and delegates frame construction to `eventFromFrame` (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/SseParser.java:74-82]()`). Cooperative cancellation is supported via a `BooleanSupplier stop` poll between lines.
*   `ChatEvent`: Acts as a flattened superset record containing fields for all possible backend event types (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatEvent.java:14-27]()`). It includes an integer-to-string mapping for 17 distinct event types (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatEvent.java:34-51]()`) and defines terminal events (`RUN_FINISHED`, `RUN_ERROR`, `RUN_CANCELLED`) (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatEvent.java:53]()`).
*   `ChatEvent.normalize`: Transforms raw wire JSON payloads into structured `ChatEvent` instances, extracting entity updates and function references safely (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatEvent.java:73-109]()`).

### Diagram: SSE Stream Processing Pipeline

```mermaid
graph TD
    RawStream["RawByteStream"] --> SseParser["ai.reveng.toolkit.ghidra.chat.model.SseParser.parse"]
    SseParser --> LineCheck["ai.reveng.toolkit.ghidra.chat.model.SseParser.parseDataLine"]
    LineCheck --> FrameDecode["ai.reveng.toolkit.ghidra.chat.model.SseParser.eventFromFrame"]
    FrameDecode --> TypeResolve["ai.reveng.toolkit.ghidra.chat.model.ChatEvent.resolveType"]
    TypeResolve --> Normalize["ai.reveng.toolkit.ghidra.chat.model.ChatEvent.normalize"]
    Normalize --> Sink["Consumer<ChatEvent> sink"]
    
    sub5["Terminal Check"] --> Sink
    Sink --> TerminalCheck["ai.reveng.toolkit.ghidra.chat.model.ChatEvent.TERMINAL_EVENTS"]
```

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatEvent.java:1-173]`, `[src/main/java/ai/reveng/toolkit/ghidra/chat/model/SseParser.java:1-82]()`

---

## 2. Immutable State and Transcript DTOs (`ChatState`, `ChatItem`, `Conversations`)

The chat user interface relies on immutable data structures to represent transcript items, conversation metadata, and window state.

*   `ChatState`: Represents the immutable UI state of the chat panel, containing transcript items, conversation title, run status (`idle`, `running`, `error`), and error details (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatState.java:11-18]()`).
*   `ChatItem`: A sealed interface defining discriminated transcript items (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatItem.java:10-12]()`). Permitted implementations include:
    *   `UserMessage`: User input text (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatItem.java:16]()`).
    *   `AssistantMessage`: Streaming or completed model response content (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatItem.java:18]()`).
    *   `ToolCall`: Agent tool invocation tracking with function reference targets (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatItem.java:23-24]()`).
    *   `Step`: Execution progress step (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatItem.java:26]()`).
    *   `ToolConfirmation`: Pending user confirmation prompt for sensitive tool executions (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatItem.java:28]()`).
    *   `ContextCompacted`: Context window compaction marker (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatItem.java:30]()`).
*   `Conversations`: Container for plain DTOs used in history retrieval and context passing, such as `ConversationContext`, `ConversationSummary`, and `ConversationReplay` (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/Conversations.java:9-43]()`).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatItem.java:1-31]`, `[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatState.java:1-18]`, `[src/main/java/ai/reveng/toolkit/ghidra/chat/model/Conversations.java:1-43]()`

---

## 3. State Reduction Engine (`ChatReducer`)

`ChatReducer` implements a pure state machine pattern inspired by frontend state reducers (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatReducer.java:19-24]()`).

*   `ChatAction`: Sealed interface representing actions that drive state transitions, including `SendMessage`, `Cancel`, `ConfirmTool`, `EventAction`, `ApiError`, and `Reset` (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatReducer.java:29-46]()`).
*   `reduce`: Evaluates incoming actions against the current `ChatState` to produce a new immutable `ChatState` (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatReducer.java:48-68]()`).
*   `reduceEvent`: Dispatches normalization logic based on `ChatEvent.type()`, handling incremental text deltas, tool call states, and step lifecycles (`[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatReducer.java:70-113]()`).

### Diagram: State Machine Reduction & Action Dispatch

```mermaid
graph TD
    Action["ChatReducer.ChatAction"] --> Reducer["ai.reveng.toolkit.ghidra.chat.model.ChatReducer.reduce"]
    
    Reducer --> SendAction["SendMessage"]
    Reducer --> CancelAction["Cancel"]
    Reducer --> ConfirmAction["ConfirmTool"]
    Reducer --> ErrorAction["ApiError"]
    Reducer --> EventAct["EventAction"]
    
    EventAct --> EventRouter["ai.reveng.toolkit.ghidra.chat.model.ChatReducer.reduceEvent"]
    
    EventRouter --> RunStart["RUN_STARTED / RUN_FINISHED"]
    EventRouter --> TextDelta["TEXT_MESSAGE_CONTENT"]
    EventRouter --> ToolLife["TOOL_CALL_START / TOOL_CALL_RESULT"]
    
    SendAction --> NewState["ai.reveng.toolkit.ghidra.chat.model.ChatState"]
    TextDelta --> NewState
    ToolLife --> NewState
```

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatReducer.java:1-252]()`

---

# Page: Chat Service Layer

# Chat Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatService.java](src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatService.java)
- [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatServiceException.java](src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatServiceException.java)
- [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java](src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java)

</details>



The chat service layer provides the network lifecycle abstraction for the Agent Chat feature within the RevEng.AI Ghidra plugin. It acts as the bridge between the chat controllers/UI components and the RevEng.AI backend conversations API, wrapping HTTP requests, payload serialization, Server-Sent Events (SSE) streaming, and error mapping into a testable interface.

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatService.java:12-17]()`

---

## 1. The `ChatService` Contract

The `ChatService` interface defines the complete network protocol surface required for conversational agent interactions. By programming against this interface, controllers and UI views can be tested using mock implementations without requiring a live backend connection.

The contract exposes methods for:
- Creating conversations: `createConversation(ConversationContext context, String title)` `[src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatService.java:20-21]()`.
- Sending messages: `sendMessage(String conversationId, String content, ConversationContext context)` `[src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatService.java:23-24]()`.
- Tool confirmation and run management: `confirmTool(String conversationId, boolean approved)`, `cancelRun(String conversationId)` `[src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatService.java:26-30]()`.
- History browsing and replay: `listConversations()`, `getConversation(String conversationId)` `[src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatService.java:32-36]()`.
- Streaming SSE events: `stream(String conversationId, Long lastEventId, BooleanSupplier isCancelled, Consumer<ChatEvent> onEvent)`, and `closeActiveStream()` `[src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatService.java:38-46]()`.

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatService.java:18-47]()`

---

## 2. `ConversationsApiChatService` Implementation

`ConversationsApiChatService` is the primary production implementation of `ChatService`, backed by the generated SDK's `ConversationsApi` client [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java:32-38](). 

### Client Configuration and Pooling

To handle both short-lived REST queries and long-running SSE streams, the service manages two distinct client configurations:
1. **Short Calls (`shortCallApi`)**: Reuses the shared, pre-authenticated `Configuration.getDefaultApiClient()` for operations such as listing conversations, creating sessions, and posting messages [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java:44-46]().
2. **Streaming Calls (`streamingApi`)**: Clones the default API client and constructs a dedicated `okhttp3.OkHttpClient` instance configured with an extended read timeout (`STREAM_READ_TIMEOUT_MINUTES = 5`) [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java:48-61](). This prevents the default 15-second read timeout from prematurely terminating active agent execution streams [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java:33-37]().

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java:38-61]()`

---

## 3. Error Handling and Resilience

Network failures and protocol-specific error codes are encapsulated via `ChatServiceException`, providing descriptive, user-facing error messages [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatServiceException.java:3-12]().

The implementation intercepts SDK `ApiException` instances and applies intelligent fallback policies:
- **Conflict Handling (HTTP 409)**: When sending a message to a conversation where an agent run is already in progress, a `409` status is intercepted and treated as a successful no-op to prevent UI disruption [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java:81-86]().
- **Not Found Handling (HTTP 404)**: During tool confirmation (`confirmTool`) or run cancellation (`cancelRun`), a `404` status is safely ignored in case the resource has already expired or terminated [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java:95-97](), `[src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java:107-109]().
- **Stream Management**: Active stream calls are tracked via a volatile `okhttp3.Call activeStreamCall` reference [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java:42](), allowing `closeActiveStream()` to abort blocking reads across threads when user cancellation is requested.

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatServiceException.java:1-12](), [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java:63-164]()`

---

## 4. Architecture and Data Flow

### Chat Request and Event Streaming Architecture

```mermaid
graph TD
    UI["ChatController / UI"] -->|Calls Methods| CS["ChatService Interface"]
    CS -->|Implemented By| CACS["ConversationsApiChatService"]
    CACS -->|Short Requests| CA["ConversationsApi"]
    CACS -->|Long-Running SSE| SA["streamingApi Client"]
    CA -->|HTTP REST| BE["RevEng.AI Backend"]
    SA -->|HTTP SSE Stream| BE
    SA -->|Raw Byte Stream| BR["BufferedReader"]
    BR -->|Parse Stream| SP["SseParser"]
    SP -->|Normalized Events| CE["ChatEvent Consumer"]
    CE -->|Update Model| UI
```
Sources: `[src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatService.java:18-47](), [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java:38-164]()`

### Bridging Natural Language Space to Code Entity Space

```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Interaction Space"]
        Prompt["User Prompt / Query"]
        AgentResponse["Agent Response Stream"]
        ToolApproval["Tool Execution Approval"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ChatSvc["ai.reveng.toolkit.ghidra.chat.service.ChatService"]
        Impl["ai.reveng.toolkit.ghidra.chat.service.ConversationsApiChatService"]
        SdkClient["ai.reveng.api.ConversationsApi"]
        Parser["ai.reveng.toolkit.ghidra.chat.model.SseParser"]
        Ex["ai.reveng.toolkit.ghidra.chat.service.ChatServiceException"]
    end

    Prompt -->|sendMessage| ChatSvc
    AgentResponse -->|stream Events| Parser
    ToolApproval -->|confirmTool| ChatSvc
    
    ChatSvc ==> Impl
    Impl --> SdkClient
    Impl --> Parser
    Impl --> Ex
```
Sources: `[src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatService.java:1-47](), [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ChatServiceException.java:1-12](), [src/main/java/ai/reveng/toolkit/ghidra/chat/service/ConversationsApiChatService.java:1-164]()`

---

# Page: Chat UI and Rendering

# Chat UI and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatTranscriptRenderer.java](src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatTranscriptRenderer.java)
- [src/main/java/ai/reveng/toolkit/ghidra/chat/model/MarkdownRenderer.java](src/main/java/ai/reveng/toolkit/ghidra/chat/model/MarkdownRenderer.java)
- [src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java](src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java)
- [src/main/java/ai/reveng/toolkit/ghidra/chat/ui/ChatController.java](src/main/java/ai/reveng/toolkit/ghidra/chat/ui/ChatController.java)
- [src/main/java/ai/reveng/toolkit/ghidra/chat/ui/ChatView.java](src/main/java/ai/reveng/toolkit/ghidra/chat/ui/ChatView.java)
- [src/test/java/ai/reveng/AgentChatWindowTest.java](src/test/java/ai/reveng/AgentChatWindowTest.java)
- [src/test/java/ai/reveng/toolkit/ghidra/chat/model/ChatTranscriptRendererTest.java](src/test/java/ai/reveng/toolkit/ghidra/chat/model/ChatTranscriptRendererTest.java)
- [src/test/java/ai/reveng/toolkit/ghidra/chat/model/MarkdownRendererTest.java](src/test/java/ai/reveng/toolkit/ghidra/chat/model/MarkdownRendererTest.java)

</details>



The Chat UI and Rendering module provides the interactive graphical interface for the RevEng.AI Agent Chat feature within Ghidra. It bridges the reactive chat state model and asynchronous streaming services with Ghidra's Swing-based dockable components. This module is responsible for rendering chat transcripts with Markdown and GitHub Flavored Markdown (GFM) tables, routing user inputs, managing tool execution confirmations, and resolving address jump hyperlinks back into Ghidra code locations.

## Component Architecture and MVC Roles

The chat interface follows a Model-View-Controller pattern tailored for Ghidra plugins. The central UI component is `AgentChatWindow`, which extends `ComponentProviderAdapter` and implements `ChatView` [src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:50](). 

The core components and their responsibilities include:
- `AgentChatWindow`: Manages the dockable panel, layout, button actions, text input, tool confirmation banners, and context labels [src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:50-84]().
- `ChatController`: Manages the `ChatState`, conversation lifecycles, and asynchronous background workers (`StreamWorker`) without direct dependencies on Swing [src/main/java/ai/reveng/toolkit/ghidra/chat/ui/ChatController.java:32-48]().
- `ChatView`: A minimal interface defining UI update contracts (`render`, `setContextChip`, `setHistory`) to keep `ChatController` testable [src/main/java/ai/reveng/toolkit/ghidra/chat/ui/ChatView.java:12-18]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    sub1["User Chat Input"] --> sub2["ChatController.send"]
    sub2 --> sub3["ChatReducer.reduce"]
    sub3 --> sub4["ChatState"]
    sub4 --> sub7["ChatTranscriptRenderer.renderTranscriptHtml"]
    sub7 --> sub8["AgentChatWindow.render"]

    sub1:::nl
    sub2:::ce
    sub3:::ce
    sub4:::ce
    sub7:::ce
    sub8:::ce

    classDef nl stroke:#000,stroke-dasharray: 5 5;
    classDef ce stroke:#000;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for user input and state reduction.*

Sources: `src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java`, `src/main/java/ai/reveng/toolkit/ghidra/chat/ui/ChatController.java`, `src/main/java/ai/reveng/toolkit/ghidra/chat/ui/ChatView.java`

## Transcript Rendering and Markdown Translation

Because Ghidra's Swing `JEditorPane` natively consumes HTML rather than Markdown, agent messages and tool outputs must be translated before display. This is handled by `ChatTranscriptRenderer` and `MarkdownRenderer`.

- `MarkdownRenderer`: Utilizes the `commonmark` library with the GFM Tables extension to transform raw markdown into HTML string fragments [src/main/java/ai/reveng/toolkit/ghidra/chat/model/MarkdownRenderer.java:16-23](). It includes a preprocessing helper, `ensureBlankLineBeforeTables`, which automatically inserts missing blank lines above table header rows so that LLM-generated parameter tables render correctly [src/main/java/ai/reveng/toolkit/ghidra/chat/model/MarkdownRenderer.java:32-55]().
- `ChatTranscriptRenderer`: A pure, Swing-free presentation utility that converts `ChatState` instances into complete HTML documents [src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatTranscriptRenderer.java:13-19](). It normalizes tool markers, formats code blocks, constructs function jump links, and handles streaming cursor placeholders (`&#9613;`) [src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatTranscriptRenderer.java:66-96]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    sub1["LLM Markdown Stream"] --> sub2["MarkdownRenderer.toHtml"]
    sub2 --> sub3["ChatTranscriptRenderer.renderTranscriptHtml"]
    sub3 --> sub4["JEditorPane HTML Document"]

    sub1:::nl
    sub2:::ce
    sub3:::ce
    sub4:::ce

    classDef nl stroke:#000,stroke-dasharray: 5 5;
    classDef ce stroke:#000;
```
*Diagram 2: Rendering pipeline mapping raw textual responses to HTML DOM elements in Code Entity Space.*

Sources: `src/main/java/ai/reveng/toolkit/ghidra/chat/model/MarkdownRenderer.java`, `src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatTranscriptRenderer.java`

## Interactive Features: Link Handling, Tool Confirmations, and Context Tracking

The UI provides interactive feedback loops between the AI agent and Ghidra's program database:

- **Jump Hyperlinks**: Function references within assistant tool calls generate custom `reai://jump/{address}` links [src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatTranscriptRenderer.java:24-40](). `AgentChatWindow` implements custom hit-testing via `mouseClicked` on the `JEditorPane` to intercept these links and navigate Ghidra's listing view to the target address [src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:130-147]().
- **Tool Confirmations**: When an agent requires user approval for mutations (such as renaming functions or applying structures), `AgentChatWindow` displays a confirmation banner allowing the user to approve or reject the tool execution [src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:150-165]().
- **Context Tracking**: The window maintains a status chip (`contextLabel`) reflecting the currently attached analysis ID and focused function, updated dynamically as the user navigates the program listing [src/test/java/ai/reveng/AgentChatWindowTest.java:76-81]().

Sources: `src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java`, `src/main/java/ai/reveng/toolkit/ghidra/chat/model/ChatTranscriptRenderer.java`, `src/test/java/ai/reveng/AgentChatWindowTest.java`

---

# Page: Build, CI/CD and Testing

# Build, CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [build.gradle](build.gradle)

</details>



## Purpose and Scope

This page provides a high-level overview of the build system, automated continuous integration/continuous deployment (CI/CD) pipelines, test infrastructure, and feature standards for the RevEng.AI Ghidra extension. The extension is compiled as a Ghidra extension bundle using Gradle, validated across multiple Ghidra versions in GitHub Actions, and tested using automated integration harnesses.

For deep technical details, configuration files, and implementation scripts, refer to the child pages:
- [Gradle Build and Packaging](#7.1)
- [CI/CD Workflows](#7.2)
- [Test Infrastructure](#7.3)
- [Feature Standard and Scripts](#7.4)

---

## 7.1 Gradle Build and Packaging

The extension relies on a Groovy-based Gradle build script [build.gradle:1-162]() that integrates with Ghidra's extension mechanism via `buildExtension.gradle` [build.gradle:47](). The build system resolves the required Ghidra installation path through the `GHIDRA_INSTALL_DIR` environment variable or project property [build.gradle:37-44](), pinning external dependencies such as `ai.reveng:sdk` [build.gradle:72]().

To prevent stale artifacts from remaining on the classpath or inside the final extension bundle, a custom task `pruneStaleJars` clears the `lib/` directory prior to copying resolved runtime dependencies [build.gradle:100-104](). The test execution task configures JVM arguments for desktop headless execution and handles Ghidra 12.1+ serial filter factories [build.gradle:105-126](). Finally, `buildExtension` packages the compiled bundle while excluding development-only directories like documentation, scripts, and source control files [build.gradle:127-137]().

```mermaid
graph TD
    A["Environment Variable GHIDRA_INSTALL_DIR"] --> B["build.gradle"]
    B -->|Applies| C["buildExtension.gradle"]
    B -->|Resolves Dependencies| D["ai.reveng:sdk"]
    B -->|Executes Task| E["pruneStaleJars"]
    E --> F["lib/ Directory"]
    B -->|Packages Bundle| G["buildExtension"]
    G --> H["Distribution ZIP"]

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Gradle Build and Packaging Pipeline*

For detailed information on Gradle configuration, dependency pinning, and `Module.manifest` management, see [Gradle Build and Packaging](#7.1).

Sources: `build.gradle` [build.gradle:1-162]()

---

## 7.2 CI/CD Workflows

Automated workflows in `.github/workflows/` manage code validation, versioning, and publishing. The build pipeline (`build.yml`) executes a matrix across multiple Ghidra versions (ranging from 11.4 to 12.1.4) running on Java 21 [._github/workflows/build.yml:10-39](). It sets up the environment, downloads the specified Ghidra version via `setup-ghidra`, builds the extension, precompiles slaspec files, and runs the test suite under a virtual framebuffer (`xvfb-run`) [._github/workflows/build.yml:41-67]().

The release pipeline (`release.yml`) calculates semantic versioning increments based on conventional commit messages (`feat`, `fix`, `BREAKING CHANGE`) parsed since the last git tag [._github/workflows/release.yml:30-81](), automatically generating changelogs, creating git tags, and publishing GitHub releases [._github/workflows/release.yml:82-95]().

```mermaid
graph TD
    A["Pull Request / Push"] --> B["build.yml Matrix Strategy"]
    B -->|Sets up Java 21| C["setup-java"]
    B -->|Installs Ghidra| D["setup-ghidra"]
    B -->|Builds Extension| E["buildExtension"]
    B -->|Runs Tests| F["xvfb-run ./gradlew test"]
    
    G["Push to Main"] --> H["release.yml"]
    H -->|Parses Commits| I["Calculate Version"]
    I -->|Generates Release| J["GitHub Release & Tag"]

    classDef default stroke:#000,fill:none;
```
*Diagram 2: CI/CD Workflows Architecture*

For detailed information on matrix configurations, release automation scripts, and branch protections, see [CI/CD Workflows](#7.2).

Sources: `.github/workflows/build.yml` [._github/workflows/build.yml:1-82](), `.github/workflows/release.yml` [._github/workflows/release.yml:1-95]()

---

## 7.3 Test Infrastructure

The testing framework uses JUnit 5 with parallel fork execution enabled for efficiency [build.gradle:105-107](). Test runs execute in batch mode (`ghidra.test.property.batch.mode = true`) [build.gradle:109]() with specific JVM exports for AWT components [build.gradle:108](). 

Integration and component tests utilize mockable service plugins and static test binary resources (such as `fdupes` binaries) located under `src/test/resources` [README.md:83](). Test execution results are captured and published via GitHub Action artifacts and JUnit test reporters [._github/workflows/build.yml:68-81]().

```mermaid
graph TD
    A["Gradle Test Task"] --> B["JUnit 5 Platform"]
    B -->|Parallel Forks| C["Component Tests"]
    B -->|Headless Harness| D["Integration Tests"]
    D -->|Loads Resources| E["fdupes Binaries"]
    D -->|Uses Mocks| F["MockApi / UnimplementedAPI"]

    classDef default stroke:#000,fill:none;
```
*Diagram 3: Test Infrastructure Execution Flow*

For detailed information on setting up headed/headless test harnesses and writing component tests, see [Test Infrastructure](#7.3).

Sources: `build.gradle` [build.gradle:105-126](), `README.md` [README.md:83](), `.github/workflows/build.yml` [._github/workflows/build.yml:65-81]()

---

## 7.4 Feature Standard and Scripts

To maintain architectural consistency across the plugin codebase, features must comply with documented standards. The development process relies on helper scripts located in the repository root and `scripts/` directories to validate schema conformity, emit feature metadata, and automate documentation generation.

Examples include script helpers for generating README screenshots [build.gradle:139-146]() and updating integration definitions. For further details on writing compliant features, see [Feature Standard and Scripts](#7.4).

Sources: `build.gradle` [build.gradle:139-146](), `README.md` [README.md:79]()

---

# Page: Gradle Build and Packaging

# Gradle Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.worktreeinclude](.worktreeinclude)
- [Module.manifest](Module.manifest)
- [build.gradle](build.gradle)
- [extension.properties](extension.properties)
- [ghidra_scripts/README.txt](ghidra_scripts/README.txt)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [lib/README.txt](lib/README.txt)

</details>



## Purpose and Scope

This page details the build, packaging, and dependency management architecture for the RevEng.AI Ghidra plugin. The build is driven by Gradle and relies on Ghidra's extension framework to bundle Java sources, resources, and runtime dependencies into a distributable Ghidra extension zip. 

The primary configuration logic is defined in `build.gradle`, alongside wrapper support files, project properties, and module manifests.

---

## 1. Ghidra Installation Directory Resolution (`GHIDRA_INSTALL_DIR`)

To compile and package a Ghidra extension, the build script requires an absolute path to a valid Ghidra installation. This path is resolved during the configuration phase of `build.gradle` [build.gradle:36-52] by checking:
1. The `GHIDRA_INSTALL_DIR` environment variable.
2. The `GHIDRA_INSTALL_DIR` Gradle project property (e.g., passed via `-PGHIDRA_INSTALL_DIR`).

If a valid installation directory is located, Gradle applies Ghidra's built-in extension build script (`support/buildExtension.gradle`) [build.gradle:47]. Otherwise, a `GradleException` is thrown halting the build [build.gradle:50].

```mermaid
graph TD
    A["Start Build Configuration"] --> B{"System.env.GHIDRA_INSTALL_DIR?"}
    B -- Yes --> C["Use Environment Variable Path"]
    B -- No --> D{"Project Property GHIDRA_INSTALL_DIR?"}
    D -- Yes --> E["Use Project Property Path"]
    D -- No --> F[("Throw GradleException")]:::error
    C --> G["Apply support/buildExtension.gradle"]
    E --> G

    classDef error fill:#f9f,stroke:#333,stroke-width:2px;
```
*Sources: [build.gradle:36-52]*

---

## 2. Dependency Management and `ai.reveng:sdk` Pinning

External runtime and test dependencies are declared in the `dependencies` block of `build.gradle` [build.gradle:64-81]. These include diff utilities, JSON parsers, UI components (`rsyntaxtextarea`), markdown renderers, and the core RevEng.AI Java SDK (`ai.reveng:sdk`) [build.gradle:67-72].

### SDK Version Overrides
The SDK dependency is pinned to a literal default version (e.g., `4.74.3`) so that automation scripts like `.github/scripts/bump_revengai.py` can locate and update it [build.gradle:83-89]. However, developers can build against a local or custom version of the SDK without altering `build.gradle` by supplying the `revengSdkVersion` project property [build.gradle:83-94]:

```bash
./gradlew buildExtension -PrevengSdkVersion=<version>
```

When present, a resolution strategy forces the SDK dependency configuration to match the specified version [build.gradle:90-94].

```mermaid
graph TD
    A["dependencies {} block"] --> B["ai.reveng:sdk:4.74.3 (Default Pin)"]
    C["Project Property -PrevengSdkVersion"] --> D{"Property Exists?"}
    D -- Yes --> E["resolutionStrategy.force ai.reveng:sdk:${project.revengSdkVersion}"]
    D -- No --> B
    B --> F["Resolved SDK Artifact"]
    E --> F

    classDef config fill:#dfd,stroke:#333,stroke-width:1px;
```
*Sources: [build.gradle:64-94]*

---

## 3. Stale Jar Pruning (`pruneStaleJars`)

Ghidra's default `copyDependencies` task copies required runtime Jars into the module's `lib/` directory. However, it does not prune obsolete files when dependencies are removed or downgraded [build.gradle:96-99]. 

To prevent stale artifacts from remaining on the compile classpath and shipping inside the final extension zip, `build.gradle` registers a custom `pruneStaleJars` delete task that clears `lib/*.jar` prior to dependency copying [build.gradle:100-103]:

```groovy
tasks.register('pruneStaleJars', Delete) {
	delete fileTree(dir: 'lib', include: '*.jar')
}
copyDependencies.dependsOn pruneStaleJars
```

*Sources: [build.gradle:100-104], [lib/README.txt:1-7]*

---

## 4. Test JVM Configuration and Execution

The test suite runs via JUnit Platform (`useJUnitPlatform()`) with parallel fork support (`maxParallelForks = 3`) [build.gradle:105-107]. The test task configures specific JVM arguments and system properties [build.gradle:105-126]:
- **Exports:** Adds `--add-exports=java.desktop/sun.awt=ALL-UNNAMED` to allow internal AWT access during headless GUI tests [build.gradle:108].
- **Batch Mode:** Sets `ghidra.test.property.batch.mode` to `true` [build.gradle:109].
- **Ghidra 12.1+ Serial Filter Factory:** Dynamically inspects the Ghidra installation's framework jars for `ghidra.framework.remote.GhidraSerialFilterFactory`. If present, it pre-installs the filter via `jdk.serialFilterFactory` to prevent an `IllegalStateException` caused by Gradle test worker IPC initialization [build.gradle:111-125].

*Sources: [build.gradle:105-126]*

---

## 5. Extension Packaging and Exclusions (`buildExtension`)

The `buildExtension` task packages the compiled module into a zip archive for installation into Ghidra. To ensure development artifacts, temporary outputs, and repository-specific configuration files are omitted from production releases, multiple paths are explicitly excluded [build.gradle:127-137]:

| Excluded Path | Purpose |
| :--- | :--- |
| `screenshots/**` | Documentation screenshots [build.gradle:129] |
| `.github/**` | CI/CD workflows and automation scripts [build.gradle:130] |
| `docs/**` | Repository documentation and feature standards [build.gradle:131] |
| `scripts/**` | Development and utility python scripts [build.gradle:132] |
| `.revengai/**` | Local tracking files and feature matrices [build.gradle:133] |
| `CLAUDE.md`, `.worktreeinclude`, `.java-version` | Development environment and helper files [build.gradle:134-136] |

*Sources: [build.gradle:127-137]*

---

## 6. Gradle Wrapper and Manifests

The plugin includes the standard Gradle wrapper scripts (`gradlew`, `gradlew.bat`, and `gradle/wrapper/gradle-wrapper.jar`) pinned to Gradle version `8.14` via `gradle/wrapper/gradle-wrapper.properties` [gradle/wrapper/gradle-wrapper.properties:1-7].

Additionally, metadata files govern the extension structure:
- **`extension.properties`**: Declares tokenized extension metadata such as `@extname@` and `@extversion@` [extension.properties:1-6].
- **`Module.manifest`**: Ghidra module manifest file identifying module dependencies and attributes [Module.manifest:1-1].

```mermaid
graph TD
    A["Gradle Wrapper (gradlew)"] --> B["gradle-wrapper.jar"]
    B --> C["build.gradle"]
    C --> D["pruneStaleJars Task"]
    C --> E["copyDependencies Task"]
    C --> F["buildExtension Task"]
    F --> G["extension.properties"]
    F --> H["Module.manifest"]
    F --> I["Extension Zip Output"]

    classDef task fill:#eee,stroke:#333,stroke-width:1px;
    class D,E,F task;
```
*Sources: [build.gradle:1-163], [gradle/wrapper/gradle-wrapper.properties:1-7], [extension.properties:1-6], [Module.manifest:1-1]*

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/scripts/bump_revengai.py](.github/scripts/bump_revengai.py)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/bump-revengai-sdk.yaml](.github/workflows/bump-revengai-sdk.yaml)
- [.github/workflows/features-drift.yml](.github/workflows/features-drift.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.revengai/features.json](.revengai/features.json)
- [README.md](README.md)
- [docs/FEATURE_STANDARD.md](docs/FEATURE_STANDARD.md)
- [scripts/emit_features.py](scripts/emit_features.py)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/help/HelpDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/help/HelpDialog.java)

</details>



This page details the continuous integration, release engineering, automated dependency updates, and feature drift detection workflows configured for the `plugin-ghidra` repository. All workflows are implemented via GitHub Actions under `.github/workflows/`, supported by utility Python scripts and JSON configuration manifests.

---

## 1. Build Pipeline and Ghidra Version Matrix

The continuous integration pipeline defined in `.github/workflows/build.yml` executes on every pull request targeting the `main` branch [`/.github/workflows/build.yml:1-6](). 

To ensure compatibility across a wide range of upstream Ghidra versions (from Ghidra `11.4` up to `12.1.4`), the pipeline uses a GitHub Actions build matrix with parallel jobs running under Java 21 (`temurin`) [`/.github/workflows/build.yml:10-46](). Each matrix node installs the target Ghidra release using the third-party action `antoniovazquezblanco/setup-ghidra`, runs the extension compilation task `./gradlew buildExtension`, verifies architecture language timestamps, precompiles `slaspec` files, and executes the test suite wrapped in a headless virtual frame buffer (`xvfb-run ./gradlew test`) [`/.github/workflows/build.yml:47-66](). Test results are uploaded as artifacts and published via JUnit XML reporting [`/.github/workflows/build.yml:68-81]().

### Diagram: CI Build and Test Matrix Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        PR["Pull Request to main"]
        Matrix["Ghidra Version Matrix (11.4 to 12.1.4)"]
        Artifacts["Test Results & JUnit Reports"]
    end

    subgraph "Code Entity Space"
        Workflow["workflow: .github/workflows/build.yml"]
        SetupJava["action: actions/setup-java@v4.8.0"]
        SetupGhidra["action: antoniovazquezblanco/setup-ghidra@v2.0.4"]
        GradleBuild["gradleTask: buildExtension"]
        SleighCompile["binary: support/sleigh x86-64.slaspec"]
        GradleTest["gradleTask: xvfb-run ./gradlew test"]
    end

    PR --> Workflow
    Workflow --> Matrix
    Matrix --> SetupJava
    SetupJava --> SetupGhidra
    SetupGhidra --> GradleBuild
    GradleBuild --> SleighCompile
    SleighCompile --> GradleTest
    GradleTest --> Artifacts
```

Sources: `[.github/workflows/build.yml:1-81]()`

---

## 2. Release Automation and Semantic Versioning

When changes are pushed to `main`, `.github/workflows/release.yml` computes semantic version increments based on conventional commit messages (`feat:`, `fix:`, `BREAKING CHANGE`) [`/.github/workflows/release.yml:1-63]() and automatically tags and creates GitHub releases [`/.github/workflows/release.yml:82-95](). Authentication is handled securely via a GitHub App token generated using `actions/create-github-app-token` with specific repository permissions [`/.github/workflows/release.yml:15-28]().

Once a GitHub release is published (`published` event type), `.github/workflows/publish.yml` triggers a matrix build across all supported Ghidra versions [`/.github/workflows/publish.yml:1-44](). It injects the release tag name into `src/main/resources/reai_ghidra_plugin_version.txt`, builds the extension ZIP file, normalizes the filename to `ghidra_${matrix.ghidra}_plugin-ghidra.zip`, and uploads the artifact to the existing GitHub release [`/.github/workflows/publish.yml:45-73]().

### Diagram: Release and Publish Pipeline Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        CommitPush["Push to main branch"]
        SemVer["Semantic Version Calculation (MAJOR.MINOR.PATCH)"]
        ReleasePublished["GitHub Release Published Event"]
    end

    subgraph "Code Entity Space"
        ReleaseWorkflow["workflow: .github/workflows/release.yml"]
        VersionScript["scriptLogic: git tag -l and commit parser"]
        GitTag["gitCommand: git tag vX.Y.Z"]
        GhRelease["ghCLI: gh release create"]
        PublishWorkflow["workflow: .github/workflows/publish.yml"]
        VersionInject["fileWrite: src/main/resources/reai_ghidra_plugin_version.txt"]
        GradleBuildExt["gradleTask: ./gradlew buildExtension"]
        UploadAsset["ghCLI: gh release upload"]
    end

    CommitPush --> ReleaseWorkflow
    ReleaseWorkflow --> VersionScript
    VersionScript --> SemVer
    SemVer --> GitTag
    GitTag --> GhRelease
    GhRelease --> ReleasePublished
    ReleasePublished --> PublishWorkflow
    PublishWorkflow --> VersionInject
    VersionInject --> GradleBuildExt
    GradleBuildExt --> UploadAsset
```

Sources: `[.github/workflows/release.yml:1-94]()`, `[.github/workflows/publish.yml:1-72]()`

---

## 3. SDK Bump Automation

To keep the RevEng.AI Java SDK dependency (`ai.reveng:sdk`) up to date with Maven Central, the repository runs a scheduled workflow `.github/workflows/bump-revengai-sdk.yaml` daily at 09:00 UTC or upon manual dispatch [`/.github/workflows/bump-revengai-sdk.yaml:1-7]().

The automation script `.github/scripts/bump_revengai.py` performs the following checks:
1. Reads `build.gradle` to locate the current SDK version pin (`ai.reveng:sdk:([\d.]+)`) [`/.github/scripts/bump_revengai.py:11-42]().
2. Queries the Maven Central metadata endpoint (`https://repo1.maven.org/maven2/ai/reveng/sdk/maven-metadata.xml`) to retrieve all published stable versions [`/.github/scripts/maven-metadata.xml` via `bump_revengai.py:12-28]().
3. Compares versions using `packaging.version.Version` [`/.github/scripts/bump_revengai.py:9,49]() and updates `build.gradle` if a newer stable release is found [`/.github/scripts/bump_revengai.py:53-57]().
4. Uses `peter-evans/create-pull-request` to open or update a rolling pull request (`chore/auto-bump-revengai`) with release notes and changelog links [`/.github/workflows/bump-revengai-sdk.yaml:80-101]() while preserving pull requests containing human commits [`/.github/workflows/bump-revengai-sdk.yaml:57-67]().

Sources: `[.github/workflows/bump-revengai-sdk.yaml:1-101](), [.github/scripts/bump_revengai.py:1-64]()`

---

## 4. Feature Manifest Drift Detection

Feature support across RevEng.AI plugins is formally tracked via a machine-readable manifest at `.revengai/features.json` [`/docs/FEATURE_STANDARD.md:1-5](). 

The source of truth for feature declarations is `scripts/emit_features.py`, which maps user-facing plugin actions and extra capabilities (such as binary upload, filtering, and data type sync) to standardized feature IDs and status values (`yes`, `partial`, `poc`, `wip`, `planned`, `absent`) [`/scripts/emit_features.py:8-37](), as detailed in the feature standard documentation [`/docs/FEATURE_STANDARD.md:1-45]().

The workflow `.github/workflows/features-drift.yml` executes on pull requests to ensure that `.revengai/features.json` is never manually modified or left out of date [`/.github/workflows/features-drift.yml:1-22]() by invoking:
```sh
python scripts/emit_features.py --check
```
If the emitted manifest differs from the committed file, the check fails with a non-zero exit code [`/scripts/emit_features.py:61-70]() and prompts developers to regenerate the file [`/docs/FEATURE_STANDARD.md:40-45]() via:
```sh
python scripts/emit_features.py
```

Sources: `[.github/workflows/features-drift.yml:1-21](), [/docs/FEATURE_STANDARD.md:1-44](), [/scripts/emit_features.py:1-79](), [.revengai/features.json:1-65]()`

---

## 5. Repository Governance (`CODEOWNERS`)

Code ownership and automated review requests are enforced through `.github/CODEOWNERS`, which assigns ownership of all repository paths to the Product team [`/.github/CODEOWNERS:1-2]()`:
```text
* @RevEngAI/Product
```

Sources: `[.github/CODEOWNERS:1]()`

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/README.test.txt](src/test/java/README.test.txt)
- [src/test/java/ai/reveng/ReaiAPIServicePluginTest.java](src/test/java/ai/reveng/ReaiAPIServicePluginTest.java)
- [src/test/java/ai/reveng/RecentAnalysisDialogTest.java](src/test/java/ai/reveng/RecentAnalysisDialogTest.java)
- [src/test/java/ai/reveng/RevEngMockableHeadedIntegrationTest.java](src/test/java/ai/reveng/RevEngMockableHeadedIntegrationTest.java)
- [src/test/java/ai/reveng/TestMockableService.java](src/test/java/ai/reveng/TestMockableService.java)
- [src/test/resources/defaultTools/TestCodeBrowser.tool](src/test/resources/defaultTools/TestCodeBrowser.tool)
- [src/test/resources/fdupes](src/test/resources/fdupes)
- [src/test/resources/fdupes.stripped](src/test/resources/fdupes.stripped)

</details>



## Purpose and Scope

The test infrastructure provides a robust integration test harness built on top of Ghidra's `AbstractGhidraHeadedIntegrationTest` and `TestEnv` frameworks [src/test/java/ai/reveng/RevEngMockableHeadedIntegrationTest.java:10-18](). Its primary scope is verifying the correct behavior of UI dialogs, windows, plugin lifecycles, and core API service interactions without requiring a live RevEng.AI backend instance. This is achieved through mockable service plugins, programmatic tool configurations, and standard ELF binary test resources (`fdupes` binaries) [src/test/java/ai/reveng/RecentAnalysisDialogTest.java:30-32](), [src/test/resources/fdupes](), [src/test/resources/fdupes.stripped]().

Sources: `[src/test/java/ai/reveng/RevEngMockableHeadedIntegrationTest.java:10-18]`, `[src/test/java/ai/reveng/RecentAnalysisDialogTest.java:30-32]`, `[src/test/resources/fdupes]`, `[src/test/resources/fdupes.stripped]`

---

## Integration Test Harness & Base Classes

All integration tests inherit from `RevEngMockableHeadedIntegrationTest`, which extends Ghidra's `AbstractGhidraHeadedIntegrationTest` [src/test/java/ai/reveng/RevEngMockableHeadedIntegrationTest.java:10-18](). This base class initializes a controlled Ghidra `TestEnv` instance, registers the `LoggingPlugin`, and disables error GUI dialog popups (`setErrorGUIEnabled(false)`) to prevent blocking automated test runs when uncaught errors or exceptions occur [src/test/java/ai/reveng/RevEngMockableHeadedIntegrationTest.java:21-30]().

The base class provides utility methods to instantiate x86-64 test programs via Ghidra's `ProgramBuilder` [src/test/java/ai/reveng/RevEngMockableHeadedIntegrationTest.java:37-45]():

```java
protected ProgramBuilder newX64Program(String name) throws Exception {
    return new ProgramBuilder(name, ProgramBuilder._X64, this);
}
```

```mermaid
graph TD
    TestClass["RevEngMockableHeadedIntegrationTest"] -->|Extends| GhidraTest["AbstractGhidraHeadedIntegrationTest"]
    TestClass -->|Manages| TestEnv["TestEnv env"]
    TestClass -->|Registers| LogPlugin["LoggingPlugin.class"]
    TestClass -->|Provides| ProgBuilder["newX64Program(String name)"]
    ProgBuilder -->|Instantiates| ProgramBuilder["ghidra.program.database.ProgramBuilder"]

    subCode["Code Mapping"]
    TestClass -.->|Defined in| File1["src/test/java/ai/reveng/RevEngMockableHeadedIntegrationTest.java:18"]
    LogPlugin -.->|Defined in| File2["src/ai/reveng/toolkit/ghidra/plugins/LoggingPlugin.java"]
```

Sources: `[src/test/java/ai/reveng/RevEngMockableHeadedIntegrationTest.java:10-45]`

---

## Mockable Service Plugin & API Stubbing

Because Ghidra's plugin tool architecture initializes services during plugin loading, testing UI components that rely on backend communication requires injecting mock service implementations. `RevEngMockableHeadedIntegrationTest` provides the `addMockedService(PluginTool tool, TypedApiInterface api)` helper function [src/test/java/ai/reveng/RevEngMockableHeadedIntegrationTest.java:53-58]().

This method accesses the internal `ServiceManager` of a `PluginTool` via reflection, instantiates a `GhidraRevengService` backed by the provided `TypedApiInterface` mock, and registers it directly into the tool's service registry [src/test/java/ai/reveng/RevEngMockableHeadedIntegrationTest.java:53-58]().

```java
public static GhidraRevengService addMockedService(PluginTool tool, TypedApiInterface api) {
    ServiceManager serviceManager = (ServiceManager) getInstanceField("serviceMgr", tool);
    var reService = new GhidraRevengService(api);
    serviceManager.addService(GhidraRevengService.class, reService);
    return reService;
}
```

Tests typically combine `addMockedService` with `UnimplementedAPI` stubs, overriding only the specific endpoints required for the scenario [src/test/java/ai/reveng/RecentAnalysisDialogTest.java:31-32](), [src/test/java/ai/reveng/TestMockableService.java:18-22]().

```mermaid
graph TD
    TestScript["TestMockableService / RecentAnalysisDialogTest"] -->|Calls| AddService["RevEngMockableHeadedIntegrationTest.addMockedService"]
    AddService -->|Reflects| ServiceMgr["ghidra.framework.plugintool.mgr.ServiceManager"]
    ServiceMgr -->|Registers| Service["GhidraRevengService"]
    Service -->|Wraps| MockAPI["TypedApiInterface / UnimplementedAPI"]

    subGraph["Code Entities"]
    AddService -.->|Defined at| Code1["src/test/java/ai/reveng/RevEngMockableHeadedIntegrationTest.java:53"]
    Service -.->|Defined at| Code2["ai.reveng.toolkit.ghidra.core.services.api.GhidraRevengService"]
    MockAPI -.->|Defined at| Code3["ai.reveng.toolkit.ghidra.core.services.api.mocks.UnimplementedAPI"]
```

Sources: `[src/test/java/ai/reveng/RevEngMockableHeadedIntegrationTest.java:53-58]`, `[src/test/java/ai/reveng/RecentAnalysisDialogTest.java:31-32]`, `[src/test/java/ai/reveng/TestMockableService.java:18-22]`

---

## Component and Dialog Tests

UI components such as `RecentAnalysisDialog` are tested under headed integration test execution [src/test/java/ai/reveng/RecentAnalysisDialogTest.java:24-28](). These tests validate asynchronous data loading via threaded table models, user button interactions, and event propagation.

In `RecentAnalysisDialogTest`, a mock API (`RecentAnalysesMockApi`) supplies a predetermined list of analysis records [src/test/java/ai/reveng/RecentAnalysisDialogTest.java:152-178](). The test triggers the dialog, waits for the background `ThreadedTableModel` to finish loading using Ghidra's `waitForTableModel()` utility, simulates clicking the "Pick most recent" button via `pressButton()`, and asserts that a `RevEngAIAnalysisStatusChangedEvent` is fired with the correct analysis ID and program reference [src/test/java/ai/reveng/RecentAnalysisDialogTest.java:65-108]().

```mermaid
sequenceDiagram
    participant Test as RecentAnalysisDialogTest
    participant Dialog as RecentAnalysisDialog
    participant Model as ThreadedTableModel
    participant Tool as PluginTool

    Test->>Dialog: new RecentAnalysisDialog(tool, program)
    Test->>Dialog: DockingWindowManager.showDialog(null, dialog)
    Dialog->>Model: Load analysis records asynchronously
    Test->>Model: waitForTableModel(tableModel)
    Test->>Dialog: findButtonByText(..., "Pick most recent")
    Test->>Dialog: pressButton(pickMostRecentButton)
    Dialog->>Tool: fireEvent(RevEngAIAnalysisStatusChangedEvent)
    Tool-->>Test: Event captured & assertions verified
```

Sources: `[src/test/java/ai/reveng/RecentAnalysisDialogTest.java:54-108]`, `[src/test/java/ai/reveng/RecentAnalysisDialogTest.java:152-178]`

---

## Plugin Lifecycle and Configuration Tests

Plugin initialization logic is tested under various state conditions (missing configuration, valid configuration, and malformed JSON) using `ReaiAPIServicePluginTest` [src/test/java/ai/reveng/ReaiAPIServicePluginTest.java:18-23]().

To isolate file system state, tests override the configuration file path using `TestableReaiAPIServicePlugin.setConfigPathOverride(Path)` [src/test/java/ai/reveng/ReaiAPIServicePluginTest.java:38]():

- **Missing Config**: Asserts that loading the plugin without an existing `reai.json` throws a `PluginException` and fails cleanly without registering `GhidraRevengService` or throwing a `NullPointerException` [src/test/java/ai/reveng/ReaiAPIServicePluginTest.java:32-48]().
- **Valid Config**: Writes a temporary JSON configuration file with API keys and hostnames, verifies successful plugin addition, and ensures `GhidraRevengService` initializes with the expected server URI [src/test/java/ai/reveng/ReaiAPIServicePluginTest.java:55-76]().
- **Malformed JSON**: Feeds invalid JSON syntax, enables error GUIs (`setErrorGUIEnabled(true)`), intercepts the error dialog (`waitForDialogComponent("Load Config")`), and verifies graceful failure without crashing the test runner [src/test/java/ai/reveng/ReaiAPIServicePluginTest.java:83-110]().

Sources: `[src/test/java/ai/reveng/ReaiAPIServicePluginTest.java:18-110]`

---

## Test Resources and Binary Assets

The test suite incorporates static binary fixtures to test binary hashing, parsing, and similarity matching workflows without building binaries dynamically.

| Resource Path | Description | Usage in Tests |
| --- | --- | --- |
| `src/test/resources/fdupes` | Unstripped ELF 64-bit executable (`fdupes`) | Binary similarity analysis, symbol table extraction, and hashing tests [src/test/resources/fdupes]() |
| `src/test/resources/fdupes.stripped` | Stripped ELF 64-bit executable (`fdupes`) | Auto-unstrip and binary comparison tests [src/test/resources/fdupes.stripped]() |
| `src/test/resources/defaultTools/TestCodeBrowser.tool` | XML tool configuration defining the default Code Browser layout | Initializing test tool environments with standard window hierarchies [src/test/resources/defaultTools/TestCodeBrowser.tool:1-78]() |

Sources: `[src/test/resources/fdupes]`, `[src/test/resources/fdupes.stripped]`, `[src/test/resources/defaultTools/TestCodeBrowser.tool:1-78]`

---

# Page: Feature Standard and Scripts

# Feature Standard and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/features-drift.yml](.github/workflows/features-drift.yml)
- [.revengai/features.json](.revengai/features.json)
- [docs/FEATURE_STANDARD.md](docs/FEATURE_STANDARD.md)
- [ghidra_scripts/RevEngExamplePostScript.java](ghidra_scripts/RevEngExamplePostScript.java)
- [scripts/emit_features.py](scripts/emit_features.py)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/help/HelpDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/help/HelpDialog.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/CredentialValidator.java](src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/CredentialValidator.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/SetupWizardStateKey.java](src/main/java/ai/reveng/toolkit/ghidra/core/ui/wizard/SetupWizardStateKey.java)

</details>



## Purpose and Scope

This section covers the feature tracking standard, the machine-readable feature manifest, the emitter script used to maintain it, continuous integration drift checks, the user-facing `HelpDialog` implementation, and Ghidra Python/Java script integration examples. These components ensure that feature support across the RevEng.AI Ghidra plugin is accurately documented, programmatically verified, and easily testable in both headed and headless environments.

Sources: `docs/FEATURE_STANDARD.md:1-6](), .revengai/features.json:1-65](), scripts/emit_features.py:1-48]()`

---

## Feature Manifest and Standard (`features.json`)

The plugin publishes `.revengai/features.json`, which acts as a machine-readable declaration of feature support levels for the Ghidra integration. It uses `schema_version: 1` and defines a `plugin: "ghidra"` scope alongside a dictionary of feature items. Each feature entry defines a status (such as `yes`, `partial`, `absent`) and an optional descriptive note.

```json
{
  "features": {
    "analyse_binary": { "status": "yes" },
    "comment_sync": { "status": "partial" },
    "fs_nns_filter": {
      "note": "Results per function is fixed: 1 for binary-level matching, 25 for function-level.",
      "status": "absent"
    }
  },
  "plugin": "ghidra",
  "schema_version": 1
}
```

Feature identifiers form a shared vocabulary across all RevEng.AI tool integrations. They must not be edited manually in the JSON file; instead, they are generated exclusively through build tooling scripts.

Sources: `docs/FEATURE_STANDARD.md:1-29](), .revengai/features.json:1-65]()`

---

## Feature Emitter Script and CI Drift Detection

Feature support is declared programmatically in `scripts/emit_features.py`. The script maintains two primary dictionaries:
- `ACTIONS`: Maps user-facing actions and UI component names (such as `AnalysisManagementPlugin: Create new` or `BinarySimilarityPlugin: AI Decompilation`) to specific feature IDs and status values.
- `EXTRA`: Declares non-action features such as binary uploads, search filters, comment/data-type synchronization, and tier restrictions.

```
Title: "Feature Manifest Generation and Verification Flow"
graph TD
    subcode["Code Entity Space"]
    emitScript["scripts/emit_features.py"] --> buildManifest["build_manifest()"]
    buildManifest --> serialize["serialize()"]
    serialize --> jsonOut[".revengai/features.json"]
    
    subci["CI & Drift Detection"]
    jsonOut --> checkArg["python emit_features.py --check"]
    driftWorkflow[".github/workflows/features-drift.yml"] --> checkArg
    checkArg -->|Success| ciPass["CI Passes"]
    checkArg -->|Mismatch| ciFail["CI Fails (Stale Manifest)"]
```

The script supports a `--check` command-line argument which compares the generated serialization output against the committed file on disk, returning a non-zero exit code if they diverge. This check is executed automatically during pull requests via `.github/workflows/features-drift.yml`.

Sources: `scripts/emit_features.py:8-79](), .github/workflows/features-drift.yml:1-21](), docs/FEATURE_STANDARD.md:30-45]()`

---

## Help and Documentation UI (`HelpDialog`)

The `HelpDialog` class extends `RevEngDialogComponentProvider` to present interactive documentation on plugin usage, menu structures, context menu items, and dockable windows directly within Ghidra's Swing UI toolkit.

```java
public class HelpDialog extends RevEngDialogComponentProvider {
    public HelpDialog(PluginTool tool) {
        super(ReaiPluginPackage.WINDOW_PREFIX + "Help", true);
        buildInterface();
        setPreferredSize(700, 600);
    }
    // ...
}
```

The dialog arranges scrollable help content using a vertical `BoxLayout`, separating sections into menu bar options, secondary click functions, and window listings.

```
Title: "Help Dialog Component Layout Hierarchy"
graph TD
    subui["UI Component Space"]
    HelpDialog["HelpDialog"] --> mainPanel["JPanel (BorderLayout)"]
    mainPanel --> titlePanel["createTitlePanel()"]
    mainPanel --> scrollPane["JScrollPane"]
    mainPanel --> contactPanel["createContactPanel()"]
    
    scrollPane --> contentPanel["createHelpContent()"]
    contentPanel --> menuBarSec["Menu Bar Section"]
    contentPanel --> contextSec["Secondary Click Section"]
    contentPanel --> windowsSec["Windows Section"]
    
    menuBarSec --> menuRevEng["RevEng.AI Menu"]
    menuRevEng --> subAnalysis["Analysis Submenu"]
```

Sources: `src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/help/HelpDialog.java:16-163]()`

---

## Headless and Post-Processing Scripts (`ghidra_scripts`)

Ghidra scripts under `ghidra_scripts/` facilitate automation and headless analysis execution by instantiating core RevEng.AI services directly. For example, `RevEngExamplePostScript` extends `GhidraScript` to handle manual service bootstrapping when standard plugin services are unavailable in headless execution modes.

```java
public class RevEngExamplePostScript extends GhidraScript {
    @Override
    protected void run() throws Exception {
        var ghidraRevengService = new GhidraRevengService(ApiInfo.fromConfig(ReaiPluginPackage.DEFAULT_CONFIG_PATH));
        ghidraRevengService.upload(currentProgram);

        AnalysisOptionsBuilder options = AnalysisOptionsBuilder.forProgram(currentProgram);
        var analyzedProgram = ghidraRevengService.analyse(currentProgram, options, monitor);
    }
}
```

```
Title: "Script Execution and Service Bridge Flow"
graph TD
    script["RevEngExamplePostScript.java"] --> initService["GhidraRevengService"]
    initService --> apiInfo["ApiInfo.fromConfig()"]
    script --> uploadProg["ghidraRevengService.upload(currentProgram)"]
    script --> analysisOpts["AnalysisOptionsBuilder.forProgram()"]
    script --> executeAnalyze["ghidraRevengService.analyse()"]
    executeAnalyze --> backend["RevEng.AI Backend API"]
```

Sources: `ghidra_scripts/RevEngExamplePostScript.java:1-19]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/BinaryLevelFunctionMatchingDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/BinaryLevelFunctionMatchingDialog.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AIDecompilationStatus.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AIDecompilationStatus.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionMatch.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionMatch.java)
- [src/test/java/ai/reveng/AIDecompilerComponentTest.java](src/test/java/ai/reveng/AIDecompilerComponentTest.java)
- [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java](src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java)

</details>



This page serves as a comprehensive reference for codebase-specific terms, types, data structures, architectures, and conventions used throughout the RevEng.AI Ghidra plugin. Each term includes a technical explanation of its implementation, data flow, and code pointers.

---

## 1. Core Domain Identifiers & Types

### AnalysisID
- **Definition**: A boxed record type wrapping an integer `id` that represents a specific analysis instance on the RevEng.AI portal. 
- **Implementation**: Defined as `record AnalysisID(int id) {}` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:40](). Enforces type-safety at compile time, guaranteeing that an integer is explicitly an analysis identifier and implying read access.
- **Data Flow**: Passed into backend requests via `TypedApiInterface` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:32]() and stored in Ghidra program options via `GhidraRevengService` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:58]().

### FunctionID
- **Definition**: A boxed record type wrapping a `long value` representing a unique function identifier within an analysis on the RevEng.AI server.
- **Implementation**: Defined as `record FunctionID(long value){}` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:35](). Used to isolate server-side identifiers from local Ghidra memory addresses.
- **Usage**: Referenced in API contracts for fetching function signatures, triggering AI decompilation, and similarity lookups [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:35-36]().

### BinaryHash
- **Definition**: A boxed record containing the SHA-256 string hash of an uploaded binary, proving its existence on the remote server.
- **Implementation**: Defined as `record BinaryHash(String sha256) {}` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:45]().
- **Data Flow**: Returned by the binary upload endpoint and used to query existing analyses or search history [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:44-46]().

---

## 2. Program State & Mapping Structures

### AnalysedProgram & ProgramWithID
- **Definition**: Domain wrappers linking a local Ghidra `Program` instance to its remote RevEng.AI identifiers (`AnalysisID` and `BinaryHash`).
- **Implementation**: Managed within `GhidraRevengService` to bridge local Ghidra session state with remote analysis sessions [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:143-149]().
- **Data Flow**: Retrieved via program options when a binary is opened or attached, enabling services to look up function IDs from Ghidra `Function` objects.

### Property Maps
- **Definition**: Ghidra program storage mechanisms (`LongPropertyMap` and `StringPropertyMap`) used to persist mapping data across save states.
- **Implementation**: `GhidraRevengService` utilizes maps like `RevEngAI_FunctionID_Map` and `RevEngAI_FunctionMangledNames_Map` to link local functions to server IDs [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:75-76]().
- **Data Flow**: Allows the plugin to survive Ghidra workspace restarts without querying the server for address-to-ID mappings.

```mermaid
graph TD
    A["Ghidra Program Open"] --> B["GhidraRevengService"]
    B --> C["LongPropertyMap: RevEngAI_FunctionID_Map"]
    B --> D["StringPropertyMap: RevEngAI_FunctionMangledNames_Maps"]
    C --> E["Local Ghidra Function"]
    D --> E
    E --> F["Server FunctionID"]

    sub5["Sources"]
    style sub5 fill:#f9f,stroke:#333,stroke-width:2px
    sub5 --- S1["src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:75-76"]
```

---

## 3. Synchronization & State Management

### SyncSummary
- **Definition**: An aggregation report returned during synchronization processes detailing items pushed, pulled, conflicts encountered, and skipped elements.
- **Usage**: Used by local edit sync services and name reconciliation loops to provide feedback to users on synchronization outcomes.

### TypePushOutcome
- **Definition**: Represents the result of pushing local data types or function signatures to the remote RevEng.AI portal (e.g., success, validation error, conflict).
- **Data Flow**: Handled by `AnalysisDataTypesService` and `FunctionSignatureService` during bi-directional synchronization.

### Auto-Unstrip
- **Definition**: An automated background service (`AutoUnstripSyncService`) that polls analysis progress and automatically applies known function names, signatures, and symbols from matching portal data back into the local Ghidra program listing.
- **Data Flow**: Interacts with `GhidraRevengService` to reconcile canonical names when analysis states transition to `Complete`.

---

## 4. AI Decompilation & Matching Features

### AI Decompilation Tokens
- **Definition**: A tokenised view of AI decompilation text where renameable identifiers are replaced by stable tokens rather than raw strings.
- **Implementation**: Exposed via `GetTokensResponse` and `applyAIDecompilationOverrides` in `TypedApiInterface` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:117-127]().
- **Data Flow**: Allows users to rename variables in the UI without breaking server-side semantic mappings; the display name resolves back to the stable token, which is sent via upsert overrides [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:117-127]().

```mermaid
sequenceDiagram
    participant UI as "AIDecompilationdWindow"
    participant API as "TypedApiInterface"
    participant SVR as "RevEng.AI Server"

    UI->>API: getAIDecompilationTokens(FunctionID)
    API->>SVR: GET /v3/ai-decompilation/tokens
    SVR-->>API: GetTokensResponse (Tokens + Overrides)
    API-->>UI: Render Model with Stable Tokens
    UI->>API: applyAIDecompilationOverrides(FunctionID, Map)
    API->>SVR: POST /v3/ai-decompilation/overrides
    SVR-->>UI: Re-rendered Decompilation Text

    sub5["Sources"]
    style sub5 fill:#f9f,stroke:#333,stroke-width:2px
    sub5 --- S1["src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:117-127"]
    sub5 --- S2["src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:46-72"]
```

### MatchingProgress
- **Definition**: A normalised record containing status strings, steps, indices, totals, and error messages during binary or function similarity searches.
- **Implementation**: Defined inside `AbstractFunctionMatchingDialog` as `protected record MatchingProgress(String status, String step, Long stepIndex, Long stepsTotal, String errorMessage) {}` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java:112]().
- **Data Flow**: Updated during background polling loops to drive indeterminate or progress-tracked UI components [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java:123-146]().

### Analysis Scope
- **Definition**: A configuration parameter (`AnalysisCreateRequest`) specifying the depth or profile of binary analysis requested on the portal (e.g., standard vs. deep analysis) [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:116-117]().

---

## 5. Ghidra Internals & Build Tooling

### Sleigh / slaspec
- **Definition**: Ghidra's internal language specification framework for processor semantics. While not directly implemented by the plugin code, the plugin interfaces with Ghidra program listings compiled and decompiled via Sleigh architectures.

### buildExtension
- **Definition**: A custom Gradle task provided by the Ghidra Gradle plugin that packages compiled classes, dependencies, `Module.manifest`, and resources into a zip archive installable directly into Ghidra.
- **Usage**: Configured within the root `build.gradle` and executed via CI/CD workflows for release distribution.

### Conventional Commits
- **Definition**: A specification for adding human and machine-readable meaning to commit messages (e.g., `feat:`, `fix:`, `chore:`).
- **Usage**: Enforced across CI workflows and SDK bump automation to govern semantic versioning and changelog generation.

---

Sources:
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:58-76]()
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:32-46]()
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:46-72]()
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java:112-146]()
- [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:116-117]()