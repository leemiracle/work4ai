<!-- source: DeepWiki mcp.deepwiki.com · repo weirdmachine64/GhidraGPT · page 2 User Interface · fetched 2026-11-16 -->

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

