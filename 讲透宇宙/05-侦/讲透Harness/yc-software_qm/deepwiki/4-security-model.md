<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · page 4 Security Model · fetched 2026-11-13 -->

# Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/connectors/background-exec-broker.ts](src/connectors/background-exec-broker.ts)
- [src/core/orchestrator.ts](src/core/orchestrator.ts)
- [src/harness/mock-harness.ts](src/harness/mock-harness.ts)
- [src/processes/process-registry.ts](src/processes/process-registry.ts)
- [src/security/security-posture.ts](src/security/security-posture.ts)
- [test/background-exec-broker.test.ts](test/background-exec-broker.test.ts)
- [test/orchestrator.test.ts](test/orchestrator.test.ts)
- [test/security-posture.test.ts](test/security-posture.test.ts)

</details>



The QM security model is designed to isolate data and activity by scope (person, channel, team, or organization), ensuring that the agent acts as a proxy for the authenticated user while maintaining a robust audit trail. Security is enforced through a combination of posture-based gating, short-lived capability tokens, and egress proxying [src/security/security-posture.ts:1-22]().

The model follows a durable-by-default and audited-by-design philosophy. While the agent operates in an isolated sandbox, the core runtime enforces identity, scope, and deterministic effect gates to prevent unauthorized cross-scope access [src/core/orchestrator.ts:70-78]().

Sources: [src/security/security-posture.ts:1-22](), [src/core/orchestrator.ts:70-78]()

## Security Postures & Content Screening

QM implements three distinct security postures (`dangerous`, `auto`, `strict`) that govern how the agent interacts with tools and external data [src/security/security-posture.ts:1-18](). These postures are set at the organization level and can be tightened (but not loosened) across narrower scopes [src/security/security-posture.ts:36-39]().

*   **Strict**: Every tool call requires explicit human approval [src/security/security-posture.ts:17]().
*   **Auto (Default)**: Uses a `SecurityScreener` to classify provenance-labeled external data and tool results before they reach the model [src/security/security-posture.ts:16]().
*   **Dangerous**: Disables content screening and pauses between tool calls [src/security/security-posture.ts:15]().

For details, see [Security Postures & Content Screening](#4.1).

### Posture and Policy Logic
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["UserInputOrToolResult"] --> B["SecurityScreener"]
    end

    subgraph "CodeEntitySpace"
    B --> C["resolveSecurityPolicy(posture: SecurityPosture)"]
    C --> D["composeSecurityPosture(orgFloor, scope)"]
    D --> E["src/security/security-posture.ts"]
    end
```
Sources: [src/security/security-posture.ts:1-39]()

## Capability Tokens & Source Auth

Authentication within QM relies on short-lived, signed capability tokens rather than long-lived secrets [src/core/orchestrator.ts:70-78](). These tokens are minted for specific audiences (e.g., `CONTROL_PLANE_AUD`, `EGRESS_PROXY_AUD`) and are verified at every service boundary [src/core/orchestrator.ts:70-78]().

*   **Token Minting**: Handled by `mintCapabilityToken` in `src/auth/capability-token.ts`, which generates tokens with specific TTLs and claims [src/core/orchestrator.ts:70-78]().
*   **Source Authentication**: Plugin-to-core communication is signed to ensure that requests originate from trusted components.

For details, see [Capability Tokens & Source Auth](#4.2).

### Token Minting Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["ClientRequest"] --> B["CapabilityTokenGeneration"]
    end

    subgraph "CodeEntitySpace"
    B --> C["mintCapabilityToken"]
    C --> D["src/auth/capability-token.ts"]
    D --> E["src/core/orchestrator.ts"]
    end
```
Sources: [src/core/orchestrator.ts:70-78]()

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `mintCapabilityToken` | Generates short-lived signed JWTs | [src/core/orchestrator.ts:70-78]() |
| `ResolvedSecurityPolicy` | Policy configuration for postures | [src/security/security-posture.ts:9-12]() |

Sources: [src/security/security-posture.ts:9-12](), [src/core/orchestrator.ts:70-78]()

## Egress Proxy & Audit

To prevent data exfiltration and ensure compliance, QM routes sandbox network traffic through an egress proxy [src/core/orchestrator.ts:70-78](). This proxy enforces allowlists and blocks metadata IP addresses to prevent SSRF.

*   **Enforcement**: Intercepts traffic and validates against per-scope egress policies.
*   **Audit Sink**: Egress requests are logged for complete auditing history.

For details, see [Egress Proxy & Audit](#4.3).

### Egress Flow Architecture
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    SBX["SandboxNetworkTraffic"] --> PROXY["EgressProxy"]
    end

    subgraph "CodeEntitySpace"
    PROXY --> CORE["src/core/orchestrator.ts"]
    CORE --> DB["Postgres / DurableMap"]
    end
```
Sources: [src/core/orchestrator.ts:70-78]()

## Known Limitations

*   **Command Policy Bypassing**: Complex or obfuscated command structures may require careful review.
*   **Sandbox Credentials**: Materialized credentials inside the sandbox are accessible to running processes.
*   **Admin Privileges**: Organization admins have read access to transcripts and memory scopes.

Sources: [src/security/security-posture.ts:1-39]()

---

