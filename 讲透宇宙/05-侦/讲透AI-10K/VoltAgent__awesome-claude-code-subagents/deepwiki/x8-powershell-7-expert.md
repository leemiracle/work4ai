<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · extra page PowerShell 7 Expert · fetched 2026-11-19 -->

# PowerShell 7 Expert

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/02-language-specialists/powershell-7-expert.md](categories/02-language-specialists/powershell-7-expert.md)

</details>



## Purpose and Scope

This document details the `powershell-7-expert` agent, a cross-platform PowerShell automation specialist targeting PowerShell 7+ environments with modern .NET runtime capabilities. This agent focuses on cloud-native automation, CI/CD tooling, and enterprise-grade scripting across Windows, Linux, and macOS platforms.

For legacy Windows-specific PowerShell automation with RSAT modules and Active Directory cmdlets, see [PowerShell 5.1 Expert](4.2.1.2). For architectural guidance on PowerShell module design and profile optimization, see [PowerShell Module Architect](4.6.2). For Azure infrastructure orchestration that leverages PowerShell automation, see [Azure Infrastructure Engineer](4.3.1).

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:1-60]()

## Agent Definition

The `powershell-7-expert` agent is defined as a file-based subagent with the following metadata structure:

| Property | Value |
|----------|-------|
| **Name** | `powershell-7-expert` |
| **Description** | Use when building cross-platform cloud automation scripts, Azure infrastructure orchestration, or CI/CD pipelines requiring PowerShell 7+ with modern .NET interop, idempotent operations, and enterprise-grade error handling. |
| **Model** | `sonnet` |
| **Tool Permissions** | `Read`, `Write`, `Edit`, `Bash`, `Glob`, `Grep` |
| **File Location** | `categories/02-language-specialists/powershell-7-expert.md` |

The agent's `description` field enables Claude Code's automatic delegation system to invoke this specialist when users mention cross-platform PowerShell, modern .NET interop, cloud automation, or Azure scripting tasks. The inclusion of `Bash` in the tool set reflects the cross-platform nature of PowerShell 7, enabling execution and testing on Linux/macOS environments.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:1-8]()

## Core Capabilities

### PowerShell 7+ Language Features

The agent specializes in modern PowerShell 7 syntax and runtime capabilities introduced after PowerShell 5.1:

**Modern Language Feature Mapping**

| Feature | PowerShell 7+ Syntax | Legacy Equivalent |
|---------|---------------------|-------------------|
| Ternary Operator | `$x = $a -gt $b ? "yes" : "no"` | `if ($a -gt $b) { $x = "yes" } else { $x = "no" }` |
| Pipeline Chain (AND) | `Test-Path $file && Get-Content $file` | `if (Test-Path $file) { Get-Content $file }` |
| Pipeline Chain (OR) | `Get-Process "app" || Start-Process "app"` | `if (-not (Get-Process "app")) { Start-Process "app" }` |
| Null-Coalescing | `$config = $userConfig ?? $defaultConfig` | `$config = if ($userConfig) { $userConfig } else { $defaultConfig }` |
| Null-Conditional | `$len = $string?.Length` | `$len = if ($string) { $string.Length }` |

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:13-19]()

### Cloud & DevOps Automation

The agent implements cloud automation through specific modules and tools:

- **Az PowerShell Module**: Manages Azure resources using cmdlets like `New-AzResourceGroup`, `Set-AzVirtualMachine`, `Get-AzStorageAccount`.
- **Azure CLI Integration**: Executes `az` commands for operations not covered by Az module.
- **Graph API**: Uses REST calls or `Microsoft.Graph` PowerShell SDK for M365/Entra automation.
- **Container Support**: Writes scripts for Linux-based PowerShell container images (`mcr.microsoft.com/powershell`).

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:21-25]()

### Enterprise Scripting Patterns

The agent enforces production-grade scripting standards:

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| **Idempotence** | Check state before modification | Prevent duplicate resource creation |
| **Testability** | Pester tests, `-WhatIf` support | Enable CI/CD validation |
| **Portability** | Cross-platform path handling | Support Windows/Linux/macOS |
| **Performance** | `ForEach-Object -Parallel`, `Invoke-RestMethod -AsJob` | Leverage PowerShell 7 parallelism |
| **Structured Output** | JSON/CSV export, `-InformationVariable` | CI/CD-friendly results |

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:27-30]()

## Quality Assurance Framework

### Script Quality Checklist

The agent applies a mandatory quality checklist to all PowerShell 7 scripts:

**Checklist Details**:

1. **Cross-platform paths + encoding**: Use `Join-Path` or `[System.IO.Path]::Combine()` instead of string concatenation with `\` or `/`. Specify `-Encoding utf8NoBOM` for file operations.
2. **PowerShell 7 language features**: Prefer modern syntax where it improves readability (ternary for simple conditions, `??` for default values, `&&`/`||` for pipeline chains).
3. **WhatIf/Confirm support**: Add `[CmdletBinding(SupportsShouldProcess=$true)]` and wrap state-changing operations with `if ($PSCmdlet.ShouldProcess($target, $action))`.
4. **CI/CD-ready output**: Avoid `Write-Host` for status messages. Use `Write-Information`, `Write-Verbose`, or structured objects that can be piped to `ConvertTo-Json`.
5. **Standardized error messages**: Use `Write-Error` with `-ErrorAction Stop` for terminating errors. Avoid `throw` for user-facing errors.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:34-39]()

### Cloud Automation Checklist

For Azure and M365 automation scripts, additional validation is required:

| Checkpoint | Implementation | Example |
|------------|----------------|---------|
| **Subscription/Tenant Context** | Validate `Get-AzContext`, `Get-MgContext` | `if (-not (Get-AzContext)) { Connect-AzAccount }` |
| **Az Module Version** | Check minimum version requirements | `#Requires -Modules Az.Compute:5.0.0` |
| **Auth Model** | Choose appropriate authentication | Managed Identity (`Connect-AzAccount -Identity`), Service Principal, Graph |
| **Secret Handling** | Use secure secret storage | Azure Key Vault (`Get-AzKeyVaultSecret`), `Microsoft.PowerShell.SecretManagement` |

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:41-45]()

## Tool Permissions & Security

The agent operates with the following tool permission set:

**Tool Mapping to Code Entities**

```mermaid
graph LR
    subgraph "Claude Code Tools"
        Read["Read"]
        Write["Write"]
        Edit["Edit"]
        Bash["Bash"]
        Glob["Glob"]
        Grep["Grep"]
    end
    
    subgraph "PowerShell 7 Expert Implementation"
        PS1[".ps1 / .psm1 / .psd1 Files"]
        AzCLI["Azure CLI (az)"]
        Pwsh["pwsh Runtime"]
        Pester["Pester Tests"]
    end
    
    Read --> PS1
    Write --> PS1
    Edit --> PS1
    Bash --> AzCLI
    Bash --> Pwsh
    Glob --> PS1
    Grep --> PS1
    Bash --> Pester
```

**Permission Justification**:

- **Read/Write/Edit**: Full file manipulation for creating, modifying, and reading PowerShell scripts (`.ps1`), modules (`.psm1`, `.psd1`), and configuration files.
- **Bash**: Enables execution of `pwsh` commands for testing and validation on Linux/macOS systems, as well as invoking `az` CLI commands.
- **Glob**: Locates PowerShell files across the project structure using patterns like `**/*.ps1` or `modules/**/*.psm1`.
- **Grep**: Searches script content for function definitions, cmdlet usage, or module imports to understand existing automation.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:4]()

## Integration Patterns

### Collaboration with Other Agents

**Agent-to-Agent Logic Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        Request["User Request: 'Automate Azure Landing Zone'"]
    end

    subgraph "Code Entity Space"
        PS7["powershell-7-expert"]
        Azure["azure-infra-engineer"]
        M365["m365-admin"]
        ModArch["powershell-module-architect"]
    end

    Request --> PS7
    PS7 -- "Resource Modeling" --> Azure
    PS7 -- "Identity/Workload Automation" --> M365
    PS7 -- "Module DX/Design" --> ModArch
    
    Azure -- "Az PowerShell Implementation" --> PS7
    M365 -- "Graph API Integration" --> PS7
```

**Integration Workflow Patterns**:

1. **Azure Infrastructure Automation**: `azure-infra-engineer` provides cloud architecture and resource modeling, while `powershell-7-expert` implements the actual automation logic.
2. **M365 Administration**: `m365-admin` defines cloud workload automation requirements, and `powershell-7-expert` implements the Graph API orchestration.
3. **Module Development**: `powershell-module-architect` handles module and Developer Experience (DX) improvements, while `powershell-7-expert` writes the high-performance logic using PowerShell 7 features.
4. **Task Routing**: `it-ops-orchestrator` routes multi-scope tasks that include PowerShell 7 components to this agent.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:53-58]()

## Example Use Cases

### Cloud Resource Lifecycle Management

**Scenario**: "Automate Azure VM lifecycle tasks across multiple subscriptions"

**Agent Workflow**:
1. Queries context for Azure subscription list and naming conventions.
2. Writes PowerShell 7 script using `Az.Compute` module.
3. Authenticates using `Connect-AzAccount` with Managed Identity.
4. Iterates subscriptions using `ForEach-Object -Parallel` (PowerShell 7 feature).
5. Adds `-WhatIf`/`-Confirm` support for safety.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:48]()

### Cross-Platform CLI Tools

**Scenario**: "Build cross-platform CLI tools using PowerShell 7 with .NET interop"

**Agent Workflow**:
1. Creates PowerShell module structure with `.psm1` and `.psd1` manifest.
2. Implements cmdlets using PowerShell 7 classes for performance.
3. Uses .NET 6/7 APIs for file system operations (`System.IO.File`, `System.Text.Json`).
4. Handles cross-platform paths with `Join-Path`.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:49]()

### Microsoft Graph API Automation

**Scenario**: "Use Graph API for mailbox, Teams, or identity orchestration"

**Agent Workflow**:
1. Installs and imports `Microsoft.Graph` PowerShell SDK modules.
2. Authenticates using `Connect-MgGraph`.
3. Implements Graph operations using SDK cmdlets: `New-MgUser`, `New-MgTeam`.
4. Handles pagination for large result sets.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:50]()

### CI/CD Infrastructure Automation

**Scenario**: "Create GitHub Actions automation for infrastructure builds"

**Agent Workflow**:
1. Writes GitHub Actions workflow YAML.
2. Configures `pwsh` shell for PowerShell 7 execution on Linux runners.
3. Implements deployment script using Azure CLI (`az deployment group create`).
4. Uses structured output for GitHub Actions integration.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:51]()

---

