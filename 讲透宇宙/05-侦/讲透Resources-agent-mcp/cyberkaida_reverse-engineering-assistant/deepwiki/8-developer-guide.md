<!-- source: DeepWiki mcp.deepwiki.com · repo cyberkaida/reverse-engineering-assistant · page 8 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-ghidra.yml](.github/workflows/publish-ghidra.yml)
- [.github/workflows/publish-to-pypi.yml](.github/workflows/publish-to-pypi.yml)
- [DEVELOPER.md](DEVELOPER.md)
- [ghidra-assistant/gext-build](ghidra-assistant/gext-build)
- [requirements.txt](requirements.txt)

</details>



This document provides essential information for developers who want to contribute to or extend the Reverse Engineering Assistant (ReVa) project. It covers setting up a development environment, building the various components, adding new features, and understanding the release process. For architecture details, see [Architecture](#2).

## Development Environment

### Prerequisites

To develop for ReVa, you'll need:

- Python 3.x for `reva-server` and `reva-chat`
- JDK and Gradle 7.x for the Ghidra extension (Gradle 7 specifically for Ghidra compatibility)
- Ghidra installed with the `GHIDRA_INSTALL_DIR` environment variable set
- gRPC tools for protocol compilation

```mermaid
graph TD
    subgraph "Development Environment"
        P["Python 3.x"] --> RS["reva-server"]
        P --> RC["reva-chat"]
        J["JDK"] --> GE["Ghidra Extension"]
        G["Gradle 7.x"] --> GE
        GP["gRPC Tools"] --> PD["Protocol Definitions"]
        GI["Ghidra Install"] --> GE
    end
```

Sources: [DEVELOPER.md:34-38](), [requirements.txt]()

### System Architecture Overview

ReVa consists of three main components that communicate via gRPC:

```mermaid
graph LR
    subgraph "Components"
        GE["Ghidra Extension"] <--> |"gRPC"| RS["reva-server"]
        RS <--> |"gRPC"| RC["reva-chat"]
    end
    
    subgraph "Relationships"
        GE -- "1:1" --> RS
        RC -- "Many:1" --> RS
    end
```

Sources: [DEVELOPER.md:7-30]()

## Building ReVa Components

### Protocol Definitions

Before building any component, you need to compile the protocol buffer definitions:

```bash
# From repository root
make protocol
```

Sources: [.github/workflows/publish-to-pypi.yml:23-25]()

### Building Python Components

The Python components (`reva-server` and `reva-chat`) are built using standard Python packaging tools:

```bash
# From the reverse-engineering-assistant directory
python -m build
```

This creates distribution packages in the `dist/` directory.

Sources: [.github/workflows/publish-to-pypi.yml:26-27]()

### Building the Ghidra Extension

The Ghidra extension requires specific build tools:

```bash
# From the ghidra-assistant directory
gradle buildExtension
```

For UNIX systems, there's a helper script that builds and installs the extension:

```bash
# From the ghidra-assistant directory
./gext-build
```

This script removes older versions, builds the extension, and installs it to your Ghidra user directory.

Sources: [DEVELOPER.md:32-46](), [ghidra-assistant/gext-build]()

## Adding New Tools to ReVa

ReVa uses a tool-based architecture that makes it extensible. There are two main types of tools:

1. **reva-server → Extension Tools**: Allow ReVa to interact with Ghidra and the binary
2. **Extension → reva-server Tools**: Allow Ghidra to make queries to the LLM

```mermaid
graph TD
    subgraph "Tool System"
        subgraph "Extension → reva-server Tools"
            ETR1["Explain Code"]
            ETR2["Suggest Name"]
            ETR3["Set Comment"]
        end
        
        subgraph "reva-server → Extension Tools"
            RTE1["GetDecompilation"]
            RTE2["GetSymbols"]
            RTE3["SetSymbolName"]
            RTE4["GetCursor"]
        end
        
        ETR1 --> LLM["LLM Interface"]
        ETR2 --> LLM
        ETR3 --> LLM
        
        LLM --> RTE1
        LLM --> RTE2
        LLM --> RTE3
        LLM --> RTE4
    end
```

Sources: [DEVELOPER.md:47-76]()

### Adding a New Tool

To add a new tool to ReVa:

1. Add a protocol entry to the `protocol/` directory
2. Implement the server-side in the appropriate location:
   - For reva-server → Extension tools: Add to `ghidra-assistant/src/main/java/reva/Handlers/`
   - For Extension → reva-server tools: Add to `reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/`
3. Add a client stub to call the server
4. Register the tool with the appropriate service

Sources: [DEVELOPER.md:78-90]()

## Release Process

ReVa uses GitHub Actions for automated builds and releases.

### Python Package Release Workflow

```mermaid
flowchart TD
    Push["Push to Repository"] --> CheckTag{"Is Tagged?"}
    CheckTag -- "No" --> BuildOnly["Build Only"]
    CheckTag -- "Yes" --> Build["Build Package"]
    Build --> CompileProto["Compile Protobuf"]
    CompileProto --> CreatePyPI["Create PyPI Package"]
    CreatePyPI --> PublishPyPI["Publish to PyPI"]
    PublishPyPI --> SignPackage["Sign Package with Sigstore"]
    SignPackage --> CreateRelease["Create GitHub Release"]
```

The workflow:
1. Builds the Python distribution on every push
2. Publishes to PyPI only when a tag is pushed
3. Signs the package with Sigstore
4. Creates a GitHub release with the distribution

Sources: [.github/workflows/publish-to-pypi.yml]()

### Ghidra Extension Release Workflow

```mermaid
flowchart TD
    Push["Push to Repository"] --> MatrixBuild["Matrix Build"]
    MatrixBuild --> BuildOS1["Build on Ubuntu"]
    MatrixBuild --> BuildOS2["Build on Windows"]
    MatrixBuild --> BuildOS3["Build on macOS"]
    
    BuildOS1 --> BuildGV1["Build for Ghidra 11.1"]
    BuildOS1 --> BuildGV2["Build for Ghidra 11.1.1"]
    BuildOS1 --> BuildGV3["Build for Ghidra 11.1.2"]
    
    BuildOS2 --> BuildGV4["Build for Ghidra 11.1"]
    BuildOS2 --> BuildGV5["Build for Ghidra 11.1.1"]
    BuildOS2 --> BuildGV6["Build for Ghidra 11.1.2"]
    
    BuildOS3 --> BuildGV7["Build for Ghidra 11.1"]
    BuildOS3 --> BuildGV8["Build for Ghidra 11.1.1"]
    BuildOS3 --> BuildGV9["Build for Ghidra 11.1.2"]
    
    BuildGV1 --> Upload["Upload Artifacts"]
    BuildGV2 --> Upload
    BuildGV3 --> Upload
    BuildGV4 --> Upload
    BuildGV5 --> Upload
    BuildGV6 --> Upload
    BuildGV7 --> Upload
    BuildGV8 --> Upload
    BuildGV9 --> Upload
    
    Upload --> SignRelease["Sign and Release"]
```

The workflow:
1. Builds the extension on multiple platforms (Ubuntu, Windows, macOS)
2. Builds for multiple Ghidra versions (11.1, 11.1.1, 11.1.2)
3. Uploads the distributions as artifacts
4. Signs and releases the distributions

Sources: [.github/workflows/publish-ghidra.yml]()

## Error Handling and Debugging

When developing for ReVa, you'll need to understand the error handling mechanisms across different components. For more details on error handling, see [Error Handling](#8.2).

Key debugging techniques:
- Use logging statements in Python components
- Set appropriate log levels during development
- Test gRPC services individually
- Check Ghidra's logs for extension-related issues

## Contribution Guidelines

When contributing to ReVa:
1. Follow the existing code style
2. Add appropriate tests for new functionality
3. Document your changes
4. Update relevant documentation
5. Make focused pull requests

## Development Tools Summary

| Component | Language | Build Tool | Output Location |
|-----------|----------|------------|----------------|
| Protocol Definitions | Protobuf | `make protocol` | Generated code in respective dirs |
| reva-server | Python | `python -m build` | dist/*.whl, dist/*.tar.gz |
| reva-chat | Python | `python -m build` | dist/*.whl, dist/*.tar.gz |
| Ghidra Extension | Java | `gradle buildExtension` | dist/*.zip |

Sources: [.github/workflows/publish-to-pypi.yml](), [.github/workflows/publish-ghidra.yml](), [ghidra-assistant/gext-build]()

---

