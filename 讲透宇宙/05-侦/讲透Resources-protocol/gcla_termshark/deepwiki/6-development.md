<!-- source: DeepWiki mcp.deepwiki.com · repo gcla/termshark · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides information for developers who want to contribute to Termshark. It covers setting up a development environment, building from source, understanding the system architecture, and the contribution process.

For information about installing and using Termshark, please see [Overview](#1).

## Development Environment Setup

### Prerequisites

To develop Termshark, you'll need:

1. Go programming language (version 1.14 or higher)
2. tshark (command-line version of Wireshark)
3. Git for version control

Sources: [README.md:30-44]()

### Development Workflow Diagram

```mermaid
graph TD
    Clone["Clone Repository"] --> SetupEnv["Setup Environment"]
    SetupEnv --> Build["Build from Source"]
    Build --> Test["Run Tests"]
    Test --> Modify["Make Code Changes"]
    Modify --> TestChanges["Test Changes"]
    TestChanges --> CreatePR["Create Pull Request"]
```

Sources: [README.md:28-44](), [.github/ISSUE_TEMPLATE/bug_report.md:10-47]()

## Build System

Termshark uses Go modules for dependency management, making it straightforward to build from source.

### Building from Source

For Go 1.18 and newer:

```bash
# Set Go modules mode
export GO111MODULE=on

# Install the latest release
go install github.com/gcla/termshark/v2/cmd/termshark@v2.4.0

# Add to your PATH (if not already there)
export PATH=$PATH:~/go/bin/
```

For Go versions between 1.14 and 1.17:

```bash
export GO111MODULE=on
go get github.com/gcla/termshark/v2/cmd/termshark
```

For local development, you can build directly from your cloned repository:

```bash
cd cmd/termshark
go build
```

This creates the `termshark` executable in the current directory, which you can use for testing your changes.

Sources: [README.md:29-44](), [.gitignore:6]()

## System Architecture

Understanding the system architecture is essential for effective development. Termshark is structured around several key components that work together to provide terminal-based packet analysis.

### Termshark Architecture Diagram

```mermaid
graph TD
    User["User"] -->|"interacts with"| TUI["Termshark TUI"]
    
    subgraph CoreComponents
        Main["Main Application"]
        Utils["Utility Functions"]
        Config["Configuration System"]
    end
    
    subgraph UIComponents
        UISystem["UI System"]
        Widgets["Widgets"]
        Palette["Color Palettes/Themes"]
        StreamUI["Stream UI"]
        ConvsUI["Conversations UI"]
        FilterUI["Filter UI"]
        ColumnsUI["Columns UI"]
    end
    
    subgraph NetworkAnalysis
        PacketLoader["Packet Loader"]
        StreamLoader["Stream Loader"]
        ConvsLoader["Conversations Loader"]
        CapInfo["Capture Info"]
    end
    
    subgraph ExternalDependencies
        Tshark["tshark"]
        Dumpcap["dumpcap"]
        Capinfos["capinfos"]
    end
    
    TUI --> Main
    Main --> UISystem
    Main --> PacketLoader
    
    UISystem --> Widgets
    UISystem --> Palette
    UISystem --> StreamUI
    UISystem --> ConvsUI
    UISystem --> FilterUI
    UISystem --> ColumnsUI
    
    PacketLoader --> Tshark
    StreamLoader --> Tshark
    ConvsLoader --> Tshark
    CapInfo --> Capinfos
    PacketLoader --> Dumpcap
    
    Utils --> Main
    Utils --> UISystem
    Utils --> NetworkAnalysis
    
    Config --> Main
    Config --> UISystem
    Config --> NetworkAnalysis
```

### Data Flow Diagram

```mermaid
flowchart LR
    subgraph InputSources
        PcapFile["PCAP File"]
        LiveInterface["Network Interface"]
    end

    subgraph Processing
        Dumpcap["dumpcap"]
        Tshark["tshark"]
        PsmlParser["PSML Parser"]
        PdmlParser["PDML Parser"]
        StreamReassembly["Stream Reassembly"]
        ConvsAnalysis["Conversations Analysis"]
    end

    subgraph UIViews
        PacketList["Packet List View"]
        PacketDetails["Packet Details View"]
        PacketBytes["Packet Hex View"]
        StreamView["Stream View"]
        ConversationsView["Conversations View"]
        FilterWidget["Filter Widget"]
    end

    PcapFile --> Tshark
    LiveInterface --> Dumpcap --> Tshark
    
    Tshark -- "PSML output" --> PsmlParser
    Tshark -- "PDML output" --> PdmlParser
    Tshark -- "Raw bytes" --> PacketBytes
    Tshark -- "Stream data" --> StreamReassembly
    Tshark -- "Conversations data" --> ConvsAnalysis
    
    PsmlParser --> PacketList
    PdmlParser --> PacketDetails
    StreamReassembly --> StreamView
    ConvsAnalysis --> ConversationsView
    
    FilterWidget -- "Display filter" --> Tshark
```

The diagrams illustrate how data flows through the system and how the components interact. Termshark uses tshark to process pcap files or data from live network interfaces, then parses the output into different formats (PSML, PDML, raw bytes, etc.) for display in the UI.

## Testing

Termshark employs Go's standard testing framework. To run tests on your local development environment:

```bash
go test ./...
```

This command runs all tests in the project, ensuring your changes maintain compatibility with existing functionality.

Sources: [.gitignore:7-9]()

## Contributing

### Issue Reporting

When reporting bugs or issues:

1. Verify you're running the latest versions of Termshark and Wireshark
2. Check the README and User Guide for existing solutions
3. Search existing issues to avoid duplicates
4. Provide detailed information:
   - Current behavior
   - Expected behavior
   - Steps to reproduce
   - Screenshots if applicable
   - Environment details (use `termshark -v` output)

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:10-47]()

### Feature Requests

When requesting new features:

1. Describe the problem your feature request addresses
2. Explain your proposed solution
3. Mention alternatives you've considered
4. Provide additional context if helpful

Sources: [.github/ISSUE_TEMPLATE/feature_request.md:10-22]()

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes following the project's coding standards
4. Test your changes thoroughly
5. Submit a pull request with a clear description of the changes

## Release Process

The release process for Termshark involves:

1. Version bumping in relevant files
2. Updating the changelog
3. Creating release builds for various platforms
4. Publishing the release on GitHub

Pre-compiled executables are available via GitHub releases, and the latest build from the master branch is available through continuous integration.

Sources: [README.md:62-64]()

## External Dependencies

Termshark relies on several external dependencies:

| Dependency | Purpose |
|------------|---------|
| tshark | Command-line network protocol analyzer |
| tcell | Cell-based terminal handling package |
| gowid | Compositional terminal UI widgets |

Note that tshark must be in your `PATH` for Termshark to function. Version 1.10.2 or higher is required.

Sources: [README.md:70-78]()

---

