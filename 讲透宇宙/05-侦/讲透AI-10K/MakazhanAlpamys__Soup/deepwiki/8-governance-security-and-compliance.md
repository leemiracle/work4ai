<!-- source: DeepWiki mcp.deepwiki.com · repo MakazhanAlpamys/Soup · page 8 Governance, Security, and Compliance · fetched 2026-11-19 -->

# Governance, Security, and Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/soup_cli/commands/bom.py](src/soup_cli/commands/bom.py)
- [src/soup_cli/utils/bom.py](src/soup_cli/utils/bom.py)
- [tests/test_v0560.py](tests/test_v0560.py)
- [tests/test_v0590.py](tests/test_v0590.py)
- [tests/test_v0600_part_b.py](tests/test_v0600_part_b.py)
- [tests/test_v0600_part_e.py](tests/test_v0600_part_e.py)

</details>



Soup provides a multi-layered governance framework designed for high-stakes environments (e.g., healthcare, finance, and research). The system integrates model provenance, cryptographic signing, automated compliance reporting, and path-safety enforcement to ensure that every fine-tuned artifact is traceable, secure, and compliant with emerging regulations like the EU AI Act.

## Framework Architecture

The governance layer operates across the training and distribution lifecycle, capturing metadata at the point of creation and verifying it during deployment or merging.

### Governance Data Flow
```mermaid
graph TD
    subgraph "Training Phase"
        A["soup train"] -- "captures" --> B["RegistryStore (SQLite)"]
        B --> C["Lineage Hashing (Base/Config/Data)"]
        C --> D["soup bom emit"]
    end

    subgraph "Verification Phase"
        D --> E["CycloneDX / SPDX BOM"]
        F["soup adapters sign"] -- "Ed25519" --> G[".soup-signature.json"]
        G --> H["soup adapters verify"]
    end

    subgraph "Compliance & Audit"
        B -- "extract" --> I["EU AI Act Annex XI/XII"]
        J["Audit Log (JSONL)"] -- "redact" --> K["Secure Audit Trail"]
    end

    [soup_cli/utils/registry.py:10-50]()
    [soup_cli/utils/bom.py:70-90]()
    [soup_cli/utils/adapter_sign.py:35-50]()
```
Sources: [src/soup_cli/utils/registry.py:10-50](), [src/soup_cli/utils/bom.py:70-90](), [src/soup_cli/utils/adapter_sign.py:35-50]()

## Model Registry and Lineage Tracking
The `RegistryStore` acts as the single source of truth for all local model operations. It uses a SQLite backend to track model lineage by hashing the base model, the `soup.yaml` configuration, and the training dataset. This ensures that any given adapter can be traced back to its exact training conditions.

Key features include:
* **`RegistryStore`**: Manages the local database of training runs and artifacts.
* **`soup can`**: Packages models into immutable, portable containers with embedded metadata.
* **Data Flywheel (`soup loop`)**: Automates the iteration of DPO pipelines while maintaining strict versioning.

For details, see [Model Registry and Lineage Tracking](#8.1).

Sources: [src/soup_cli/utils/registry.py:1-100]()

## Bill of Materials, Attestation, and Compliance
Soup automates the generation of machine-readable compliance artifacts. The `soup bom emit` command generates industry-standard Bill of Materials (BOM) files, including the **CycloneDX 1.6 ML-BOM** extension and the **SPDX 2.3 AI Profile**.

| Feature | Implementation |
| :--- | :--- |
| **BOM Generation** | `build_cyclonedx_bom` and `build_spdx_bom` in [src/soup_cli/utils/bom.py:184-250]() |
| **Attestation** | `soup attest` generates in-toto SLSA-3 provenance statements. |
| **Signing** | `soup adapters sign` uses Ed25519 or Sigstore for cryptographic integrity. |
| **EU AI Act** | Automated rendering of Annex XI and XII technical documentation templates. |

For details, see [Bill of Materials, Attestation, and Compliance](#8.2).

Sources: [src/soup_cli/utils/bom.py:1-15](), [src/soup_cli/commands/bom.py:26-58](), [tests/test_v0590.py:4-12]()

## Security Model and Path Safety
The security model is built on the principle of local execution safety. Soup implements strict path containment via `enforce_under_cwd_and_no_symlink` to prevent directory traversal attacks and symlink races (TOCTOU).

### Security Entity Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        P1["enforce_under_cwd_and_no_symlink"]
        P2["strict_safetensors=True"]
        P3["AuditLogWriter"]
        P4["LicenseCompatibilityMatrix"]
    end

    subgraph "Security Domain"
        D1["Path Safety / Jailbreak Prevention"]
        D2["Supply Chain Security"]
        D3["Regulatory Audit"]
        D4["Legal Compliance"]
    end

    P1 -- "enforces" --> D1
    P2 -- "prevents pickle" --> D2
    P3 -- "redacts secrets" --> D3
    P4 -- "blocks conflicts" --> D4

    [src/soup_cli/utils/paths.py:20-45]()
    [src/soup_cli/utils/license_matrix.py:20-40]()
```
Sources: [src/soup_cli/utils/paths.py:20-45](), [src/soup_cli/utils/license_matrix.py:20-40](), [tests/test_v0600_part_e.py:20-34]()

Additional security controls include:
* **Secret Redaction**: Automatic masking of API keys and tokens in audit logs.
* **License Matrix**: A `LicenseCompatibilityMatrix` that blocks the merging of adapters with conflicting licenses (e.g., GPL-3.0 vs. Apache-2.0) unless explicitly overridden.
* **ReDoS Hardening**: Hardened regular expressions in all data parsing utilities.

For details, see [Security Model and Path Safety](#8.3).

Sources: [tests/test_v0600_part_e.py:89-100](), [src/soup_cli/utils/bom.py:12-15](), [tests/test_v0590.py:7-9]()

---

