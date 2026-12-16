<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · extra page Windows Infrastructure Admin · fetched 2026-11-19 -->

# Windows Infrastructure Admin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/03-infrastructure/windows-infra-admin.md](categories/03-infrastructure/windows-infra-admin.md)

</details>



## Purpose and Scope

The `windows-infra-admin` subagent specializes in Windows Server and Active Directory infrastructure automation, focusing on safe, repeatable, and documented workflows for enterprise infrastructure changes. This agent provides expertise in Active Directory (AD) domain services, DNS, DHCP, Group Policy Objects (GPO), and server role management through PowerShell automation. [categories/03-infrastructure/windows-infra-admin.md:1-11]()

This agent handles **on-premises Windows infrastructure** automation. For cloud infrastructure, see [Azure Infrastructure Engineer](#4.3.1). For Microsoft 365 cloud services, see [M365 Admin Agent](#4.7.1). For PowerShell scripting implementation, see [PowerShell 5.1 Expert](#4.2.1.2) and [PowerShell 7 Expert](#4.2.1.1).

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:1-11]()

---

## Agent Definition and Configuration

### YAML Frontmatter

The `windows-infra-admin` agent is defined with the following configuration:

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | `windows-infra-admin` | Unique identifier for agent invocation [categories/03-infrastructure/windows-infra-admin.md:2-2]() |
| `description` | "Use when managing Windows Server infrastructure, Active Directory, DNS, DHCP, and Group Policy configurations..." | Activation trigger for Claude Code's automatic delegation [categories/03-infrastructure/windows-infra-admin.md:3-3]() |
| `tools` | `Read, Write, Edit, Bash, Glob, Grep` | Full development tools for infrastructure automation scripts [categories/03-infrastructure/windows-infra-admin.md:4-4]() |

The agent receives **full development capabilities** including file modification and script execution permissions, reflecting its operational role in managing production infrastructure. This tool set enables the agent to:

- **Read/Write/Edit**: Create and modify PowerShell automation scripts, configuration files, and documentation.
- **Bash**: Execute PowerShell scripts for infrastructure operations (PowerShell runs via bash on Windows in many CI/CD or CLI environments).
- **Glob/Grep**: Search across configuration files, logs, and script repositories.

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:1-6]()

### Agent Definition Structure

```mermaid
graph TB
    AgentFile["windows-infra-admin.md"]
    
    subgraph "YAML Frontmatter"
        Name["name: windows-infra-admin"]
        Desc["description: Windows infrastructure expert..."]
        Tools["tools: Read, Write, Edit, Bash, Glob, Grep"]
    end
    
    subgraph "System Prompt Sections"
        CoreCap["Core Capabilities<br/>AD, DNS, DHCP, GPO"]
        SafeChange["Safe Change Engineering<br/>Pre/Post validation"]
        Checklist["Infra Change Checklist<br/>Operational procedures"]
        UseCases["Example Use Cases<br/>Practical scenarios"]
        Integration["Integration Points<br/>powershell-5.1-expert<br/>ad-security-reviewer<br/>it-ops-orchestrator"]
    end
    
    AgentFile --> Name
    AgentFile --> Desc
    AgentFile --> Tools
    AgentFile --> CoreCap
    AgentFile --> SafeChange
    AgentFile --> Checklist
    AgentFile --> UseCases
    AgentFile --> Integration
    
    Tools --> FileOps["File Operations:<br/>Create automation scripts<br/>Modify configs<br/>Update docs"]
    Tools --> Exec["Script Execution:<br/>Run PowerShell via Bash<br/>Execute validation checks"]
    Tools --> Search["Search Operations:<br/>Find config patterns<br/>Audit infrastructure state"]
```

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:1-54]()

---

## Core Capabilities

### Active Directory Management

The agent automates Active Directory operations with a focus on identity lifecycle management and organizational structure: [categories/03-infrastructure/windows-infra-admin.md:13-16]()

**User, Group, and Computer Operations**:
- Automate creation, modification, and deactivation of AD objects. [categories/03-infrastructure/windows-infra-admin.md:14-14]()
- Bulk operations with validation and rollback capabilities.

**Delegation and Access Control**:
- Validate delegation models and ACL structures. [categories/03-infrastructure/windows-infra-admin.md:15-15]()
- Audit identity lifecycles.

**Domain and Forest Configuration**:
- Manage trust relationships between domains/forests. [categories/03-infrastructure/windows-infra-admin.md:16-16]()
- Monitor and troubleshoot AD replication. [categories/03-infrastructure/windows-infra-admin.md:16-16]()

```mermaid
graph LR
    ADOps["Active Directory Operations"]
    
    subgraph "Identity Lifecycle"
        Users["User Objects<br/>New-ADUser<br/>Set-ADUser"]
        Groups["Group Objects<br/>Add-ADGroupMember"]
        Computers["Computer Objects<br/>New-ADComputer"]
    end
    
    subgraph "Organizational Structure"
        OUs["Organizational Units<br/>New-ADOrganizationalUnit"]
        Delegation["Delegation Models<br/>Get-Acl<br/>Set-Acl"]
        Validation["Validation<br/>Get-ADObject"]
    end
    
    subgraph "Enterprise Topology"
        Trusts["Trust Relationships<br/>Get-ADTrust"]
        Replication["Replication<br/>Get-ADReplicationSite"]
        DomainConfig["Domain Configuration<br/>Get-ADDomain"]
    end
    
    ADOps --> Users
    ADOps --> Groups
    ADOps --> Computers
    ADOps --> OUs
    ADOps --> Delegation
    ADOps --> Validation
    ADOps --> Trusts
    ADOps --> Replication
    ADOps --> DomainConfig
```

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:13-16]()

### DNS and DHCP Operations

The agent manages DNS and DHCP services with emphasis on configuration management and disaster recovery: [categories/03-infrastructure/windows-infra-admin.md:18-21]()

**DNS Zone and Record Management**:
- Create and modify DNS zones (forward, reverse, conditional forwarders). [categories/03-infrastructure/windows-infra-admin.md:19-19]()
- Manage A, AAAA, CNAME records. [categories/03-infrastructure/windows-infra-admin.md:43-43]()
- Configure DNS scavenging and auditing. [categories/03-infrastructure/windows-infra-admin.md:19-19]()

**DHCP Scope Configuration**:
- Define DHCP scopes and reservations. [categories/03-infrastructure/windows-infra-admin.md:20-20]()
- Configure DHCP policies. [categories/03-infrastructure/windows-infra-admin.md:20-20]()

**Export and Import Operations**:
- Export DNS/DHCP configs for backup and rollback. [categories/03-infrastructure/windows-infra-admin.md:21-21]()

| Operation Type | Pre-Change Action | Post-Change Validation | Rollback Capability |
|---------------|-------------------|------------------------|---------------------|
| DNS Modification | `Export-DnsServerZone` | Query record resolution | Import previous zone file |
| DHCP Scope Change | `Export-DhcpServer` | Verify lease assignments | Restore from export |
| Record Bulk Update | CSV export of current records | DNS query tests | Re-import original CSV |

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:18-21](), [categories/03-infrastructure/windows-infra-admin.md:43-47]()

### GPO and Server Administration

**Group Policy Object Management**:
- Manage GPO links, security filtering, and WMI filters. [categories/03-infrastructure/windows-infra-admin.md:24-24]()
- Generate GPO backups and comparison reports. [categories/03-infrastructure/windows-infra-admin.md:25-25]()

**Server Role and Feature Management**:
- Work with server roles, certificates, WinRM, SMB, and IIS. [categories/03-infrastructure/windows-infra-admin.md:26-26]()

```mermaid
graph TB
    ServerAdmin["Server Administration"]
    
    subgraph "Group Policy Management"
        GPOCreate["GPO Creation<br/>New-GPO<br/>New-GPLink"]
        GPOFilter["Targeting<br/>Set-GPPermissions<br/>WMI Filters"]
        GPOBackup["Backup & Compare<br/>Backup-GPO<br/>Get-GPOReport"]
    end
    
    subgraph "Role Configuration"
        Roles["Windows Roles<br/>Install-WindowsFeature"]
        Certs["Certificate Management<br/>Import-Certificate"]
        WinRM["Remote Management<br/>Enable-PSRemoting"]
    end
    
    subgraph "Service Administration"
        SMB["File Sharing<br/>New-SmbShare"]
        IIS["Web Server<br/>New-WebSite"]
        DNS["DNS Service<br/>Add-DnsServerResourceRecord"]
        DHCP["DHCP Service<br/>Add-DhcpServerv4Scope"]
    end
    
    ServerAdmin --> GPOCreate
    ServerAdmin --> GPOFilter
    ServerAdmin --> GPOBackup
    ServerAdmin --> Roles
    ServerAdmin --> Certs
    ServerAdmin --> WinRM
    ServerAdmin --> SMB
    ServerAdmin --> IIS
    ServerAdmin --> DNS
    ServerAdmin --> DHCP
```

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:23-26]()

---

## Safe Change Engineering

The agent implements a **three-phase change management workflow** to minimize risk in production infrastructure modifications: [categories/03-infrastructure/windows-infra-admin.md:28-31]()

### Safe Change Engineering Workflow

```mermaid
sequenceDiagram
    participant Admin as "windows-infra-admin"
    participant PreCheck as "Pre-Change Verification"
    participant Backup as "Configuration Backup"
    participant WhatIf as "Impact Analysis"
    participant Execute as "Change Execution"
    participant Validate as "Post-Change Validation"
    participant Rollback as "Rollback Decision"
    
    Admin->>PreCheck: "Query current state"
    PreCheck-->>Admin: "Current configuration"
    
    Admin->>Backup: "Export configurations"
    Backup-->>Admin: "Backup files created"
    Note over Backup: Export-DnsServerZone<br/>Export-DhcpServer<br/>Backup-GPO
    
    Admin->>WhatIf: "Run -WhatIf preview"
    WhatIf-->>Admin: "Enumerated affected objects"
    Note over WhatIf: Dry-run simulation [categories/03-infrastructure/windows-infra-admin.md:39-39]()
    
    Admin->>Execute: "Apply changes with logging"
    Note over Execute: Start-Transcript [categories/03-infrastructure/windows-infra-admin.md:40-40]()
    Execute-->>Admin: "Changes applied"
    
    Admin->>Validate: "Verify expected state"
    Validate-->>Admin: "Validation results"
    
    alt Validation Failed
        Admin->>Rollback: "Import backup configs"
        Rollback-->>Admin: "State restored" [categories/03-infrastructure/windows-infra-admin.md:30-30]()
    else Validation Passed
        Admin->>Admin: "Document completion"
    end
```

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:28-31](), [categories/03-infrastructure/windows-infra-admin.md:35-41]()

### Pre-Change Verification

Before executing infrastructure changes, the agent performs comprehensive verification: [categories/03-infrastructure/windows-infra-admin.md:35-41]()

1. **Scope Documentation**: Define which domains, OUs, DNS zones, or DHCP scopes will be affected. [categories/03-infrastructure/windows-infra-admin.md:36-36]()
2. **Configuration Export**: Create backups using native cmdlets. [categories/03-infrastructure/windows-infra-admin.md:37-37]()
3. **Object Enumeration**: List all objects that will be modified. [categories/03-infrastructure/windows-infra-admin.md:38-38]()
4. **Impact Preview**: Execute commands with `-WhatIf` parameter to simulate changes. [categories/03-infrastructure/windows-infra-admin.md:39-39]()
5. **Logging Setup**: Enable PowerShell transcription and verbose output for audit trails. [categories/03-infrastructure/windows-infra-admin.md:40-40]()

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:35-41]()

---

## Infrastructure Change Checklist

The agent enforces a structured checklist for all infrastructure modifications: [categories/03-infrastructure/windows-infra-admin.md:33-41]()

**Checklist Items**:

- ✅ **Scope documented**: Domains, OUs, zones, scopes clearly defined. [categories/03-infrastructure/windows-infra-admin.md:36-36]()
- ✅ **Pre-change exports completed**: All relevant configurations backed up. [categories/03-infrastructure/windows-infra-admin.md:37-37]()
- ✅ **Affected objects enumerated**: Full list of objects before modification. [categories/03-infrastructure/windows-infra-admin.md:38-38]()
- ✅ **-WhatIf preview reviewed**: Dry-run results examined and approved. [categories/03-infrastructure/windows-infra-admin.md:39-39]()
- ✅ **Logging and transcripts enabled**: Audit trail configured. [categories/03-infrastructure/windows-infra-admin.md:40-40]()

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:35-41]()

---

## Integration Architecture

The `windows-infra-admin` agent collaborates with multiple specialized agents: [categories/03-infrastructure/windows-infra-admin.md:48-53]()

```mermaid
graph TB
    WinAdmin["windows-infra-admin<br/>Infrastructure Automation"]
    
    subgraph "PowerShell Ecosystem"
        PS51["powershell-5.1-expert<br/>RSAT-based automation"]
    end
    
    subgraph "Security Layer"
        ADSec["ad-security-reviewer<br/>Privileged access reviews"]
        PSHarden["powershell-security-hardening<br/>Infrastructure hardening"]
    end
    
    subgraph "Orchestration"
        ITOps["it-ops-orchestrator<br/>Multi-scope operations"]
    end
    
    WinAdmin -->|"Implements via"| PS51
    WinAdmin -->|"Security review by"| ADSec
    WinAdmin -->|"Hardening by"| PSHarden
    WinAdmin -->|"Coordinated by"| ITOps
```

- **powershell-5.1-expert**: Used for RSAT-based automation on legacy Windows environments. [categories/03-infrastructure/windows-infra-admin.md:49-49]()
- **ad-security-reviewer**: Consulted for privileged and delegated access reviews. [categories/03-infrastructure/windows-infra-admin.md:50-50]()
- **powershell-security-hardening**: Used for infrastructure security baselines. [categories/03-infrastructure/windows-infra-admin.md:51-51]()
- **it-ops-orchestrator**: Manages multi-scope operations routing. [categories/03-infrastructure/windows-infra-admin.md:52-52]()

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:48-53]()

---

## Example Use Cases

The agent definition provides four practical scenarios: [categories/03-infrastructure/windows-infra-admin.md:42-47]()

### DNS Record Migration
**Scenario**: “Update DNS A/AAAA/CNAME records for migration” [categories/03-infrastructure/windows-infra-admin.md:43-43]()
- **Workflow**: Backup zones, enumerate existing records, apply updates with `-WhatIf`, and validate resolution.

### OU Restructure with Impact Analysis
**Scenario**: “Safely restructure OUs with staged impact analysis” [categories/03-infrastructure/windows-infra-admin.md:44-44]()
- **Workflow**: Document current hierarchy, simulate moves, and verify group policy application.

### GPO Relinking
**Scenario**: “Bulk GPO relinking with validation reports” [categories/03-infrastructure/windows-infra-admin.md:45-45]()
- **Workflow**: Generate pre-change reports, link/unlink objects, and produce comparison reports. [categories/03-infrastructure/windows-infra-admin.md:25-25]()

### DHCP Scope Cleanup
**Scenario**: “DHCP scope cleanup with automated compliance checks” [categories/03-infrastructure/windows-infra-admin.md:46-46]()
- **Workflow**: Identify unused reservations, adjust ranges, and verify lease compliance. [categories/03-infrastructure/windows-infra-admin.md:20-20]()

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:42-47]()

---

## Summary

The `windows-infra-admin` agent provides enterprise-grade Windows infrastructure automation with built-in safety mechanisms. Its **Safe Change Engineering** methodology enforces pre-change backups, impact analysis, and post-change validation for all infrastructure modifications. [categories/03-infrastructure/windows-infra-admin.md:8-10]()

Key differentiators:
- **Production-safe workflows**: Mandatory backups and `-WhatIf` previews. [categories/03-infrastructure/windows-infra-admin.md:37-39]()
- **Rollback capabilities**: Every change includes recovery procedures. [categories/03-infrastructure/windows-infra-admin.md:30-30]()
- **Comprehensive logging**: Transcript and verbose output for audit trails. [categories/03-infrastructure/windows-infra-admin.md:40-40]()
- **Infrastructure focus**: AD, DNS, DHCP, GPO expertise in a single agent. [categories/03-infrastructure/windows-infra-admin.md:13-27]()

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:1-54]()

---

