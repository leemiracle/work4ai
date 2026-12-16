<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/python-sdk · page 7 Server-Side Authentication · fetched 2026-11-19 -->

# Server-Side Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/servers/simple-auth/README.md](examples/servers/simple-auth/README.md)
- [examples/servers/simple-auth/mcp_simple_auth/legacy_as_server.py](examples/servers/simple-auth/mcp_simple_auth/legacy_as_server.py)
- [examples/servers/simple-auth/mcp_simple_auth/server.py](examples/servers/simple-auth/mcp_simple_auth/server.py)
- [src/mcp/server/auth/handlers/authorize.py](src/mcp/server/auth/handlers/authorize.py)
- [src/mcp/server/auth/handlers/register.py](src/mcp/server/auth/handlers/register.py)
- [src/mcp/server/auth/handlers/revoke.py](src/mcp/server/auth/handlers/revoke.py)
- [src/mcp/server/auth/handlers/token.py](src/mcp/server/auth/handlers/token.py)
- [src/mcp/server/auth/middleware/client_auth.py](src/mcp/server/auth/middleware/client_auth.py)
- [src/mcp/server/auth/provider.py](src/mcp/server/auth/provider.py)
- [src/mcp/server/auth/routes.py](src/mcp/server/auth/routes.py)
- [src/mcp/server/auth/settings.py](src/mcp/server/auth/settings.py)
- [tests/server/auth/test_routes.py](tests/server/auth/test_routes.py)

</details>



Server-side authentication enables MCP servers to protect resources and tools with OAuth 2.1 authentication. MCP servers act as **Resource Servers (RS)** that validate access tokens issued by separate **Authorization Servers (AS)**. This architecture follows the [MCP Authorization Specification](https://modelcontextprotocol.io/specification/2025-06-18/basic/authorization) and implements RFC 9728 (Protected Resource Metadata) for discovery.

For client-side OAuth implementation, see [Authentication & Authorization](#3.4). For handler-level authorization patterns, see [Token Verification & Authorization](#7.1). For AS configuration details, see [Authorization Server Configuration](#7.2).

## OAuth 2.1 Resource Server Architecture

MCP servers implement the Resource Server role in the OAuth 2.1 architecture. Servers validate bearer tokens but delegate user authentication and token issuance to an external Authorization Server.

### Component Architecture

```mermaid
graph TB
    subgraph "External Systems"
        AS["Authorization Server<br/>(OAuth AS)"]
        Client["MCP Client<br/>(with OAuthClientProvider)"]
    end
    
    subgraph "MCP Server Stack"
        subgraph "Middleware Chain"
            AuthMW["ClientAuthenticator<br/>client_auth.py:19-119"]
            TokenH["TokenHandler<br/>token.py:84-180"]
        end
        
        subgraph "Auth Components"
            Verifier["TokenVerifier<br/>provider.py:123-129<br/>(Protocol)"]
            AccessTok["AccessToken<br/>provider.py:52-60"]
            AuthProv["OAuthAuthorizationServerProvider<br/>provider.py:137-214"]
        end
        
        subgraph "Configuration"
            AuthSettings["AuthSettings<br/>settings.py:15-43"]
            RegOpts["ClientRegistrationOptions<br/>settings.py:4-9"]
        end
        
        subgraph "Discovery Endpoints"
            PRMRoute["/.well-known/oauth-protected-resource<br/>routes.py:202"]
            OAuthMetaRoute["/.well-known/oauth-authorization-server<br/>routes.py:94"]
        end
        
        subgraph "Handlers"
            RegH["RegistrationHandler<br/>register.py:28-148"]
            AuthH["AuthorizationHandler<br/>authorize.py:67-214"]
            RevH["RevocationHandler<br/>revoke.py:32-87"]
        end
    end
    
    Client -->|"1. Token Request"| TokenH
    TokenH -->|"2. Authenticate Client"| AuthMW
    AuthMW -->|"3. Verify Credentials"| AuthProv
    AuthProv -->|"4. Return Client Info"| AuthMW
    TokenH -->|"5. Issue AccessToken"| AuthProv
    
    Client -.->|"Discovery: GET"| PRMRoute
    Client -.->|"Discovery: GET"| OAuthMetaRoute
    
    AuthSettings -.->|"Configures"| PRMRoute
    AuthSettings -.->|"Configures"| OAuthMetaRoute
    
    AS -.->|"Introspection/Verification"| Verifier
```

**Sources**: [src/mcp/server/auth/provider.py:52-214](), [src/mcp/server/auth/settings.py:15-43](), [src/mcp/server/auth/routes.py:67-150](), [src/mcp/server/auth/middleware/client_auth.py:19-119]()

### Key Components

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `TokenVerifier` | Protocol defining token validation interface for Resource Servers | [src/mcp/server/auth/provider.py:123-129]() |
| `OAuthAuthorizationServerProvider` | Protocol for implementing an Authorization Server (AS) | [src/mcp/server/auth/provider.py:137-214]() |
| `ClientAuthenticator` | Validates client credentials (secret basic/post) during token exchange | [src/mcp/server/auth/middleware/client_auth.py:19-119]() |
| `AuthSettings` | Configuration for issuer, scopes, and resource identifiers | [src/mcp/server/auth/settings.py:15-43]() |
| `TokenHandler` | Processes `/token` requests for code, refresh, and JWT-bearer grants | [src/mcp/server/auth/handlers/token.py:84-180]() |

**Sources**: [src/mcp/server/auth/provider.py:123-214](), [src/mcp/server/auth/middleware/client_auth.py:19-119](), [src/mcp/server/auth/settings.py:15-43](), [src/mcp/server/auth/handlers/token.py:84-180]()

## Token Verification Flow

MCP servers can operate in two modes: as a standalone **Resource Server (RS)** validating external tokens, or as a combined **Authorization Server (AS)**. In RS mode, the server uses a `TokenVerifier` to check bearer tokens provided by clients.

### Introspection Sequence (Resource Server Mode)

```mermaid
sequenceDiagram
    participant Client
    participant RS as MCPServer (Resource Server)
    participant Verifier as IntrospectionTokenVerifier
    participant AS as Authorization Server
    
    Client->>RS: Call Tool / Read Resource<br/>Authorization: Bearer <token>
    RS->>Verifier: verify_token(token)
    Verifier->>AS: POST /introspect (RFC 7662)
    AS-->>Verifier: { active: true, scope: "user", ... }
    Verifier-->>RS: AccessToken(client_id, scopes, ...)
    RS->>RS: Check required_scopes
    RS-->>Client: Tool Result
```

**Sources**: [examples/servers/simple-auth/mcp_simple_auth/server.py:48-96](), [src/mcp/server/auth/provider.py:123-129]()

## Authorization Server Implementation

When acting as an Authorization Server, the SDK provides handlers for the full OAuth 2.1 lifecycle, including dynamic client registration (RFC 7591) and token revocation (RFC 7009).

### Authorization & Token Handlers
- **`AuthorizationHandler`**: Implements the `/authorize` endpoint supporting the `code` grant type with mandatory PKCE (`S256`) [src/mcp/server/auth/handlers/authorize.py:67-214]().
- **`TokenHandler`**: Handles `/token` exchanges. It supports `authorization_code`, `refresh_token`, and the `jwt-bearer` grant for SEP-990 Identity Assertion [src/mcp/server/auth/handlers/token.py:142-180]().
- **`RegistrationHandler`**: Implements dynamic client registration, allowing clients to obtain `client_id` and `client_secret` programmatically [src/mcp/server/auth/handlers/register.py:32-148]().

**Sources**: [src/mcp/server/auth/handlers/authorize.py:67-214](), [src/mcp/server/auth/handlers/token.py:84-180](), [src/mcp/server/auth/handlers/register.py:32-148]()

## Discovery and Metadata

MCP servers expose discovery endpoints to enable client auto-configuration. These follow RFC 9728 (Protected Resource Metadata) and RFC 8414 (OAuth Authorization Server Metadata).

### Discovery Endpoints
- **Protected Resource Metadata**: `/.well-known/oauth-protected-resource` identifies the AS that protects the MCP server [src/mcp/server/auth/routes.py:202]().
- **Authorization Server Metadata**: `/.well-known/oauth-authorization-server` advertises endpoints for authorization, token, and registration [src/mcp/server/auth/routes.py:94]().

### Identity Assertion (SEP-990)
The SDK supports **Identity Assertion JWT Authorization Grants** (ID-JAG). This allows enterprise identity providers to issue a JWT that the MCP AS exchanges for a local access token [src/mcp/server/auth/provider.py:19-30](). This is advertised in metadata via the `urn:ietf:params:oauth:grant-profile:id-jag` profile [src/mcp/server/auth/routes.py:51]().

**Sources**: [src/mcp/server/auth/routes.py:51-187](), [src/mcp/server/auth/provider.py:19-30](), [src/mcp/shared/auth.py:150-171]()

## Example Implementations

The codebase includes reference implementations for different auth architectures:
- **Split AS/RS**: `mcp-simple-auth-as` and `mcp-simple-auth-rs` demonstrate separate servers communicating via introspection [examples/servers/simple-auth/README.md:9-40]().
- **Legacy Combined**: `mcp-simple-auth-legacy` shows an MCP server acting as its own AS [examples/servers/simple-auth/mcp_simple_auth/legacy_as_server.py:46-104]().

**Sources**: [examples/servers/simple-auth/README.md:1-136](), [examples/servers/simple-auth/mcp_simple_auth/legacy_as_server.py:46-104]()

---

