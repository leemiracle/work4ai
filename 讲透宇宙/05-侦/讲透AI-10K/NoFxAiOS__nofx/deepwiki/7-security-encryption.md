<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · page 7 Security & Encryption · fetched 2026-11-19 -->

# Security & Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/crypto_handler.go](api/crypto_handler.go)
- [api/ratelimit.go](api/ratelimit.go)
- [api/ratelimit_test.go](api/ratelimit_test.go)
- [api/server_test.go](api/server_test.go)
- [api/utils.go](api/utils.go)
- [api/utils_test.go](api/utils_test.go)
- [crypto/crypto.go](crypto/crypto.go)
- [web/src/lib/crypto.ts](web/src/lib/crypto.ts)

</details>



**Purpose**: This document explains NOFX's multi-layer security architecture, covering transport encryption, authentication mechanisms, data-at-rest encryption, and key management. It details how sensitive data (API keys, secret keys, private keys) is protected throughout the system lifecycle.

**Scope**: This is a parent page. For deep dives into specific subsystems, refer to the child pages:
- [Transport & At-Rest Encryption](#7.1) — `TRANSPORT_ENCRYPTION` flag, RSA/Web Crypto payload encryption, AES-256 `DATA_ENCRYPTION_KEY` and `EncryptedString` fields.
- [Key Management](#7.2) — Key generation in `start.sh`/Railway, storage, rotation (`regenerate-keys`), env file permissions.
- [Authentication & Rate Limiting](#7.3) — JWT issuing/verification, password hashing, session lifecycle, per-IP auth rate limiters and CORS policy.
- [Agent & Frontend Hardening](#7.4) — Telegram agent default-deny allowlist, CLI-only destructive ops, tenant scoping/IDOR checks, iframe sandboxing, security policy docs.

---

## 7.1 Transport & At-Rest Encryption

NOFX implements a multi-layered encryption strategy to protect sensitive data both in transit and when stored. This includes client-side encryption for data sent to the server and server-side encryption for data persisted in the database.

### Transport Encryption

The system provides **optional end-to-end encryption** for sensitive data transmitted from the browser. This is controlled by the `TRANSPORT_ENCRYPTION` environment variable [config/config.go:111-113](). When enabled, the browser uses the **Web Crypto API** to encrypt fields before they leave the client [web/src/lib/crypto.ts:124-133]().

- **RSA-OAEP**: Used to wrap an ephemeral 256-bit AES key [web/src/lib/crypto.ts:138-145]().
- **Public Key Retrieval**: The frontend fetches the server's public key from `/api/crypto/public-key` [web/src/lib/crypto.ts:170-180]().
- **Security Regression Protection**: The system explicitly excludes a public decryption route to prevent "decryption oracle" attacks [api/server_test.go:17-25]().

### Data-at-Rest Encryption

All sensitive database fields (Exchange API keys, DEX private keys) are encrypted using **AES-256-GCM**.

- **Initialization**: The `cryptoService` is initialized in `main.go` before the database to ensure `EncryptedString` types can decrypt on read [main.go:48-55]().
- **Masking**: Sensitive data is masked in logs (e.g., `****`) using `MaskSensitiveString` to prevent accidental exposure in log files [api/utils.go:7-16]().
- **Storage**: Fields like `APIKey`, `SecretKey`, and `Passphrase` are sanitized before being passed to logging functions [api/utils.go:39-66]().

For details, see [Transport & At-Rest Encryption](#7.1).

**Sources**: [web/src/lib/crypto.ts:87-155](), [web/src/lib/crypto.ts:170-180](), [config/config.go:109-113](), [api/server_test.go:17-35](), [main.go:48-55](), [api/utils.go:7-16](), [api/utils.go:39-66](), [.env.example:29-32]()

---

## 7.2 Key Management

NOFX relies on three primary secrets defined in the environment. The `start.sh` script includes utility functions to automatically generate these with `openssl` if they are missing [start.sh:129-171]().

| Key | Purpose | Code Entity |
|-----|---------|-------------|
| `JWT_SECRET` | Signing JWT tokens | `auth.SetJWTSecret` [main.go:95]() |
| `DATA_ENCRYPTION_KEY` | Database AES encryption | `crypto.NewCryptoService` [crypto/crypto.go:69]() |
| `RSA_PRIVATE_KEY` | Transport decryption | `crypto.NewCryptoService` [crypto/crypto.go:69]() |

The `crypto.CryptoService` loads these keys from environment variables `DATA_ENCRYPTION_KEY` and `RSA_PRIVATE_KEY` [crypto/crypto.go:29-30](). The `DATA_ENCRYPTION_KEY` can be provided as a Base64 encoded string, or if not, its SHA256 hash will be used as the key [crypto/crypto.go:90-105]().

### Key Loading and Initialization

The `CryptoService` is responsible for loading the RSA private key and the AES data encryption key from environment variables.

```mermaid
graph TD
    subgraph "Environment Variables"
        EnvRSAPrivateKey["RSA_PRIVATE_KEY"]
        EnvDataEncryptionKey["DATA_ENCRYPTION_KEY"]
    end

    subgraph "Go Backend (crypto/crypto.go)"
        NewCryptoService["crypto.NewCryptoService()"]
        LoadRSAPrivateKey["loadRSAPrivateKeyFromEnv()"]
        ParseRSAPrivateKey["ParseRSAPrivateKeyFromPEM()"]
        LoadDataKey["loadDataKeyFromEnv()"]
        DecodePossibleKey["decodePossibleKey()"]
        NormalizeAESKey["normalizeAESKey()"]
    end

    EnvRSAPrivateKey --> LoadRSAPrivateKey
    LoadRSAPrivateKey --> ParseRSAPrivateKey
    EnvDataEncryptionKey --> LoadDataKey
    LoadDataKey --> DecodePossibleKey
    DecodePossibleKey --> NormalizeAESKey

    NewCryptoService --> LoadRSAPrivateKey
    NewCryptoService --> LoadDataKey
```

For details, see [Key Management](#7.2).

**Sources**: [start.sh:129-171](), [main.go:44-55](), [config/config.go:90-101](), [.env.example:21-38](), [crypto/crypto.go:29-30](), [crypto/crypto.go:69](), [crypto/crypto.go:76-87](), [crypto/crypto.go:90-105](), [crypto/crypto.go:108-131](), [crypto/crypto.go:134-150](), [crypto/crypto.go:153-165]()

---

## 7.3 Authentication & Rate Limiting

Authentication is handled via **JSON Web Tokens (JWT)**. The system enforces a minimum secret length to prevent brute-force attacks. Additionally, rate limiting is applied to authentication endpoints to mitigate brute-force login attempts.

- **Security Constraints**: `JWT_SECRET` must be at least 32 bytes [config/config.go:19](). The system refuses to boot if the secret matches the insecure default [config/config.go:96-98]().
- **Token Lifecycle**: Managed via the `auth` package and configured during system startup [main.go:95]().
- **Rate Limiting**: Unauthenticated authentication endpoints (login/register) are protected by an `ipRateLimiter` [api/ratelimit.go:24-29](). This token-bucket rate limiter throttles requests per client IP, returning `429 Too Many Requests` if the rate is exceeded [api/ratelimit.go:89-100]().
- **Access Control**: Local admin subcommands (account recovery) bypass the HTTP server and run directly against the database, requiring shell access for maximum security [main.go:24-28]().

For details, see [Authentication & Rate Limiting](#7.3).

**Sources**: [main.go:24-30](), [main.go:95](), [config/config.go:12-20](), [config/config.go:93-101](), [api/ratelimit.go:24-29](), [api/ratelimit.go:89-100]()

---

## 7.4 Agent & Frontend Hardening

NOFX implements several measures to harden the agent and frontend against common vulnerabilities.

- **Telegram Agent Allowlist**: The Telegram agent operates on a default-deny principle, only allowing explicitly permitted API calls to prevent prompt injection and unauthorized actions.
- **CLI-only Destructive Operations**: Sensitive administrative operations, such as password resets or account deletions, are restricted to the command-line interface (`cli.go`) to prevent web-based attacks.
- **Tenant Scoping/IDOR Checks**: All API requests are subject to tenant scoping and Insecure Direct Object Reference (IDOR) checks to ensure users can only access resources they own.
- **Iframe Sandboxing**: Frontend components that embed external content, such as the Strategy Market, utilize iframe sandboxing to isolate potentially malicious content and prevent cross-site scripting (XSS) attacks.
- **Security Policy Documentation**: Comprehensive security policies and guidelines are maintained to inform users and developers about best practices and system security features.

For details, see [Agent & Frontend Hardening](#7.4).

---

