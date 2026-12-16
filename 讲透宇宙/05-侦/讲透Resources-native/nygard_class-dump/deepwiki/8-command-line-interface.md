<!-- source: DeepWiki mcp.deepwiki.com · repo nygard/class-dump · page 8 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [class-dump.m](class-dump.m)

</details>



This document covers the main command line interface implementation for the class-dump utility, including argument parsing, option handling, and execution flow. The CLI serves as the primary entry point for users to interact with the class-dump functionality.

For information about the output generation system that the CLI controls, see [Output Generation](#7). For details about the utility applications that provide alternative interfaces, see [Utility Applications](#9).

## Overview

The command line interface is implemented in [class-dump.m:61-336]() and provides a comprehensive set of options for controlling how Mach-O files are processed and how Objective-C metadata is extracted and formatted. The CLI uses standard Unix conventions with both short and long option formats, implemented using the `getopt_long` function.

## Command Line Argument Processing

The CLI follows a standard pattern of argument parsing followed by file processing and output generation. The main execution flow coordinates between option processing, file loading, and visitor-based output generation.

### Main Execution Flow

```mermaid
flowchart TD
    A["main()"] --> B["Parse command line options"]
    B --> C{"Check for errors?"}
    C -->|Yes| D["print_usage()"]
    D --> E["exit(2)"]
    
    C -->|No| F{"Version requested?"}
    F -->|Yes| G["Print version"]
    G --> H["exit(0)"]
    
    F -->|No| I{"List arches requested?"}
    I -->|Yes| J["CDFile.fileWithContentsOfFile"]
    J --> K["Print architecture names"]
    K --> L["exit(0)"]
    
    I -->|No| M["Create CDClassDump instance"]
    M --> N["Configure with parsed options"]
    N --> O["CDFile.fileWithContentsOfFile"]
    O --> P["classDump.loadFile"]
    P --> Q["classDump.processObjectiveCData"]
    Q --> R["classDump.registerTypes"]
    R --> S{"Output mode?"}
    
    S -->|Method search| T["CDFindMethodVisitor"]
    S -->|Multiple headers| U["CDMultiFileVisitor"]
    S -->|Standard output| V["CDClassDumpVisitor"]
    
    T --> W["classDump.recursivelyVisit"]
    U --> W
    V --> W
    W --> X["exit(0)"]
```

Sources: [class-dump.m:61-336]()

### Option Parsing Structure

The CLI uses a two-tiered approach with both short single-character options and long descriptive options. Custom option constants are defined for options that don't have short equivalents.

```mermaid
graph LR
    A["getopt_long()"] --> B["Short options<br/>-a, -A, -C, etc."]
    A --> C["Long options<br/>--arch, --list-arches, etc."]
    A --> D["Custom constants<br/>CD_OPT_ARCH, CD_OPT_SDK_IOS"]
    
    B --> E["Switch statement<br/>case processing"]
    C --> E
    D --> E
    
    E --> F["CDClassDump configuration"]
    E --> G["Local variables<br/>searchString, outputPath"]
    E --> H["Boolean flags<br/>shouldGenerateSeparateHeaders"]
```

Sources: [class-dump.m:53-96](), [class-dump.m:105-236]()

## Available Options

The command line interface provides extensive configuration options organized into several categories:

### Display and Formatting Options

| Short | Long | Description | CDClassDump Property |
|-------|------|-------------|---------------------|
| `-a` | `--show-ivar-offsets` | Show instance variable offsets | `shouldShowIvarOffsets` |
| `-A` | `--show-imp-addr` | Show implementation addresses | `shouldShowMethodAddresses` |
| `-t` | `--suppress-header` | Suppress header in output | `shouldShowHeader = NO` |
| `-s` | `--sort` | Sort classes and categories by name | `shouldSortClasses` |
| `-S` | `--sort-methods` | Sort methods by name | `shouldSortMethods` |
| `-I` | `--sort-by-inheritance` | Sort by inheritance hierarchy | `shouldSortClassesByInheritance` |

### Filtering and Search Options

| Short | Long | Description | Implementation |
|-------|------|-------------|----------------|
| `-C` | `--match` | Filter classes by regular expression | `regularExpression` property |
| `-f` | `--find` | Find string in method names | `CDFindMethodVisitor` |
| | `--hide` | Hide specific sections (structures, protocols, all) | `hiddenSections` set |

### Architecture and File Options

| Short | Long | Description | Processing |
|-------|------|-------------|-----------|
| | `--arch` | Choose specific architecture | `targetArch` selection |
| | `--list-arches` | List available architectures | Architecture enumeration |
| `-r` | `--recursive` | Recursively expand frameworks | `shouldProcessRecursively` |

### Output Generation Options

| Short | Long | Description | Visitor Class |
|-------|------|-------------|---------------|
| `-H` | `--generate-multiple-files` | Generate separate header files | `CDMultiFileVisitor` |
| `-o` | `--output-dir` | Specify output directory | Used with `-H` option |

### SDK and Environment Options

| Short | Long | Description | Configuration |
|-------|------|-------------|---------------|
| | `--sdk-ios` | Specify iOS SDK version | Constructs iOS SDK path |
| | `--sdk-mac` | Specify macOS SDK version | Constructs macOS SDK path |
| | `--sdk-root` | Specify full SDK root path | Direct SDK path setting |

Sources: [class-dump.m:23-51](), [class-dump.m:76-96]()

## Configuration Mapping

The CLI options directly configure the `CDClassDump` instance and control the selection of output visitors. This design separates presentation concerns from the core processing logic.

```mermaid
graph TD
    A["Command Line Options"] --> B["CDClassDump Configuration"]
    A --> C["Output Visitor Selection"]
    A --> D["Local Processing Variables"]
    
    B --> E["shouldShowIvarOffsets"]
    B --> F["shouldShowMethodAddresses"]
    B --> G["shouldSortClasses"]
    B --> H["shouldSortMethods"]
    B --> I["regularExpression"]
    B --> J["sdkRoot"]
    
    C --> K["CDFindMethodVisitor<br/>for method search"]
    C --> L["CDMultiFileVisitor<br/>for header generation"]
    C --> M["CDClassDumpVisitor<br/>for standard output"]
    
    D --> N["searchString"]
    D --> O["outputPath"]
    D --> P["targetArch"]
    D --> Q["hiddenSections"]
```

Sources: [class-dump.m:103-236](), [class-dump.m:313-330]()

## SDK Path Resolution

The CLI provides convenience options for specifying SDK paths for iOS and macOS development. The system attempts to locate SDKs in standard Xcode installation locations.

```mermaid
flowchart TD
    A["--sdk-ios <version>"] --> B{"Xcode.app exists?"}
    A2["--sdk-mac <version>"] --> B
    
    B -->|Yes| C["Applications/Xcode.app path"]
    B -->|No| D{"Developer directory exists?"}
    D -->|Yes| E["Developer/Platforms path"]
    D -->|No| F["No SDK path set"]
    
    C --> G["Set classDump.sdkRoot"]
    E --> G
    
    A3["--sdk-root <path>"] --> H["Direct path assignment"]
    H --> G
```

Sources: [class-dump.m:127-161]()

## Error Handling and Validation

The CLI implements comprehensive error handling for various failure scenarios including invalid arguments, missing files, and processing errors.

### Input Validation

| Error Condition | Detection | Response |
|----------------|-----------|----------|
| Unknown architecture | `CDArchFromName()` returns invalid | Print error, set error flag |
| Invalid regex pattern | `NSRegularExpression` creation fails | Print localized error |
| Missing input file | No arguments provided | Print usage, exit |
| Unreadable file | File permissions check | Descriptive error message |
| Invalid Mach-O file | `CDFile.fileWithContentsOfFile` returns nil | Format-specific error |

### File Processing Errors

```mermaid
flowchart TD
    A["File path validation"] --> B{"File exists?"}
    B -->|No| C["File does not exist error"]
    B -->|Yes| D{"File readable?"}
    D -->|No| E["Permission error"]
    D -->|Yes| F["CDFile.fileWithContentsOfFile"]
    F --> G{"Valid Mach-O?"}
    G -->|No| H["Invalid format error"]
    G -->|Yes| I["classDump.loadFile"]
    I --> J{"Load successful?"}
    J -->|No| K["Print localized error"]
    J -->|Yes| L["Continue processing"]
    
    C --> M["exit(1)"]
    E --> M
    H --> M
    K --> M
```

Sources: [class-dump.m:269-290](), [class-dump.m:305-309]()

## Output Mode Selection

The CLI selects different visitor implementations based on the combination of options provided. This design allows the same core processing logic to produce different output formats.

### Visitor Selection Logic

```mermaid
flowchart TD
    A["Option processing complete"] --> B{"searchString set?"}
    B -->|Yes| C["CDFindMethodVisitor"]
    C --> D["Search for methods matching string"]
    
    B -->|No| E{"shouldGenerateSeparateHeaders?"}
    E -->|Yes| F["CDMultiFileVisitor"]
    F --> G["Generate separate .h files"]
    
    E -->|No| H["CDClassDumpVisitor"]
    H --> I["Standard consolidated output"]
    
    D --> J["classDump.recursivelyVisit"]
    G --> J
    I --> J
```

Sources: [class-dump.m:313-330]()

The visitor pattern implementation allows each output mode to handle the same processed Objective-C data differently, providing flexibility in output formatting while maintaining consistent core processing. For detailed information about visitor implementations, see [Output Generation](#7).

---

