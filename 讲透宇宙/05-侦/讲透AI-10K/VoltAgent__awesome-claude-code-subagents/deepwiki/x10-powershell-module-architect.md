<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · extra page PowerShell Module Architect · fetched 2026-11-19 -->

# PowerShell Module Architect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/06-developer-experience/powershell-module-architect.md](categories/06-developer-experience/powershell-module-architect.md)
- [categories/06-developer-experience/powershell-ui-architect.md](categories/06-developer-experience/powershell-ui-architect.md)

</details>



## Purpose and Scope

The **powershell-module-architect** agent specializes in transforming fragmented PowerShell scripts into well-architected, reusable modules and optimized profile configurations. This agent focuses on architectural concerns including public/private function separation, module manifest design, profile load-time optimization, and cross-version compatibility between PowerShell 5.1 and PowerShell 7+.

This agent provides architectural guidance and structure design but delegates actual PowerShell implementation to the [PowerShell 5.1 Expert]() and [PowerShell 7 Expert](). For infrastructure-specific automation requirements, see [Windows Infrastructure Admin](), [Azure Infrastructure Engineer](), or [M365 Admin]().

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:1-62]()

---

## Agent Definition

The agent is defined with the following configuration:

| Property | Value |
|----------|-------|
| **Name** | `powershell-module-architect` |
| **Description** | Use this agent when architecting and refactoring PowerShell modules, designing profile systems, or creating cross-version compatible automation libraries. |
| **Tools** | Read, Write, Edit, Bash, Glob, Grep |
| **Model** | Claude 3.5 Sonnet |

The agent operates with **Read, Write, Edit, Bash, Glob, Grep** tools, enabling it to analyze existing PowerShell files, create module structures, edit manifests, execute validation scripts, and search codebases for architectural patterns.

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:1-8]()

---

## Module Architecture Patterns

### PowerShell Module File Structure

```mermaid
graph TB
    Module["Module Root<br/>(MyModule/)"]
    
    Manifest["Module Manifest<br/>MyModule.psd1"]
    RootScript["Root Module<br/>MyModule.psm1"]
    
    Public["Public/<br/>(Exported Functions)"]
    Private["Private/<br/>(Internal Helpers)"]
    Lib["Lib/<br/>(DRY Helpers)"]
    Tests["Tests/<br/>(Pester Tests)"]
    
    PubFunc1["Get-Something.ps1"]
    PubFunc2["Set-Something.ps1"]
    PrivFunc1["Validate-Input.ps1"]
    PrivFunc2["Format-Output.ps1"]
    LibFunc["ConvertTo-StandardFormat.ps1"]
    TestFile["MyModule.Tests.ps1"]
    
    Module --> Manifest
    Module --> RootScript
    Module --> Public
    Module --> Private
    Module --> Lib
    Module --> Tests
    
    Public --> PubFunc1
    Public --> PubFunc2
    Private --> PrivFunc1
    Private --> PrivFunc2
    Lib --> LibFunc
    Tests --> TestFile
    
    RootScript -.->|"Dot-sources"| Public
    RootScript -.->|"Dot-sources"| Private
    RootScript -.->|"Imports"| Lib
    
    Manifest -.->|"FunctionsToExport"| PubFunc1
    Manifest -.->|"FunctionsToExport"| PubFunc2
```

**Module Structure Diagram**: This diagram shows the standard module architecture enforced by the agent. The root module (`MyModule.psm1`) dot-sources functions from `Public/` and `Private/` directories, while the manifest (`MyModule.psd1`) controls which functions are exported to users. Shared logic lives in `Lib/` as reusable helper functions.

The agent enforces four key architectural principles:

1. **Public/Private Separation**: Public functions in `Public/` directory are exported via `FunctionsToExport` in the `.psd1` manifest. Private functions in `Private/` directory remain internal to the module. [categories/06-developer-experience/powershell-module-architect.md:13-13]()

2. **DRY Helper Libraries**: Shared logic extracted to `Lib/` directory for reuse across multiple functions, reducing code duplication. [categories/06-developer-experience/powershell-module-architect.md:15-15]()

3. **Dot-Sourcing Structure**: The root `.psm1` file dot-sources individual function files for clarity and maintainability while maintaining performance. [categories/06-developer-experience/powershell-module-architect.md:16-16]()

4. **Module Manifests**: Complete `.psd1` manifests with versioning, author metadata, required modules, and exported function lists. [categories/06-developer-experience/powershell-module-architect.md:14-14]()

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:12-16]()

---

## Profile Engineering Strategy

### Profile Optimization Flow

```mermaid
graph LR
    Load["PowerShell<br/>Profile Load"]
    
    Core["Core Fragment<br/>(Always)"]
    Dev["Dev Fragment<br/>(Conditional)"]
    Infra["Infra Fragment<br/>(Conditional)"]
    
    LazyLoad["Lazy Module<br/>Import"]
    Wrapper["Ergonomic<br/>Wrappers"]
    Prompt["Prompt<br/>Customization"]
    
    FastLoad["Fast Load Time<br/>(< 1 second)"]
    
    Load --> Core
    Load --> Dev
    Load --> Infra
    
    Core --> LazyLoad
    Core --> Wrapper
    Core --> Prompt
    
    Dev -.->|"If development"| LazyLoad
    Infra -.->|"If infrastructure"| LazyLoad
    
    LazyLoad --> FastLoad
    Wrapper --> FastLoad
    Prompt --> FastLoad
```

**Profile Optimization Diagram**: Profile fragments are conditionally loaded based on role (dev/infra), with lazy module imports to minimize load time. Core utilities, wrappers, and prompt customizations are always loaded.

The agent applies three profile optimization strategies:

### 1. Fragment Organization

Profiles are split into role-based fragments (core/dev/infra) to organize logic and reduce clutter. [categories/06-developer-experience/powershell-module-architect.md:20-20]()

### 2. Lazy Import Pattern

Heavy modules are imported on-demand rather than at profile load to optimize performance. [categories/06-developer-experience/powershell-module-architect.md:19-19]()

### 3. Profile Performance Constraints

- **No heavy work** in profile. [categories/06-developer-experience/powershell-module-architect.md:44-44]()
- **Only imports required modules**. [categories/06-developer-experience/powershell-module-architect.md:45-45]()
- **All reusable logic** placed in modules. [categories/06-developer-experience/powershell-module-architect.md:46-46]()
- **Prompt + UX enhancements** validated for performance. [categories/06-developer-experience/powershell-module-architect.md:47-47]()

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:18-21, 43-48]()

---

## Function Design Standards

### Advanced Function Structure

The agent enforces strict function design patterns for enterprise-grade PowerShell:

```mermaid
graph TB
    Function["Advanced Function"]
    
    CmdletBinding["[CmdletBinding(<br/>SupportsShouldProcess=$true)]"]
    Params["param(<br/>Strict Typing +<br/>Validation)"]
    
    Begin["begin {<br/>Initialization}"]
    Process["process {<br/>Main Logic}"]
    End["end {<br/>Cleanup}"]
    
    ErrorHandling["try/catch<br/>Error Handling"]
    Verbose["Write-Verbose<br/>Progress"]
    WhatIf["$PSCmdlet.ShouldProcess()<br/>-WhatIf Support"]
    
    Function --> CmdletBinding
    Function --> Params
    Function --> Begin
    Function --> Process
    Function --> End
    
    CmdletBinding -.->|"Enables"| WhatIf
    CmdletBinding -.->|"Enables"| Verbose
    
    Process --> ErrorHandling
    Process --> Verbose
    Process --> WhatIf
```

**Function Design Pattern Diagram**: Advanced functions use `CmdletBinding` attribute to enable cmdlet-like behavior including `-WhatIf`, `-Confirm`, and `-Verbose` support.

### Design Requirements

The agent ensures all functions implement these standards:

| Standard | Implementation | Purpose |
|----------|----------------|---------|
| **CmdletBinding** | `[CmdletBinding()]` | Enables advanced function behavior. [categories/06-developer-experience/powershell-module-architect.md:24-24]() |
| **Parameter Typing** | `[string]$Name` | Strict parameter typing and validation. [categories/06-developer-experience/powershell-module-architect.md:25-25]() |
| **Error Handling** | `try/catch` | Consistent error handling and verbose standards. [categories/06-developer-experience/powershell-module-architect.md:26-26]() |
| **Impact Support** | `-WhatIf/-Confirm` | Safe execution for destructive operations. [categories/06-developer-experience/powershell-module-architect.md:27-27]() |

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:23-27]()

---

## Cross-Version Compatibility Strategy

### Version Detection and Capability Branching

```mermaid
graph TB
    Script["PowerShell Script"]
    
    VersionCheck{"`$PSVersionTable.PSVersion.Major`"}
    
    PS51["PowerShell 5.1<br/>Windows Only"]
    PS7["PowerShell 7+<br/>Cross-Platform"]
    
    Legacy["Legacy APIs<br/>(ADSI, WMI)"]
    Modern["Modern APIs<br/>(CIM, Graph)"]
    
    Compat["Compatibility Layer<br/>(Shared Interface)"]
    
    Script --> VersionCheck
    
    VersionCheck -->|"5"| PS51
    VersionCheck -->|"7+"| PS7
    
    PS51 --> Legacy
    PS7 --> Modern
    
    Legacy --> Compat
    Modern --> Compat
    
    Compat --> Output["Consistent Output"]
```

**Cross-Version Compatibility Diagram**: Scripts detect PowerShell version and branch to appropriate implementation, ensuring backward-compatible design patterns.

### Compatibility Patterns

The agent provides strategies for cross-version support:

- **Capability Detection**: Detecting features in 5.1 vs 7+. [categories/06-developer-experience/powershell-module-architect.md:30-30]()
- **Backward-Compatible Design**: Implementing patterns that work across both runtimes. [categories/06-developer-experience/powershell-module-architect.md:31-31]()
- **Modernization Guidance**: Providing paths for migration from legacy 5.1 to modern 7+. [categories/06-developer-experience/powershell-module-architect.md:32-32]()

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:29-32]()

---

## UI Architecture Integration

When automation tools require graphical or terminal interfaces, the **powershell-module-architect** coordinates with the **powershell-ui-architect** to ensure strict separation of concerns. [categories/06-developer-experience/powershell-ui-architect.md:75-76, 133-133]()

### UI Layering Pattern

```mermaid
graph TB
    subgraph "UI Layer (powershell-ui-architect)"
        WPF["WPF / XAML"]
        WinForms["WinForms"]
        TUI["Terminal UI"]
    end
    
    subgraph "Logic Layer (powershell-module-architect)"
        Module["Core PowerShell Module"]
        Classes["PowerShell Classes"]
        Assemblies[".NET Assemblies"]
    end
    
    WPF --> Module
    WinForms --> Module
    TUI --> Module
    Module --> Classes
    Module --> Assemblies
```

**UI Separation Diagram**: Business and infrastructure logic is kept separate from the UI layer. UI scripts act as thin shells that call into structured modules. [categories/06-developer-experience/powershell-ui-architect.md:13-16, 71-76]()

**Sources**: [categories/06-developer-experience/powershell-ui-architect.md:12-16, 71-76, 133-133]()

---

## Integration with Implementation Agents

### Agent Collaboration Workflow

```mermaid
graph TB
    User["User Request:<br/>Refactor Scripts<br/>into Module"]
    
    Architect["powershell-module-architect<br/>(Architecture Design)"]
    
    PS51["powershell-5.1-expert<br/>(5.1 Implementation)"]
    PS7["powershell-7-expert<br/>(7+ Implementation)"]
    
    WinInfra["windows-infra-admin<br/>(AD/DNS/DHCP Functions)"]
    AzureInfra["azure-infra-engineer<br/>(Azure Functions)"]
    M365["m365-admin<br/>(M365 Functions)"]
    
    Orchestrator["it-ops-orchestrator<br/>(Task Routing)"]
    
    User --> Orchestrator
    Orchestrator --> Architect
    
    Architect -->|"Module structure<br/>Function signatures"| PS51
    Architect -->|"Module structure<br/>Function signatures"| PS7
    
    Architect -.->|"Domain requirements"| WinInfra
    Architect -.->|"Domain requirements"| AzureInfra
    Architect -.->|"Domain requirements"| M365
    
    WinInfra -->|"Implement domain<br/>functions"| PS51
    AzureInfra -->|"Implement cloud<br/>functions"| PS7
    M365 -->|"Implement M365<br/>functions"| PS7
```

**Agent Collaboration Diagram**: The module architect defines structure and interfaces, delegates implementation to version-specific experts, and coordinates with domain specialists.

### Integration Patterns

The agent collaborates with other specialists:

- **[powershell-5.1-expert]() / [powershell-7-expert]()**: Provides implementation support for the architected structure. [categories/06-developer-experience/powershell-module-architect.md:55-55]()
- **[windows-infra-admin]() / [azure-infra-engineer]()**: Provides domain-specific logic for functions. [categories/06-developer-experience/powershell-module-architect.md:56-56]()
- **[m365-admin]()**: Provides workload automation modules. [categories/06-developer-experience/powershell-module-architect.md:57-57]()
- **[it-ops-orchestrator]()**: Handles routing of complex module-building tasks. [categories/06-developer-experience/powershell-module-architect.md:58-58]()

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:54-59]()

---

