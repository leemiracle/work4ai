<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/httpx2 · page 5 SSL/TLS and Security · fetched 2026-11-25 -->

# SSL/TLS and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/authentication.md](docs/advanced/authentication.md)
- [docs/advanced/event-hooks.md](docs/advanced/event-hooks.md)
- [docs/advanced/resource-limits.md](docs/advanced/resource-limits.md)
- [docs/advanced/ssl.md](docs/advanced/ssl.md)
- [docs/advanced/text-encodings.md](docs/advanced/text-encodings.md)
- [docs/advanced/timeouts.md](docs/advanced/timeouts.md)
- [src/httpcore2/LICENSE.md](src/httpcore2/LICENSE.md)
- [src/httpcore2/httpcore2/_ssl.py](src/httpcore2/httpcore2/_ssl.py)
- [src/httpcore2/httpcore2/_synchronization.py](src/httpcore2/httpcore2/_synchronization.py)
- [src/httpcore2/pyproject.toml](src/httpcore2/pyproject.toml)

</details>



This page provides a high-level overview of the security model employed across both packages (`httpx2` and `httpcore2`), detailing how SSL/TLS certificate verification, trust store integration, client-side certificates, and environment variables govern secure communication. 

This is a parent page. For deep technical implementation details, refer to the child pages:
- [SSL Context and Certificate Management](#5.1)
- [Environment Variables and Proxy Configuration](#5.2)

## Security Architecture Overview

Security in `httpx2` is structured as a tiered architecture. High-level client configuration options are processed by `httpx2`, while low-level socket and SSL/TLS handshakes are handled by `httpcore2`. By default, the client enforces strict SSL certificate validation for all HTTPS connections [docs/advanced/ssl.md:5-10]().

The following diagram illustrates how user-facing configuration, environment variables, and lower-level code entities interact during SSL context initialization.

### Security Configuration Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Configuration"]
        SystemTrust["System Trust Store"]
        EnvVars["Environment Variables"]
    end

    subgraph "Code Entity Space"
        Client["httpx2.Client(verify=...)"]
        CreateCtx["httpx2._config.create_ssl_context"]
        DefaultCtx["httpcore2.default_ssl_context()"]
        Truststore["truststore.SSLContext"]
        SSL_CERT_FILE["SSL_CERT_FILE / SSL_CERT_DIR"]
    end

    UserConfig --> Client
    Client --> CreateCtx
    CreateCtx --> DefaultCtx
    DefaultCtx --> Truststore
    EnvVars --> SSL_CERT_FILE
    SSL_CERT_FILE -.-> DefaultCtx
```
Sources: [src/httpcore2/httpcore2/_ssl.py:7-12](), [docs/advanced/ssl.md:23-35]()

## SSL Context and Certificate Management

The core of the security model revolves around Python's standard `ssl.SSLContext`. By default, `httpx2` integrates with the `truststore` package to leverage the host operating system's native certificate store [docs/advanced/ssl.md:23-25](), [src/httpcore2/pyproject.toml:46-46](). This ensures that corporate trust anchors and OS-installed certificates work out of the box without requiring manual `certifi` bundles.

Users can modify verification behavior using the `verify` parameter (accepting booleans, file paths, or custom `ssl.SSLContext` instances) or configure mutual TLS (mTLS) with client-side certificates [docs/advanced/ssl.md:12-70](). 

For full details on context creation hierarchy, custom CA bundles, and certificate loading, see [SSL Context and Certificate Management](#5.1).

Sources: [docs/advanced/ssl.md:12-70](), [src/httpcore2/httpcore2/_ssl.py:7-12]()

## Environment-Driven Configuration

The security and proxy infrastructure respects standard environment variables, enabling seamless configuration across containerized or restricted network environments. The `trust_env` parameter governs whether these environment variables are loaded [docs/environment_variables.md:4-7]().

Variables such as `SSL_CERT_FILE` and `SSL_CERT_DIR` directly influence how `httpcore2.default_ssl_context()` builds the SSL context [src/httpcore2/httpcore2/_ssl.py:7-12](), while proxy variables (`HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, `NO_PROXY`) control routing.

For complete documentation on environment precedence, proxy credential masking, and configuration rules, see [Environment Variables and Proxy Configuration](#5.2).

### Environment Variable Interaction
```mermaid
graph LR
    subgraph "Environment Variables"
        S_FILE["SSL_CERT_FILE"]
        S_DIR["SSL_CERT_DIR"]
        P_VAR["HTTPS_PROXY"]
    end

    subgraph "httpcore2 Logic"
        DefCtx["default_ssl_context()"]
        ProxyObj["httpcore2.Proxy"]
    end

    S_FILE --> DefCtx
    S_DIR --> DefCtx
    P_VAR --> ProxyObj
```
Sources: [src/httpcore2/httpcore2/_ssl.py:7-12](), [docs/environment_variables.md:20-25]()

## Key Security Components

| Component | Responsibility | Location |
| :--- | :--- | :--- |
| `default_ssl_context` | Fallback logic selecting between `SSL_CERT_FILE`, `SSL_CERT_DIR`, or `truststore`. | [src/httpcore2/httpcore2/_ssl.py:7-12]() |
| `truststore` | Integration with system-native certificate stores on Windows, macOS, and Linux. | [src/httpcore2/pyproject.toml:46-46]() |
| `verify` parameter | High-level client API for enabling, disabling, or customizing SSL verification. | [docs/advanced/ssl.md:3-21]() |
| `trust_env` | Client flag to toggle reading environment-based settings. | [docs/environment_variables.md:4-7]() |

Sources: [src/httpcore2/httpcore2/_ssl.py:7-12](), [docs/advanced/ssl.md:3-21](), [docs/environment_variables.md:4-7](), [src/httpcore2/pyproject.toml:46-46]()

---

