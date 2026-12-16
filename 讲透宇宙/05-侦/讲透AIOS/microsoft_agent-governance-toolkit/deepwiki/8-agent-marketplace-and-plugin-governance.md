<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 8 Agent Marketplace and Plugin Governance · fetched 2026-11-16 -->

# Agent Marketplace and Plugin Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-compliance/pyproject.toml](agent-governance-python/agent-compliance/pyproject.toml)
- [agent-governance-python/agent-lightning/pyproject.toml](agent-governance-python/agent-lightning/pyproject.toml)
- [agent-governance-python/agent-marketplace/README.md](agent-governance-python/agent-marketplace/README.md)
- [agent-governance-python/agent-marketplace/pyproject.toml](agent-governance-python/agent-marketplace/pyproject.toml)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py](agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py](agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py)
- [agent-governance-python/agent-marketplace/tests/test_artifact_fetch.py](agent-governance-python/agent-marketplace/tests/test_artifact_fetch.py)
- [agent-governance-python/agent-marketplace/tests/test_installer_atomic_and_verify.py](agent-governance-python/agent-marketplace/tests/test_installer_atomic_and_verify.py)
- [agent-governance-python/agent-marketplace/tests/test_marketplace.py](agent-governance-python/agent-marketplace/tests/test_marketplace.py)
- [agent-governance-python/agent-marketplace/tests/test_parse_dependency.py](agent-governance-python/agent-marketplace/tests/test_parse_dependency.py)
- [agent-governance-python/agent-marketplace/tests/test_sandbox_scan.py](agent-governance-python/agent-marketplace/tests/test_sandbox_scan.py)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/installer.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/installer.py)
- [agent-governance-python/agent-mesh/tests/snapshots/handshake_challenge.json](agent-governance-python/agent-mesh/tests/snapshots/handshake_challenge.json)
- [agent-governance-python/agent-mesh/tests/snapshots/handshake_response.json](agent-governance-python/agent-mesh/tests/snapshots/handshake_response.json)
- [agent-governance-python/agent-mesh/tests/test_marketplace.py](agent-governance-python/agent-mesh/tests/test_marketplace.py)
- [agent-governance-python/agent-mesh/tests/test_otel_sdk.py](agent-governance-python/agent-mesh/tests/test_otel_sdk.py)
- [agent-governance-python/agent-os/examples/carbon-auditor/pyproject.toml](agent-governance-python/agent-os/examples/carbon-auditor/pyproject.toml)
- [agent-governance-python/agent-os/examples/defi-sentinel/pyproject.toml](agent-governance-python/agent-os/examples/defi-sentinel/pyproject.toml)
- [agent-governance-python/agent-os/examples/grid-balancing/pyproject.toml](agent-governance-python/agent-os/examples/grid-balancing/pyproject.toml)
- [agent-governance-python/agent-os/examples/pharma-compliance/pyproject.toml](agent-governance-python/agent-os/examples/pharma-compliance/pyproject.toml)
- [agent-governance-python/agent-sre/src/agent_sre/slo/persistence.py](agent-governance-python/agent-sre/src/agent_sre/slo/persistence.py)
- [agent-governance-python/agent-sre/tests/unit/test_sli_persistence.py](agent-governance-python/agent-sre/tests/unit/test_sli_persistence.py)

</details>



The Agent Marketplace is the central hub for discovering, verifying, installing, and governing plugins that extend agent capabilities. It supports a variety of plugin formats and enforces rigorous governance via cryptographic signature verification, restricted-import scanning, trust scoring, and policy enforcement.

This governance ensures that plugins conform to security and operational standards before and during runtime, enabling safe integration of third-party tools. The core functionality resides in the `agent-marketplace` package, providing a dedicated security contract for plugin lifecycle management [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:3-20]().

---

## Marketplace Architecture and Component Mapping

The marketplace layers encompass discovery, installation, and verification. The following diagram maps the high-level natural language concepts to core code entities.

**Agent Marketplace High-Level Component Mapping**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PD["Plugin Discovery"]
        IN["Installation & Verification"]
        TE["Trust Evaluation & Signing"]
        PE["Policy Enforcement"]
        WB["Workflow Bundling"]
    end

    subgraph "Code_Entity_Space"
        PR["PluginRegistry"]
        PI["PluginInstaller"]
        PM["PluginManifest"]
        PS["PluginSigner"]
        MP["MarketplacePolicy"]
        PTS["PluginTrustStore"]
        WFB["WorkflowBundle"]
    end

    PD --> PR
    IN --> PI
    IN --> PS
    TE --> PM
    TE --> PTS
    PE --> MP
    WB --> WFB

    PR -.-> "agent_marketplace/registry.py::PluginRegistry"
    PI -.-> "agent_marketplace/installer.py::PluginInstaller"
    PM -.-> "agent_marketplace/manifest.py::PluginManifest"
    PS -.-> "agentmesh/marketplace/_marketplace_impl.py::PluginSigner"
    MP -.-> "agent_marketplace/marketplace_policy.py::MarketplacePolicy"
    PTS -.-> "agent_marketplace/trust_tiers.py::PluginTrustStore"
    WFB -.-> "agent_marketplace/workflow_bundle.py::WorkflowBundle"
```

The modular design ensures clear separation of concerns:
- `PluginRegistry`: Manages in-memory and file-based persistence of plugin manifests with semver-aware version matching via `_semver_tuple` [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py:150-191]().
- `PluginInstaller`: Orchestrates downloads, SHA-256 verification, and restricted-import scanning [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:67-79]().
- `PluginManifest`: Defines the declarative schema for metadata, capabilities, and dependencies [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:45-59]().
- `PluginSigner`: Handles canonical JSON serialization and Ed25519 signing [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:136-156]().
- `MarketplacePolicy`: Defines rules for plugin compliance and enforcement.
- `PluginTrustStore`: Manages persistent trust scores and event history for plugins.

**Sources:** [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:67-94](), [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py:150-191](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:45-92]().

---

## Plugin Lifecycle and Registry

The plugin lifecycle begins with registration in the `PluginRegistry`. This registry maintains manifests and supports operations like `register`, `unregister`, and `get_plugin` [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py:159-191]().

The `PluginInstaller` manages deployment with several critical security guards:
- **Signature Verification**: Validates Ed25519 signatures against a set of `_trusted_keys` frozen at construction time to prevent runtime mutation [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:89-93](), [agent-governance-python/agent-marketplace/tests/test_marketplace.py:134-148]().
- **Artifact Integrity**: Downloads `.zip` artifacts and verifies the SHA-256 hex digest against `manifest.artifact_sha256` [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:164-166]().
- **Import Sandboxing**: Scans `*.py` files for `RESTRICTED_MODULES` like `subprocess`, `os`, and `ctypes` at install-time [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:51-60]().
- **Atomic Writes**: Manifests are written atomically via `_atomic_write_yaml` to prevent torn writes [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:171-171]().

The toolkit supports multiple plugin types: `POLICY_TEMPLATE`, `INTEGRATION`, `AGENT`, and `VALIDATOR` [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:36-42]().

For detailed lifecycle mechanics and registry interactions, see [Plugin Lifecycle and Registry](#8.1).

**Sources:** [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:137-186](), [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py:150-191](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:36-42]().

---

## Trust Tiers and Marketplace Policy

The marketplace categorizes plugins into trust tiers (e.g., `revoked`, `probationary`, `standard`, `trusted`, `verified`). These tiers govern runtime access and are determined by a trust score. Each tier has specific capability limits, such as token budgets and tool access restrictions.

**Plugin Verification and Installation Flow**

```mermaid
sequenceDiagram
    participant CLI as "agentmesh plugin install"
    participant REG as "PluginRegistry"
    participant PI as "PluginInstaller"
    participant V as "verify_signature"
    participant MP as "MarketplacePolicy"
    participant PTS as "PluginTrustStore"

    CLI->>REG: get_plugin(name, version)
    REG-->>CLI: PluginManifest
    CLI->>PI: install(name, version)
    PI->>V: verify_signature(manifest, public_key)
    V-->>PI: valid
    PI->>PI: _fetch_artifact (SHA-256 check)
    PI->>PI: scan_source_files (AST check)
    PI->>PTS: compute_initial_score(manifest)
    PTS-->>PI: initial_score
    PI->>MP: evaluate_plugin_compliance(manifest, initial_score)
    MP-->>PI: compliance_result
    alt If compliant
        PI-->>CLI: Installation Path
    else If non-compliant
        PI--xCLI: MarketplaceError (policy violation)
    end
```

Key security attributes included in the trust evaluation:
- **Canonicalization**: Signatures are generated against stable JSON using `sort_keys=True` and `ensure_ascii=True` to ensure byte-identical output across machines [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:136-156]().
- **Dependency Resolution**: Supports requirement specifiers to resolve plugin dependencies [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:155-158]().
- **Format Adaptation**: The system supports verifying manifests with strict version validation [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:108-127]().

For comprehensive detail on trust tier rules and policy enforcement logic, see [Trust Tiers and Marketplace Policy](#8.2).

**Sources:** [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:99-136](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:136-156](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:108-127]().

---

## Security Scanning and Policy Enforcement

Policy enforcement occurs via the `MarketplacePolicy` class and install-time scanning utilities.

The toolkit provides automated scanning for vulnerabilities:
- **Restricted Modules**: The `RESTRICTED_MODULES` set blocks imports of `subprocess`, `os`, `shutil`, `ctypes`, and `importlib` during install-time AST scanning [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:51-60]().
- **On-disk Verification**: The `ARTIFACT_FILENAME` (`.artifact.zip`) is retained in the plugin directory to allow re-verification of the hash [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:62-64]().
- **Version Integrity**: Version strings are validated against an ASCII-only regex `_ASCII_DIGITS_RE` to prevent Unicode digit bypasses that could crash registry sorting [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:33-33](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:108-127]().

**Sources:** [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:122-123](), [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:62-64](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:108-127]().

---

## Summary and Further Reading

The Agent Marketplace system provides:
- **Plugin Registry Management**: Version tracking and manifest persistence [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py:150-191]().
- **Cryptographic Verification**: Ed25519-based signing of canonical manifests [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:136-156]().
- **Static Analysis**: Install-time scanning for restricted Python imports [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:51-60]().
- **Trust Management**: Support for tiered trust levels and capability limits.

For technical details on installation and lifecycle mechanics, see [Plugin Lifecycle and Registry](#8.1).

For policy details and trust tier management, see [Trust Tiers and Marketplace Policy](#8.2).

**Sources:**
- [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:1-186]()
- [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:1-158]()
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py:1-191]()

---

