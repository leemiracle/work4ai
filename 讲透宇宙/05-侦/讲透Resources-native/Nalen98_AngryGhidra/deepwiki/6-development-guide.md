<!-- source: DeepWiki mcp.deepwiki.com · repo Nalen98/AngryGhidra · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [build.gradle](build.gradle)

</details>



This document provides technical information for developers who want to contribute to or modify the AngryGhidra plugin. It covers environment setup, project structure, architecture, build process, and common development tasks. For user-oriented documentation, see [Overview](#1) and [Installation and Setup](#2).

## Development Environment Setup

To develop AngryGhidra, you need:

1. Ghidra installation
2. Python 3.x with angr package installed
3. Java Development Kit (JDK) compatible with your Ghidra version
4. Gradle build tool

```bash
# Install Python dependencies
pip3 install angr

# Set Ghidra installation directory
export GHIDRA_INSTALL_DIR=/path/to/ghidra

# Build the extension
gradle
```

The `GHIDRA_INSTALL_DIR` environment variable is required by the build script to locate Ghidra resources.

Sources: [README.md:37-40](), [build.gradle:17-32]()

## Project Structure

The following diagram illustrates the project structure:

```mermaid
graph TD
    root["AngryGhidra Repository"]
    src["src/ - Java Source"]
    ghidra["ghidra/ - Plugin Package"]
    angryghidra["angryghidra/ - Plugin Classes"]
    python["python/ - Python Scripts"]
    angrpy["angryghidra.py - Angr Interface"]
    gradle["build.gradle - Build Config"]
    readme["README.md - Documentation"]
    images["images/ - Documentation Images"]
    
    root --> src
    root --> python
    root --> gradle
    root --> readme
    root --> images
    src --> ghidra
    ghidra --> angryghidra
    python --> angrpy
```

| Directory/File | Purpose |
|----------------|---------|
| src/ | Java source code for the Ghidra plugin |
| python/ | Python scripts for interfacing with angr |
| build.gradle | Defines the build process and dependencies |
| README.md | Basic documentation |
| images/ | Documentation images |

### Build Output Directories

The following directories are generated during build and excluded from version control (as specified in .gitignore):

- **dist/**: Contains the built extension (ZIP file)
- **lib/**: Contains external dependencies
- **build/**: Contains build artifacts

Sources: [build.gradle](), [.gitignore]()

## System Architecture

### Component Architecture

AngryGhidra combines Java components (for Ghidra integration) with Python components (for symbolic execution):

```mermaid
graph TD
    subgraph "Java Components"
        plugin["AngryGhidraPlugin - Main Plugin Class"]
        provider["AngryGhidraProvider - UI Provider"]
        popup["AngryGhidraPopupMenu - Context Menu"]
        processing["AngrProcessing - Execution Handler"]
        storage["UserAddressStorage - Address Management"]
        hooks["HookHandler - Hook Management"]
        color["LocalColorizingService - Highlighting"]
    end
    
    subgraph "Python Components"
        script["angryghidra.py - Angr Interface"]
        angr["angr Framework - Symbolic Execution"]
    end
    
    plugin --> provider
    plugin --> popup
    plugin --> storage
    provider --> processing
    provider --> hooks
    popup --> storage
    processing --> storage
    processing --> color
    processing --"JSON Configuration"--> script
    script --"Execution Results"--> processing
    script --> angr
```

Sources: High-Level Architecture Overview diagram from prompt

### Java Components

The following class diagram shows the key Java classes and their relationships:

```mermaid
classDiagram
    class AngryGhidraPlugin {
        -PluginTool tool
        -Program program
        -UserAddressStorage addressStorage
        -AngryGhidraProvider provider
        -AngryGhidraPopupMenu popup
        +init()
        +programActivated(Program)
    }
    
    class AngryGhidraProvider {
        -Program program
        -LocalColorizingService colorService
        -AngrProcessing angrProcessing
        +buildPanel()
        +resetState()
    }
    
    class AngrProcessing {
        -UserAddressStorage addressStorage
        -LocalColorizingService colorService
        +preparetoRun(File)
        +runAngr(String, String, String)
    }
    
    class UserAddressStorage {
        -Address destinationAddress
        -Address blankStateAddress
        -List~Address~ avoidAddresses
        +getDestinationAddress()
        +setDestinationAddress(Address)
    }
    
    class AngryGhidraPopupMenu {
        -UserAddressStorage addressStorage
        -LocalColorizingService colorService
        +setupActions()
    }
    
    class HookHandler {
        -AngryGhidraProvider provider
        +showWindow()
        +initializeGui()
    }
    
    AngryGhidraPlugin --|> Plugin : implements
    AngryGhidraPlugin --> AngryGhidraProvider : creates
    AngryGhidraPlugin --> AngryGhidraPopupMenu : creates
    AngryGhidraPlugin --> UserAddressStorage : creates
    AngryGhidraProvider --> AngrProcessing : creates
    AngryGhidraProvider --> HookHandler : creates
    AngrProcessing --> UserAddressStorage : uses
    AngrProcessing --> LocalColorizingService : uses
    AngryGhidraPopupMenu --> UserAddressStorage : uses
    AngryGhidraPopupMenu --> LocalColorizingService : uses
```

Key Java classes and their responsibilities:

| Class | Responsibility |
|-------|----------------|
| AngryGhidraPlugin | Main plugin class that implements Ghidra's Plugin interface |
| AngryGhidraProvider | Creates and manages the plugin's user interface |
| AngrProcessing | Orchestrates the symbolic execution process |
| UserAddressStorage | Stores addresses for symbolic execution |
| AngryGhidraPopupMenu | Implements context menu actions and hotkeys |
| HookHandler | Manages hook creation and configuration |
| LocalColorizingService | Handles address highlighting in Ghidra |

Sources: Plugin Architecture diagram from prompt

### Python Components

The Python side primarily consists of `angryghidra.py`, which interfaces with the angr framework:

1. Parses JSON configuration from the Java side
2. Sets up the angr project with the binary
3. Configures symbolic execution parameters
4. Performs the symbolic execution
5. Returns results as JSON

Key functions in angryghidra.py:
- Creating an angr Project
- Setting up symbolic memory and registers
- Configuring execution targets (start, destination, avoid)
- Managing hooks
- Finding and processing solution paths

Sources: Component Interaction Diagram, Data Flow Diagram from prompt

## Communication Between Java and Python

AngryGhidra uses JSON for communication between Java and Python:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Provider as "AngryGhidraProvider"
    participant Processing as "AngrProcessing"
    participant Python as "angryghidra.py"
    participant Angr as "angr Framework"
    
    User->>Provider: Configure settings
    User->>Provider: Run analysis
    Provider->>Processing: preparetoRun(angrFile)
    Processing->>Processing: Create JSON configuration
    Processing->>Python: Execute with config
    Python->>Python: Parse JSON config
    Python->>Angr: Create Project
    Python->>Angr: Configure symbolic execution
    Python->>Angr: Run exploration
    Angr->>Python: Return paths
    Python->>Python: Format results as JSON
    Python->>Processing: Return results
    Processing->>Provider: Update UI with results
    Processing->>Processing: Highlight addresses in listing
```

### JSON Configuration Format

The JSON configuration sent from Java to Python includes:

- Binary file information
- Address settings (start, destination, avoid)
- Symbolic memory configuration
- Hook definitions
- Execution options

### Results Format

The results returned from Python to Java include:

- Solution paths
- Constraints
- Memory and register values
- Execution traces

Sources: Component Interaction Diagram, Data Flow Diagram from prompt

## Build System

AngryGhidra uses Gradle for building. The build.gradle file defines the build process and dependencies.

### Key Gradle Configuration

```groovy
// Defining Ghidra installation directory
def ghidraInstallDir

if (System.env.GHIDRA_INSTALL_DIR) {
    ghidraInstallDir = System.env.GHIDRA_INSTALL_DIR
}
else if (project.hasProperty("GHIDRA_INSTALL_DIR")) {
    ghidraInstallDir = project.getProperty("GHIDRA_INSTALL_DIR")
}

// Dependencies
dependencies {
   implementation 'org.json:json:20200518'
}

// Copy dependencies to lib directory
task copyLib(type: Copy) {
    from configurations.runtimeOnly
    into "lib"
}
```

Dependencies:
- org.json:json:20200518 (Java JSON library)
- angr (Python symbolic execution framework)

The build process:
1. Verifies Ghidra installation directory
2. Applies Ghidra extension build configuration
3. Adds dependencies
4. Copies libraries to lib directory
5. Creates the extension ZIP file

Sources: [build.gradle:17-50]()

## Common Development Tasks

### Extending the UI

To add new UI elements:
1. Modify `AngryGhidraProvider` class to add components
2. Update event handlers
3. Connect to backend processing in `AngrProcessing`

### Enhancing angr Integration

To extend symbolic execution capabilities:
1. Modify `angryghidra.py` to add functionality
2. Update JSON configuration handling
3. Add corresponding UI elements in Java if needed

### Adding Hotkeys

AngryGhidra uses hotkeys for efficient operation:

| Hotkey | Function |
|--------|----------|
| Z | Set destination address |
| X | Set start address |
| J | Set avoid address |
| K | Reset destination address |
| T | Reset start address |
| P | Reset avoid address |
| U | Apply patched bytes |

To add new hotkeys:
1. Add actions to `AngryGhidraPopupMenu`
2. Register key bindings
3. Implement action handlers

Sources: [README.md:11-24]()

## Plugin Registration Process

AngryGhidra follows Ghidra's plugin registration flow:

1. Plugin class is discovered through extension points
2. Plugin is initialized when Ghidra starts
3. Plugin activates when a program is opened
4. Plugin creates UI components and registers actions

## Testing and Debugging

### Testing Extensions

1. Build the extension with Gradle
2. Install the extension in Ghidra using "File → Install Extensions..."
3. Enable the plugin in your project by checking the box in "New Plugins Found" or via "File → Configure → Miscellaneous → AngryGhidraPlugin"
4. Test with sample binaries

### Debugging Techniques

- Use Ghidra's Console for Java-side logging
- Add print statements to angryghidra.py for Python-side debugging
- Inspect JSON configuration for correctness
- Test component parts in isolation

Sources: [README.md:41-42]()

## Creating a Pull Request

When contributing to AngryGhidra:

1. Fork the repository
2. Create a branch for your feature
3. Make your changes following the project structure
4. Test thoroughly with different binaries
5. Submit a pull request with a clear description of changes

When modifying code, ensure you maintain compatibility with both Ghidra and angr interfaces, as changes to either dependency may affect the plugin.