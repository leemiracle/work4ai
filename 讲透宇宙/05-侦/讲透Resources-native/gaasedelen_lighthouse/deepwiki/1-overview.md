<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/lighthouse · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to Lighthouse, a code coverage explorer plugin designed for reverse engineers working with IDA Pro and Binary Ninja. It explains the purpose, architecture, and core features of Lighthouse, serving as a gateway to more detailed documentation about specific components of the system.

For installation instructions, see [Installation](#1.2). For information about the user interface, see [User Interface](#2).

## What is Lighthouse?

Lighthouse is a powerful code coverage explorer that enables software researchers to interactively analyze execution maps for native applications without requiring symbols or source code. It integrates seamlessly with IDA Pro and Binary Ninja disassemblers, providing visual representation of code coverage data through "painting" executed instructions in the disassembly views.

The plugin placed 2nd in IDA's 2017 Plug-In Contest and was nominated in the 2021 Pwnie Awards for its contributions to the security research industry.

Sources: [README.md:7-13]()

## Key Features

- **Coverage visualization**: Paints executed code across linear disassembly, graph, and decompiler views
- **Multi-file support**: Load and analyze multiple coverage files simultaneously
- **Coverage composition**: Perform logical operations between coverage sets using an interactive shell
- **Function-level analysis**: Explore coverage statistics at the function level
- **Cross-references**: Identify which coverage sets executed specific blocks of code
- **HTML reporting**: Generate shareable HTML coverage reports
- **Theme support**: Light and dark themes that adapt to your disassembler configuration

Sources: [README.md:15-25](), [README.md:59-67](), [README.md:107-149](), [README.md:171-180](), [README.md:98-104](), [README.md:181-191]()

## System Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Core Components"
        LC["LighthouseCore"]
        CD["CoverageDirector"]
        DM["DatabaseMetadata"]
        DC["DatabaseCoverage"]
        DP["DatabasePainter"]
    end
    
    subgraph "User Interface"
        UIC["UI Components"]
        CO["CoverageOverview"]
        CS["CoverageShell"]
        CX["CoverageXref"]
        CCB["CoverageComboBox"]
    end
    
    subgraph "Disassembler Integration"
        DI["Disassembler API"]
        IDA["IDA Pro Integration"]
        BN["Binary Ninja Integration"]
    end
    
    subgraph "Coverage Sources"
        PIN["Intel PIN Tool"]
        FRIDA["Frida Tool"]
        DRCOV["DynamoRIO drcov"]
    end
    
    LC --> CD
    LC --> UIC
    LC --> DP
    LC --> DI
    
    CD --> DM
    CD --> DC
    
    UIC --> CO
    UIC --> CS
    UIC --> CX
    UIC --> CCB
    
    DI --> IDA
    DI --> BN
    
    PIN --> CD
    FRIDA --> CD
    DRCOV --> CD
    
    DP --> IDA
    DP --> BN
```

The architecture diagram above shows the main components of Lighthouse. The `LighthouseCore` serves as the central integration point, connecting to the `CoverageDirector` for managing coverage data, the UI components for user interaction, the `DatabasePainter` for visualizing coverage, and the disassembler-specific APIs. The system is designed to work with multiple disassemblers while sharing most of its core functionality.

Sources: Core System Architecture diagram from the provided material

## User Workflow

```mermaid
sequenceDiagram
    actor User
    participant Disassembler as "IDA Pro/Binary Ninja"
    participant Lighthouse as "LighthouseCore"
    participant Director as "CoverageDirector"
    participant Painter as "DatabasePainter"
    participant Overview as "CoverageOverview"
    
    User->>Disassembler: Load binary
    User->>Disassembler: Select "Load Coverage File(s)"
    Disassembler->>Lighthouse: interactive_load_file()
    Lighthouse->>Director: load_coverage_files()
    Director->>Director: Process coverage data
    Director->>Lighthouse: coverage_switched signal
    Lighthouse->>Painter: repaint()
    Painter->>Disassembler: Color executed instructions
    Lighthouse->>Overview: Open coverage overview window
    
    User->>Overview: View function coverage statistics
    User->>Overview: Use composing shell (A & B)
    Overview->>Director: create_composition()
    Director->>Director: Compute composition
    Director->>Lighthouse: coverage_created signal
    Lighthouse->>Painter: repaint()
    Painter->>Disassembler: Update coverage visualization
```

This sequence diagram illustrates the typical workflow when using Lighthouse. A user loads a binary in their disassembler, then loads coverage data through Lighthouse. The plugin processes this data, visualizes it in the disassembler views, and opens the Coverage Overview window for detailed analysis. Users can then interact with the plugin to explore, filter, and compose coverage data.

Sources: User Interaction Flow diagram from the provided material, [README.md:49-58]()

## Core Components

### LighthouseCore

The central component that initializes and coordinates all other components. It handles the integration with the disassembler, manages coverage settings, and processes user interactions.

### CoverageDirector

Manages all coverage data operations including:
- Loading coverage files
- Mapping coverage data to functions and basic blocks
- Managing coverage compositions
- Handling coverage metadata

### DatabaseMetadata

Extracts and manages metadata from the disassembler's database, including function information, basic block details, and module information.

### DatabasePainter

Responsible for visualizing coverage data in the disassembler's various views, such as:
- Graph view
- Linear disassembly view
- Decompiler view (where supported)

### UI Components

| Component | Purpose |
|-----------|---------|
| CoverageOverview | Main widget showing function-level coverage statistics |
| CoverageShell | Interactive shell for coverage composition using logical operations |
| CoverageXref | Dialog showing which coverage sets executed a specific block |
| CoverageComboBox | Dropdown for selecting and managing coverage sets |

Sources: Core System Architecture diagram, [README.md:70-76](), [README.md:107-111](), [README.md:171-180](), [README.md:90-96]()

## Coverage Visualization

Lighthouse enhances the disassembler's interface by painting executed code in different views:

- **Graph view**: Highlights executed basic blocks
- **Linear view**: Shows executed instructions in the linear disassembly
- **Decompiler view**: Colors executed code in the decompiler output (IDA Pro only; coming soon for Binary Ninja)

The visualization uses different background colors to distinguish between executed and non-executed code, with a consistent theme system that adapts to the disassembler's color scheme.

```mermaid
graph TD
    subgraph "Coverage Visualization Flow"
        CD["CoverageDirector"]
        DP["DatabasePainter"]
        IDP["IDAPainter"]
        BNP["BinjaPainter"]
        GV["Graph View"]
        LV["Linear View"]
        DV["Decompiler View"]
    end
    
    CD --> |"coverage data"| DP
    DP --> |"IDA implementation"| IDP
    DP --> |"Binja implementation"| BNP
    
    IDP --> |"paint blocks"| GV
    IDP --> |"paint instructions"| LV
    IDP --> |"paint text"| DV
    
    BNP --> |"paint blocks"| GV
    BNP --> |"paint instructions"| LV
```

The diagram above illustrates how coverage data flows from the `CoverageDirector` to the appropriate painter implementation, which then applies the visualization to different views in the disassembler.

Sources: [README.md:59-67](), Coverage Data Flow diagram from the provided material

## Coverage Analysis Tools

Lighthouse provides several tools for analyzing coverage data:

### Coverage Overview

The main interface for analyzing function-level coverage statistics. It displays a table of functions with coverage metrics and provides access to other Lighthouse features.

### Coverage Shell

An interactive command-line interface for composing coverage sets using logical operations:
- `A & B`: Shows code executed in both coverage sets A and B
- `A - B`: Shows code executed in A but not in B
- `A | B`: Shows code executed in either A or B
- `A ^ B`: Shows code executed in either A or B, but not both

### Coverage Xref

Allows users to see which coverage sets include a specific block or instruction, providing insight into which execution paths hit particular code.

### Search and Filtering

Users can search and filter functions in the coverage overview using queries prefixed with `/`, making it easier to focus on specific parts of the codebase.

Sources: [README.md:70-76](), [README.md:107-149](), [README.md:171-180](), [README.md:153-159]()

## Supported Coverage Collection Methods

Lighthouse supports coverage data from multiple sources:

- **Intel PIN Tool**: A bundled PIN tool for collecting coverage on Windows/Linux
- **Frida Tool**: A script for collecting coverage from mobile and desktop applications
- **DynamoRIO drcov**: Coverage files in drcov format from DynamoRIO
- **Custom formats**: Support for additional coverage file formats

For more information on coverage collection, see [Coverage Collection](#5).

Sources: [README.md:57-58](), Coverage Data Flow diagram

---

