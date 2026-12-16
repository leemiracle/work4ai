<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 9 Compliance and Security Scanning · fetched 2026-11-16 -->

# Compliance and Security Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-compliance/docs/prompt-defense-vectors.md](agent-governance-python/agent-compliance/docs/prompt-defense-vectors.md)
- [agent-governance-python/agent-compliance/pyproject.toml](agent-governance-python/agent-compliance/pyproject.toml)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py](agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py)
- [agent-governance-python/agent-compliance/tests/test_agt_cli.py](agent-governance-python/agent-compliance/tests/test_agt_cli.py)
- [agent-governance-python/agent-compliance/tests/test_cli_api_retry.py](agent-governance-python/agent-compliance/tests/test_cli_api_retry.py)
- [agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py](agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py)
- [agent-governance-python/agent-compliance/tests/test_prompt_defense.py](agent-governance-python/agent-compliance/tests/test_prompt_defense.py)
- [agent-governance-python/agent-compliance/tests/test_red_team_cli.py](agent-governance-python/agent-compliance/tests/test_red_team_cli.py)
- [agent-governance-python/agent-lightning/pyproject.toml](agent-governance-python/agent-lightning/pyproject.toml)
- [agent-governance-python/agent-marketplace/pyproject.toml](agent-governance-python/agent-marketplace/pyproject.toml)
- [agent-governance-python/agent-os/examples/carbon-auditor/pyproject.toml](agent-governance-python/agent-os/examples/carbon-auditor/pyproject.toml)
- [agent-governance-python/agent-os/examples/defi-sentinel/pyproject.toml](agent-governance-python/agent-os/examples/defi-sentinel/pyproject.toml)
- [agent-governance-python/agent-os/examples/grid-balancing/pyproject.toml](agent-governance-python/agent-os/examples/grid-balancing/pyproject.toml)
- [agent-governance-python/agent-os/examples/pharma-compliance/pyproject.toml](agent-governance-python/agent-os/examples/pharma-compliance/pyproject.toml)

</details>



The `agent-compliance` package provides a unified framework for verifying that AI agents and their governing policies adhere to security best practices and regulatory requirements. It serves as the auditing and verification layer of the Agent Governance Toolkit, integrating OWASP-aligned risk mitigation, automated security scanning, supply chain guards, and policy integrity verification [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:4-17]().

The primary entry point for these functions is the `agt` CLI, which namespaces governance commands including `verify` (OWASP ASI compliance), `integrity` (module tampering detection), `lint-policy` (policy validation), `test` (policy fixture replay), and `red-team` (adversarial testing) [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:7-14]().

### Governance and Compliance Architecture

The compliance stack bridges high-level regulatory requirements (like GDPR or NIST AI RMF) with low-level technical enforcements (like SHA-256 integrity hashes and bytecode checks). It ensures that every component—from the `PolicyEngine` to the `AgentIdentity` system—operates within a verified "Trust Tier".

**Compliance Entity Mapping**

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        REQ1["OWASP ASI 2026"]
        REQ2["GDPR / SOC2 / NIST AI RMF"]
        REQ3["Organization Policy"]
        REQ4["Supply Chain Trust"]
        REQ5["Credential Security"]
        REQ6["Contributor Reputation"]
    end

    subgraph "Code-Entity-Space"
        ["agt_CLI"] -- "verify" --> ["GovernanceVerifier"]
        ["agt_CLI"] -- "integrity" --> ["IntegrityVerifier"]
        ["agt_CLI"] -- "lint-policy" --> ["lint-policy_command"]
        ["agt_CLI"] -- "test" --> ["agt_test"]
        ["agt_CLI"] -- "cred" --> ["cred_command"]
        ["agt_CLI"] -- "red-team" --> ["red_team_command"]
        ["agt_CLI"] -- "contributor-check" --> ["agt-contributor-check"]
    end

    REQ1 --> ["GovernanceVerifier"]
    REQ2 --> ["GovernanceVerifier"]
    REQ3 --> ["lint-policy_command"]
    REQ4 --> ["IntegrityVerifier"]
    REQ5 --> ["cred_command"]
    REQ6 --> ["agt-contributor-check"]
```
Sources: [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:7-14](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:198-208](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:81-83]()

---

## [OWASP Agentic Top 10 Compliance](#9.1)

The toolkit provides coverage for the **OWASP Top 10 for Agentic Applications (2026)**. This compliance is verified via the `agt verify` command, which checks controls mapped to specific toolkit modules [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:178-185](). Static analysis of system prompts is performed by the `PromptDefenseEvaluator`, which checks for defenses against 17 attack vectors (12 OWASP LLM and 5 OWASP Agentic/ASI) including role-escape, instruction-override, and data-leakage [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:5-22](), [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:69-84]().

For details, see [OWASP Agentic Top 10 Compliance](#9.1).

---

## [Governance Attestation and PR Validation](#9.2)

Governance attestation ensures that every change to an agentic system is documented and reviewed against safety gates. The `PromptDefenseEvaluator` produces a `PromptDefenseReport` including a letter grade (A-F) based on `GRADE_THRESHOLD_LIST` and coverage metrics [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:45-51](), [agent-governance-python/agent-compliance/tests/test_prompt_defense.py:112-125](). These reports are used to validate PRs against required checklist sections.

For details, see [Governance Attestation and PR Validation](#9.2).

---

## [Security Scanner and Plugin Auditing](#9.3)

The toolkit employs a multi-layered security approach to audit plugins and skills. The `agt red-team` subcommand group provides utilities for adversarial testing, combining `PromptDefenseEvaluator` static scans with adversarial playbook execution via the chaos framework [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py:4-15](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py:53-67](). Additionally, the `agt cred` command group manages credential vaulting and auditing, including the `agt-credential-audit` tool to detect "credential laundering" patterns [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:200-201](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py:4-8]().

**Security Verification Pipeline**

```mermaid
flowchart LR
    subgraph "Artifacts"
        A[/"System_Prompts"/]
        B[/"Source_Modules"/]
        C[/"Adversarial_Playbooks"/]
    end

    subgraph "Verification_Logic"
        PD["PromptDefenseEvaluator"]
        IV["IntegrityVerifier"]
        AR["AdversarialRunner"]
    end

    subgraph "Security_Controls"
        RV["Regex_Vectors"]
        SH["SHA256_Hashes"]
        CF["Chaos_Faults"]
    end

    subgraph "Results"
        R1["PromptDefenseReport"]
        R2["IntegrityManifest"]
        R3["RedTeamAssessment"]
    end

    A --> PD
    B --> IV
    C --> AR
    
    PD --> RV
    IV --> SH
    AR --> CF
    
    RV --> R1
    SH --> R2
    CF --> R3
```
Sources: [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:74-84](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py:33-48](), [agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py:40-54]()

For details, see [Security Scanner and Plugin Auditing](#9.3).

---

## [Policy Linting, Integrity Verification, and Promotion](#9.4)

To prevent misconfiguration and tampering, the toolkit provides automated linting and integrity checks:

*   **Policy Linting:** The `agt lint-policy` command validates YAML policy files to catch logic errors [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:11-11]().
*   **Integrity Verification:** The `agt integrity` command generates and verifies SHA-256 manifests (`integrity.json`) for source files and critical functions [agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py:7-14](). It detects tampering by comparing live hashes against the manifest [agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py:88-102]().
*   **Regression Testing:** The `agt test` command allows developers to replay policy test fixtures against policy rules to report verdict mismatches [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:204-218]().

For details, see [Policy Linting, Integrity Verification, and Promotion](#9.4).

---

## [Extended Compliance Frameworks (SOC2, EU AI Act, NIST, ISO 42001)](#9.5)

The toolkit provides infrastructure to support enterprise compliance standards through `RuntimeEvidence` manifests and reputation tracking. The `agt-contributor-check` tool evaluates GitHub contributor profiles for signals of coordinated inauthentic behavior (account-shape anomalies, cross-repo spray), helping maintain supply chain security for frameworks like the EU AI Act [agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py:4-9](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py:164-180]().

For details, see [Extended Compliance Frameworks (SOC2, EU AI Act, NIST, ISO 42001)](#9.5).

---
**Sources:**
* [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:4-218]()
* [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:5-113]()
* [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py:4-91]()
* [agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py:4-180]()
* [agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py:4-14]()
* [agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py:7-102]()

---

