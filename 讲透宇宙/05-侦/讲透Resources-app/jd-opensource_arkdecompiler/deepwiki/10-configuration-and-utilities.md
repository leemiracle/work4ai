<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/arkdecompiler · page 10 Configuration and Utilities · fetched 2026-11-16 -->

# Configuration and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scripts/intrinsic_list.txt](scripts/intrinsic_list.txt)
- [scripts/removebc.py](scripts/removebc.py)

</details>



This document covers various configuration files, development scripts, and reference utilities that support the arkdecompiler development and build process. These components facilitate development workflow, debugging, and provide reference materials for the decompilation system.

For information about the main decompilation pipeline, see [Core Decompilation System](#3). For build system configuration, see [Build System](#7).

## Git Configuration

The project uses standard Git configuration to manage version control and exclude build artifacts from tracking.

### Ignored Files and Directories

The `.gitignore` file specifies patterns for files that should not be tracked by Git:

| Pattern | Purpose |
|---------|---------|
| `repos/*` | External repository checkouts |
| `logs/*` | Debug and analysis log files |
| `out/*` | Build output directory |
| `*.abc` | Panda bytecode files (input files) |
| `*.ts` | TypeScript output files (generated) |
| `*.log`, `*.o`, `*.xml` | Build and debug artifacts |
| `*.pa`, `*.ast`, `*.swp` | Intermediate files |
| `.vscode` | IDE configuration |

This configuration ensures that generated files, build artifacts, and temporary files are excluded from version control while preserving source code and essential configuration.

**Development Workflow Integration**

```mermaid
graph LR
    DEV["Developer"] --> EDIT["Edit Source"]
    EDIT --> BUILD["Build Process"]
    BUILD --> OUT["out/ directory"]
    BUILD --> LOGS["logs/ directory"]
    BUILD --> ABC["*.abc files"]
    BUILD --> TS["*.ts files"]
    
    GITIGNORE[".gitignore"] --> OUT
    GITIGNORE --> LOGS
    GITIGNORE --> ABC
    GITIGNORE --> TS
    
    EDIT --> GIT["Git Tracking"]
    GIT -.-> GITIGNORE
    
    style GITIGNORE fill:#f9f9f9
    style GIT fill:#e1f5fe
```

Sources: [.gitignore:1-14]()

## Development Scripts

The `scripts/` directory contains utility scripts that support development and debugging workflows.

### Bytecode Cleaner Script

The `removebc.py` script provides functionality to clean up intermediate representation (IR) dump files by removing bytecode annotations.

**Script Configuration**

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `-f, --file` | `logs/func_main_0:(any,any,any).ir` | Target file to process |

**Processing Logic**

The script implements a simple line-by-line processor that:
1. Locates `bc:` markers in each line [scripts/removebc.py:10]()
2. Truncates content after the marker [scripts/removebc.py:12]()
3. Strips trailing whitespace [scripts/removebc.py:13]()
4. Overwrites the original file with cleaned content [scripts/removebc.py:16]()

**Usage in Development Workflow**

```mermaid
graph TB
    DECOMPILE["Decompilation Process"] --> IRGEN["IR Generation"]
    IRGEN --> LOGFILE["logs/func_main_0:(any,any,any).ir"]
    LOGFILE --> BCDATA["IR + Bytecode Annotations"]
    
    BCDATA --> REMOVEBC["removebc.py"]
    REMOVEBC --> CLEANED["Clean IR File"]
    
    CLEANED --> ANALYSIS["Manual Analysis"]
    CLEANED --> DEBUG["Debug Inspection"]
    
    style REMOVEBC fill:#fff3e0
    style LOGFILE fill:#f9f9f9
```

This utility is particularly useful during development when developers need to examine IR representations without the verbosity of bytecode annotations cluttering the output.

Sources: [scripts/removebc.py:1-35]()

## Reference Files

The project includes reference files that serve as authoritative lists and mappings for the decompilation process.

### Intrinsic Operations Reference

The `intrinsic_list.txt` file contains a comprehensive enumeration of all supported bytecode intrinsic operations.

**Intrinsic Categories**

The 327 intrinsic operations are organized into functional categories:

| Category | Examples | Count Range |
|----------|----------|-------------|
| Literals | `LDUNDEFINED`, `LDNULL`, `LDTRUE` | ~10 operations |
| Object Creation | `CREATEEMPTYOBJECT`, `CREATEEMPTYARRAY_IMM8` | ~15 operations |
| Arithmetic | `ADD2_IMM8_V8`, `MUL2_IMM8_V8`, `DIV2_IMM8_V8` | ~20 operations |
| Comparison | `EQ_IMM8_V8`, `LESS_IMM8_V8`, `GREATER_IMM8_V8` | ~15 operations |
| Function Calls | `CALLARG0_IMM8`, `CALLTHIS1_IMM8_V8_V8` | ~25 operations |
| Property Access | `LDOBJBYNAME_IMM8_ID16`, `STOBJBYNAME_IMM8_ID16_V8` | ~30 operations |
| Control Flow | `JMP_IMM8`, `JEQZ_IMM8`, `JNEZ_IMM8` | ~25 operations |
| Wide Instructions | `WIDE_*` prefixed operations | ~30 operations |
| Runtime Calls | `CALLRUNTIME_*` prefixed operations | ~50 operations |
| Deprecated | `DEPRECATED_*` prefixed operations | ~50 operations |

**Integration with Decompilation System**

```mermaid
graph TB
    INTLIST["intrinsic_list.txt"] --> ASTGEN["AstGen System"]
    
    subgraph "Intrinsic Processing"
        VISITECMA["VisitEcma Function"]
        SWITCH["Giant Switch Statement"]
        HANDLERS["Specific Handlers"]
    end
    
    ASTGEN --> VISITECMA
    VISITECMA --> SWITCH
    SWITCH --> HANDLERS
    
    subgraph "Example Mappings"
        LDTRUE["LDTRUE"] --> BOOLLIT["BooleanLiteral(true)"]
        ADD2["ADD2_IMM8_V8"] --> BINEXPR["BinaryExpression(+)"]
        CALLARG0["CALLARG0_IMM8"] --> CALLEXP["CallExpression"]
    end
    
    HANDLERS --> LDTRUE
    HANDLERS --> ADD2
    HANDLERS --> CALLARG0
    
    style INTLIST fill:#f9f9f9
    style VISITECMA fill:#e8f5e8
```

This reference file serves as the authoritative source for understanding which bytecode operations the decompiler must handle and provides a checklist for implementation completeness.

Sources: [scripts/intrinsic_list.txt:1-327]()

## Configuration Integration

These configuration and utility components integrate into the broader arkdecompiler ecosystem to support development, testing, and maintenance workflows.

**Overall Configuration Architecture**

```mermaid
graph TB
    subgraph "Version Control"
        GITIGNORE[".gitignore"]
        GITREPO["Git Repository"]
    end
    
    subgraph "Development Tools"
        REMOVEBC["removebc.py"]
        LOGS["logs/ directory"]
    end
    
    subgraph "Reference Data"
        INTRINSICS["intrinsic_list.txt"]
        ASTGEN_IMPL["AstGen Implementation"]
    end
    
    subgraph "Build System"
        BUILDSYS["Build Configuration"]
        ARTIFACTS["Build Artifacts"]
    end
    
    GITIGNORE --> LOGS
    GITIGNORE --> ARTIFACTS
    
    REMOVEBC --> LOGS
    
    INTRINSICS --> ASTGEN_IMPL
    
    BUILDSYS --> ARTIFACTS
    
    style GITIGNORE fill:#f9f9f9
    style REMOVEBC fill:#fff3e0
    style INTRINSICS fill:#e8f5e8
```

The configuration and utilities work together to maintain a clean development environment, provide debugging capabilities, and ensure comprehensive coverage of bytecode operations during decompilation.

Sources: [.gitignore:1-14](), [scripts/removebc.py:1-35](), [scripts/intrinsic_list.txt:1-327]()