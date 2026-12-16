<!-- source: DeepWiki mcp.deepwiki.com · repo de4dot/de4dot · page 4 Deobfuscation Techniques · fetched 2026-11-16 -->

# Deobfuscation Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs](de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs)
- [de4dot.code/deobfuscators/CodeVeil/InvalidMethodsFinder.cs](de4dot.code/deobfuscators/CodeVeil/InvalidMethodsFinder.cs)
- [de4dot.code/deobfuscators/CodeVeil/MainType.cs](de4dot.code/deobfuscators/CodeVeil/MainType.cs)
- [de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs](de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs)
- [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs](de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs)
- [de4dot.code/deobfuscators/CodeVeil/TamperDetection.cs](de4dot.code/deobfuscators/CodeVeil/TamperDetection.cs)
- [de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs](de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs)
- [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs](de4dot.code/deobfuscators/Confuser/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs](de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs)
- [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs](de4dot.code/deobfuscators/Confuser/StringDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/Unpacker.cs](de4dot.code/deobfuscators/Confuser/Unpacker.cs)
- [de4dot.code/deobfuscators/DeobUtils.cs](de4dot.code/deobfuscators/DeobUtils.cs)

</details>



This page provides an overview of the core techniques used in de4dot to reverse various obfuscation methods applied by .NET obfuscators. It covers the fundamental approaches used to restore obfuscated .NET assemblies to a more readable state. For specific implementations for particular obfuscators, see [Obfuscator-Specific Deobfuscators](#5).

## Key Deobfuscation Techniques

De4dot implements several core deobfuscation techniques that target different aspects of obfuscation:

```mermaid
graph TD
    subgraph "Deobfuscation Techniques"
        StringDecryption["String Decryption"]
        MethodDecryption["Method Decryption"]
        ResourceDecryption["Resource Decryption"]
        ProxyCallFix["Proxy Call Fixing"]
        ControlFlowFix["Control Flow Restoration"]
        ValueInlining["Constant Value Inlining"]
    end

    StringDecryption --> |"Inlines encrypted strings"| ReadableCode
    MethodDecryption --> |"Decrypts method bodies"| ReadableCode
    ResourceDecryption --> |"Recovers embedded resources"| ReadableCode
    ProxyCallFix --> |"Simplifies method calls"| ReadableCode
    ControlFlowFix --> |"Restores logical flow"| ReadableCode
    ValueInlining --> |"Inlines constants"| ReadableCode
    
    ReadableCode["Readable Deobfuscated Code"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:97-108](), [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:62-68]()

## String Decryption

String decryption is one of the most common deobfuscation tasks performed by de4dot. Obfuscators typically replace string literals with calls to a decryption method that receives an index or other parameter and returns the decrypted string at runtime.

```mermaid
flowchart TD
    subgraph "String Decryption Process"
        A["Detect String Decrypter"] --> B["Find Encryption Keys"]
        B --> C["Locate Encrypted Strings Resource"]
        C --> D["Initialize Decrypter"]
        D --> E["Decrypt Strings"]
        E --> F["Inline Strings in Methods"]
    end

    A --> |"Finds decrypt method"| ACode["StringDecrypter.Find()"]
    B --> |"Extracts keys"| BCode["FindKey(), Initialize()"]
    C --> |"Locates resource"| CCode["FindResource()"]
    D --> |"Prepare decrypter"| DCode["staticStringInliner.Add()"]
    E --> |"Decrypt all strings"| ECode["Decrypt() implementation"]
```

Sources: [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs:242-296](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:414-423](), [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs:58-106]()

### Implementation Approaches

De4dot supports two main approaches to string decryption:

1. **Static Decryption**: De4dot analyzes the decryption method, extracts the algorithm and keys, and statically decrypts all strings at deobfuscation time.

2. **Runtime Decryption**: When static analysis is impractical, de4dot can preserve the decryption method but make it more readable and trace its calls.

### Obfuscator-Specific Examples

Different obfuscators use different string encryption techniques:

| Obfuscator | Encryption Method | Decryption Approach |
|------------|------------------|---------------------|
| Confuser | Varies by version; uses key-based decryption with encrypted resources | Identifies version-specific decrypter, extracts keys, and decrypts |
| CodeVeil | XXTEA encryption with embedded keys | Finds decrypter type, extracts key array, decrypts strings |
| .NET Reactor | Various algorithms, often with hard-coded keys | Locates decryption methods and extracts keys |

Sources: [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs:392-424](), [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs:170-228]()

## Method Decryption

Method decryption is a more complex technique used to recover encrypted method bodies. Obfuscators may encrypt the IL code of methods to prevent decompilation and static analysis.

```mermaid
flowchart TD
    subgraph "Method Decryption Process"
        A["Detect Encrypted Methods"] --> B["Identify Decryption Method"]
        B --> C["Extract Encryption Keys"]
        C --> D["Get Encrypted Method Data"]
        D --> E["Decrypt Method Bodies"]
        E --> F["Reconstruct Method Structure"]
        F --> G["Update Method Bodies"]
    end

    A --> |"Detects encrypted methods"| ACode["ScanForObfuscator()"]
    B --> |"Finds decrypter"| BCode["FindDecryptMethod()"]
    C --> |"Extracts keys"| CCode["InitializeKeys()"] 
    D --> |"Gets encrypted data"| DCode["GetDecryptedModule()"]
    E --> |"Decrypts data"| ECode["Decrypt_*() methods"]
    F --> |"Rebuilds structure"| FCode["ReadExceptionHandlers()"]
```

Sources: [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs:112-132](), [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs:55-99](), [de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs:83-106]()

### Method Decryption Approaches

There are two main approaches to method decryption in de4dot:

1. **JIT-time Method Decryption**: Some obfuscators (like Confuser) replace the JIT compilation process to decrypt methods on-the-fly. De4dot identifies and executes this decryption logic.

2. **Memory-based Method Decryption**: Other obfuscators decrypt methods into memory. De4dot simulates this process to recover the original method bodies.

### Implementation Details

Method decryption typically involves:

1. Locating the method that handles decryption
2. Extracting encryption keys (often through static analysis)
3. Applying the decryption algorithm to each encrypted method
4. Reconstructing proper method metadata (local variables, exception handlers, etc.)

Sources: [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs:450-636](), [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs:267-284]()

## Resource Decryption

Resources in .NET assemblies (images, embedded files, serialized data) are often encrypted by obfuscators to prevent extraction.

```mermaid
flowchart TD
    subgraph "Resource Decryption Process"
        A["Detect Encrypted Resources"] --> B["Find Decryption Method"]
        B --> C["Extract Encryption Keys"]
        C --> D["Decrypt Resource Data"]
        D --> E["Replace Encrypted Resources"]
    end

    A --> |"ResourceDecrypter.Find()"| ACode["Find encrypted resources"]
    B --> |"Locate method"| BCode["Identify resource handler"]
    C --> |"Extract keys"| CCode["Extract encryption params"]
    D --> |"Decrypt"| DCode["AesDecrypt/Des3Decrypt/Inflate"]
    E --> |"Replace"| ECode["module.Resources.Add()"]
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:32-45](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:493-501]()

### Common Decryption Algorithms

De4dot supports decrypting resources that use various encryption and compression algorithms:

| Algorithm | Implementation | Usage |
|-----------|----------------|-------|
| AES | DeobUtils.AesDecrypt() | Decrypts AES-encrypted resources |
| 3DES | DeobUtils.Des3Decrypt() | Decrypts TripleDES-encrypted resources |
| DES | DeobUtils.DesDecrypt() | Decrypts DES-encrypted resources |
| XXTEA | DeobUtils.XxteaDecrypt() | Decrypts XXTEA-encrypted data |
| Deflate | DeobUtils.Inflate() | Decompresses Deflate-compressed resources |
| LZMA | Third-party decompress | Decompresses LZMA-compressed resources |

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:74-128](), [de4dot.code/deobfuscators/DeobUtils.cs:143-172]()

## Proxy Call Fixing

Proxy call fixing is a technique that simplifies calls to "proxy methods" - methods that only serve to forward calls to other methods, making code harder to follow.

```mermaid
flowchart TD
    subgraph "Proxy Call Fixing Process"
        A["Detect Proxy Delegates"] --> B["Identify Delegate Creator"]
        B --> C["Find Proxy Methods"] 
        C --> D["Analyze Method Calls"]
        D --> E["Replace Proxy Calls"]
        E --> F["Remove Proxy Methods"]
    end

    A --> |"Find proxies"| ACode["proxyCallFixer.Find()"]
    B --> |"Locate creator"| BCode["FindDelegateCreator()"]
    C --> |"Find methods"| CCode["Find() implementation"]
    D --> |"Analyze blocks"| DCode["proxyCallFixer.Deobfuscate()"]
    E --> |"Direct calls"| ECode["Replace with real method"]
    F --> |"Cleanup"| FCode["RemoveProxyDelegates()"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:527-529](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:540-544](), [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:218]()

### Implementation Details

Proxy call fixing typically follows these steps:

1. Identify methods used to create proxy delegates
2. Create a mapping between proxy methods and their target methods
3. Replace calls to proxy methods with direct calls to target methods
4. Remove the proxy methods and associated delegate instances

Sources: [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:247-254]()

## Control Flow Restoration

Control flow obfuscation splits code into confusing blocks with unnecessary jumps and conditional branches to make it harder to follow the program logic.

```mermaid
flowchart TD
    subgraph "Control Flow Restoration Process"
        A["Analyze Control Flow Graph"] --> B["Identify Bogus Conditions"]
        B --> C["Remove Dead Code"]
        C --> D["Simplify Expressions"]
        D --> E["Reorder Code Blocks"]
        E --> F["Merge Related Blocks"]
    end

    A --> |"Builds CFG"| ACode["BlocksDeobfuscator"]
    B --> |"Detects patterns"| BCode["ConstantsFolder"]
    C --> |"Removes unused"| CCode["Dead code removal"]
    D --> |"Simplifies"| DCode["Expression simplification"]
    E --> |"Reorders"| ECode["Block reordering"]
    F --> |"Merges"| FCode["Block merging"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:97-108]()

### Block-level Deobfuscation

De4dot includes several block deobfuscators that work on the control flow graph:

1. **Constants Folder**: Evaluates constant expressions and simplifies them
2. **Constants Inliner**: Replaces methods that return constants with the constants themselves
3. **Control Flow Deobfuscation**: Removes unnecessary branches and merges related blocks

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:100-104]()

## Constant Value Inlining

Many obfuscators replace simple constants with calls to methods that compute or return these constants. De4dot can detect and inline these constants back.

```mermaid
flowchart TD
    subgraph "Constant Value Inlining Process"
        A["Detect Constant Methods"] --> B["Create Inliners"]
        B --> C["Analyze Method Calls"]
        C --> D["Evaluate Constants"]
        D --> E["Replace Method Calls"]
    end

    A --> |"Detect constant methods"| ACode["*Decrypter classes"]
    B --> |"Create inliners"| BCode["Int32ValueInliner, etc."]
    C --> |"Analyze calls"| CCode["Decrypt blocks"]
    D --> |"Calculate values"| DCode["Evaluate expressions"]
    E --> |"Replace calls"| ECode["Replace with constants"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:433-443](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:531-536]()

### Types of Constant Inliners

De4dot implements several constant value inliners for different data types:

| Inliner Type | Purpose |
|--------------|---------|
| Int32ValueInliner | Inlines 32-bit integer constants |
| Int64ValueInliner | Inlines 64-bit integer constants |
| SingleValueInliner | Inlines single-precision floating-point constants |
| DoubleValueInliner | Inlines double-precision floating-point constants |

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:433-436](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:465-469]()

## Integration in Deobfuscation Pipeline

Each deobfuscation technique is integrated into the overall deobfuscation pipeline, which follows a specific order to maximize effectiveness.

```mermaid
flowchart TD
    subgraph "Deobfuscation Pipeline"
        A["Detection"] --> B["Module Decryption"]
        B --> C["DeobfuscateBegin()"]
        C --> D["Method-level Deobfuscation"]
        D --> E["DeobfuscateEnd()"]
        E --> F["Post-Processing"]
    end

    C --> |"String decryption setup"| C1["Initialize String Decrypter"]
    C --> |"Resource decryption"| C2["Decrypt Resources"]
    C --> |"Proxy call setup"| C3["Initialize Proxy Fixer"]
    
    D --> |"Per method"| D1["DeobfuscateMethodBegin()"]
    D --> |"Control flow"| D2["Apply Block Deobfuscators"]
    D --> |"Method end"| D3["DeobfuscateMethodEnd()"]
    
    D3 --> |"Fix proxy calls"| D31["Fix Proxy Calls"]
    D3 --> |"Decrypt strings"| D32["Inline Strings"]
    D3 --> |"Inline constants"| D33["Inline Constants"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:346-550](), [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:157-225]()

## Summary of Key Deobfuscation Classes

The following table summarizes the key classes involved in implementing the various deobfuscation techniques:

| Class | Purpose | Technique |
|-------|---------|-----------|
| StringDecrypter | Decrypts encrypted strings | String Decryption |
| JitMethodsDecrypter | Decrypts methods encrypted for JIT-time decryption | Method Decryption |
| MemoryMethodsDecrypter | Decrypts methods encrypted for in-memory decryption | Method Decryption |
| ResourceDecrypter | Decrypts encrypted resources | Resource Decryption |
| ProxyCallFixer | Replaces proxy method calls with direct calls | Proxy Call Fixing |
| Int32ValueInliner, etc. | Inlines constants of different types | Constant Value Inlining |
| ConstantsFolder | Simplifies constant expressions | Control Flow Restoration |

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:67-81](), [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:50-56]()

---

