<!-- source: DeepWiki mcp.deepwiki.com · repo brightdata/cli · page 2 Authentication and Configuration · fetched 2026-11-17 -->

# Authentication and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/login.test.ts](src/__tests__/commands/login.test.ts)
- [src/__tests__/utils/browser_auth.test.ts](src/__tests__/utils/browser_auth.test.ts)
- [src/commands/login.ts](src/commands/login.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/auth_pages.ts](src/utils/auth_pages.ts)
- [src/utils/browser_auth.ts](src/utils/browser_auth.ts)
- [src/utils/config.ts](src/utils/config.ts)
- [src/utils/credentials.ts](src/utils/credentials.ts)

</details>



The Bright Data CLI provides a flexible system for managing API credentials and persistent settings. It supports multiple authentication strategies—ranging from interactive OAuth2 flows to headless device flows—and maintains a localized configuration for zone defaults and output preferences.

## Authentication Overview

Authentication in the CLI is primarily centered around the `brightdata login` command, which orchestrates several specialized flows to obtain a valid API key. Once obtained, the key is persisted to the local filesystem and used for all subsequent API requests.

### Authentication Strategies
The CLI implements four distinct authentication methods to accommodate different environments:
1.  **Loopback OAuth2**: The default flow for local machines, opening a browser to `brightdata.com` and receiving a callback on a local temporary server.
2.  **Device Flow**: Optimized for headless or remote environments (e.g., SSH), providing a code for the user to enter on a separate device.
3.  **GitHub Flow**: Uses the local GitHub CLI (`gh`) to verify identity via a temporary Gist challenge.
4.  **Direct API Key**: Allows users to manually provide an existing key using the `--api-key` flag.

For a deep dive into the implementation of these flows, including the `ensure_zones` post-login provisioning logic, see **[Login Flows](#2.1)**.

### Natural Language to Code: Authentication Mapping
The following diagram maps high-level authentication concepts to their specific implementations within the `src/utils/browser_auth.ts` and `src/commands/login.ts` files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Interactive Login"]
        B["Headless/SSH Login"]
        C["GitHub-linked Login"]
        D["Manual Credential"]
    end

    subgraph "Code Entity Space (src/utils/browser_auth.ts)"
        A --> |"Triggers"| E["loopback_flow()"]
        B --> |"Triggers"| F["device_flow()"]
        C --> |"Triggers"| G["github_flow()"]
    end

    subgraph "Code Entity Space (src/commands/login.ts)"
        D --> |"Validates"| H["validate_key()"]
        E & F & G & H --> |"Persists"| I["save()"]
        I --> |"Provisioning"| J["ensure_zones()"]
    end
```
**Sources:** [src/commands/login.ts:143-149](), [src/utils/browser_auth.ts:7-13](), [src/commands/login.ts:24-70]()

---

## Configuration and Storage

The CLI manages two distinct JSON files for persistence, typically stored in OS-specific application data directories (e.g., `~/.config/brightdata-cli` on Linux).

### Storage Components
| File | Code Reference | Purpose |
| :--- | :--- | :--- |
| `credentials.json` | `Credentials` type | Stores the sensitive `api_key` with restricted file permissions (`0o600`). |
| `config.json` | `Config` type | Stores non-sensitive preferences like `default_zone_unlocker`, `default_format`, and `api_url`. |

### Resolution Priority
When a command requires a setting (like an API key or a Zone ID), the CLI follows a strict resolution hierarchy:
1.  **CLI Flag**: Explicit arguments passed during command execution (e.g., `--api-key`).
2.  **Environment Variable**: Variables like `BRIGHTDATA_API_KEY`.
3.  **Config/Credentials File**: Values stored in the local JSON files.

For details on file paths per OS and the internal `resolve` utility logic, see **[Credentials and Config Storage](#2.2)**.

### Natural Language to Code: Configuration Flow
This diagram illustrates how the system resolves a configuration value from various sources using the `resolve` utility.

```mermaid
graph LR
    subgraph "Input Sources"
        Flag["--api-key / --zone"]
        Env["process.env['BRIGHTDATA_...']"]
        Disk["config.json / credentials.json"]
    end

    subgraph "Resolution Logic (src/utils/config.ts)"
        Resolver["resolve() function"]
        Loader["load() / get()"]
    end

    Flag --> Resolver
    Env --> Resolver
    Disk --> Loader
    Loader --> Resolver
    Resolver --> |"Final Value"| Output["Command Execution"]
```
**Sources:** [src/utils/config.ts:7-12](), [src/utils/config.ts:50-61](), [src/utils/credentials.ts:5-15](), [src/utils/credentials.ts:36-42]()

---

## Zone Management
Post-authentication, the CLI ensures that the environment is ready for data extraction by checking for and potentially creating default zones. The `ensure_zones` function specifically looks for:
*   `cli_unlocker`: The default zone for Web Unlocker (`scrape`) operations.
*   `cli_browser`: The default zone for Scraping Browser operations.

If these zones are missing, the CLI attempts to provision them automatically using the `/zone` API endpoint.

**Sources:** [src/commands/login.ts:9-10](), [src/commands/login.ts:24-66]()

---

