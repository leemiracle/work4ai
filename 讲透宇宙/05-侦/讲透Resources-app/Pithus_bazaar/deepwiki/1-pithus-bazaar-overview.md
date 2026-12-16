<!-- source: DeepWiki mcp.deepwiki.com · repo Pithus/bazaar · page 1 Pithus / Bazaar Overview · fetched 2026-11-16 -->

# Pithus / Bazaar Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.idea/bazaar.iml](.idea/bazaar.iml)
- [CODE_OF_CONDUCT](CODE_OF_CONDUCT)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



Pithus is a free and open-source platform designed for the comprehensive analysis of Android applications. It serves a diverse community of activists, journalists, NGOs, and security researchers by providing automated static analysis and threat intelligence integration for APK files [README.md:6-7]().

The project is built on the **Django** framework using the **Cookiecutter Django** scaffold [README.md:3-5]() and leverages **Elasticsearch** as its primary data store for analysis reports [README.md:17-17]().

## Key Capabilities

Pithus orchestrates a variety of industry-standard security tools to provide deep insights into Android malware and application behavior:

*   **Static Analysis:** Detection of packers and obfuscators via **APKiD**, tracker identification through **Exodus-core**, and behavioral analysis using **Quark-Engine** [README.md:9-16]().
*   **Similarity Searching:** Implementation of fuzzy hashing algorithms, including **ssdeep** and **Dexofuzzy**, to identify related malware samples [README.md:10-11]().
*   **Threat Intelligence:** Integration with external services such as **VirusTotal**, **MobSF**, and **MalwareBazaar** [README.md:14-17]().
*   **YARA Hunting:** Support for custom YARA rules to perform targeted hunting across the entire repository of analyzed APKs.

## High-Level System Architecture

The system follows a distributed architecture where a Django web application handles user interactions and API requests, while a background task cluster (Django-Q) manages the heavy lifting of APK analysis.

### System Components & Code Mapping

The following diagram bridges the natural language concepts of the system with their corresponding entities in the codebase.

**Diagram: System Component Mapping**
```mermaid
graph TD
    subgraph "User Interfaces"
        "Web Frontend"["bazaar/front/views.py"]
        "REST API"["bazaar/core/api_views.py"]
    end

    subgraph "Core Logic"
        "Ingestion Pipeline"["bazaar/core/fingerprinting.py"]
        "Async Tasks"["bazaar/core/tasks.py"]
    end

    subgraph "Storage Layer"
        "PostgreSQL (Users/Rules)"["bazaar/users/models.py"]
        "Elasticsearch (Reports)"["settings.ELASTICSEARCH_APK_INDEX"]
        "Minio (APK Files)"["settings.DEFAULT_FILE_STORAGE"]
    end

    "Web Frontend" --> "Ingestion Pipeline"
    "REST API" --> "Ingestion Pipeline"
    "Ingestion Pipeline" --> "Async Tasks"
    "Async Tasks" --> "Elasticsearch (Reports)"
    "Async Tasks" --> "Minio (APK Files)"
```
**Sources:** [README.md:17-18](), [bazaar/core/tasks.py](), [bazaar/core/api_views.py](), [bazaar/front/views.py]()

## Subsystem Interplay

When an APK is submitted (via the web UI or API), the system performs an initial fingerprinting to deduplicate samples based on SHA-256 hashes. If the sample is new, it is stored in Minio and a series of asynchronous tasks are dispatched.

**Diagram: APK Analysis Workflow**
```mermaid
sequenceDiagram
    participant U as User/API
    participant D as Django (bazaar/core/views.py)
    participant Q as Django-Q Worker (bazaar/core/tasks.py)
    participant E as Elasticsearch

    U->>D: POST /upload (APK File)
    D->>D: generate_hash()
    D->>Q: enqueue(extract_attributes)
    D->>U: 202 Accepted (Task ID)
    
    Q->>Q: quark_analysis()
    Q->>Q: vt_analysis()
    Q->>Q: dexofuzzy_analysis()
    Q->>E: Update Index (settings.ELASTICSEARCH_APK_INDEX)
```
**Sources:** [README.md:17-17](), [bazaar/core/tasks.py]()

## Project Guide

This documentation is split into several detailed pages to cover the specific technical aspects of the Pithus platform.

### 1.1 [Getting Started & Local Development Setup](#1.1)
Covers the prerequisites and steps to get a local instance of Pithus running using `docker-compose`. It details the use of `local.yml` and the configuration of environment variables.
*   **Key Files:** `local.yml` [README.md:35-42](), `.envs/` [README.md:102]().

### 1.2 [Project Structure & Key Conventions](#1.2)
Explains the organization of the repository, including the `bazaar/` application code, `config/` settings, and the `quark-rules/` behavior definitions. It also outlines the coding standards and tools (Black, Flake8) used by the team.
*   **Key Directories:** `bazaar/`, `config/`, `compose/`, `requirements/`.

### Deep Dives
For information on specific components, refer to the following parent sections in the wiki:
*   **Core Architecture:** Django settings, Elasticsearch mappings, and routing.
*   **APK Analysis Pipeline:** Detailed breakdown of every analysis module from MobSF to YARA.
*   **Infrastructure:** Production deployment, Traefik configuration, and CI/CD pipelines.

---
**Sources:**
* [README.md:1-103]()
* [.idea/bazaar.iml:1-41]()

---

