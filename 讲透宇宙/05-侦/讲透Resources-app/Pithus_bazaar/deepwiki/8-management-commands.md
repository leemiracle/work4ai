<!-- source: DeepWiki mcp.deepwiki.com · repo Pithus/bazaar · page 8 Management Commands · fetched 2026-11-16 -->

# Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/management/commands/clean_store.py](bazaar/core/management/commands/clean_store.py)
- [bazaar/core/management/commands/list_reports.py](bazaar/core/management/commands/list_reports.py)
- [bazaar/core/management/commands/update_reports.py](bazaar/core/management/commands/update_reports.py)
- [bazaar/core/management/commands/upload_to_mb.py](bazaar/core/management/commands/upload_to_mb.py)

</details>



This page provides an overview of the custom Django management commands available in the Pithus codebase, located in [bazaar/core/management/commands/]() directory. These commands are essential for maintaining the system, re-running analysis tasks, and interacting with external services like MalwareBazaar. They extend Django's built-in `manage.py` utility, allowing for command-line execution of specific Pithus functionalities.

The commands covered here include:
*   `clean_store.py`: For synchronizing the Minio file store with the Elasticsearch index and removing orphaned APKs.
*   `list_reports.py`: To enumerate and inspect existing analysis reports stored in Elasticsearch.
*   `update_reports.py`: Designed for selectively re-running specific analysis tasks on one or more APKs.
*   `upload_to_mb.py`: Facilitates the bulk upload of malicious APKs to the MalwareBazaar platform.

For detailed instructions and technical specifics on each command, please refer to their respective child pages.

## Store Maintenance Commands

Pithus utilizes Minio for storing APK files and Elasticsearch for indexing their analysis reports. Over time, discrepancies can arise between these two storage systems, such as APKs existing in Minio but not in Elasticsearch, or vice-versa. The `clean_store.py` command addresses this by identifying and removing "orphaned" APKs from the Minio store that do not have a corresponding entry in Elasticsearch. This helps maintain data consistency and frees up storage space.

The `list_reports.py` command provides a way to inspect the current state of analysis reports within Elasticsearch. It allows users to quickly see which APKs have been analyzed, their analysis dates, and the status of various analysis tasks (e.g., MobSF, VirusTotal, Quark). This is particularly useful for auditing and understanding the coverage of analyses.

For details on how to use these commands, including their arguments and expected output, see [Store Maintenance Commands](#8.1).

Sources:
*   [bazaar/core/management/commands/clean_store.py:1-26]()
*   [bazaar/core/management/commands/list_reports.py:1-37]()

## Analysis Re-run & MalwareBazaar Upload Commands

The `update_reports.py` command is a powerful tool for re-processing APKs. It allows administrators to re-run specific analysis tasks (e.g., MobSF, VirusTotal, Quark-Engine, Frosting) on existing samples. This is useful when new analysis modules are added, existing ones are updated, or when a previous analysis failed. The command supports both single-sample and bulk re-processing modes, identified by SHA256 hash or a wildcard. Each analysis task is triggered by a specific letter flag, providing fine-grained control over which parts of the analysis pipeline are executed.

The `upload_to_mb.py` command automates the process of submitting malicious APKs to MalwareBazaar. This command is designed for bulk operations, allowing users to upload multiple samples to the platform, contributing to the broader threat intelligence community.

For detailed usage, including the specific task flags for `update_reports.py` and the bulk upload mechanism for `upload_to_mb.py`, refer to [Analysis Re-run & MalwareBazaar Upload Commands](#8.2).

Sources:
*   [bazaar/core/management/commands/update_reports.py:1-78]()
*   [bazaar/core/management/commands/upload_to_mb.py:1-29]()

### Management Command Overview

The following diagram illustrates the high-level interaction of the management commands with the core Pithus components.

```mermaid
graph TD
    subgraph "Pithus Management Commands"
        A[clean_store.py] --> B{Minio Storage};
        A --> C{Elasticsearch};
        B -- "List files" --> A;
        C -- "Check existence" --> A;
        A -- "Delete orphaned files" --> B;

        D[list_reports.py] --> C;
        C -- "Search reports" --> D;

        E[update_reports.py] --> F{Analysis Tasks};
        E -- "Trigger tasks (m, v, q, etc.)" --> F;
        F -- "Update ES reports" --> C;
        E -- "Scan ES for hashes (*)" --> C;

        G[upload_to_mb.py] --> H{MalwareBazaar API};
        G -- "Upload sample" --> H;
        G -- "List files (bulk)" --> B;
    end

    subgraph "Pithus Core Components"
        C(Elasticsearch "APK_INDEX, TASKS_INDEX")
        B(Minio "default_storage")
        F(bazaar.core.tasks "mobsf_analysis, vt_analysis, quark_analysis, etc.")
    end

    subgraph "External Services"
        H(MalwareBazaar)
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
*   [bazaar/core/management/commands/clean_store.py:21-25]()
*   [bazaar/core/management/commands/list_reports.py:22-23]()
*   [bazaar/core/management/commands/update_reports.py:20-39]()
*   [bazaar/core/management/commands/update_reports.py:43-74]()
*   [bazaar/core/management/commands/upload_to_mb.py:23-28]()
*   [bazaar/core/tasks.py]()
*   [bazaar/core/utils.py]()

### `update_reports.py` Task Mapping

The `update_reports.py` command uses single-character flags to specify which analysis tasks to re-run. The following table maps these flags to their corresponding functions in [bazaar/core/tasks.py]().

| Flag | Analysis Task             | Function in `bazaar/core/tasks.py` |
| :--- | :------------------------ | :--------------------------------- |
| `m`  | MobSF Analysis            | `mobsf_analysis`                   |
| `b`  | MalwareBazaar Analysis    | `malware_bazaar_analysis`          |
| `f`  | Frosting Analysis         | `frosting_analysis`                |
| `v`  | VirusTotal Analysis       | `vt_analysis`                      |
| `a`  | APKiD Analysis            | `apkid_analysis`                   |
| `s`  | SSDeep Analysis           | `ssdeep_analysis`                  |
| `c`  | Extract Classes           | `extract_classes`                  |
| `q`  | Quark-Engine Analysis     | `quark_analysis`                   |
| `g`  | AndroCFG Analysis         | `andro_cfg`                        |
| `y`  | YARA Analysis             | `yara_analysis`                    |

```mermaid
graph TD
    subgraph "update_reports.py"
        Cmd["Command.handle(sha256, tasks)"] --> HandleSample["_handle_sample(sha256, tasks)"];
        HandleSample -- "if 'm' in tasks" --> MobSF["async_task(mobsf_analysis, sha256)"];
        HandleSample -- "if 'b' in tasks" --> MB["malware_bazaar_analysis(sha256)"];
        HandleSample -- "if 'f' in tasks" --> Frosting["frosting_analysis(sha256)"];
        HandleSample -- "if 'v' in tasks" --> VT["vt_analysis(sha256)"];
        HandleSample -- "if 'a' in tasks" --> APKiD["async_task(apkid_analysis, sha256)"];
        HandleSample -- "if 's' in tasks" --> SSDeep["ssdeep_analysis(sha256)"];
        HandleSample -- "if 'c' in tasks" --> Classes["async_task(extract_classes, sha256)"];
        HandleSample -- "if 'q' in tasks" --> Quark["async_task(quark_analysis, sha256)"];
        HandleSample -- "if 'g' in tasks" --> AndroCFG["andro_cfg(sha256, force=True)"];
        HandleSample -- "if 'y' in tasks" --> Yara["yara_analysis(sha256)"];
    end

    subgraph "bazaar.core.tasks"
        MobSF --> MobSF_Task["mobsf_analysis"];
        MB --> MB_Task["malware_bazaar_analysis"];
        Frosting --> Frosting_Task["frosting_analysis"];
        VT --> VT_Task["vt_analysis"];
        APKiD --> APKiD_Task["apkid_analysis"];
        SSDeep --> SSDeep_Task["ssdeep_analysis"];
        Classes --> Classes_Task["extract_classes"];
        Quark --> Quark_Task["quark_analysis"];
        AndroCFG --> AndroCFG_Task["andro_cfg"];
        Yara --> Yara_Task["yara_analysis"];
    end
```
Sources:
*   [bazaar/core/management/commands/update_reports.py:43-74]()
*   [bazaar/core/tasks.py]()

---

