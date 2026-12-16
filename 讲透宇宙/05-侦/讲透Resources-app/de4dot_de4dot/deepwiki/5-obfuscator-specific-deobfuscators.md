<!-- source: DeepWiki mcp.deepwiki.com · repo de4dot/de4dot · page 5 Obfuscator-Specific Deobfuscators · fetched 2026-11-16 -->

# Obfuscator-Specific Deobfuscators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/Option.cs](de4dot.code/Option.cs)
- [de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs](de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs)
- [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs](de4dot.code/deobfuscators/Confuser/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs](de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs)
- [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs](de4dot.code/deobfuscators/Confuser/StringDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/Unpacker.cs](de4dot.code/deobfuscators/Confuser/Unpacker.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/AssemblyResolver.cs](de4dot.code/deobfuscators/Eazfuscator_NET/AssemblyResolver.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/CodeCompilerMethodCallRestorer.cs](de4dot.code/deobfuscators/Eazfuscator_NET/CodeCompilerMethodCallRestorer.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/DecrypterType.cs](de4dot.code/deobfuscators/Eazfuscator_NET/DecrypterType.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs](de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/DynamicDynocodeIterator.cs](de4dot.code/deobfuscators/Eazfuscator_NET/DynamicDynocodeIterator.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/DynocodeService.cs](de4dot.code/deobfuscators/Eazfuscator_NET/DynocodeService.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/EfUtils.cs](de4dot.code/deobfuscators/Eazfuscator_NET/EfUtils.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/ResourceResolver.cs](de4dot.code/deobfuscators/Eazfuscator_NET/ResourceResolver.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs](de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs)

</details>



This page documents the obfuscator-specific deobfuscators implemented in de4dot, focusing on how they detect and handle various .NET obfuscation tools. While the [Deobfuscation Framework](#3) provides the general infrastructure for deobfuscation, this section explains the specialized modules designed to counter specific commercial and open-source obfuscation tools.

## Overview

The obfuscator-specific deobfuscators are responsible for:

1. Detecting if an assembly was obfuscated with a specific tool
2. Implementing specialized techniques for that obfuscator
3. Handling string decryption, method decryption, resource decryption
4. Fixing proxy calls, control flow, and other obfuscation-specific transformations
5. Cleaning up obfuscator artifacts from the assembly

Each deobfuscator implements a detection mechanism to identify its corresponding obfuscator and has specialized knowledge of how to counter the specific protection techniques employed by that tool.

```mermaid
classDiagram
    class IDeobfuscator {
        <<interface>>
        +string Name
        +string Type
        +Detect() int
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
        +GetDecryptedModule(int, byte[]&, DumpedMethods&) bool
        +GetStringDecrypterMethods() IEnumerable~int~
    }

    class DeobfuscatorBase {
        #ModuleDefMD module
        #ISimpleDeobfuscator simpleDeobfuscator
        #StaticStringInliner staticStringInliner
        #OptionsBase options
        +Detect() int
        #ScanForObfuscator()
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }

    class DeobfuscatorInfoBase {
        #BoolOption validNameRegex
        +CreateDeobfuscator() IDeobfuscator
        +GetOptions() IEnumerable~Option~
    }

    IDeobfuscator <|.. DeobfuscatorBase
    DeobfuscatorBase <|-- ConfuserDeobfuscator
    DeobfuscatorBase <|-- EazfuscatorDeobfuscator
    DeobfuscatorBase <|-- DotNetReactorDeobfuscator
    DeobfuscatorBase <|-- CryptoObfuscatorDeobfuscator
    DeobfuscatorBase <|-- SmartAssemblyDeobfuscator
    DeobfuscatorBase <|-- OtherDeobfuscators

    DeobfuscatorInfoBase <|-- ConfuserInfo
    DeobfuscatorInfoBase <|-- EazfuscatorInfo
    DeobfuscatorInfoBase <|-- DotNetReactorInfo
    DeobfuscatorInfoBase <|-- CryptoObfuscatorInfo
    DeobfuscatorInfoBase <|-- SmartAssemblyInfo
    DeobfuscatorInfoBase <|-- OtherDeobfuscatorInfo

    ConfuserInfo --> ConfuserDeobfuscator: creates
    EazfuscatorInfo --> EazfuscatorDeobfuscator: creates
    DotNetReactorInfo --> DotNetReactorDeobfuscator: creates
    CryptoObfuscatorInfo --> CryptoObfuscatorDeobfuscator: creates
    SmartAssemblyInfo --> SmartAssemblyDeobfuscator: creates
    OtherDeobfuscatorInfo --> OtherDeobfuscators: creates
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:61-594](), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:45-212]()

## Common Architecture

All obfuscator-specific deobfuscators follow a common pattern:

1. A `DeobfuscatorInfo` class provides metadata and creates instances
2. A `Deobfuscator` class implements the actual deobfuscation logic
3. Specialized helper classes handle specific aspects (string decryption, method decryption, etc.)

### Detection Process

Each deobfuscator implements a detection mechanism by overriding the `ScanForObfuscator()` method from the base class. The detection process typically looks for:

- Obfuscator-specific attributes
- Known patterns in code
- Special types, methods, or resources
- Encryption and decryption routines

The detection strength is measured on a scale, with higher values indicating a more confident match.

```mermaid
sequenceDiagram
    participant Core as "Core Engine"
    participant Info as "DeobfuscatorInfo"
    participant Deob as "Deobfuscator"
    participant Detector as "Obfuscator Detection"
    participant SubComponents as "Specialized Components"

    Core->>Info: Create deobfuscator
    Info->>Deob: new Deobfuscator(options)
    Core->>Deob: Detect()
    Deob->>Detector: ScanForObfuscator()
    Detector->>SubComponents: Find()
    SubComponents-->>Detector: Detected patterns
    Detector-->>Deob: Confidence score
    Deob-->>Core: Detection result
    
    Note over Core,Deob: If detection is positive
    Core->>Deob: DeobfuscateBegin()
    Deob->>SubComponents: Initialize components
    Core->>Deob: DeobfuscateMethodEnd(blocks) [for each method]
    Deob->>SubComponents: Deobfuscate method
    Core->>Deob: DeobfuscateEnd()
    Deob->>Core: Deobfuscated module
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:116-154](), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:63-96]()

## Supported Obfuscators

### Confuser

Confuser is an open-source .NET obfuscator with multiple versions. The de4dot implementation handles a wide range of versions from early releases to more recent ones.

#### Key Components

1. **JitMethodsDecrypter**: Decrypts methods that are encrypted and decrypted at runtime using JIT hooks
   ```csharp
   // Handles method bodies encrypted and decrypted at JIT time
   jitMethodsDecrypter = new JitMethodsDecrypter(module, DeobfuscatedFile);
   ```

2. **MemoryMethodsDecrypter**: Decrypts methods stored in memory
   ```csharp
   // Handles method bodies encrypted and stored in memory
   memoryMethodsDecrypter = new MemoryMethodsDecrypter(module, DeobfuscatedFile);
   ```

3. **StringDecrypter**: Handles encrypted strings
   ```csharp
   // Finds and decrypts strings
   stringDecrypter = new StringDecrypter(module);
   ```

4. **Unpacker**: Unpacks embedded assemblies
   ```csharp
   // Unpacks embedded assemblies
   unpacker = new Unpacker(module, oldOne?.unpacker);
   ```

5. **ProxyCallFixer**: Fixes proxy call obfuscation
   ```csharp
   // Fixes proxy method calls
   proxyCallFixer = new ProxyCallFixer(module, GetFileData());
   ```

6. **Constant Decrypters**: Handle different versions of constant value encryption
   ```csharp
   // Decrypts constants in various Confuser versions
   constantsDecrypterV18 = new ConstantsDecrypterV18(module, GetFileData(), DeobfuscatedFile);
   constantsDecrypterV17 = new ConstantsDecrypterV17(module, GetFileData(), DeobfuscatedFile);
   constantsDecrypterV15 = new ConstantsDecrypterV15(module, GetFileData(), DeobfuscatedFile);
   ```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:136-154](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:346-385]()

#### Version Detection

Confuser's version detection is handled by examining specific patterns and features:

```mermaid
flowchart TD
    Start["Start Detection"] --> CheckAttribute["Check for 'ConfusedByAttribute'"]
    CheckAttribute --> CheckEncryption["Check Encryption Methods"]
    CheckEncryption --> CheckString{"JIT Methods\nDecrypter Found?"}
    CheckString -->|Yes| JitDecrypter["Process as Newer Version\n(JIT-based)"]
    CheckString -->|No| CheckMemory{"Memory Methods\nDecrypter Found?"}
    CheckMemory -->|Yes| MemDecrypter["Process as Older Version\n(Memory-based)"]
    CheckMemory -->|No| CheckOther["Check Other Indicators"]
    
    JitDecrypter --> DetermineExactVersion["Determine Exact Version\nBased on Patterns"]
    MemDecrypter --> DetermineExactVersion
    CheckOther --> DetermineExactVersion
    
    DetermineExactVersion --> End["Return Version String"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:196-234](), [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs:79-116](), [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs:69-96]()

### Eazfuscator.NET

Eazfuscator.NET is a commercial .NET obfuscator. The de4dot implementation can handle multiple versions, from early 1.x releases to more recent 5.x versions.

#### Key Components

1. **StringDecrypter**: Decrypts encrypted strings by analyzing decryption routines
   ```csharp
   // Finds and initializes the string decrypter
   stringDecrypter = new StringDecrypter(module, decrypterType);
   stringDecrypter.Find();
   ```

2. **AssemblyResolver**: Handles embedded and encrypted assemblies
   ```csharp
   // Resolves embedded assemblies
   assemblyResolver = new AssemblyResolver(module, decrypterType);
   assemblyResolver.Find();
   ```

3. **ResourceResolver**: Resolves encrypted resources
   ```csharp
   // Handles encrypted resources
   resourceResolver = new ResourceResolver(module, assemblyResolver);
   resourceResolver.Find();
   ```

4. **VersionDetector**: Identifies specific Eazfuscator.NET versions
   ```csharp
   // Detects specific Eazfuscator version
   var version = new VersionDetector(module, stringDecrypter).Detect();
   ```

5. **DynamicDynocodeIterator**: Handles dynamic code generation techniques
   ```csharp
   // Handles dynamic code generation used in string decryption
   dynocode = new DynamicDynocodeIterator();
   ```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:77-96](), [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:29-196]()

#### Version Detection

Eazfuscator.NET's version detection examines various code patterns to determine the exact version:

```mermaid
flowchart TD
    Start["Start Detection"] --> CheckStringDecrypter["Analyze String Decrypter"]
    CheckStringDecrypter --> CheckFields["Check Type Fields"]
    CheckFields --> CheckLocals["Check Method Locals"]
    CheckLocals --> CheckMethodFlags["Check Method Flags"]
    CheckMethodFlags --> CheckExHandlers["Check Exception Handlers"]
    
    CheckExHandlers --> V11{"Matches v1.1-1.2\nPattern?"}
    V11 -->|Yes| Result11["Return '1.1 - 1.2'"]
    V11 -->|No| V13{"Matches v1.3\nPattern?"}
    
    V13 -->|Yes| Result13["Return '1.3'"]
    V13 -->|No| V14{"Matches v1.4-2.3\nPattern?"}
    
    V14 -->|Yes| Result14["Return '1.4 - 2.3'"]
    V14 -->|No| CheckMoreVersions["Check More Versions..."]
    
    CheckMoreVersions --> ResultVersion["Return Version or null"]
```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs:36-1069]()

### .NET Reactor

.NET Reactor is a commercial obfuscator with varying protection techniques. De4dot includes specialized handling for its unique features.

#### Key Components

1. **NativeCodeMethodBodyReader**: Handles native code obfuscation
2. **StringDecrypter**: Decrypts strings based on .NET Reactor's encryption methods
3. **MethodsDecrypter**: Decrypts encrypted method bodies
4. **ResourceDecrypter**: Handles protected resources

### CryptoObfuscator

CryptoObfuscator employs heavy encryption for strings and methods. The de4dot implementation includes specialized components:

1. **StringDecrypter**: Handles string encryption schemes
2. **MethodsDecrypter**: Decrypts method bodies
3. **ResourceDecrypter**: Handles encrypted resources
4. **AntiDebugger**: Removes anti-debugging code

### Other Supported Obfuscators

De4dot also supports other obfuscators with varying degrees of specialization:

- **CodeVeil**: Handles CodeVeil's protection techniques
- **DeepSea**: Specialized for DeepSea Obfuscator
- **CliSecure**: Handles CliSecure protection
- **SmartAssembly**: Supports multiple versions of SmartAssembly
- **Dotfuscator**: Basic support for Dotfuscator

## Deobfuscation Process

The general deobfuscation process follows these steps:

1. **Detection**: Identify the obfuscator used
2. **Initialization**: Set up obfuscator-specific components
3. **Module Decryption**: For encrypted modules, decrypt the entire module
4. **String Decryption**: Decrypt encrypted strings
5. **Method Decryption**: Decrypt encrypted method bodies
6. **Resource Decryption**: Decrypt encrypted resources
7. **Proxy Call Fixing**: Fix obfuscated method calls
8. **Control Flow Restoration**: Restore obfuscated control flow
9. **Cleanup**: Remove obfuscator-specific artifacts

```mermaid
flowchart TD
    Start["Start Deobfuscation"] --> Detect["Detect Obfuscator"]
    Detect --> Initialize["Initialize Deobfuscator"]
    Initialize --> DecryptModule{"Module Encrypted?"}
    
    DecryptModule -->|Yes| HandleEncryption["Decrypt Module"]
    DecryptModule -->|No| DecryptStrings["Decrypt Strings"]
    HandleEncryption --> ReloadModule["Reload Module"]
    ReloadModule --> DecryptStrings
    
    DecryptStrings --> DecryptMethods["Decrypt Methods"]
    DecryptMethods --> FixProxyCalls["Fix Proxy Calls"]
    FixProxyCalls --> RestoreControlFlow["Restore Control Flow"]
    RestoreControlFlow --> DecryptResources["Decrypt Resources"]
    DecryptResources --> Cleanup["Remove Obfuscator Artifacts"]
    Cleanup --> End["End Deobfuscation"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:346-559](), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:98-153]()

## Common Deobfuscation Techniques

### String Decryption

String decryption is a core feature in all deobfuscators. The approach varies by obfuscator but generally follows these steps:

1. Identify the string decryption method
2. Analyze the decryption algorithm
3. Either statically decrypt strings or hook the decryption method
4. Replace encrypted strings with plaintext versions

Example from Confuser string decrypter:

```csharp
// Find and initialize the string decrypter
stringDecrypter = new StringDecrypter(module);
stringDecrypter.Find(DeobfuscatedFile);
staticStringInliner.Add(stringDecrypter.Method, (method, gim, args) => stringDecrypter.Decrypt(staticStringInliner.Method, (int)args[0]));
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:413-423](), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:100-105]()

### Method Decryption

Method bodies are often encrypted to prevent static analysis. De4dot implements various method decryption techniques:

1. **JIT-time decryption**: Handle methods decrypted at Just-In-Time compilation
2. **Memory-based decryption**: Decrypt methods that are stored encrypted in memory
3. **On-demand decryption**: Decrypt methods only when needed

Example from Confuser:

```csharp
// Decrypt methods using the JIT method decrypter
jitMethodsDecrypter.Initialize();
if (!jitMethodsDecrypter.Decrypt(peImage, fileData, ref dumpedMethods))
    return false;
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:255-268](), [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs:192-275]()

### Resource Decryption

Protected resources are decrypted by:

1. Identifying resource encryption algorithms
2. Locating decryption keys
3. Applying the decryption algorithm
4. Replacing encrypted resources with decrypted ones

Example from Confuser:

```csharp
// Decrypt encrypted resources
var rsrc = resourceDecrypter.MergeResources();
if (rsrc != null) {
    AddResourceToBeRemoved(rsrc, "Encrypted resources");
    // Remove the decryption infrastructure
    AddMethodToBeRemoved(resourceDecrypter.Handler, "Resource decrypter handler");
    AddFieldsToBeRemoved(resourceDecrypter.Fields, "Resource decrypter field");
}
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:493-501](), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:111-114]()

## Integration with the Core Framework

The obfuscator-specific deobfuscators integrate with the core deobfuscation framework through:

1. **Detection**: Each deobfuscator reports its detection confidence
2. **Deobfuscation pipeline**: Hooks into the main deobfuscation process
3. **Method processing**: Processes methods one by one
4. **Post-processing**: Integrates with symbol renaming and type restoration

```mermaid
sequenceDiagram
    participant CLI as "CLI"
    participant Core as "Core Framework"
    participant Detect as "Obfuscator Detection"
    participant SpecDeob as "Specific Deobfuscator"
    participant PostProc as "Post Processing"

    CLI->>Core: Deobfuscate files
    Core->>Detect: Detect obfuscator
    Detect->>SpecDeob: Scan assemblies
    SpecDeob-->>Detect: Detection confidence
    Detect-->>Core: Selected deobfuscator
    
    Core->>SpecDeob: DeobfuscateBegin()
    SpecDeob->>SpecDeob: Initialize components
    
    loop For each method
        Core->>SpecDeob: DeobfuscateMethodEnd(blocks)
        SpecDeob->>SpecDeob: Decrypt strings, fix proxies, etc.
    end
    
    Core->>SpecDeob: DeobfuscateEnd()
    SpecDeob->>SpecDeob: Cleanup
    Core->>PostProc: Rename symbols, restore types
    PostProc-->>Core: Processed assembly
    Core-->>CLI: Deobfuscated files
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:42-61](), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:38-44]()

## Summary

The obfuscator-specific deobfuscators in de4dot provide specialized handling for various .NET obfuscation tools. Each deobfuscator:

1. Implements detection mechanisms to identify its corresponding obfuscator
2. Contains specialized knowledge of obfuscation techniques
3. Provides specific implementations for string decryption, method decryption, and resource decryption
4. Handles proxy call fixing and control flow restoration
5. Removes obfuscator-specific artifacts

The modular design allows for adding support for new obfuscators and updating existing ones to handle new versions and protection techniques. For details on specific obfuscators, see their dedicated pages:

- [Confuser Deobfuscator](#5.1)
- [.NET Reactor Deobfuscator](#5.2)
- [Eazfuscator.NET Deobfuscator](#5.3)
- [CryptoObfuscator Deobfuscator](#5.4)
- [Other Deobfuscators](#5.5)

For information about the general deobfuscation techniques not tied to specific obfuscators, see [Deobfuscation Techniques](#4).

---

