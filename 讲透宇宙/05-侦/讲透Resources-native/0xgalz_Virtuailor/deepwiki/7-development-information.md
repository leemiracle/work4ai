<!-- source: DeepWiki mcp.deepwiki.com · repo 0xgalz/Virtuailor · page 7 Development Information · fetched 2026-11-16 -->

# Development Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This page provides essential information for developers who want to contribute to, modify, or extend the Virtuailor codebase. It covers licensing terms, development environment setup, project organization, and contribution guidelines.

For information about the system architecture and component relationships, see [Architecture Overview](#3). For usage instructions and getting started with the tool, see [Getting Started](#2).

## Licensing

Virtuailor is released under the GNU General Public License Version 3 (GPL v3). This copyleft license ensures that the software remains free and open source, requiring any derivative works to be distributed under the same license terms.

### Key License Requirements

| Requirement | Description |
|------------|-------------|
| **Source Code Distribution** | Must provide source code when distributing the software |
| **License Preservation** | Must include GPL v3 license with any distribution |
| **Modification Notice** | Must clearly mark any changes made to the original code |
| **No Warranty** | Software is provided "as is" without warranty |
| **Patent Protection** | Includes protection against patent litigation |

### License Implications for Development

- All contributions to Virtuailor must be compatible with GPL v3
- Any plugins or extensions that link with Virtuailor code must also be GPL v3
- Commercial distribution is allowed but source code must be made available
- Private modifications do not require distribution, but public distribution does

**Sources:** [LICENSE:1-674]()

## Development Environment Setup

Virtuailor is designed as an IDAPython plugin, requiring specific development environment configurations to function properly.

### Required Dependencies

```mermaid
graph TB
    subgraph "Development Environment"
        IDA["IDA Pro 7.x+<br/>Primary Platform"]
        PYTHON["Python 2.7/3.x<br/>IDAPython Compatible"]
        OS["Windows/Linux/macOS<br/>IDA Supported OS"]
    end
    
    subgraph "IDA Pro APIs"
        IDC["idc Module<br/>Legacy API"]
        IDAAPI["idaapi Module<br/>Modern API"]
        IDAUTILS["idautils Module<br/>Utility Functions"]
    end
    
    subgraph "Core Virtuailor Files"
        MAIN["Main.py<br/>Entry Point"]
        VTADDR["vtableAddress.py<br/>Core Analysis"]
        GUI["GUI.py<br/>User Interface"]
        BPCOND["BPCond*.py<br/>Arch Handlers"]
    end
    
    IDA --> IDC
    IDA --> IDAAPI
    IDA --> IDAUTILS
    PYTHON --> MAIN
    
    MAIN --> VTADDR
    MAIN --> GUI
    MAIN --> BPCOND
    
    VTADDR --> IDAAPI
    GUI --> IDAAPI
    BPCOND --> IDAAPI
```

**Sources:** Based on system architecture diagrams and component analysis

### IDE Configuration

The project includes IDE-specific files that should be excluded from version control:

| File Pattern | Purpose |
|-------------|---------|
| `.idea/.name` | PyCharm/IntelliJ project name |
| `.idea/misc.xml` | Project interpreter settings |
| `.idea/modules.xml` | Module configuration |
| `.idea/vcs.xml` | Version control settings |
| `.idea/Virtuailor.iml` | Module definition file |
| `.idea/workspace.xml` | Workspace state (user-specific) |
| `*.pyc` | Compiled Python bytecode |

**Sources:** [.gitignore:2-9]()

## Project Organization

### File Structure and Responsibilities

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN[Main.py<br/>"Main orchestrator"]
        GUI[GUI.py<br/>"Address range selection"]
    end
    
    subgraph "Core Analysis"
        VTADDR[vtableAddress.py<br/>"Vtable detection engine"]
        ADDBP[AddBP.py<br/>"Breakpoint management"]
    end
    
    subgraph "Architecture Handlers"
        BPCOND32[BPCond.py<br/>"Intel x86 handler"]
        BPCOND64[BPCond64.py<br/>"Intel x64 handler"]
        BPCONDARM[BPCondAarch64.py<br/>"ARM64 handler"]
    end
    
    subgraph "Development Files"
        LICENSE[LICENSE<br/>"GPL v3 license"]
        GITIGNORE[.gitignore<br/>"VCS exclusions"]
        GITATTR[.gitattributes<br/>"Git settings"]
    end
    
    MAIN --> VTADDR
    MAIN --> GUI
    VTADDR --> ADDBP
    
    ADDBP -.-> BPCOND32
    ADDBP -.-> BPCOND64  
    ADDBP -.-> BPCONDARM
    
    style MAIN fill:#e1f5fe
    style VTADDR fill:#fff3e0
    style BPCOND64 fill:#e8f5e8
```

### Development Workflow Integration

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GIT as "Git Repository"
    participant IDA as "IDA Pro"
    participant FILES as "Project Files"
    
    DEV->>GIT: "git clone virtuailor"
    GIT->>FILES: "Download source files"
    
    Note over DEV,FILES: Development Setup
    DEV->>IDA: "Load IDAPython"
    DEV->>IDA: "exec(open('Main.py').read())"
    
    Note over DEV,FILES: Code Modification
    DEV->>FILES: "Edit .py files"
    DEV->>GIT: "git add/commit changes"
    
    Note over DEV,FILES: Testing
    IDA->>FILES: "Execute modified code"
    FILES->>IDA: "Update IDA database"
    
    Note over DEV,FILES: Version Control
    DEV->>GIT: "git push changes"
```

**Sources:** [.gitignore:1-10](), [.gitattributes:1-3]()

## Version Control Configuration

### Git Settings

The project is configured with specific git attributes for cross-platform compatibility:

- **Line Ending Normalization**: All text files use LF line endings automatically
- **Binary Detection**: Git automatically detects binary vs text files
- **IDE Exclusions**: Development environment files are excluded from tracking

### Excluded Development Artifacts

| Category | Files | Purpose |
|----------|-------|---------|
| **IDE Files** | `.idea/*` | PyCharm/IntelliJ IDEA configuration |
| **Python Cache** | `*.pyc` | Compiled Python bytecode |
| **Build Artifacts** | Build outputs | Generated files from build process |

**Sources:** [.gitignore:2-9](), [.gitattributes:1-2]()

## Contributing Guidelines

### Code Organization Principles

1. **Separation of Concerns**: Each module handles a specific aspect of vtable reconstruction
2. **Architecture Abstraction**: Platform-specific code isolated in separate handlers
3. **IDA Integration**: Consistent use of IDA Pro APIs across all modules
4. **Conditional Logic**: Runtime architecture detection for appropriate handler selection

### Module Dependency Rules

```mermaid
graph TD
    subgraph "Allowed Dependencies"
        MAIN[Main.py] --> VTADDR[vtableAddress.py]
        MAIN --> GUI[GUI.py] 
        MAIN --> ADDBP[AddBP.py]
        VTADDR --> ADDBP
        ADDBP --> HANDLERS[BPCond*.py]
    end
    
    subgraph "IDA Pro Integration Layer"
        IDC_MOD[idc]
        IDAAPI_MOD[idaapi]
        IDAUTILS_MOD[idautils]
    end
    
    MAIN --> IDC_MOD
    VTADDR --> IDAAPI_MOD
    GUI --> IDAUTILS_MOD
    HANDLERS --> IDAAPI_MOD
    
    style MAIN fill:#e1f5fe
    style HANDLERS fill:#e8f5e8
```

### Development Standards

| Aspect | Requirement |
|--------|------------|
| **License Compatibility** | All contributions must be GPL v3 compatible |
| **IDA Pro Versions** | Support IDA Pro 7.x and later |
| **Python Compatibility** | Code must work with IDAPython's Python version |
| **Architecture Support** | New architectures require separate BPCond handler |
| **Error Handling** | Robust error handling for IDA API failures |

**Sources:** System architecture analysis and licensing requirements

## Extension Development

### Adding New Architecture Support

To add support for a new CPU architecture:

1. **Create Architecture Handler**: Implement `BPCond<Architecture>.py` following existing patterns
2. **Update Architecture Detection**: Modify `vtableAddress.py` to detect the new architecture
3. **Template Integration**: Add architecture-specific breakpoint condition templates
4. **Register Resolution**: Implement architecture-specific register and memory access patterns

### Plugin Integration Points

| Integration Point | Module | Purpose |
|------------------|--------|---------|
| **Entry Point** | `Main.py` | Plugin initialization and workflow orchestration |
| **UI Extension** | `GUI.py` | Address range selection and user interaction |
| **Analysis Engine** | `vtableAddress.py` | Core vtable detection and analysis logic |
| **Breakpoint System** | `AddBP.py` | IDA debugger integration and breakpoint management |

**Sources:** Based on component relationship analysis and system architecture