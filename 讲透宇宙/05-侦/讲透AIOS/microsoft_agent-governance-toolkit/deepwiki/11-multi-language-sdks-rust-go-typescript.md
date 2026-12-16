<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 11 Multi-Language SDKs (Rust, Go, TypeScript) · fetched 2026-11-16 -->

# Multi-Language SDKs (Rust, Go, TypeScript)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-copilot-cli/lib/cli.mjs](agent-governance-copilot-cli/lib/cli.mjs)
- [agent-governance-golang/README.md](agent-governance-golang/README.md)
- [agent-governance-golang/examples/http-middleware/README.md](agent-governance-golang/examples/http-middleware/README.md)
- [agent-governance-golang/examples/http-middleware/main.go](agent-governance-golang/examples/http-middleware/main.go)
- [agent-governance-golang/examples/quickstart/README.md](agent-governance-golang/examples/quickstart/README.md)
- [agent-governance-golang/examples/quickstart/main.go](agent-governance-golang/examples/quickstart/main.go)
- [agent-governance-golang/examples/wire-protocol-rules.yaml](agent-governance-golang/examples/wire-protocol-rules.yaml)
- [agent-governance-golang/packages/agentmesh/kill_switch.go](agent-governance-golang/packages/agentmesh/kill_switch.go)
- [agent-governance-golang/packages/agentmesh/kill_switch_test.go](agent-governance-golang/packages/agentmesh/kill_switch_test.go)
- [agent-governance-golang/packages/agentmesh/middleware.go](agent-governance-golang/packages/agentmesh/middleware.go)
- [agent-governance-golang/packages/agentmesh/middleware_test.go](agent-governance-golang/packages/agentmesh/middleware_test.go)
- [agent-governance-golang/packages/agentmesh/policy.go](agent-governance-golang/packages/agentmesh/policy.go)
- [agent-governance-golang/packages/agentmesh/policy_test.go](agent-governance-golang/packages/agentmesh/policy_test.go)
- [agent-governance-golang/packages/agentmesh/protocol_facets.go](agent-governance-golang/packages/agentmesh/protocol_facets.go)
- [agent-governance-golang/packages/agentmesh/protocol_facets_test.go](agent-governance-golang/packages/agentmesh/protocol_facets_test.go)
- [agent-governance-golang/packages/agentmesh/trust_test.go](agent-governance-golang/packages/agentmesh/trust_test.go)
- [agent-governance-golang/packages/agentmesh/types.go](agent-governance-golang/packages/agentmesh/types.go)
- [agent-governance-rust/Cargo.lock](agent-governance-rust/Cargo.lock)
- [agent-governance-rust/Cargo.toml](agent-governance-rust/Cargo.toml)
- [agent-governance-rust/README.md](agent-governance-rust/README.md)
- [agent-governance-rust/agentmesh-mcp/Cargo.toml](agent-governance-rust/agentmesh-mcp/Cargo.toml)
- [agent-governance-rust/agentmesh/Cargo.toml](agent-governance-rust/agentmesh/Cargo.toml)
- [agent-governance-rust/agentmesh/src/audit.rs](agent-governance-rust/agentmesh/src/audit.rs)
- [agent-governance-rust/agentmesh/src/control_support.rs](agent-governance-rust/agentmesh/src/control_support.rs)
- [agent-governance-rust/agentmesh/src/governance_support.rs](agent-governance-rust/agentmesh/src/governance_support.rs)
- [agent-governance-rust/agentmesh/src/identity.rs](agent-governance-rust/agentmesh/src/identity.rs)
- [agent-governance-rust/agentmesh/src/integration_support.rs](agent-governance-rust/agentmesh/src/integration_support.rs)
- [agent-governance-rust/agentmesh/src/lib.rs](agent-governance-rust/agentmesh/src/lib.rs)
- [agent-governance-rust/agentmesh/src/regex_cache.rs](agent-governance-rust/agentmesh/src/regex_cache.rs)
- [agent-governance-typescript/agent-os-vscode/src/policyEngine.ts](agent-governance-typescript/agent-os-vscode/src/policyEngine.ts)
- [agent-governance-typescript/agent-os-vscode/src/test/policyEngine.test.ts](agent-governance-typescript/agent-os-vscode/src/test/policyEngine.test.ts)
- [agent-governance-typescript/package-lock.json](agent-governance-typescript/package-lock.json)
- [agent-governance-typescript/package.json](agent-governance-typescript/package.json)
- [agent-governance-typescript/src/encryption/ratchet.ts](agent-governance-typescript/src/encryption/ratchet.ts)
- [agent-governance-typescript/src/encryption/x3dh.ts](agent-governance-typescript/src/encryption/x3dh.ts)
- [agent-governance-typescript/tests/encryption.test.ts](agent-governance-typescript/tests/encryption.test.ts)
- [docs/dependency-audits/2026-06-03-js-yaml-4.2.0-ts-sdk.md](docs/dependency-audits/2026-06-03-js-yaml-4.2.0-ts-sdk.md)
- [docs/dependency-audits/2026-06-03-typescript-eslint-parser-8.60.1-ts-sdk.md](docs/dependency-audits/2026-06-03-typescript-eslint-parser-8.60.1-ts-sdk.md)
- [docs/dependency-audits/2026-06-09-types-node-25.9.2.md](docs/dependency-audits/2026-06-09-types-node-25.9.2.md)
- [docs/dependency-audits/2026-06-09-typescript-eslint-parser-8.61.0-typescript.md](docs/dependency-audits/2026-06-09-typescript-eslint-parser-8.61.0-typescript.md)
- [docs/dependency-audits/2026-06-11-cedar-policy-4.11.1.md](docs/dependency-audits/2026-06-11-cedar-policy-4.11.1.md)
- [docs/dependency-audits/2026-06-11-regex-1.12.4.md](docs/dependency-audits/2026-06-11-regex-1.12.4.md)
- [docs/dependency-audits/2026-06-11-types-node-25.9.3-typescript.md](docs/dependency-audits/2026-06-11-types-node-25.9.3-typescript.md)
- [docs/security/audits/2026-06-22-x3dh-kdf-spec-fix.md](docs/security/audits/2026-06-22-x3dh-kdf-spec-fix.md)
- [docs/specs/AGENTMESH-WIRE-1.0.md](docs/specs/AGENTMESH-WIRE-1.0.md)

</details>



The Agent Governance Toolkit provides native SDKs for **Rust**, **Go**, and **TypeScript** to ensure that governance primitives can be integrated into diverse agentic ecosystems. While Python remains the primary implementation, these SDKs provide cross-language parity for core security, trust, and resilience features.

## SDK Feature Matrix

All language packages implement the foundational governance primitives: **Policy Evaluation**, **Agent Identity**, **Trust Scoring**, and **Audit Logging**.

| Capability | Rust | Go | TypeScript | .NET | Python |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Policy Engine** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Identity (Ed25519)** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Trust Scoring** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Audit Logging** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **MCP Security** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Execution Rings** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **SRE / SLOs** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Lifecycle Mgmt** | ✅ | ✅ | ✅ | ✅ | ✅ |

**Sources:** [agent-governance-rust/README.md:12-15](), [agent-governance-rust/agentmesh/src/lib.rs:61-133](), [agent-governance-typescript/package.json:2-4](), [agent-governance-golang/README.md:7-8]()

## Cross-Language Parity Guarantees

The toolkit ensures that a policy defined in YAML can be evaluated consistently across all supported languages. This is achieved through:

1.  **Shared Schema:** All SDKs support the `PolicyRule` structure, including actions, effects (`allow`, `deny`, `warn`, `require_approval`), and conditions [agent-governance-rust/agentmesh/src/lib.rs:76-80](), [agent-governance-golang/packages/agentmesh/policy.go:26-36]().
2.  **Cryptographic Interoperability:** All SDKs utilize Ed25519 for identities, allowing an identity generated in Go to be verified by a Rust or TypeScript consumer [agent-governance-rust/agentmesh/src/lib.rs:82-90](), [agent-governance-typescript/src/encryption/x3dh.ts:72-91](), [agent-governance-golang/README.md:59-71]().
3.  **Unified Trust Model:** The trust scoring (0-1000 scale) and tiering system is consistent across implementations [agent-governance-rust/agentmesh/src/lib.rs:132-133](), [agent-governance-golang/README.md:72-84]().
4.  **Tamper-Evident Auditing:** SDKs implement hash-chained audit logs using SHA-256 to ensure log integrity across the mesh [agent-governance-golang/README.md:112-123](), [agent-governance-rust/agentmesh/src/lib.rs:62-62]().

### Identity & Policy Flow (Cross-Language)

The following diagram illustrates how core entities are represented across different language SDKs during a governance check.

```mermaid
graph TD
    subgraph "IdentitySpace"
        [Go_TS_Identity] -- "Sign(data)" --> [Rust_Identity]
        [Rust_Identity] -- "Verify(sig)" --> [did_mesh_DID]
    end

    subgraph "EvaluationSpace"
        [Go_PolicyEngine_Evaluate] -- "Rules" --> [PolicyDecision]
        [PolicyDecision] -- "Effect" --> [Verdict_Label]
    end

    subgraph "SRE_and_Lifecycle"
        [Rust_LifecycleManager] -- "States" --> [LifecycleState]
        [Go_Rust_SloEngine] -- "Metrics" --> [ServiceLevelObjective]
    end

    [did_mesh_DID] --> [Go_PolicyEngine_Evaluate]
    [Verdict_Label] --> [Rust_LifecycleManager]
```

**Sources:** [agent-governance-rust/agentmesh/src/lib.rs:61-133](), [agent-governance-golang/packages/agentmesh/policy.go:87-142](), [agent-governance-rust/agentmesh/src/lib.rs:102-102]()

---

## Rust SDK (agentmesh / agentmesh-mcp)

The Rust implementation is split into two primary crates within the `agent-governance-rust` workspace [agent-governance-rust/Cargo.toml:1-3]():
*   `agentmesh`: The full governance stack including `PolicyEngine`, `TrustManager`, `AuditLogger`, `RingEnforcer`, and `LifecycleManager` [agent-governance-rust/agentmesh/src/lib.rs:61-133](). It also provides prompt injection detection via `PromptInjectionDetector` [agent-governance-rust/agentmesh/src/lib.rs:104-112]().
*   `agentmesh-mcp`: A specialized crate for Model Context Protocol (MCP) security, providing message signing and session authentication [agent-governance-rust/agentmesh/src/lib.rs:43-45]().

For details, see [Rust SDK (agentmesh / agentmesh-mcp)](#11.1).

**Sources:** [agent-governance-rust/README.md:12-15](), [agent-governance-rust/agentmesh/src/lib.rs:61-133](), [agent-governance-rust/agentmesh/src/lib.rs:43-45]()

---

## Go SDK (agent-governance-golang)

The Go SDK is a high-parity module designed for cloud-native integrations. It features:
*   **Unified Client:** A constructor `NewClient` combining identity, trust, and policy [agent-governance-golang/README.md:131-132]().
*   **Policy Evaluation:** The `PolicyEngine` supports native rules as well as OPA/Rego and Cedar backends [agent-governance-golang/packages/agentmesh/policy.go:45-80]().
*   **Audit Chain:** A tamper-evident `AuditLogger` that maintains an append-only hash-chained log [agent-governance-golang/README.md:112-123]().
*   **MCP Security:** The `McpSecurityScanner` detects tool poisoning and hidden instructions [agent-governance-golang/README.md:134-153]().

For details, see [Go SDK (agent-governance-golang)](#11.2).

**Sources:** [agent-governance-golang/README.md:7-172](), [agent-governance-golang/packages/agentmesh/policy.go:45-80]()

---

## TypeScript SDK (@microsoft/agent-governance-sdk)

The TypeScript SDK provides the core governance surface for Node.js environments [agent-governance-typescript/package.json:2-5](). It focuses on:
*   **Secure Channel:** Implementation of `X3DHKeyManager` and `DoubleRatchet` for end-to-end encrypted messaging via the AgentMesh Wire Protocol [agent-governance-typescript/src/encryption/x3dh.ts:122-135]().
*   **Cryptographic Parity:** The `kdf` function is aligned with the Signal X3DH spec (§2.2) to ensure interop with the Python SDK, specifically using `HKDF-SHA256` with a zero salt and a `0xFF` prefix on the IKM [agent-governance-typescript/src/encryption/x3dh.ts:94-109]().
*   **Dependencies:** Built on `@noble` cryptographic primitives like `@noble/ed25519` and `@noble/hashes` for performance and security [agent-governance-typescript/package.json:45-48]().

For details, see [TypeScript SDK: Wire Protocol and Encryption](#11.3).

**Sources:** [agent-governance-typescript/package.json:2-63](), [agent-governance-typescript/src/encryption/x3dh.ts:4-120](), [agent-governance-typescript/package.json:45-48]()

---

### SDK Component Mapping

The following diagram maps high-level governance concepts to the specific code entities used in the Rust, Go, and TypeScript SDKs.

```mermaid
graph LR
    subgraph "ToolkitConcept"
        [Identity]
        [Policy]
        [Audit]
        [MCP_Security]
        [Trust_Management]
    end

    subgraph "Go_SDK"
        [Go_AgentIdentity]
        [Go_PolicyEngine]
        [Go_AuditLogger]
        [Go_McpSecurityScanner]
        [Go_TrustManager]
    end

    subgraph "Rust_SDK"
        [Ru_AgentIdentity]
        [Ru_PolicyEngine]
        [Ru_AuditLogger]
        [Ru_mcp_facet]
        [Ru_TrustManager]
    end

    subgraph "TypeScript_SDK"
        [Ts_X3DHKeyManager]
        [Ts_PolicyEngine]
        [Ts_AuditLogger]
        [Ts_McpSecurityScanner]
        [Ts_TrustManager]
    end

    [Identity] --> [Go_AgentIdentity]
    [Identity] --> [Ru_AgentIdentity]
    [Identity] --> [Ts_X3DHKeyManager]
    [Policy] --> [Go_PolicyEngine]
    [Policy] --> [Ru_PolicyEngine]
    [Policy] --> [Ts_PolicyEngine]
    [Audit] --> [Go_AuditLogger]
    [Audit] --> [Ru_AuditLogger]
    [Audit] --> [Ts_AuditLogger]
    [MCP_Security] --> [Go_McpSecurityScanner]
    [MCP_Security] --> [Ru_mcp_facet]
    [MCP_Security] --> [Ts_McpSecurityScanner]
    [Trust_Management] --> [Go_TrustManager]
    [Trust_Management] --> [Ru_TrustManager]
    [Trust_Management] --> [Ts_TrustManager]
```

**Sources:** [agent-governance-rust/agentmesh/src/lib.rs:61-133](), [agent-governance-golang/README.md:57-172](), [agent-governance-typescript/src/encryption/x3dh.ts:122-156](), [agent-governance-rust/agentmesh/src/lib.rs:43-45]()

---

