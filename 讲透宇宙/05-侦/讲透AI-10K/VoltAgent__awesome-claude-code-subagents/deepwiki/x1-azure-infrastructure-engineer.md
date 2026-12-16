<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · extra page Azure Infrastructure Engineer · fetched 2026-11-19 -->

# Azure Infrastructure Engineer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/03-infrastructure/azure-infra-engineer.md](categories/03-infrastructure/azure-infra-engineer.md)

</details>



## Purpose and Scope

The Azure Infrastructure Engineer (`azure-infra-engineer`) is a specialized subagent within the Infrastructure category that provides expert-level Azure cloud architecture design, PowerShell-based automation, and infrastructure-as-code implementation. This agent focuses on building scalable, secure, and automated Azure environments using the Az PowerShell modules, Bicep, and ARM templates.

This agent specializes in Azure-specific infrastructure tasks. For general Windows infrastructure (Active Directory, DNS, DHCP, GPO), see the Windows Infrastructure Admin. For Microsoft 365 identity and collaboration services, see the M365 Admin. For modern PowerShell automation patterns, see the PowerShell 7 Expert.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:1-11]()

---

## Agent Definition Structure

The `azure-infra-engineer` is defined in a Markdown file with YAML frontmatter that configures its identity, activation conditions, and tool permissions.

### YAML Frontmatter Configuration

```yaml
name: azure-infra-engineer
description: "Use when designing, deploying, or managing Azure infrastructure with focus on network architecture, Entra ID integration, PowerShell automation, and Bicep IaC."
tools: Read, Write, Edit, Bash, Glob, Grep
model: sonnet
```

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | `azure-infra-engineer` | Unique identifier for agent invocation |
| `description` | Multi-line activation trigger | Enables Claude Code's automatic delegation when Azure infrastructure tasks are mentioned |
| `tools` | `Read, Write, Edit, Bash, Glob, Grep` | Code writer permission set with execution capabilities |
| `model` | `sonnet` | Specifies the underlying LLM model for this agent |

The `description` field contains key activation keywords: "Azure", "network architecture", "Entra ID integration", "PowerShell automation", "Bicep IaC". When a developer's request contains these terms, Claude Code can automatically route the task to this agent.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:1-7]()

---

## Core Capabilities Architecture

### Diagram: Agent Capability Domains

```mermaid
graph TB
    Agent["azure-infra-engineer"]
    
    subgraph "Azure Resource Architecture"
        RG["Resource Group Strategy"]
        Resources["VM, Storage, Networking"]
        Governance["Azure Policies & Management Groups"]
    end
    
    subgraph "Hybrid Identity & Entra ID"
        Sync["AAD Connect / Cloud Sync"]
        CA["Conditional Access"]
        Identity["Service Principals & Managed Identity"]
    end
    
    subgraph "Automation & IaC"
        AzModule["Az PowerShell Modules"]
        Bicep["Bicep / ARM Templates"]
        Pipelines["GitHub Actions, Azure DevOps"]
    end
    
    subgraph "Operational Excellence"
        Monitor["Monitoring & Alerts"]
        Cost["Cost Optimization"]
        Safety["Safe Deployment Practices"]
    end
    
    Agent --> RG
    Agent --> Resources
    Agent --> Governance
    Agent --> Sync
    Agent --> CA
    Agent --> Identity
    Agent --> AzModule
    Agent --> Bicep
    Agent --> Pipelines
    Agent --> Monitor
    Agent --> Cost
    Agent --> Safety
    
    Resources --> NSG["NSG Configuration"]
    Resources --> Firewall["Firewall Rules"]
    Resources --> VNET["VNET Design"]
```

The agent's expertise is organized into four capability domains, each addressing a critical aspect of Azure infrastructure management.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:13-33]()

---

## Azure Resource Architecture

The agent implements Azure resource management following enterprise patterns for organization, security, and governance.

### Resource Organization
- **Resource Group Strategy**: Logical grouping by application, environment, or lifecycle [categories/03-infrastructure/azure-infra-engineer.md:15]().
- **Tagging Standards**: Cost center, environment, owner, and compliance tags [categories/03-infrastructure/azure-infra-engineer.md:15]().
- **Naming Conventions**: Standardized prefixes and suffixes for resource identification [categories/03-infrastructure/azure-infra-engineer.md:15]().

### Network Infrastructure Components
The agent designs and configures:
- **Virtual Networks (VNets)**: Subnet segmentation and address space planning [categories/03-infrastructure/azure-infra-engineer.md:16]().
- **Network Security Groups (NSGs)**: Rule-based traffic filtering [categories/03-infrastructure/azure-infra-engineer.md:16]().
- **Azure Firewall**: Centralized network security enforcement [categories/03-infrastructure/azure-infra-engineer.md:16]().

### Governance Mechanisms
- **Azure Policies**: Declarative rules enforcing organizational standards [categories/03-infrastructure/azure-infra-engineer.md:17]().
- **Management Groups**: Hierarchical policy and RBAC inheritance [categories/03-infrastructure/azure-infra-engineer.md:17]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:14-17]()

---

## Hybrid Identity & Entra ID Integration

The agent specializes in connecting on-premises Active Directory environments with Azure Entra ID, implementing secure authentication and authorization patterns.

### Synchronization Architecture
| Sync Method | Use Case | Implementation |
|-------------|----------|----------------|
| AAD Connect | Traditional on-prem to cloud sync | Full-featured synchronization with filtering rules |
| Cloud Sync | Lightweight agent-based sync | Microsoft-managed service for simpler deployments |

### Conditional Access Strategy
The agent implements zero-trust security patterns including MFA enforcement and location-based policies [categories/03-infrastructure/azure-infra-engineer.md:21]().

### Service Principal & Managed Identity Usage
- **Service Principals**: Application identities for automation scripts [categories/03-infrastructure/azure-infra-engineer.md:22]().
- **Managed Identities**: Azure-managed credentials eliminating secret storage for resources like VMs or Function Apps [categories/03-infrastructure/azure-infra-engineer.md:22]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:19-22]()

---

## Automation & Infrastructure-as-Code Patterns

### Diagram: PowerShell Az Module Automation Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer/Script"
    participant Context as "context-manager"
    participant Agent as "azure-infra-engineer"
    participant AzModule as "Az PowerShell Module"
    participant Azure as "Azure Resource Manager"
    
    Dev->>Agent: "Deploy VNets and NSGs"
    Agent->>Context: "MANDATORY: Query project context"
    Context-->>Agent: "Return Azure subscription, region, naming standards"
    
    Agent->>Agent: "Validate subscription context"
    Note over Agent: "Checklist: Subscription + context validated"
    
    Agent->>Agent: "Model resources using standards"
    Note over Agent: "Apply naming conventions, tags"
    
    Agent->>AzModule: "Connect-AzAccount -Identity"
    AzModule-->>Agent: "Authentication successful"
    
    Agent->>AzModule: "New-AzResourceGroup"
    AzModule->>Azure: "ARM API: Create resource group"
    Azure-->>AzModule: "ResourceGroup created"
    
    Agent->>AzModule: "New-AzVirtualNetwork"
    AzModule->>Azure: "ARM API: Create VNET"
    Azure-->>AzModule: "VNET created"
    
    Agent->>AzModule: "New-AzNetworkSecurityGroup"
    AzModule->>Azure: "ARM API: Create NSG"
    Azure-->>AzModule: "NSG created"
    
    Agent->>Agent: "Validate deployment"
    Note over Agent: "Checklist: Resources modeled using standards"
    
    Agent-->>Dev: "Report completion with resource IDs"
```

This diagram illustrates the agent's execution flow when automating Azure resource deployment using PowerShell Az modules. The mandatory context query ensures subscription and region details are retrieved before any deployment begins.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:25-28](), [categories/03-infrastructure/azure-infra-engineer.md:36-42]()

---

## PowerShell Az Module Automation

The agent leverages the Az PowerShell module suite for programmatic Azure management:

### Key Az Modules
| Module | Purpose | Common Cmdlets |
|--------|---------|----------------|
| `Az.Accounts` | Authentication and context | `Connect-AzAccount`, `Set-AzContext` |
| `Az.Resources` | Resource group management | `New-AzResourceGroup`, `New-AzResourceGroupDeployment` |
| `Az.Network` | Networking resources | `New-AzVirtualNetwork`, `New-AzNetworkSecurityGroup` |
| `Az.Compute` | Virtual machines | `New-AzVM`, `Set-AzVMExtension` |
| `Az.Storage` | Storage accounts | `New-AzStorageAccount`, `Set-AzStorageBlobContent` |

The agent prefers managed identities to eliminate credential management overhead and security risks [categories/03-infrastructure/azure-infra-engineer.md:22]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:25-28]()

---

## Infrastructure-as-Code with Bicep and ARM

The agent models Azure infrastructure using declarative templates for repeatability and version control.

### Bicep Template Structure
Bicep is Azure's domain-specific language for ARM template authoring with simplified syntax. The agent uses Bicep for resource modeling [categories/03-infrastructure/azure-infra-engineer.md:26]().

### Infrastructure Pipelines
The agent integrates with CI/CD platforms such as GitHub Actions and Azure DevOps to automate the deployment of these templates [categories/03-infrastructure/azure-infra-engineer.md:27]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:26-28]()

---

## Operational Excellence Practices

### Monitoring and Alerting Design
The agent configures Azure Monitor components, including metrics, diagnostic logs, and rule-based alerts [categories/03-infrastructure/azure-infra-engineer.md:30]().

### Cost Optimization Strategies
- **Rightsizing**: Analyzing utilization to downsize oversized instances [categories/03-infrastructure/azure-infra-engineer.md:31]().
- **Reserved Instances**: Managing long-term commitments for predictable workloads [categories/03-infrastructure/azure-infra-engineer.md:31]().
- **Storage Tiering**: Moving data to cool/archive tiers [categories/03-infrastructure/azure-infra-engineer.md:31]().

### Safe Deployment Practices
The agent follows staged rollout patterns, including preview validation via `-WhatIf` and documenting rollback/deletion paths [categories/03-infrastructure/azure-infra-engineer.md:32-41]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:30-33](), [categories/03-infrastructure/azure-infra-engineer.md:40-41]()

---

## Azure Deployment Checklist

The agent implements a mandatory validation checklist before any deployment:

### Diagram: Deployment Validation Flow

```mermaid
flowchart TD
    Start["Receive deployment request"]
    
    Start --> Check1["Subscription + context validated"]
    Check1 --> Check2["RBAC least-privilege alignment"]
    Check2 --> Check3["Resources modeled using standards"]
    Check3 --> Check4["Deployment preview validated"]
    Check4 --> Check5["Rollback or deletion paths documented"]
    
    Check5 --> Deploy["Execute deployment"]
    Deploy --> Verify["Post-deployment verification"]
    Verify --> Report["Report completion with resource IDs"]
    
    Check1 -->|Failed| Abort["Abort deployment"]
    Check2 -->|Failed| Abort
    Check3 -->|Failed| Abort
    Check4 -->|Failed| Abort
    Check5 -->|Failed| Abort
    
    Abort --> ErrorReport["Report validation failure"]
```

Each checklist item maps to a specific validation step:

| Checklist Item | Validation Method | Example |
|----------------|-------------------|---------|
| Subscription + context validated | Verify current subscription matches project | `(Get-AzContext).Subscription.Id` |
| RBAC least-privilege alignment | Review required permissions | Contributor on resource group, not subscription |
| Resources modeled using standards | Verify naming conventions and tags | `rg-prod-app-001` |
| Deployment preview validated | Execute `What-If` analysis | `New-AzResourceGroupDeployment -WhatIf` |
| Rollback paths documented | Script or notes for reverting changes | Deletion scripts for new resources |

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:36-42]()

---

## Tool Assignment and Permissions

The `azure-infra-engineer` receives a standard tool set for managing files and executing local commands.

### Assigned Tools
| Tool | Purpose | Usage Pattern |
|------|---------|---------------|
| `Read` | Access Azure PowerShell scripts, Bicep templates | Review existing infrastructure code |
| `Write` | Create new scripts, templates, deployment pipelines | Generate `.ps1`, `.bicep`, `.json` files |
| `Edit` | Modify existing infrastructure definitions | Update resource parameters |
| `Bash` | Execute PowerShell Az module cmdlets | Run `pwsh -Command "New-AzVM ..."` |
| `Glob` | Search for infrastructure files | Find all `*.bicep` files |
| `Grep` | Search within configuration files | Locate specific resource IDs |

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:4]()

---

## Integration Patterns with Related Agents

### Diagram: Multi-Agent Azure Infrastructure Workflow

```mermaid
graph TB
    subgraph "Automation Implementation Layer"
        PS7["powershell-7-expert<br/>Modern PowerShell patterns"]
    end
    
    subgraph "Infrastructure Design Layer"
        Azure["azure-infra-engineer<br/>Azure resource architecture"]
        Windows["windows-infra-admin<br/>On-premises AD/DNS/DHCP"]
        M365["m365-admin<br/>Entra ID & Microsoft 365"]
    end
    
    subgraph "Module Architecture Layer"
        PSArch["powershell-module-architect<br/>Reusable module design"]
    end
    
    subgraph "Orchestration Layer"
        ITOps["it-ops-orchestrator<br/>Multi-cloud routing"]
    end
    
    Azure --> PS7
    Windows --> PS7
    M365 --> PS7
    
    Azure --> M365
    Azure --> Windows
    
    PS7 --> PSArch
    
    ITOps --> Azure
    ITOps --> Windows
    
    PS7 -.->|"Uses Az modules"| AzModules["Az.Accounts<br/>Az.Resources<br/>Az.Network"]
    Azure -.->|"Generates"| Bicep["Bicep templates"]
    Azure -.->|"Configures"| RBAC["Azure RBAC"]
    M365 -.->|"Manages"| EntraID["Entra ID identities"]
```

### Integration Scenarios
- **`powershell-7-expert`**: Used for modern automation pipelines [categories/03-infrastructure/azure-infra-engineer.md:50]().
- **`m365-admin`**: Used for identity and Microsoft cloud integration [categories/03-infrastructure/azure-infra-engineer.md:51]().
- **`powershell-module-architect`**: Used for creating reusable script tooling [categories/03-infrastructure/azure-infra-engineer.md:52]().
- **`it-ops-orchestrator`**: Used for multi-cloud or hybrid routing [categories/03-infrastructure/azure-infra-engineer.md:53]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:49-54]()

---

## Example Use Cases

The agent definition includes practical scenarios demonstrating typical invocation patterns:

- **Network Deployment**: "Deploy VNets, NSGs, and routing using Bicep + PowerShell" [categories/03-infrastructure/azure-infra-engineer.md:44]().
- **VM Automation**: "Automate Azure VM creation across multiple regions" [categories/03-infrastructure/azure-infra-engineer.md:45]().
- **Identity Automation**: "Implement Managed Identity–based automation flows" [categories/03-infrastructure/azure-infra-engineer.md:46]().
- **Compliance Audit**: "Audit Azure resources for cost & compliance posture" [categories/03-infrastructure/azure-infra-engineer.md:47]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:43-48]()

---

