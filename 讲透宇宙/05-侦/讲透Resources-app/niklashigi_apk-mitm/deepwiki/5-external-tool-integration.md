<!-- source: DeepWiki mcp.deepwiki.com · repo niklashigi/apk-mitm · page 5 External Tool Integration · fetched 2026-11-16 -->

# External Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/apktool.ts](src/tools/apktool.ts)
- [src/tools/uber-apk-signer.ts](src/tools/uber-apk-signer.ts)
- [src/utils/execute-jar.ts](src/utils/execute-jar.ts)

</details>



This document details how APK-MITM integrates with external command-line tools to perform APK patching operations. It explains the tool architecture, integration patterns, and execution mechanisms. For specific details on individual tools, see [Apktool Integration](#5.1), [UberApkSigner Integration](#5.2), and [Tool Management](#5.3).

## Tool Architecture

APK-MITM uses a consistent approach to integrate external tools, primarily Java-based command-line utilities that are executed as JAR files. The system employs an object-oriented architecture with a common base class for all tool integrations.

```mermaid
classDiagram
    class Tool {
        <<abstract>>
        +String name
        +Object version
        #String jarPath
    }
    
    class Apktool {
        +decode(inputPath, outputPath)
        +encode(inputPath, outputPath, useAapt2)
        -run(args, logName)
        -String path
        +name = "apktool"
        +version
    }
    
    class UberApkSigner {
        +sign(inputPaths, options)
        +name = "uber-apk-signer"
        +version
    }
    
    Tool <|-- Apktool
    Tool <|-- UberApkSigner
```

The architecture follows a simple inheritance pattern where each external tool is represented by a specialized class that extends the abstract `Tool` base class. This design provides a consistent interface for tool execution and version management.

Sources: [src/tools/apktool.ts:13-70](), [src/tools/uber-apk-signer.ts:5-34]()

## Tool Integration Pattern

APK-MITM follows a consistent pattern for integrating external tools:

1. **Tool Class Definition**: Each tool has a dedicated class that extends the `Tool` base class
2. **Version and Source Management**: Each tool specifies its version and download URL
3. **Functionality Wrapping**: Tool classes provide methods that wrap external tool functionality
4. **Process Observation**: Tool execution is observed to capture output and status

```mermaid
sequenceDiagram
    participant "APK Patching Process" as Process
    participant "Tool Class (e.g., Apktool)" as ToolClass
    participant "execute-jar Utility" as ExecuteJar
    participant "observe-process Utility" as ObserveProcess
    participant "External JAR" as JAR

    Process->>ToolClass: Call method (e.g., decode)
    ToolClass->>ToolClass: Prepare arguments
    ToolClass->>ExecuteJar: executeJar(path, args)
    ExecuteJar->>ExecuteJar: Create execa process
    ExecuteJar->>JAR: Execute via Java
    ToolClass->>ObserveProcess: Observe process execution
    ObserveProcess-->>Process: Return observable for progress
    JAR-->>ObserveProcess: Stream output
    ObserveProcess-->>Process: Forward processed output
```

This pattern ensures consistent execution and monitoring of external tools while providing a clean API for the rest of the application to use.

Sources: [src/tools/apktool.ts:18-51](), [src/tools/uber-apk-signer.ts:6-21](), [src/utils/execute-jar.ts:3-8]()

## Integrated Tools

### Apktool

Apktool is used for:
- Decoding APK files into a directory structure with extracted resources and decompiled code
- Encoding (rebuilding) the modified directory structure back into an APK file

The `Apktool` class provides two main methods:
- `decode(inputPath, outputPath)` - Decodes an APK file
- `encode(inputPath, outputPath, useAapt2)` - Encodes (builds) an APK from a directory

```mermaid
graph TD
    subgraph "Apktool Integration"
        A["Apktool.decode()"] -->|"Executes"| B["apktool.jar decode command"]
        C["Apktool.encode()"] -->|"Executes"| D["apktool.jar build command"]
        B -->|"Creates"| E["Decoded Directory Structure"]
        E -->|"Contains"| F["Smali Code Files"]
        E -->|"Contains"| G["Resources"]
        E -->|"Contains"| H["AndroidManifest.xml"]
        E -->|"Input for"| C
        D -->|"Produces"| I["Built APK File"]
    end
```

The `Apktool` class handles framework path management and provides options for using AAPT2 during encoding.

Sources: [src/tools/apktool.ts:13-70]()

### UberApkSigner

UberApkSigner is used for signing APK files after they have been modified and rebuilt. The `UberApkSigner` class provides:

- `sign(inputPaths, options)` - Signs one or more APK files with optional zipalign

```mermaid
graph TD
    subgraph "UberApkSigner Integration"
        A["UberApkSigner.sign()"] -->|"Executes"| B["uber-apk-signer.jar"]
        B -->|"Signs"| C["APK Files"]
        B -->|"Optional"| D["Runs zipalign"]
        C -->|"Produces"| E["Signed APK Files"]
    end
```

The signing process automatically allows re-signing of already signed APKs and overwrites the input files with signed versions.

Sources: [src/tools/uber-apk-signer.ts:5-34]()

## Tool Execution Mechanism

APK-MITM executes external JAR files using a common utility function that leverages Node.js's `execa` package for process spawning. The execution flow is as follows:

```mermaid
flowchart LR
    subgraph "Tool Execution Flow"
        A["Tool Method Call"] --> B["Prepare Arguments"]
        B --> C["executeJar() Utility"]
        C -->|"Spawns"| D["execa('java', ['-jar', path, ...args])"]
        D -->|"Executes"| E["Java Process"]
        E -->|"Runs"| F["External Tool JAR"]
        E -->|"Output"| G["observeProcess() Utility"]
        G -->|"Returns"| H["Observable Output Stream"]
    end
```

The `executeJar()` utility function provides a simple and consistent way to execute Java JAR files with arguments:

Table: executeJar Function

| Parameter | Description |
|-----------|-------------|
| path      | Path to the JAR file to execute |
| args      | Array of command-line arguments to pass to the JAR |

The function returns an `execa` process object that can be passed to the `observeProcess` utility for monitoring.

Sources: [src/utils/execute-jar.ts:3-8]()

## Tool Version Management

Each tool class includes version information and download URLs:

```mermaid
classDiagram
    class "ToolVersionInfo" {
        +String name
        +String? downloadUrl
    }
    
    class "Apktool" {
        +version: ToolVersionInfo
    }
    
    class "UberApkSigner" {
        +version: ToolVersionInfo
    }
    
    "ToolVersionInfo" <-- "Apktool" : returns
    "ToolVersionInfo" <-- "UberApkSigner" : returns
```

For example, Apktool uses version 2.9.3 and UberApkSigner uses version 1.3.0, both with GitHub-based download URLs. The version information is used for tool management, including downloading and caching tools when needed.

Sources: [src/tools/apktool.ts:58-69](), [src/tools/uber-apk-signer.ts:23-33]()

## Integration with APK Patching Process

The external tools are integral to the patching process, as illustrated below:

```mermaid
graph TD
    Start["APK Patching Process"] --> DecodeAPK["Apktool.decode()"]
    DecodeAPK --> APKDir["Decoded APK Directory"]
    APKDir --> PatchOperations["Apply Patches"]
    PatchOperations --> |"Modified Files"| EncodeAPK["Apktool.encode()"]
    EncodeAPK --> UnsignedAPK["Unsigned APK File"]
    UnsignedAPK --> SignAPK["UberApkSigner.sign()"]
    SignAPK --> SignedAPK["Signed APK File"]
    SignedAPK --> Output["Final Output"]
```

This workflow shows how the external tools are used at critical points in the APK patching process, providing the core functionality for manipulating and finalizing APK files.

Sources: [src/tools/apktool.ts:18-45](), [src/tools/uber-apk-signer.ts:6-21]()

## Custom Tool Path Support

The tool integration architecture supports using custom tool paths, allowing users to provide their own versions of the external tools if needed:

Table: Tool Path Options

| Tool | Custom Path Support | Default Behavior |
|------|---------------------|------------------|
| Apktool | Yes, via `options.customPath` | Uses downloaded version from `jarPath` |
| UberApkSigner | No | Always uses downloaded version from `jarPath` |

This flexibility allows advanced users to use specific tool versions if required for compatibility or other reasons.

Sources: [src/tools/apktool.ts:53-55](), [src/tools/apktool.ts:58-69]()

---

