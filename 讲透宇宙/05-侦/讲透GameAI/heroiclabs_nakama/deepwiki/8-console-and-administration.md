<!-- source: DeepWiki mcp.deepwiki.com · repo heroiclabs/nakama · page 8 Console and Administration · fetched 2026-11-12 -->

# Console and Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- console/console.pb.go
- console/console.pb.gw.go
- console/console.proto
- console/console.swagger.json
- console/console_grpc.pb.go
- console/ui/dist/index.html
- console/ui/dist/index.html.gz
- server/console_authenticate.go
- server/console_user.go

</details>



The Nakama Console is a web-based and API-driven administration system for managing Nakama server deployments. It provides secure access to server management features, user and group administration, storage management, and system configuration.

## System Architecture

The Nakama Console consists of a web UI, a set of gRPC/REST endpoints, and a backend service layer. The console is exposed on a dedicated port (default: 7351) and is logically separated from the main client API endpoints.

**Console System and Code Entities**

```mermaid
%% Diagram: Console System and Code Entities
graph TD
    subgraph "Console Layer"
        ConsoleUI["\"console/ui/dist\" [Static Web UI]"]
        ConsoleAPI["\"console.proto\" [gRPC/REST API]"]
        ConsoleServer["\"server/console_user.go\" [ConsoleServer]"]
        ConsoleAuth["\"server/console_authenticate.go\" [ConsoleServer.Authenticate]"]
        ConsoleStorage["\"console.proto\" [Console Service Definition]"]
    end

    subgraph "Core Nakama"
        DB["\"PostgreSQL/CockroachDB\""]
        ConsoleTable["\"console_user\" Table"]
    end

    ConsoleUI -->|"HTTP/REST"| ConsoleAPI
    ConsoleAPI --> ConsoleServer
    ConsoleServer --> ConsoleAuth
    ConsoleServer --> ConsoleTable
    ConsoleServer --> DB
```

Sources: [console/console.proto:79-334](), [server/console_user.go:72-149](), [server/console_authenticate.go:93-161](), [console/ui/dist/index.html:10-14]()

## Console Authentication

The console uses a secure authentication system with support for Multi-Factor Authentication (MFA). Console users authenticate via the web UI or API, receive JWT tokens, and may be required to complete MFA depending on policy.

### Authentication Flow

```mermaid
%% Diagram: Console Authentication Flow (Code Entities)
sequenceDiagram
    participant "AdminUser" as "\"Console User\""
    participant "ConsoleUI" as "\"console/ui\""
    participant "POST_/v2/console/authenticate" as "\"/v2/console/authenticate\""
    participant "ConsoleServer.Authenticate" as "\"server/console_authenticate.go:93-270\""
    participant "DB" as "\"console_user\" table"

    "AdminUser"->>"ConsoleUI": "Enter username/password"
    "ConsoleUI"->>"POST_/v2/console/authenticate": "Send credentials"
    "POST_/v2/console/authenticate"->>"ConsoleServer.Authenticate": "AuthenticateRequest"
    "ConsoleServer.Authenticate"->>"DB": "Validate user, check MFA"
    alt "Invalid credentials"
        "DB"-->>"ConsoleServer.Authenticate": "Fail"
        "ConsoleServer.Authenticate"-->>"ConsoleUI": "401 Unauthorized"
    else "Valid credentials"
        "DB"-->>"ConsoleServer.Authenticate": "User data, MFA status"
        alt "MFA required"
            "ConsoleServer.Authenticate"-->>"ConsoleUI": "MFA required (403)"
            "ConsoleUI"->>"POST_/v2/console/authenticate": "Submit MFA code"
            "POST_/v2/console/authenticate"->>"ConsoleServer.Authenticate": "Validate MFA"
            "ConsoleServer.Authenticate"-->>"ConsoleUI": "ConsoleSession (JWT)"
        else "MFA not required"
            "ConsoleServer.Authenticate"-->>"ConsoleUI": "ConsoleSession (JWT)"
        end
    end
```

Sources: [server/console_authenticate.go:93-270](), [console/console.proto:80-91](), [console/console.swagger.json:28-126]()

### JWT Token Structure

Console authentication uses JWT tokens with the following claims:

| Claim | Description |
|-------|-------------|
| `id`  | User UUID |
| `usn` | Username |
| `ema` | Email address |
| `acl` | Base64 encoded Access Control List |
| `exp` | Expiration timestamp (Unix) |
| `cki` | Cookie identifier for session tracking |

Tokens are signed with HMAC SHA-256 using the `SigningKey` defined in the console configuration.

Sources: [server/console_authenticate.go:47-54](), [server/console_authenticate.go:75-91]()

## Console User Management and ACL

The console supports multiple administrative users, each with a fine-grained Access Control List (ACL) system. Unlike basic roles, Nakama uses specific resource permissions.

### ACL Resources

Permissions are defined for specific resources in the system:

| Resource Enum | Description |
|---------------|-------------|
| `ACCOUNT` | Individual user account management |
| `STORAGE` | Key-value storage management |
| `CONFIG` | Server configuration access |
| `RUNTIME` | Runtime environment information |
| `UNLINK` | Permission to unlink social accounts |

Sources: [console/console.pb.go:222-230](), [server/console_user.go:157-166]()

For more details on managing console users and configuring permissions, see [Console UI](#8.1).

## Multi-Factor Authentication (MFA)

The console supports TOTP-based MFA. MFA can be required globally for the admin account via `mfa.admin_account_on` or per-user.

**MFA Code Entities**
- `AuthenticateMFASetup`: RPC to configure MFA for a session [console/console.proto:102-107]().
- `mfa_required`: Database field in `console_user` table indicating if MFA is enforced [server/console_user.go:172-176]().
- `StatusHealth`: Enum used to report the health of external integrations during setup [console/console.pb.go:51-56]().

Sources: [server/console_authenticate.go:169-209](), [console/console.proto:102-107]()

## Administrative API

The console exposes a set of administrative endpoints via REST and gRPC, defined in `console.proto`. All endpoints require JWT authentication (Bearer token) or Basic Auth for the initial login.

**Key API Operations:**
- **Account Management**: List, delete, and export user accounts [console/console.swagger.json:28-126]().
- **Storage Management**: List collections and manage storage objects [console/console.proto:336-343]().
- **API Explorer**: Call any Nakama API or custom RPC directly from the console [console/console.proto:182-195]().
- **Server Status**: Monitor server health and connected nodes [console/console.proto:265-267]().

For a full reference of available endpoints and request/response formats, see [Admin API](#8.2).

## Console UI

The console UI is a modern web application (served from `console/ui/dist`) that provides a visual interface for the Admin API. It includes:
- **Dashboard**: Real-time server metrics and status.
- **Data Explorer**: Interface for searching and editing storage, accounts, and matches.
- **Configuration View**: Read-only view of the active server configuration.

Sources: [console/ui/dist/index.html:1-20](), [console/console.proto:258-260]()

## Summary

The Nakama Console provides a comprehensive administrative interface for managing Nakama server deployments. It bridges the gap between the raw database and the operational needs of developers and support staff through a secure, ACL-governed API and a user-friendly web interface.

For detailed information on the web interface, see [Console UI](#8.1).
For technical details on the management endpoints, see [Admin API](#8.2).

---

