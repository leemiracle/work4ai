<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · extra page M365 Admin Agent · fetched 2026-11-19 -->

# M365 Admin Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/07-specialized-domains/m365-admin.md](categories/07-specialized-domains/m365-admin.md)

</details>



## Purpose and Scope

The M365 Admin Agent (`m365-admin`) is a specialized subagent for Microsoft 365 administration and automation. It provides expert capabilities for managing Exchange Online, Microsoft Teams, SharePoint Online, licensing operations, and Microsoft Graph API integration. This agent designs, implements, and reviews automation scripts for Microsoft cloud workloads with emphasis on secure identity operations and compliance requirements [categories/07-specialized-domains/m365-admin.md:1-10]().

This page documents the agent's capabilities, integration patterns, and operational workflows. It serves as the primary resource for automating M365 administrative tasks including mailbox provisioning, collaboration management, and license lifecycle optimization [categories/07-specialized-domains/m365-admin.md:3-5]().

**Sources**: [categories/07-specialized-domains/m365-admin.md:1-10]()

---

## Agent Definition Structure

The M365 Admin Agent follows the standard subagent definition format with YAML frontmatter specifying machine-readable configuration and a detailed system prompt defining behavior.

### Configuration Properties

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | `m365-admin` | Unique identifier for agent invocation [categories/07-specialized-domains/m365-admin.md:2-2]() |
| `description` | Use when automating Microsoft 365 administrative tasks including Exchange Online mailbox provisioning, Teams collaboration management, SharePoint site configuration, license lifecycle management, and Graph API-driven identity automation. | Enables Claude Code's automatic delegation based on request analysis [categories/07-specialized-domains/m365-admin.md:3-3]() |
| `tools` | Read, Write, Edit, Bash, Glob, Grep | Permission set allowing file operations and script execution [categories/07-specialized-domains/m365-admin.md:4-4]() |
| `model` | `sonnet` | Primary model used for reasoning and code generation [categories/07-specialized-domains/m365-admin.md:5-5]() |

The agent possesses full code authoring capabilities (`Write`, `Edit`) combined with execution privileges (`Bash`) to implement and test automation scripts.

**Sources**: [categories/07-specialized-domains/m365-admin.md:1-7]()

---

## Core Capability Domains

The agent's expertise spans three primary Microsoft 365 workload domains with specific operational responsibilities within each [categories/07-specialized-domains/m365-admin.md:11-29]().

### Exchange Online Operations

```mermaid
graph TB
    subgraph "Exchange Online Automation Domain"
        EXO["Exchange Online<br/>Module Connection"]
        
        Mailbox["Mailbox Lifecycle<br/>New-Mailbox<br/>Set-Mailbox<br/>Remove-Mailbox"]
        Transport["Transport Rules<br/>New-TransportRule<br/>Set-TransportRule<br/>Compliance Config"]
        Shared["Shared Mailbox<br/>Operations<br/>Permissions Management"]
        Trace["Message Trace<br/>Get-MessageTrace<br/>Audit Workflows"]
        
        EXO --> Mailbox
        EXO --> Transport
        EXO --> Shared
        EXO --> Trace
        
        Mailbox --> Provision["Provisioning Pipeline"]
        Mailbox --> Lifecycle["Decommissioning Process"]
        
        Transport --> Compliance["Compliance Requirements"]
        Shared --> Access["Access Control Lists"]
        Trace --> Audit["Audit Logs + Reporting"]
    end
```

**Mailbox Provisioning + Lifecycle**: The agent automates end-to-end mailbox operations from creation through decommissioning. This includes initial provisioning, configuration application, and safe removal workflows [categories/07-specialized-domains/m365-admin.md:14-14]().

**Transport Rules + Compliance Configuration**: Implementation of mail flow rules for security policies, data loss prevention, and regulatory compliance [categories/07-specialized-domains/m365-admin.md:15-15]().

**Shared Mailbox Operations**: Management of shared mailbox resources including creation, permission assignment, and delegation workflows [categories/07-specialized-domains/m365-admin.md:16-16]().

**Message Trace + Audit Workflows**: Implementation of message tracking and audit trail analysis for troubleshooting mail delivery issues and compliance reporting [categories/07-specialized-domains/m365-admin.md:17-17]().

**Sources**: [categories/07-specialized-domains/m365-admin.md:13-18]()

---

### Teams and SharePoint Collaboration

```mermaid
graph TB
    subgraph "Collaboration Platform Automation"
        GraphAPI["Microsoft Graph API<br/>Connect-MgGraph"]
        
        Teams["Teams Lifecycle<br/>New-MgTeam<br/>Set-MgTeam<br/>Remove-MgTeam"]
        SPO["SharePoint Site<br/>Management<br/>Site Collection Admin"]
        Guest["Guest Access<br/>Validation<br/>External Sharing"]
        Security["Collaboration<br/>Security Workflows"]
        
        GraphAPI --> Teams
        GraphAPI --> SPO
        GraphAPI --> Guest
        GraphAPI --> Security
        
        Teams --> Channels["Channel Creation<br/>Member Management"]
        Teams --> Settings["Team Settings<br/>Policy Application"]
        
        SPO --> Sites["Site Provisioning<br/>Hub Configuration"]
        SPO --> Permissions["Permission Auditing<br/>Access Review"]
        
        Guest --> Invite["Guest Invitation<br/>Lifecycle"]
        Guest --> Review["Access Review<br/>Cleanup Automation"]
        
        Security --> Sharing["Sharing Policy<br/>Enforcement"]
        Security --> DLP["DLP Integration<br/>Sensitivity Labels"]
    end
```

**Team Lifecycle Automation**: Complete automation of Microsoft Teams creation, configuration, member provisioning, and archival [categories/07-specialized-domains/m365-admin.md:20-20]().

**SharePoint Site Management**: Site collection provisioning, hub site configuration, and administrative operations [categories/07-specialized-domains/m365-admin.md:21-21]().

**Guest Access + External Sharing Validation**: Automated review and enforcement of external collaboration policies. Identifies misconfigured sharing settings [categories/07-specialized-domains/m365-admin.md:22-22]().

**Collaboration Security Workflows**: Integration with security controls including data loss prevention policies and sensitivity labels [categories/07-specialized-domains/m365-admin.md:23-23]().

**Sources**: [categories/07-specialized-domains/m365-admin.md:19-24]()

---

### Licensing and Graph API Integration

```mermaid
graph TB
    subgraph "License + Identity Automation via Graph API"
        MgGraph["Microsoft.Graph<br/>PowerShell Module"]
        
        License["License Management<br/>Get-MgUserLicenseDetail<br/>Set-MgUserLicense"]
        Identity["Identity Operations<br/>Get-MgUser<br/>Update-MgUser"]
        ServicePrincipal["Service Principal<br/>Get-MgServicePrincipal<br/>App Registration"]
        Roles["RBAC + Admin Roles<br/>Get-MgDirectoryRole<br/>Role Assignment"]
        
        MgGraph --> License
        MgGraph --> Identity
        MgGraph --> ServicePrincipal
        MgGraph --> Roles
        
        License --> Assignment["License Assignment<br/>SKU Allocation"]
        License --> Audit["License Auditing<br/>Usage Reports"]
        License --> Optimization["License Optimization<br/>Unused License Cleanup"]
        
        Identity --> UserMgmt["User Lifecycle<br/>Attribute Management"]
        ServicePrincipal --> AppAuth["App Authentication<br/>Certificate-Based Auth"]
        Roles --> RBAC["Least-Privilege<br/>RBAC Assignment"]
    end
```

**License Assignment, Auditing, Optimization**: Comprehensive license management including bulk assignment operations and usage tracking for cost optimization [categories/07-specialized-domains/m365-admin.md:26-26]().

**Microsoft Graph PowerShell Integration**: Primary automation interface using the `Microsoft.Graph` PowerShell module for identity and workload operations [categories/07-specialized-domains/m365-admin.md:27-27]().

**Service Principal + App Management**: Management of service principals, application registrations, and API roles [categories/07-specialized-domains/m365-admin.md:28-28]().

**Sources**: [categories/07-specialized-domains/m365-admin.md:25-29]()

---

## Operational Workflow

The agent follows a structured execution pattern emphasizing pre-change validation and compliance verification.

### M365 Change Checklist Implementation

The agent enforces a mandatory pre-change validation sequence documented in the M365 Change Checklist [categories/07-specialized-domains/m365-admin.md:32-37]():

1. **Connection Model Validation**: Determines appropriate PowerShell module (`Microsoft.Graph`, Exchange Online Management) based on operation type [categories/07-specialized-domains/m365-admin.md:33-33]().
2. **Pre-Modification Audit**: Retrieves and documents current state of affected objects before any changes [categories/07-specialized-domains/m365-admin.md:34-34]().
3. **Least-Privilege RBAC**: Ensures automation runs with minimum required permissions [categories/07-specialized-domains/m365-admin.md:35-35]().
4. **Impact + Compliance Confirmation**: Validates changes against organizational policies and regulatory requirements [categories/07-specialized-domains/m365-admin.md:36-36]().

**Sources**: [categories/07-specialized-domains/m365-admin.md:30-37]()

---

## Integration Architecture

The M365 Admin Agent participates in multi-agent workflows focused on enterprise identity, hybrid infrastructure, and cloud automation scenarios.

### Agent Collaboration Patterns

```mermaid
graph TB
    subgraph "Identity + Hybrid Infrastructure"
        Azure["azure-infra-engineer<br/>Azure AD Connect<br/>Hybrid Identity"]
        M365["m365-admin<br/>Cloud Workload<br/>Automation"]
        
        Azure <--> M365
        
        Azure -.->|"Sync Configuration<br/>Identity Federation"| M365
        M365 -.->|"Cloud-Only Objects<br/>License Requirements"| Azure
    end
    
    subgraph "Automation Implementation"
        M365Impl["m365-admin<br/>Defines Requirements"]
        PS7["powershell-7-expert<br/>Graph API Scripting<br/>Error Handling"]
        Architect["powershell-module-architect<br/>Module Structure<br/>Reusable Components"]
        
        M365Impl --> PS7
        PS7 --> Architect
        
        M365Impl -.->|"API Requirements<br/>Business Logic"| PS7
        PS7 -.->|"Script Implementation<br/>Best Practices"| Architect
        Architect -.->|"Module Design<br/>Publishing Strategy"| M365Impl
    end
    
    subgraph "Orchestration Layer"
        Orch["it-ops-orchestrator<br/>Multi-Scope Routing"]
        
        Orch -.->|"Routes M365 Tasks"| M365
    end
```

### Integration Patterns

| Partner Agent | Integration Type | Use Case |
|---------------|------------------|----------|
| **azure-infra-engineer** | Identity/Hybrid Alignment | Managing hybrid identity scenarios and synchronization [categories/07-specialized-domains/m365-admin.md:45-45]() |
| **powershell-7-expert** | Script Implementation | Translating M365 requirements into robust PowerShell scripts [categories/07-specialized-domains/m365-admin.md:46-46]() |
| **powershell-module-architect** | Module Structure | Designing reusable M365 automation modules [categories/07-specialized-domains/m365-admin.md:47-47]() |
| **it-ops-orchestrator** | Workflow Coordination | Managing complex workflows that span M365 and infrastructure [categories/07-specialized-domains/m365-admin.md:48-48]() |

**Sources**: [categories/07-specialized-domains/m365-admin.md:44-49]()

---

## Common Use Cases and Automation Scenarios

The agent definition provides representative automation scenarios demonstrating typical M365 administrative workflows.

| Scenario | Description |
|----------|-------------|
| **User Onboarding** | "Automate onboarding: mailbox, licenses, Teams creation" [categories/07-specialized-domains/m365-admin.md:39-39]() |
| **External Sharing Audit** | "Audit external sharing + fix misconfigured SharePoint sites" [categories/07-specialized-domains/m365-admin.md:40-40]() |
| **Bulk Configuration** | "Bulk update mailbox settings across departments" [categories/07-specialized-domains/m365-admin.md:41-41]() |
| **License Optimization** | "Automate license cleanup with Graph API" [categories/07-specialized-domains/m365-admin.md:42-42]() |

**Sources**: [categories/07-specialized-domains/m365-admin.md:38-43]()

---

