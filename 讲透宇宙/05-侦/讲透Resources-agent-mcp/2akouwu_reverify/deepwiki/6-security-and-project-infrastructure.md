<!-- source: DeepWiki mcp.deepwiki.com · repo 2akouwu/reverify · page 6 Security and Project Infrastructure · fetched 2026-11-16 -->

# Security and Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [reverify/boundary_auditor.py](reverify/boundary_auditor.py)
- [reverify/frida_bridge.py](reverify/frida_bridge.py)

</details>



This page provides a high-level overview of the security posture, continuous integration pipelines, test suite organization, and project governance for `reverify`. Reverify operates at the intersection of automated LLM reasoning and binary reverse engineering, requiring strict security boundaries around code execution and filesystem/network access, rigorous CI/CD evaluation gates to prevent false-VERIFIED acceptances, and clear contribution workflows.

For detailed technical breakdowns, see the following child pages:
- [Security Boundaries and Hardening](#6.1)
- [CI, Fuzzing and Release Workflows](#6.2)
- [Test Suite Organization](#6.3)
- [Contributing and Project Policies](#6.4)

```mermaid
graph TD
    subgraph "CI Pipeline [ci.yml]"
        CI["GitHub Actions Workflow<br>.github/workflows/ci.yml"] --> Tests["Unittest Discovery<br>reverify/tests/"]
        CI --> Bench["Benchmark Gates<br>prologue_prior.py / verifier_matrix.py"]
        CI --> Score["OpenSSF Scorecard<br>.github/workflows/scorecard.yml"]
    end
    subgraph "Security Hardening"
        Auditor["Path & Network Auditors<br>reverify/boundary_auditor.py"]
        Frida["Dynamic Instrumentation<br>reverify/frida_bridge.py"]
        Policy["Security Policy<br>SECURITY.md"]
    end
    CI -.-> Auditor
    Policy -.-> Auditor
```
*Sources: [.github/workflows/ci.yml:1-134](), [.github/workflows/scorecard.yml:1-39](), [reverify/boundary_auditor.py:21-180](), [SECURITY.md:1-28]()*

---

## 6.1 Security Boundaries and Hardening

Reverify enforces strict isolation between untrusted binary artifacts, dynamic instrumentation tools, and the host environment. The codebase contains specialized defensive auditing classes—such as `PathBoundaryAuditor` and `NetworkBoundaryAuditor`—to prevent path traversal, NT device namespace injection, Alternate Data Stream (ADS) tampering, and Server-Side Request Forgery (SSRF) against internal or cloud metadata endpoints [reverify/boundary_auditor.py:21-180](). Additionally, dynamic execution helpers like `FridaScriptGenerator` provide controlled template generation for hooking functions, bypassing anti-debugging checks, and patching memory safely [reverify/frida_bridge.py:6-140](). Project scope, authorized use boundaries, and vulnerability reporting procedures are formally defined in the security policy [SECURITY.md:1-28]().

For details, see [Security Boundaries and Hardening](#6.1).

```mermaid
graph TD
    subgraph "Boundary Auditor [boundary_auditor.py]"
        PBA["PathBoundaryAuditor<br>is_safe_path / audit_path"] --> PathChecks["DOS Names / UNC / ADS Check"]
        NBA["NetworkBoundaryAuditor<br>is_private_or_loopback_ip"] --> NetChecks["Metadata IP / SSRF Filtering"]
    end
    subgraph "Instrumentation [frida_bridge.py]"
        FSG["FridaScriptGenerator<br>generate_function_hook"] --> Hooks["Interceptor / Anti-Debug"]
    end
    subgraph "Governance [SECURITY.md]"
        SecPol["Security Policy<br>Authorized Use & Reporting"]
    end
```
*Sources: [reverify/boundary_auditor.py:21-180](), [reverify/frida_bridge.py:6-140](), [SECURITY.md:1-28]()*

---

## 6.2 CI, Fuzzing and Release Workflows

The continuous integration architecture uses GitHub Actions matrices to validate the pure-Python core alongside full binary analysis engine configurations (`capstone`, `unicorn`, `lief`, `z3`) across Linux, Windows, and macOS [.github/workflows/ci.yml:1-34](). PRs and pushes are gated by automated test execution [.github/workflows/ci.yml:49-58](), strict zero-false-VERIFIED benchmark verification gates [.github/workflows/ci.yml:66-71](), reproducible corpus compilation [.github/workflows/ci.yml:81-91](), reconstruction re-executability checks [.github/workflows/ci.yml:101-108](), and OpenSSF Scorecard supply-chain hygiene assessments [.github/workflows/scorecard.yml:1-39](). A single aggregated job `ci-ok` acts as the required branch protection gate [.github/workflows/ci.yml:124-134]().

For details, see [CI, Fuzzing and Release Workflows](#6.2).

---

## 6.3 Test Suite Organization

The `reverify/tests` directory houses the test suite (comprising 29 test modules), which validates parser robustness, differential verification logic, fuzzing behavior, address space resolution, and regression cases. Tests are organized for automated discovery via Python's standard `unittest` framework and executed under diverse environment profiles [.github/workflows/ci.yml:51-56]().

For details, see [Test Suite Organization](#6.3).

---

## 6.4 Contributing and Project Policies

Project participation is governed by contributing guidelines, pull request/issue templates (including specialized false-verified report formats), CodeRabbit review configurations, and licensing terms [LICENSE:1-21](). Contributions must adhere to the zero-false-accept accuracy standard and maintain compatibility across both pure-Python fallback modes and full engine environments.

For details, see [Contributing and Project Policies](#6.4).

---

