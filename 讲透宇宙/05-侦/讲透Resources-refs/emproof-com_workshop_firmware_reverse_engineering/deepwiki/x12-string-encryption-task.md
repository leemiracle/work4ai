<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · extra page String Encryption Task · fetched 2026-11-16 -->

# String Encryption Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/string_encryption/samples/strxdecrypt.armv7](tasks/string_encryption/samples/strxdecrypt.armv7)
- [tasks/string_encryption/task.md](tasks/string_encryption/task.md)

</details>



## Purpose and Scope

This document describes the String Encryption task, an intermediate-level reverse engineering exercise focused on identifying, analyzing, and defeating runtime string obfuscation techniques. Students learn to locate string decryption routines in compiled binaries and recover encrypted strings through static analysis, without relying on dynamic execution.

For basic binary patching and string extraction, see [License Check Task](#4.2.1). For more advanced obfuscation techniques including control flow obfuscation, see [Obfuscation Analysis Task](#4.4.3).

**Sources:** [tasks/string_encryption/task.md:1-15]()

## Learning Objectives

This task teaches students to:

- Identify encrypted string artifacts in binary executables using tools like `strings`
- Locate string decryption functions through static analysis in disassemblers
- Reverse engineer simple encryption algorithms (e.g., XOR-based schemes)
- Re-implement decryption routines in scripting languages (Python)
- Understand common anti-static-analysis techniques used in malware

**Sources:** [tasks/string_encryption/task.md:3-15]()

## Technical Background

### String Encryption in Binaries

Malware authors and software protectors commonly encrypt strings to increase analysis effort and hide indicators of compromise (IOCs). The typical implementation involves:

1. **Encrypted Storage**: Sensitive strings stored as byte arrays in the binary's `.rodata` or `.data` sections
2. **Runtime Decryption**: A small decryption function called at runtime before string usage
3. **Immediate Use**: Decrypted strings passed directly to functions like `printf()` or `strcmp()`

Common encryption schemes include:
- **XOR with hardcoded key**: Simple single-byte or multi-byte XOR operations
- **Substitution ciphers**: Character mapping tables
- **Custom algorithms**: Lightweight proprietary encryption

**Sources:** [tasks/string_encryption/task.md:1-4]()

### Encrypted vs. Plaintext Strings

```mermaid
graph LR
    subgraph "Binary Structure"
        PlainStrings["Plaintext Strings<br/>(Visible to strings)"]
        EncStrings["Encrypted Strings<br/>(Gibberish bytes)"]
        DecryptFunc["Decryption Function"]
    end
    
    subgraph "Runtime Behavior"
        Call["Function Call Site"]
        Decrypt["decrypt(enc_data)"]
        Use["printf/strcmp/etc"]
    end
    
    PlainStrings -->|"Easily found"| Analysis["Static Analysis"]
    EncStrings -->|"Hidden from"| Analysis
    
    Call --> Decrypt
    Decrypt -->|"Returns pointer"| Use
    EncStrings -.->|"Input"| Decrypt
    DecryptFunc -.->|"Implements"| Decrypt
```

**Title:** String Encryption Pattern in Malware Binaries

**Sources:** [tasks/string_encryption/task.md:3-4]()

## Task Workflow

### Overview of Analysis Steps

```mermaid
flowchart TD
    Start["Start Analysis"] --> Execute["Step 1: Execute Binary<br/>Observe runtime output"]
    Execute --> Strings["Step 2: Run strings command<br/>Check for plaintext messages"]
    Strings --> Disasm["Step 3: Load in Ghidra/Binary Ninja<br/>Use *.armv7 for Binary Ninja Free"]
    
    Disasm --> Identify["Step 4: Locate Decryption Function<br/>- Called multiple times<br/>- Takes byte array arguments<br/>- Returns string pointer"]
    
    Identify --> Reverse["Step 5: Reverse Engineer Algorithm<br/>- Analyze assembly code<br/>- Identify encryption scheme<br/>- Note key values"]
    
    Reverse --> Implement["Step 6: Re-implement in Python<br/>- Port algorithm<br/>- Extract encrypted strings<br/>- Decrypt all strings"]
    
    Implement --> Verify["Step 7: Verify Results<br/>Compare with runtime output"]
    Verify --> End["Analysis Complete"]
    
    style Start fill:#e1f5e1
    style End fill:#e1f5e1
    style Identify fill:#fff4e1
    style Reverse fill:#fff4e1
    style Implement fill:#ffe1e1
```

**Title:** String Encryption Task Analysis Workflow

**Sources:** [tasks/string_encryption/task.md:5-15]()

## Sample Binary Structure

The task provides an ARMv7 binary (`strxdecrypt.armv7`) that demonstrates string encryption. This binary variant is compatible with Binary Ninja Free edition, which only supports ARMv7 architecture.

### Binary Artifacts

| Component | Description | Location |
|-----------|-------------|----------|
| **Encrypted Strings** | Obfuscated byte arrays appearing as gibberish | `.rodata` section |
| **Decryption Function** | Small routine implementing the cipher | `.text` section |
| **Call Sites** | Multiple references to decryption function | Throughout `.text` |
| **Plaintext Strings** | Limited plaintext (e.g., `"%s"`, library names) | `.rodata` section |

**Sources:** [tasks/string_encryption/task.md:11](), [tasks/string_encryption/samples/strxdecrypt.armv7:1-11]()

## Identifying the Decryption Function

### Recognition Patterns

```mermaid
graph TD
    subgraph "Identification Heuristics"
        Pattern1["Small Function Size<br/>(Typically 20-100 instructions)"]
        Pattern2["Multiple Call Sites<br/>(Called from many locations)"]
        Pattern3["Array Parameter<br/>(Takes pointer to byte data)"]
        Pattern4["String Return Type<br/>(Returns char pointer)"]
    end
    
    subgraph "Analysis Tools"
        XRefs["Cross-references Analysis<br/>in Ghidra/Binary Ninja"]
        Decompiler["Decompiler Output<br/>Review C-like pseudocode"]
        CallGraph["Call Graph View<br/>Visualize function relationships"]
    end
    
    Pattern1 --> XRefs
    Pattern2 --> XRefs
    Pattern3 --> Decompiler
    Pattern4 --> Decompiler
    
    XRefs --> Candidate["Candidate Function"]
    Decompiler --> Candidate
    CallGraph --> Candidate
    
    Candidate --> Analyze["Analyze Algorithm"]
```

**Title:** Decryption Function Identification Process

**Sources:** [tasks/string_encryption/task.md:11-13]()

### Common Call Patterns

In the disassembler, look for sequences like:

```
LDR     R0, =encrypted_string_1    ; Load address of encrypted data
BL      decrypt_function           ; Call decryption routine
MOV     R1, R0                     ; Use returned pointer
BL      printf                     ; Pass to string function
```

The function called repeatedly before string operations is likely the decryption routine.

**Sources:** [tasks/string_encryption/task.md:11]()

## Reverse Engineering the Algorithm

### Analysis Process

1. **Examine Assembly Code**: Review the decryption function's implementation
2. **Identify Operations**: Look for common patterns:
   - XOR operations (`EOR` in ARM)
   - Loop structures (byte-by-byte processing)
   - Key material (hardcoded constants)
   - Length calculations

3. **Understand Data Flow**: Trace how input bytes are transformed to output

4. **Note Special Cases**: Check for null terminators, length prefixes, or other metadata

**Sources:** [tasks/string_encryption/task.md:13-14]()

### Example Algorithm Patterns

```mermaid
graph LR
    subgraph "Common Encryption Schemes"
        XOR["XOR Cipher<br/>byte ^ key"]
        ROT["ROT-N Cipher<br/>byte + offset"]
        SUB["Substitution<br/>lookup_table[byte]"]
        MULTI["Multi-byte XOR<br/>byte ^ key[i % keylen]"]
    end
    
    Input["Encrypted Byte"] --> XOR
    Input --> ROT
    Input --> SUB
    Input --> MULTI
    
    XOR --> Output["Decrypted Byte"]
    ROT --> Output
    SUB --> Output
    MULTI --> Output
```

**Title:** Common String Encryption Algorithms

**Sources:** [tasks/string_encryption/task.md:13-14]()

## Implementation Strategy

### Decryption Script Development

After understanding the algorithm, implement a Python script to decrypt all strings:

1. **Extract Encrypted Data**: Locate encrypted byte arrays in the binary
   - Use tools like `objdump`, `readelf`, or hex editors
   - Parse `.rodata` section for suspicious byte sequences

2. **Port Algorithm**: Translate assembly operations to Python
   ```python
   def decrypt(encrypted_bytes):
       decrypted = bytearray()
       for byte in encrypted_bytes:
           decrypted.append(byte ^ KEY)  # Example: simple XOR
       return decrypted.decode('utf-8')
   ```

3. **Batch Processing**: Decrypt all identified encrypted strings

4. **Validation**: Compare output with runtime behavior observed in Step 1

**Sources:** [tasks/string_encryption/task.md:14-15]()

## Analysis Workflow Detail

```mermaid
sequenceDiagram
    participant Student
    participant Container as "Docker Container"
    participant Binary as "strxdecrypt.armv7"
    participant Strings as "strings Command"
    participant RE_Tool as "Ghidra/Binary Ninja"
    participant Script as "Python Decryption Script"
    
    Student->>Container: Execute binary
    Container->>Binary: Run
    Binary-->>Student: Observe runtime output
    
    Student->>Strings: strings strxdecrypt.armv7
    Strings-->>Student: Show plaintext artifacts only
    Note over Student: Encrypted strings appear as gibberish
    
    Student->>RE_Tool: Load strxdecrypt.armv7
    RE_Tool-->>Student: Disassembly + Decompilation
    
    Student->>RE_Tool: Search for decryption function
    Note over RE_Tool: Look for:<br/>- Multiple xrefs<br/>- Small function<br/>- Array parameter
    
    Student->>RE_Tool: Analyze algorithm
    RE_Tool-->>Student: Understand encryption scheme
    
    Student->>Script: Implement decryption routine
    Script->>Binary: Extract encrypted strings
    Script-->>Student: Decrypted plaintext
    
    Student->>Student: Verify against runtime output
```

**Title:** Detailed String Encryption Analysis Sequence

**Sources:** [tasks/string_encryption/task.md:5-15]()

## Tool Compatibility

### Binary Ninja Free Limitation

Binary Ninja Free edition does not support AArch64 architecture. The task provides both versions:

| Binary Variant | Architecture | Tool Compatibility |
|----------------|--------------|-------------------|
| `strxdecrypt` (default) | AArch64 | Ghidra, Binary Ninja Licensed |
| `strxdecrypt.armv7` | ARMv7 | Ghidra, Binary Ninja Free |

Students using Binary Ninja Free must use the `*.armv7` variant for this task.

**Sources:** [tasks/string_encryption/task.md:11]()

## Key Learning Outcomes

Upon completion, students will be able to:

1. **Recognize** string encryption artifacts in binaries through static analysis
2. **Locate** decryption functions using cross-reference analysis and call patterns
3. **Reverse engineer** simple encryption algorithms from assembly code
4. **Implement** decryption routines in high-level languages
5. **Understand** why dynamic analysis alone is insufficient for comprehensive malware analysis

This task bridges basic reverse engineering (patching, string extraction) with advanced techniques (cryptography detection, obfuscation analysis), preparing students for real-world malware analysis scenarios.

**Sources:** [tasks/string_encryption/task.md:1-15]()

## Related Concepts

```mermaid
graph TB
    StringEnc["String Encryption Task<br/>(This Task)"]
    
    Basic["Basic Tasks"]
    License["License Check Task<br/>Hardcoded strings"]
    Game["Game Cracking Task<br/>Simple strings"]
    
    Intermediate["Intermediate Tasks"]
    Keygen1["Keygenning 1<br/>Algorithm reversal"]
    Keygen2["Keygenning 2<br/>Complex validation"]
    
    Advanced["Advanced Tasks"]
    Crypto["Crypto Detection<br/>AES/EVP analysis"]
    AntiPatch["Anti-Patching<br/>Code checksums"]
    Obfuscation["Obfuscation Analysis<br/>Control flow flattening"]
    
    Basic --> License
    Basic --> Game
    
    Intermediate --> Keygen1
    Intermediate --> Keygen2
    Intermediate --> StringEnc
    
    Advanced --> Crypto
    Advanced --> AntiPatch
    Advanced --> Obfuscation
    
    StringEnc -.->|"Builds on"| License
    StringEnc -.->|"Leads to"| Crypto
    StringEnc -.->|"Related"| Keygen1
```

**Title:** String Encryption Task in Workshop Progression

**Sources:** [tasks/string_encryption/task.md:1-15]()

---

