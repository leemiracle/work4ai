<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · page 5 Security and Authentication · fetched 2026-11-22 -->

# Security and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentgateway/src/http/auth/mod.rs](crates/agentgateway/src/http/auth/mod.rs)
- [crates/agentgateway/src/http/auth/tests.rs](crates/agentgateway/src/http/auth/tests.rs)

</details>



This page provides a high-level overview of authentication, authorization, and security mechanisms employed in Agentgateway. The system implements defense-in-depth across multiple security planes: inbound frontend authentication (validating clients), dynamic authorization policies (controlling access), external authorization delegation, and outbound backend authentication (securing upstream connections).

For detailed configuration and implementation of each mechanism, see the corresponding child pages:
- [JWT Authentication](#5.1) — JWT validation, JWKS URL resolution, provider configuration, and claim extraction.
- [API Key and Basic Authentication](#5.2) — API key extraction, Basic auth validation, and credential handling.
- [OIDC Browser Authentication](#5.3) — Browser-native OIDC flow, PKCE, session cookie management, and callback handling.
- [Authorization Rules](#5.4) — CEL-based authorization expressions, RBAC for MCP/A2A, and deny policies.
- [External Authorization (ExtAuthz)](#5.5) — External authorization service integration (gRPC and HTTP), caching, and dynamic metadata.
- [Backend Authentication](#5.6) — Backend TLS, client certificates, AWS signing, GCP/Azure credentials.
- [OAuth Token Exchange and Cross-App Access](#5.7) — OAuth token exchange policy, RFC 8693/7523, and ID-JAG Cross-App Access.

---

## Security Architecture Overview

Agentgateway orchestrates security checks within the proxy pipeline by extracting credentials, validating tokens or keys, and evaluating authorization policies. These checks populate typed request extensions and CEL evaluation contexts, enabling flexible policy enforcement.

The following diagram maps key system names in natural language to code entities handling security flows:

### Diagram: Security Layer Architecture - Natural Language to Code Entity Mapping

```mermaid
graph TB
  CLIENTS["Clients"]
  HTTP_PROXY["proxy::httpproxy"]
  JWT_MODULE["http::jwt::Jwt"]
  APIKEY_MODULE["http::apikey::APIKeyAuthentication"]
  AUTHZ_SET["http::authorization::HTTPAuthorizationSet"]
  MCP_AUTHZ_SET["mcp::rbac::McpAuthorizationSet"]
  CEL_EXECUTOR["cel::Executor"]
  BACKEND_AUTH["http::auth::BackendAuthKind"]
  BACKENDS["Backend Services"]
  JWKS_SOURCE["serdes::FileInlineOrRemote"]

  CLIENTS --> HTTP_PROXY

  HTTP_PROXY --> JWT_MODULE
  HTTP_PROXY --> APIKEY_MODULE
  JWT_MODULE -.-> JWKS_SOURCE

  JWT_MODULE -.-> CEL_EXECUTOR
  APIKEY_MODULE -.-> CEL_EXECUTOR

  HTTP_PROXY --> AUTHZ_SET
  HTTP_PROXY --> MCP_AUTHZ_SET
  AUTHZ_SET --> CEL_EXECUTOR
  MCP_AUTHZ_SET --> CEL_EXECUTOR

  HTTP_PROXY --> BACKEND_AUTH
  BACKEND_AUTH --> BACKENDS
```

This architecture shows how client requests pass through the HTTP proxy, which handles different authentication mechanisms via dedicated modules (`Jwt`, `APIKeyAuthentication`). Authenticated credentials feed into HTTP and MCP authorization sets, which use the CEL expression engine for dynamic policy evaluation. Backend authentication is then applied on outbound requests to upstream backends using variants defined in `BackendAuthKind` [crates/agentgateway/src/http/auth/mod.rs:72-115]().

Sources:  
[crates/agentgateway/src/http/auth/mod.rs:72-115]()  
[crates/agentgateway/src/http/jwt.rs]()  

### Security Planes Summary

| Security Plane       | Direction | Core Components                                             | Storage Location                        |
|----------------------|-----------|-------------------------------------------------------------|---------------------------------------|
| **Frontend Security** | Inbound   | `Jwt`, `APIKeyAuthentication`, `BasicAuthentication`, OIDC  | Populated in request extensions       |
| **Authorization**    | Enforcement | `HTTPAuthorizationSet`, `McpAuthorizationSet`               | Evaluated with `cel::Executor`         |
| **Backend Security** | Outbound  | `BackendAuth`, Cloud Auth (`AwsAuth`, `GcpAuth`, `AzureAuth`), Token Exchange | Injected into upstream requests       |

Sources:  
[crates/agentgateway/src/http/auth/mod.rs:117-124]()  
[crates/agentgateway/src/http/auth/aws.rs:29-70]()  
[crates/agentgateway/src/http/auth/azure.rs:60-68]()  
[crates/agentgateway/src/http/auth/gcp.rs:27-58]()

---

## Frontend Security Components

Agentgateway supports multiple authentication mechanisms for client requests, extracting credentials from headers, cookies, query parameters, or other configured locations. Credentials are validated against configured providers or keys, and upon success, structured claims are attached to the request context for downstream policy evaluation. Basic authentication uses `.htpasswd` files and validates against `BasicAuthentication` [crates/agentgateway/src/http/basicauth.rs:66-79]().

For JWT validation, JWKS URL resolution, and claim extraction details, see [JWT Authentication](#5.1). For API key and Basic authentication credential handling, see [API Key and Basic Authentication](#5.2). For browser-native OIDC flows and session management, see [OIDC Browser Authentication](#5.3).

Sources:  
[crates/agentgateway/src/http/auth/mod.rs:1-8]()  
[crates/agentgateway/src/http/basicauth.rs:66-79]()

---

## Authorization Rules and External Authorization

Authorization is enforced after successful authentication, using flexible, dynamic rules expressed in CEL (Common Expression Language). Agentgateway supports role-based access control (RBAC) policies and explicit deny policies. For detailed policy syntax, evaluation semantics, and MCP/A2A RBAC, see [Authorization Rules](#5.4).

Additionally, authorization decisions can be delegated to external services via gRPC or HTTP. For external service integration, caching, and dynamic metadata, see [External Authorization (ExtAuthz)](#5.5).

Sources:  
[crates/agentgateway/src/http/auth/mod.rs:152-168]()

---

## Backend Authentication and Cloud Credentials

Securing outbound connections to upstream backends is managed by `BackendAuth` and its variants in `BackendAuthKind`, supporting direct credential forwarding, static or dynamic secret injection, and cloud provider authentication [crates/agentgateway/src/http/auth/mod.rs:72-124]().

- **AWS Authentication (`AwsAuth`)**: Supports explicit key configuration and implicit ambient resolution, including STS `AssumeRole` with dynamic session names and session tags evaluated via CEL expressions [crates/agentgateway/src/http/auth/aws.rs:29-167]() [crates/agentgateway/src/http/auth/tests.rs:38-164]().
- **Azure Authentication (`AzureAuth`)**: Supports explicit client secrets, managed identities, workload identities, and developer tool chains [crates/agentgateway/src/http/auth/azure.rs:17-97]().
- **Google Cloud Authentication (`GcpAuth`)**: Supports ID token and access token fetching using application default credentials (ADC) or explicit service account JSON [crates/agentgateway/src/http/auth/gcp.rs:27-58]().
- **OAuth Token Exchange and Cross-App Access**: Implements token exchange policies and ID-JAG Cross-App Access [crates/agentgateway/src/http/auth/mod.rs:103-107]().

For detailed configuration, see [Backend Authentication](#5.6) and [OAuth Token Exchange and Cross-App Access](#5.7).

Sources:  
[crates/agentgateway/src/http/auth/mod.rs:72-115]()  
[crates/agentgateway/src/http/auth/aws.rs:29-167]()  
[crates/agentgateway/src/http/auth/azure.rs:17-97]()  
[crates/agentgateway/src/http/auth/gcp.rs:27-58]()  
[crates/agentgateway/src/http/auth/tests.rs:38-164]()

---

# Summary Diagrams Bridging Natural Language to Code Entities

### Diagram 1: Frontend Authentication Flows to Code Modules

```mermaid
graph LR
  ClientReq["ClientRequest"]
  JwtMod["http::jwt::Jwt"]
  ApikeyMod["http::apikey::APIKeyAuthentication"]
  BasicAuthMod["http::basicauth::BasicAuthentication"]
  ReqExt["http::Extensions"]

  ClientReq --> JwtMod
  ClientReq --> ApikeyMod
  ClientReq --> BasicAuthMod
  JwtMod --> ReqExt
  ApikeyMod --> ReqExt
  BasicAuthMod --> ReqExt
```

Sources:  
[crates/agentgateway/src/http/auth/mod.rs:27-33]()  
[crates/agentgateway/src/http/basicauth.rs:66-79]()

### Diagram 2: Backend Authentication and Cloud Auth Routing

```mermaid
graph LR
  BackendAuth["http::auth::BackendAuth"]
  AuthKind["http::auth::BackendAuthKind"]
  AwsAuth["http::auth::aws::AwsAuth"]
  AzureAuth["http::auth::azure::AzureAuth"]
  GcpAuth["http::auth::gcp::GcpAuth"]
  Upstream["UpstreamBackend"]

  BackendAuth --> AuthKind
  AuthKind --> AwsAuth
  AuthKind --> AzureAuth
  AuthKind --> GcpAuth
  AwsAuth --> Upstream
  AzureAuth --> Upstream
  GcpAuth --> Upstream
```

Sources:  
[crates/agentgateway/src/http/auth/mod.rs:72-124]()  
[crates/agentgateway/src/http/auth/aws.rs:29-70]()  
[crates/agentgateway/src/http/auth/azure.rs:60-68]()  
[crates/agentgateway/src/http/auth/gcp.rs:27-58]()

---

