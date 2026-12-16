<!-- source: DeepWiki mcp.deepwiki.com · repo de4dot/de4dot · page 3 Deobfuscation Framework · fetched 2026-11-16 -->

# Deobfuscation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/AssemblyModule.cs](de4dot.code/AssemblyModule.cs)
- [de4dot.code/IObfuscatedFile.cs](de4dot.code/IObfuscatedFile.cs)
- [de4dot.code/ObfuscatedFile.cs](de4dot.code/ObfuscatedFile.cs)
- [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs](de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs)
- [de4dot.code/deobfuscators/CodeVeil/InvalidMethodsFinder.cs](de4dot.code/deobfuscators/CodeVeil/InvalidMethodsFinder.cs)
- [de4dot.code/deobfuscators/CodeVeil/MainType.cs](de4dot.code/deobfuscators/CodeVeil/MainType.cs)
- [de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs](de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs)
- [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs](de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs)
- [de4dot.code/deobfuscators/CodeVeil/TamperDetection.cs](de4dot.code/deobfuscators/CodeVeil/TamperDetection.cs)
- [de4dot.code/deobfuscators/DeobUtils.cs](de4dot.code/deobfuscators/DeobUtils.cs)
- [de4dot.code/deobfuscators/DeobfuscatorBase.cs](de4dot.code/deobfuscators/DeobfuscatorBase.cs)
- [de4dot.code/deobfuscators/IDeobfuscator.cs](de4dot.code/deobfuscators/IDeobfuscator.cs)
- [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs](de4dot.code/deobfuscators/Unknown/Deobfuscator.cs)

</details>



The Deobfuscation Framework is the core architectural component of de4dot that enables the detection and removal of obfuscation from .NET assemblies. It provides an extensible system where specific deobfuscators for different obfuscation tools (e.g., Confuser, .NET Reactor, CodeVeil) can be plugged in, while maintaining a consistent interface and process flow.

For information about the overall architecture of de4dot, see [Core Architecture](#2).

## Framework Design

The framework follows a plugin-based architecture where each deobfuscator implements a common interface. This design allows de4dot to:

1. Detect which obfuscator was used on an assembly
2. Apply the appropriate deobfuscation techniques
3. Handle multiple layers of obfuscation
4. Process assemblies in a consistent way regardless of the obfuscator used

### Core Components Diagram

```mermaid
classDiagram
    class IDeobfuscator {
        <<interface>>
        +string Type
        +string Name
        +Initialize(ModuleDefMD)
        +Detect() int
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
        +GetStringDecrypterMethods()
    }
    
    class DeobfuscatorBase {
        #ModuleDefMD module
        #StaticStringInliner staticStringInliner
        #List~RemoveInfo~ typesToRemove
        #List~RemoveInfo~ methodsToRemove
        #List~RemoveInfo~ fieldsToRemove
        +Detect() int
        #abstract ScanForObfuscator()
        #abstract DetectInternal() int
        +DeobfuscateBegin()
        +DeobfuscateStrings(Blocks)
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }
    
    class ObfuscatedFile {
        -ModuleDefMD module
        -IDeobfuscator deob
        -AssemblyModule assemblyModule
        +Load(IList~IDeobfuscator~)
        +Deobfuscate()
        +Save()
    }
    
    class SpecificDeobfuscator {
        -StringDecrypter stringDecrypter
        -MethodsDecrypter methodsDecrypter
        -ProxyCallFixer proxyCallFixer
        +override ScanForObfuscator()
        +override DetectInternal() int
        +override DeobfuscateBegin()
        +override DeobfuscateMethodEnd(Blocks)
        +override DeobfuscateEnd()
    }
    
    IDeobfuscator <|.. DeobfuscatorBase
    ObfuscatedFile o-- IDeobfuscator
    DeobfuscatorBase <|-- SpecificDeobfuscator
```

Sources: [de4dot.code/deobfuscators/IDeobfuscator.cs:56-108](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-752](), [de4dot.code/ObfuscatedFile.cs:36-787]()

## IDeobfuscator Interface

The `IDeobfuscator` interface is the cornerstone of the framework, defining the contract that all deobfuscators must implement:

```csharp
public interface IDeobfuscator : INameChecker, IDisposable {
    string Type { get; }
    string TypeLong { get; }
    string Name { get; }
    IDeobfuscatorOptions TheOptions { get; }
    IOperations Operations { get; set; }
    StringFeatures StringFeatures { get; }
    RenamingOptions RenamingOptions { get; }
    DecrypterType DefaultDecrypterType { get; }
    
    void Initialize(ModuleDefMD module);
    int Detect();
    bool GetDecryptedModule(int count, ref byte[] newFileData, ref DumpedMethods dumpedMethods);
    IDeobfuscator ModuleReloaded(ModuleDefMD module);
    void DeobfuscateBegin();
    void DeobfuscateMethodBegin(Blocks blocks);
    bool DeobfuscateOther(Blocks blocks);
    void DeobfuscateStrings(Blocks blocks);
    void DeobfuscateMethodEnd(Blocks blocks);
    void DeobfuscateEnd();
    IEnumerable<int> GetStringDecrypterMethods();
}
```

The interface provides methods for each stage of the deobfuscation process, from detection to method-level processing to final cleanup.

Sources: [de4dot.code/deobfuscators/IDeobfuscator.cs:56-108]()

## DeobfuscatorBase Class

`DeobfuscatorBase` is an abstract class that implements most of the `IDeobfuscator` interface, providing common functionality that specific deobfuscators can inherit:

```mermaid
classDiagram
    class DeobfuscatorBase {
        #ModuleDefMD module
        #StaticStringInliner staticStringInliner
        -List~RemoveInfo~ typesToRemove
        -List~RemoveInfo~ methodsToRemove
        -List~RemoveInfo~ fieldsToRemove
        -MethodCallRemover methodCallRemover
        +virtual int Detect()
        #abstract void ScanForObfuscator()
        #abstract int DetectInternal()
        +virtual void DeobfuscateBegin()
        +virtual void DeobfuscateMethodBegin(Blocks)
        +virtual void DeobfuscateMethodEnd(Blocks)
        +virtual void DeobfuscateStrings(Blocks)
        +virtual void DeobfuscateEnd()
        #void AddTypeToBeRemoved(TypeDef, string)
        #void AddMethodToBeRemoved(MethodDef, string)
        #void AddFieldToBeRemoved(FieldDef, string)
        -void DeleteTypes()
        -void DeleteMethods()
        -void DeleteFields()
    }
```

Key features of the `DeobfuscatorBase` class:

- Maintains lists of types, methods, and fields to be removed
- Provides methods to manage these lists (`AddTypeToBeRemoved`, etc.)
- Implements common deobfuscation operations like string decryption
- Handles removal of obfuscation artifacts during `DeobfuscateEnd()`
- Defines abstract methods that specific deobfuscators must implement

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-752]()

## Deobfuscation Process Flow

```mermaid
flowchart TD
    Start["Start"] --> Load["ObfuscatedFile.Load()"]
    Load --> DetectObf["Detect Obfuscator"]
    DetectObf --> Initialize["Initialize Deobfuscator"]
    Initialize --> DeobBegin["DeobfuscateBegin()"]
    
    DeobBegin --> CheckMod{"GetDecryptedModule()?"}
    CheckMod -->|"Yes"| ReloadMod["Reload Module"]
    ReloadMod --> CheckMod
    
    CheckMod -->|"No"| DeobMethods["Deobfuscate Methods"]
    
    subgraph "Method Deobfuscation"
    DeobMethods --> MethodBegin["DeobfuscateMethodBegin()"]
    MethodBegin --> ControlFlow["Control Flow Deobfuscation"]
    ControlFlow --> DeobOther["DeobfuscateOther()"]
    DeobOther --> DeobStrings["DeobfuscateStrings()"]
    DeobStrings --> MethodEnd["DeobfuscateMethodEnd()"]
    MethodEnd --> NextMethod{"More Methods?"}
    NextMethod -->|"Yes"| MethodBegin
    NextMethod -->|"No"| End
    end
    
    End["End"] --> DeobEnd["DeobfuscateEnd()"]
    DeobEnd --> Save["Save Deobfuscated Assembly"]
```

Sources: [de4dot.code/ObfuscatedFile.cs:110-144](), [de4dot.code/ObfuscatedFile.cs:358-405](), [de4dot.code/ObfuscatedFile.cs:527-633]()

## Obfuscator Detection

The framework includes a robust mechanism for detecting which obfuscator was used on an assembly:

```mermaid
flowchart LR
    subgraph "Obfuscator Detection"
        direction TB
        Load["Load Module"] --> ForEach["For Each Deobfuscator"]
        ForEach --> Init["Initialize with Module"]
        Init --> CallDetect["Call Detect()"]
        CallDetect --> ScanForObf["ScanForObfuscator()"]
        ScanForObf --> DetectInt["DetectInternal()"]
        DetectInt --> Score["Get Confidence Score"]
        Score --> Best{"Score > Current Best?"}
        Best -->|"Yes"| UpdateBest["Update Best Deobfuscator"]
        Best -->|"No"| Continue["Continue"]
        UpdateBest --> Continue
        Continue --> More{"More Deobfuscators?"}
        More -->|"Yes"| ForEach
        More -->|"No"| UseBest["Use Best Deobfuscator"]
    end
```

Each deobfuscator's `Detect()` method:

1. Calls `ScanForObfuscator()` to look for obfuscator-specific patterns
2. Returns a confidence score from `DetectInternal()`
3. Higher scores indicate higher confidence in detection

The `ObfuscatedFile` class selects the deobfuscator with the highest confidence score.

Sources: [de4dot.code/ObfuscatedFile.cs:226-291](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:125-131]()

## String Decryption

String decryption is a critical part of deobfuscation. The framework supports multiple approaches:

```mermaid
flowchart TD
    StringDecryption["String Decryption"] --> SD{"Decryption Type"}
    
    SD -->|"None"| NoDecrypt["No Decryption (Skip)"]
    
    SD -->|"Static"| Static["Static Decryption"]
    Static --> StaticInliner["StaticStringInliner"]
    StaticInliner --> SSI["staticStringInliner.Decrypt(blocks)"]
    
    SD -->|"Dynamic"| Dynamic["Dynamic Decryption"]
    Dynamic --> DynamicInliner["DynamicStringInliner"]
    DynamicInliner --> DSI["dynamicStringInliner.Decrypt(blocks)"]
    
    subgraph "DeobfuscatorBase"
        SSI
    end
    
    subgraph "ObfuscatedFile"
        DSI
    end
```

Static decryption occurs during the deobfuscation process and replaces encrypted strings with their decrypted values. Dynamic decryption executes the decrypter methods at runtime to handle more complex cases.

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:141](), [de4dot.code/ObfuscatedFile.cs:637-653]()

## Implementing a Custom Deobfuscator

To add support for a new obfuscator, you create a class that inherits from `DeobfuscatorBase`. Here's a simplified example based on the CodeVeil deobfuscator:

```mermaid
classDiagram
    class DeobfuscatorBase {
        <<abstract>>
        #abstract void ScanForObfuscator()
        #abstract int DetectInternal()
    }
    
    class CodeVeilDeobfuscator {
        -StringDecrypter stringDecrypter
        -MethodsDecrypter methodsDecrypter
        -ProxyCallFixer proxyCallFixer
        +override void ScanForObfuscator()
        +override int DetectInternal()
        +override void DeobfuscateBegin()
        +override void DeobfuscateMethodEnd(Blocks)
        +override void DeobfuscateEnd()
    }
    
    DeobfuscatorBase <|-- CodeVeilDeobfuscator
```

Implementation steps:

1. Create specialized components for string decryption, method decryption, etc.
2. Implement `ScanForObfuscator()` to detect obfuscator-specific patterns
3. Implement `DetectInternal()` to return a confidence score
4. Override methods like `DeobfuscateBegin()` to initialize components
5. Override methods like `DeobfuscateMethodEnd()` to process methods
6. Override `DeobfuscateEnd()` to clean up obfuscator artifacts

Sources: [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:46-267]()

## Module Decryption and Reloading

Some obfuscators encrypt the entire module or parts of it. The framework handles this through the `GetDecryptedModule()` method:

```mermaid
sequenceDiagram
    participant OF as ObfuscatedFile
    participant Deob as IDeobfuscator
    participant MD as MethodsDecrypter
    participant AM as AssemblyModule
    
    OF->>Deob: GetDecryptedModule(count, ref data, ref methods)
    Deob->>MD: Decrypt(fileData, ref dumpedMethods)
    MD-->>Deob: Return true with decrypted data
    Deob-->>OF: Return true with decrypted data
    
    OF->>AM: Reload(newData, dumpedMethodsRestorer)
    AM-->>OF: Return new ModuleDefMD
    
    OF->>Deob: ModuleReloaded(newModule)
    Deob-->>OF: Return new IDeobfuscator instance
```

This process allows multi-stage deobfuscation, where encrypted modules are decrypted and reloaded before continued processing.

Sources: [de4dot.code/ObfuscatedFile.cs:362-385](), [de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs:107-127](), [de4dot.code/AssemblyModule.cs:75-86]()

## Resource Management

The framework provides mechanisms for handling encrypted resources:

```mermaid
flowchart TD
    DeobBegin["DeobfuscateBegin()"] --> FindRes["Find Encrypted Resources"]
    FindRes --> DecryptRes["Decrypt Resources"]
    DecryptRes --> AddRes["Add Resources to Module"]
    AddRes --> MarkRemove["Mark Encrypted Resources for Removal"]
    DeobEnd["DeobfuscateEnd()"] --> RemoveRes["Remove Marked Resources"]
```

Deobfuscators can identify, decrypt, and replace encrypted resources during the deobfuscation process.

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:32-45](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:534-547]()

## Summary

The Deobfuscation Framework provides a flexible and extensible architecture for implementing deobfuscators while maintaining a consistent deobfuscation process. Key features include:

1. A standardized interface for all deobfuscators
2. A base implementation with common functionality
3. Support for obfuscator detection and selection
4. A structured process for module, method, and string deobfuscation
5. Management of obfuscation artifacts for removal
6. Support for module decryption and reloading

By leveraging this framework, de4dot can handle a wide variety of obfuscation techniques through a pluggable system of specialized deobfuscators.

Sources: [de4dot.code/deobfuscators/IDeobfuscator.cs:56-108](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-752](), [de4dot.code/ObfuscatedFile.cs:36-787]()

---

