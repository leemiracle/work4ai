<!-- source: DeepWiki mcp.deepwiki.com · repo Pithus/bazaar · page 3 APK Analysis Pipeline · fetched 2026-11-16 -->

# APK Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/fingerprinting.py](bazaar/core/fingerprinting.py)
- [bazaar/core/tasks.py](bazaar/core/tasks.py)
- [bazaar/core/utils.py](bazaar/core/utils.py)

</details>



The APK Analysis Pipeline is the core engine of Pithus, responsible for transforming a raw Android application package (APK) into a comprehensive security report. The workflow transitions from file ingestion and metadata extraction to a distributed set of asynchronous analysis tasks, eventually aggregating all findings into Elasticsearch for search and visualization.

## Workflow Overview

The pipeline follows a structured sequence:
1.  **Ingestion**: An APK is uploaded via the Web UI or REST API.
2.  **Fingerprinting**: The system calculates the SHA-256 hash and checks for deduplication.
3.  **Attribute Extraction**: Initial metadata (package name, permissions, certificates) is extracted to create the base Elasticsearch document.
4.  **Async Dispatch**: A series of specialized analysis tasks are queued via `django-q`.
5.  **Storage & Indexing**: Results from tools like APKiD, Quark, and MobSF are stored back into the APK's Elasticsearch document.

### System Flow Diagram

The following diagram illustrates the transition from the Django application layer to the background worker tasks and the storage layer.

**APK Processing Architecture**
```mermaid
graph TD
    subgraph "Django Web / API"
        Upload["POST /api/v1/upload"]
        BasicExt["extract_attributes()"]
    end

    subgraph "Task Queue (Django-Q)"
        Worker["tasks.py"]
        APKiD["apkid_analysis"]
        Quark["quark_analysis"]
        MobSF["mobsf_analysis"]
        VT["vt_analysis"]
        YARA["yara_analysis"]
    end

    subgraph "Storage Layer"
        Minio[("Minio (Object Store)")]
        ES[("Elasticsearch (APK Index)")]
    end

    Upload -->|Store File| Minio
    Upload -->|Trigger| BasicExt
    BasicExt -->|Index Metadata| ES
    BasicExt -->|Dispatch Tasks| Worker
    Worker --> APKiD
    Worker --> Quark
    Worker --> MobSF
    Worker --> VT
    Worker --> YARA
    APKiD & Quark & MobSF & VT & YARA -->|Update Document| ES
```
Sources: [bazaar/core/tasks.py:51-105](), [bazaar/core/api_view.py:1-50]()

---

## 1. APK Ingestion & Attribute Extraction
Every analysis starts with the `extract_attributes` task. This task uses the `ApplicationSignature` class to generate a unique identity for the APK, including its Universal Application ID (UAID). It leverages `androguard` to parse the `AndroidManifest.xml` for permissions, activities, and services.

*   **Deduplication**: SHA-256 is used as the primary identifier in both Minio and Elasticsearch.
*   **Metadata**: Includes SDK versions, signing certificate details, and package identity.

For details, see [APK Ingestion & Attribute Extraction](#3.1).

Sources: [bazaar/core/fingerprinting.py:204-220](), [bazaar/core/tasks.py:66-104]()

---

## 2. Static Analysis Modules
Once basic attributes are indexed, Pithus triggers several static analysis engines. These run as independent asynchronous tasks to ensure the web interface remains responsive.

| Task Name | Tool/Engine | Purpose |
| :--- | :--- | :--- |
| `apkid_analysis` | APKiD | Detects packers, compilers, and obfuscators. |
| `quark_analysis` | Quark-Engine | Scores malicious behavior based on JSON rules. |
| `mobsf_analysis` | MobSF | Performs deep static analysis and security linting. |
| `extract_ioc` | Custom Regex | Extracts URLs, Emails, and potential hardcoded secrets. |

For details, see [Static Analysis Modules](#3.2).

Sources: [bazaar/core/tasks.py:107-119](), [bazaar/core/tasks.py:22-24]()

---

## 3. Fuzzy Hashing & Similarity Search
To identify related malware samples or rebranded applications, Pithus computes fuzzy hashes for both the entire APK and the individual DEX files.
*   **SSDEEP**: Used for whole-file similarity.
*   **Dexofuzzy**: Specifically targets the Dalvik Executable code to find functionally similar samples even if resources differ.

For details, see [Fuzzy Hashing & Similarity Search](#3.3).

Sources: [bazaar/core/utils.py:174-185](), [bazaar/core/tasks.py:14-16]()

---

## 4. External Threat Intelligence
Pithus augments its internal analysis with data from third-party services. These integrations are managed via API keys and specific task functions:
*   **VirusTotal**: Fetches scan results and reputation via `vt_analysis`.
*   **MalwareBazaar**: Shares malicious samples and retrieves community tags.
*   **Google Play**: Scrapes store metadata if the package is public.

For details, see [External Threat Intelligence Integrations](#3.4).

Sources: [bazaar/core/tasks.py:17-18](), [bazaar/core/utils.py:133-169]()

---

## 5. YARA Hunting & Retrohunt
Pithus supports YARA rules for custom detection logic.
*   **Analysis**: Every new upload is scanned against all enabled YARA rules.
*   **Retrohunt**: Allows users to run a new YARA rule against the entire historical database of stored APKs.
*   **Storage**: Matches are stored in dedicated indices (public vs. private) to maintain user privacy.

For details, see [YARA Hunting & Retrohunt](#3.5).

Sources: [bazaar/core/tasks.py:122-201](), [bazaar/core/models.py:1-40]()

---

## Data Interaction Map
This diagram shows how code entities interact with the underlying data storage during the analysis lifecycle.

**Code Entity to Data Store Mapping**
```mermaid
graph LR
    subgraph "Python Logic"
        AS["ApplicationSignature (fingerprinting.py)"]
        TS["tasks.py"]
        UT["utils.py"]
    end

    subgraph "Elasticsearch Indices"
        APK_IDX["settings.ELASTICSEARCH_APK_INDEX"]
        TASK_IDX["settings.ELASTICSEARCH_TASKS_INDEX"]
        FUZZY_IDX["ssdeep / dexofuzzy indices"]
    end

    AS -->|Returns Dict| TS
    TS -->|es.index/update| APK_IDX
    TS -->|_prepare()| TASK_IDX
    UT -->|insert_fuzzy_hash()| FUZZY_IDX
```
Sources: [bazaar/core/tasks.py:48-64](), [bazaar/core/utils.py:174-183](), [bazaar/core/fingerprinting.py:204-215]()

---

