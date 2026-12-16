# Page: GhidraGPT Overview

# GhidraGPT Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Module.manifest](Module.manifest)
- [README.md](README.md)
- [src/main/java/ghidragpt/GhidraGPTPlugin.java](src/main/java/ghidragpt/GhidraGPTPlugin.java)
- [src/main/java/ghidragpt/GhidraGPTPluginPackage.java](src/main/java/ghidragpt/GhidraGPTPluginPackage.java)

</details>



GhidraGPT is a Ghidra extension designed to integrate Large Language Models (LLMs) directly into the reverse engineering workflow [README.md:1-16](). It allows users to leverage models like GPT-4, Claude, and local Ollama instances to explain decompiled code, perform security audits, and automatically rewrite function metadata (names, types, and comments) within the Ghidra database [README.md:24-31]().

The plugin operates primarily on a per-function basis, using the current decompiler output as context for LLM requests [README.md:18-19]().

## System Architecture

GhidraGPT is built as a `ProgramPlugin` [src/main/java/ghidragpt/GhidraGPTPlugin.java:29-29]() that integrates with Ghidra's docking window framework and action system. The architecture is divided into three primary layers: the UI layer for user interaction, the Service layer for analysis orchestration, and the API layer for LLM communication.

### High-Level Component Relationship
This diagram illustrates how the core Java classes bridge the gap between Ghidra's internal representation of code and the natural language processing performed by LLMs.

```mermaid
graph TD
    subgraph "Ghidra Environment (Code Entity Space)"
        A["Program / Listing / Decompiler"]
    end

    subgraph "GhidraGPT Plugin Core"
        B["ghidragpt.GhidraGPTPlugin"]
        C["ghidragpt.ui.Provider"]
        D["ghidragpt.service.CodeAnalysis"]
    end

    subgraph "Natural Language Space (LLM)"
        E["ghidragpt.service.APIClient"]
        F["LLM Provider (OpenAI/Anthropic/Ollama)"]
    end

    A <--> B
    B --> C
    C --> D
    D --> E
    E <--> F
```
**Sources:** [src/main/java/ghidragpt/GhidraGPTPlugin.java:31-40](), [README.md:32-37]()

## Major Subsystems

### 1. Plugin Lifecycle & Integration
The plugin is registered via `GhidraGPTPluginPackage` [src/main/java/ghidragpt/GhidraGPTPluginPackage.java:20-20](), which ensures it appears in the correct category within Ghidra's configuration menus [src/main/java/ghidragpt/GhidraGPTPluginPackage.java:7-14](). The `GhidraGPTPlugin` class manages the transition between program states (activation/deactivation) and ensures the user's configuration is loaded or prompted for on startup [src/main/java/ghidragpt/GhidraGPTPlugin.java:43-49]().

For details, see [Plugin Lifecycle & Ghidra Integration](#1.2).

### 2. User Interface & Console
The UI is centered around the `ghidragpt.ui.Provider`, a docking component that houses the GhidraGPT console and configuration panels [src/main/java/ghidragpt/GhidraGPTPlugin.java:45-45](). It handles the registration of context-menu actions in the Listing and Decompiler views [README.md:32-35](). Results from the LLM are streamed in real-time to a dedicated `JTextPane`-based console.

### 3. Analysis & API Services
The `CodeAnalysis` service acts as the bridge between Ghidra's decompiler and the LLM. It extracts the `HighFunction` symbols, constructs prompts using the `PromptBuilder` utility, and dispatches them to the `APIClient`. The `APIClient` supports multiple providers including OpenAI, Anthropic, and Ollama [README.md:62-76]().

### 4. Data Flow: From Decompiler to Database
This diagram maps the technical path from a code entity (a function) to the natural language transformation and back to the Ghidra database.

```mermaid
graph LR
    subgraph "Ghidra Database"
        GDB[("Function Symbols / Types")]
    end

    subgraph "Extraction & Prompting"
        DEC["Decompiler Output"]
        PB["PromptBuilder"]
    end

    subgraph "Processing"
        AC["APIClient.sendRequest()"]
        RP["ResponseParser"]
    end

    GDB --> DEC
    DEC --> PB
    PB --> AC
    AC -- "Streaming Text" --> RP
    RP -- "Structured Suggestions" --> GDB
```
**Sources:** [README.md:16-18](), [src/main/java/ghidragpt/GhidraGPTPlugin.java:112-114]()

## Getting Started
To use GhidraGPT, you must build the extension using Maven, install the resulting ZIP file into Ghidra, and configure an API key for your preferred provider [README.md:39-60]().

For details, see [Getting Started & Installation](#1.1).

## Technical Specifications
*   **Target Ghidra Version:** 12.1.x [README.md:87-87]()
*   **Required JDK:** 21+ [README.md:88-88]()
*   **Configuration Storage:** `~/.ghidragpt/config.properties` [README.md:60-60]()
*   **Security:** API keys are obfuscated using XOR (Note: this is not encryption) [README.md:60-60]()

**Sources:** [README.md:85-91](), [src/main/java/ghidragpt/GhidraGPTPlugin.java:21-28]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Module.manifest](Module.manifest)
- [README.md](README.md)
- [extension.properties](extension.properties)
- [pom.xml](pom.xml)
- [src/assembly/ghidra-extension.xml](src/assembly/ghidra-extension.xml)

</details>



This page provides a comprehensive technical guide for building, packaging, and installing the GhidraGPT extension. It covers the system requirements, the Maven-based build lifecycle, and the initial configuration steps required to bridge the Ghidra environment with Large Language Model (LLM) providers.

## Prerequisites

To build and run GhidraGPT, the following environment specifications must be met:

| Component | Requirement | Note |
| :--- | :--- | :--- |
| **Ghidra** | 12.1.x | Compatible with the version declared in `extension.properties`. |
| **JDK** | 21+ | Required by Ghidra 12.x for runtime and compilation. |
| **Maven** | 3.x+ | Primary build system for dependency management and packaging. |
| **Network** | Outbound HTTPS | Required for LLM API communication (except for local Ollama). |

**Sources:** [README.md:85-91](), [extension.properties:5-5]()

---

## Build System Architecture

GhidraGPT uses Maven to manage a hybrid dependency model. While standard libraries are bundled, Ghidra's internal framework JARs are treated as `system` scoped dependencies to ensure the plugin remains lightweight and compatible with the host installation.

### Dependency Strategy
The `pom.xml` defines two distinct categories of dependencies:
1.  **System-Scoped (Ghidra Framework):** These include `Generic.jar`, `SoftwareModeling.jar`, `Decompiler.jar`, and `Base.jar`. They are resolved at build-time via the `GHIDRA_INSTALL_DIR` environment variable. [pom.xml:23-86]()
2.  **Bundled (External Libraries):** Libraries like `okhttp` (HTTP client) and `jackson` (JSON processing) are shaded into the final artifact to avoid classpath conflicts within Ghidra. [pom.xml:89-108]()

### Build Lifecycle Diagram
The following diagram illustrates the transformation from source code to a Ghidra-ready extension ZIP.

**Extension Build Flow**
```mermaid
graph TD
    subgraph "Source Space"
        SRC["Java Source Code"]
        PROP["extension.properties"]
        MAN["Module.manifest"]
    end

    subgraph "Maven Lifecycle (mvn package)"
        COMP["maven-compiler-plugin<br/>(Target: Java 11)"]
        SHADE["maven-shade-plugin<br/>(Fat JAR Creation)"]
        ASM["maven-assembly-plugin<br/>(ZIP Packaging)"]
    end

    subgraph "Output Artifacts"
        JAR["target/GhidraGPT-1.3.0.jar"]
        ZIP["target/GhidraGPT-1.3.0.zip"]
    end

    SRC --> COMP
    COMP --> SHADE
    SHADE --> JAR
    JAR --> ASM
    PROP --> ASM
    MAN --> ASM
    ASM --> ZIP
```
**Sources:** [pom.xml:119-175](), [src/assembly/ghidra-extension.xml:1-38]()

---

## Building and Packaging

To build the extension, the `GHIDRA_INSTALL_DIR` must be exported so Maven can locate the necessary Ghidra binaries.

### Compilation and Shading
The `maven-compiler-plugin` targets Java 11 to maintain compatibility with Ghidra's module loader, even though the build environment requires JDK 21 [pom.xml:17-18](). The `maven-shade-plugin` then creates a "fat JAR" and strips signature files from dependencies to prevent `SecurityException` during loading [pom.xml:165-172]().

### Assembly Execution
The final step uses the assembly descriptor at `src/assembly/ghidra-extension.xml`. It structures the ZIP file as follows:
-   `lib/`: Contains the shaded `GhidraGPT-<version>.jar`. [src/assembly/ghidra-extension.xml:11-17]()
-   Root: Contains `extension.properties` and `Module.manifest`. [src/assembly/ghidra-extension.xml:18-26]()
-   `data/`: Includes any auxiliary data files. [src/assembly/ghidra-extension.xml:29-37]()

**Execution Command:**
```bash
GHIDRA_INSTALL_DIR=/path/to/ghidra mvn clean package
```
**Sources:** [README.md:47-51](), [pom.xml:144-175]()

---

## Installation into Ghidra

Once the `target/GhidraGPT-<version>.zip` is generated, follow these steps to integrate it into the Ghidra toolset:

1.  **Load Extension:** In the Ghidra Project Window, navigate to `File` → `Install Extensions`.
2.  **Import ZIP:** Click the `+` (Add) button and select the generated ZIP file. [README.md:53-55]()
3.  **Restart:** Ghidra requires a restart to process the new `Module.manifest` and add the JAR to the classpath. [README.md:55-55]()
4.  **Enable Plugin:** Upon restart, Ghidra may prompt to enable the plugin. Alternatively, use `File` → `Configure` → `GhidraGPT` and check `GhidraGPTPlugin`. [README.md:56-56]()

---

## First-Run Configuration

After installation, the plugin requires configuration to communicate with an LLM provider.

### Configuration Persistence Entity Map
The following diagram maps the UI configuration components to the underlying persistence logic and file system.

**Configuration Data Flow**
```mermaid
graph LR
    subgraph "Code Entity Space"
        UI["ghidragpt.ui.ConfigurationPanel"]
        MGR["ghidragpt.service.ConfigurationManager"]
        FILE["~/.ghidragpt/config.properties"]
    end

    subgraph "Data Actions"
        KEY["API Key (XOR Obfuscated)"]
        PROV["Provider/Model Selection"]
        TIMEOUT["Request Timeout"]
    end

    UI -- "saveConfiguration()" --> MGR
    MGR -- "encryptApiKey()" --> KEY
    MGR -- "Properties.store()" --> FILE
    FILE -- "Properties.load()" --> MGR
    MGR -- "decryptApiKey()" --> UI
```

### Setup Steps
1.  **Open Panel:** Access the GhidraGPT configuration panel (typically docked or via the plugin menu).
2.  **Select Provider:** Choose from supported providers like OpenAI, Anthropic, or local Ollama instances. [README.md:64-75]()
3.  **API Credentials:** Enter the API key. The `ConfigurationManager` will obfuscate this key using a basic XOR scheme before writing it to the local file system. [README.md:60-60]()
4.  **Fetch Models:** For most cloud providers, use the "Fetch Models" button to populate the model selection dropdown dynamically. [README.md:36-36]()
5.  **Test Connection:** Verify the configuration by performing a test request before attempting function analysis. [README.md:59-59]()

**Sources:** [README.md:58-60](), [pom.xml:9-9]()

---

# Page: Plugin Lifecycle & Ghidra Integration

# Plugin Lifecycle & Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension.properties](extension.properties)
- [src/main/java/ghidragpt/GhidraGPTPlugin.java](src/main/java/ghidragpt/GhidraGPTPlugin.java)
- [src/main/java/ghidragpt/GhidraGPTPluginPackage.java](src/main/java/ghidragpt/GhidraGPTPluginPackage.java)

</details>



This page documents how **GhidraGPT** integrates into the Ghidra framework, covering its registration, discovery, and the lifecycle management of the plugin within the Ghidra ecosystem.

## Plugin Registration & Discovery

GhidraGPT is discovered by Ghidra's `ExtensionManager` through two primary mechanisms: the `extension.properties` file and the `PluginPackage` registration.

### Extension Properties
The `extension.properties` file provides the metadata required for the Ghidra Extension Manager to identify the plugin version and compatibility.
*   **Name:** GhidraGPT [extension.properties:1]()
*   **Author:** Mohamed Benchikh [extension.properties:3]()
*   **Created On:** 2025-09-07 [extension.properties:4]()

### PluginPackage Registration
To avoid being categorized as "Miscellaneous" and to suppress framework warnings, the plugin implements `GhidraGPTPluginPackage`. This class extends `ghidra.framework.plugintool.util.PluginPackage` and is marked as an `ExtensionPoint`, allowing Ghidra to discover it automatically via classpath scanning [src/main/java/ghidragpt/GhidraGPTPluginPackage.java:7-19]().

*   **Package Name:** `GhidraGPT` [src/main/java/ghidragpt/GhidraGPTPluginPackage.java:22]()
*   **Description:** "LLM-assisted reverse engineering: explain, rewrite, and audit decompiled functions." [src/main/java/ghidragpt/GhidraGPTPluginPackage.java:26]()

### Registration Data Flow
The following diagram illustrates how the `PluginPackage` metadata links to the `GhidraGPTPlugin` definition.

**Registration Linkage Diagram**
```mermaid
graph TD
    subgraph "Ghidra Framework Space"
        "ExtensionManager" --> |"scans"| "PluginPackage (ExtensionPoint)"
        "PluginTool" --> |"groups by"| "PluginPackage"
    end

    subgraph "Code Entity Space"
        "GhidraGPTPluginPackage"["GhidraGPTPluginPackage.java"]
        "GhidraGPTPlugin"["GhidraGPTPlugin.java"]
        
        "GhidraGPTPluginPackage" -.-> |"defines NAME"| "NAME_CONST"["NAME = 'GhidraGPT'"]
        "GhidraGPTPlugin" -.-> |"@PluginInfo"| "PLUGIN_INFO"["packageName = GhidraGPTPluginPackage.NAME"]
        
        "NAME_CONST" --- "PLUGIN_INFO"
    end
```
**Sources:** [src/main/java/ghidragpt/GhidraGPTPluginPackage.java:20-28](), [src/main/java/ghidragpt/GhidraGPTPlugin.java:21-29]()

---

## ProgramPlugin Lifecycle

The `GhidraGPTPlugin` class extends `ghidra.app.plugin.ProgramPlugin`, which provides hooks into the lifecycle of the Ghidra tool and the currently loaded program [src/main/java/ghidragpt/GhidraGPTPlugin.java:29]().

### 1. Initialization (`init`)
When the plugin is loaded into a Ghidra tool, the `init()` method is called.
*   It instantiates the `Provider` (the UI component) [src/main/java/ghidragpt/GhidraGPTPlugin.java:45]().
*   It triggers `checkAndShowConfigurationIfNeeded()` to verify if the plugin has valid API credentials [src/main/java/ghidragpt/GhidraGPTPlugin.java:48]().

### 2. Configuration Check
The plugin checks for the existence of the configuration file and valid settings via `ConfigurationManager`.
*   If unconfigured, it prompts the user via `JOptionPane` to open the configuration tab [src/main/java/ghidragpt/GhidraGPTPlugin.java:55-73]().
*   If configured, it synchronizes the `APIClient` state with the persisted settings (Provider, Model, Timeout, etc.) [src/main/java/ghidragpt/GhidraGPTPlugin.java:75-80]().

### 3. Program Activation & Deactivation
The plugin tracks the active `Program` to ensure the UI and analysis services are context-aware.
*   **`programActivated(Program program)`**: Notifies the `Provider` that a new program context is available and re-verifies configuration [src/main/java/ghidragpt/GhidraGPTPlugin.java:90-95]().
*   **`programDeactivated(Program program)`**: Notifies the `Provider` to clear or disable program-specific UI elements [src/main/java/ghidragpt/GhidraGPTPlugin.java:98-102]().

### 4. Disposal (`dispose`)
When the plugin is removed or the tool is closed, `dispose()` ensures resources are freed.
*   Calls `provider.dispose()` to clean up UI components and background tasks [src/main/java/ghidragpt/GhidraGPTPlugin.java:107]().

### Lifecycle Execution Flow
The diagram below shows the sequence of events from plugin instantiation to program interaction.

**Lifecycle Interaction Diagram**
```mermaid
sequenceDiagram
    participant GT as Ghidra Tool
    participant P as GhidraGPTPlugin
    participant C as ConfigurationManager
    participant UI as Provider
    participant API as APIClient

    GT->>P: new GhidraGPTPlugin(tool)
    P->>API: new APIClient()
    P->>C: new ConfigurationManager()
    
    GT->>P: init()
    P->>UI: new Provider(this, name)
    P->>C: isConfigured()
    alt Configured
        P->>API: setApiKey(key)
        P->>API: setProvider(prov)
    else Not Configured
        P->>UI: showConfigurationTab()
    end

    GT->>P: programActivated(program)
    P->>UI: programActivated(program)
    
    GT->>P: dispose()
    P->>UI: dispose()
```
**Sources:** [src/main/java/ghidragpt/GhidraGPTPlugin.java:36-110]()

---

## Integration Components

The plugin acts as the central coordinator between the Ghidra framework and the internal GhidraGPT services.

| Component | Role | Source |
| :--- | :--- | :--- |
| `APIClient` | Manages LLM communication and state (API keys, models). | [src/main/java/ghidragpt/service/APIClient.java]() |
| `ConfigurationManager` | Handles persistence of settings in `~/.ghidragpt/config.properties`. | [src/main/java/ghidragpt/config/ConfigurationManager.java]() |
| `Provider` | The `DockingComponentProvider` that hosts the GhidraGPT UI. | [src/main/java/ghidragpt/ui/Provider.java]() |

### Data Flow: Config to Service
When `checkAndShowConfigurationIfNeeded` is called, the following data mapping occurs:

| Source (ConfigurationManager) | Destination (APIClient) |
| :--- | :--- |
| `getApiKey()` | `setApiKey(String)` |
| `getProvider()` | `setProvider(GPTProvider)` |
| `getModel()` | `setModel(String)` |
| `getTimeoutSeconds()` | `setTimeoutSeconds(int)` |

**Sources:** [src/main/java/ghidragpt/GhidraGPTPlugin.java:75-80]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/ghidragpt.theme.properties](data/ghidragpt.theme.properties)
- [src/main/java/ghidragpt/ui/ConfigurationPanel.java](src/main/java/ghidragpt/ui/ConfigurationPanel.java)
- [src/main/java/ghidragpt/ui/Console.java](src/main/java/ghidragpt/ui/Console.java)
- [src/main/java/ghidragpt/ui/Provider.java](src/main/java/ghidragpt/ui/Provider.java)

</details>



The GhidraGPT user interface provides a centralized environment for configuring LLM providers and viewing analysis results directly within the Ghidra toolset. It is implemented as a docking component that integrates with Ghidra's `ComponentProvider` framework, allowing users to dock the GPT interface alongside the Decompiler or Listing views.

### System UI Architecture

The UI is divided into three primary functional areas: action registration via the context menu, a configuration interface for API management, and a dedicated streaming console for real-time AI feedback.

**UI Component Relationship**

```mermaid
graph TD
    subgraph "Ghidra UI Space"
        A["GhidraGPTPlugin"] -- "registers" --> B["ghidragpt.ui.Provider"]
        B -- "adds to" --> C["Ghidra Tool Window"]
    end

    subgraph "ghidragpt.ui.Provider (Docking)"
        B -- "contains" --> D["ghidragpt.ui.ConfigurationPanel"]
        B -- "contains" --> E["ghidragpt.ui.Console"]
        B -- "registers" --> F["DockingAction (Rewrite/Audit/Explain)"]
    end

    subgraph "Data Flow"
        F -- "triggers" --> G["ghidragpt.service.CodeAnalysis"]
        G -- "streams text to" --> E
        D -- "updates" --> H["ghidragpt.config.ConfigurationManager"]
    end
```
Sources: [src/main/java/ghidragpt/ui/Provider.java:32-71](), [src/main/java/ghidragpt/ui/ConfigurationPanel.java:30-32]()

---

### UI Components

#### Provider (Docking Component)
The `Provider` class [src/main/java/ghidragpt/ui/Provider.java:32]() is the primary entry point for the UI. It manages the lifecycle of the GhidraGPT window and handles context-menu action registration. It uses `JTabbedPane` [src/main/java/ghidragpt/ui/Provider.java:56]() to toggle between setup and active analysis results.

*   **Context Resolution**: The provider determines the target function for analysis by inspecting `DecompilerActionContext` or `ListingActionContext` [src/main/java/ghidragpt/ui/Provider.java:158-183]().
*   **Action Dispatch**: It defines the "Rewrite", "Audit", and "Explain" actions found under the `GhidraGPT` right-click menu [src/main/java/ghidragpt/ui/Provider.java:94-99]().

For details, see [Provider (Docking Component & Action Registration)](#2.1).

#### GhidraGPT Console
The `Console` [src/main/java/ghidragpt/ui/Console.java:14]() provides a specialized output stream for LLM responses. Unlike the standard Ghidra console, it supports rich text styling and real-time token streaming.

*   **Styling Engine**: Uses `StyledDocument` and `StyleConstants` to differentiate between timestamps, function names, headers, and errors [src/main/java/ghidragpt/ui/Console.java:68-105]().
*   **Thread Safety**: All UI updates are wrapped in `SwingUtilities.invokeLater` to ensure compatibility with background analysis tasks [src/main/java/ghidragpt/ui/Console.java:167]().

For details, see [GhidraGPT Console](#2.2).

#### Configuration Panel
The `ConfigurationPanel` [src/main/java/ghidragpt/ui/ConfigurationPanel.java:14]() manages the connection settings for various LLM backends. It provides a `GridBagLayout` form for entering API keys, selecting models, and adjusting inference parameters like temperature and max tokens.

*   **Dynamic UI**: The panel toggles visibility for the `customApiUrlField` based on whether an OpenAI-compatible provider or Ollama is selected [src/main/java/ghidragpt/ui/ConfigurationPanel.java:172-180]().
*   **Model Discovery**: Includes a `fetchModels` button that queries the selected provider's API to populate available models in a `JComboBox` [src/main/java/ghidragpt/ui/ConfigurationPanel.java:67-70]().

For details, see [Configuration Panel](#2.3).

---

### UI to Code Entity Mapping

The following diagram bridges the visual components seen by the user to the underlying Java classes and data structures that drive them.

**UI-to-Code Mapping**

```mermaid
graph LR
    subgraph "Visual Component"
        V1["'GhidraGPT' Context Menu"]
        V2["'Configuration' Tab"]
        V3["'Console' Tab"]
        V4["'Fetch' Button"]
    end

    subgraph "Code Entity (ghidragpt.ui)"
        C1["DockingAction"]
        C2["ConfigurationPanel"]
        C3["Console"]
        C4["fetchModels()"]
    end

    subgraph "Logic & Data"
        L1["ghidragpt.service.CodeAnalysis"]
        L2["ghidragpt.config.ConfigurationManager"]
        L3["ghidragpt.service.APIClient"]
    end

    V1 --> C1
    V2 --> C2
    V3 --> C3
    V4 --> C4

    C1 -- "executes" --> L1
    C2 -- "persists via" --> L2
    C4 -- "requests from" --> L3
```
Sources: [src/main/java/ghidragpt/ui/Provider.java:94-156](), [src/main/java/ghidragpt/ui/ConfigurationPanel.java:159-170](), [src/main/java/ghidragpt/ui/Console.java:162-164]()

### Theming and Appearance
GhidraGPT utilizes a custom theme properties file to define colors for LLM-enhanced code and console output.

| Property | Default Hex | Usage |
| :--- | :--- | :--- |
| `color.bg.plugin.ghidragpt.analyzed` | `#3d2929` | Background for code blocks analyzed by GPT |
| `color.fg.plugin.ghidragpt.analyzed` | `#ff6b6b` | Foreground for analyzed function text |
| `color.bg.plugin.ghidragpt.variable.renamed` | `#2d3a4d` | Background for variables renamed by the LLM |

Sources: [data/ghidragpt.theme.properties:6-9]()

---

# Page: Provider (Docking Component & Action Registration)

# Provider (Docking Component & Action Registration)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/ui/Provider.java](src/main/java/ghidragpt/ui/Provider.java)

</details>



The `ghidragpt.ui.Provider` class serves as the primary user interface controller for the GhidraGPT plugin. It extends Ghidra's `ComponentProvider` to integrate into the tool's docking system, manages the configuration and console tabs, and registers the context-menu actions that trigger LLM analysis workflows.

## Component Architecture

The `Provider` initializes a `JTabbedPane` containing two primary views: a `ConfigurationPanel` for provider settings and a `Console` for displaying real-time analysis output [src/main/java/ghidragpt/ui/Provider.java:50-67](). It acts as the bridge between the Ghidra UI context (Decompiler or Listing) and the `CodeAnalysis` service layer.

### UI Structure and Lifecycle
The provider is registered with a default position at the bottom of the Ghidra workspace [src/main/java/ghidragpt/ui/Provider.java:47](). It is marked as transient, meaning it can be closed and reopened via the plugin [src/main/java/ghidragpt/ui/Provider.java:48]().

| Component | Responsibility |
| :--- | :--- |
| `ConfigurationPanel` | Handles API key entry, model selection, and provider routing [src/main/java/ghidragpt/ui/Provider.java:52](). |
| `Console` | Displays streaming text, status messages, and analysis headers [src/main/java/ghidragpt/ui/Provider.java:53](). |
| `JTabbedPane` | Manages switching between the "Configuration" and "Console" views [src/main/java/ghidragpt/ui/Provider.java:56-66](). |

**Sources:** [src/main/java/ghidragpt/ui/Provider.java:32-71]()

## Action Registration & Context Resolution

The `Provider` registers three main `DockingAction` objects into the Ghidra tool. These actions appear in the "GhidraGPT" sub-menu when right-clicking in the Decompiler or Listing windows [src/main/java/ghidragpt/ui/Provider.java:114, 133, 152]().

### Context Discovery Logic
Before an action is enabled, the `isValidFunctionContext` method determines if the current UI focus contains a valid `Function` object [src/main/java/ghidragpt/ui/Provider.java:158]().

1.  **Decompiler Context**: Checks `DecompilerActionContext` for an active function [src/main/java/ghidragpt/ui/Provider.java:160-163]().
2.  **Listing Context**: Checks `ListingActionContext`. It first attempts to find a function at the exact `Address`, then falls back to `getFunctionContaining(address)` if the cursor is inside a function body [src/main/java/ghidragpt/ui/Provider.java:166-183]().
3.  **Program Context**: A generic fallback that attempts to resolve the function from the active component provider [src/main/java/ghidragpt/ui/Provider.java:186-195]().

### Action Definitions
| Action Name | Internal ID | Description |
| :--- | :--- | :--- |
| **Rewrite** | `createEnhanceFunctionAction` | Recovers symbol names, types, prototypes, and comments [src/main/java/ghidragpt/ui/Provider.java:101-118](). |
| **Audit** | `createVulnerabilityAction` | Reviews code for security issues like buffer overflows [src/main/java/ghidragpt/ui/Provider.java:120-137](). |
| **Explain** | `createExplainAction` | Generates a natural language explanation of function logic [src/main/java/ghidragpt/ui/Provider.java:139-156](). |

**Sources:** [src/main/java/ghidragpt/ui/Provider.java:94-195]()

## Analysis Execution Flow

When an action is triggered (e.g., `Rewrite`), the `Provider` switches the UI to the Console tab and dispatches the task to a background thread to prevent UI freezing [src/main/java/ghidragpt/ui/Provider.java:214-220]().

### Task Management
The provider utilizes `SwingUtilities.invokeLater` for UI updates and standard Java threads for the analysis execution [src/main/java/ghidragpt/ui/Provider.java:217](). It ensures that the `CodeAnalysis` service is initialized with the current program context before starting the workflow [src/main/java/ghidragpt/ui/Provider.java:211-213]().

### Data Flow: Context to Analysis
The following diagram illustrates how a user interaction in the Ghidra "Code Entity Space" (Listing/Decompiler) is translated into a request in the "Natural Language Space" (LLM).

**Context Resolution and Analysis Dispatch**
```mermaid
graph TD
    subgraph "Ghidra UI (Code Entity Space)"
        A["DecompilerActionContext / ListingActionContext"] --> B["Provider.isValidFunctionContext()"]
        B -- "Function Found" --> C["DockingAction.actionPerformed()"]
    end

    subgraph "UI Logic (Provider)"
        C --> D["Provider.switchToConsoleTab()"]
        D --> E["Provider.runAnalysisTask()"]
    end

    subgraph "Service Layer (Analysis Space)"
        E --> F["new Thread(...)"]
        F --> G["CodeAnalysis.rewriteFunction(Function)"]
        G --> H["CodeAnalysis.detectVulnerabilities(Function)"]
        G --> I["CodeAnalysis.explainFunction(Function)"]
    end

    subgraph "Output (Console)"
        G & H & I --> J["Console.appendStreamingText()"]
    end
```
**Sources:** [src/main/java/ghidragpt/ui/Provider.java:84-87, 101-156, 211-250]()

## Threading and Resource Management

To maintain responsiveness, the `Provider` manages the lifecycle of the `CodeAnalysis` service.

*   **Initialization**: The `analysisService` is instantiated lazily or updated when the `currentProgram` changes [src/main/java/ghidragpt/ui/Provider.java:211-213]().
*   **Background Execution**: Every analysis request (Rewrite, Audit, Explain) is wrapped in a `runAnalysisTask` call, which spawns a new `Thread` [src/main/java/ghidragpt/ui/Provider.java:217-220]().
*   **Cleanup**: When the provider is disposed or the program is closed, it calls `analysisService.dispose()` to release the `DecompInterface` and other resources [src/main/java/ghidragpt/ui/Provider.java:280-285]().

**Analysis Task Threading Model**
```mermaid
sequenceDiagram
    participant U as User (UI)
    participant P as Provider
    participant T as Background Thread
    participant S as CodeAnalysis Service
    participant C as Console (UI)

    U->>P: Clicks "Audit" Action
    P->>P: switchToConsoleTab()
    P->>T: Start Thread(runAnalysisTask)
    activate T
    T->>S: detectVulnerabilities(function)
    activate S
    S->>C: appendStreamingText("Analyzing...")
    S-->>T: Analysis Result
    deactivate S
    T->>P: Task Completed
    deactivate T
```
**Sources:** [src/main/java/ghidragpt/ui/Provider.java:211-225, 276-286]()

---

# Page: GhidraGPT Console

# GhidraGPT Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/ghidragpt.theme.properties](data/ghidragpt.theme.properties)
- [src/main/java/ghidragpt/ui/Console.java](src/main/java/ghidragpt/ui/Console.java)

</details>



The `ghidragpt.ui.Console` class provides a dedicated, real-time streaming output interface for GhidraGPT analysis results [src/main/java/ghidragpt/ui/Console.java:11-14](). It serves as the primary feedback mechanism for the user, displaying status updates, function analysis headers, and live-streamed tokens from Large Language Models (LLMs).

## UI Architecture and Styling Engine

The console is built upon a `JTextPane` utilizing a `StyledDocument` to support rich text formatting and multi-colored output [src/main/java/ghidragpt/ui/Console.java:16-17](). It employs a dark-themed aesthetic with specific styles mapped to different semantic categories of messages.

### Style Definitions
The `initializeStyles()` method configures the visual appearance of various message components [src/main/java/ghidragpt/ui/Console.java:68-105]():

| Style Name | Purpose | Visual Characteristics |
| :--- | :--- | :--- |
| `timestamp` | Time of message | Subtle blue-gray, italic [src/main/java/ghidragpt/ui/Console.java:70-73]() |
| `function` | Target function name | Bright cyan, bold [src/main/java/ghidragpt/ui/Console.java:76-78]() |
| `result` | LLM generated content | Clean white [src/main/java/ghidragpt/ui/Console.java:81-83]() |
| `error` | Failure notifications | Bright red, bold [src/main/java/ghidragpt/ui/Console.java:86-88]() |
| `success` | Completion status | Soft green [src/main/java/ghidragpt/ui/Console.java:91-93]() |
| `warning` | Potential issues | Golden yellow, bold [src/main/java/ghidragpt/ui/Console.java:96-98]() |
| `header` | Analysis task start | Purple, bold, 14pt [src/main/java/ghidragpt/ui/Console.java:101-104]() |

### Message Types
The `MessageType` enum defines the categories of information that can be rendered in the console [src/main/java/ghidragpt/ui/Console.java:162-164]():
*   `INFO`, `SUCCESS`, `ERROR`, `WARNING`: General status updates.
*   `FUNCTION`: Highlights the specific function currently being analyzed.
*   `RESULT`: Standard output for LLM responses.
*   `HEADER`: Large, prominent text used for initializing new analysis tasks.

**Sources:** [src/main/java/ghidragpt/ui/Console.java:16-105](), [src/main/java/ghidragpt/ui/Console.java:162-164]()

---

## Data Flow: From LLM Stream to UI

The console is designed to handle asynchronous updates from background analysis threads. It ensures thread safety by wrapping all document mutations in `SwingUtilities.invokeLater` [src/main/java/ghidragpt/ui/Console.java:167]().

### Streaming Token Rendering
Real-time streaming is implemented via `appendStreamingText(String text)`. This method allows the UI to display tokens as they arrive from the API provider without waiting for the full response to complete [src/main/java/ghidragpt/ui/Console.java:214-222]().

**Console Update Logic**
Title: "Analysis Streaming Sequence"
```mermaid
sequenceDiagram
    participant LLM as "APIClient / StreamCallback"
    participant Console as "ghidragpt.ui.Console"
    participant Swing as "Swing Event Dispatch Thread"
    participant Doc as "StyledDocument"

    LLM->>Console: appendStreamingText("token")
    Console->>Swing: invokeLater()
    Swing->>Doc: insertString(len, "token", resultStyle)
    Swing->>Console: setCaretPosition(len)
```
**Sources:** [src/main/java/ghidragpt/ui/Console.java:214-222](), [src/main/java/ghidragpt/ui/Console.java:167-170]()

---

## Analysis Header Rendering

When a new analysis task begins (e.g., Explain Function or Rewrite Function), the `Provider` calls `appendMessage` with `MessageType.HEADER`. This creates a visual separator in the console [src/main/java/ghidragpt/ui/Console.java:166-180]().

**Code Entity to Visual Space Mapping**
Title: "Analysis Header Logic Mapping"
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Provider.java"] -- "calls" --> B["Console.appendMessage()"]
        B -- "uses" --> C["MessageType.HEADER"]
    end

    subgraph "Natural Language Space"
        D["[HH:mm:ss]"] -- "timestampStyle" --> G["Console UI"]
        E["🚀 ANALYSIS START"] -- "headerStyle" --> G
        F["Function: _main"] -- "functionStyle" --> G
    end

    C -.-> E
```
**Sources:** [src/main/java/ghidragpt/ui/Console.java:166-180](), [src/main/java/ghidragpt/ui/Console.java:101-104]()

---

## Theme and Configuration

The console integrates with the Ghidra theme system via `ghidragpt.theme.properties`. This allows the plugin to maintain a consistent look even when Ghidra's global theme changes.

### Theme Properties
The following properties define colors used for highlighting modified code and renamed variables within the decompiler view, which are often triggered by actions initiated or logged in the console [data/ghidragpt.theme.properties:5-9]():

*   `color.bg.plugin.ghidragpt.analyzed`: Background color for code blocks processed by the LLM (`#3d2929`) [data/ghidragpt.theme.properties:6]().
*   `color.fg.plugin.ghidragpt.analyzed`: Foreground color for analyzed code (`#ff6b6b`) [data/ghidragpt.theme.properties:7]().
*   `color.bg.plugin.ghidragpt.variable.renamed`: Background for variables renamed by the plugin (`#2d3a4d`) [data/ghidragpt.theme.properties:8]().

### Toolbar Actions
The console includes a toolbar for user interaction [src/main/java/ghidragpt/ui/Console.java:107-132]():
*   **Clear Console**: Invokes `clearConsole()`, which resets the `StyledDocument` [src/main/java/ghidragpt/ui/Console.java:224-230]().
*   **Copy to Clipboard**: Invokes `copyToClipboard()`, allowing users to export analysis results [src/main/java/ghidragpt/ui/Console.java:232-238]().

**Sources:** [data/ghidragpt.theme.properties:1-10](), [src/main/java/ghidragpt/ui/Console.java:107-132](), [src/main/java/ghidragpt/ui/Console.java:224-238]()

---

# Page: Configuration Panel

# Configuration Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/config/ConfigurationManager.java](src/main/java/ghidragpt/config/ConfigurationManager.java)
- [src/main/java/ghidragpt/ui/ConfigurationPanel.java](src/main/java/ghidragpt/ui/ConfigurationPanel.java)

</details>



The `ConfigurationPanel` class is a Swing-based UI component that serves as the primary interface for managing LLM provider settings, API credentials, and model parameters. It acts as the bridge between the user's input and the persistent storage managed by `ConfigurationManager`, while also interacting with the `APIClient` to perform real-time model discovery and connection validation.

### UI Architecture and Layout

The panel uses a `GridBagLayout` to organize configuration fields into a structured form [ghidragpt/ui/ConfigurationPanel.java:34-37](). It manages several input components:
*   **Provider Selection**: A `JComboBox` for selecting the LLM backend (e.g., OpenAI, Anthropic, Ollama) [ghidragpt/ui/ConfigurationPanel.java:43]().
*   **Credential Entry**: A `JPasswordField` for API keys to ensure they are not visible in the UI [ghidragpt/ui/ConfigurationPanel.java:52]().
*   **Model Management**: A combo box paired with a "Fetch" button for dynamic model discovery [ghidragpt/ui/ConfigurationPanel.java:60-70]().
*   **Hyperparameters**: Spinners for `Max Tokens`, `Temperature`, and `Timeout` [ghidragpt/ui/ConfigurationPanel.java:88-110]().

#### Configuration Data Flow

The following diagram illustrates how the `ConfigurationPanel` interacts with the service and configuration layers to persist and validate settings.

**Configuration Flow Diagram**
```mermaid
graph TD
    subgraph "UI Layer (ghidragpt.ui)"
        CP["ConfigurationPanel"]
        CP -- "1. saveConfiguration()" --> CM
        CP -- "2. testConnection()" --> AC
        CP -- "3. fetchModels()" --> AC
    end

    subgraph "Persistence Layer (ghidragpt.config)"
        CM["ConfigurationManager"]
        CM -- "4. encryptApiKey()" --> XOR["XOR Obfuscation"]
        CM -- "5. properties.store()" --> File[("~/.ghidragpt/config.properties")]
    end

    subgraph "Service Layer (ghidragpt.service)"
        AC["APIClient"]
        AC -- "6. HTTP Request" --> Remote["LLM Provider API"]
    end
```
Sources: [ghidragpt/ui/ConfigurationPanel.java:14-32](), [ghidragpt/config/ConfigurationManager.java:75-89](), [ghidragpt/config/ConfigurationManager.java:107-113]()

### Provider-Specific Logic

The panel dynamically adjusts its visibility and requirements based on the selected `APIClient.GPTProvider`. This is handled in the `updateModelField()` method [ghidragpt/ui/ConfigurationPanel.java:172-187]().

| Provider Type | API Key Required | Custom URL Field | Notes |
| :--- | :--- | :--- | :--- |
| `OLLAMA` | No [ghidragpt/config/ConfigurationManager.java:185]() | No | Uses local endpoint by default. |
| `OPENAI_COMPATIBLE` | Yes [ghidragpt/config/ConfigurationManager.java:190]() | Yes | Used for LocalAI, vLLM, or LM Studio. |
| `OPENAI` / `ANTHROPIC` | Yes [ghidragpt/config/ConfigurationManager.java:192]() | No | Uses standard SaaS endpoints. |

Sources: [ghidragpt/ui/ConfigurationPanel.java:172-187](), [ghidragpt/config/ConfigurationManager.java:179-194]()

### Model Discovery and Connection Testing

#### Model Discovery (`fetchModels`)
When the user clicks the "Fetch" button, `ConfigurationPanel` invokes `fetchModels()`. This triggers a background `SwingWorker` that calls `apiClient.getModels()` [ghidragpt/ui/ConfigurationPanel.java:231-240]().
1.  The UI is updated to a "Fetching..." state [ghidragpt/ui/ConfigurationPanel.java:242]().
2.  If successful, the `modelCombo` is populated with the retrieved list of model strings [ghidragpt/ui/ConfigurationPanel.java:252-256]().
3.  If it fails, the status label displays the error in red [ghidragpt/ui/ConfigurationPanel.java:264-266]().

#### Connection Testing (`testConnection`)
The `testConnection()` method validates the current configuration without saving it [ghidragpt/ui/ConfigurationPanel.java:273]().
1.  It temporarily applies the current UI field values to the `apiClient` [ghidragpt/ui/ConfigurationPanel.java:277-283]().
2.  It sends a minimal "Hello" prompt to the provider via `apiClient.testConnection()` [ghidragpt/ui/ConfigurationPanel.java:291]().
3.  A successful response updates the `statusLabel` to green "Connection successful!" [ghidragpt/ui/ConfigurationPanel.java:302-304]().

**Component Interaction for Testing**
```mermaid
sequenceDiagram
    participant User
    participant CP as ConfigurationPanel
    participant AC as APIClient
    participant CM as ConfigurationManager

    User->>CP: Click "Test Connection"
    CP->>AC: setApiKey(apiKeyField.getText())
    CP->>AC: setProvider(providerCombo.getSelectedItem())
    CP->>AC: testConnection()
    AC-->>CP: boolean success
    alt Success
        CP->>CP: statusLabel.setText("Connection successful!")
    else Failure
        CP->>CP: statusLabel.setText("Connection failed: ...")
    end
```
Sources: [ghidragpt/ui/ConfigurationPanel.java:273-315](), [ghidragpt/service/APIClient.java:231-250]()

### Configuration Persistence

The `saveConfiguration()` method transfers values from the UI components back into the `ConfigurationManager` and triggers a file write [ghidragpt/ui/ConfigurationPanel.java:204-219]().

*   **API Key Security**: The key is passed to `configManager.setApiKey()`, which performs XOR-based obfuscation before storing it in the `Properties` object [ghidragpt/config/ConfigurationManager.java:107-113]().
*   **File Storage**: The configuration is saved to `~/.ghidragpt/config.properties` [ghidragpt/config/ConfigurationManager.java:16-17]().
*   **Validation**: The `configManager.isConfigured()` method is called to ensure all mandatory fields for the selected provider are populated before the plugin allows analysis tasks to proceed [ghidragpt/config/ConfigurationManager.java:179-194]().

Sources: [ghidragpt/ui/ConfigurationPanel.java:204-224](), [ghidragpt/config/ConfigurationManager.java:75-89](), [ghidragpt/config/ConfigurationManager.java:179-194]()

---

# Page: Analysis Service Layer

# Analysis Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/service/CodeAnalysis.java](src/main/java/ghidragpt/service/CodeAnalysis.java)
- [src/main/java/ghidragpt/service/FunctionAnalysis.java](src/main/java/ghidragpt/service/FunctionAnalysis.java)
- [src/main/java/ghidragpt/service/FunctionRewrite.java](src/main/java/ghidragpt/service/FunctionRewrite.java)
- [src/main/java/ghidragpt/service/VariableAnalysis.java](src/main/java/ghidragpt/service/VariableAnalysis.java)

</details>



The **Analysis Service Layer** is the core orchestration engine of GhidraGPT. It bridges the gap between Ghidra's static analysis data (Decompiler output, Symbol Tables, and Data Types) and Large Language Models (LLMs). This layer is responsible for extracting context from the binary, managing the lifecycle of decompiler interfaces, and executing specialized workflows for code enhancement, vulnerability detection, and explanation.

### Architecture Overview

The service layer is structured with `CodeAnalysis` as the central entry point. It delegates complex, stateful operations—specifically those involving database mutations—to the `FunctionRewrite` service. Supporting these services are domain models that categorize Ghidra entities to optimize LLM prompting.

#### Service Coordination Diagram
This diagram illustrates how the `CodeAnalysis` coordinator interacts with Ghidra's `DecompInterface` and the specialized `FunctionRewrite` sub-service.

```mermaid
graph TD
    subgraph "Ghidra Core"
        G_PROG["Program / DB"]
        G_DECOMP["DecompInterface"]
    end

    subgraph "Analysis Service Layer"
        CA["CodeAnalysis (Coordinator)"]
        FR["FunctionRewrite (Sub-service)"]
        FA["FunctionAnalysis (Domain Model)"]
        VA["VariableAnalysis (Domain Model)"]
    end

    subgraph "LLM Communication"
        API["APIClient"]
    end

    CA -->|Initializes| G_DECOMP
    CA -->|Delegates| FR
    FR -->|Populates| FA
    FA -->|Contains| VA
    FR -->|Requests Suggestions| API
    FR -->|Applies Mutations| G_PROG
    CA -->|Queries| G_DECOMP
```
**Sources:** [src/main/java/ghidragpt/service/CodeAnalysis.java:23-35](), [src/main/java/ghidragpt/service/FunctionRewrite.java:56-76]()

---

### Core Components

#### [CodeAnalysis: Orchestration & Workflows](#3.1)
The `CodeAnalysis` class serves as the primary API for the UI layer. It manages the `DecompInterface` lifecycle [src/main/java/ghidragpt/service/CodeAnalysis.java:37-46]() and dispatches high-level requests to the appropriate internal logic.
*   **Workflow Dispatch:** It handles `rewriteFunction`, `detectVulnerabilities`, and `explainFunction` [src/main/java/ghidragpt/service/CodeAnalysis.java:51-180]().
*   **UI Feedback:** It coordinates with the `Console` to provide real-time streaming updates to the user during long-running LLM requests [src/main/java/ghidragpt/service/CodeAnalysis.java:108-143]().

For details, see [CodeAnalysis: Orchestration & Workflows](#3.1).

#### [FunctionRewrite: Automated Code Enhancement](#3.2)
`FunctionRewrite` is a specialized service focused on "Human-in-the-loop" reverse engineering automation. Unlike simple explanation, this service modifies the Ghidra database based on LLM suggestions.
*   **Data Extraction:** It uses `HighFunction` and `HighSymbol` data from the decompiler to build a rich context for the LLM [src/main/java/ghidragpt/service/FunctionRewrite.java:102-110]().
*   **Transactional Updates:** It applies changes to function names, variable names, and data types using `GhidraFunctionModifier` and `HighFunctionDBUtil` [src/main/java/ghidragpt/service/FunctionRewrite.java:28-36]().

For details, see [FunctionRewrite: Automated Code Enhancement](#3.2).

#### [FunctionAnalysis & VariableAnalysis: Domain Models](#3.3)
These classes provide a semantic abstraction of Ghidra's low-level types, allowing the plugin to make "smart" decisions about what needs analysis.
*   **Heuristics:** `FunctionAnalysis` determines `FunctionComplexity` (SIMPLE to VERY_COMPLEX) based on instruction and parameter counts [src/main/java/ghidragpt/service/FunctionAnalysis.java:64-77]().
*   **Categorization:** `VariableAnalysis` identifies "temporary" or "stack" variables (e.g., `uVar1`, `local_10`) using regex patterns to prioritize them for renaming [src/main/java/ghidragpt/service/VariableAnalysis.java:25-43]().

For details, see [FunctionAnalysis & VariableAnalysis: Domain Models](#3.3).

---

### Mapping Code Entities to Analysis Space

The following diagram shows how Ghidra's internal objects are transformed into the domain models used by the service layer to generate prompts.

```mermaid
classDiagram
    class "ghidra.program.model.listing.Function" {
        +getName()
        +getParameters()
        +getReturnType()
    }
    class "ghidragpt.service.FunctionAnalysis" {
        +FunctionComplexity complexity
        +List~VariableAnalysis~ variables
        +needsAnalysis() bool
    }
    class "ghidragpt.service.VariableAnalysis" {
        +VariableCategory category
        +needsTypeAnalysis() bool
    }
    class "ghidra.program.model.listing.Parameter" {
        +getDataType()
        +getName()
    }

    "ghidra.program.model.listing.Function" ..> "ghidragpt.service.FunctionAnalysis" : "Analyzed by"
    "ghidra.program.model.listing.Parameter" ..> "ghidragpt.service.VariableAnalysis" : "Categorized as"
    "ghidragpt.service.FunctionAnalysis" *-- "ghidragpt.service.VariableAnalysis" : "Contains"
```
**Sources:** [src/main/java/ghidragpt/service/FunctionAnalysis.java:24-31](), [src/main/java/ghidragpt/service/VariableAnalysis.java:18-23]()

### Service Layer Responsibilities

| Service | Primary Responsibility | Key Method |
| :--- | :--- | :--- |
| `CodeAnalysis` | Orchestration & Decompiler Management | `rewriteFunction()` [src/main/java/ghidragpt/service/CodeAnalysis.java:51]() |
| `FunctionRewrite` | DB Mutation & JSON Response Handling | `rewriteFunction()` [src/main/java/ghidragpt/service/FunctionRewrite.java:81]() |
| `FunctionAnalysis` | Complexity Heuristics & Logic Gating | `determineComplexity()` [src/main/java/ghidragpt/service/FunctionAnalysis.java:64]() |
| `VariableAnalysis` | Variable Pattern Matching & Categorization | `categorizeVariable()` [src/main/java/ghidragpt/service/VariableAnalysis.java:25]() |

**Sources:** [src/main/java/ghidragpt/service/CodeAnalysis.java](), [src/main/java/ghidragpt/service/FunctionRewrite.java](), [src/main/java/ghidragpt/service/FunctionAnalysis.java](), [src/main/java/ghidragpt/service/VariableAnalysis.java]()

---

# Page: CodeAnalysis: Orchestration & Workflows

# CodeAnalysis: Orchestration & Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/service/CodeAnalysis.java](src/main/java/ghidragpt/service/CodeAnalysis.java)

</details>



The `CodeAnalysis` class serves as the central orchestration layer for GhidraGPT's LLM-powered features. It manages the lifecycle of the Ghidra decompiler, validates provider configurations, and dispatches specific analysis workflows—**Rewrite**, **Vulnerability Detection**, and **Explanation**—while handling real-time streaming feedback to the user via the `Console`.

## Architecture & Lifecycle

`CodeAnalysis` acts as a bridge between Ghidra's internal analysis engine (`DecompInterface`) and the external LLM services managed by `APIClient`.

### Initialization and Disposal
When the service is instantiated, it initializes the `FunctionRewrite` sub-service and creates a new `DecompInterface` instance [src/main/java/ghidragpt/service/CodeAnalysis.java:30-35](). Before any analysis that requires C-code representation, `initializeDecompiler` must be called to bind the decompiler to the current `Program` and set `DecompileOptions` [src/main/java/ghidragpt/service/CodeAnalysis.java:37-41]().

To prevent memory leaks and ensure Ghidra handles resource cleanup, the `dispose()` method explicitly releases the `DecompInterface` and the `FunctionRewrite` service [src/main/java/ghidragpt/service/CodeAnalysis.java:43-46]().

### Workflow Orchestration
The class dispatches three primary workflows:
1.  **`rewriteFunction`**: Delegates to `FunctionRewrite` for complex symbol renaming and type recovery [src/main/java/ghidragpt/service/CodeAnalysis.java:51-68]().
2.  **`detectVulnerabilities`**: Decompiles the function, extracts local symbols, and queries the LLM for security flaws [src/main/java/ghidragpt/service/CodeAnalysis.java:73-154]().
3.  **`explainFunction`**: Provides high-level natural language summaries of function logic [src/main/java/ghidragpt/service/CodeAnalysis.java:159-224]().

### Data Flow: Ghidra to LLM
The following diagram illustrates how Ghidra entities are transformed into LLM prompts and how the results are streamed back.

**Workflow: Function Analysis Data Flow**
```mermaid
graph TD
    subgraph "Ghidra Entity Space"
        A["ghidra.program.model.listing.Function"] --> B["DecompInterface.decompileFunction()"]
        B --> C["ghidra.app.decompiler.DecompileResults"]
        C --> D["DecompiledFunction.getC()"]
    end

    subgraph "Natural Language Space"
        D --> E["PromptBuilder.buildExplanationPrompt()"]
        E --> F["APIClient.sendRequest()"]
        F -- "SSE Stream" --> G["Console.appendStreamingText()"]
        F -- "Final Response" --> H["ResponseParser.extractExplanation()"]
    end

    H --> I["GhidraFunctionModifier.updateFunctionComment()"]
    I --> J["Ghidra Database (Program)"]
```
Sources: [src/main/java/ghidragpt/service/CodeAnalysis.java:161-173](), [src/main/java/ghidragpt/service/CodeAnalysis.java:188-213]()

---

## Analysis Workflows

### 1. Vulnerability Detection
This workflow focuses on identifying security weaknesses (e.g., buffer overflows, logic errors). It utilizes a reduced decompiler timeout (10 seconds) to maintain UI responsiveness [src/main/java/ghidragpt/service/CodeAnalysis.java:76]().

*   **Context Gathering**: It retrieves the `SymbolTable` for the function's entry point to provide the LLM with relevant naming context [src/main/java/ghidragpt/service/CodeAnalysis.java:84-88]().
*   **Prompting**: The `buildVulnerabilityPrompt` method (internal helper) formats the decompiled C code and symbol context into a security-focused instruction set [src/main/java/ghidragpt/service/CodeAnalysis.java:94]().

### 2. Function Explanation
This workflow generates a high-level overview of what the code does. Like vulnerability detection, it relies on `DecompileResults` [src/main/java/ghidragpt/service/CodeAnalysis.java:162-167]().

*   **Prompting**: It uses `buildExplanationPrompt` to ask the LLM for a summary of the function's purpose, parameters, and return values [src/main/java/ghidragpt/service/CodeAnalysis.java:173]().
*   **Post-Processing**: The resulting text is typically displayed in the `Console` and can be used to populate Ghidra comments.

### 3. Comprehensive Rewrite
Unlike the other two, `rewriteFunction` is an automated mutation workflow. It uses `FunctionRewrite.rewriteFunction` to perform a multi-stage analysis of `HighFunction` symbols and `HighVariable` instances [src/main/java/ghidragpt/service/CodeAnalysis.java:59-60]().

Sources: [src/main/java/ghidragpt/service/CodeAnalysis.java:51-154](), [src/main/java/ghidragpt/service/CodeAnalysis.java:159-224]()

---

## Console Streaming & UI Integration

`CodeAnalysis` implements the `APIClient.StreamCallback` interface anonymously within each workflow to provide real-time updates to the `ghidragpt.ui.Console`.

### Streaming Lifecycle
| Phase | Action | Code Reference |
| :--- | :--- | :--- |
| **Start** | `console.printAnalysisHeader` prints the model, provider, and prompt size. | [CodeAnalysis.java:100-102]() |
| **Progress** | `onPartialResponse` calls `console.appendStreamingText` to update the UI token-by-token. | [CodeAnalysis.java:125]() |
| **Completion** | `onComplete` calculates total duration and calls `console.printStreamComplete`. | [CodeAnalysis.java:133]() |
| **Error** | `onError` routes the exception message to `console.printStreamError`. | [CodeAnalysis.java:140]() |

**Sequence: Streaming Orchestration**
```mermaid
sequenceDiagram
    participant CA as CodeAnalysis
    participant AC as APIClient
    participant CN as Console
    participant LLM as LLM Provider

    CA->>CN: printAnalysisHeader("Vulnerability Detection", funcName, ...)
    CA->>AC: sendRequest(prompt, StreamCallback)
    AC->>LLM: POST /chat/completions (stream=true)
    loop Streaming
        LLM-->>AC: data: {"delta": {"content": "..."}}
        AC->>CA: onPartialResponse("...")
        CA->>CN: appendStreamingText("...")
    end
    LLM-->>AC: [DONE]
    AC->>CA: onComplete(fullContent)
    CA->>CN: printStreamComplete(duration, length)
```
Sources: [src/main/java/ghidragpt/service/CodeAnalysis.java:108-143]()

---

## Configuration & Validation

Before initiating any network request, `CodeAnalysis` performs a configuration check via `isServiceConfigured()`.

*   **Validation**: It checks if the `APIClient` has a valid provider and API key (if required by that provider) [src/main/java/ghidragpt/service/CodeAnalysis.java:53-55]().
*   **Error Handling**: If the check fails, `createConfigurationError()` generates a user-friendly message directing the user to the `ConfigurationPanel` [src/main/java/ghidragpt/service/CodeAnalysis.java:90-92]().

Sources: [src/main/java/ghidragpt/service/CodeAnalysis.java:53-55](), [src/main/java/ghidragpt/service/CodeAnalysis.java:90-92]()

---

# Page: FunctionRewrite: Automated Code Enhancement

# FunctionRewrite: Automated Code Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/service/FunctionRewrite.java](src/main/java/ghidragpt/service/FunctionRewrite.java)

</details>



The `FunctionRewrite` service is a high-level orchestration layer designed to perform multi-stage, automated code cleanup. Unlike simple explanation tasks, `FunctionRewrite` actively modifies the Ghidra database by synthesizing information from the decompiler, passing it through a Large Language Model (LLM), and applying a transactional series of mutations including renames, type resolution, and documentation.

## Pipeline Architecture

The enhancement process follows a rigid pipeline that bridges Ghidra's internal representation of code (Code Entity Space) with the LLM's reasoning capabilities (Natural Language Space).

### Data Flow Diagram

The following diagram illustrates the transformation of a raw `ghidra.program.model.listing.Function` into a fully enhanced code entity.

**FunctionRewrite Pipeline**
```mermaid
graph TD
    subgraph "Ghidra Code Entity Space"
        A["Function"] --> B["DecompInterface"]
        B --> C["HighFunction & HighSymbol Map"]
        C --> D["FunctionAnalysis & VariableAnalysis"]
    end

    subgraph "Natural Language Space"
        D --> E["PromptBuilder: ComprehensiveRewriteSpec"]
        E --> F["APIClient: LLM Request"]
        F --> G["Streaming Response (JSON)"]
    end

    subgraph "Ghidra Database Mutation"
        G --> H["ResponseParser (Regex Fallback)"]
        H --> I["GhidraFunctionModifier"]
        I --> J["ApplyFunctionSignatureCmd"]
        J --> K["Transaction: Commit Changes"]
    end

    style A stroke-width:2px
    style K stroke-width:2px
```
Sources: [src/main/java/ghidragpt/service/FunctionRewrite.java:81-160](), [src/main/java/ghidragpt/service/FunctionRewrite.java:248-264]()

## Implementation Details

### 1. Symbol Extraction and Domain Modeling
The process begins in `rewriteFunction` by initializing the `DecompInterface` [src/main/java/ghidragpt/service/FunctionRewrite.java:89-93](). It extracts the `HighFunction` to access the `LocalSymbolMap`, which provides more semantic information than the raw listing [src/main/java/ghidragpt/service/FunctionRewrite.java:102-109]().

Key Domain Models used:
*   **FunctionAnalysis**: Captures complexity and high-level function metadata [src/main/java/ghidragpt/service/FunctionRewrite.java:106]().
*   **VariableAnalysis**: Categorizes symbols (e.g., `STACK`, `PARAMETER`, `LOCAL`) to help the LLM prioritize meaningful names over temporary registers [src/main/java/ghidragpt/service/FunctionRewrite.java:109-110]().

### 2. Prompt Generation
The `generateComprehensiveRewritePrompt` method utilizes the `PromptBuilder` to construct a "Comprehensive Rewrite Specification" [src/main/java/ghidragpt/service/FunctionRewrite.java:113](). This prompt includes:
*   The decompiled C code.
*   A list of existing variable names and their storage types.
*   Instructions to return a structured JSON object containing `new_name`, `variables`, `refined_signature`, and `comment` [src/main/java/ghidragpt/service/FunctionRewrite.java:266-300]().

### 3. Response Processing and Parsing
The service uses a streaming callback mechanism to update the `ghidragpt.ui.Console` in real-time [src/main/java/ghidragpt/service/FunctionRewrite.java:132-154](). Once complete, the response is parsed:
*   **Primary Path**: `ObjectMapper` attempts to parse the response as a JSON object [src/main/java/ghidragpt/service/FunctionRewrite.java:172-175]().
*   **Fallback Path**: If the LLM includes conversational filler, a regex-based `ResponseParser` extracts the JSON block from markdown fences [src/main/java/ghidragpt/service/FunctionRewrite.java:185-200]().

### 4. Database Mutation (The "Apply" Phase)
Applying the changes is a multi-step transactional process to ensure database integrity.

| Mutation Task | Implementation Class | Logic |
| :--- | :--- | :--- |
| **Function Rename** | `GhidraFunctionModifier` | Checks for name collisions in the `SymbolTable` before applying [src/main/java/ghidragpt/service/FunctionRewrite.java:348-355](). |
| **Signature Update** | `ApplyFunctionSignatureCmd` | Uses `FunctionSignatureParser` to resolve new types (e.g., `int` to `char*`) [src/main/java/ghidragpt/service/FunctionRewrite.java:363-380](). |
| **Variable Rename** | `HighFunctionDBUtil` | Maps `HighSymbol` entities to their database records for renaming [src/main/java/ghidragpt/service/FunctionRewrite.java:410-430](). |
| **Comments** | `CodeUnit` | Sets `PLATE_COMMENT` for the high-level function summary [src/main/java/ghidragpt/service/FunctionRewrite.java:444-450](). |

Sources: [src/main/java/ghidragpt/service/FunctionRewrite.java:340-460](), [src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:1-50]()

## Entity Mapping: Code to LLM Space

This diagram shows how specific Ghidra API objects are mapped to the JSON fields returned by the LLM.

**Mapping Ghidra Entities to LLM Schema**
```mermaid
classDiagram
    class Ghidra_API_Objects {
        +Function.getName()
        +HighSymbol.getName()
        +Function.getSignature()
        +Function.setComment()
    }

    class LLM_JSON_Response {
        +String new_name
        +Map variables
        +String refined_signature
        +String comment
    }

    Ghidra_API_Objects --|> LLM_JSON_Response : "Transformed via PromptBuilder"
    LLM_JSON_Response --|> Ghidra_API_Objects : "Applied via GhidraFunctionModifier"

    note for Ghidra_API_Objects "Source: ghidra.program.model.*"
    note for LLM_JSON_Response "Source: FunctionRewrite.java Parsing Logic"
```
Sources: [src/main/java/ghidragpt/service/FunctionRewrite.java:266-300](), [src/main/java/ghidragpt/service/FunctionRewrite.java:340-360]()

## Error Handling and Validation
*   **Collision Detection**: Before renaming a function, the service checks if the `new_name` already exists in the program's `SymbolTable` to prevent `DuplicateNameException` [src/main/java/ghidragpt/service/FunctionRewrite.java:348-355]().
*   **Type Resolution**: When applying a `refined_signature`, the service uses the `DataTypeManagerService` to find or create the necessary types within the current program context [src/main/java/ghidragpt/service/FunctionRewrite.java:363-375]().
*   **Transaction Safety**: All modifications are wrapped in a Ghidra `Transaction` (managed by the calling `CodeAnalysis` or `Provider` context) to allow for undo/redo operations.

Sources: [src/main/java/ghidragpt/service/FunctionRewrite.java:15-16](), [src/main/java/ghidragpt/service/FunctionRewrite.java:363-380]()

---

# Page: FunctionAnalysis & VariableAnalysis: Domain Models

# FunctionAnalysis & VariableAnalysis: Domain Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/service/FunctionAnalysis.java](src/main/java/ghidragpt/service/FunctionAnalysis.java)
- [src/main/java/ghidragpt/service/VariableAnalysis.java](src/main/java/ghidragpt/service/VariableAnalysis.java)

</details>



The `FunctionAnalysis` and `VariableAnalysis` classes serve as the core domain models for GhidraGPT's static analysis pre-processing. These models encapsulate the state of a Ghidra `Function` and its associated symbols, providing heuristics to determine if a function requires LLM intervention and how its variables should be categorized for prompting.

### Purpose and Scope
These models act as a bridge between the raw Ghidra API (`ghidra.program.model.listing.Function`) and the LLM prompting pipeline. They provide:
1.  **Complexity Heuristics**: Quantitative assessment of function size and parameter density.
2.  **Variable Categorization**: Identification of generic vs. meaningful variable names.
3.  **Gating Logic**: The `needsAnalysis()` mechanism that prevents unnecessary LLM calls for simple or already well-documented code.

---

### FunctionAnalysis: Structural Modeling

The `FunctionAnalysis` class [src/main/java/ghidragpt/service/FunctionAnalysis.java:12-12]() captures the high-level metadata of a function, including its signature, complexity level, and identified issues.

#### FunctionComplexity Heuristics
Complexity is determined based on the number of parameters and the total number of addresses (instructions) in the function body [src/main/java/ghidragpt/service/FunctionAnalysis.java:64-77]().

| Complexity Level | Instruction Count | Parameter Count |
| :--- | :--- | :--- |
| `SIMPLE` | < 20 | $\le$ 2 |
| `MODERATE` | < 100 | $\le$ 4 |
| `COMPLEX` | < 500 | Any |
| `VERY_COMPLEX` | $\ge$ 500 | Any |

#### Gating Logic: `needsAnalysis()`
The `needsAnalysis()` method [src/main/java/ghidragpt/service/FunctionAnalysis.java:90-94]() is the primary filter used by the service layer to decide if a function warrants an LLM request. A function needs analysis if:
*   The complexity is higher than `SIMPLE`.
*   There are explicitly flagged issues in the `issues` list.
*   Any variable within the function requires type analysis (e.g., contains "undefined" or generic types).

**Sources:**
*   [src/main/java/ghidragpt/service/FunctionAnalysis.java:12-31]() (Class definition and Constructor)
*   [src/main/java/ghidragpt/service/FunctionAnalysis.java:64-77]() (Complexity logic)
*   [src/main/java/ghidragpt/service/FunctionAnalysis.java:90-94]() (Gating logic)

---

### VariableAnalysis: Symbol Categorization

The `VariableAnalysis` class [src/main/java/ghidragpt/service/VariableAnalysis.java:8-8]() classifies function variables into specific categories based on their naming patterns and whether they are parameters.

#### VariableCategory Classification
The `categorizeVariable` method [src/main/java/ghidragpt/service/VariableAnalysis.java:25-43]() uses regex patterns to distinguish between generic decompiler-generated names and user-defined (or well-guessed) names.

| Category | Regex / Logic | Description |
| :--- | :--- | :--- |
| `PARAMETER` | `isParameter == true` | Explicitly passed function arguments. |
| `TEMPORARY` | `^[iufl]Var\d+$` | Generic decompiler temps (e.g., `uVar1`, `iVar2`). |
| `STACK` | `^[ui]Stack_\d+$` \| `^local_\d+$` | Stack-allocated locals (e.g., `local_10`). |
| `WELL_NAMED` | `^[A-Z][a-zA-Z0-9_]*$` & length > 3 | Variables that likely have semantic meaning. |
| `LOCAL` | Fallback | Generic local variables not matching other patterns. |

#### Type Analysis Gating
The `needsTypeAnalysis()` method [src/main/java/ghidragpt/service/VariableAnalysis.java:54-60]() identifies variables with ambiguous types that should be refined by the LLM. It flags types such as:
*   `undefined`, `undefined4`, etc.
*   `int` or `uint` (which may be specific enums or pointers).
*   `void*` (generic pointers).

**Sources:**
*   [src/main/java/ghidragpt/service/VariableAnalysis.java:8-23]() (Class definition and Constructor)
*   [src/main/java/ghidragpt/service/VariableAnalysis.java:25-43]() (Categorization logic)
*   [src/main/java/ghidragpt/service/VariableAnalysis.java:54-60]() (Type analysis logic)

---

### Data Flow and Pipeline Integration

The following diagram illustrates how the `FunctionAnalysis` and `VariableAnalysis` models bridge the Ghidra `Program` database and the LLM prompting system.

**Domain Model Data Flow**
```mermaid
graph TD
    subgraph "Ghidra Code Entity Space"
        G_FUNC["ghidra.program.model.listing.Function"]
        G_PARAM["ghidra.program.model.listing.Parameter"]
        G_TYPE["ghidra.program.model.data.DataType"]
    end

    subgraph "Domain Model Space"
        FA["FunctionAnalysis"]
        VA["VariableAnalysis"]
        COMP["FunctionComplexity (Enum)"]
        CAT["VariableCategory (Enum)"]
    end

    subgraph "Natural Language Space"
        PB["PromptBuilder"]
        LLM["LLM Prompt (Markdown/JSON)"]
    end

    G_FUNC -->|"Constructor"| FA
    G_PARAM -->|"Constructor"| VA
    G_TYPE -->|"getDisplayName()"| VA

    FA -->|"determineComplexity()"| COMP
    VA -->|"categorizeVariable()"| CAT
    
    FA -.->|"needsAnalysis() == true"| PB
    VA -.->|"needsTypeAnalysis() == true"| PB
    
    PB --> LLM
```
**Sources:**
*   [src/main/java/ghidragpt/service/FunctionAnalysis.java:24-31]()
*   [src/main/java/ghidragpt/service/VariableAnalysis.java:18-23]()
*   [src/main/java/ghidragpt/service/FunctionAnalysis.java:90-94]()

---

### Analysis Logic Flow

The logic within `FunctionAnalysis` dictates whether the plugin continues with an automated rewrite or explanation.

**Analysis Gating Logic**
```mermaid
flowchart TD
    START["Start Function Analysis"] --> INIT_FA["Initialize FunctionAnalysis"]
    INIT_FA --> GET_COMP["Calculate FunctionComplexity"]
    GET_COMP --> CHECK_SIMPLE{"is SIMPLE?"}
    
    CHECK_SIMPLE -- "Yes" --> CHECK_VARS{"Any Variable needsTypeAnalysis?"}
    CHECK_SIMPLE -- "No" --> NEEDS_TRUE["needsAnalysis = true"]
    
    CHECK_VARS -- "Yes" --> NEEDS_TRUE
    CHECK_VARS -- "No" --> CHECK_ISSUES{"Any Issues?"}
    
    CHECK_ISSUES -- "Yes" --> NEEDS_TRUE
    CHECK_ISSUES -- "No" --> NEEDS_FALSE["needsAnalysis = false"]
    
    NEEDS_TRUE --> DISPATCH["Dispatch to CodeAnalysis Pipeline"]
    NEEDS_FALSE --> SKIP["Skip / Minimal Processing"]
```

**Sources:**
*   [src/main/java/ghidragpt/service/FunctionAnalysis.java:64-77]() (Complexity Heuristics)
*   [src/main/java/ghidragpt/service/VariableAnalysis.java:54-60]() (Variable Type Heuristics)
*   [src/main/java/ghidragpt/service/FunctionAnalysis.java:90-94]() (Gating logic)

---

# Page: LLM API Client

# LLM API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/service/APIClient.java](src/main/java/ghidragpt/service/APIClient.java)

</details>



The `APIClient` service serves as the central gateway for all communication between GhidraGPT and Large Language Model (LLM) providers. It abstracts the complexities of multiple vendor APIs into a unified interface, supporting both synchronous requests and real-time Server-Sent Events (SSE) streaming.

### Architecture Overview

The `APIClient` is designed around a provider-agnostic core that manages an `OkHttpClient` instance and handles request orchestration. It supports a wide range of providers including OpenAI, Anthropic, Google Gemini, Ollama, and various OpenAI-compatible endpoints.

#### System Context Diagram
This diagram illustrates how the `APIClient` bridges the "Natural Language Space" (LLM Responses) with the "Code Entity Space" (Ghidra Services).

```mermaid
graph TD
    subgraph "Natural Language Space (LLM Providers)"
        [OpenAI_API]
        [Anthropic_API]
        [Ollama_Local_API]
    end

    subgraph "GhidraGPT Service Layer"
        [APIClient]
        [StreamCallback_Interface]
    end

    subgraph "Code Entity Space (Ghidra)"
        [CodeAnalysis_Service]
        [GhidraGPT_Console]
    end

    [CodeAnalysis_Service] -- "sendRequest(prompt, callback)" --> [APIClient]
    [APIClient] -- "HTTP POST (JSON)" --> [OpenAI_API]
    [APIClient] -- "HTTP POST (JSON)" --> [Anthropic_API]
    [APIClient] -- "HTTP POST (JSON)" --> [Ollama_Local_API]
    
    [APIClient] -- "onPartialResponse(text)" --> [StreamCallback_Interface]
    [StreamCallback_Interface] -- "SwingUtilities.invokeLater" --> [GhidraGPT_Console]
```
**Sources:**
- `ghidragpt.service.APIClient` [src/main/java/ghidragpt/service/APIClient.java:19-32]()
- `ghidragpt.service.APIClient.StreamCallback` [src/main/java/ghidragpt/service/APIClient.java:558-562]()
- `ghidragpt.service.CodeAnalysis` [src/main/java/ghidragpt/service/CodeAnalysis.java:114-118]()

---

### Provider Abstraction & Routing

The `APIClient` uses a `GPTProvider` enum to route requests to the appropriate endpoint and format the payload according to the provider's specific requirements. While many modern providers follow the OpenAI chat-completions wire format, others like Anthropic and Ollama require specialized handling.

| Provider | Endpoint Type | Default Model |
| :--- | :--- | :--- |
| `OPENAI` | OpenAI Native | `gpt-4` |
| `ANTHROPIC` | Anthropic Messages | `claude-3-5-sonnet-20240620` |
| `GEMINI` | OpenAI Compatible | `gemini-2.5-flash` |
| `OLLAMA` | Local JSONL | `llama3` |
| `OPENAI_COMPATIBLE` | Custom URL | User Defined |

For detailed information on how requests are routed and the specific Data Transfer Objects (DTOs) used for each provider, see **[Provider Routing & Request Formatting (#4.1)]()**.

**Sources:**
- `ghidragpt.service.APIClient.GPTProvider` [src/main/java/ghidragpt/service/APIClient.java:59-61]()
- `ghidragpt.service.APIClient` (Default Models) [src/main/java/ghidragpt/service/APIClient.java:38-45]()

---

### Streaming Architecture

To provide a responsive user experience, GhidraGPT utilizes streaming responses. As the LLM generates tokens, they are immediately pushed to the `GhidraGPT Console` via the `StreamCallback` interface. This prevents the Ghidra UI from freezing during long analysis tasks.

#### Request Flow & Streaming Bridge
This diagram shows the lifecycle of a request from the `CodeAnalysis` service through the `APIClient` to the streaming parsers.

```mermaid
sequenceDiagram
    participant CA as "CodeAnalysis"
    participant AC as "APIClient"
    participant HTTP as "OkHttpClient"
    participant Parser as "StreamingParser (OpenAI/Anthropic/Ollama)"
    
    CA->>AC: sendRequest(prompt, callback)
    AC->>HTTP: newCall(request).execute()
    HTTP-->>AC: Response (Stream)
    
    loop Until [DONE] or Stream End
        AC->>Parser: parseLine(line)
        Parser->>CA: callback.onPartialResponse(token)
    end
    
    AC->>CA: callback.onComplete(fullText)
```

The `APIClient` manages the `OkHttpClient` lifecycle, including configurable timeouts (default 30 seconds) and connection pooling. It implements three distinct streaming protocols:
1.  **OpenAI-style**: SSE with `data:` prefixes and a `[DONE]` signal.
2.  **Anthropic**: SSE with `content_block_delta` events.
3.  **Ollama**: Line-by-line JSONL streaming.

For details on the implementation of these parsers and the HTTP lifecycle, see **[Streaming Response Processing (#4.2)]()**.

**Sources:**
- `ghidragpt.service.APIClient.sendRequest` [src/main/java/ghidragpt/service/APIClient.java:171-248]()
- `ghidragpt.service.APIClient.rebuildHttpClient` [src/main/java/ghidragpt/service/APIClient.java:107-114]()
- `ghidragpt.service.APIClient` (Timeouts) [src/main/java/ghidragpt/service/APIClient.java:34-37]()

---

### Model Discovery

The `APIClient` provides a `fetchModels()` method that allows the `ConfigurationPanel` to dynamically populate the available models for a given provider. 

- **OpenRouter**: Fetches a comprehensive list of models from their metadata API.
- **Ollama**: Queries the local `/api/tags` endpoint to list locally installed models.
- **OpenAI-Compatible**: Attempts to query the `/v1/models` endpoint if supported by the custom URL.

**Sources:**
- `ghidragpt.service.APIClient.fetchModels` [src/main/java/ghidragpt/service/APIClient.java:420-520]()
- `ghidragpt.ui.ConfigurationPanel.updateModelList` [src/main/java/ghidragpt/ui/ConfigurationPanel.java:312-325]()

---

# Page: Provider Routing & Request Formatting

# Provider Routing & Request Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/service/APIClient.java](src/main/java/ghidragpt/service/APIClient.java)

</details>



This page documents the `APIClient` service's internal logic for routing requests to various Large Language Model (LLM) providers. It covers the abstraction layer that allows GhidraGPT to support multiple backends, the specific data structures (DTOs) used for JSON serialization, and the normalization of API endpoints.

## Provider Architecture & Routing Logic

The `APIClient` acts as a centralized dispatcher. It maintains the state for the selected `GPTProvider`, API keys, and model parameters, then routes requests to the appropriate formatting and transmission logic. While many providers share the OpenAI-compatible wire format, others like Anthropic and Ollama require specialized request structures and endpoint handling.

### Routing Data Flow
The following diagram illustrates how a request from the Analysis Service layer is routed through `APIClient` based on the configured `GPTProvider`.

**Provider Dispatch Workflow**
```mermaid
graph TD
    subgraph "Analysis Space"
        CA["CodeAnalysis.java"] -- "sendRequest(prompt, callback)" --> AC["APIClient.java"]
    end

    subgraph "Routing Logic (APIClient.sendRequest)"
        AC --> PROV{GPTProvider?}
        PROV -- "OPENAI, GEMINI, GROK, etc." --> OAI_FMT["formatOpenAIRequest()"]
        PROV -- "ANTHROPIC" --> ANT_FMT["formatAnthropicRequest()"]
        PROV -- "OLLAMA" --> OLL_FMT["formatOllamaRequest()"]
        PROV -- "OPENAI_COMPATIBLE" --> CUST_URL["normalizeUrl(customApiUrl)"]
    end

    subgraph "Wire Format Space"
        OAI_FMT --> OAI_DTO["OpenAIRequest DTO"]
        ANT_FMT --> ANT_DTO["AnthropicRequest DTO"]
        OLL_FMT --> OLL_DTO["OllamaRequest DTO"]
    end

    subgraph "Network Space"
        OAI_DTO -- "POST /chat/completions" --> NET["OkHttpClient"]
        ANT_DTO -- "POST /v1/messages" --> NET
        OLL_DTO -- "POST /api/chat" --> NET
    end
```
**Sources:** [src/main/java/ghidragpt/service/APIClient.java:171-230](), [src/main/java/ghidragpt/service/APIClient.java:59-61]()

## Request Formatting & DTOs

GhidraGPT uses internal static classes (Data Transfer Objects) to define the JSON structure required by different APIs. These DTOs are serialized using the Jackson `ObjectMapper`.

### OpenAI-Compatible Format
The `OpenAIRequest` DTO is the primary format used by OpenAI, Gemini (OpenAI-compatible endpoint), DeepSeek, Grok, Mistral, and OpenRouter.

| Field | Description |
| :--- | :--- |
| `model` | The specific model ID (e.g., `gpt-4o`). |
| `messages` | A list of `Message` objects containing `role` ("user") and `content`. |
| `stream` | Boolean, always set to `true` for real-time feedback. |
| `temperature` | Controls randomness (default 0.1). |
| `max_tokens` | Hard limit on response length (default 4000). |

**Sources:** [src/main/java/ghidragpt/service/APIClient.java:382-416](), [src/main/java/ghidragpt/service/APIClient.java:236-249]()

### Anthropic Format
Anthropic uses a slightly different schema where the "system" prompt is a top-level field rather than a message role, and it requires specific version headers.

**Anthropic Request DTO Structure**
```mermaid
classDiagram
    class AnthropicRequest {
        +String model
        +int max_tokens
        +double temperature
        +List~Message~ messages
        +boolean stream
    }
    class Message {
        +String role
        +String content
    }
    AnthropicRequest *-- Message
```
**Sources:** [src/main/java/ghidragpt/service/APIClient.java:418-450](), [src/main/java/ghidragpt/service/APIClient.java:251-264]()

### Ollama Format
Ollama uses a `Message` list similar to OpenAI but is hosted locally and does not require an API key. Its request DTO maps to the `/api/chat` endpoint.

**Sources:** [src/main/java/ghidragpt/service/APIClient.java:452-480](), [src/main/java/ghidragpt/service/APIClient.java:266-279]()

## URL Normalization & Endpoint Management

The `APIClient` manages a variety of base URLs. For the `OPENAI_COMPATIBLE` provider, it includes a normalization utility to ensure that user-provided URLs correctly point to the `/chat/completions` endpoint.

### Endpoint Mapping
| Provider | Endpoint URL |
| :--- | :--- |
| `OPENAI` | `https://api.openai.com/v1/chat/completions` |
| `ANTHROPIC` | `https://api.anthropic.com/v1/messages` |
| `GEMINI` | `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions` |
| `OLLAMA` | `http://localhost:11434/api/chat` |
| `OPENROUTER`| `https://openrouter.ai/api/v1/chat/completions` |

**Sources:** [src/main/java/ghidragpt/service/APIClient.java:21-31]()

### Custom URL Normalization Logic
When a user provides a custom URL (e.g., for LocalAI or vLLM), `APIClient.normalizeUrl()` ensures the path is consistent. If a user provides only the base host, the client appends `/v1/chat/completions`. If the URL ends in `/v1` or `/v1/`, it appends `chat/completions`.

**Sources:** [src/main/java/ghidragpt/service/APIClient.java:310-325]()

## Implementation Details: `sendRequest`

The `sendRequest` method is the core entry point for analysis tasks. It performs the following steps:
1.  **Validation:** Checks for missing API keys (except for Ollama) and custom URLs. [src/main/java/ghidragpt/service/APIClient.java:172-180]()
2.  **Provider Selection:** Uses a switch statement to determine the target URL and the formatting method. [src/main/java/ghidragpt/service/APIClient.java:185-217]()
3.  **JSON Serialization:** Invokes `objectMapper.writeValueAsString()` on the selected DTO. [src/main/java/ghidragpt/service/APIClient.java:238]()
4.  **Request Construction:** Builds an `okhttp3.Request` with appropriate headers (e.g., `Authorization: Bearer ...` or `x-api-key`). [src/main/java/ghidragpt/service/APIClient.java:281-308]()
5.  **Execution:** Passes the request to the HTTP client for streaming execution.

**Sources:** [src/main/java/ghidragpt/service/APIClient.java:171-230]()

---

# Page: Streaming Response Processing

# Streaming Response Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/service/APIClient.java](src/main/java/ghidragpt/service/APIClient.java)

</details>



The `APIClient` provides a unified interface for real-time streaming of Large Language Model (LLM) responses. Given the variety of streaming protocols (Server-Sent Events, JSONL, and custom event blocks), the system abstracts these differences behind a standard callback interface while maintaining provider-specific parsers to handle wire-format variations.

## StreamCallback Interface

The `StreamCallback` interface [src/main/java/ghidragpt/service/APIClient.java:395-407]() decouples the network layer from the UI, allowing the `Console` to update in real-time as tokens arrive.

| Method | Purpose |
| :--- | :--- |
| `onPartialResponse(String partialContent)` | Called every time a new token or chunk of text is successfully parsed from the stream. |
| `onComplete(String fullContent)` | Triggered when the stream terminates normally (e.g., receipt of `[DONE]` signal). |
| `onError(Exception error)` | Triggered if the connection drops or a parsing error occurs during streaming. |

**Sources:** [src/main/java/ghidragpt/service/APIClient.java:395-407]()

## Data Flow: From Socket to UI

The following diagram illustrates the lifecycle of a streaming request, showing how raw HTTP bytes are transformed into UI updates via the `StreamCallback` and provider-specific parsers.

### Streaming Pipeline Architecture

```mermaid
sequenceDiagram
    participant P as "ghidragpt.ui.Provider"
    participant AC as "ghidragpt.service.APIClient"
    participant OK as "okhttp3.OkHttpClient"
    participant PR as "Stream Parsers (SSE/JSONL)"
    participant C as "ghidragpt.ui.Console"

    P->>AC: sendRequest(prompt, callback)
    AC->>OK: newCall(request).execute()
    OK-->>AC: Response (Streaming Body)
    
    loop While Stream Open
        AC->>PR: processLine(line)
        PR->>AC: extractDelta()
        AC->>C: callback.onPartialResponse(token)
        C->>C: appendStreamingText(token)
    end
    
    AC->>C: callback.onComplete(fullText)
```

**Sources:** [src/main/java/ghidragpt/service/APIClient.java:171-333](), [src/main/java/ghidragpt/ui/Console.java:128-142]()

## Provider-Specific Parsing Logic

GhidraGPT implements three distinct parsing strategies to accommodate different LLM provider specifications.

### 1. OpenAI-Style (Standard SSE)
Used by **OpenAI**, **Gemini**, **Mistral**, **DeepSeek**, **Grok**, **OpenRouter**, and **OpenAI-Compatible** providers [src/main/java/ghidragpt/service/APIClient.java:237-270]().
*   **Protocol:** Server-Sent Events (SSE).
*   **Marker:** Each line starts with `data: `.
*   **Termination:** The stream ends when a line matches `data: [DONE]`.
*   **Extraction:** The parser strips the prefix, parses the JSON, and navigates to `choices[0].delta.content`.

### 2. Anthropic (Event-Based)
Used by the **Anthropic** provider [src/main/java/ghidragpt/service/APIClient.java:272-302]().
*   **Protocol:** Event-stream.
*   **Marker:** The parser looks for lines starting with `event: content_block_delta`.
*   **Extraction:** It captures the subsequent `data: ` line, parses the JSON, and extracts `delta.text`.

### 3. Ollama (JSONL)
Used by the **Ollama** provider [src/main/java/ghidragpt/service/APIClient.java:304-331]().
*   **Protocol:** Line-delimited JSON (JSONL).
*   **Marker:** No prefix; every line is a valid JSON object.
*   **Termination:** The stream ends when the JSON object contains `"done": true`.
*   **Extraction:** Extracts `message.content` from each line.

**Sources:** [src/main/java/ghidragpt/service/APIClient.java:237-333]()

## Lifecycle and Timeout Management

Streaming connections are managed by an `OkHttpClient` instance configured specifically for long-lived analysis tasks.

### HTTP Client Configuration
The client is initialized in the `APIClient` constructor with configurable timeouts [src/main/java/ghidragpt/service/APIClient.java:67-75](). Unlike standard REST calls, streaming requires higher `readTimeout` values to prevent premature disconnection during LLM "thinking" phases.

*   **Default Timeout:** 30 seconds [src/main/java/ghidragpt/service/APIClient.java:34]().
*   **Dynamic Rebuilding:** When a user changes the timeout in the `ConfigurationPanel`, `rebuildHttpClient()` is called to apply the new `connectTimeout`, `readTimeout`, and `writeTimeout` to the `OkHttpClient` instance [src/main/java/ghidragpt/service/APIClient.java:107-114]().

### Connection Management Diagram

```mermaid
classDiagram
    class APIClient {
        -OkHttpClient httpClient
        -int timeoutSeconds
        +sendRequest(String prompt, StreamCallback callback)
        -rebuildHttpClient()
    }
    class StreamCallback {
        <<interface>>
        +onPartialResponse(String text)
        +onComplete(String fullText)
        +onError(Exception e)
    }
    class OkHttpClient {
        +Builder connectTimeout(long, TimeUnit)
        +Builder readTimeout(long, TimeUnit)
    }

    APIClient ..> StreamCallback : invokes
    APIClient --> OkHttpClient : manages
```

**Sources:** [src/main/java/ghidragpt/service/APIClient.java:67-75](), [src/main/java/ghidragpt/service/APIClient.java:107-114](), [src/main/java/ghidragpt/service/APIClient.java:395-407]()

## Error Handling

Errors during streaming are caught within the `sendRequest` loop and propagated via `callback.onError(e)` [src/main/java/ghidragpt/service/APIClient.java:335-337](). This ensures that network drops or JSON parsing failures (e.g., if a provider changes their API format) do not crash the background analysis thread and allow the `Console` to display a failure message to the user.

**Sources:** [src/main/java/ghidragpt/service/APIClient.java:335-337]()

---

# Page: Configuration & Persistence

# Configuration & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/config/ConfigurationManager.java](src/main/java/ghidragpt/config/ConfigurationManager.java)
- [src/main/java/ghidragpt/ui/ConfigurationPanel.java](src/main/java/ghidragpt/ui/ConfigurationPanel.java)

</details>



GhidraGPT manages its operational state and sensitive credentials through a dedicated persistence layer. The system is designed to store user preferences, API endpoint configurations, and LLM parameters across Ghidra sessions. Configuration is centralized in the `ghidragpt.config` package, primarily managed by the `ConfigurationManager` class.

Settings are stored in a standard Java properties format within the user's home directory. To provide a baseline level of security for sensitive credentials, the plugin implements a lightweight obfuscation mechanism for API keys rather than storing them in plaintext.

### Persistence Architecture

The following diagram illustrates the relationship between the UI components, the management logic, and the filesystem.

**Configuration Data Flow**
```mermaid
graph TD
    subgraph "UI Space"
        [ConfigurationPanel] -- "set/get" --> [ConfigurationManager]
    end

    subgraph "Code Entity Space: ghidragpt.config"
        [ConfigurationManager] -- "obfuscates" --> [XOR_Logic]
        [ConfigurationManager] -- "serializes" --> [java.util.Properties]
    end

    subgraph "Filesystem Space"
        [java.util.Properties] -- "writes to" --> [config.properties]
        [config.properties] -- "stored in" --> [".ghidragpt/"]
    end

    style [config.properties] stroke-dasharray: 5 5
```
**Sources:**
- [src/main/java/ghidragpt/config/ConfigurationManager.java:14-36]()
- [src/main/java/ghidragpt/ui/ConfigurationPanel.java:154-170]()

---

### Configuration Storage and Lifecycle

GhidraGPT utilizes a hidden directory in the user's home folder (`~/.ghidragpt`) to store its settings [src/main/java/ghidragpt/config/ConfigurationManager.java:16-17](). The primary storage file is `config.properties`.

The `ConfigurationManager` handles the full lifecycle of these settings:
*   **Initialization**: On startup, it ensures the directory exists and loads existing properties or applies defaults (e.g., defaulting to `GPT-4` and the `OPENAI` provider) [src/main/java/ghidragpt/config/ConfigurationManager.java:41-70]().
*   **Provider Validation**: The system implements logic to determine if the plugin is "ready." For instance, the `OLLAMA` provider does not require an API key, whereas `OPENAI_COMPATIBLE` requires a key, a model, and a custom URL [src/main/java/ghidragpt/config/ConfigurationManager.java:179-194]().
*   **Parameter Management**: It maintains default values for LLM execution, such as `maxTokens`, `temperature`, and `timeoutSeconds`, which are synchronized with the `APIClient` defaults [src/main/java/ghidragpt/config/ConfigurationManager.java:151-174]().

For details, see [ConfigurationManager: Settings Lifecycle](#5.1).

**Sources:**
- [src/main/java/ghidragpt/config/ConfigurationManager.java:16-24]()
- [src/main/java/ghidragpt/config/ConfigurationManager.java:179-194]()

---

### API Key Obfuscation

To prevent API keys from being immediately readable in the `config.properties` file, GhidraGPT employs an XOR-based obfuscation scheme. When a user saves their configuration, the `setApiKey` method passes the raw string through an encryption routine before writing it to the `api.key.encrypted` property [src/main/java/ghidragpt/config/ConfigurationManager.java:107-113]().

**Obfuscation Logic Overview**
```mermaid
sequenceDiagram
    participant U as ConfigurationPanel
    participant M as ConfigurationManager
    participant F as config.properties

    U->>M: setApiKey("sk-123...")
    M->>M: encryptApiKey(plainText)
    Note over M: XOR with XOR_KEY + Hex Encode
    M->>F: Store as api.key.encrypted
    F-->>M: Load encrypted string
    M->>M: decryptApiKey(cipherText)
    M->>U: return "sk-123..."
```

The process uses a static `XOR_KEY` [src/main/java/ghidragpt/config/ConfigurationManager.java:27]() to transform the bytes of the API key. While this is not cryptographically secure against a determined attacker with access to the source code, it protects the key from casual observation or accidental exposure of the configuration file.

For details, see [API Key Obfuscation](#5.2).

**Sources:**
- [src/main/java/ghidragpt/config/ConfigurationManager.java:27-27]()
- [src/main/java/ghidragpt/config/ConfigurationManager.java:94-113]()

---

### Summary of Configuration Properties

The following table maps the internal property keys to their roles in the system:

| Property Key | Class Reference | Description |
| :--- | :--- | :--- |
| `api.provider` | `PROVIDER_PROPERTY` | The LLM service provider (OpenAI, Ollama, etc.) |
| `api.key.encrypted` | `API_KEY_ENCRYPTED_PROPERTY` | The XOR-obfuscated API credential |
| `api.model` | `MODEL_PROPERTY` | The specific LLM model ID to target |
| `api.custom.url` | `CUSTOM_API_URL_PROPERTY` | Base URL for OpenAI-compatible local endpoints |
| `api.max.tokens` | `MAX_TOKENS_PROPERTY` | Maximum response length limit |
| `api.temperature` | `TEMPERATURE_PROPERTY` | Controls randomness of LLM output |

**Sources:**
- [src/main/java/ghidragpt/config/ConfigurationManager.java:18-24]()

---

# Page: ConfigurationManager: Settings Lifecycle

# ConfigurationManager: Settings Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/config/ConfigurationManager.java](src/main/java/ghidragpt/config/ConfigurationManager.java)

</details>



The `ConfigurationManager` class is the central authority for managing the persistent state of the GhidraGPT plugin. it handles the serialization and deserialization of user settings to the local filesystem, manages API key obfuscation, and provides validation logic to ensure the plugin is ready for LLM communication.

## Directory and File Management

`ConfigurationManager` targets a hidden directory within the user's home folder for persistence. This ensures that settings remain consistent across different Ghidra projects and versions.

*   **Config Directory**: `~/.ghidragpt` (defined as `CONFIG_DIR`) [src/main/java/ghidragpt/config/ConfigurationManager.java:16-16]().
*   **Config File**: `config.properties` (defined as `CONFIG_FILE`) [src/main/java/ghidragpt/config/ConfigurationManager.java:17-17]().

### Initialization Lifecycle
Upon instantiation, the manager performs a sequence of checks to ensure the environment is prepared for data storage:

1.  **Path Resolution**: It constructs the full path using `Paths.get(CONFIG_DIR, CONFIG_FILE)` [src/main/java/ghidragpt/config/ConfigurationManager.java:34-34]().
2.  **Directory Creation**: If the `.ghidragpt` directory does not exist, it is created using `Files.createDirectories()` [src/main/java/ghidragpt/config/ConfigurationManager.java:44-47]().
3.  **Load or Default**: It attempts to load existing properties. If the file is missing or unreadable, it triggers `createDefaultConfiguration()` to populate the `Properties` object with initial values (OpenAI, gpt-4) [src/main/java/ghidragpt/config/ConfigurationManager.java:50-60]().

### Configuration Storage Flow
The following diagram illustrates the lifecycle from initialization to persistence.

**Diagram: Configuration Lifecycle Flow**
```mermaid
graph TD
    subgraph "Filesystem Space"
        [USER_HOME] --> [CONFIG_DIR]
        [CONFIG_DIR] --> [CONFIG_FILE]
    end

    subgraph "Code Entity Space: ConfigurationManager"
        [Constructor] --> [loadConfiguration]
        [loadConfiguration] -- "File Exists" --> [properties.load]
        [loadConfiguration] -- "No File" --> [createDefaultConfiguration]
        [createDefaultConfiguration] --> [properties.setProperty]
        
        [setProvider] --> [properties.setProperty]
        [setApiKey] --> [encryptApiKey]
        [encryptApiKey] --> [properties.setProperty]
        
        [saveConfiguration] --> [Files.newOutputStream]
        [Files.newOutputStream] --> [properties.store]
    end

    [properties.store] -. "Writes to" .-> [CONFIG_FILE]
    [CONFIG_FILE] -. "Read by" .-> [properties.load]
```
Sources: [src/main/java/ghidragpt/config/ConfigurationManager.java:14-89]()

## Provider and Model Management

The manager uses the `APIClient.GPTProvider` enum to strictly control supported LLM backends.

*   **getProvider()**: Retrieves the `api.provider` property. It includes a fallback mechanism: if the stored string does not match any enum value (e.g., due to a manual file edit), it defaults to `APIClient.GPTProvider.OPENAI` [src/main/java/ghidragpt/config/ConfigurationManager.java:118-125]().
*   **setProvider(APIClient.GPTProvider)**: Persists the enum name as a string [src/main/java/ghidragpt/config/ConfigurationManager.java:130-132]().
*   **Model Strings**: Models are stored as raw strings (e.g., "gpt-4", "claude-3-opus") via `getModel` and `setModel` [src/main/java/ghidragpt/config/ConfigurationManager.java:137-146]().

Sources: [src/main/java/ghidragpt/config/ConfigurationManager.java:118-146]()

## API Key Obfuscation

To avoid storing sensitive API keys in plaintext, `ConfigurationManager` implements a symmetric XOR-based obfuscation scheme. 

| Method | Role | Implementation Detail |
| :--- | :--- | :--- |
| `setApiKey` | Entry Point | Calls `encryptApiKey` before storing in `Properties` [src/main/java/ghidragpt/config/ConfigurationManager.java:107-113](). |
| `getApiKey` | Retrieval | Calls `decryptApiKey` on the stored hex string [src/main/java/ghidragpt/config/ConfigurationManager.java:94-102](). |
| `encryptApiKey` | Transformation | XORs the key bytes with `XOR_KEY` and converts to Hex [src/main/java/ghidragpt/config/ConfigurationManager.java:221-233](). |
| `decryptApiKey` | Transformation | Converts Hex to bytes and XORs with `XOR_KEY` [src/main/java/ghidragpt/config/ConfigurationManager.java:238-251](). |

**Note**: This is obfuscation, not cryptographically secure encryption. The `XOR_KEY` is hardcoded in the class [src/main/java/ghidragpt/config/ConfigurationManager.java:27-27]().

Sources: [src/main/java/ghidragpt/config/ConfigurationManager.java:94-113](), [src/main/java/ghidragpt/config/ConfigurationManager.java:221-251]()

## Validation and Defaults

The `isConfigured()` method provides a validation gate used by the UI and analysis services to prevent execution with invalid settings. Validation logic varies by provider:

*   **OLLAMA**: Only requires a model name (API key is ignored) [src/main/java/ghidragpt/config/ConfigurationManager.java:185-186]().
*   **OPENAI_COMPATIBLE**: Requires API key, model name, and a custom API URL [src/main/java/ghidragpt/config/ConfigurationManager.java:187-190]().
*   **Standard (OpenAI, Anthropic, etc.)**: Requires both API key and model name [src/main/java/ghidragpt/config/ConfigurationManager.java:191-193]().

### Numeric Parameter Defaults
When properties are missing, the manager pulls defaults from `APIClient` constants:

| Property | Default Value | Source Constant |
| :--- | :--- | :--- |
| Max Tokens | 4096 | `APIClient.DEFAULT_MAX_TOKENS` [src/main/java/ghidragpt/config/ConfigurationManager.java:152-152]() |
| Temperature | 0.0 | `APIClient.DEFAULT_TEMPERATURE` [src/main/java/ghidragpt/config/ConfigurationManager.java:166-166]() |
| Timeout | 60s | `APIClient.DEFAULT_TIMEOUT_SECONDS` [src/main/java/ghidragpt/config/ConfigurationManager.java:207-207]() |

**Diagram: Configuration Validation Logic**
```mermaid
graph TD
    [isConfigured] --> [getProvider]
    [getProvider] -- "OLLAMA" --> [Check Model Only]
    [getProvider] -- "OPENAI_COMPATIBLE" --> [Check Key + Model + CustomURL]
    [getProvider] -- "OTHER" --> [Check Key + Model]
    
    [Check Model Only] -- "Empty" --> [Result: False]
    [Check Model Only] -- "Not Empty" --> [Result: True]
    
    [Check Key + Model] -- "Any Empty" --> [Result: False]
    [Check Key + Model] -- "All Present" --> [Result: True]
```
Sources: [src/main/java/ghidragpt/config/ConfigurationManager.java:179-194](), [src/main/java/ghidragpt/config/ConfigurationManager.java:151-174]()

---

# Page: API Key Obfuscation

# API Key Obfuscation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/config/ConfigurationManager.java](src/main/java/ghidragpt/config/ConfigurationManager.java)
- [src/test/java/ghidragpt/config/ConfigurationManagerTest.java](src/test/java/ghidragpt/config/ConfigurationManagerTest.java)

</details>



The `ConfigurationManager` implements a lightweight obfuscation scheme for API keys to prevent them from being stored as plaintext in the user's home directory. This mechanism uses a fixed-key XOR operation followed by Hexadecimal encoding to ensure the keys are not immediately readable by casual observation of the `config.properties` file.

## Purpose and Security Scope

The primary goal of this obfuscation is to provide a basic layer of protection for sensitive credentials stored in `~/.ghidragpt/config.properties` [src/main/java/ghidragpt/config/ConfigurationManager.java:16-17](). It is important to note that this is **obfuscation, not strong encryption**. Because the `XOR_KEY` is hardcoded within the plugin source code, a determined actor with access to the codebase can reverse the process [src/main/java/ghidragpt/config/ConfigurationManager.java:26-27]().

## Implementation Details

The obfuscation logic is encapsulated within the `ConfigurationManager` class and relies on two primary private methods: `encryptApiKey` and `decryptApiKey`.

### The XOR Key
The system uses a static, 43-character constant string as the bitwise mask for all transformations:
*   **Constant:** `XOR_KEY`
*   **Value:** `"GhidraGPT_Sec3@Key_9f4e7a2b#8c1d6f0a@2025!"` [src/main/java/ghidragpt/config/ConfigurationManager.java:27-27]()

### Data Flow: Encryption and Storage
When a user provides an API key via the `ConfigurationPanel` [src/main/java/ghidragpt/ui/ConfigurationPanel.java:1-10](), the following flow occurs:

1.  **Input:** The raw string is passed to `setApiKey(String apiKey)` [src/main/java/ghidragpt/config/ConfigurationManager.java:107-107]().
2.  **XOR Transformation:** The string is converted to UTF-8 bytes. Each byte is XORed with the corresponding byte of the `XOR_KEY` (looping the key if the API key is longer) [src/main/java/ghidragpt/config/ConfigurationManager.java:231-236]().
3.  **Hex Encoding:** The resulting bytes are converted into a Hexadecimal string to ensure compatibility with standard Java `Properties` file storage [src/main/java/ghidragpt/config/ConfigurationManager.java:237-238]().
4.  **Persistence:** The hex string is stored under the property key `api.key.encrypted` [src/main/java/ghidragpt/config/ConfigurationManager.java:18-18]().

### Data Flow: Retrieval and Decryption
When the `APIClient` requires a key for an HTTP request, the reverse process is triggered:

1.  **Property Fetch:** `getApiKey()` retrieves the hex string from the internal `Properties` object [src/main/java/ghidragpt/config/ConfigurationManager.java:94-95]().
2.  **Hex Decoding:** The hex string is converted back into a raw byte array [src/main/java/ghidragpt/config/ConfigurationManager.java:253-255]().
3.  **XOR Reversal:** The bytes are XORed again with the `XOR_KEY`. Since $(A \oplus B) \oplus B = A$, this restores the original byte values [src/main/java/ghidragpt/config/ConfigurationManager.java:257-259]().
4.  **String Reconstruction:** The bytes are decoded back into a UTF-8 string [src/main/java/ghidragpt/config/ConfigurationManager.java:261-261]().

**Sources:** [src/main/java/ghidragpt/config/ConfigurationManager.java:91-113](), [src/main/java/ghidragpt/config/ConfigurationManager.java:225-266]()

## Code Entity Mapping

The following diagrams illustrate how the natural language concepts of "Saving" and "Loading" map to specific methods and variables within the `ConfigurationManager` class.

### Logic Flow: Key Persistence
This diagram tracks an API key from user input to the obfuscated file format.

```mermaid
graph TD
    subgraph "Natural Language: Saving a Key"
        UI["User enters Key in UI"] --> SET["Set API Key"]
        SET --> XOR["XOR with Key"]
        XOR --> HEX["Hex Encode"]
        HEX --> FILE["Write to config.properties"]
    end

    subgraph "Code Entity Space"
        Input["String apiKey"] -- "passed to" --> M_setApiKey["ConfigurationManager.setApiKey()"]
        M_setApiKey -- "calls" --> M_encrypt["encryptApiKey()"]
        M_encrypt -- "uses" --> V_XOR_KEY["XOR_KEY constant"]
        M_encrypt -- "produces" --> V_EncProp["api.key.encrypted"]
        V_EncProp -- "stored in" --> M_save["saveConfiguration()"]
    end

    UI -.-> Input
    SET -.-> M_setApiKey
    XOR -.-> M_encrypt
    FILE -.-> M_save
```
**Sources:** [src/main/java/ghidragpt/config/ConfigurationManager.java:27-27](), [src/main/java/ghidragpt/config/ConfigurationManager.java:107-113](), [src/main/java/ghidragpt/config/ConfigurationManager.java:225-242]()

### Logic Flow: Key Retrieval
This diagram tracks the transformation from the obfuscated file back to a usable API credential.

```mermaid
graph TD
    subgraph "Natural Language: Loading a Key"
        DISK["Read from Disk"] --> LOAD["Load Property"]
        LOAD --> DEHEX["Hex Decode"]
        DEHEX --> UNXOR["Reverse XOR"]
        UNXOR --> REQ["Send API Request"]
    end

    subgraph "Code Entity Space"
        M_load["ConfigurationManager.loadConfiguration()"] -- "populates" --> P_Props["properties (Properties object)"]
        M_get["getApiKey()"] -- "calls" --> M_decrypt["decryptApiKey()"]
        M_decrypt -- "reads" --> V_XOR_KEY_["XOR_KEY constant"]
        M_decrypt -- "returns" --> S_Raw["Decrypted String"]
        S_Raw -- "used by" --> C_APIClient["APIClient.sendRequest()"]
    end

    DISK -.-> M_load
    LOAD -.-> M_get
    UNXOR -.-> M_decrypt
    REQ -.-> C_APIClient
```
**Sources:** [src/main/java/ghidragpt/config/ConfigurationManager.java:41-61](), [src/main/java/ghidragpt/config/ConfigurationManager.java:94-102](), [src/main/java/ghidragpt/config/ConfigurationManager.java:244-266]()

## Summary of Operations

| Operation | Code Reference | Description |
| :--- | :--- | :--- |
| **XOR Masking** | [ConfigurationManager.java:234-236]() | `data[i] ^ XOR_KEY.getBytes()[i % keyBytes.length]` |
| **Hex Encoding** | [ConfigurationManager.java:237-238]() | Converts byte array to a readable String for `Properties` storage. |
| **Unicode Support** | [ConfigurationManagerTest.java:47-52]() | The use of UTF-8 ensures keys with non-ASCII characters (e.g., emojis) round-trip correctly. |
| **Property Key** | [ConfigurationManager.java:18-18]() | The obfuscated string is identified by `api.key.encrypted`. |

**Sources:** [src/main/java/ghidragpt/config/ConfigurationManager.java:14-30](), [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:39-52]()

---

# Page: Utility Layer

# Utility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/utils/GhidraFunctionModifier.java](src/main/java/ghidragpt/utils/GhidraFunctionModifier.java)
- [src/main/java/ghidragpt/utils/PromptBuilder.java](src/main/java/ghidragpt/utils/PromptBuilder.java)
- [src/main/java/ghidragpt/utils/ResponseParser.java](src/main/java/ghidragpt/utils/ResponseParser.java)
- [src/main/java/ghidragpt/utils/SuggestionApplier.java](src/main/java/ghidragpt/utils/SuggestionApplier.java)

</details>



The `ghidragpt.utils` package provides the fundamental building blocks for the GhidraGPT analysis pipeline. It serves as the bridge between the **Natural Language Space** (prompts and LLM responses) and the **Code Entity Space** (Ghidra's database and decompiler output). These utilities handle the transformation of raw decompiled code into structured prompts, the extraction of semantic meaning from LLM outputs, and the safe application of those changes back to the Ghidra program database.

### Utility Interaction Overview

The following diagram illustrates how the utility classes facilitate the flow of data from Ghidra entities to the LLM and back to the database.

**Data Flow via Utility Layer**
```mermaid
graph TD
    subgraph "Code Entity Space (Ghidra)"
        A["ghidra.program.model.listing.Function"] --> B["PromptBuilder"]
        D["GhidraFunctionModifier"] --> A
        E["SuggestionApplier"] --> A
    end

    subgraph "Natural Language Space (LLM)"
        B -- "build()" --> C["LLM Prompt String"]
        F["LLM Response String"] -- "extract/parse" --> G["ResponseParser"]
    end

    G -- "Function Code" --> D
    G -- "Variable Suggestions" --> E
```
Sources: [ghidragpt/utils/PromptBuilder.java:1-38](), [ghidragpt/utils/ResponseParser.java:1-139](), [ghidragpt/utils/GhidraFunctionModifier.java:1-129](), [ghidragpt/utils/SuggestionApplier.java:1-193]()

---

### Prompt Construction

The `PromptBuilder` class [ghidragpt/utils/PromptBuilder.java:6-38]() provides a fluent API for constructing structured instructions for the LLM. It ensures that the model receives clear context by separating the "Current function" name from the "Decompiled code" using distinct section headers. This structure is critical for minimizing hallucinations and ensuring the LLM understands the specific scope of the analysis.

For details, see [PromptBuilder: Prompt Engineering](#6.1).

### Response Parsing

The `ResponseParser` [ghidragpt/utils/ResponseParser.java:11-139]() acts as a robust extraction engine. Because LLMs can return data in various formats (JSON, Markdown, or plain text), the parser implements a tiered strategy:
1. **JSON Extraction**: Checks for keys like `code`, `function`, or `rewritten_code` [ghidragpt/utils/ResponseParser.java:34-45]().
2. **Markdown Fences**: Uses regex to find ` ```c ` or ` ```java ` blocks [ghidragpt/utils/ResponseParser.java:51-57]().
3. **Pattern Matching**: Falls back to identifying C/Java function signatures using `FUNCTION_PATTERN` [ghidragpt/utils/ResponseParser.java:19-24]().

For details, see [ResponseParser: LLM Output Extraction](#6.2).

### Database Modification

Once the LLM output is parsed, the utility layer provides two primary mechanisms for modifying the Ghidra Program Database:

| Utility | Responsibility | Key Methods |
| :--- | :--- | :--- |
| `GhidraFunctionModifier` | High-level function metadata updates. | `updateFunctionName`, `updateFunctionComment` |
| `SuggestionApplier` | Fine-grained internal variable renaming. | `applyVariableSuggestions`, `parseVariableSuggestions` |

**Entity Modification Mapping**
```mermaid
graph LR
    subgraph "ResponseParser Outputs"
        CODE["Function Code Block"]
        VARS["Variable Suggestions (old -> new)"]
    end

    subgraph "Ghidra Database Entities"
        CODE --> MOD["GhidraFunctionModifier"]
        VARS --> APP["SuggestionApplier"]
        
        MOD --> FN_NAME["Function.setName()"]
        MOD --> FN_COMM["Function.setComment()"]
        
        APP --> LVAR["Variable.setName()"]
        APP --> PARAM["Parameter.setName()"]
    end
```
Sources: [ghidragpt/utils/GhidraFunctionModifier.java:26-79](), [ghidragpt/utils/SuggestionApplier.java:67-90]()

#### GhidraFunctionModifier
This class [ghidragpt/utils/GhidraFunctionModifier.java:14-129]() handles structural changes to a `Function` object. It includes safety checks, such as verifying if a suggested function name already exists in the `SymbolTable` [ghidragpt/utils/GhidraFunctionModifier.java:37-39]() and ensuring names do not collide with reserved C keywords [ghidragpt/utils/GhidraFunctionModifier.java:95-97]().

#### SuggestionApplier
This class [ghidragpt/utils/SuggestionApplier.java:21-193]() specializes in bulk variable renaming. It uses a specific regex pattern `([a-zA-Z_][a-zA-Z0-9_]*) -> ([a-zA-Z_][a-zA-Z0-9_]*)` [ghidragpt/utils/SuggestionApplier.java:23-24]() to parse suggestions from the LLM's natural language explanation. It then iterates through `localVariables` and `parameters` to apply the new names [ghidragpt/utils/SuggestionApplier.java:70-90]().

For details, see [GhidraFunctionModifier & SuggestionApplier: Database Mutation](#6.3).

---

# Page: PromptBuilder: Prompt Engineering

# PromptBuilder: Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/utils/PromptBuilder.java](src/main/java/ghidragpt/utils/PromptBuilder.java)
- [src/test/java/ghidragpt/utils/PromptBuilderTest.java](src/test/java/ghidragpt/utils/PromptBuilderTest.java)

</details>



The `PromptBuilder` class is a utility designed to construct structured, delimited prompts for Large Language Models (LLMs). It employs a fluent builder pattern to standardize the format of data sent to the model, ensuring that decompiled code, analysis instructions, and metadata are clearly separated for optimal model performance.

### Purpose and Design
`PromptBuilder` serves as the primary interface for "Code Entity Space" to "Natural Language Space" translation. It takes structured Ghidra data (function names, decompiled C code) and transforms it into a plaintext format suitable for LLM context windows. The builder enforces a consistent delimiter style—using titles followed by a colon and newlines—to help the model distinguish between provided code and the user's instructions.

**Key Design Patterns:**
*   **Fluent Interface:** Methods return `this` to allow for chained calls [src/main/java/ghidragpt/utils/PromptBuilder.java:11]().
*   **Static Factory:** Provides pre-configured templates for common analysis tasks [src/main/java/ghidragpt/utils/PromptBuilder.java:33-37]().

---

### Implementation Detail

The builder utilizes an internal `StringBuilder` to accumulate prompt segments [src/main/java/ghidragpt/utils/PromptBuilder.java:7](). Each "section" added to the builder is appended with a specific header and double-newline spacing to provide clear visual and structural separation for the LLM.

#### Core Builder Methods
| Method | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `addSection(title, content)` | Generic container for any data. | Appends `title:\ncontent\n\n` [src/main/java/ghidragpt/utils/PromptBuilder.java:9-12](). |
| `addInstructions(instr)` | Sets the primary task for the LLM. | Prefixes content with "Analysis Instructions:" [src/main/java/ghidragpt/utils/PromptBuilder.java:14-17](). |
| `addExamples(examples)` | Provides few-shot context. | Prefixes content with "Examples:" [src/main/java/ghidragpt/utils/PromptBuilder.java:19-22](). |
| `addNotes(notes)` | Adds constraints or warnings. | Prefixes content with "Notes:" [src/main/java/ghidragpt/utils/PromptBuilder.java:24-27](). |
| `build()` | Finalizes the prompt. | Returns the accumulated `String` [src/main/java/ghidragpt/utils/PromptBuilder.java:29-31](). |

#### Static Factory: createFunctionAnalysisPrompt
This static method serves as the entry point for most analysis workflows within the plugin. It automatically initializes a builder with the function's metadata:
1.  **Current function**: The name of the symbol being analyzed.
2.  **Decompiled code**: The C-like output from the Ghidra decompiler.

**Sources:**
*   [src/main/java/ghidragpt/utils/PromptBuilder.java:6-38]()
*   [src/test/java/ghidragpt/utils/PromptBuilderTest.java:12-45]()

---

### Data Flow and Transformation

The following diagram illustrates how Ghidra code entities are transformed into a structured prompt string via the `PromptBuilder`.

**Prompt Construction Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Function Name (String)"]
        B["Decompiled C Code (String)"]
    end

    subgraph "ghidragpt.utils.PromptBuilder"
        C["createFunctionAnalysisPrompt()"]
        D["addInstructions()"]
        E["addNotes()"]
        F["StringBuilder (Internal)"]
    end

    subgraph "Natural Language Space"
        G["Final LLM Prompt (Plaintext)"]
    end

    A --> C
    B --> C
    C --> F
    D --> F
    E --> F
    F -->|build| G
```
**Sources:**
*   [src/main/java/ghidragpt/utils/PromptBuilder.java:7]()
*   [src/main/java/ghidragpt/utils/PromptBuilder.java:33-37]()

---

### Prompt Structure Format

The `PromptBuilder` generates a predictable structure. This predictability is essential for the `ResponseParser` to later understand the context of the LLM's reply.

**Structural Logic Diagram**
```mermaid
classDiagram
    class PromptBuilder {
        -StringBuilder content
        +addSection(String title, String content)
        +addInstructions(String instructions)
        +addExamples(String examples)
        +addNotes(String notes)
        +build() String
        +createFunctionAnalysisPrompt(String name, String code)$
    }

    note for PromptBuilder "Section Delimiter Format:\n[Title]:\n[Content]\n\n"
```

**Example Output Structure:**
As verified in `PromptBuilderTest`, the output follows this format:
```text
Current function:
[function_name]

Decompiled code:
[c_code]

Analysis Instructions:
[instruction_text]

Notes:
[note_text]
```

**Sources:**
*   [src/main/java/ghidragpt/utils/PromptBuilder.java:10]()
*   [src/test/java/ghidragpt/utils/PromptBuilderTest.java:13-18]()
*   [src/test/java/ghidragpt/utils/PromptBuilderTest.java:21-30]()

---

### Validation and Testing
The `PromptBuilder` is verified through unit tests in `PromptBuilderTest.java` to ensure string accumulation and formatting remain consistent.

*   **Accumulation Test**: Ensures that calling multiple builder methods in sequence correctly appends data without overwriting previous sections [src/test/java/ghidragpt/utils/PromptBuilderTest.java:21-30]().
*   **Factory Test**: Validates that `createFunctionAnalysisPrompt` correctly embeds both the function name and the decompiler output [src/test/java/ghidragpt/utils/PromptBuilderTest.java:33-39]().
*   **Edge Cases**: Confirms that an empty builder returns an empty string rather than null or a malformed header [src/test/java/ghidragpt/utils/PromptBuilderTest.java:42-44]().

**Sources:**
*   [src/test/java/ghidragpt/utils/PromptBuilderTest.java:1-45]()

---

# Page: ResponseParser: LLM Output Extraction

# ResponseParser: LLM Output Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/utils/ResponseParser.java](src/main/java/ghidragpt/utils/ResponseParser.java)
- [src/test/java/ghidragpt/utils/ResponseParserTest.java](src/test/java/ghidragpt/utils/ResponseParserTest.java)

</details>



The `ResponseParser` utility is responsible for transforming unstructured or semi-structured LLM strings into clean, actionable code and metadata. Because LLMs often interleave prose with code or wrap results in varying formats (JSON, Markdown, or raw text), the parser employs a tiered extraction strategy to maximize the success rate of automated analysis.

### Tiered Extraction Strategy

The `ResponseParser` uses a prioritized sequence of methods to locate function code within a response string. It moves from highly structured formats (JSON) to semi-structured (Markdown) and finally to pattern-based heuristics.

| Tier | Method | Description |
| :--- | :--- | :--- |
| **1** | **JSON Parsing** | Attempts to parse the response as a JSON object using `ObjectMapper`. It checks for keys: `code`, `function`, or `rewritten_code`. |
| **2** | **Markdown Fences** | Searches for content wrapped in ` ``` ` blocks using `CODE_BLOCK_PATTERN`. It supports language hints like `java`, `c`, `c++`, and `python`. |
| **3** | **Regex Pattern** | Applies `FUNCTION_PATTERN` to find text that matches a standard function signature (modifiers, return type, name, parameters, and braces). |
| **4** | **Bare Fallback** | If no structures are found, it trims the entire response and validates it against structure heuristics. |

#### Data Flow: extractFunctionCode
The following diagram illustrates the decision logic within `extractFunctionCode`.

**Title: extractFunctionCode Logic Flow**
```mermaid
graph TD
    A["Input: response String"] --> B{"Is JSON?"}
    B -- "Yes" --> C{"Has 'code', 'function', or 'rewritten_code'?"}
    C -- "Yes" --> D["Return JSON field value"]
    
    B -- "No / Exception" --> E["Apply CODE_BLOCK_PATTERN"]
    C -- "No" --> E
    
    E -- "Match Found" --> F{"isValidFunctionCode?"}
    F -- "True" --> G["Return fenced content"]
    
    E -- "No Match" --> H["Apply FUNCTION_PATTERN"]
    F -- "False" --> H
    
    H -- "Match Found" --> I["Return matched regex group"]
    H -- "No Match" --> J["Trim & isValidFunctionCode?"]
    
    J -- "True" --> K["Return trimmed response"]
    J -- "No" --> L["Return null"]
```
Sources: [src/main/java/ghidragpt/utils/ResponseParser.java:29-72](), [src/main/java/ghidragpt/utils/ResponseParser.java:14-24]()

---

### Core Implementation Details

#### Extraction Functions
The utility provides two primary extraction methods: one for the code to be applied to the Ghidra database, and one for the explanation to be displayed in the console or comments.

*   **`extractFunctionCode(String response)`**: Orchestrates the tiered search described above. It returns the raw source code string or `null` if no valid function is found [src/main/java/ghidragpt/utils/ResponseParser.java:29-72]().
*   **`extractExplanation(String response)`**: Extracts the "reasoning" behind the changes. It first looks for JSON keys `explanation` or `reasoning`. If not found, it captures all text appearing *before* the first Markdown code block (` ``` `). If no prose is found, it returns a default string: `"Function rewritten by model analysis"` [src/main/java/ghidragpt/utils/ResponseParser.java:94-121]().

#### Validation and Heuristics
The parser uses heuristics to distinguish between actual code and descriptive prose.

*   **`isValidFunctionCode(String code)`**: Validates basic structural requirements. Currently, this has a **Java-oriented bias**, requiring at least one access modifier (`public`, `private`, `protected`, or `static`) in addition to parentheses `()` and curly braces `{}` [src/main/java/ghidragpt/utils/ResponseParser.java:77-89]().
*   **`isSuccessfulResponse(String response)`**: A negative-filter check. It returns `false` if the response contains keywords like "error", "failed", or "unable". It returns `true` if the response contains "function", "code", or Markdown fences, suggesting a constructive output [src/main/java/ghidragpt/utils/ResponseParser.java:126-138]().

**Title: Natural Language to Code Entity Space Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (LLM Response)"
        R["Raw Response String"]
        P["Prose / Explanation"]
        F["Fenced Code Block"]
    end

    subgraph "Code Entity Space (GhidraGPT)"
        RP["ResponseParser"]
        E["extractExplanation()"]
        C["extractFunctionCode()"]
        V["isValidFunctionCode()"]
    end

    R --> RP
    RP --> E
    RP --> C
    C --> V
    E --> P
    V -- "Validated" --> C
```
Sources: [src/main/java/ghidragpt/utils/ResponseParser.java:11-121](), [src/test/java/ghidragpt/utils/ResponseParserTest.java:14-108]()

---

### Limitations and Future Support

The current implementation of `ResponseParser` is heavily optimized for Java-like syntax due to its origin in decompilation analysis that often produces Java-style output.

*   **Java Bias**: The `isValidFunctionCode` method explicitly checks for Java keywords (`public`, `static`, etc.) [src/main/java/ghidragpt/utils/ResponseParser.java:87-88]().
*   **Planned C Support**: Future iterations are planned to relax these heuristics to better support standard C decompilation output, which lacks these modifiers [src/test/java/ghidragpt/utils/ResponseParserTest.java:10-13]().
*   **Regex Limitations**: The `FUNCTION_PATTERN` [src/main/java/ghidragpt/utils/ResponseParser.java:19-24]() uses a non-recursive brace matching approach (`{[^}]*}`), which may fail on complex functions with deeply nested blocks if they are not correctly identified by the JSON or Markdown tiers first.

Sources: [src/main/java/ghidragpt/utils/ResponseParser.java:19-24](), [src/main/java/ghidragpt/utils/ResponseParser.java:77-89](), [src/test/java/ghidragpt/utils/ResponseParserTest.java:10-13]()

---

# Page: GhidraFunctionModifier & SuggestionApplier: Database Mutation

# GhidraFunctionModifier & SuggestionApplier: Database Mutation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/utils/GhidraFunctionModifier.java](src/main/java/ghidragpt/utils/GhidraFunctionModifier.java)
- [src/main/java/ghidragpt/utils/SuggestionApplier.java](src/main/java/ghidragpt/utils/SuggestionApplier.java)

</details>



This section covers the utility classes responsible for committing LLM-generated insights back into the Ghidra database. While the analysis services orchestrate the logic, `GhidraFunctionModifier` and `SuggestionApplier` handle the low-level interactions with the Ghidra API, including name validation, symbol table collision checks, and regex-based parsing of variable suggestions.

## GhidraFunctionModifier: Function-Level Mutations

`GhidraFunctionModifier` provides a wrapper around the `ghidra.program.model.listing.Function` and `ghidra.program.model.symbol.SymbolTable` APIs to safely update function metadata.

### Implementation Details
The class is initialized with a reference to the current `Program` and a `TaskMonitor` `[src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:18-21]()`. Its primary responsibility is ensuring that modifications do not violate Ghidra's naming constraints or overwrite existing symbols.

*   **`updateFunctionName`**: Before renaming, it checks if the name is non-empty and different from the current name `[src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:27-30]()`. It then queries the `SymbolTable` to ensure the new name does not already exist in the program `[src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:37-39]()`. If clear, it sets the name with `SourceType.USER_DEFINED` `[src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:42]()`.
*   **Comment Updates**: It provides methods to update both standard comments (`updateFunctionComment`) and repeatable comments (`updateFunctionRepeatableComment`) `[src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:52-79]()`.
*   **Validation**: The static method `isValidFunctionName` enforces C-style identifier rules using the regex `[a-zA-Z_][a-zA-Z0-9_]*` `[src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:90]()` and checks against a list of reserved C keywords `[src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:95-97]()`.

### Sources:
* `[src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:1-129]()`

---

## SuggestionApplier: Variable Renaming & Parsing

`SuggestionApplier` handles the more granular task of renaming local variables and parameters based on LLM suggestions formatted in a specific "arrow" syntax.

### Variable Suggestion Data Flow
The LLM typically returns variable suggestions in the format `old_name -> new_name: reason`. `SuggestionApplier` parses these strings into `VariableSuggestion` DTOs (Data Transfer Objects) `[src/main/java/ghidragpt/utils/SuggestionApplier.java:29-39]()`.

#### The Parsing Regex
The utility uses a pre-compiled `VARIABLE_SUGGESTION_PATTERN`:
`([a-zA-Z_][a-zA-Z0-9_]*) -> ([a-zA-Z_][a-zA-Z0-9_]*):?(.*)` `[src/main/java/ghidragpt/utils/SuggestionApplier.java:23-24]()`.

1.  **Group 1**: The original variable name found in the decompiler.
2.  **Group 2**: The proposed new name.
3.  **Group 3**: Optional explanation/reasoning for the change.

### Database Application Logic
The `applyVariableSuggestions` method iterates through the parsed list and attempts to locate the variables within the `Function` scope:
1.  **Local Variables**: It retrieves locals via `function.getLocalVariables()` and matches by name `[src/main/java/ghidragpt/utils/SuggestionApplier.java:73-80]()`.
2.  **Parameters**: It retrieves parameters via `function.getParameters()` and matches by name `[src/main/java/ghidragpt/utils/SuggestionApplier.java:83-90]()`.
3.  **Error Handling**: If a `DuplicateNameException` or `InvalidInputException` occurs (e.g., the LLM suggested a name already used by another local), the error is logged to `System.err` and the suggestion is skipped `[src/main/java/ghidragpt/utils/SuggestionApplier.java:92-96]()`.

### Code Block Extraction
For "Function Rewrite" operations, `SuggestionApplier` includes `extractCodeBlock` to isolate C code from the LLM's conversational response. It first looks for Markdown fences (` ```c `) `[src/main/java/ghidragpt/utils/SuggestionApplier.java:152]()`. If fences are missing, it uses a heuristic fallback that searches for the start of a function signature or an opening brace `{` and captures text until the matching closing brace `}` `[src/main/java/ghidragpt/utils/SuggestionApplier.java:168-180]()`.

### Sources:
* `[src/main/java/ghidragpt/utils/SuggestionApplier.java:1-200]()`

---

## Architectural Diagrams

### Mutation Logic: Natural Language to Database
This diagram illustrates how the `SuggestionApplier` bridges the gap between the LLM's text output and the Ghidra `Program` database.

**LLM Response to Ghidra Program Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM Output)"
        A["Raw Text Response"] -- "Regex Parsing" --> B["VariableSuggestion DTO"]
        B -- "oldName / newName" --> C["SuggestionApplier.parseVariableSuggestions"]
    end

    subgraph "Code Entity Space (Ghidra DB)"
        C -- "Iterate function.getLocalVariables()" --> D["ghidra.program.model.listing.Variable"]
        C -- "Iterate function.getParameters()" --> E["ghidra.program.model.listing.Parameter"]
        D -- "var.setName()" --> F["Ghidra Database Mutation"]
        E -- "param.setName()" --> F
    end

    F -- "Success/Failure" --> G["SuggestionApplier.generateSuggestionReport"]
```
**Sources:** `[src/main/java/ghidragpt/utils/SuggestionApplier.java:44-100]()`, `[src/main/java/ghidragpt/utils/SuggestionApplier.java:188-195]()`

### Function Modification Safety Check
This diagram shows the validation pipeline inside `GhidraFunctionModifier`.

**Function Renaming Safety Pipeline**
```mermaid
graph LR
    subgraph "Input Validation"
        A["New Name String"] --> B{"isValidFunctionName?"}
        B -- "Regex Match" --> C{"Is Reserved Keyword?"}
    end

    subgraph "Database State Check"
        C -- "Valid" --> D["GhidraFunctionModifier.updateFunctionName"]
        D --> E["SymbolTable.getSymbols(newName)"]
        E -- "Has Next == False" --> F["function.setName(newName, SourceType.USER_DEFINED)"]
    end

    F --> G["Commit to Program"]
```
**Sources:** `[src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:26-47]()`, `[src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:84-107]()`

## Utility Methods Summary

| Class | Method | Purpose |
| :--- | :--- | :--- |
| `GhidraFunctionModifier` | `updateFunctionName` | Renames function after checking `SymbolTable` for collisions `[src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:26]()`. |
| `GhidraFunctionModifier` | `isValidFunctionName` | Validates C identifier rules and reserved keywords `[src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:84]()`. |
| `SuggestionApplier` | `parseVariableSuggestions` | Uses `VARIABLE_SUGGESTION_PATTERN` to extract renames from text `[src/main/java/ghidragpt/utils/SuggestionApplier.java:44]()`. |
| `SuggestionApplier` | `applyVariableSuggestions` | Iterates `LocalVariables` and `Parameters` to apply renames `[src/main/java/ghidragpt/utils/SuggestionApplier.java:67]()`. |
| `SuggestionApplier` | `extractCodeBlock` | Isolates C code from Markdown or heuristic patterns `[src/main/java/ghidragpt/utils/SuggestionApplier.java:150]()`. |

**Sources:** `[src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:1-129]()`, `[src/main/java/ghidragpt/utils/SuggestionApplier.java:1-200]()`

---

# Page: Build System & CI/CD

# Build System & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [pom.xml](pom.xml)
- [src/assembly/ghidra-extension.xml](src/assembly/ghidra-extension.xml)

</details>



This section covers the automation infrastructure used to compile, package, and validate GhidraGPT. The project utilizes **Maven** for dependency management and artifact generation, and **GitHub Actions** for continuous integration.

The build system is designed to handle the unique requirements of Ghidra extension development, specifically the need to link against a local Ghidra installation while bundling external libraries (like OkHttp and Jackson) into a distributable format.

## Maven Build Lifecycle

The build process is managed via `pom.xml`, which defines a Java 11 target to ensure compatibility with Ghidra's runtime environment [pom.xml:17-18](). It uses a multi-plugin approach to transform source code into a standard Ghidra Extension ZIP file.

### Dependency Strategy
The project distinguishes between two types of dependencies:
*   **System-Scoped (Ghidra Framework):** JARs such as `Base.jar`, `Decompiler.jar`, and `SoftwareModeling.jar` are resolved from a local Ghidra installation via the `GHIDRA_INSTALL_DIR` environment variable [pom.xml:23-86](). These are **not** bundled into the final plugin.
*   **Compile-Scoped (External Libraries):** Libraries for HTTP networking (`okhttp`) and JSON processing (`jackson`) are fetched from Maven Central [pom.xml:89-108](). These are bundled into a "fat JAR" using the `maven-shade-plugin` [pom.xml:144-147]().

### Build Pipeline Diagram

Build System to Code Entity Mapping:

```mermaid
graph TD
    subgraph "Source Space"
        SRC["Java Source Code"]
        POM["pom.xml"]
        ASM["ghidra-extension.xml"]
    end

    subgraph "Maven Lifecycle"
        COMP["maven-compiler-plugin"]
        TEST["maven-surefire-plugin"]
        SHADE["maven-shade-plugin"]
        ZIP["maven-assembly-plugin"]
    end

    subgraph "Output Artifacts"
        JAR["GhidraGPT-1.3.0.jar (Fat JAR)"]
        EXT["GhidraGPT-ghidra-extension.zip"]
    end

    SRC --> COMP
    POM --> COMP
    COMP --> TEST
    TEST --> SHADE
    SHADE --> JAR
    JAR --> ZIP
    ASM --> ZIP
    ZIP --> EXT
```
Sources: [pom.xml:122-200](), [src/assembly/ghidra-extension.xml:1-38]()

For a deep dive into plugin configurations and the assembly descriptor, see **[Maven Build Configuration](#7.1)**.

## GitHub Actions CI Pipeline

The project uses GitHub Actions to automate testing on every push and pull request. The workflow is defined in `.github/workflows/tests.yml` [tests.yml:1-7]().

### Environment Provisioning
Because the build requires a valid Ghidra installation to satisfy system-scoped dependencies, the CI pipeline dynamically prepares the environment:
1.  **JDK Setup:** Configures JDK 21 (Temurin) [tests.yml:20-24]().
2.  **Ghidra Acquisition:** Checks a cache for a pre-existing Ghidra installation [tests.yml:29-35](). If missing, it queries the GitHub Releases API to download the specified version (e.g., `12.1.2`) [tests.yml:40-52]().
3.  **Path Resolution:** Automatically finds the extracted directory and exports `GHIDRA_INSTALL_DIR` to the runner environment [tests.yml:54-64]().

### CI Workflow Architecture

Natural Language to Code Entity Mapping:

```mermaid
graph LR
    subgraph "GitHub Actions Runner"
        START["on: push / pull_request"]
        CACHE["actions/cache@v4"]
        API["GitHub Releases API"]
        MVN["mvn -B test"]
        RPT["actions/upload-artifact@v4"]
    end

    subgraph "Filesystem / Env"
        GID["GHIDRA_INSTALL_DIR"]
        SURE["target/surefire-reports/"]
    end

    START --> CACHE
    CACHE -- "Miss" --> API
    API --> GID
    CACHE -- "Hit" --> GID
    GID --> MVN
    MVN --> SURE
    SURE --> RPT
```
Sources: [.github/workflows/tests.yml:9-75]()

For details on the caching strategy and dynamic version resolution, see **[GitHub Actions CI Pipeline](#7.2)**.

## Build Artifacts

| Artifact | Purpose | Location |
| :--- | :--- | :--- |
| `GhidraGPT-<version>.jar` | The shaded "fat" JAR containing plugin logic and bundled dependencies. | `target/` |
| `GhidraGPT-ghidra-extension.zip` | The final distributable extension ready for Ghidra's Extension Manager. | `target/` |
| `surefire-reports/` | XML/Text reports generated by JUnit 5 tests during the build. | `target/surefire-reports/` |

Sources: [pom.xml:144-200](), [.gitignore:2-3]()

---

# Page: Maven Build Configuration

# Maven Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pom.xml](pom.xml)
- [src/assembly/ghidra-extension.xml](src/assembly/ghidra-extension.xml)

</details>



This page documents the Maven build system used by GhidraGPT. The project utilizes a multi-stage build process to handle complex external dependencies (Ghidra framework JARs) while bundling modern HTTP and JSON libraries into a final Ghidra-compatible extension ZIP.

## Build Overview

The build process is managed via `pom.xml` and is designed to produce a "fat JAR" that is subsequently packaged into a ZIP file structure required by the Ghidra Extension Manager.

### Compiler Settings
The project targets **Java 11** to maintain compatibility with a wide range of Ghidra installations, despite the build environment requiring JDK 21+ for modern tooling support [pom.xml:17-18](). The `maven-compiler-plugin` is configured with `-Xlint:unchecked` and `-Xlint:deprecation` to ensure code quality during the compilation phase [pom.xml:124-133]().

### Dependency Management Strategy
GhidraGPT employs two distinct strategies for managing dependencies:

1.  **System-Scoped (Provided):** Ghidra framework JARs (e.g., `Base.jar`, `Decompiler.jar`) are referenced via the `${env.GHIDRA_INSTALL_DIR}` environment variable [pom.xml:19-58](). These are marked with `<scope>system</scope>` because they are provided by the Ghidra runtime and should not be bundled into the plugin [pom.xml:28-30]().
2.  **Bundled (Compile):** Libraries required for LLM communication, such as `okhttp` and `jackson-databind`, are included as standard dependencies and are shaded into the final JAR [pom.xml:89-108]().

**Table 1: Key Project Dependencies**

| Dependency | Scope | Purpose |
| :--- | :--- | :--- |
| `Ghidra/Framework/Generic` | `system` | Core Ghidra utility classes [pom.xml:25-30]() |
| `Ghidra/Features/Decompiler` | `system` | Decompiler API access [pom.xml:40-44]() |
| `com.squareup.okhttp3:okhttp` | `compile` | SSE streaming and HTTP requests [pom.xml:90-93]() |
| `com.fasterxml.jackson.core` | `compile` | JSON serialization/deserialization [pom.xml:95-108]() |
| `org.junit.jupiter` | `test` | Unit testing framework [pom.xml:112-116]() |

**Sources:** [pom.xml:15-117]()

---

## Build Lifecycle & Packaging Pipeline

The build pipeline transforms source code into a deployable Ghidra extension through three primary phases: Compilation, Shading, and Assembly.

### Pipeline Architecture
The following diagram illustrates the flow from source code and system libraries to the final distribution artifact.

**Diagram: Build Artifact Flow**
```mermaid
graph TD
    subgraph "Source Space"
        SRC["Java Source Code"]
        RES["extension.properties"]
        MAN["Module.manifest"]
    end

    subgraph "Dependency Space"
        SYS_JAR["Ghidra System JARs<br/>(Base, Decompiler, etc.)"]
        EXT_JAR["External Maven JARs<br/>(OkHttp, Jackson)"]
    end

    subgraph "Build Phase (maven-compiler-plugin)"
        SRC --> COMP["javac (Target 11)"]
        SYS_JAR -.->|"Classpath Only"| COMP
        EXT_JAR --> COMP
    end

    subgraph "Shade Phase (maven-shade-plugin)"
        COMP --> SHADE["Fat JAR Creation"]
        EXT_JAR --> SHADE
        SHADE -->|"Exclude"| SIGS["*.SF, *.DSA, *.RSA"]
    end

    subgraph "Assembly Phase (maven-assembly-plugin)"
        SHADE --> ASS["ZIP Packaging"]
        RES --> ASS
        MAN --> ASS
        ASS --> FINAL["GhidraGPT-1.3.0.zip"]
    end
```
**Sources:** [pom.xml:122-198](), [src/assembly/ghidra-extension.xml:1-38]()

---

## Fat JAR Creation (maven-shade-plugin)

To ensure all LLM-related dependencies are available within the Ghidra environment without requiring the user to manually install JARs, the `maven-shade-plugin` is used to create a "fat JAR" [pom.xml:144-147]().

### Signature File Exclusion
A critical configuration in the shade plugin is the filter that excludes signature files from the bundled dependencies. If these files (typically from signed third-party JARs) are included in the merged JAR, Java will throw a `SecurityException` because the signatures no longer match the combined content [pom.xml:164-171]().

**Key Configuration:**
- **Goal:** `shade` [pom.xml:152]()
- **Phase:** `package` [pom.xml:150]()
- **Exclusions:** `META-INF/*.SF`, `META-INF/*.DSA`, `META-INF/*.RSA` [pom.xml:168-170]()

**Sources:** [pom.xml:144-180]()

---

## Extension Packaging (maven-assembly-plugin)

Ghidra requires a specific directory structure for extensions. The `maven-assembly-plugin` uses a descriptor file, `ghidra-extension.xml`, to orchestrate this final step [pom.xml:184-198]().

### Assembly Descriptor Logic
The `ghidra-extension.xml` file defines how the build artifacts are mapped to the final ZIP structure [src/assembly/ghidra-extension.xml:1-7]().

**Diagram: Extension ZIP Structure Mapping**
```mermaid
graph LR
    subgraph "Build Output"
        JAR["GhidraGPT-1.3.0.jar"]
        PROP["extension.properties"]
        MANIFEST["Module.manifest"]
        DATA["data/ directory"]
    end

    subgraph "ZIP Structure (GhidraGPT.zip)"
        LIB_DIR["/lib/"]
        ROOT_DIR["/"]
        DATA_DIR["/data/"]
    end

    JAR -->|destName| LIB_DIR
    PROP --> ROOT_DIR
    MANIFEST --> ROOT_DIR
    DATA --> DATA_DIR
```

### Packaging Details
- **Base Directory:** All contents are wrapped in a `GhidraGPT` root directory [src/assembly/ghidra-extension.xml:9]().
- **JAR Location:** The shaded JAR is moved to the `lib/` folder within the ZIP [src/assembly/ghidra-extension.xml:15]().
- **Metadata:** `extension.properties` and `Module.manifest` are placed at the root to allow Ghidra's `ExtensionManager` to identify the plugin version and requirements [src/assembly/ghidra-extension.xml:18-25]().
- **Data Assets:** Any files in the project's `data/` directory are recursively included in the extension's `data/` folder [src/assembly/ghidra-extension.xml:30-36]().

**Sources:** [src/assembly/ghidra-extension.xml:1-38](), [pom.xml:184-198]()

---

# Page: GitHub Actions CI Pipeline

# GitHub Actions CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)

</details>



The GitHub Actions CI pipeline provides automated validation for GhidraGPT by executing the test suite on every code change. Because GhidraGPT relies on system-scoped Ghidra dependencies that are not available in Maven Central, the pipeline implements a sophisticated setup process to dynamically fetch, cache, and configure the Ghidra environment before running Maven.

### Trigger Events

The workflow is defined in [.github/workflows/tests.yml:1-7](). It is triggered by three types of events:
*   **Push**: Any commit pushed to the `main` branch [[.github/workflows/tests.yml:4-5]]().
*   **Pull Request**: Any pull request targeting the repository [[.github/workflows/tests.yml:6]]().
*   **Workflow Dispatch**: Manual execution via the GitHub Actions UI [[.github/workflows/tests.yml:7]]().

### Environment Configuration

The pipeline runs on `ubuntu-latest` and targets a specific Ghidra version defined as an environment variable to ensure consistency across build runs [[.github/workflows/tests.yml:10-14]]().

| Variable | Value | Description |
| :--- | :--- | :--- |
| `GHIDRA_VERSION` | `12.1.2` | The target version of Ghidra used for compilation and testing [[.github/workflows/tests.yml:10]](). |
| `JAVA_VERSION` | `21` | The JDK distribution (Temurin) used for the build [[.github/workflows/tests.yml:24]](). |

Sources: [.github/workflows/tests.yml:1-24]()

### Execution Flow

The CI pipeline follows a linear execution path from environment setup to artifact preservation.

#### 1. JDK and Dependency Setup
The workflow initializes a Java 21 environment using `actions/setup-java`. It enables Maven caching to speed up the resolution of standard dependencies like OkHttp and Jackson [[.github/workflows/tests.yml:20-25]]().

#### 2. Ghidra Binary Management
Since Ghidra is a ~400MB binary, the pipeline utilizes `actions/cache` to persist the extracted installation across runs, using the version string as the cache key [[.github/workflows/tests.yml:29-34]]().

If a cache miss occurs, the pipeline executes a dynamic retrieval script:
*   **Discovery**: It queries the GitHub Releases API for the NSA Ghidra repository [[.github/workflows/tests.yml:41]]().
*   **Resolution**: It uses `jq` and `grep` to find the specific browser download URL for the `GHIDRA_VERSION` [[.github/workflows/tests.yml:42-44]]().
*   **Installation**: It downloads the ZIP, creates a `ghidra_install` directory, and unzips the contents [[.github/workflows/tests.yml:50-52]]().

#### 3. Environment Export
After installation (or cache restoration), the pipeline must locate the specific subdirectory created by the unzip operation (e.g., `ghidra_12.1.2_PUBLIC`). It uses `find` to locate this directory and exports it to the `$GITHUB_ENV` as `GHIDRA_INSTALL_DIR` [[.github/workflows/tests.yml:57-62]](). This is critical because the `pom.xml` uses this environment variable to resolve system-scoped JARs.

#### 4. Test Execution and Reporting
The pipeline runs `mvn -B test` to execute the unit tests [[.github/workflows/tests.yml:66]](). Regardless of whether the tests pass or fail, the `surefire-reports` are uploaded as a workflow artifact to facilitate debugging [[.github/workflows/tests.yml:68-74]]().

### CI Pipeline Data Flow

The following diagram illustrates how the CI pipeline bridges the gap between the GitHub environment and the Maven build system.

**Workflow Logic to Build Environment Mapping**
```mermaid
graph TD
    subgraph "GitHub Actions Context"
        TRIGGER["Trigger (Push/PR)"]
        ENV_VER["env.GHIDRA_VERSION (12.1.2)"]
    end

    subgraph "Setup Phase"
        API_REQ["GitHub API Query"]
        CACHE_CHECK{"Cache Hit?"}
        DL_ZIP["Download ghidra.zip"]
        UNZIP["unzip -q"]
    end

    subgraph "Code Entity Space"
        EXPORT["Export GITHUB_ENV"]
        MVN_TEST["mvn -B test"]
        POM_XML["pom.xml: systemPath"]
    end

    TRIGGER --> ENV_VER
    ENV_VER --> CACHE_CHECK
    CACHE_CHECK -- "No" --> API_REQ
    API_REQ --> DL_ZIP
    DL_ZIP --> UNZIP
    UNZIP --> EXPORT
    CACHE_CHECK -- "Yes" --> EXPORT
    EXPORT -- "GHIDRA_INSTALL_DIR" --> POM_XML
    POM_XML --> MVN_TEST
```
Sources: [.github/workflows/tests.yml:1-75]()

### Implementation Detail: Ghidra Discovery

The pipeline uses a shell script to resolve the Ghidra binary location dynamically. This ensures that the CI does not break if the specific build timestamp in the Ghidra filename changes, as long as the version remains consistent.

**Ghidra Setup Sequence**
```mermaid
sequenceDiagram
    participant Runner as GHA Runner
    participant API as GitHub Releases API
    participant FS as Local Filesystem

    Runner->>API: GET /repos/NationalSecurityAgency/ghidra/releases
    API-->>Runner: JSON Asset List
    Note over Runner: jq + grep "ghidra_12.1.2_PUBLIC_*.zip"
    Runner->>FS: mkdir -p ghidra_install
    Runner->>FS: unzip -q ghidra.zip -d ghidra_install
    Runner->>FS: find ghidra_install -type d -name "ghidra_*_PUBLIC"
    FS-->>Runner: /home/runner/work/.../ghidra_12.1.2_PUBLIC
    Runner->>Runner: Export GHIDRA_INSTALL_DIR
```
Sources: [.github/workflows/tests.yml:36-64]()

### Summary of Workflow Steps

| Step Name | Action/Command | Purpose |
| :--- | :--- | :--- |
| **Checkout** | `actions/checkout@v4` | Clones the repository [[.github/workflows/tests.yml:17-18]](). |
| **Set up JDK 21** | `actions/setup-java@v4` | Installs Temurin JDK 21 and configures Maven caching [[.github/workflows/tests.yml:20-25]](). |
| **Cache Ghidra** | `actions/cache@v4` | Saves/restores the Ghidra install directory [[.github/workflows/tests.yml:29-34]](). |
| **Download Ghidra** | `curl` + `jq` | Fetches the binary if not found in cache [[.github/workflows/tests.yml:36-52]](). |
| **Export GHIDRA_INSTALL_DIR** | `find` + `GITHUB_ENV` | Locates the installation and sets the path for Maven [[.github/workflows/tests.yml:54-63]](). |
| **Run unit tests** | `mvn -B test` | Executes the test suite [[.github/workflows/tests.yml:65-66]](). |
| **Upload test reports** | `actions/upload-artifact@v4` | Saves Surefire results for post-run analysis [[.github/workflows/tests.yml:68-75]](). |

Sources: [.github/workflows/tests.yml:1-75]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/ghidragpt/config/ConfigurationManagerTest.java](src/test/java/ghidragpt/config/ConfigurationManagerTest.java)
- [src/test/java/ghidragpt/utils/PromptBuilderTest.java](src/test/java/ghidragpt/utils/PromptBuilderTest.java)
- [src/test/java/ghidragpt/utils/ResponseParserTest.java](src/test/java/ghidragpt/utils/ResponseParserTest.java)

</details>



The GhidraGPT test suite is designed to validate core logic independent of the Ghidra environment. It focuses on configuration persistence, prompt engineering, and LLM response parsing. These unit tests ensure that the bridge between Ghidra's data structures and the LLM's text-based interface remains robust across changes.

## Test Suite Architecture

The testing framework utilizes **JUnit 5** to exercise three primary utility areas. Because GhidraGPT integrates with external APIs and local file systems, the tests employ strategies like `user.home` redirection and regex-based extraction to simulate real-world usage without side effects.

### Testing Component Overview

The following diagram maps the test classes to the functional areas of the codebase they validate.

**Test Coverage Mapping**
```mermaid
graph TD
    subgraph "Test Space"
        TM["ConfigurationManagerTest"]
        TP["PromptBuilderTest"]
        TR["ResponseParserTest"]
    end

    subgraph "Code Entity Space"
        CM["ghidragpt.config.ConfigurationManager"]
        PB["ghidragpt.utils.PromptBuilder"]
        RP["ghidragpt.utils.ResponseParser"]
    end

    TM -- "validates" --> CM
    TP -- "validates" --> PB
    TR -- "validates" --> RP

    CM -- "uses" --> PC["~/.ghidragpt/config.properties"]
    PB -- "outputs" --> PS["LLM Prompt String"]
    RP -- "processes" --> RS["LLM Response String"]
```
Sources: [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:1-21](), [src/test/java/ghidragpt/utils/PromptBuilderTest.java:1-10](), [src/test/java/ghidragpt/utils/ResponseParserTest.java:1-14]()

---

## Configuration & Persistence

`ConfigurationManagerTest` ensures that sensitive data, such as API keys, is handled correctly and that the plugin identifies when it is ready for use. 

Key validation areas include:
*   **Isolation**: Uses `@TempDir` to redirect `user.home`, preventing tests from overwriting the user's actual `config.properties` [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:25-36]().
*   **Obfuscation**: Verifies that the XOR-based encryption allows for round-trips of complex strings, including Unicode and emojis [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:39-52]().
*   **State Validation**: Checks `isConfigured()` logic, which varies by provider (e.g., Ollama requires no key, while OpenAI does) [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:99-116]().

For details, see [ConfigurationManager Tests](#8.1).

Sources: [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:21-117]()

---

## Utilities & Data Transformation

The utility tests focus on the "Natural Language Space" transformation—how Ghidra data becomes a prompt and how LLM text becomes structured data.

**Data Transformation Pipeline**
```mermaid
graph LR
    subgraph "Ghidra Entity Space"
        FN["Function Name"]
        DC["Decompiled Code"]
    end

    subgraph "Logic Space"
        PB["PromptBuilder"]
        RP["ResponseParser"]
    end

    subgraph "LLM Space"
        PR["Raw Prompt"]
        RE["Raw Response"]
    end

    FN & DC --> PB
    PB -- "build()" --> PR
    PR -- "External API" --> RE
    RE --> RP
    RP -- "extract" --> FN_NEW["New Function Code"]
```
Sources: [src/test/java/ghidragpt/utils/PromptBuilderTest.java:33-39](), [src/test/java/ghidragpt/utils/ResponseParserTest.java:38-50]()

### Prompt Construction
`PromptBuilderTest` validates the fluent API used to construct LLM instructions. It ensures that sections like "Analysis Instructions" and "Notes" are formatted with consistent delimiters and that the factory method `createFunctionAnalysisPrompt` correctly embeds Ghidra function metadata [src/test/java/ghidragpt/utils/PromptBuilderTest.java:12-44]().

### Response Extraction
`ResponseParserTest` documents the tiered extraction strategy. It tests the parser's ability to find code within JSON fields (`code`, `rewritten_code`), Markdown code fences (e.g., ` ```java `), or as bare text fallbacks [src/test/java/ghidragpt/utils/ResponseParserTest.java:26-60](). It also validates the heuristic for `isSuccessfulResponse` by checking for negative keywords like "error" or "unable" [src/test/java/ghidragpt/utils/ResponseParserTest.java:94-102]().

For details, see [PromptBuilder & ResponseParser Tests](#8.2).

Sources: [src/test/java/ghidragpt/utils/PromptBuilderTest.java:10-45](), [src/test/java/ghidragpt/utils/ResponseParserTest.java:14-108]()

---

# Page: ConfigurationManager Tests

# ConfigurationManager Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/ghidragpt/config/ConfigurationManagerTest.java](src/test/java/ghidragpt/config/ConfigurationManagerTest.java)

</details>



The `ConfigurationManagerTest` class provides unit testing for the persistence and obfuscation logic of the GhidraGPT configuration system. It ensures that sensitive data like API keys are correctly handled through XOR-based obfuscation, that provider settings are persisted accurately, and that validation logic correctly identifies whether the plugin is ready for operation based on the selected provider's requirements.

### Test Environment & Isolation

To prevent tests from modifying the user's actual configuration file located at `~/.ghidragpt/config.properties`, the test suite utilizes JUnit 5's `@TempDir` to redirect the `user.home` system property.

*   **Setup**: The `redirectHome` method captures the original `user.home` and replaces it with a temporary path [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:26-29]().
*   **Teardown**: The `restoreHome` method ensures the system property is returned to its original state after all tests in the class have executed [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:32-36]().
*   **File I/O**: The tests primarily validate in-memory state and the logic of `ConfigurationManager` without explicitly calling `saveConfiguration()`, ensuring no artifacts are left on the disk [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:16-19]().

### API Key Obfuscation & Round-Trip Tests

The core of the configuration security testing focuses on the XOR-based obfuscation used to store API keys. The tests verify that the obfuscation is reversible and handles complex character sets.

| Test Case | Description | Source |
| :--- | :--- | :--- |
| **Standard Round-Trip** | Verifies a standard alphanumeric API key returns to its original form after obfuscation. | [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:39-44]() |
| **Unicode/Emoji Support** | Ensures that keys containing non-ASCII characters (e.g., Japanese characters, Emojis) are correctly handled. | [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:47-52]() |
| **Plaintext Check** | Confirms that once `setApiKey` is called, the internal state is marked as encrypted and the raw secret is not stored as plaintext. | [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:55-64]() |
| **Empty/Null Handling** | Validates that null or empty strings are treated as empty and do not trigger encryption flags. | [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:67-79]() |

**Configuration Data Flow**

The following diagram illustrates how the `ConfigurationManagerTest` interacts with the `ConfigurationManager` to verify the obfuscation lifecycle.

Title: API Key Obfuscation Verification Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User API Key"
        "Obfuscated String"
    end

    subgraph "Code Entity Space"
        "ConfigurationManagerTest" -- "setApiKey(key)" --> "ConfigurationManager"
        "ConfigurationManager" -- "encryptApiKey(bytes)" --> "XOR_Logic"
        "XOR_Logic" -- "Hex Encoding" --> "Stored_Value"
        "ConfigurationManagerTest" -- "getApiKey()" --> "ConfigurationManager"
        "ConfigurationManager" -- "decryptApiKey(bytes)" --> "XOR_Logic"
        "ConfigurationManagerTest" -- "assertEquals()" --> "Validation"
    end

    "User API Key" --> "ConfigurationManagerTest"
    "Stored_Value" --> "Obfuscated String"
```
Sources: [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:39-64]()

### Provider Validation & Defaults

The test suite validates the "Is Configured" state, which varies depending on the `GPTProvider` selected. This is critical for the UI to determine when to enable analysis actions.

#### Provider Persistence
The `providerRoundTrips` test ensures that the `APIClient.GPTProvider` enum is correctly stored and retrieved [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:82-86]().

#### Configuration Validation Logic
The `isConfigured()` method logic is tested against two distinct categories of providers:
1.  **Keyed Providers**: (e.g., OpenAI, Anthropic, OpenRouter) Require both a model name and a non-empty API key [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:99-107]().
2.  **Keyless Providers**: (e.g., Ollama) Require only a model name; the API key is allowed to be empty [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:110-116]().

#### Default Parameters
The suite asserts that a fresh instance of `ConfigurationManager` initializes with the correct sane defaults as defined in `APIClient`:
*   **Default Provider**: `OPENAI` [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:91]()
*   **Default Model**: `gpt-4` [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:92]()
*   **Numeric Defaults**: `DEFAULT_MAX_TOKENS`, `DEFAULT_TEMPERATURE`, and `DEFAULT_TIMEOUT_SECONDS` [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:93-95]()

**System Component Mapping**

This diagram maps the test assertions to the specific configuration properties and constants defined in the application.

Title: Configuration Property Mapping
```mermaid
graph LR
    subgraph "System Names"
        "Model Name"
        "Max Tokens"
        "Temperature"
        "Timeout"
    end

    subgraph "Code Entities (ghidragpt.config.ConfigurationManager)"
        "defaultsAreSaneOnFreshConfig()" -- "asserts" --> "getModel()"
        "defaultsAreSaneOnFreshConfig()" -- "asserts" --> "getMaxTokens()"
        "defaultsAreSaneOnFreshConfig()" -- "asserts" --> "getTemperature()"
        "defaultsAreSaneOnFreshConfig()" -- "asserts" --> "getTimeoutSeconds()"
    end

    subgraph "Constants (ghidragpt.service.APIClient)"
        "getModel()" -- "defaults to" --> "gpt-4"
        "getMaxTokens()" -- "defaults to" --> "DEFAULT_MAX_TOKENS"
        "getTemperature()" -- "defaults to" --> "DEFAULT_TEMPERATURE"
        "getTimeoutSeconds()" -- "defaults to" --> "DEFAULT_TIMEOUT_SECONDS"
    end
```
Sources: [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:89-96]()

Sources:
[src/test/java/ghidragpt/config/ConfigurationManagerTest.java:1-117]()

---

# Page: PromptBuilder & ResponseParser Tests

# PromptBuilder & ResponseParser Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/ghidragpt/utils/PromptBuilderTest.java](src/test/java/ghidragpt/utils/PromptBuilderTest.java)
- [src/test/java/ghidragpt/utils/ResponseParserTest.java](src/test/java/ghidragpt/utils/ResponseParserTest.java)

</details>



This section documents the unit tests for the utility layer of GhidraGPT, specifically focusing on the construction of LLM prompts and the extraction of structured data from LLM responses. These tests ensure that the bridge between Ghidra's internal data structures and the LLM's natural language interface remains robust and predictable.

## Overview

The `ghidragpt.utils` package contains two primary classes for handling LLM communication: `PromptBuilder` and `ResponseParser`. The corresponding test classes, `PromptBuilderTest` and `ResponseParserTest`, validate the formatting logic and the heuristic-based extraction strategies used to process non-deterministic AI outputs.

### Code to Natural Language Mapping

The following diagram illustrates how Ghidra entities are transformed into prompt sections and how LLM responses are mapped back into software components.

**Entity Transformation Flow**
```mermaid
graph TD
    subgraph "Ghidra Entity Space"
        A["Function Name"]
        B["Decompiled Code"]
        C["HighFunction Symbols"]
    end

    subgraph "PromptBuilder (Natural Language Space)"
        D["'Current function:' Section"]
        E["'Analysis Instructions:' Section"]
        F["'Notes:' Section"]
    end

    subgraph "ResponseParser (Extraction Logic)"
        G["JSON Field: 'code'"]
        H["Markdown Fence: 'java'"]
        I["Explanation Prose"]
    end

    A -->|"PromptBuilder.createFunctionAnalysisPrompt()"| D
    B -->|"PromptBuilder.createFunctionAnalysisPrompt()"| D
    D & E & F -->|"PromptBuilder.build()"| J["Raw Text Prompt"]
    
    K["LLM Response Text"] -->|"ResponseParser.extractFunctionCode()"| G
    K -->|"ResponseParser.extractFunctionCode()"| H
    K -->|"ResponseParser.extractExplanation()"| I
```
**Sources:** [src/test/java/ghidragpt/utils/PromptBuilderTest.java:33-39](), [src/test/java/ghidragpt/utils/ResponseParserTest.java:26-50]()

---

## PromptBuilderTest

`PromptBuilderTest` verifies the fluent API used to construct structured text prompts for the LLM. It ensures that sections are delimited correctly and that specific factory methods produce the expected context for function analysis.

### Key Test Scenarios

| Test Method | Purpose | Implementation Detail |
|:---|:---|:---|
| `addSection_formatsTitleAndContent` | Validates the standard section format. | Asserts that a title and content result in `Title:\nContent\n\n` [src/test/java/ghidragpt/utils/PromptBuilderTest.java:13-18](). |
| `builderMethodsChainAndAccumulate` | Tests the fluent API pattern. | Ensures `addSection`, `addInstructions`, and `addNotes` can be chained and all appear in the final output [src/test/java/ghidragpt/utils/PromptBuilderTest.java:21-30](). |
| `createFunctionAnalysisPrompt_includesNameAndCode` | Validates the static factory for function analysis. | Checks that both the function name and the provided decompiled code are embedded in the prompt [src/test/java/ghidragpt/utils/PromptBuilderTest.java:33-39](). |
| `emptyBuilderProducesEmptyString` | Edge case handling. | Verifies that a builder with no calls returns an empty string rather than null or whitespace [src/test/java/ghidragpt/utils/PromptBuilderTest.java:42-44](). |

**Sources:** [src/test/java/ghidragpt/utils/PromptBuilderTest.java:1-45]()

---

## ResponseParserTest

`ResponseParserTest` documents the multi-tiered extraction strategy used to handle LLM outputs. Because LLMs may return raw JSON, Markdown-wrapped code, or bare prose, the `ResponseParser` uses a fallback mechanism validated by these tests.

### Extraction Strategies and Data Flow

The `ResponseParser` attempts to extract code in a specific order of precedence, as demonstrated in the test suite.

**Code Extraction Precedence**
```mermaid
graph TD
    Input["LLM Response String"] --> JSON{"Is it JSON?"}
    JSON -- "Yes" --> Field["Check 'code' or 'rewritten_code' fields"]
    JSON -- "No" --> Fence{"Contains Markdown ```?"}
    Field --> Success["Return Extracted Code"]
    Fence -- "Yes" --> Strip["Strip fences (e.g., ```java)"]
    Fence -- "No" --> Pattern["Match 'Bare Function' Regex"]
    Strip --> Success
    Pattern -- "Match" --> Success
    Pattern -- "No Match" --> Failure["Return Null"]
```
**Sources:** [src/test/java/ghidragpt/utils/ResponseParserTest.java:26-64]()

### Validated Extraction Methods

#### 1. Function Code Extraction (`extractFunctionCode`)
The parser is tested against multiple formats:
*   **JSON Fields**: Specifically looks for `code` and `rewritten_code` keys [src/test/java/ghidragpt/utils/ResponseParserTest.java:26-35]().
*   **Markdown Fences**: Extracts code between ` ```java ` or similar fences, ensuring the fences themselves are stripped [src/test/java/ghidragpt/utils/ResponseParserTest.java:38-50]().
*   **Bare Fallback**: If no structure is found, it attempts to identify a function pattern in the raw text [src/test/java/ghidragpt/utils/ResponseParserTest.java:53-59]().
*   **Bias Note**: The tests currently acknowledge a Java-oriented bias in the `isValidFunctionCode` heuristic, providing a baseline for future C-oriented improvements [src/test/java/ghidragpt/utils/ResponseParserTest.java:10-13]().

#### 2. Explanation Extraction (`extractExplanation`)
The parser attempts to find the "reasoning" behind a rewrite:
*   It prioritizes the `explanation` JSON field [src/test/java/ghidragpt/utils/ResponseParserTest.java:69-72]().
*   It falls back to extracting prose found before a code block [src/test/java/ghidragpt/utils/ResponseParserTest.java:75-78]().
*   It provides a default string ("Function rewritten by model analysis") if no useful text is found [src/test/java/ghidragpt/utils/ResponseParserTest.java:81-84]().

#### 3. Success Detection (`isSuccessfulResponse`)
This method performs negative-keyword detection to filter out LLM refusals or errors:
*   Returns `false` if keywords like "error" or "unable to produce" are present [src/test/java/ghidragpt/utils/ResponseParserTest.java:99-102]().
*   Returns `true` for standard descriptive prose accompanying a rewrite [src/test/java/ghidragpt/utils/ResponseParserTest.java:94-96]().

**Sources:** [src/test/java/ghidragpt/utils/ResponseParserTest.java:1-108]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/ghidragpt.theme.properties](data/ghidragpt.theme.properties)
- [pom.xml](pom.xml)
- [src/main/java/ghidragpt/config/ConfigurationManager.java](src/main/java/ghidragpt/config/ConfigurationManager.java)
- [src/main/java/ghidragpt/service/APIClient.java](src/main/java/ghidragpt/service/APIClient.java)
- [src/main/java/ghidragpt/service/CodeAnalysis.java](src/main/java/ghidragpt/service/CodeAnalysis.java)
- [src/main/java/ghidragpt/service/FunctionAnalysis.java](src/main/java/ghidragpt/service/FunctionAnalysis.java)
- [src/main/java/ghidragpt/service/FunctionRewrite.java](src/main/java/ghidragpt/service/FunctionRewrite.java)
- [src/main/java/ghidragpt/service/VariableAnalysis.java](src/main/java/ghidragpt/service/VariableAnalysis.java)
- [src/main/java/ghidragpt/ui/Console.java](src/main/java/ghidragpt/ui/Console.java)
- [src/main/java/ghidragpt/utils/GhidraFunctionModifier.java](src/main/java/ghidragpt/utils/GhidraFunctionModifier.java)
- [src/main/java/ghidragpt/utils/PromptBuilder.java](src/main/java/ghidragpt/utils/PromptBuilder.java)
- [src/main/java/ghidragpt/utils/ResponseParser.java](src/main/java/ghidragpt/utils/ResponseParser.java)
- [src/main/java/ghidragpt/utils/SuggestionApplier.java](src/main/java/ghidragpt/utils/SuggestionApplier.java)

</details>



This glossary defines technical terms, framework concepts, and implementation-specific jargon used within the GhidraGPT codebase. It serves as a reference for engineers to map natural language concepts to specific code entities and Ghidra API interactions.

## Core Concepts & Architecture

The following diagram illustrates the relationship between Ghidra's native entities and the GhidraGPT service layer.

**System Architecture: Code Entity Mapping**
```mermaid
graph TD
    subgraph "Ghidra Code Space"
        A["Program"] -- "contains" --> B["Function"]
        B -- "analyzed by" --> C["DecompInterface"]
        C -- "produces" --> D["HighFunction"]
        D -- "contains" --> E["HighSymbol / HighVariable"]
    end

    subgraph "GhidraGPT Service Space"
        F["CodeAnalysis"] -- "orchestrates" --> G["FunctionRewrite"]
        G -- "extracts" --> H["FunctionAnalysis"]
        G -- "extracts" --> I["VariableAnalysis"]
        H -- "uses" --> J["PromptBuilder"]
        G -- "invokes" --> K["APIClient"]
    end

    subgraph "Database Mutation"
        L["GhidraFunctionModifier"]
        M["SuggestionApplier"]
    end

    B -.-> H
    E -.-> I
    K -- "JSON Response" --> N["ResponseParser"]
    N -- "Applied via" --> L
    N -- "Applied via" --> M
    L -- "updates" --> B
    M -- "updates" --> E
```
**Sources:** [src/main/java/ghidragpt/service/CodeAnalysis.java:23-35](), [src/main/java/ghidragpt/service/FunctionRewrite.java:56-77](), [src/main/java/ghidragpt/service/FunctionAnalysis.java:12-31](), [src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:14-21]()

### Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Audit** | A security-focused analysis workflow that scans decompiled C for common vulnerabilities like buffer overflows. | [src/main/java/ghidragpt/service/CodeAnalysis.java:73-154]() |
| **DecompInterface** | The Ghidra API entry point for converting low-level assembly/P-Code into high-level C code. | [src/main/java/ghidragpt/service/FunctionRewrite.java:69-71]() |
| **FunctionAnalysis** | A domain model that encapsulates function metadata (complexity, signature, variables) for prompt engineering. | [src/main/java/ghidragpt/service/FunctionAnalysis.java:12-31]() |
| **HighFunction** | The decompiler's representation of a function, including recovered data flow and symbols. | [src/main/java/ghidragpt/service/FunctionRewrite.java:102]() |
| **HighVariable** | A variable identified by the decompiler, which may be a register, stack slot, or memory location. | [src/main/java/ghidragpt/service/VariableAnalysis.java:8-16]() |
| **Rewrite** | The process of renaming functions/variables and updating types based on LLM suggestions. | [src/main/java/ghidragpt/service/FunctionRewrite.java:81-160]() |
| **SSE (Server-Sent Events)** | The protocol used for token-by-token streaming from LLM providers. | [src/main/java/ghidragpt/service/APIClient.java:171-182]() |
| **XOR Obfuscation** | The method used to hide API keys in `config.properties` using a static key. | [src/main/java/ghidragpt/config/ConfigurationManager.java:27-111]() |

---

## LLM Integration & Data Flow

GhidraGPT bridges the gap between Ghidra's static analysis and Natural Language Models by transforming binary metadata into structured prompts.

**Data Flow: From Decompiler to Console**
```mermaid
sequenceDiagram
    participant G as Ghidra (Decompiler)
    participant FR as FunctionRewrite
    participant PB as PromptBuilder
    participant AC as APIClient
    participant C as Console (UI)
    participant RP as ResponseParser
    participant GM as GhidraFunctionModifier

    G->>FR: Provide C Code & HighFunction
    FR->>PB: createFunctionAnalysisPrompt()
    PB-->>FR: Structured Text Prompt
    FR->>AC: sendRequest(prompt, callback)
    AC-->>C: appendStreamingText(chunk)
    AC->>FR: Full JSON String
    FR->>RP: parseVariableSuggestions()
    RP-->>FR: List<VariableSuggestion>
    FR->>GM: updateFunctionName / updateFunctionComment
    GM->>G: Transactional DB Update
```
**Sources:** [src/main/java/ghidragpt/service/FunctionRewrite.java:113-160](), [src/main/java/ghidragpt/ui/Console.java:166-180](), [src/main/java/ghidragpt/utils/SuggestionApplier.java:44-62](), [src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:26-47]()

### Analysis Metadata Definitions

*   **Function Complexity**: A heuristic-based classification (SIMPLE, MODERATE, COMPLEX, VERY_COMPLEX) derived from instruction count and parameter count [src/main/java/ghidragpt/service/FunctionAnalysis.java:64-77]().
*   **Variable Category**: A classification of symbols to help the LLM prioritize renaming. Categories include `TEMPORARY` (e.g., `uVar1`), `STACK` (e.g., `local_10`), and `WELL_NAMED` [src/main/java/ghidragpt/service/VariableAnalysis.java:25-43]().
*   **Needs Analysis**: A gating logic in `FunctionAnalysis` that determines if a function is trivial enough to skip analysis (e.g., simple getters) [src/main/java/ghidragpt/service/FunctionAnalysis.java:90-94]().

---

## UI & Configuration Components

### Console Messaging Types
The `ghidragpt.ui.Console` uses a `MessageType` enum to style output [src/main/java/ghidragpt/ui/Console.java:162-164]():
*   **HEADER**: Purple bold text for analysis start [src/main/java/ghidragpt/ui/Console.java:101-104]().
*   **FUNCTION**: Bright cyan for the target function name [src/main/java/ghidragpt/ui/Console.java:76-79]().
*   **ERROR**: Bright red for API or parsing failures [src/main/java/ghidragpt/ui/Console.java:86-89]().

### Configuration Persistence
Settings are managed by `ConfigurationManager` and stored in `~/.ghidragpt/config.properties` [src/main/java/ghidragpt/config/ConfigurationManager.java:16-17](). 
*   **api.key.encrypted**: The obfuscated API key [src/main/java/ghidragpt/config/ConfigurationManager.java:18]().
*   **api.provider**: The selected `GPTProvider` enum value (e.g., `OPENAI`, `OLLAMA`) [src/main/java/ghidragpt/config/ConfigurationManager.java:118-125]().
*   **XOR_KEY**: A static string used for byte-level XOR operations to prevent plain-text key exposure in the home directory [src/main/java/ghidragpt/config/ConfigurationManager.java:27]().

---

## Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **DTO** | Data Transfer Object | Used for JSON serialization in `APIClient` (e.g., `VariableSuggestion`). |
| **JDK** | Java Development Kit | Version 21+ required for Ghidra 12.1.x compatibility. |
| **LLM** | Large Language Model | The backend AI providing analysis (GPT-4, Claude, etc.). |
| **SSE** | Server-Sent Events | Used for real-time streaming of tokens to the `Console`. |

**Sources:** [README.md:87-90](), [src/main/java/ghidragpt/service/APIClient.java:182-190](), [src/main/java/ghidragpt/utils/SuggestionApplier.java:29-39]()