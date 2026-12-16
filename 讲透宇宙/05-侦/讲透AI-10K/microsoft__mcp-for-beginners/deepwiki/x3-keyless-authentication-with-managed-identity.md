<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · extra page Keyless Authentication with Managed Identity · fetched 2026-11-19 -->

# Keyless Authentication with Managed Identity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-Security/README.md](02-Security/README.md)
- [02-Security/azure-content-safety-implementation.md](02-Security/azure-content-safety-implementation.md)
- [02-Security/azure-content-safety.md](02-Security/azure-content-safety.md)
- [02-Security/mcp-best-practices.md](02-Security/mcp-best-practices.md)
- [02-Security/mcp-security-best-practices-2025.md](02-Security/mcp-security-best-practices-2025.md)
- [02-Security/mcp-security-controls-2025.md](02-Security/mcp-security-controls-2025.md)
- [05-AdvancedTopics/README.md](05-AdvancedTopics/README.md)
- [05-AdvancedTopics/mcp-contextengineering/README.md](05-AdvancedTopics/mcp-contextengineering/README.md)
- [05-AdvancedTopics/mcp-foundry-agent-integration/README.md](05-AdvancedTopics/mcp-foundry-agent-integration/README.md)
- [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb](05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_dotnet.ipynb)
- [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb](05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb)
- [05-AdvancedTopics/mcp-integration/README.md](05-AdvancedTopics/mcp-integration/README.md)
- [05-AdvancedTopics/mcp-multi-modality/README.md](05-AdvancedTopics/mcp-multi-modality/README.md)
- [05-AdvancedTopics/mcp-oauth2-demo/README.md](05-AdvancedTopics/mcp-oauth2-demo/README.md)
- [05-AdvancedTopics/mcp-realtimesearch/README.md](05-AdvancedTopics/mcp-realtimesearch/README.md)
- [05-AdvancedTopics/mcp-root-contexts/README.md](05-AdvancedTopics/mcp-root-contexts/README.md)
- [05-AdvancedTopics/mcp-routing/README.md](05-AdvancedTopics/mcp-routing/README.md)
- [05-AdvancedTopics/mcp-sampling/README.md](05-AdvancedTopics/mcp-sampling/README.md)
- [05-AdvancedTopics/mcp-scaling/README.md](05-AdvancedTopics/mcp-scaling/README.md)
- [05-AdvancedTopics/mcp-security-entra/README.md](05-AdvancedTopics/mcp-security-entra/README.md)
- [05-AdvancedTopics/mcp-security/README.md](05-AdvancedTopics/mcp-security/README.md)
- [05-AdvancedTopics/mcp-transport/README.md](05-AdvancedTopics/mcp-transport/README.md)
- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This document explains how to implement keyless authentication using Azure Managed Identity for MCP server deployments on Azure. It covers the use of `DefaultAzureCredential` for eliminating API keys and secrets, configuring RBAC permissions, and implementing secure authentication patterns across MCP components.

For general MCP authentication and authorization concepts, see [5.2 Authentication and Authorization](#5.2). For comprehensive security controls including token validation, see [5.4 Security Best Practices](#5.4). For Entra ID authentication with client secrets and confidential clients, see [5.12 Entra ID Authentication](#5.12).

## Overview

Keyless authentication eliminates the need to store and manage API keys, connection strings, or client secrets in code or configuration files. Instead, Azure Managed Identity provides an automatically managed identity in Microsoft Entra ID that applications use to authenticate to Azure services.

**Core Concept**: Applications running on Azure infrastructure (Azure Container Apps, Azure Functions, Azure App Service, etc.) can authenticate to other Azure services without storing credentials by using their managed identity.

Sources: [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:32-47](), [05-AdvancedTopics/mcp-security-entra/README.md:236-238]()

## Security Benefits

Keyless authentication provides significant security advantages over traditional credential-based authentication:

| Benefit | Traditional Credentials | Managed Identity |
|---------|------------------------|------------------|
| **Secret Storage** | Secrets stored in code/config files | No secrets to store or manage |
| **Credential Rotation** | Manual rotation required | Automatic credential lifecycle management |
| **Secret Exposure Risk** | High risk of leakage via source control | Zero risk - no secrets exist |
| **Access Control** | Shared keys provide broad access | Fine-grained RBAC per identity |
| **Audit Trail** | Limited traceability | Complete identity-based audit logs |
| **Compromise Recovery** | Rotate secrets across all deployments | Revoke specific identity permissions |

**Security Principle**: The MCP specification strongly discourages storing secrets in production environments. Managed identities eliminate this risk entirely by removing the need for secrets.

Sources: [05-AdvancedTopics/mcp-security-entra/README.md:236-238](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:32-47]()

## Managed Identity Types

### System-Assigned Managed Identity

```mermaid
graph LR
    subgraph "Azure Resource"
        App["Container App<br/>Function<br/>App Service"]
        Identity["System-Assigned<br/>Managed Identity<br/>(Lifecycle tied to resource)"]
    end
    
    App --> Identity
    Identity --> EntraID["Microsoft Entra ID"]
    Identity --> RBAC["RBAC Assignments"]
    
    RBAC --> OpenAI["Azure OpenAI"]
    RBAC --> KeyVault["Key Vault"]
    RBAC --> AIFoundry["AI Foundry"]
```

**System-Assigned Managed Identity**
- Lifecycle: Automatically created and deleted with the Azure resource
- Identity: One-to-one relationship with the resource
- Use case: Single application or service requiring authentication
- Availability: Automatically enabled on supported Azure resources

**User-Assigned Managed Identity**
- Lifecycle: Independent resource that can be shared across multiple Azure resources
- Identity: Many-to-many relationship allowing multiple resources to use same identity
- Use case: Multiple applications sharing the same permissions
- Availability: Created as a standalone Azure resource and assigned to resources

Sources: [05-AdvancedTopics/mcp-security-entra/README.md:236-238](), [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:54-82]()

## DefaultAzureCredential Credential Chain

### Credential Discovery Sequence

```mermaid
graph TD
    Start["DefaultAzureCredential.GetToken()"] --> EnvCheck["1. EnvironmentCredential<br/>Check AZURE_CLIENT_ID,<br/>AZURE_CLIENT_SECRET,<br/>AZURE_TENANT_ID"]
    
    EnvCheck -->|Found| EnvAuth["Authenticate with<br/>Service Principal"]
    EnvCheck -->|Not Found| WorkloadCheck["2. WorkloadIdentityCredential<br/>Check AZURE_FEDERATED_TOKEN_FILE"]
    
    WorkloadCheck -->|Found| WorkloadAuth["Authenticate with<br/>Workload Identity"]
    WorkloadCheck -->|Not Found| ManagedCheck["3. ManagedIdentityCredential<br/>Check MSI_ENDPOINT or<br/>IDENTITY_ENDPOINT"]
    
    ManagedCheck -->|Found| ManagedAuth["Authenticate with<br/>Managed Identity"]
    ManagedCheck -->|Not Found| CLICheck["4. AzureCliCredential<br/>Check 'az account' login"]
    
    CLICheck -->|Found| CLIAuth["Use Azure CLI<br/>cached credentials"]
    CLICheck -->|Not Found| VSCheck["5. VisualStudioCredential<br/>Check VS credentials"]
    
    VSCheck -->|Found| VSAuth["Use Visual Studio<br/>credentials"]
    VSCheck -->|Not Found| InteractiveCheck["6. InteractiveBrowserCredential<br/>Fallback option"]
    
    EnvAuth --> Success["Token Acquired"]
    WorkloadAuth --> Success
    ManagedAuth --> Success
    CLIAuth --> Success
    VSAuth --> Success
    InteractiveCheck --> BrowserAuth["Interactive browser<br/>authentication"]
    BrowserAuth --> Success
    
    InteractiveCheck -->|Failed| Error["Authentication Failed"]
```

**DefaultAzureCredential** Implementation

The `DefaultAzureCredential` class implements a credential chain that automatically tries multiple authentication methods in sequence until one succeeds. This enables the same code to work seamlessly across development and production environments.

**Production Environment**: Managed Identity credentials are discovered first, providing keyless authentication without any configuration.

**Development Environment**: Azure CLI or Visual Studio credentials are used automatically if the developer is authenticated locally.

Sources: [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:41-47](), [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:195-197]()

## Azure RBAC Requirements

### Required Role Assignments

MCP servers using managed identity must have appropriate RBAC roles assigned to access Azure services:

```yaml
Azure OpenAI Access:
  role: "Cognitive Services OpenAI User"
  scope: "Azure OpenAI resource or resource group"
  permissions: "Read/write access to Azure OpenAI endpoints"
  
Azure AI Foundry Access:
  role: "AI Developer"
  scope: "Azure AI Foundry project"
  permissions: "Create and manage agents, access project resources"
  
Azure Key Vault Access:
  role: "Key Vault Secrets User"
  scope: "Key Vault resource"
  permissions: "Read secrets for configuration values"
  
Azure Storage Access:
  role: "Storage Blob Data Contributor"
  scope: "Storage account or container"
  permissions: "Read/write blob data"
```

### RBAC Assignment Pattern

```mermaid
graph TB
    subgraph "Azure Resources"
        MCP["MCP Server<br/>(Container App)"]
        MI["Managed Identity"]
    end
    
    subgraph "RBAC Assignments"
        Role1["Cognitive Services<br/>OpenAI User"]
        Role2["AI Developer"]
        Role3["Key Vault<br/>Secrets User"]
    end
    
    subgraph "Azure Services"
        AOAI["Azure OpenAI<br/>Resource"]
        AIF["AI Foundry<br/>Project"]
        KV["Key Vault"]
    end
    
    MCP --> MI
    MI -.->|assigned| Role1
    MI -.->|assigned| Role2
    MI -.->|assigned| Role3
    
    Role1 --> AOAI
    Role2 --> AIF
    Role3 --> KV
```

**Assignment Commands**

```bash
# Assign Cognitive Services OpenAI User role
az role assignment create \
  --assignee <managed-identity-object-id> \
  --role "Cognitive Services OpenAI User" \
  --scope /subscriptions/<subscription-id>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<openai-name>

# Assign AI Developer role
az role assignment create \
  --assignee <managed-identity-object-id> \
  --role "AI Developer" \
  --scope /subscriptions/<subscription-id>/resourceGroups/<rg>/providers/Microsoft.MachineLearningServices/workspaces/<ai-foundry-name>
```

Sources: [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:54-82]()

## Implementation Patterns

### Python Implementation with AIProjectClient

```python
# Import DefaultAzureCredential
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

# Create client with keyless authentication
project_client = AIProjectClient(
    endpoint="https://<project-name>.services.ai.azure.com/api/projects/<project-id>",
    credential=DefaultAzureCredential()
)
```

**Pattern**: The `DefaultAzureCredential()` constructor requires no arguments. It automatically discovers and uses the best available credential source based on the environment.

Sources: [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:175-178](), [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:84-88]()

### .NET Implementation with AIProjectClient

```csharp
using Azure.AI.Projects;
using Azure.Identity;

// Create client with keyless authentication
var projectClient = new PersistentAgentsClient(
    new Uri("https://<project-name>.services.ai.azure.com/api/projects/<project-id>"),
    new DefaultAzureCredential()
);
```

Sources: [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:195-207]()

### Azure Key Vault Integration

```csharp
using Azure.Security.KeyVault.Secrets;
using Azure.Identity;

// Access Key Vault without API keys
var keyVaultUri = configuration["KeyVault:Uri"];
var secretClient = new SecretClient(
    new Uri(keyVaultUri), 
    new DefaultAzureCredential()
);

// Retrieve secrets securely
KeyVaultSecret secret = await secretClient.GetSecretAsync("mcp-server-config");
```

Sources: [05-AdvancedTopics/mcp-security/README.md:91-95]()

### Azure OpenAI Integration

```csharp
using Azure.AI.OpenAI;
using Azure.Identity;

// Connect to Azure OpenAI without API keys
var client = new OpenAIClient(
    new Uri(endpoint), 
    new DefaultAzureCredential()
);

var completionOptions = new ChatCompletionsOptions
{
    DeploymentName = deploymentName,
    Messages = { new ChatMessage(ChatRole.User, prompt) }
};

var response = await client.GetChatCompletionsAsync(completionOptions);
```

Sources: [05-AdvancedTopics/mcp-integration/README.md:49-73]()

## Authentication Flow Architecture

### Production Authentication Flow (Managed Identity)

```mermaid
sequenceDiagram
    participant MCP as "MCP Server<br/>(Container App)"
    participant MI as "Managed Identity<br/>Service"
    participant EntraID as "Microsoft<br/>Entra ID"
    participant AOAI as "Azure OpenAI<br/>API"
    
    MCP->>MI: Request access token<br/>DefaultAzureCredential()
    MI->>EntraID: Authenticate with<br/>managed identity
    EntraID->>EntraID: Verify identity<br/>and RBAC assignments
    EntraID->>MI: Return JWT access token<br/>with appropriate claims
    MI->>MCP: Provide access token
    
    MCP->>AOAI: API request with<br/>Bearer token
    AOAI->>AOAI: Validate token<br/>audience and signature
    AOAI->>MCP: API response
```

**Authentication Steps**:
1. **Token Request**: MCP server calls `DefaultAzureCredential().get_token(scope)` or equivalent
2. **Identity Service**: Managed Identity service intercepts request and obtains identity
3. **Entra ID Validation**: Microsoft Entra ID validates the managed identity and checks RBAC assignments
4. **Token Issuance**: Entra ID issues a time-limited JWT access token with appropriate claims
5. **Service Access**: MCP server uses the token to authenticate to Azure OpenAI or other services
6. **Token Validation**: Target service validates token signature, audience, and expiration

Sources: [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:153-178](), [05-AdvancedTopics/mcp-security/README.md:150-211]()

### Multi-Service Authentication Pattern

```mermaid
graph TB
    subgraph "MCP Server Application"
        AppCode["Application Code"]
        DAC["DefaultAzureCredential"]
    end
    
    subgraph "Credential Resolution"
        MI["ManagedIdentityCredential"]
        Cache["Token Cache"]
    end
    
    subgraph "Azure Services"
        AOAI["Azure OpenAI<br/>gpt-4 deployment"]
        AIF["AI Foundry<br/>Agents API"]
        KV["Key Vault<br/>Secrets"]
        Storage["Blob Storage<br/>Session data"]
    end
    
    AppCode --> DAC
    DAC --> MI
    MI --> Cache
    
    Cache -->|token for scope<br/>cognitiveservices| AOAI
    Cache -->|token for scope<br/>machinelearning| AIF
    Cache -->|token for scope<br/>vault| KV
    Cache -->|token for scope<br/>storage| Storage
```

**Multi-Service Pattern**: A single `DefaultAzureCredential` instance can obtain tokens for multiple Azure services by requesting different scopes. The credential provider automatically caches tokens and handles token refresh.

Sources: [05-AdvancedTopics/mcp-integration/README.md:26-85](), [05-AdvancedTopics/mcp-security/README.md:79-136]()

## Local Development Setup

### Azure CLI Authentication

**Prerequisites for local development**:

```bash
# Install Azure CLI
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# Login to Azure
az login

# Verify authentication
az account show

# Set subscription if needed
az account set --subscription "<subscription-id>"
```

**Developer Workflow**: When developing locally, `DefaultAzureCredential` automatically discovers and uses Azure CLI credentials. This enables the same application code to work identically in development and production without configuration changes.

Sources: [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:54-82]()

### Environment Variable Configuration (Optional)

For scenarios requiring explicit service principal authentication during development:

```bash
export AZURE_CLIENT_ID="<application-id>"
export AZURE_CLIENT_SECRET="<client-secret>"
export AZURE_TENANT_ID="<tenant-id>"
```

**Note**: Environment variable credentials take precedence over Azure CLI credentials in the `DefaultAzureCredential` chain. This approach should only be used when necessary, as it reintroduces secret management concerns.

Sources: [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:72-78]()

### Visual Studio Integration

For .NET developers using Visual Studio:

1. Sign in to Visual Studio with Azure account
2. Navigate to **Tools > Options > Azure Service Authentication**
3. Select the appropriate account
4. `DefaultAzureCredential` will automatically use Visual Studio credentials

Sources: [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:41-47]()

## Production Deployment Patterns

### Azure Container Apps with Managed Identity

```yaml
# Container App configuration with managed identity
identity:
  type: SystemAssigned

properties:
  configuration:
    activeRevisionsMode: Single
    ingress:
      external: true
      targetPort: 8080
  template:
    containers:
      - name: mcp-server
        image: mcr.microsoft.com/mcp-server:latest
        env:
          - name: AZURE_OPENAI_ENDPOINT
            value: "https://<openai-name>.openai.azure.com/"
          - name: AI_FOUNDRY_ENDPOINT
            value: "https://<project>.services.ai.azure.com/api/projects/<id>"
        resources:
          cpu: 0.5
          memory: 1Gi
```

**Deployment Pattern**: The Container App's system-assigned managed identity is automatically configured and available to the application. No credentials need to be configured in environment variables or application settings.

Sources: [05-AdvancedTopics/mcp-oauth2-demo/README.md:80-90]()

### Azure Functions with Managed Identity

```json
{
  "version": "2.0",
  "extensions": {
    "bindings": {
      "managedIdentity": {
        "type": "managedIdentity"
      }
    }
  },
  "values": {
    "AzureWebJobsStorage": "",
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "AZURE_OPENAI_ENDPOINT": "https://<openai>.openai.azure.com/"
  }
}
```

**Function App Configuration**: Enable managed identity in the Azure Portal or CLI, then use `DefaultAzureCredential` in function code. The identity is automatically available within the function execution context.

Sources: [05-AdvancedTopics/mcp-transport/README.md:119-142]()

### Best Practices for Production

| Practice | Implementation |
|----------|---------------|
| **Minimum Permissions** | Assign only required RBAC roles with narrowest scope |
| **Resource Isolation** | Use separate managed identities for different environments (dev/staging/prod) |
| **Audit Logging** | Enable diagnostic logs for all resources accessed by managed identity |
| **Token Caching** | Let SDK handle token caching - avoid manual token management |
| **Network Security** | Combine managed identity with virtual network integration and private endpoints |
| **Identity Type** | Use system-assigned for single-resource scenarios, user-assigned for shared identities |

Sources: [05-AdvancedTopics/mcp-security-entra/README.md:236-238](), [02-Security/mcp-security-controls-2025.md:28-48]()

## Integration with Azure Services

### Azure AI Foundry Agent Integration

```python
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import McpTool

# Initialize project client with keyless auth
project_client = AIProjectClient(
    endpoint="https://<project>.services.ai.azure.com/api/projects/<id>",
    credential=DefaultAzureCredential()
)

# Create MCP tool definition
mcp_tool = McpTool(
    server_label="mslearn",
    server_url="https://learn.microsoft.com/api/mcp",
    allowed_tools=[]
)

# Create agent with MCP tools
with project_client:
    agents_client = project_client.agents
    
    agent = agents_client.create_agent(
        model="gpt-4",
        name="mcp-agent",
        instructions="You are a helpful agent with MCP tool access",
        tools=mcp_tool.definitions
    )
```

**Pattern**: The `AIProjectClient` uses the managed identity to authenticate to Azure AI Foundry. The same identity is used for all subsequent operations including agent creation and MCP tool integration.

Sources: [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:175-218](), [05-AdvancedTopics/mcp-foundry-agent-integration/README.md:84-115]()

### Azure Key Vault Secret Management

```python
from azure.keyvault.secrets import SecretClient
from azure.identity import DefaultAzureCredential

# Access Key Vault without storing credentials
credential = DefaultAzureCredential()
secret_client = SecretClient(
    vault_url="https://<vault-name>.vault.azure.net/",
    credential=credential
)

# Retrieve configuration secrets
mcp_config = secret_client.get_secret("mcp-server-config").value
api_endpoints = secret_client.get_secret("external-api-endpoints").value
```

**Security Pattern**: Configuration values and secrets are stored in Key Vault and retrieved at runtime using managed identity. No secrets are stored in application code or environment variables.

Sources: [05-AdvancedTopics/mcp-security/README.md:91-95](), [05-AdvancedTopics/mcp-security-entra/README.md:236-238]()

## Troubleshooting Common Issues

### Issue: DefaultAzureCredential Cannot Acquire Token

**Symptoms**: `CredentialUnavailableError` or `ClientAuthenticationError` when calling Azure services.

**Diagnostic Steps**:
```bash
# Verify Azure CLI authentication
az account show

# Check managed identity status (for Azure resources)
az identity show --ids /subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.ManagedIdentity/userAssignedIdentities/<identity>

# Verify RBAC assignments
az role assignment list --assignee <managed-identity-object-id>
```

**Common Causes**:
1. **Local Development**: Azure CLI not authenticated (`az login` required)
2. **Production**: Managed identity not enabled on Azure resource
3. **Permissions**: Missing RBAC role assignments
4. **Scope**: Token requested for incorrect scope/resource

Sources: [05-AdvancedTopics/mcp-foundry-agent-integration/mcp_support_python.ipynb:54-82]()

### Issue: Token Validation Failures

**Symptoms**: `401 Unauthorized` responses from Azure services despite successful token acquisition.

**Diagnostic Steps**:
```python
# Enable credential logging for debugging
import logging
logging.basicConfig(level=logging.DEBUG)

# Decode token to verify claims (use jwt.io or jwt libraries)
import jwt
decoded = jwt.decode(token, options={"verify_signature": False})
print(f"Audience: {decoded.get('aud')}")
print(f"Scopes: {decoded.get('scp')}")
print(f"Object ID: {decoded.get('oid')}")
```

**Common Causes**:
1. **Audience Mismatch**: Token requested for wrong scope
2. **Expired Token**: Token expired before use (rare - SDK handles refresh)
3. **Wrong Resource**: RBAC assignment on wrong resource or scope
4. **Role Propagation**: RBAC assignment not yet propagated (can take 5-10 minutes)

Sources: [05-AdvancedTopics/mcp-security/README.md:150-211](), [02-Security/mcp-security-controls-2025.md:66-81]()

### Issue: Performance Degradation from Token Acquisition

**Symptoms**: Slow API calls due to repeated authentication.

**Solution**: Ensure proper token caching:
```python
# Correct: Reuse credential instance
credential = DefaultAzureCredential()
client1 = AIProjectClient(endpoint=endpoint1, credential=credential)
client2 = OpenAIClient(endpoint=endpoint2, credential=credential)

# Incorrect: Creating new credential instances
client1 = AIProjectClient(endpoint=endpoint1, credential=DefaultAzureCredential())
client2 = OpenAIClient(endpoint=endpoint2, credential=DefaultAzureCredential())
```

**Explanation**: `DefaultAzureCredential` caches tokens internally. Reusing the same credential instance across multiple clients enables token reuse and avoids unnecessary authentication requests.

Sources: [05-AdvancedTopics/mcp-integration/README.md:26-85]()

## Security Considerations

### Token Validation Requirements

Even with managed identity, MCP servers must implement proper token validation:

```yaml
Token Validation (MANDATORY):
  audience_claim: "Verify token issued for MCP server"
  issuer_claim: "Validate token from Microsoft Entra ID"
  signature: "Cryptographic verification of token"
  expiration: "Enforce token lifetime limits"
  
Token Anti-Patterns (PROHIBITED):
  token_passthrough: "MUST NOT forward tokens to downstream services"
  session_auth: "MUST NOT use sessions for authentication"
  unvalidated_tokens: "MUST validate ALL tokens"
```

**Critical Requirement**: MCP servers **MUST NOT** accept tokens not explicitly issued for the MCP server, even when using managed identity for outbound authentication.

Sources: [02-Security/mcp-security-controls-2025.md:9-18](), [02-Security/mcp-best-practices.md:9-13]()

### Least Privilege Access

```mermaid
graph TB
    subgraph "Managed Identity"
        MI["MCP Server<br/>Managed Identity"]
    end
    
    subgraph "Minimum Required Roles"
        R1["Cognitive Services<br/>OpenAI User<br/>(NOT Contributor)"]
        R2["AI Developer<br/>(NOT Owner)"]
        R3["Key Vault Secrets User<br/>(NOT Admin)"]
    end
    
    subgraph "Resource Scope"
        Specific["Specific Resources<br/>or Resource Groups<br/>(NOT Subscription)"]
    end
    
    MI --> R1
    MI --> R2
    MI --> R3
    
    R1 --> Specific
    R2 --> Specific
    R3 --> Specific
```

**Principle**: Assign the minimum RBAC role required for functionality, scoped to the narrowest resource boundary possible. Avoid contributor or owner roles, and avoid subscription-level assignments.

Sources: [02-Security/mcp-security-controls-2025.md:38-50](), [02-Security/mcp-best-practices.md:24-28]()

### Audit and Monitoring

Enable comprehensive logging for managed identity usage:

```bash
# Enable diagnostic logs for Azure OpenAI
az monitor diagnostic-settings create \
  --resource /subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<openai> \
  --name "openai-diagnostics" \
  --logs '[{"category": "Audit", "enabled": true}]' \
  --workspace /subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.OperationalInsights/workspaces/<workspace>

# Query authentication events
az monitor log-analytics query \
  --workspace <workspace-id> \
  --analytics-query "AzureDiagnostics | where Category == 'Audit' and identity_claim_oid_g == '<managed-identity-oid>' | project TimeGenerated, OperationName, ResultType, CallerIpAddress"
```

**Monitoring Requirements**: Track all access by managed identity including successful and failed authentication attempts, accessed resources, and anomalous usage patterns.

Sources: [02-Security/mcp-security-controls-2025.md:212-243](), [05-AdvancedTopics/mcp-security/README.md:214-258]()

---

