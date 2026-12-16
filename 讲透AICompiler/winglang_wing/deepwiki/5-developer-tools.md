<!-- source: DeepWiki mcp.deepwiki.com · repo winglang/wing · page 5 Developer Tools · fetched 2026-11-17 -->

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [tools/hangar/__snapshots__/test_corpus/sdk_tests/queue/push.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/sdk_tests/queue/push.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/baz.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/baz.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md)
- [tools/hangar/src/generate_tests.ts](tools/hangar/src/generate_tests.ts)
- [tools/hangar/src/generated_test_targets.ts](tools/hangar/src/generated_test_targets.ts)
- [tools/hangar/src/invalid.test.ts](tools/hangar/src/invalid.test.ts)
- [tools/hangar/src/meta_comment.ts](tools/hangar/src/meta_comment.ts)
- [tools/hangar/src/utils.ts](tools/hangar/src/utils.ts)

</details>



This document provides an overview of the tools available for developing Wing applications, including the command-line interface, editor integrations, and local testing environments. For information about contributing to the Wing project itself, see [Development and Contributing](#6).

## Overview

Wing provides a suite of developer tools designed to streamline the creation, testing, and deployment of cloud applications. These tools work together to provide a seamless development experience from writing code to deploying applications across multiple cloud platforms.

```mermaid
flowchart TB
    subgraph "Developer Tools Ecosystem"
        WingCLI["Wing CLI"]
        VSCode["VS Code Extension"]
        WingConsole["Wing Console"]
    end
    
    subgraph "Core Systems"
        Compiler["Wing Compiler (wingc)"]
        Simulator["Simulator"]
        Platforms["Cloud Platforms<br>(AWS, Azure, GCP)"]
    end
    
    subgraph "Development Workflow"
        Edit["Edit .w Files"]
        Compile["Compile"]
        Test["Test"]
        Deploy["Deploy"]
        Visualize["Visualize & Debug"]
    end
    
    Edit --> VSCode
    VSCode --> WingCLI
    WingCLI --> Compiler
    Compiler --> Simulator
    Compiler --> Platforms
    WingCLI --> Test
    Test --> Simulator
    WingCLI --> Deploy
    Deploy --> Platforms
    Simulator --> WingConsole
    WingConsole --> Visualize
```

Sources: [.vscode/launch.json:8-67]()

## Wing CLI

The Wing Command Line Interface (CLI) is the primary tool for compiling, testing, and deploying Wing applications. It provides a consistent interface for working with Wing code across different platforms and environments.

### Key Commands

| Command | Description |
|---------|-------------|
| `wing compile` | Compiles a Wing application to the specified target |
| `wing test` | Runs tests for a Wing application |
| `wing --no-update-check` | Skips checking for updates to Wing |
| `wing --no-analytics` | Disables sending analytics data |

### Target Platforms

The CLI supports compiling to different target platforms using the `-t` option:

```mermaid
flowchart LR
    WingCLI["wing compile -t"] --> TfAWS["tf-aws<br>AWS Terraform"]
    WingCLI --> TfAzure["tf-azure<br>Azure Terraform"]
    WingCLI --> TfGCP["tf-gcp<br>GCP Terraform"]
    WingCLI --> Sim["sim<br>Local Simulator"]
```

Sources: [.vscode/launch.json:8-37](), [tools/hangar/src/utils.ts:7-53]()

### Usage Example

To compile a Wing file to AWS Terraform:

```
wing compile -t tf-aws my-app.w
```

To run tests in the simulator:

```
wing test my-app.test.w
```

Sources: [tools/hangar/src/utils.ts:16-53](), [tools/hangar/src/generated_test_targets.ts:12-132]()

## VS Code Extension

The Wing VS Code extension provides integrated development support for Wing applications within Visual Studio Code, including syntax highlighting, code completion, and debugging capabilities.

### Features

- Syntax highlighting for Wing files (`.w`)
- Code completion and IntelliSense
- Integration with Wing CLI commands
- Launch configurations for easy debugging

### Launch Configurations

The VS Code extension adds several launch configurations to streamline common development tasks:

```mermaid
flowchart TB
    subgraph "VS Code Extension"
        LaunchConfigs["Launch Configurations"]
    end
    
    LaunchConfigs --> Compile["wing compile tf-aws"]
    LaunchConfigs --> CompileAzure["wing compile tf-azure"]
    LaunchConfigs --> CompileSim["wing compile sim"]
    LaunchConfigs --> Test["wing test sim"]
    LaunchConfigs --> TestAWS["wing test tf-aws"]
    LaunchConfigs --> DebugExt["Debug Extension"]
    LaunchConfigs --> DebugComp["Debug Wing Compiler"]
```

Sources: [.vscode/launch.json:8-67]()

## Wing Console

The Wing Console is a local visualization tool that provides a graphical interface for interacting with and debugging Wing applications running in the simulator.

### Key Features

- Visualization of cloud resources created by Wing applications
- Real-time monitoring of application state
- Interactive testing of cloud functions and event handlers
- Inspection of resource properties and relationships

## Testing Framework

Wing includes a robust testing framework for validating applications across different platforms and configurations.

### Hangar Testing Utility

The Hangar testing utility is a powerful tool for creating and managing Wing application tests. It provides functionality for:

- Running Wing commands in test environments
- Capturing and comparing snapshots of outputs
- Normalizing platform-specific differences
- Supporting different test scenarios

```mermaid
flowchart LR
    subgraph "Hangar Testing Flow"
        TestFile["Wing Test File (.test.w)"]
        RunWingCommand["runWingCommand()"]
        CaptureOutput["Captured Output"]
        Snapshot["Snapshot Comparison"]
        Report["Test Report"]
    end
    
    TestFile --> RunWingCommand
    RunWingCommand --> CaptureOutput
    CaptureOutput --> Snapshot
    Snapshot --> Report
```

Sources: [tools/hangar/src/utils.ts:16-53](), [tools/hangar/src/generated_test_targets.ts:12-132](), [tools/hangar/src/invalid.test.ts:12-71]()

### Test Case Configuration

Tests can be configured with metadata comments to control their execution:

```mermaid
flowchart TD
    subgraph "Test Configuration"
        MetaComment["Meta Comment"]
        TestCases["Test Cases"]
        SkipConfig["Skip Configuration"]
        EnvVars["Environment Variables"]
    end
    
    MetaComment --> TestCases
    MetaComment --> SkipConfig
    MetaComment --> EnvVars
    
    TestCases --> RunTest["Run Test"]
    SkipConfig --> SkipDecision["Skip Decision"]
    EnvVars --> TestEnvironment["Test Environment"]
    
    SkipDecision -->|Yes| Skip["Skip Test"]
    SkipDecision -->|No| RunTest
    TestEnvironment --> RunTest
```

Sources: [tools/hangar/src/meta_comment.ts:1-73](), [tools/hangar/src/generate_tests.ts:18-118]()

## Debug Support

Wing tools provide comprehensive debugging support for identifying and resolving issues in Wing applications.

### Compiler Debugging

For developers contributing to the Wing compiler itself, there's support for debugging the compiler using LLDB:

| Debugger | Target | Configuration |
|----------|--------|---------------|
| LLDB | Wing Compiler | Debug configuration for Rust code |
| Node | VS Code Extension | Debug configuration for TypeScript code |

Sources: [.vscode/launch.json:49-67]()

### Output Normalization

When testing Wing applications, output is normalized to ensure consistent comparison across different environments:

- Removing absolute paths
- Normalizing line endings
- Removing timestamps and IP addresses
- Standardizing state file references

This ensures that tests remain reliable regardless of the environment they're run in.

Sources: [tools/hangar/src/utils.ts:55-84]()

## Snapshot Testing

The Wing testing framework includes support for snapshot testing, which captures the output of Wing commands and compares them against expected results.

### Example Snapshot

A typical snapshot includes:
- Compiled JavaScript code for inflight and preflight functions
- Generated Terraform configuration files
- Test execution logs

These snapshots allow developers to detect unintended changes in compiler output or application behavior.

Sources: [tools/hangar/src/utils.ts:119-156](), [tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md:1-166]()

---

