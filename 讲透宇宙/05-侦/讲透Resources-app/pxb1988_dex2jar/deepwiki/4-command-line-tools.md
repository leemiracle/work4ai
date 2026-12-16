<!-- source: DeepWiki mcp.deepwiki.com · repo pxb1988/dex2jar · page 4 Command-line Tools · fetched 2026-11-16 -->

# Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d2j-base-cmd/src/main/java/com/googlecode/dex2jar/tools/BaseCmd.java](d2j-base-cmd/src/main/java/com/googlecode/dex2jar/tools/BaseCmd.java)
- [d2j-jasmin/src/main/java/com/googlecode/d2j/jasmin/Jar2JasminCmd.java](d2j-jasmin/src/main/java/com/googlecode/d2j/jasmin/Jar2JasminCmd.java)
- [d2j-jasmin/src/main/java/com/googlecode/d2j/jasmin/Jasmin2JarCmd.java](d2j-jasmin/src/main/java/com/googlecode/d2j/jasmin/Jasmin2JarCmd.java)
- [d2j-smali/src/main/java/com/googlecode/d2j/smali/BaksmaliCmd.java](d2j-smali/src/main/java/com/googlecode/d2j/smali/BaksmaliCmd.java)
- [dex-ir/src/main/java/com/googlecode/dex2jar/ir/StmtSearcher.java](dex-ir/src/main/java/com/googlecode/dex2jar/ir/StmtSearcher.java)
- [dex-ir/src/main/java/com/googlecode/dex2jar/ir/TransformerException.java](dex-ir/src/main/java/com/googlecode/dex2jar/ir/TransformerException.java)
- [dex-ir/src/main/java/com/googlecode/dex2jar/ir/TypeClass.java](dex-ir/src/main/java/com/googlecode/dex2jar/ir/TypeClass.java)
- [dex-ir/src/main/java/com/googlecode/dex2jar/ir/ts/AggTransformer.java](dex-ir/src/main/java/com/googlecode/dex2jar/ir/ts/AggTransformer.java)
- [dex-ir/src/main/java/com/googlecode/dex2jar/ir/ts/NpeTransformer.java](dex-ir/src/main/java/com/googlecode/dex2jar/ir/ts/NpeTransformer.java)
- [dex-ir/src/main/java/com/googlecode/dex2jar/ir/ts/UniqueQueue.java](dex-ir/src/main/java/com/googlecode/dex2jar/ir/ts/UniqueQueue.java)
- [dex-reader-api/src/main/java/com/googlecode/d2j/DexException.java](dex-reader-api/src/main/java/com/googlecode/d2j/DexException.java)
- [dex-tools/src/main/java/com/googlecode/d2j/tools/jar/InitOut.java](dex-tools/src/main/java/com/googlecode/d2j/tools/jar/InitOut.java)
- [dex-tools/src/main/java/com/googlecode/dex2jar/tools/ApkSign.java](dex-tools/src/main/java/com/googlecode/dex2jar/tools/ApkSign.java)
- [dex-tools/src/main/java/com/googlecode/dex2jar/tools/AsmVerify.java](dex-tools/src/main/java/com/googlecode/dex2jar/tools/AsmVerify.java)
- [dex-tools/src/main/java/com/googlecode/dex2jar/tools/DeObfInitCmd.java](dex-tools/src/main/java/com/googlecode/dex2jar/tools/DeObfInitCmd.java)
- [dex-tools/src/main/java/com/googlecode/dex2jar/tools/DecryptStringCmd.java](dex-tools/src/main/java/com/googlecode/dex2jar/tools/DecryptStringCmd.java)
- [dex-tools/src/main/java/com/googlecode/dex2jar/tools/Dex2jarCmd.java](dex-tools/src/main/java/com/googlecode/dex2jar/tools/Dex2jarCmd.java)
- [dex-tools/src/main/java/com/googlecode/dex2jar/tools/DexRecomputeChecksum.java](dex-tools/src/main/java/com/googlecode/dex2jar/tools/DexRecomputeChecksum.java)
- [dex-tools/src/main/java/com/googlecode/dex2jar/tools/GenerateCompileStubFromOdex.java](dex-tools/src/main/java/com/googlecode/dex2jar/tools/GenerateCompileStubFromOdex.java)
- [dex-tools/src/main/java/com/googlecode/dex2jar/tools/JarAccessCmd.java](dex-tools/src/main/java/com/googlecode/dex2jar/tools/JarAccessCmd.java)
- [dex-translator/src/test/resources/smalis/bb-1-can-not-merge-z-and-i.smali](dex-translator/src/test/resources/smalis/bb-1-can-not-merge-z-and-i.smali)
- [dex-writer/src/main/java/com/googlecode/d2j/dex/writer/CantNotFixContentException.java](dex-writer/src/main/java/com/googlecode/d2j/dex/writer/CantNotFixContentException.java)
- [dex-writer/src/main/java/com/googlecode/d2j/dex/writer/DexWriteException.java](dex-writer/src/main/java/com/googlecode/d2j/dex/writer/DexWriteException.java)

</details>



This page provides a comprehensive overview of the command-line tools included in the dex2jar toolkit. These tools enable various operations on Android DEX files, Java class files, JAR archives, and APK packages. For information about the main conversion process and architecture, see [Architecture](#2).

## Tool Architecture

The dex2jar toolkit provides multiple command-line tools that share a common foundation while offering specialized functionality. Each tool extends a base command framework that handles option parsing, help messages, and file operations.

```mermaid
classDiagram
    BaseCmd <|-- Dex2jarCmd
    BaseCmd <|-- DecryptStringCmd
    BaseCmd <|-- AsmVerify
    BaseCmd <|-- BaksmaliCmd
    BaseCmd <|-- ApkSign
    BaseCmd <|-- Jasmin2JarCmd
    BaseCmd <|-- Jar2JasminCmd
    BaseCmd <|-- JarAccessCmd
    BaseCmd <|-- DexRecomputeChecksum
    BaseCmd <|-- GenerateCompileStubFromOdex
    
    class BaseCmd {
        +doMain(String[] args)
        #doCommandLine()
        #usage()
        #parseSetArgs(String[])
        #initOptions()
        #getVersionString()
    }
    
    class Dex2jarCmd {
        +main(String[])
        #doCommandLine()
    }
    
    class DecryptStringCmd {
        +main(String[])
        #doCommandLine()
    }
```

Sources: [d2j-base-cmd/src/main/java/com/googlecode/dex2jar/tools/BaseCmd.java:16-572]()

## Common Command Structure

All dex2jar tools follow a consistent command-line interface pattern with standardized option handling and documentation.

```mermaid
flowchart TD
    Start["Tool Execution"] --> ParseOptions["Parse Command-Line Options"]
    ParseOptions --> ValidateInput["Validate Input Files"]
    ValidateInput --> CheckOutput["Check Output Paths"]
    CheckOutput --> ProcessFiles["Process Files"]
    ProcessFiles --> WriteOutput["Write Output"]
    
    subgraph "Common Processing Flow"
        ParseOptions
        ValidateInput
        CheckOutput
        ProcessFiles
        WriteOutput
    end
```

Each tool:
1. Extends the `BaseCmd` class
2. Uses the `@Syntax` annotation to define command usage
3. Uses the `@Opt` annotation to define command options
4. Implements `doCommandLine()` to perform the actual work

Sources: [d2j-base-cmd/src/main/java/com/googlecode/dex2jar/tools/BaseCmd.java:35-570]()

## Core Command-line Tools

### d2j-dex2jar

The primary tool for converting Android DEX files to Java JAR files, enabling analysis with standard Java decompilers.

**Usage:**
```
d2j-dex2jar [options] <file0> [file1 ... fileN]
```

**Key Options:**
| Option | Description |
|--------|-------------|
| `-e, --exception-file <file>` | Detail exception file |
| `-f, --force` | Force overwrite existing output |
| `-o, --output <out-jar-file>` | Output .jar file |
| `-d, --debug-info` | Translate debug info |
| `-r, --reuse-reg` | Reuse register while generating Java class file |
| `-os, --optmize-synchronized` | Optimize synchronized methods |
| `-nc, --no-code` | Skip code generation |

**Implementation Details:**
- Uses `Dex2jar.from(reader)` to create a converter
- Configures the converter with various options
- Supports multiple DEX files in a single invocation
- Generates detailed error reporting when conversion fails

Sources: [dex-tools/src/main/java/com/googlecode/dex2jar/tools/Dex2jarCmd.java:17-135]()

### d2j-decrypt-string

A specialized tool for decrypting obfuscated strings in class files, particularly useful for deobfuscation.

**Usage:**
```
d2j-decrypt-string [options] <jar>
```

**Key Options:**
| Option | Description |
|--------|-------------|
| `-f, --force` | Force overwrite |
| `-o, --output <out>` | Output jar file |
| `-m, --methods <cfg>` | File containing methods list |
| `-mo, --decrypt-method-owner <owner>` | Owner of decryption method |
| `-mn, --decrypt-method-name <name>` | Name of decryption method |
| `-cp, --classpath <cp>` | Additional classpath |
| `-t, --arg-types <type>` | Comma-separated argument types |
| `-d, --delete` | Delete decryption method after use |
| `-da, --deep-analyze` | Use IR for static analysis |

**Implementation Details:**
- Can locate encrypted strings and their decryption routines
- Executes the decryption method at analysis time
- Replaces encrypted strings with plaintext values
- Supports both simple detection and IR-based deep analysis

Sources: [dex-tools/src/main/java/com/googlecode/dex2jar/tools/DecryptStringCmd.java:17-920]()

### d2j-asm-verify

A tool for verifying and analyzing class files for bytecode correctness.

**Usage:**
```
d2j-asm-verify [options] <jar0> [jar1 ... jarN]
```

**Key Options:**
| Option | Description |
|--------|-------------|
| `-d, --detail` | Print detailed error messages |

**Implementation Details:**
- Uses ASM's `ClassReader` and `CheckClassAdapter` to verify classes
- Uses the `BasicVerifier` for method bytecode verification
- Provides detailed error reporting for verification failures
- Useful for finding issues in generated or manipulated class files

Sources: [dex-tools/src/main/java/com/googlecode/dex2jar/tools/AsmVerify.java:17-157]()

### d2j-baksmali

Disassembles DEX files into Smali format (a human-readable representation of DEX bytecode).

**Usage:**
```
d2j-baksmali [options] <dex>
```

**Key Options:**
| Option | Description |
|--------|-------------|
| `-b, --no-debug-info` | Skip debug info |
| `-p, --no-parameter-registers` | Use v<n> syntax instead of p<n> |
| `-l, --use-locals` | Output .locals directive |
| `-f, --force` | Force overwrite |
| `-o, --output <out>` | Output directory |

**Implementation Details:**
- Disassembles DEX bytecode to Smali text format
- Provides various formatting options
- Configurable register naming style
- Complementary to the Smali assembler (not included in dex2jar)

Sources: [d2j-smali/src/main/java/com/googlecode/d2j/smali/BaksmaliCmd.java:1-62]()

### d2j-apk-sign

Signs Android APK files using test certificates.

**Usage:**
```
d2j-apk-sign [options] <apk>
```

**Key Options:**
| Option | Description |
|--------|-------------|
| `-f, --force` | Force overwrite |
| `-o, --output <out-apk-file>` | Output APK file |
| `-t, --tiny` | Use tiny sign method |

**Implementation Details:**
- Can sign JAR/APK files with a test certificate
- Supports both standard JDK signing and a simpler "tiny" signing method
- Uses an embedded test certificate for convenience
- Not for production signing purposes

Sources: [dex-tools/src/main/java/com/googlecode/dex2jar/tools/ApkSign.java:17-124]()

## Auxiliary Command-line Tools

### d2j-jasmin2jar and d2j-jar2jasmin

Tools for converting between Jasmin assembly format and JAR files.

**d2j-jasmin2jar Usage:**
```
d2j-jasmin2jar [options] <jar>
```

**d2j-jar2jasmin Usage:**
```
d2j-jar2jasmin [options] <jar>
```

**Key Options:**
| Option | Description |
|--------|-------------|
| `-f, --force` | Force overwrite |
| `-o, --output <out>` | Output file/directory |
| `-e, --encoding <enc>` | Encoding for text files |
| `-d, --debug-info` | Include/preserve debug info |

**Implementation Details:**
- `d2j-jasmin2jar`: Assembles Jasmin (.j) files into Java class files
- `d2j-jar2jasmin`: Disassembles Java class files into Jasmin format
- Support for different Java class file versions
- Custom encoding settings for internationalization

Sources: [d2j-jasmin/src/main/java/com/googlecode/d2j/jasmin/Jasmin2JarCmd.java:1-149](), [d2j-jasmin/src/main/java/com/googlecode/d2j/jasmin/Jar2JasminCmd.java:1-116]()

### d2j-jar-access

Modifies access flags in class files within a JAR.

**Usage:**
```
d2j-jar-access [options] <jar>
```

**Key Options:**
| Option | Description |
|--------|-------------|
| `-f, --force` | Force overwrite |
| `-o, --output <out-dir>` | Output JAR file |
| `-rd, --remove-debug` | Remove debug info |
| `-rc, --remove-class-access <ACC>` | Remove access from class |
| `-rm, --remove-method-access <ACC>` | Remove access from method |
| `-rf, --remove-field-access <ACC>` | Remove access from field |
| `-ac, --add-class-access <ACC>` | Add access to class |
| `-am, --add-method-access <ACC>` | Add access to method |
| `-af, --add-field-access <ACC>` | Add access to field |

**Implementation Details:**
- Modifies class, method, and field access flags
- Can add or remove specific access modifiers
- Useful for fixing visibility issues or preparing for further processing
- Handles access flag conflicts appropriately

Sources: [dex-tools/src/main/java/com/googlecode/dex2jar/tools/JarAccessCmd.java:17-210]()

### d2j-dex-recompute-checksum

Recomputes checksums for DEX files.

**Usage:**
```
d2j-dex-recompute-checksum [options] <dex>
```

**Key Options:**
| Option | Description |
|--------|-------------|
| `-f, --force` | Force overwrite |
| `-o, --output <out-dex-file>` | Output DEX file |

**Implementation Details:**
- Updates the header checksum in DEX files
- Useful after manual modification of DEX content
- Ensures DEX file integrity for further processing

Sources: [dex-tools/src/main/java/com/googlecode/dex2jar/tools/DexRecomputeChecksum.java:17-74]()

### d2j-generate-stub-from-odex

Generates no-code JAR files from ODEX files, useful for creating API stubs.

**Usage:**
```
d2j-generate-stub-from-odex [options] <odex0> [odex1 ... odexN]
```

**Key Options:**
| Option | Description |
|--------|-------------|
| `-o, --output <out-jar-file>` | Output JAR file |
| `-npri, --no-private` | Exclude private methods and fields |

**Implementation Details:**
- Extracts class structure from ODEX files
- Creates stub implementations with `throw new RuntimeException("stub")`
- Preserves class, method, and field signatures
- Option to exclude private members

Sources: [dex-tools/src/main/java/com/googlecode/dex2jar/tools/GenerateCompileStubFromOdex.java:1-121]()

## Command Processing Flow

The following diagram illustrates the standard flow of execution in a typical dex2jar command-line tool:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Tool as "Command Tool"
    participant BaseCmd as "BaseCmd"
    participant Processor as "Tool-specific Processor"
    participant FileSystem as "File System"
    
    User->>Tool: Execute tool with arguments
    Tool->>BaseCmd: doMain(args)
    BaseCmd->>BaseCmd: initOptions()
    BaseCmd->>BaseCmd: parseSetArgs(args)
    BaseCmd->>Tool: doCommandLine()
    Tool->>FileSystem: Read input files
    Tool->>Processor: Process input
    Processor-->>Tool: Return processed data
    Tool->>FileSystem: Write output files
    Tool-->>User: Display results/errors
```

Sources: [d2j-base-cmd/src/main/java/com/googlecode/dex2jar/tools/BaseCmd.java:284-298]()

## Command-line Options Framework

The dex2jar tools use a common framework for declaring and processing command-line options:

```mermaid
classDiagram
    class BaseCmd {
        #Map~String, Option~ optMap
        #String[] remainingArgs
        #String[] originalArgs
        #doCommandLine()
        +doMain(String[])
    }
    
    class Opt {
        <<annotation>>
        +String opt()
        +String longOpt()
        +boolean hasArg()
        +String description()
        +String argName()
    }
    
    class Option {
        +String opt
        +String longOpt
        +String description
        +Field field
        +boolean hasArg
        +String argName
        +getOptAndLongOpt()
    }
    
    BaseCmd -- Option : contains
    Opt -- Option : creates
```

Each tool field annotated with `@Opt` becomes a command-line option. The BaseCmd framework automatically:
1. Generates help text for each option
2. Parses option values from command arguments
3. Sets field values in the command object
4. Performs type conversion as needed
5. Validates required options

Sources: [d2j-base-cmd/src/main/java/com/googlecode/dex2jar/tools/BaseCmd.java:119-133](), [d2j-base-cmd/src/main/java/com/googlecode/dex2jar/tools/BaseCmd.java:304-376]()

## Tool Reference Table

Below is a comprehensive reference table of all command-line tools in the dex2jar toolkit:

| Tool | Purpose | Main Input | Main Output |
|------|---------|------------|-------------|
| d2j-dex2jar | Convert DEX to JAR | DEX/APK files | JAR file |
| d2j-decrypt-string | Decrypt obfuscated strings | JAR file | Deobfuscated JAR |
| d2j-asm-verify | Verify bytecode correctness | JAR/class files | Verification report |
| d2j-baksmali | Disassemble DEX to Smali | DEX file | Smali text files |
| d2j-apk-sign | Sign APK with test certificate | APK file | Signed APK |
| d2j-jasmin2jar | Convert Jasmin to class files | Jasmin files | JAR file |
| d2j-jar2jasmin | Convert class files to Jasmin | JAR file | Jasmin files |
| d2j-jar-access | Modify access flags | JAR file | Modified JAR |
| d2j-dex-recompute-checksum | Fix DEX checksums | DEX file | Fixed DEX file |
| d2j-generate-stub-from-odex | Create stub classes | ODEX file | Stub JAR file |

Sources: All tool files mentioned in this document

## Common Base Features

All tools in the dex2jar toolkit inherit these common features from the BaseCmd class:

1. **Standardized help output:** Generated from annotations
2. **Version information:** Displays implementation version when available
3. **Automatic option parsing:** Converts command-line arguments to field values
4. **Error handling:** Proper exit codes and error messages
5. **File utilities:** Common file operation methods for handling JARs, ZIPs, and directories

These common features ensure a consistent user experience across all tools in the toolkit.

Sources: [d2j-base-cmd/src/main/java/com/googlecode/dex2jar/tools/BaseCmd.java:483-570]()

---

