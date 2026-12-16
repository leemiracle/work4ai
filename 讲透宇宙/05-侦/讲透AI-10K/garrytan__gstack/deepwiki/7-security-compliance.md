<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · page 7 Security & Compliance · fetched 2026-11-19 -->

# Security & Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browse/src/security-classifier.ts](browse/src/security-classifier.ts)
- [browse/src/security.ts](browse/src/security.ts)
- [browse/test/security-adversarial-fixes.test.ts](browse/test/security-adversarial-fixes.test.ts)
- [browse/test/security-adversarial.test.ts](browse/test/security-adversarial.test.ts)
- [browse/test/security-bench.test.ts](browse/test/security-bench.test.ts)
- [browse/test/security-integration.test.ts](browse/test/security-integration.test.ts)
- [browse/test/security.test.ts](browse/test/security.test.ts)
- [cso/SKILL.md](cso/SKILL.md)

</details>



This section provides a high-level overview of **gstack's security posture**, emphasizing its comprehensive approach across multiple layers. It introduces the core security components: the **Comprehensive Security Orchestration (CSO) subsystem**, the **browser-side content security** layers which guard against prompt injections and adversarial content, and the **egress and redaction controls** that safeguard data leaving the system. Each sub-area features specialized tooling and safeguards to ensure thorough protection, and detailed coverage is available in dedicated child pages.

---

## 7.1 Comprehensive Security Orchestration (CSO) Subsystem

The CSO subsystem orchestrates vulnerability assessments and mitigation workflows with a focus on evidence before assurance. It operates as a **trusted, isolated audit engine** that runs scans, reproductions, and repairs in carefully controlled environments.

- **Scope & Operation:** CSO supports static analysis, runtime reproduction, and vulnerability remediation with a catalog of scanner plugins and profiles. It uses Docker and container setups for isolated execution, avoiding execution on the host agent or kernel directly to prevent leaks or compromise.

- **Policy and Evidence Integrity:** Findings and source are treated as untrusted evidence; CSO does not allow them to change policies or execution conditions. It also enforces invariants like one-run lifecycle for investigations and strict inspection via helper commands to avoid side-channel leaks or host bypass.

- **Capabilities:** Includes snapshotting of repository state, admission policies, witness and repair bundles for validated issues, and native launchers with watchdogs. Supports operational flags such as `--doctor` (health check), `--resume` (resuming an audit), `--replay` (re-verifying with recorded inputs), and `--recheck` (fresh investigation on a finding).

- **Private Mode:** CSO runs in a "no telemetry, no learning, no shared state" mode to ensure audit privacy and integrity.

For technical details on CSO architecture, scanner catalogs, container setup, execution policies, and verification lifecycle commands, see the child page [CSO Subsystem](#7.1).

```mermaid
flowchart LR
  subgraph "CSO Subsystem [lib/cso/, cso/ skill]"
    A["Scanner Catalog\n(lib/cso/scanners.ts)"]
    B["Docker/Container Setup\n(lib/cso/container.ts)"]
    C["Admission & Verification\n(lib/cso/runner.ts)"]
    D["Witness & Repair Bundles\n(lib/cso/bundles.ts)"]
    E["Snapshot & State\n(lib/cso/snapshot.ts)"]
    F["Native Launchers & Watchdog\n(bin/gstack-cso-launcher)"]
  end
  A --> C
  B --> C
  C --> D
  C --> E
  E --> F
```

Sources: `cso/SKILL.md:1-110`()

---

## 7.2 Browser-Side Content Security

The browser security layer is a multifaceted defense within the `/browse` infrastructure that protects against adversarial inputs and prompt injections during web browsing and tool usage.

- **Layered Defense Architecture:**  
  - *L1-L3 Layers (content-security.ts)*: Pure functional filters including datamarking content, hidden element stripping, ARIA regex scanning, URL blocklisting, and wrapping untrusted content with safe envelopes. These run directly inside the browse server and page content read paths, free of machine learning dependencies.  
  - *L4 Layer (security-classifier.ts)*: A TestSavantAI ONNX-based ML classifier hosted in a separate security sidecar process (`security-sidecar-entry.ts`), designed to detect complex and indirect prompt injections or jailbreak attempts using BERT-small models with progressive fallback and fail-open behavior.

- **Prompt Injection Detection:**  
  The system detects injection attempts in agent outputs and page snapshots, combining deterministic regex rules with probabilistic ML signals in an ensemble rule (`combineVerdict` method). The ensemble requires cross-confirmation of suspicious signals for blocking, minimizing false positives while maintaining high detection coverage.

- **Canary Leak Detection:**  
  Unique tokens ("canaries") are generated and injected into outputs to detect unintended data exfiltration or leaks across tool invocations and outgoing URLs. Deep recursive checks scan all command inputs for these tokens to rapidly identify any leak paths.

- **Audit & Logging:**  
  Actions flagged by any layer produce immediate user alerts and detailed logs for review. The system ensures independent firing and layered signal coexistence to prevent regressions or bypass.

- **Security Tests:**  
  The browser layer has extensive unit, integration, adversarial, and benchmark tests to guarantee defense-in-depth properties, stable ensemble behavior, and robustness against novel attacks before release.

For an in-depth technical dive into URL validation, prompt injection classifier design, adversarial test suites, audit logging, skill tokens, and profile isolation, see the child page [Browser Security Layer](#7.2).

```mermaid
flowchart LR
  subgraph "Browser Security Layers [browse/src/]"
    A["L1-L3 Filters\n(content-security.ts)"]
    B["L4 ML Classifier\n(security-classifier.ts)"]
    C["Security Sidecar Process\n(security-sidecar-entry.ts)"]
    D["Verdict Combiner\n(security.ts:combineVerdict)"]
    E["Canary Token Injection & Detection\n(security.ts:generateCanary, checkCanaryInStructure)"]
    F["Audit Logging & Alerts\n(server.ts, sidebar-agent.ts history traces)"]
  end
  A --> D
  B --> C --> D
  E --> D
  D --> F
```

Sources:  
- `browse/src/security-classifier.ts:1-174`  
- `browse/src/security.ts:1-149`  
- `browse/test/security-adversarial.test.ts:1-185`  
- `browse/test/security-adversarial-fixes.test.ts:1-86`  
- `browse/test/security-integration.test.ts:1-146`  
- `browse/test/security-bench.test.ts:1-153`()

---

## 7.3 Redaction & Egress Receipts

Controlling sensitive data leaving the system is vital to gstack's security and compliance model.

- **Redaction Engine & Pattern Library:**  
  The redaction capabilities scan outgoing content, commands, and data for sensitive patterns or secrets before they are sent outside. This engine uses a comprehensive library of redact patterns and applies them automatically to contain potential leaks.

- **Audit Logging:**  
  Every redaction event along with the original and redacted data portions is logged in the redact audit logs. This provides traceability for compliance audits.

- **Egress Receipts:**  
  Every egress action generates cryptographically linked hash-chain receipts stored securely in `~/.gstack/security/egress.jsonl`. These receipts enable audit trails demonstrating what data was sent, what was redacted, and when, supporting forensic analysis.

- **Pre-push Hooks & Dependency Security:**  
  Git pre-push hooks incorporate redaction checks to catch sensitive data inadvertently pushed to repositories. Dependency-security enforcement ensures no vulnerable or unapproved packages are used.

For detailed descriptions of the redact engine architecture, pattern catalog, audit log format, egress receipt chaining, and hook implementations, see the child page [Redaction & Egress Receipts](#7.3).

---

## Integration and Big Picture

gstack’s security posture spans from **developer supply chain audits (CSO)** through **runtime browser interaction (Browser Security Layer)** to **post-execution data control (Redaction & Egress)**. These layers complement each other with defense-in-depth guarantees:

```mermaid
flowchart TD
  NLP["Natural Language Space\n(User Prompts, Tool Inputs)"]
  CSO["CSO Subsystem\n(lib/cso/, cso/ skill)"]
  BrowseSec["Browser Security Layer\n(browse/src/security-classifier.ts,\nsecurity.ts, content-security.ts)"]
  Redact["Redact & Egress Controls\n(Redact engine, audit log, receipts)"]

  NLP --> CSO
  NLP --> BrowseSec
  BrowseSec --> Redact
  CSO -. audit results .-> Redact
  Redact -->|Egress Receipts| NLP
```

- User inputs and requests first undergo vulnerability scanning and auditing by CSO.  
- Browser interactions are continuously monitored by layered content filters and ML classifiers to detect prompt injection and unsafe content.  
- Finally, all outgoing data is processed through redaction and auditing to prevent leak of secrets or sensitive information.

Together, they form a continuous, verifiable chain of security checks backed by rigorous testing and operational discipline.

---

## See Also

- [CSO Subsystem](#7.1) — Full technical dive into the security audit and vulnerability orchestration system.  
- [Browser Security Layer](#7.2) — Detailed breakdown of browser-side prompt injection defenses and ML classification.  
- [Redaction & Egress Receipts](#7.3) — Description of the redact engine, audit trails, and compliance hooks.

---

# Summary Table of Key Security Components

| Component                | Purpose                                     | Location / Files                     | Notes                           |
|--------------------------|---------------------------------------------|------------------------------------|--------------------------------|
| CSO Subsystem            | Vulnerability scanning, reproduction, repair | `lib/cso/`, `cso/skill`, `bin/gstack-cso-launcher` | Runs in isolated Docker containers, trusted launcher |
| Browser Security Filters  | Prompt injection detection, URL validation   | `browse/src/security-classifier.ts`, `security.ts`, `content-security.ts` | Layered L1-L4 signals with ensemble verdict |
| Canary Detection         | Detect token leaks during command execution  | `browse/src/security.ts`            | Detects token leaks in deep nested commands |
| Verdict Combiner         | Aggregate signals to verdict                   | `browse/src/security.ts`            | Ensemble logic for blocking or warning |
| Redact Engine            | Pattern-based data redaction on egress        | *See 7.3 child page*                 | Enforces egress compliance, audit logs |
| Egress Receipts          | Hash chained receipts for outgoing data       | `~/.gstack/security/egress.jsonl`  | Immutable audit trail of data leaving gstack |

---

# Conclusion

gstack’s *Security & Compliance* commitment is realized via a **multi-tiered security architecture** that integrates specialized subsystems for vulnerability auditing, strong browser-side content security, and stringent data redaction and audit capabilities. This layered design provides defense-in-depth and traceability from source code to user interaction to data egress.

This high-level view sets the foundation for understanding gstack’s security claims. The child pages provide extensive technical and operational detail for each subsystem.

---

Sources:  
- `cso/SKILL.md:1-110`  
- `browse/src/security-classifier.ts:1-174`  
- `browse/src/security.ts:1-149`  
- `browse/test/security-adversarial.test.ts:1-185`  
- `browse/test/security-adversarial-fixes.test.ts:1-86`  
- `browse/test/security-integration.test.ts:1-146`  
- `browse/test/security-bench.test.ts:1-153`

---

