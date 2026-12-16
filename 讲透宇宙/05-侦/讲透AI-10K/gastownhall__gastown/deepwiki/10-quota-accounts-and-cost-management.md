<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/gastown · page 10 Quota, Accounts, and Cost Management · fetched 2026-11-19 -->

# Quota, Accounts, and Cost Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/costs.go](internal/cmd/costs.go)
- [internal/cmd/costs_test.go](internal/cmd/costs_test.go)
- [internal/cmd/issue.go](internal/cmd/issue.go)
- [internal/cmd/quota.go](internal/cmd/quota.go)
- [internal/constants/constants.go](internal/constants/constants.go)
- [internal/quota/keychain.go](internal/quota/keychain.go)
- [internal/quota/keychain_stub.go](internal/quota/keychain_stub.go)
- [internal/quota/keychain_test.go](internal/quota/keychain_test.go)
- [internal/quota/rotate.go](internal/quota/rotate.go)
- [internal/quota/rotate_test.go](internal/quota/rotate_test.go)
- [internal/quota/scan.go](internal/quota/scan.go)
- [internal/quota/scan_test.go](internal/quota/scan_test.go)
- [internal/quota/state.go](internal/quota/state.go)
- [internal/quota/state_test.go](internal/quota/state_test.go)

</details>



Gas Town provides a comprehensive system for managing API quotas, multi-account rotation, and granular cost tracking. This system ensures that large-scale agent swarms can operate continuously without hitting rate limits while providing visibility into the financial impact of LLM operations across different roles and rigs.

## Multi-Account and Quota Management

Gas Town manages multiple API accounts through the `gt quota` command and a rotation engine. This allows the system to bypass single-account rate limits by cycling through a pool of available credentials stored in a "keychain".

### Keychain and Rotation Architecture

The quota system consists of three primary layers:
1.  **Keychain**: Manages macOS Keychain credentials for Claude Code. It computes service names based on the SHA-256 hash of the `CLAUDE_CONFIG_DIR` [internal/quota/keychain.go:32-51]().
2.  **State Tracking**: A persistent ledger of account health stored in `mayor/quota.json` [internal/constants/constants.go:163-165](). The `Manager` handles atomic writes and file-level locking via `quota.lock` [internal/quota/state.go:24-41]().
3.  **Rotation Engine**: Logic that detects rate-limited sessions and plans account assignments [internal/quota/rotate.go:63-113](). It uses a least-recently-used (LRU) strategy to select the next available account [internal/quota/state.go:162-172]().

### Quota Scanning and Detection

The `Scanner` examines active tmux sessions to identify blocked agents [internal/quota/scan.go:35-40](). It captures the last 30 lines of the pane [internal/quota/scan.go:88]() and matches them against `DefaultRateLimitPatterns` (e.g., "You've hit your limit") [internal/quota/scan.go:161-167]().

**Quota Scanning and Account Resolution**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Scanner.ScanAll()"] --> B["Scanner.scanSession()"]
        B --> C["TmuxClient.CapturePane()"]
        B --> D["Scanner.resolveAccountHandle()"]
        D --> E["TmuxClient.GetEnvironment(GT_QUOTA_ACCOUNT)"]
        D --> F["TmuxClient.GetEnvironment(CLAUDE_CONFIG_DIR)"]
        B --> G["Regex Match Patterns"]
    end

    subgraph "Data Storage"
        H["FileAccountsJSON (mayor/accounts.json)"]
        I["FileQuotaJSON (mayor/quota.json)"]
    end

    D -- "Lookup" --> H
    A -- "Update State" --> I
```
Sources: [internal/quota/scan.go:100-117](), [internal/quota/scan.go:194-215](), [internal/quota/state.go:114-135](), [internal/constants/constants.go:150-165]()

### Implementation of Rotation (Keychain Swap)

When `gt quota rotate` is executed, it performs a "Keychain Swap" [internal/quota/rotate.go:11-19](). Instead of changing the environment variable `CLAUDE_CONFIG_DIR` (which would lose session history), it overwrites the OAuth token in the target's keychain entry with a token from a fresh account [internal/quota/keychain.go:85-110]().

1.  **Backup**: The target's original token is backed up [internal/quota/keychain.go:90]().
2.  **Swap**: The source account's token is written to the target's service name [internal/quota/keychain.go:101-104]().
3.  **Identity Update**: The `oauthAccount` metadata in `.claude.json` is updated to match the new account [internal/quota/keychain.go:125-178]().
4.  **Validation**: Before swapping, Gas Town validates that the source token is still usable via `ValidateKeychainToken` [internal/quota/keychain.go:203-220]().

## Cost Tracking and Scrapers

Gas Town tracks costs by scraping transcripts from LLM runtimes and applying model-specific pricing tiers.

### Transcript Scraping

The `gt costs` command calculates expenditures by reading Claude Code transcript files located in `$CLAUDE_CONFIG_DIR/projects/` [internal/cmd/costs.go:51-54](). It parses JSON messages via `TranscriptMessage` to extract token usage data [internal/cmd/costs.go:166-187]().

Key structures for cost tracking include:
-   `TranscriptUsage`: Captures input, output, and cache tokens [internal/cmd/costs.go:182-187]().
-   `SessionCost`: Associates a specific cost with a `GT_SESSION`, `GT_ROLE`, and `GT_RIG` [internal/cmd/costs.go:132-140]().
-   `CostEntry`: A ledger entry for historical tracking [internal/cmd/costs.go:143-152]().

### Recording and Digestion

Costs are processed in two stages:
1.  **Recording**: When an agent session ends (typically via a `Stop` hook), `gt costs record` appends the session's final cost to a local ledger at `~/.gt/costs.jsonl` [internal/cmd/costs.go:70-80]().
2.  **Digestion**: The `Deacon` patrol periodically runs `gt costs digest`, which aggregates these entries into a permanent "Cost Report" bead [internal/cmd/costs.go:91-102](). To prevent Dolt record size limits, the `CostDigestPayload` excludes individual session details when the count is high, preserving only the aggregate statistics [internal/cmd/costs_test.go:243-265]().

**Cost Tracking Data Flow**
```mermaid
graph LR
    subgraph "Agent Runtime"
        A["Claude Code Session"] -- "Stop Hook" --> B["runCostsRecord()"]
    end

    subgraph "Local State"
        B --> C["~/.gt/costs.jsonl"]
    end

    subgraph "Infrastructure"
        D["Deacon Patrol"] -- "Periodic" --> E["runCostsDigest()"]
        E --> C
        E --> F["Cost Report Bead"]
    end
```
Sources: [internal/cmd/costs.go:65-108](), [internal/cmd/costs.go:143-152](), [internal/cmd/costs_test.go:206-250]()

## Cost Tiers and Configuration

Gas Town allows users to optimize costs by assigning different models to different agent roles via "Cost Tiers" defined in `TownSettings`.

### Tier Definitions
Cost tiers are managed via presets that map roles to specific model classes.
-   **Standard**: Uses the highest quality model (Opus) for all roles.
-   **Economy**: Uses Sonnet/Haiku for patrol roles (Witness, Refinery) while keeping Opus for workers.
-   **Budget**: Aggressively uses Haiku/Sonnet across all roles to minimize spend.

### Pricing Calculation
The system calculates USD costs by applying model-specific rates to the `TokenUsage` aggregated from transcripts [internal/cmd/costs.go:190-196](). The pricing logic accounts for:
-   Input tokens
-   Output tokens
-   Cache creation tokens
-   Cache read tokens (discounted) [internal/cmd/costs.go:182-187]()

**Cost Entity Mapping**
```mermaid
graph TD
    subgraph "Data Entities"
        A["TranscriptMessage"] --> B["TranscriptUsage"]
        B --> C["TokenUsage"]
        C --> D["SessionCost"]
    end

    subgraph "Code Logic"
        E["runCostsRecord()"] -- "Parses" --> A
        F["calculateCost()"] -- "Applies Pricing" --> C
        G["runCostsDigest()"] -- "Aggregates" --> D
    end

    subgraph "Output"
        H["CostEntry (JSONL)"]
        I["CostDigestPayload (Bead)"]
    end

    E --> H
    G --> I
```
Sources: [internal/cmd/costs.go:132-152](), [internal/cmd/costs.go:166-196](), [internal/cmd/costs_test.go:243-250]()

## The `gt quota` and `gt costs` Commands

### Quota Commands
| Command | Description |
| :--- | :--- |
| `gt quota status` | Shows which accounts are `available`, `limited`, or in `cooldown` [internal/cmd/quota.go:53-65](). |
| `gt quota scan` | Scans all tmux sessions for rate-limit indicators [internal/cmd/quota.go:206-221](). |
| `gt quota rotate` | Swaps blocked sessions to available accounts from the pool [internal/cmd/quota.go:49](). |
| `gt quota clear` | Manually marks an account as available again [internal/cmd/quota.go:50](). |

### Cost Commands
| Flag | Description |
| :--- | :--- |
| `--today` | Show costs from the current day's log [internal/cmd/costs.go:28](). |
| `--week` | Show aggregated costs for the current week [internal/cmd/costs.go:29](). |
| `--by-role` | Breakdown of costs by agent role (e.g., polecat vs witness) [internal/cmd/costs.go:30](). |
| `--by-rig` | Breakdown of costs per rig [internal/cmd/costs.go:31](). |
| `--json` | Output the data in machine-readable format [internal/cmd/costs.go:27](). |

Sources: [internal/cmd/quota.go:36-51](), [internal/cmd/costs.go:45-68](), [internal/quota/rotate.go:11-19]()

---

