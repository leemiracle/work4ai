<!-- source: DeepWiki mcp.deepwiki.com · repo Nalen98/AngryGhidra · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.gradle](build.gradle)

</details>



This document provides comprehensive instructions for installing and configuring the AngryGhidra plugin. It covers prerequisites, installation steps, and initial configuration to ensure proper integration between Ghidra and the Angr symbolic execution engine.

For information about using the plugin's interface after installation, see [User Interface](#3).

## Prerequisites

Before installing AngryGhidra, ensure your environment meets the following requirements:

| Requirement | Description |
|-------------|-------------|
| Ghidra | A working installation of the Ghidra reverse engineering framework |
| Python 3 | Python 3.6 or later installed and accessible in PATH |
| Gradle | Build tool for compiling the plugin (often included with Ghidra) |
| Internet access | For downloading dependencies during installation |

Sources: [README.md:37-39]()

## Installation Process

The installation of AngryGhidra consists of three main phases: installing Python dependencies, building the plugin, and integrating it with Ghidra.

```mermaid
flowchart TB
    subgraph "Prerequisites Setup"
        A["Install Ghidra"] --> B["Install Python 3"]
        B --> C["Add Python to PATH"]
        C --> D["Install Gradle (if needed)"]
    end
    
    subgraph "AngryGhidra Installation"
        E["Install Angr (pip3 install angr)"] --> F["Clone AngryGhidra repository"]
        F --> G["Build with Gradle"]
        G --> H["Install Extension in Ghidra"]
    end
    
    subgraph "Plugin Activation"
        I["Enable in New Plugins window"] --> J["Or enable in Configure menu"]
        J --> K["Verify installation"]
    end
    
    D --> E
    H --> I
```

Sources: [README.md:36-42](), [build.gradle:1-15]()

### 1. Installing Python Dependencies

AngryGhidra requires the Angr symbolic execution engine to be installed in your Python environment:

1. Open a terminal or command prompt
2. Install Angr using pip:
   ```
   pip3 install angr
   ```
3. Verify Python 3 is in your system PATH environment variable
   - This step is **required** for the plugin to find and use the Python interpreter

Sources: [README.md:38-39]()

### 2. Building the Plugin

The plugin must be built using Gradle before it can be installed in Ghidra:

1. Set the Ghidra installation directory either by:
   - Setting the `GHIDRA_INSTALL_DIR` environment variable
   ```
   export GHIDRA_INSTALL_DIR=/path/to/ghidra
   ```
   - Or by passing it as a Gradle property
   ```
   gradle -PGHIDRA_INSTALL_DIR=/path/to/ghidra
   ```

2. Run the Gradle build command from the AngryGhidra project directory:
   ```
   gradle
   ```

This process will compile the plugin and package it as a Ghidra extension.

Sources: [README.md:40](), [build.gradle:1-33]()

### 3. Installing in Ghidra

After building the plugin, install it in Ghidra:

1. Launch Ghidra
2. Go to `File → Install Extensions...`
3. Navigate to the built extension file (typically in the `dist` directory of the AngryGhidra project)
4. Select the extension and click "Install"
5. Restart Ghidra when prompted

Sources: [README.md:40]()

## Configuration

After installation, the plugin must be enabled for each Ghidra project:

```mermaid
sequenceDiagram
    actor User
    participant Ghidra
    participant PluginManager as "Plugin Manager"
    participant AngryGhidra as "AngryGhidra Plugin"
    participant PythonEnv as "Python Environment"
    
    User->>Ghidra: Launch Ghidra
    User->>Ghidra: Open/Create Project
    Ghidra->>PluginManager: Initialize plugins
    alt New plugin detected
        PluginManager->>User: Show "New Plugins Found" dialog
        User->>PluginManager: Check "AngryGhidra" box
    else Manual configuration
        User->>Ghidra: Navigate to File → Configure → Miscellaneous
        User->>PluginManager: Enable "AngryGhidraPlugin"
    end
    PluginManager->>AngryGhidra: Initialize plugin
    AngryGhidra->>PythonEnv: Verify Python and Angr availability
    PythonEnv-->>AngryGhidra: Confirmation
    AngryGhidra-->>Ghidra: Add UI components
```

### Enabling the Plugin

There are two ways to enable the plugin:

1. **Automatic detection**:
   - When you open a project after installing the plugin, Ghidra will display a "New Plugins Found" dialog
   - Check the box next to "AngryGhidra" to enable it for your project

2. **Manual configuration**:
   - If the dialog doesn't appear, go to `File → Configure → Miscellaneous`
   - Find and enable "AngryGhidraPlugin" in the list

Sources: [README.md:41-42]()

## Component Integration Diagram

The following diagram illustrates how the installed components interact within the system:

```mermaid
graph TD
    subgraph "Development Environment"
        GradleBuild["Gradle Build System"]
        PluginSource["AngryGhidra Source Code"]
        JsonLib["JSON Library Dependency"]
    end
    
    subgraph "Runtime Environment"
        GhidraApp["Ghidra Application"]
        AngryPlugin["AngryGhidraPlugin"]
        PythonRuntime["Python 3 Runtime"]
        AngrLibrary["Angr Library"]
        ClaripySolver["Claripy Solver"]
    end
    
    GradleBuild -->|"Builds"| AngryPlugin
    PluginSource -->|"Source for"| GradleBuild
    JsonLib -->|"Integrated into"| GradleBuild
    
    GhidraApp -->|"Loads"| AngryPlugin
    AngryPlugin -->|"Executes"| PythonRuntime
    PythonRuntime -->|"Uses"| AngrLibrary
    AngrLibrary -->|"Uses"| ClaripySolver
```

Sources: [build.gradle:35-52](), [README.md:5]()

## Verification

To verify successful installation and configuration:

1. Launch Ghidra and open a project with a binary loaded
2. Look for the AngryGhidra plugin icon in the tool bar or check if it appears in the Ghidra CodeBrowser window
3. Try setting a destination address using the `Z` hotkey (this confirms the plugin's interface is working)
4. Run a simple symbolic execution to verify complete functionality

If the plugin doesn't appear to be working:

1. Check Console output for any error messages related to Python or Angr
2. Verify that Python 3 is correctly added to your PATH environment variable
3. Ensure Angr is properly installed in your Python environment

## Troubleshooting

Common installation issues and their solutions:

| Issue | Solution |
|-------|----------|
| "Python not found" error | Ensure Python 3 is installed and added to PATH |
| Gradle build fails | Check GHIDRA_INSTALL_DIR is set correctly |
| Plugin not appearing in Ghidra | Verify it's enabled in project configuration |
| Angr execution fails | Check Angr installation with `pip3 list \| grep angr` |

Sources: [README.md:37-42](), [build.gradle:17-32]()

The installation and setup process creates the connection between Ghidra's Java-based environment and the Python-based Angr symbolic execution engine, allowing them to work together through the AngryGhidra plugin interface.

---

