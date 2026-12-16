<!-- source: DeepWiki mcp.deepwiki.com · repo Pithus/bazaar · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envs/.local/.django](.envs/.local/.django)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [bazaar/core/fingerprinting.py](bazaar/core/fingerprinting.py)
- [bazaar/core/init_es.py](bazaar/core/init_es.py)
- [bazaar/core/mobsf.py](bazaar/core/mobsf.py)
- [bazaar/core/models.py](bazaar/core/models.py)
- [bazaar/core/tasks.py](bazaar/core/tasks.py)
- [bazaar/es_mappings/apk_analysis.json](bazaar/es_mappings/apk_analysis.json)

</details>



This page provides definitions for codebase-specific terms, tool names, abbreviations, and domain concepts used within the Pithus/Bazaar project. It aims to equip onboarding engineers with the necessary understanding of the terminology and its relation to the underlying code.

## Terms and Concepts

### APK
An Android Package Kit (APK) is the package file format used by the Android operating system for distribution and installation of mobile apps. In Pithus, APKs are the primary input for analysis.
Sources: [README.md:6-6](), [bazaar/core/tasks.py:20-20]()

### APKiD
APKiD is a tool used to identify various packers, protectors, obfuscators, and compilers used in Android applications. Pithus integrates APKiD to perform static analysis on uploaded APKs.
Sources: [README.md:9-9](), [bazaar/core/tasks.py:23-23]()

### ApplicationSignature
The `ApplicationSignature` class [bazaar/core/fingerprinting.py:204-204]() represents the extracted metadata and cryptographic signatures of an APK. This includes details like package name, app name, version, and certificate information. It is computed from an APK using `ApplicationSignature.compute_from_apk()` [bazaar/core/tasks.py:71-71]().
Sources: [bazaar/core/fingerprinting.py:204-204](), [bazaar/core/tasks.py:71-71]()

### AndroGuard
AndroGuard is a Python library used for reverse engineering Android applications. Pithus leverages AndroGuard for various APK attribute extraction tasks, such as retrieving activities, permissions, and services.
Sources: [README.md:13-13](), [bazaar/core/tasks.py:75-95]()

### AndroCFG
AndroCFG is a tool for generating call graphs from Android applications. Pithus integrates AndroCFG to provide call graph analysis. The storage path for AndroCFG data is managed by `get_andro_cfg_storage_path()` [bazaar/front/utils.py:10-10]().
Sources: [bazaar/core/tasks.py:30-30](), [bazaar/front/utils.py:10-10]()

### Cookiecutter Django
Pithus is built using the Cookiecutter Django project template. This provides a standardized project structure and development environment setup.
Sources: [README.md:3-3](), [README.md:23-23]()

### Dexofuzzy
Dexofuzzy is a fuzzy hashing algorithm specifically designed for DEX files (Dalvik Executable, the bytecode format for Android apps). Pithus uses Dexofuzzy for similarity searching of APKs. Fuzzy hashes are inserted into Elasticsearch using `insert_fuzzy_hash()` [bazaar/core/utils.py:10-10]().
Sources: [README.md:11-11](), [bazaar/core/tasks.py:22-22](), [bazaar/core/utils.py:10-10]()

### Django-Q
Django-Q is a distributed task queue for Django. Pithus uses Django-Q to manage and execute asynchronous analysis tasks, such as `apkid_analysis` and `quark_analysis`. Tasks are dispatched using `async_task()` [bazaar/core/tasks.py:29-29]().
Sources: [bazaar/core/tasks.py:29-29]()

### Elasticsearch
Elasticsearch is the primary data store for Pithus. All analysis reports, APK metadata, and YARA matches are stored and indexed in Elasticsearch. The `Elasticsearch` client is initialized with `settings.ELASTICSEARCH_HOSTS` [bazaar/core/tasks.py:48-48](). Key indices include `ELASTICSEARCH_APK_INDEX` [bazaar/core/init_es.py:12-12](), `ELASTICSEARCH_GP_INDEX` [bazaar/core/init_es.py:13-13](), `ELASTICSEARCH_TASKS_INDEX` [bazaar/core/init_es.py:14-14](), `ELASTICSEARCH_VT_INDEX` [bazaar/core/init_es.py:21-21](), `ELASTICSEARCH_DEXOFUZZY_APK_INDEX` [bazaar/core/init_es.py:68-68](), `ELASTICSEARCH_SSDEEP_APK_INDEX` [bazaar/core/init_es.py:69-69](), and `ELASTICSEARCH_SSDEEP_MANIFEST_INDEX` [bazaar/core/init_es.py:70-70]().
Sources: [README.md:17-17](), [bazaar/core/init_es.py:8-8](), [bazaar/core/init_es.py:12-14](), [bazaar/core/init_es.py:21-21](), [bazaar/core/init_es.py:68-70](), [bazaar/core/tasks.py:48-48]()

### Exodus-core
Exodus-core is a library for detecting trackers in Android applications. Pithus integrates Exodus-core to identify tracking libraries present in APKs.
Sources: [README.md:16-16]()

### IOC (Indicator of Compromise)
Indicators of Compromise are forensic artifacts found on a network or operating system that indicate a computer intrusion. In Pithus, IOCs are extracted from APKs, including URLs, domains, and emails, using `strings_from_apk()` [bazaar/core/utils.py:13-13]() and stored in Elasticsearch.
Sources: [bazaar/core/tasks.py:112-112](), [bazaar/core/utils.py:13-13]()

### Minio
Minio is an object storage server compatible with Amazon S3 APIs. Pithus uses Minio for storing the raw APK files. The `default_storage` object interacts with Minio.
Sources: [bazaar/core/tasks.py:68-68]()

### MobSF (Mobile Security Framework)
MobSF is an automated, all-in-one mobile application (Android/iOS/Windows) pen-testing, malware analysis, and security assessment framework. Pithus integrates with MobSF to perform dynamic and static analysis. The `MobSF` class [bazaar/core/mobsf.py:10-10]() handles communication with a MobSF instance.
Sources: [README.md:14-14](), [bazaar/core/mobsf.py:10-10]()

### Quark-Engine
Quark-Engine is an Android malware analysis platform that uses a rule-based approach to detect malicious behaviors. Pithus integrates Quark-Engine and uses custom JSON rules located in the `quark-rules/` directory. The `Quark` class [bazaar/core/tasks.py:34-34]() is used for analysis.
Sources: [README.md:12-12](), [bazaar/core/tasks.py:34-34]()

### Retrohunt
Retrohunt is a feature that allows users to scan all previously uploaded APKs against a newly created or updated YARA rule. This is achieved by iterating through existing APKs and executing `execute_single_yara_rule()` [bazaar/core/tasks.py:208-208]() for each.

### ssdeep
ssdeep is a fuzzy hashing program that can compute context triggered piecewise hashes (CTPH). Pithus uses ssdeep for similarity searching of APKs. Fuzzy hashes are inserted into Elasticsearch using `insert_fuzzy_hash()` [bazaar/core/utils.py:10-10]().
Sources: [README.md:10-10](), [bazaar/core/tasks.py:21-21](), [bazaar/core/utils.py:10-10]()

### UAID (Universal Application ID)
The Universal Application ID is a unique identifier computed for each APK based on its package name and signing certificates. It is calculated by `compute_uaid()` [bazaar/core/fingerprinting.py:115-115]().
Sources: [bazaar/core/fingerprinting.py:115-115]()

### VirusTotal
VirusTotal is a free online service that analyzes files and URLs for viruses, worms, trojans, and other kinds of malicious content. Pithus integrates with VirusTotal to enrich APK analysis reports. The `vt` client [bazaar/core/tasks.py:22-22]() is used for this integration.
Sources: [bazaar/core/tasks.py:22-22]()

### YARA
YARA is a tool aimed at helping malware researchers to identify and classify malware samples. Pithus allows users to create, manage, and execute YARA rules against uploaded APKs. The `Yara` Django model [bazaar/core/models.py:20-20]() stores the rules, and `yara.compile()` [bazaar/core/models.py:11-11]() is used to validate and compile them. Matches are stored in Elasticsearch indices, either `yara_matches_public` or `yara_matches_private_{user.id}` [bazaar/core/models.py:30-31]().
Sources: [bazaar/core/models.py:11-11](), [bazaar/core/models.py:20-20](), [bazaar/core/models.py:30-31](), [bazaar/core/tasks.py:22-22]()

## System Components

### `bazaar/core/fingerprinting.py`
This file contains utilities for extracting various attributes and cryptographic fingerprints from APK files. Key classes include `Certificate` [bazaar/core/fingerprinting.py:18-18]() for certificate details and `ApplicationSignature` [bazaar/core/fingerprinting.py:204-204]() for overall APK signature. Functions like `get_sha256_of_file()` [bazaar/core/fingerprinting.py:45-45]() and `compute_uaid()` [bazaar/core/fingerprinting.py:115-115]() are defined here.
Sources: [bazaar/core/fingerprinting.py:18-18](), [bazaar/core/fingerprinting.py:45-45](), [bazaar/core/fingerprinting.py:115-115](), [bazaar/core/fingerprinting.py:204-204]()

### `bazaar/core/init_es.py`
This module is responsible for initializing the Elasticsearch indices used by Pithus. The `init_es()` [bazaar/core/init_es.py:7-7]() function creates the main APK analysis, Google Play, and task indices, while `init_fuzzy_match_es()` [bazaar/core/init_es.py:27-27]() sets up indices for fuzzy hashing.
Sources: [bazaar/core/init_es.py:7-7](), [bazaar/core/init_es.py:27-27]()

### `bazaar/core/mobsf.py`
This file defines the `MobSF` class [bazaar/core/mobsf.py:10-10]() which provides an interface to interact with a MobSF instance. It includes methods for uploading APKs (`upload()` [bazaar/core/mobsf.py:26-26]()), scanning (`scan()` [bazaar/core/mobsf.py:44-44]()), retrieving reports (`report_json()` [bazaar/core/mobsf.py:65-65]()), and deleting scans (`delete_scan()` [bazaar/core/mobsf.py:74-74]()).
Sources: [bazaar/core/mobsf.py:10-10](), [bazaar/core/mobsf.py:26-26](), [bazaar/core/mobsf.py:44-44](), [bazaar/core/mobsf.py:65-65](), [bazaar/core/mobsf.py:74-74]()

### `bazaar/core/models.py`
This file defines the Django models for the core application. The most notable is the `Yara` model [bazaar/core/models.py:20-20]() which stores YARA rules. It includes methods for validating YARA rule content (`check_yara_rule()` [bazaar/core/models.py:10-10]()) and determining Elasticsearch index names for YARA matches (`get_es_index_names()` [bazaar/core/models.py:28-28]()).
Sources: [bazaar/core/models.py:10-10](), [bazaar/core/models.py:20-20](), [bazaar/core/models.py:28-28]()

### `bazaar/core/tasks.py`
This is a critical file containing the asynchronous tasks that perform the bulk of the APK analysis. It defines functions for:
*   `_prepare()` [bazaar/core/tasks.py:51-51]: Initializes task status in Elasticsearch.
*   `extract_attributes()` [bazaar/core/tasks.py:66-66]: Extracts basic APK metadata and stores it in Elasticsearch.
*   `extract_ioc()` [bazaar/core/tasks.py:107-107]: Extracts Indicators of Compromise (IOCs) from APKs.
*   `execute_single_yara_rule()` [bazaar/core/tasks.py:122-122]: Executes a single YARA rule against an APK.
*   `yara_analysis()` [bazaar/core/tasks.py:204-204]: Orchestrates YARA analysis, potentially running multiple rules.
Sources: [bazaar/core/tasks.py:51-51](), [bazaar/core/tasks.py:66-66](), [bazaar/core/tasks.py:107-107](), [bazaar/core/tasks.py:122-122](), [bazaar/core/tasks.py:204-204]()

### `bazaar/es_mappings/apk_analysis.json`
This JSON file defines the Elasticsearch mapping for the `apk_analysis` index. It specifies the data types and indexing properties for various fields related to APK analysis reports.
Sources: [bazaar/es_mappings/apk_analysis.json:1-1]()

### `local.yml`
This Docker Compose file defines the services and configurations for the local development environment. It orchestrates containers for Django, PostgreSQL, Minio, Redis, Elasticsearch, MobSF, and Traefik.
Sources: [README.md:34-34]()

### `.envs/.local/.django`
This file contains environment variables specific to the local Django development environment. It includes settings for `REDIS_URL`, `MINIO_ACCESS_KEY`, `MINIO_SECRET_KEY`, and Django superuser credentials.
Sources: [.envs/.local/.django:1-16]()

### `.github/workflows/ci.yml`
This GitHub Actions workflow defines the Continuous Integration (CI) pipeline for the project. It includes jobs for linting with `flake8` [.github/workflows/ci.yml:19-37]() and pushing Docker images (`pithus-core`, `pithus-db`, `pithus-web`) to the GitHub Package Registry [.github/workflows/ci.yml:50-144]().
Sources: [.github/workflows/ci.yml:1-144]()

## Diagrams

### Pithus Core Analysis Flow
```mermaid
graph TD
    A[APK Upload] --> B{Minio Storage};
    B --> C[SHA256 Deduplication];
    C --> D[Extract Attributes (ApplicationSignature)];
    D --> E[Initial ES Document (apk_analysis_index)];
    E --> F[Dispatch Async Tasks (Django-Q)];

    F --> F1[APKiD Analysis];
    F --> F2[ssdeep Hashing];
    F --> F3[Dexofuzzy Hashing];
    F --> F4[Quark-Engine Analysis];
    F --> F5[Exodus Tracker Detection];
    F --> F6[String/IOC Extraction];
    F --> F7[VirusTotal Integration];
    F --> F8[MobSF Integration];
    F --> F9[YARA Hunting];
    F --> F10[AndroCFG Analysis];

    F1 --> G[Update ES Document];
    F2 --> G;
    F3 --> G;
    F4 --> G;
    F5 --> G;
    F6 --> G;
    F7 --> G;
    F8 --> G;
    F9 --> G;
    F10 --> G;

    G --> H[Analysis Report in Elasticsearch];

    subgraph "Code Entities"
        D -- "bazaar/core/fingerprinting.py::ApplicationSignature.compute_from_apk()" --> D_code[ApplicationSignature Class];
        E -- "settings.ELASTICSEARCH_APK_INDEX" --> E_code[Elasticsearch Index];
        F -- "django_q.tasks::async_task()" --> F_code[Django-Q Task Dispatcher];
        F1 -- "bazaar/core/tasks.py::apkid_analysis()" --> F1_code[APKiD Task];
        F2 -- "bazaar/core/tasks.py::ssdeep_analysis()" --> F2_code[ssdeep Task];
        F3 -- "bazaar/core/tasks.py::dexofuzzy_analysis()" --> F3_code[Dexofuzzy Task];
        F4 -- "bazaar/core/tasks.py::quark_analysis()" --> F4_code[Quark-Engine Task];
        F6 -- "bazaar/core/tasks.py::extract_ioc()" --> F6_code[IOC Extraction Task];
        F7 -- "bazaar/core/tasks.py::vt_analysis()" --> F7_code[VirusTotal Task];
        F8 -- "bazaar/core/tasks.py::mobsf_analysis()" --> F8_code[MobSF Task];
        F9 -- "bazaar/core/tasks.py::yara_analysis()" --> F9_code[YARA Analysis Task];
        F10 -- "bazaar/core/tasks.py::androcfg_analysis()" --> F10_code[AndroCFG Task];
    end
```
Sources: [bazaar/core/fingerprinting.py:204-204](), [bazaar/core/tasks.py:29-29](), [bazaar/core/tasks.py:66-66](), [bazaar/core/tasks.py:107-107](), [bazaar/core/tasks.py:204-204](), [bazaar/core/init_es.py:12-12]()

### YARA Rule Management and Hunting
```mermaid
graph TD
    A[User Creates/Edits YARA Rule] --> B{Yara Model (Django DB)};
    B -- "bazaar/core/models.py::check_yara_rule()" --> C{Rule Validation};
    C -- "yara.compile()" --> D{Compiled YARA Rule};
    D --> E[Save Rule to DB];

    E --> F[YARA Hunting Triggered];
    F -- "bazaar/core/tasks.py::yara_analysis()" --> G{Iterate APKs};
    G --> H[Retrieve APK from Minio];
    H --> I[Execute Single Rule];
    I -- "bazaar/core/tasks.py::execute_single_yara_rule()" --> J{Match Found?};
    J -- Yes --> K[Store Match in ES Index];
    J -- No --> L[No Match];

    subgraph "Code Entities"
        B -- "bazaar/core/models.py::Yara" --> B_code[Yara Model];
        C -- "bazaar/core/models.py::check_yara_rule()" --> C_code[Rule Validator];
        D -- "yara.compile()" --> D_code[YARA Compiler];
        K -- "bazaar/core/models.py::Yara.get_es_index_name()" --> K_code[ES Index Name Resolver];
        K -- "settings.ELASTICSEARCH_HOSTS" --> K_es[Elasticsearch Client];
    end
```
Sources: [bazaar/core/models.py:10-10](), [bazaar/core/models.py:20-20](), [bazaar/core/models.py:28-28](), [bazaar/core/tasks.py:122-122](), [bazaar/core/tasks.py:204-204]()

### Elasticsearch Index Initialization
```mermaid
graph TD
    A[Application Startup] --> B{Call init_es()};
    B -- "bazaar/core/init_es.py::init_es()" --> C[Load apk_analysis.json mapping];
    C --> D[Create ELASTICSEARCH_APK_INDEX];
    B --> E[Create ELASTICSEARCH_GP_INDEX];
    B --> F[Create ELASTICSEARCH_TASKS_INDEX];
    B --> G[Load vt_mapping.json mapping];
    G --> H[Create ELASTICSEARCH_VT_INDEX];

    A --> I{Call init_fuzzy_match_es()};
    I -- "bazaar/core/init_es.py::init_fuzzy_match_es()" --> J[Define Fuzzy Hash Index Settings];
    J --> K[Create ELASTICSEARCH_DEXOFUZZY_APK_INDEX];
    J --> L[Create ELASTICSEARCH_SSDEEP_APK_INDEX];
    J --> M[Create ELASTICSEARCH_SSDEEP_MANIFEST_INDEX];

    subgraph "Code Entities"
        C -- "bazaar/es_mappings/apk_analysis.json" --> C_file[APK Analysis Mapping File];
        G -- "bazaar/es_mappings/vt_mapping.json" --> G_file[VirusTotal Mapping File];
        D -- "settings.ELASTICSEARCH_APK_INDEX" --> D_idx[APK Index];
        E -- "settings.ELASTICSEARCH_GP_INDEX" --> E_idx[Google Play Index];
        F -- "settings.ELASTICSEARCH_TASKS_INDEX" --> F_idx[Tasks Index];
        H -- "settings.ELASTICSEARCH_VT_INDEX" --> H_idx[VirusTotal Index];
        K -- "settings.ELASTICSEARCH_DEXOFUZZY_APK_INDEX" --> K_idx[Dexofuzzy Index];
        L -- "settings.ELASTICSEARCH_SSDEEP_APK_INDEX" --> L_idx[ssdeep APK Index];
        M -- "settings.ELASTICSEARCH_SSDEEP_MANIFEST_INDEX" --> M_idx[ssdeep Manifest Index];
    end
```
Sources: [bazaar/core/init_es.py:7-7](), [bazaar/core/init_es.py:10-14](), [bazaar/core/init_es.py:18-21](), [bazaar/core/init_es.py:27-27](), [bazaar/core/init_es.py:68-70](), [bazaar/es_mappings/apk_analysis.json:1-1]()

### MobSF Integration
```mermaid
graph TD
    A[Analysis Task Triggered] --> B{Call mobsf_analysis()};
    B -- "bazaar/core/tasks.py::mobsf_analysis()" --> C[Instantiate MobSF Client];
    C -- "bazaar/core/mobsf.py::MobSF()" --> D[MobSF Object];
    D -- "bazaar/core/mobsf.py::upload()" --> E[Upload APK to MobSF];
    E --> F{MobSF Server};
    F --> G[MobSF Upload Response];
    G --> H[Initiate Scan];
    H -- "bazaar/core/mobsf.py::scan()" --> F;
    F --> I[MobSF Scan Response];
    I --> J[Retrieve Report];
    J -- "bazaar/core/mobsf.py::report_json()" --> F;
    F --> K[MobSF JSON Report];
    K --> L[Update ES Document];

    subgraph "Code Entities"
        C -- "settings.MOBSF_API_KEY" --> C_key[API Key];
        C -- "settings.MOBSF_SERVER" --> C_server[MobSF Server URL];
        D -- "bazaar/core/mobsf.py::MobSF" --> D_class[MobSF Class];
        E -- "bazaar/core/mobsf.py::upload()" --> E_func[Upload Function];
        H -- "bazaar/core/mobsf.py::scan()" --> H_func[Scan Function];
        J -- "bazaar/core/mobsf.py::report_json()" --> J_func[Report Function];
    end
```
Sources: [bazaar/core/mobsf.py:10-10](), [bazaar/core/mobsf.py:26-26](), [bazaar/core/mobsf.py:44-44](), [bazaar/core/mobsf.py:65-65]()