<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · extra page Identity Provider Integrations · fetched 2026-11-19 -->

# Identity Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/showcase.mdx](docs/community/showcase.mdx)
- [docs/integrations/permit.mdx](docs/integrations/permit.mdx)
- [docs/v3/development/v3-notes/auth-provider-env-vars.mdx](docs/v3/development/v3-notes/auth-provider-env-vars.mdx)

</details>



## Purpose and Scope

This page details the implementation, configuration, and data flow of identity provider integrations within FastMCP. These modules allow FastMCP servers to authenticate users against external OAuth 2.0 and OpenID Connect (OIDC) providers. FastMCP supports both the OAuth Proxy pattern for legacy or non-DCR (Dynamic Client Registration) compliant providers and direct DCR-compliant remote provider integrations.

---

## Azure (Microsoft Entra ID)

The `AzureProvider` class defined in `fastmcp_slim/fastmcp/server/auth/providers/azure.py` [fastmcp_slim/fastmcp/server/auth/providers/azure.py:39-97]() facilitates authentication with Azure/Microsoft Entra ID. Because Azure does not support Dynamic Client Registration, this integration uses the OAuth Proxy pattern.

### Configuration & Scopes

To integrate Azure, configure an App registration in the Azure Portal [docs/integrations/azure.mdx:28-32](). 

*   `required_scopes`: Unprefixed scope names (e.g., `["read", "write"]`) that are automatically prefixed with the `identifier_uri` during initialization [fastmcp_slim/fastmcp/server/auth/providers/azure.py:47-50]().
*   `additional_authorize_scopes`: Full-format scopes (e.g., `["User.Read"]`) that are not prefixed, validated, or advertised to clients [fastmcp_slim/fastmcp/server/auth/providers/azure.py:51-54]().
*   Standard OIDC scopes (`openid`, `profile`, `email`, `offline_access`) bypass prefixing [fastmcp_slim/fastmcp/server/auth/providers/azure.py:34-37](), [tests/server/auth/providers/test_azure_scopes.py:31-39]().

### Implementation & Data Flow

`AzureProvider` extends `OAuthProxy` [fastmcp_slim/fastmcp/server/auth/oauth_proxy.py]() and constructs endpoints using `tenant_id` [fastmcp_slim/fastmcp/server/auth/providers/azure.py:146-147](). The `AzureJWTVerifier` validates tokens using JWKS [fastmcp_slim/fastmcp/server/auth/providers/azure.py:200-200]().

```mermaid
graph TD
    subgraph "Code Entity Space: fastmcp_slim/fastmcp/server/auth/providers/azure.py"
        A["FastMCP()"] --> B["AzureProvider()"]
        B --> C["OAuthProxy()"]
        C --> D["AzureJWTVerifier()"]
    end

    subgraph "Azure Endpoints & Portal"
        L["AuthorizationEndpoint"]
        M["TokenEndpoint"]
        N["JWKSEndpoint"]
    end

    B -- "Redirects" --> L
    L -- "Authorizes" --> M
    M -- "Issues JWT" --> D
    D -- "Verifies JWKS" --> N

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Azure Integration Code-Entity Mapping**
Sources: [fastmcp_slim/fastmcp/server/auth/providers/azure.py:39-97](), [fastmcp_slim/fastmcp/server/auth/oauth_proxy.py]()

Sources: [fastmcp_slim/fastmcp/server/auth/providers/azure.py:39-97](), [docs/integrations/azure.mdx:28-125](), [tests/server/auth/providers/test_azure_scopes.py:31-66]()

---

## Google OAuth

The `GoogleProvider` class in `fastmcp_slim/fastmcp/server/auth/providers/google.py` [fastmcp_slim/fastmcp/server/auth/providers/google.py:22-22]() integrates FastMCP with Google OAuth via the OAuth Proxy pattern.

### Scope Normalization and Token Verification

Google accepts shorthand scopes (e.g., `email`) but returns full URI forms. The function `_normalize_google_scope` handles normalization [fastmcp_slim/fastmcp/server/auth/providers/google.py:48-55](). The `GoogleTokenVerifier` validates tokens against Google's `tokeninfo` and fetches user profile data from `userinfo` [fastmcp_slim/fastmcp/server/auth/providers/google.py:58-122]().

```mermaid
graph TD
    subgraph "Code Entity Space: fastmcp_slim/fastmcp/server/auth/providers/google.py"
        GP["GoogleProvider()"] --> OP["OAuthProxy()"]
        GTV["GoogleTokenVerifier()"] --> TC["TokenCache()"]
    end

    subgraph "Google APIs"
        TE["TokeninfoEndpoint"]
        UE["UserinfoEndpoint"]
    end

    OP --> GTV
    GTV -- "Verifies" --> TE
    GTV -- "Fetches Profile" --> UE

    style GP fill:none,stroke:#333,stroke-width:2px
    style OP fill:none,stroke:#333,stroke-width:2px
    style GTV fill:none,stroke:#333,stroke-width:2px
    style TC fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Google OAuth Code Architecture**
Sources: [fastmcp_slim/fastmcp/server/auth/providers/google.py:22-122](), [tests/server/auth/providers/test_google.py:44-56]()

Sources: [fastmcp_slim/fastmcp/server/auth/providers/google.py:22-122](), [docs/integrations/google.mdx:27-119]()

---

## GitHub

The `GitHubProvider` [fastmcp_slim/fastmcp/server/auth/providers/github.py]() enables GitHub authentication using the OAuth Proxy pattern.

### Implementation Details

`GitHubProvider` extends `OAuthProxy`. The `GitHubTokenVerifier` validates incoming user tokens by querying GitHub's `/user` API endpoint [fastmcp_slim/fastmcp/server/auth/providers/github.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/github.py](), [docs/integrations/github.mdx:60-70]()

---

## AWS Cognito

The `AWSCognitoProvider` [fastmcp_slim/fastmcp/server/auth/providers/aws.py]() integrates with AWS Cognito User Pools and supports Dynamic Client Registration (DCR).

### Implementation Details

`AWSCognitoProvider` extends `RemoteAuthProvider` [fastmcp_slim/fastmcp/server/auth/auth.py:200-200](). It dynamically builds the OIDC discovery configuration based on `region` and `user_pool_id`, while `AWSCognitoJWTVerifier` validates tokens [fastmcp_slim/fastmcp/server/auth/providers/aws.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/aws.py](), [docs/integrations/aws-cognito.mdx:60-70]()

---

## Auth0

The `Auth0Provider` [fastmcp_slim/fastmcp/server/auth/providers/auth0.py]() connects FastMCP to Auth0 with DCR support.

### Implementation Details

`Auth0Provider` extends `RemoteAuthProvider` and uses the configured Auth0 domain to resolve OIDC discovery URLs. `Auth0JWTVerifier` handles token signature and claim verification [fastmcp_slim/fastmcp/server/auth/providers/auth0.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/auth0.py](), [docs/integrations/auth0.mdx:60-70]()

---

## WorkOS

FastMCP provides two integration modes in `fastmcp_slim/fastmcp/server/auth/providers/workos.py`:
1. `WorkOSProvider` [fastmcp_slim/fastmcp/server/auth/providers/workos.py:131-163]() for WorkOS Connect applications using the OAuth Proxy pattern.
2. `AuthKitProvider` [fastmcp_slim/fastmcp/server/auth/providers/workos.py:300-300]() for WorkOS AuthKit with DCR support.

### Implementation Details

`WorkOSProvider` validates tokens via the `/oauth2/userinfo` endpoint [fastmcp_slim/fastmcp/server/auth/providers/workos.py:65-66](), whereas `AuthKitProvider` relies on standard OIDC discovery via `authkit_domain` [fastmcp_slim/fastmcp/server/auth/providers/workos.py:300-300]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/workos.py:35-300](), [docs/integrations/workos.mdx:150-156]()

---

## Descope

The `DescopeProvider` [fastmcp_slim/fastmcp/server/auth/providers/descope.py]() provides DCR-compliant authentication.

### Scope Discovery and Verification

`DescopeProvider` lazily discovers supported scopes from the OIDC configuration URL (`config_url`) if omitted [docs/integrations/descope.mdx:90-106]() and utilizes `DescopeJWTVerifier` for verification [fastmcp_slim/fastmcp/server/auth/providers/descope.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/descope.py](), [docs/integrations/descope.mdx:26-106]()

---

## Scalekit

The `ScalekitProvider` [fastmcp_slim/fastmcp/server/auth/providers/scalekit.py]() integrates with Scalekit using DCR.

### Implementation Details

Extends `RemoteAuthProvider` using `issuer_url` for OIDC discovery, with `ScalekitJWTVerifier` validating runtime tokens [fastmcp_slim/fastmcp/server/auth/providers/scalekit.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/scalekit.py](), [examples/auth/scalekit_oauth/server.py:10-18]()

---

## Supabase

The `SupabaseProvider` [docs/python-sdk/fastmcp-server-auth-providers-supabase.mdx]() integrates with Supabase Auth via DCR.

### Implementation Details

Extends `RemoteAuthProvider` and constructs OIDC discovery URLs from the Supabase project reference. `SupabaseJWTVerifier` validates bearer tokens.

Sources: [docs/python-sdk/fastmcp-server-auth-providers-supabase.mdx]()

---

## Clerk

The `ClerkProvider` [fastmcp_slim/fastmcp/server/auth/providers/clerk.py]() integrates Clerk authentication into FastMCP servers.

### Implementation Details

Extends `RemoteAuthProvider` using `frontend_api_url` for discovery. `ClerkJWTVerifier` verifies incoming user JWTs [fastmcp_slim/fastmcp/server/auth/providers/clerk.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/clerk.py]()

---

## Discord

The `DiscordProvider` [fastmcp_slim/fastmcp/server/auth/providers/discord.py]() integrates Discord OAuth2 via the OAuth Proxy pattern.

### Implementation Details

Extends `OAuthProxy`. `DiscordTokenVerifier` validates tokens against Discord's `/users/@me` endpoint [fastmcp_slim/fastmcp/server/auth/providers/discord.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/discord.py]()

---

## OCI (Oracle Cloud Infrastructure)

The `OCIProvider` [fastmcp_slim/fastmcp/server/auth/providers/oci.py]() integrates with OCI IAM as a DCR-compliant provider.

### Implementation Details

Extends `RemoteAuthProvider` using `oci_iam_base_url` for OIDC discovery. `OCIJWTVerifier` validates the token structure and signature [fastmcp_slim/fastmcp/server/auth/providers/oci.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/oci.py]()

---

## HuggingFace

The `HuggingFaceProvider` [fastmcp_slim/fastmcp/server/auth/providers/huggingface.py]() integrates Hugging Face OAuth using the OAuth Proxy pattern.

### Implementation Details

Extends `OAuthProxy`. `HuggingFaceTokenVerifier` checks tokens against the `/oauth/userinfo` endpoint [fastmcp_slim/fastmcp/server/auth/providers/huggingface.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/huggingface.py]()

---

