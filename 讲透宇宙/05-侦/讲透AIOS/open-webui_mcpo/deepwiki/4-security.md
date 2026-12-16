<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/mcpo · page 4 Security · fetched 2026-11-16 -->

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/utils/auth.py](src/mcpo/utils/auth.py)
- [src/mcpo/utils/oauth.py](src/mcpo/utils/oauth.py)

</details>



This page documents MCPO's comprehensive security architecture, including transport encryption, authentication mechanisms, authorization controls, and secure communication patterns. MCPO implements defense-in-depth security with multiple configurable layers to protect both the gateway itself and communications with backend MCP servers.

For specific implementation details on API Key authentication, see [API Key Authentication](#4.1). For OAuth 2.0 configuration, see [OAuth 2.0 Integration](#4.2). For header management and transport security, see [Header Forwarding & CORS](#4.3).

## Security Architecture Overview

MCPO's security model consists of three primary layers that work together to provide comprehensive protection:

**Security Layers:**

| Layer | Components | Protection Scope |
|-------|-----------|------------------|
| **Transport Layer** | TLS/SSL encryption | Data in transit between clients and MCPO |
| **Application Layer** | `APIKeyMiddleware`, CORS, Strict Auth Mode | Request authentication and origin validation |
| **Backend Layer** | OAuth 2.0, Header Filtering | Secure communication with MCP servers |

### Security Components and Data Flow

The following diagram maps security components to their implementation classes and logic in the codebase.

```mermaid
graph TB
    subgraph "Client Layer"
        Client["HTTP/HTTPS Client"]
    end
    
    subgraph "MCPO Gateway Security Layers"
        TLS["TLS/SSL Layer<br/>[uvicorn.run ssl_ params]"]
        CORS["CORSMiddleware<br/>[fastapi.middleware.cors]"]
        APIKey["APIKeyMiddleware<br/>[src/mcpo/utils/auth.py]"]
        StrictAuth{"Strict Auth Mode<br/>[--strict-auth flag]"}
        
        Client --> TLS
        TLS --> CORS
        CORS --> APIKey
        APIKey --> StrictAuth
    end
    
    subgraph "Request Processing"
        Docs["/docs endpoint"]
        Tools["Tool endpoints<br/>[POST /{tool_name}]"]
        
        StrictAuth -->|strict_auth=false| Docs
        StrictAuth -->|strict_auth=true| APIKey
        StrictAuth --> Tools
    end
    
    subgraph "Backend Communication Security"
        HeaderFilter["Header Filtering<br/>[process_headers_for_server]"]
        OAuth["OAuth Provider<br/>[src/mcpo/utils/oauth.py]"]
        
        Tools --> HeaderFilter
        HeaderFilter -->|OAuth configured| OAuth
    end
    
    subgraph "MCP Servers"
        StreamHTTP["streamablehttp_client<br/>[mcp.client.http]"]
        OtherServers["stdio_client, sse_client<br/>[mcp.client.stdio/sse]"]
        
        OAuth --> StreamHTTP
        HeaderFilter --> OtherServers
    end
```

**Sources:** [src/mcpo/main.py:1-843](), [src/mcpo/utils/auth.py:39-42](), [src/mcpo/utils/oauth.py:14-15]()

## Transport Layer Security

MCPO supports TLS/SSL encryption to protect data in transit. This is configured via command-line flags that specify the certificate and private key files.

- **SSL Configuration**: [src/mcpo/main.py:611-612]()
- **Server Startup with SSL**: [src/mcpo/main.py:760-768]()

The TLS configuration is passed to the underlying `uvicorn` server, ensuring all incoming traffic is encrypted before reaching the FastAPI application.

## Application Layer Security

### API Key Authentication

MCPO implements an `APIKeyMiddleware` that supports both **Bearer Token** and **Basic Auth** schemes.

```mermaid
graph LR
    subgraph "src/mcpo/utils/auth.py"
        Middleware["APIKeyMiddleware"]
        VerifyFunc["get_verify_api_key"]
    end

    Request["Incoming Request"] --> Middleware
    Middleware -->|"Check Authorization Header"| HeaderType{Header Type}
    
    HeaderType -->|"Bearer <key>"| Bearer["Compare token to api_key"]
    HeaderType -->|"Basic <base64>"| Basic["Decode and compare password to api_key"]
    
    Bearer --> Result
    Basic --> Result
    Result{Match?} -->|Yes| Next["call_next(request)"]
    Result -->|No| Error["401/403 JSONResponse"]
```

- **Middleware Definition**: [src/mcpo/utils/auth.py:39-101]()
- **Dependency Injection Logic**: [src/mcpo/utils/auth.py:19-36]()

For details, see [API Key Authentication](#4.1).

### Strict Authentication Mode

The `--strict-auth` flag determines if documentation and OpenAPI schemas are protected by the API key.
- **Implementation**: [src/mcpo/main.py:174-175](), [src/mcpo/main.py:681-682]()

### CORS (Cross-Origin Resource Sharing)

MCPO uses `CORSMiddleware` to manage cross-origin requests, defaulting to `allow_origins=["*"]` unless configured otherwise via `--cors-allow-origins`.
- **Main App CORS**: [src/mcpo/main.py:672-678]()
- **Sub-app CORS**: [src/mcpo/main.py:139-145]()

For details, see [Header Forwarding & CORS](#4.3).

## OAuth 2.0 Integration

For `streamable-http` servers, MCPO supports full OAuth 2.0 flows, including dynamic client registration and token persistence.

### OAuth Components

MCPO provides specialized storage classes for tokens:
- **`InMemoryTokenStorage`**: [src/mcpo/utils/oauth.py:55-74]()
- **`FileTokenStorage`**: [src/mcpo/utils/oauth.py:76-123]()

It also includes a local `CallbackServer` to handle the redirect from the OAuth provider:
- **`CallbackServer`**: [src/mcpo/utils/oauth.py:174-210]()

The `OAuthClientProvider` is integrated during the server lifespan if an `oauth` configuration is detected for a specific server:
- **OAuth Integration**: [src/mcpo/main.py:517-536]()

For details, see [OAuth 2.0 Integration](#4.2).

## Security Configuration Matrix

| Feature | Implementation | Configuration |
|---------|----------------|---------------|
| **Auth Middleware** | `APIKeyMiddleware` | `--api-key` |
| **TLS/SSL** | `uvicorn.Config` | `--ssl-certfile`, `--ssl-keyfile` |
| **OAuth 2.0** | `OAuthClientProvider` | `oauth` section in `config.json` |
| **Token Storage** | `FileTokenStorage` | `storage_type: "file"` in config |
| **CORS** | `CORSMiddleware` | `--cors-allow-origins` |

**Sources:** [src/mcpo/utils/auth.py:39-42](), [src/mcpo/utils/oauth.py:76-78](), [src/mcpo/main.py:672-678]()

---

