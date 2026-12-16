<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · extra page PowerShell Ecosystem · fetched 2026-11-19 -->

# PowerShell Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/02-language-specialists/powershell-5.1-expert.md](categories/02-language-specialists/powershell-5.1-expert.md)
- [categories/02-language-specialists/powershell-7-expert.md](categories/02-language-specialists/powershell-7-expert.md)

</details>



This document provides an overview of the PowerShell-specialized subagents within the Language Specialists category. The PowerShell ecosystem consists of two distinct expert agents optimized for different runtime environments and use cases: the modern cross-platform `powershell-7-expert` and the legacy Windows-focused `powershell-5.1-expert`.

For PowerShell module design and architecture patterns, see [PowerShell Module Architect](#4.6.2). For enterprise infrastructure workflows that leverage PowerShell automation, see [Enterprise Infrastructure Automation](#5.2).

Sources: [categories/02-language-specialists/powershell-7-expert.md:1-60](), [categories/02-language-specialists/powershell-5.1-expert.md:1-61]()

---

## Agent Variants and Specializations

The PowerShell ecosystem is divided into two agents reflecting the significant architectural differences between PowerShell versions and their target environments.

### System Mapping: Runtime and Capabilities

The following diagram maps the high-level agent names to their specific runtime environments and core technical specializations as defined in their respective system prompts.

```mermaid
graph TB
    subgraph "PowerShell Ecosystem"
        PS["PowerShell Automation"]
    end
    
    subgraph "powershell-7-expert"
        PS7Name["name: powershell-7-expert"]
        PS7Tools["tools: Read, Write, Edit, Bash, Glob, Grep"]
        PS7Runtime[".NET 6/7 Runtime"]
        PS7Cross["Cross-Platform:<br/>Windows, Linux, macOS"]
        PS7Features["Modern Features:<br/>Ternary ops, pipeline chains,<br/>null-coalescing"]
    end
    
    subgraph "powershell-5.1-expert"
        PS51Name["name: powershell-5.1-expert"]
        PS51Tools["tools: Read, Write, Edit, Bash, Glob, Grep"]
        PS51Runtime[".NET Framework"]
        PS51Win["Windows-Only"]
        PS51RSAT["RSAT Modules:<br/>ActiveDirectory, DnsServer,<br/>DhcpServer, GroupPolicy"]
    end
    
    PS --> PS7Name
    PS --> PS51Name
    
    PS7Name --> PS7Tools
    PS7Name --> PS7Runtime
    PS7Name --> PS7Cross
    PS7Name --> PS7Features
    
    PS51Name --> PS51Tools
    PS51Name --> PS51Runtime
    PS51Name --> PS51Win
    PS51Name --> PS51RSAT
```

**Agent Variant Architecture**

Both agents share identical tool permissions but differ fundamentally in their runtime environments, language features, and module ecosystems. The `powershell-7-expert` targets modern cloud-native and DevOps scenarios, while `powershell-5.1-expert` specializes in traditional Windows enterprise infrastructure.

Sources: [categories/02-language-specialists/powershell-7-expert.md:1-8](), [categories/02-language-specialists/powershell-5.1-expert.md:1-8]()

---

## PowerShell 7 Expert Agent

The `powershell-7-expert` agent specializes in cross-platform automation leveraging PowerShell 7+ features and modern .NET runtimes. For a deep dive into its modern automation capabilities and cloud integration, see [PowerShell 7 Expert](#4.2.1.1).

### Core Capabilities

The agent implements modern language features [categories/02-language-specialists/powershell-7-expert.md:14-19]() including ternary operators, pipeline chain operators (`&&`, `||`), null-coalescing (`??`), and null-conditional (`?.`) operators. It specializes in cloud automation using the `Az` PowerShell module, Azure CLI, and Graph API [categories/02-language-specialists/powershell-7-expert.md:22-23]().

### Quality Standards

The agent enforces critical checklists for script quality and cloud automation [categories/02-language-specialists/powershell-7-expert.md:34-45](), ensuring scripts meet enterprise standards for cross-platform support and secure secret handling via Key Vault or `SecretManagement`.

Sources: [categories/02-language-specialists/powershell-7-expert.md:13-48]()

---

## PowerShell 5.1 Expert Agent

The `powershell-5.1-expert` agent focuses on Windows-only automation using .NET Framework and legacy RSAT modules for enterprise IT operations. For documentation on Windows-only automation and RSAT module expertise, see [PowerShell 5.1 Expert](#4.2.1.2).

### Core Capabilities

The agent provides deep integration with RSAT modules [categories/02-language-specialists/powershell-5.1-expert.md:16-21]() including `ActiveDirectory`, `DnsServer`, `DhcpServer`, and `GroupPolicy`. It implements enterprise automation workflows with safety-first patterns [categories/02-language-specialists/powershell-5.1-expert.md:24-26]() including pre-checks, dry-run modes using `-WhatIf`, and rollback capabilities.

### Quality Standards

The agent enforces checklists focused on script safety and environment compatibility [categories/02-language-specialists/powershell-5.1-expert.md:35-47](), such as validating domain membership and ensuring changes are preceded by read-only `Get-*` queries.

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:13-48]()

---

## Capability Comparison

The following table highlights the fundamental differences between the two PowerShell agents:

| Dimension | powershell-7-expert | powershell-5.1-expert |
|-----------|---------------------|----------------------|
| **Runtime** | .NET 6/7 | .NET Framework |
| **Platforms** | Windows, Linux, macOS | Windows only |
| **Primary Focus** | Cloud automation, DevOps, CI/CD | Enterprise IT, Active Directory, DNS/DHCP |
| **Language Features** | Ternary operators, pipeline chains, null-coalescing | Traditional PowerShell 5.1 syntax |
| **Key Modules** | `Az` PowerShell, Azure CLI, Graph API | `ActiveDirectory`, `DnsServer`, `DhcpServer`, `GroupPolicy` |
| **Container Support** | Yes (pwsh images) | No |
| **Tools** | Read, Write, Edit, Bash, Glob, Grep | Read, Write, Edit, Bash, Glob, Grep |

Sources: [categories/02-language-specialists/powershell-7-expert.md:1-60](), [categories/02-language-specialists/powershell-5.1-expert.md:1-61]()

---

## Integration Patterns

Both PowerShell agents integrate with infrastructure and orchestration specialists to enable complex automation workflows.

### System Mapping: Cross-Agent Collaboration

This diagram maps the collaboration between PowerShell experts and other specialized agents within the ecosystem.

```mermaid
graph TB
    subgraph "Cloud Infrastructure"
        Azure["azure-infra-engineer"]
        M365["m365-admin"]
    end
    
    subgraph "PowerShell Experts"
        PS7["powershell-7-expert"]
        PS51["powershell-5.1-expert"]
    end
    
    subgraph "Architecture & Design"
        Arch["powershell-module-architect"]
    end
    
    subgraph "Windows Infrastructure"
        WinInfra["windows-infra-admin"]
    end
    
    subgraph "Orchestration"
        Orch["it-ops-orchestrator"]
    end
    
    Azure -->|"Cloud architecture +<br/>resource modeling"| PS7
    M365 -->|"Cloud workload<br/>automation"| PS7
    Arch -->|"Module + DX<br/>improvements"| PS7
    Orch -->|"Multi-scope task<br/>routing"| PS7
    
    WinInfra -->|"Infra-level safety +<br/>change planning"| PS51
    Arch -->|"Module refactoring +<br/>structure"| PS51
    Orch -->|"Multi-domain<br/>coordination"| PS51
```

**PowerShell Agent Integration Network**

The `powershell-7-expert` integrates primarily with cloud specialists (`azure-infra-engineer`, `m365-admin`) [categories/02-language-specialists/powershell-7-expert.md:54-55]() while the `powershell-5.1-expert` collaborates with on-premises infrastructure specialists (`windows-infra-admin`) [categories/02-language-specialists/powershell-5.1-expert.md:56](). Both agents leverage the `powershell-module-architect` for module design improvements [categories/02-language-specialists/powershell-7-expert.md:56](), [categories/02-language-specialists/powershell-5.1-expert.md:58]().

Sources: [categories/02-language-specialists/powershell-7-expert.md:53-57](), [categories/02-language-specialists/powershell-5.1-expert.md:55-59]()

---

