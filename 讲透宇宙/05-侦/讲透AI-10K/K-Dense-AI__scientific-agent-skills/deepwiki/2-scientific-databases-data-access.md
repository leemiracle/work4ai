<!-- source: DeepWiki mcp.deepwiki.com · repo K-Dense-AI/scientific-agent-skills · page 2 Scientific Databases & Data Access · fetched 2026-11-19 -->

# Scientific Databases & Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/database-lookup/SKILL.md](skills/database-lookup/SKILL.md)
- [skills/database-lookup/references/alphafold.md](skills/database-lookup/references/alphafold.md)
- [skills/database-lookup/references/clinicaltrials.md](skills/database-lookup/references/clinicaltrials.md)
- [skills/database-lookup/references/retrieval-contract.md](skills/database-lookup/references/retrieval-contract.md)
- [skills/imaging-data-commons/SKILL.md](skills/imaging-data-commons/SKILL.md)
- [skills/imaging-data-commons/references/bigquery_guide.md](skills/imaging-data-commons/references/bigquery_guide.md)
- [skills/imaging-data-commons/references/cli_guide.md](skills/imaging-data-commons/references/cli_guide.md)
- [skills/imaging-data-commons/references/clinical_data_guide.md](skills/imaging-data-commons/references/clinical_data_guide.md)
- [skills/imaging-data-commons/references/cloud_storage_guide.md](skills/imaging-data-commons/references/cloud_storage_guide.md)
- [skills/imaging-data-commons/references/dicomweb_guide.md](skills/imaging-data-commons/references/dicomweb_guide.md)
- [skills/imaging-data-commons/references/digital_pathology_guide.md](skills/imaging-data-commons/references/digital_pathology_guide.md)
- [skills/imaging-data-commons/references/index_tables_guide.md](skills/imaging-data-commons/references/index_tables_guide.md)
- [skills/imaging-data-commons/references/licensing_and_citation.md](skills/imaging-data-commons/references/licensing_and_citation.md)
- [skills/imaging-data-commons/references/mcp_guide.md](skills/imaging-data-commons/references/mcp_guide.md)
- [skills/imaging-data-commons/references/parquet_access_guide.md](skills/imaging-data-commons/references/parquet_access_guide.md)
- [skills/imaging-data-commons/references/sql_patterns.md](skills/imaging-data-commons/references/sql_patterns.md)
- [skills/imaging-data-commons/references/use_cases.md](skills/imaging-data-commons/references/use_cases.md)

</details>



This page provides a high-level overview of the scientific, biomedical, and financial database skills available within the repository. These tools enable AI agents to retrieve structured data across biology, chemistry, clinical research, physics, and economics.

The database infrastructure is divided into three primary categories: a unified gateway for broad API access, specialized tools for high-value scientific datasets (such as NCI cancer imaging), and dedicated literature search utilities for paper retrieval and management.

## Database Ecosystem Overview

The codebase provides access to over 100 databases through a combination of direct REST API wrappers and specialized Python SDKs. The `database-lookup` skill alone catalogs 78 public databases [skills/database-lookup/SKILL.md:11-13](), while specialized skills like `imaging-data-commons` provide deep access to multi-terabyte datasets [skills/imaging-data-commons/SKILL.md:16-18]().

### Data Access Architecture
The following diagram illustrates how natural language queries are routed through specific code entities to access external scientific data.

**Scientific Data Retrieval Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Query (e.g., 'Find lung CT scans')"]
    end

    subgraph "Code Entity Space"
        Gateway["database-lookup (Skill)"]
        IDC_Skill["imaging-data-commons (Skill)"]
        LitSkill["literature-search (Skill)"]
        
        subgraph "Internal Logic"
            IDC_Client["IDCClient (Python SDK)"]
            REST_Handler["database-lookup references"]
            Paper_Search["paper-lookup scripts"]
        end
    end

    subgraph "External Data Space"
        PubChem["PubChem API"]
        PubMed["NCBI PubMed"]
        IDC_Cloud["NCI Imaging Data Commons (GCS/S3)"]
        BigQuery["IDC BigQuery Public Data"]
    end

    User --> Gateway
    User --> IDC_Skill
    User --> LitSkill

    Gateway --> REST_Handler
    IDC_Skill --> IDC_Client
    
    IDC_Client --> IDC_Cloud
    IDC_Client --> BigQuery
    REST_Handler --> PubChem
    LitSkill --> Paper_Search
    Paper_Search --> PubMed
```
Sources: [skills/database-lookup/SKILL.md:11-29](), [skills/imaging-data-commons/SKILL.md:20-60](), [skills/imaging-data-commons/references/cloud_storage_guide.md:15-25]()

---

## 2.1 Unified Database Lookup (78+ Databases)
The `database-lookup` skill acts as a central gateway to 78 public scientific, biomedical, and economic databases [skills/database-lookup/SKILL.md:2-3](). It standardizes requests to various REST APIs and returns structured results with a mandatory "Retrieval Contract" to ensure provenance and reproducibility [skills/database-lookup/references/retrieval-contract.md:1-20]().

*   **Biology/Genomics:** UniProt, Ensembl, NCBI Gene, GEO, AlphaFold DB, Reactome, and BRENDA [skills/database-lookup/SKILL.md:59-75]().
*   **Chemistry/Drugs:** PubChem, ChEMBL, DrugBank, and BindingDB [skills/database-lookup/SKILL.md:63-69]().
*   **Economics/Finance:** FRED, World Bank, US Treasury, and Alpha Vantage [skills/database-lookup/SKILL.md:42-45]().

For details, see [Unified Database Lookup (78+ Databases)](#2.1).

**Sources:** [skills/database-lookup/SKILL.md:1-75](), [skills/database-lookup/references/retrieval-contract.md:1-20]()

---

## 2.2 Literature & Paper Search Skills
These skills are optimized for retrieving, summarizing, and managing scientific publications. They handle complex tasks like identifier resolution and full-text retrieval with line-pinned citations.
*   **Paper Lookup:** Access to PubMed, arXiv, bioRxiv, Semantic Scholar, CrossRef, PMC, and OpenAlex.
*   **Specialized discovery:** `bgpt-paper-search` for AI-assisted literature discovery and `paperzilla` (`pz`) for canonical paper retrieval.
*   **Biomedical Full-Text:** `Paperclip` CLI for high-fidelity access to biomedical papers with precise citation anchoring.

For details, see [Literature & Paper Search Skills](#2.2).

---

## 2.3 Specialized Scientific Databases
Dedicated skills exist for high-value datasets that require specific handling, such as SQL-based metadata exploration or specialized SDKs.
*   **Imaging Data Commons (IDC):** Access to NCI's cancer radiology (CT, MR, PET) and pathology datasets using the `IDCClient` and `idc-index` [skills/imaging-data-commons/SKILL.md:50-60](). It supports metadata queries via DuckDB, BigQuery, and direct Parquet access [skills/imaging-data-commons/references/parquet_access_guide.md:1-10]().
*   **PrimeKG:** The Precision Medicine Knowledge Graph for drug repurposing and disease mechanism exploration.
*   **DepMap:** The Cancer Dependency Map for gene dependency scores and drug sensitivity.
*   **NCATS ARAX:** A biomedical knowledge graph for exploring relationships between drugs, genes, and diseases.

For details, see [Specialized Scientific Databases](#2.3).

**Sources:** [skills/imaging-data-commons/SKILL.md:14-121](), [skills/imaging-data-commons/references/bigquery_guide.md:20-31]()

---

## Integration with Scientific Workflows

Scientific data access in this repository is designed to be multi-modal. For example, a user may discover a cohort in IDC using metadata SQL, then download the images using high-speed cloud storage paths.

**Imaging Research Data Orchestration**
```mermaid
sequenceDiagram
    participant A as AI Agent
    participant C as IDCClient (idc-index)
    participant BQ as BigQuery (dicom_all)
    participant S3 as AWS S3 (idc-open-data)
    
    A->>C: Initialize client (IDCClient)
    A->>BQ: Complex metadata join (segmentations + clinical)
    BQ-->>A: List of SeriesInstanceUIDs
    A->>C: Request download (download_from_selection)
    C->>S3: Parallel transfer via s5cmd
    S3-->>A: DICOM files in local directory
```
Sources: [skills/imaging-data-commons/references/use_cases.md:24-59](), [skills/imaging-data-commons/references/cloud_storage_guide.md:132-143]()

---

