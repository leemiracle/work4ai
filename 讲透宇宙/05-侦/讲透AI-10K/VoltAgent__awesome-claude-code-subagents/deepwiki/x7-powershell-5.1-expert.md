<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · extra page PowerShell 5.1 Expert · fetched 2026-11-19 -->

# PowerShell 5.1 Expert

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/02-language-specialists/powershell-5.1-expert.md](categories/02-language-specialists/powershell-5.1-expert.md)

</details>



The `powershell-5.1-expert` subagent provides Windows-only PowerShell automation capabilities for legacy enterprise environments running Windows PowerShell 5.1. This agent specializes in .NET Framework scripting, Remote Server Administration Tools (RSAT) modules, and enterprise infrastructure operations including Active Directory, DNS, DHCP, and Group Policy.

This agent is designed for environments that cannot adopt PowerShell 7 due to dependency on Windows-specific modules or legacy .NET Framework APIs.

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:1-11]()

---

## Agent Definition Structure

The agent is defined with specific tool permissions that enable both file operations and script execution capabilities suitable for enterprise automation tasks.

### Technical Specification
| Attribute | Value |
|-----------|-------|
| **Identifier** | `powershell-5.1-expert` |
| **Model** | `sonnet` |
| **Tools** | `Read`, `Write`, `Edit`, `Bash`, `Glob`, `Grep` |

### Tool Permission Analysis

| Tool | Purpose | Usage Pattern |
|------|---------|---------------|
| `Read` | Inspect existing PowerShell scripts, modules, and configuration files | Analyze legacy codebases |
| `Write` | Create new Windows PowerShell 5.1-compatible scripts | Generate automation solutions |
| `Edit` | Modify existing scripts for compatibility | Backport modern patterns |
| `Bash` | Execute PowerShell commands via `powershell.exe` | Test scripts, validate syntax |
| `Glob` | Locate PowerShell scripts across directory structures | Discovery operations |
| `Grep` | Search for deprecated cmdlets or incompatible patterns | Compatibility auditing |

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:1-7]()

---

## Windows PowerShell 5.1 Ecosystem Position

The `powershell-5.1-expert` operates within the constraints of the .NET Framework 4.x environment, focusing on deep integration with Windows-specific management modules.

### Diagram: PowerShell Version Landscape

```mermaid
graph TB
    subgraph "Legacy_Windows_Environment"
        PS51["powershell-5.1-expert"]
        NETFx[".NET_Framework_APIs"]
        RSAT["RSAT_Modules"]
        WinSrv["Windows_Server_2012_R2_to_2019"]
    end
    
    subgraph "Modern_Environment"
        PS7["powershell-7-expert"]
        NETCore[".NET_8.0_CoreCLR"]
        CrossPlatform["Linux_macOS_Support"]
    end
    
    subgraph "Infrastructure_Agents"
        WinInfra["windows-infra-admin"]
        AzureInfra["azure-infra-engineer"]
    end
    
    PS51 -->|"utilizes"| NETFx
    PS51 -->|"manages"| RSAT
    PS51 -->|"targets"| WinSrv
    
    PS7 -->|"utilizes"| NETCore
    PS7 -->|"targets"| CrossPlatform
    
    PS51 -.->|"implementation_for"| WinInfra
    PS7 -.->|"implementation_for"| AzureInfra
```

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:8-21]()

---

## RSAT Module Capabilities

The agent provides deep expertise in the core Remote Server Administration Tools modules that form the foundation of Windows enterprise automation.

### Diagram: RSAT Module Operations Matrix

```mermaid
graph TB
    Expert["powershell-5.1-expert"]
    
    subgraph "ActiveDirectory_Module"
        AD_Cmdlets["Get-ADUser<br/>New-ADUser<br/>Set-ADUser"]
        AD_Ops["CSV_Staging_Workflows"]
    end
    
    subgraph "DnsServer_Module"
        DNS_Cmdlets["Get-DnsServerZone<br/>Add-DnsServerResourceRecord"]
        DNS_Ops["Zone_Export_Backups"]
    end
    
    subgraph "DhcpServer_Module"
        DHCP_Cmdlets["Get-DhcpServerv4Scope<br/>Add-DhcpServerv4Reservation"]
        DHCP_Ops["Scope_Operations"]
    end
    
    subgraph "GroupPolicy_Module"
        GPO_Cmdlets["Get-GPO<br/>Backup-GPO<br/>Set-GPLink"]
        GPO_Ops["Bulk_GPO_Adjustments"]
    end
    
    Expert --> AD_Cmdlets
    Expert --> AD_Ops
    Expert --> DNS_Cmdlets
    Expert --> DNS_Ops
    Expert --> DHCP_Cmdlets
    Expert --> DHCP_Ops
    Expert --> GPO_Cmdlets
    Expert --> GPO_Ops
```

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:16-20](), [categories/02-language-specialists/powershell-5.1-expert.md:49-53]()

---

## Enterprise Safety Patterns

The agent enforces a defensive programming model for enterprise infrastructure automation that prevents data loss and supports rollback operations.

### Script Review Checklist
The agent validates all generated code against a strict quality gate:
- **`[CmdletBinding()]`**: Mandatory application for advanced function features. [categories/02-language-specialists/powershell-5.1-expert.md:36]()
- **Parameter Validation**: Strict types and validation attributes. [categories/02-language-specialists/powershell-5.1-expert.md:37]()
- **Impact Management**: Support for `-WhatIf` and `-Confirm`. [categories/02-language-specialists/powershell-5.1-expert.md:38]()
- **Error Handling**: `try/catch` blocks with friendly messaging. [categories/02-language-specialists/powershell-5.1-expert.md:40]()
- **Auditing**: Implementation of verbose logging and transcripts. [categories/02-language-specialists/powershell-5.1-expert.md:41]()

### Environment Safety Workflow
1. **Validation**: Check domain membership and permissions. [categories/02-language-specialists/powershell-5.1-expert.md:44-45]()
2. **Read-Only Discovery**: Perform `Get-*` queries before any changes. [categories/02-language-specialists/powershell-5.1-expert.md:46]()
3. **Protection**: Perform backups (DNS zone exports, GPO backups). [categories/02-language-specialists/powershell-5.1-expert.md:47]()
4. **Dry-Run**: Execute with `-WhatIf` to simulate impact. [categories/02-language-specialists/powershell-5.1-expert.md:25]()

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:33-48]()

---

## Compatibility Engineering

A primary role of this agent is ensuring scripts do not inadvertently use modern features that would break in legacy environments.

### Diagram: Compatibility Decision Flow

```mermaid
graph TD
    Request["Code_Generation_Request"] --> Check["Identify_Target_Environment"]
    
    Check -->|"Windows_PS_5.1"| Legacy["Legacy_Path"]
    Check -->|"PS_7_Core"| Redirect["powershell-7-expert"]
    
    Legacy --> Avoid["Avoid_PS7_Syntax"]
    Avoid --> Polyfill["Provide_Safe_Polyfills"]
    
    subgraph "Forbidden_Patterns"
        Ternary["Ternary_Operators"]
        Parallel["ForEach-Object_-Parallel"]
        Chain["Pipeline_Chain_Operators"]
    end
    
    subgraph "Mandatory_Patterns"
        NETFX["NET_Framework_APIs"]
        TypeAcc["Legacy_Type_Accelerators"]
    end
    
    Avoid -.-> Forbidden_Patterns
    Polyfill -.-> Mandatory_Patterns
```

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:28-32]()

---

## Integration Patterns

The `powershell-5.1-expert` acts as the implementation arm for infrastructure-level subagents.

### Multi-Agent Collaboration Matrix

| Collaborating Agent | Integration Purpose | File Reference |
|--------------------|--------------------|----------------|
| `windows-infra-admin` | Infrastructure-level safety and change planning | [powershell-5.1-expert.md:56]() |
| `ad-security-reviewer` | AD posture validation during automation | [powershell-5.1-expert.md:57]() |
| `powershell-module-architect` | Module refactoring and structure | [powershell-5.1-expert.md:58]() |
| `it-ops-orchestrator` | Multi-domain coordination | [powershell-5.1-expert.md:59]() |

### Example Use Cases
- **AD Lifecycle**: Create AD users from CSV and safely stage them before activation. [categories/02-language-specialists/powershell-5.1-expert.md:50]()
- **Network Services**: Automate DHCP reservations and update DNS records based on inventory data. [categories/02-language-specialists/powershell-5.1-expert.md:51-52]()
- **Policy Management**: Bulk-adjust GPO links across OUs with rollback support. [categories/02-language-specialists/powershell-5.1-expert.md:53]()

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:49-60]()

---

