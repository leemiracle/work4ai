<!-- source: DeepWiki mcp.deepwiki.com · repo cn0xroot/IFDA · page 3 Data Model & Rules Engine · fetched 2026-11-16 -->

# Data Model & Rules Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifda/model.py](ifda/model.py)
- [ifda/rules/__init__.py](ifda/rules/__init__.py)

</details>



The IFDA system relies on a strictly defined shared data model and an externalized rules engine to ensure consistency across its hybrid Python/Go architecture. The data model acts as the formal contract between the Python analysis stages and the Go service layer, while the rules engine provides a decoupled mechanism for updating detection signatures without modifying the core logic.

### Shared Data Model

The core of the IFDA pipeline is defined by a set of Python dataclasses in [ifda/model.py:1-6](). These classes serve as the single source of truth for all firmware analysis results, including binary metadata, vulnerability findings, and filesystem inventory.

The model is designed to be fully JSON-serializable, allowing the Go service to ingest analysis results directly into its SQLite reporting database [service/reportdb.go:1-10](). Key components of the model include:

*   **`AnalysisReport`**: The root container for a completed scan, aggregating binaries, findings, and metadata [ifda/model.py:228-245]().
*   **`BinaryInfo`**: Detailed RE results for a single ELF, including architecture, mitigations (NX, Canary, PIE), and resolved functions [ifda/model.py:72-91]().
*   **`Finding`**: A prioritized vulnerability result (FR-VUL-7) containing severity, confidence, and supporting evidence [ifda/model.py:104-119]().
*   **`FileEntry`**: A comprehensive listing of every file in the firmware tree, answering the "did the scan cover this" question for analysts [ifda/model.py:155-173]().

For a complete field-level reference of the schema, see **[Core Data Model (ifda/model.py)](#3.1)**.

#### Code Entity Mapping: Model & Persistence

The following diagram illustrates how the Python `Finding` entity transitions from the analysis space into the Go service's persistent storage.

**Entity Lifecycle: Finding to ReportDB**
```mermaid
graph LR
    subgraph "Python: ifda/model.py"
        A["Finding (Class)"] -- "fingerprint()" --> B["Finding ID (hex)"]
        A -- "to_dict()" --> C["JSON Object"]
    end

    subgraph "Go: service/reportdb.go"
        C -- "json.Unmarshal" --> D["report_meta (Table)"]
        D --> E["findings (Table)"]
        B -- "Primary Key" --> E
    end

    subgraph "Go: service/triage.go"
        B -- "Key" --> F["TriageStore (JSON)"]
    end
```
**Sources:** [ifda/model.py:104-140](), [service/reportdb.go:1-30](), [service/triage.go:1-15]()

---

### Signature Rules Engine

IFDA employs an externalized signature system (NFR-USE-2) to detect secrets, configuration weaknesses, and known vulnerabilities. This allows security researchers to update the detection surface (e.g., adding a new API key regex) without redeploying the entire application.

The system is split into three primary components:
1.  **Secret Rules**: Regex-based patterns defined in `ifda/data/secret_rules.json` and processed by the `Rule` engine [ifda/rules/engine.py:1-25]().
2.  **YARA Integration**: An optional bridge that activates if `yara-python` is installed, allowing the use of standard `.yar` files for complex binary pattern matching [ifda/rules/__init__.py:1-16]().
3.  **Vulnerability DB**: A curated offline fallback (`vuln_db.json`) for CVE correlation when live NVD access is unavailable [ifda/data/vuln_db.json:1-10]().

For details on rule schemas and the application logic, see **[Signature Rules & Data Files](#3.2)**.

#### Code Entity Mapping: Rules Processing

This diagram shows how the `engine.py` logic interacts with data files to produce findings during the analysis phase.

**Rule Application Flow**
```mermaid
graph TD
    subgraph "Data Files"
        SRJ["secret_rules.json"]
        VDB["vuln_db.json"]
        YAR["*.yar (Optional)"]
    end

    subgraph "Engine: ifda/rules/engine.py"
        LR["load_rules()"]
        AR["apply_rules()"]
        RY["run_yara()"]
    end

    SRJ --> LR
    LR --> AR
    YAR --> RY
    
    subgraph "Pipeline: ifda/pipeline.py"
        PL["Pipeline.run()"]
    end

    AR --> PL
    RY --> PL
    VDB --> PL
```
**Sources:** [ifda/rules/__init__.py:1-26](), [ifda/rules/engine.py:1-50](), [ifda/pipeline.py:1-40]()

---

### Triage Persistence & Fingerprinting

A critical feature of the data model is the `fingerprint()` method in the `Finding` class [ifda/model.py:120-140](). This algorithm generates a stable identity for a finding based on its location (binary, function, address) and rule ID, rather than its description or severity. 

This ensures that if an analyst marks a finding as "False Positive" in the Go Web UI, that decision persists even if the firmware is re-scanned or if the detector's description text is updated (FR-VUL-8). The Go service maps these fingerprints to the `TriageStore` to maintain state across job lifecycles.

**Sources:** [ifda/model.py:120-140](), [service/triage.go:1-20]()

---

