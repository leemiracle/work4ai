<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Agents · page 3 Authentication and Authorization · fetched 2026-11-22 -->

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dotnet/auto-signin/AspNetExtensions.cs](samples/dotnet/auto-signin/AspNetExtensions.cs)
- [samples/dotnet/azure-ai-streaming/AspNetExtensions.cs](samples/dotnet/azure-ai-streaming/AspNetExtensions.cs)
- [samples/dotnet/copilotstudio-skill/AspNetExtensions.cs](samples/dotnet/copilotstudio-skill/AspNetExtensions.cs)
- [samples/dotnet/genesys-handoff/AspNetExtensions.cs](samples/dotnet/genesys-handoff/AspNetExtensions.cs)
- [samples/dotnet/multiagent/AspNetExtensions.cs](samples/dotnet/multiagent/AspNetExtensions.cs)
- [samples/dotnet/obo-authorization/AspNetExtensions.cs](samples/dotnet/obo-authorization/AspNetExtensions.cs)
- [samples/dotnet/proactive/AspNetExtensions.cs](samples/dotnet/proactive/AspNetExtensions.cs)
- [samples/dotnet/quickstart/AspNetExtensions.cs](samples/dotnet/quickstart/AspNetExtensions.cs)
- [samples/dotnet/semantic-kernel-multiturn/AspNetExtensions.cs](samples/dotnet/semantic-kernel-multiturn/AspNetExtensions.cs)

</details>



This page provides a high-level overview of authentication and authorization patterns within the Microsoft 365 Agents SDK. The SDK handles two primary security domains: **bot service authentication** (bot-to-service communication via Azure Bot Service and agent-to-agent protocols) and **user authentication** (user OAuth flows, auto sign-in, and On-Behalf-Of token exchanges).

As a parent page, this section introduces the core concepts and links to detailed child pages for implementation specifics.

---

## Architecture Overview

The authentication stack relies on ASP.NET extension methods, JWT bearer token validation, and connection managers to secure incoming and outgoing activities.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        AspNet["AspNetExtensions.AddAgentAspNetAuthentication"]
        TokenOpt["TokenValidationOptions"]
        MsalMgr["MsalConnectionManager"]
        AgentApp["AgentApplication"]
    end
    
    subgraph "NaturalLanguageSpace"
        Incoming["Incoming Activity"]
        BotSvc["Azure Bot Service"]
        UserOAuth["User OAuth Flow"]
        OBOEx["OBO Token Exchange"]
    end
    
    Incoming --> AspNet
    AspNet --> TokenOpt
    TokenOpt --> AgentApp
    AgentApp --> MsalMgr
    MsalMgr --> BotSvc
    AgentApp --> UserOAuth
    AgentApp --> OBOEx
```
Sources: [samples/dotnet/semantic-kernel-multiturn/AspNetExtensions.cs:42-45](), [samples/dotnet/auto-signin/AspNetExtensions.cs:42-45]()

---

## 3.1 Bot Authentication

Bot authentication verifies the identity of the agent when interacting with the Azure Bot Service or other agents. The SDK uses JWT token validation configured via extensions like `AddAgentAspNetAuthentication` to inspect incoming bearer tokens against expected audiences, tenants, and issuer configurations.

For detailed information on JWT validation, `AspNetExtensions` options, and Azure Bot Service issuer handling, see [Bot Authentication](#3.1).

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        Ext["AspNetExtensions.AddAgentAspNetAuthentication"]
        Options["TokenValidationOptions"]
        Constants["AuthenticationConstants"]
    end
    
    subgraph "NaturalLanguageSpace"
        CloudCheck["Verify Issuer & Tenant"]
        Audience["Validate ClientId Audience"]
    end
    
    Ext --> Options
    Options --> Constants
    Constants --> CloudCheck
    CloudCheck --> Audience
```
Sources: [samples/dotnet/semantic-kernel-multiturn/AspNetExtensions.cs:42-45](), [samples/dotnet/semantic-kernel-multiturn/AspNetExtensions.cs:124-144]()

---

## 3.2 User Authentication

User authentication manages OAuth flows, allowing agents to act on behalf of users by acquiring tokens for external APIs like Microsoft Graph or GitHub. Features include auto sign-in handlers, per-route authorization decorators, and sign-in/sign-out lifecycle management.

For detailed flows, auto sign-in configurations, and Graph access patterns, see [User Authentication](#3.2).

Sources: [samples/python/auto-signin/src/agent.py:28-52]()

---

## 3.3 On-Behalf-Of (OBO) Authorization

On-Behalf-Of (OBO) authorization supports token exchange patterns where an agent receives an incoming user token and exchanges it with Microsoft Entra ID for a downstream service token (such as for Microsoft Copilot Studio or custom APIs).

For the complete sequence diagram, scope configurations, and token exchange implementation, see [On-Behalf-Of (OBO) Authorization](#3.3).

Sources: [samples/python/obo-authorization/src/agent.py:27-61]()

---

## 3.4 Agentic Identity

Agentic identity introduces modern agent-to-agent architectures, including Entra Agent ID blueprints, agent identities, agentic users, and sidecar deployment models.

For architectural patterns and sidecar sample configurations, see [Agentic Identity](#3.4).

Sources: [samples/python/obo-authorization/env.TEMPLATE:1-10]()

---

## 3.5 Configuration Schema and Connections

Agents use a canonical JSON configuration schema to manage connections, `connectionsMap`, cloud adapter options, `outboundHostValidator`, and `userAuthorization` handlers. This structure is validated via test harnesses and CI pipelines.

For schema definitions and environment variable mappings, see [Configuration Schema and Connections](#3.5).

Sources: [samples/python/obo-authorization/env.TEMPLATE:1-4]()

---

