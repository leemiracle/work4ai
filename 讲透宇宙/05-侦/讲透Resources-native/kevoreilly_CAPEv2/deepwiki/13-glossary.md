<!-- source: DeepWiki mcp.deepwiki.com · repo kevoreilly/CAPEv2 · page 13 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/bin/PPLinject.exe](analyzer/windows/bin/PPLinject.exe)
- [analyzer/windows/bin/PPLinject64.exe](analyzer/windows/bin/PPLinject64.exe)
- [analyzer/windows/bin/loader.exe](analyzer/windows/bin/loader.exe)
- [analyzer/windows/bin/loader_x64.exe](analyzer/windows/bin/loader_x64.exe)
- [analyzer/windows/data/yara/Guloader.yar](analyzer/windows/data/yara/Guloader.yar)
- [analyzer/windows/data/yara/Pikabot.yar](analyzer/windows/data/yara/Pikabot.yar)
- [analyzer/windows/dll/capemon.dll](analyzer/windows/dll/capemon.dll)
- [analyzer/windows/dll/capemon_x64.dll](analyzer/windows/dll/capemon_x64.dll)
- [changelog.md](changelog.md)
- [data/yara/CAPE/DoppelPaymer.yar](data/yara/CAPE/DoppelPaymer.yar)
- [data/yara/CAPE/Guloader.yar](data/yara/CAPE/Guloader.yar)
- [data/yara/CAPE/Pafish.yar](data/yara/CAPE/Pafish.yar)
- [data/yara/CAPE/PikaBot.yar](data/yara/CAPE/PikaBot.yar)
- [lib/cuckoo/common/abstracts.py](lib/cuckoo/common/abstracts.py)
- [lib/cuckoo/common/cape_utils.py](lib/cuckoo/common/cape_utils.py)
- [lib/cuckoo/common/integrations/file_extra_info.py](lib/cuckoo/common/integrations/file_extra_info.py)
- [lib/cuckoo/common/load_extra_modules.py](lib/cuckoo/common/load_extra_modules.py)
- [lib/cuckoo/core/database.py](lib/cuckoo/core/database.py)
- [lib/cuckoo/core/guest.py](lib/cuckoo/core/guest.py)
- [lib/cuckoo/core/log.py](lib/cuckoo/core/log.py)
- [lib/cuckoo/core/machinery_manager.py](lib/cuckoo/core/machinery_manager.py)
- [lib/cuckoo/core/resultserver.py](lib/cuckoo/core/resultserver.py)
- [lib/cuckoo/core/scheduler.py](lib/cuckoo/core/scheduler.py)
- [lib/downloaders/__init__.py](lib/downloaders/__init__.py)
- [modules/processing/CAPE.py](modules/processing/CAPE.py)
- [tests/test_log.py](tests/test_log.py)
- [tests/test_resultserver_dedup.py](tests/test_resultserver_dedup.py)
- [web/templates/analysis/generic/_file_info.html](web/templates/analysis/generic/_file_info.html)

</details>



This wiki page provides definitions of codebase-specific terms, domain concepts, jargon, abbreviations, and architectural components utilized throughout the CAPEv2 codebase. It serves as a centralized reference for developers and analysts interacting with core internals, plugin systems, and database layers.

## Core Concepts & System Jargon

### Analysis Package
A Python module executed within the Guest VM that defines how a specific file type should be handled (e.g., how to launch an `.exe`, how to open a `.doc` in Word, or how to inject into a specific process).
*   **Implementation:** Inherits from the `Package` base class.
*   **Code Pointer:** [lib/cuckoo/common/abstracts.py:1-50]()

Sources: [lib/cuckoo/common/abstracts.py:1-50]()

### Auxiliary Module
Plugins that run on the Host or Guest in parallel with the analysis but are not part of the core analysis engine. Examples include network sniffers (`tcpdump`), human interaction simulators, or specific guest services.
*   **Implementation:** Defined by the `Auxiliary` base class.
*   **Code Pointer:** [lib/cuckoo/common/abstracts.py:84-107]()

Sources: [lib/cuckoo/common/abstracts.py:84-107]()

### Behavioral Monitoring (capemon)
The core Windows monitoring system. It consists of `capemon.dll` (32-bit) and `capemon_x64.dll` (64-bit), which are injected into malware processes to hook APIs and log system calls. 
*   **Artifacts:** `analyzer/windows/dll/capemon.dll` and `analyzer/windows/dll/capemon_x64.dll`.
*   **Code Pointer:** [analyzer/windows/dll/capemon.dll:1-16](), [analyzer/windows/dll/capemon_x64.dll:1-15]()

Sources: [changelog.md:108-110](), [analyzer/windows/dll/capemon.dll:1-16](), [analyzer/windows/dll/capemon_x64.dll:1-15]()

### CAPE Processing Module
A specific processing module that handles "CAPE-specific" artifacts, such as decrypted payloads, extracted configurations, and YARA-based family identification. It maps injection types (e.g., code `3` for Injected PE) to human-readable labels.
*   **Class:** `CAPE` in `modules/processing/CAPE.py`.
*   **Code Pointer:** [modules/processing/CAPE.py:86-128]()

Sources: [modules/processing/CAPE.py:86-128]()

### Demux (Demultiplexing)
The process of taking a submitted file (which might be an archive like `.zip` or `.7z`) and recursively extracting its contents to identify individual samples for analysis.
*   **Implementation:** Uses `sflock` integration via file information utilities.
*   **Code Pointer:** [lib/cuckoo/common/integrations/file_extra_info.py:50-54]()

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:50-54]()

### Machinery
The abstraction layer used to interact with various virtualization backends. Backends include KVM, VirtualBox, Hyper-V, and cloud providers like Azure (`az.py`), AWS, or GCP.
*   **Base Class:** `Machinery` in `lib/cuckoo/common/abstracts.py`.
*   **Code Pointer:** [lib/cuckoo/common/abstracts.py:109-150]()

Sources: [lib/cuckoo/common/abstracts.py:109-150]()

### Static File Info
A recursive system that extracts metadata, strings, and capabilities (via CAPA/FLOSS) from files before or after dynamic analysis. It handles various formats including PE, Office, PDF, and .NET.
*   **Function:** `static_file_info` in `lib/cuckoo/common/integrations/file_extra_info.py`.
*   **Code Pointer:** [lib/cuckoo/common/integrations/file_extra_info.py:153-193]()

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:153-193]()

---

## Technical Mapping: Natural Language to Code Entities

The following diagrams map high-level system concepts to their specific implementations and file locations within the CAPEv2 repository.

### Diagram 1: Task Lifecycle and Orchestration
This diagram bridges the conceptual "Task" to the code entities responsible for its execution.

```mermaid
graph TD
    subgraph Submission_Layer["Submission_Layer"]
        User["User/API"] -->|"POST /apiv2/tasks/create/file/"| WebSubmission["web/apiv2/views.py"]
        WebSubmission -->|"db.add_url/add_file()"| Database["lib/cuckoo/core/database.py:_Database"]
    end

    subgraph Orchestration_Layer["Orchestration_Layer"]
        Scheduler["lib/cuckoo/core/scheduler.py:Scheduler"] -->|"select(Task).where(TASK_PENDING)"| Database
        Scheduler -->|"AnalysisManager.start()"| AnalysisMgr["lib/cuckoo/core/analysis_manager.py"]
    end

    subgraph Virtualization_Layer["Virtualization_Layer"]
        AnalysisMgr -->|"machinery.start()"| Machinery["lib/cuckoo/common/abstracts.py:Machinery"]
        Machinery -->|"Libvirt/KVM/QEMU/Hyper-V"| VM["Guest_VM_Instance"]
    end
```
Sources: [lib/cuckoo/core/database.py:83-92](), [lib/cuckoo/common/abstracts.py:109-150](), [lib/cuckoo/core/scheduler.py:62-74]()

### Diagram 2: Behavioral Data Exfiltration
This diagram maps the flow of behavioral data from the monitored malware to the final report.

```mermaid
graph LR
    subgraph Guest_Space["Guest_Space"]
        Malware["Malware_Process"] -->|"API_Call_Hook"| Capemon["capemon.dll:Hook_Handlers"]
        Capemon -->|"BSON_Message"| Agent["lib/cuckoo/core/guest.py:GuestManager"]
    end

    subgraph Host_Space["Host_Space"]
        Agent -->|"ResultServer_Protocol"| ResultServer["lib/cuckoo/core/resultserver.py:HandlerContext"]
        ResultServer -->|"Raw_Logs"| RunProcessing["modules/processing/CAPE.py:CAPE"]
        CAPE_Mod["modules/processing/CAPE.py:CAPE"] -->|"mongo_update_one"| MongoDB["dev_utils/mongodb.py"]
    end
```
Sources: [modules/processing/CAPE.py:86-128](), [lib/cuckoo/core/guest.py:75-92](), [lib/cuckoo/core/resultserver.py:153-171](), [analyzer/windows/dll/capemon.dll:1-16]()

---

## Database Terms

| Term | Implementation | Description |
| :--- | :--- | :--- |
| **Main DB** | [lib/cuckoo/core/database.py:83-92]() | SQLAlchemy-based. Stores task metadata, machine status, and sample hashes via `_Database` class supporting `psycopg3`. |
| **Result DB** | `dev_utils/mongodb.py` | MongoDB. Stores the large JSON/BSON analysis reports and extracted payloads. |
| **Dist DB** | `lib/cuckoo/common/dist_db.py` | SQLAlchemy database used in distributed mode to manage worker nodes and distributed task state. |
| **Alembic** | [lib/cuckoo/core/database.py:74-81]() | Database migration tool (`AlembicVersion`) used to manage the schema version of the Main DB. |

Sources: [lib/cuckoo/core/database.py:52-92](), [changelog.md:20-22]()

---

## Common Abbreviations

*   **OEP:** Original Entry Point. Identified during tracing/debugging to dump unpacked code. [changelog.md:108-110]()
*   **PPL:** Protected Process Light. Bypassed using `PPLinject V2` for monitoring system processes on Win10/11. [changelog.md:96-96]()
*   **AMSI:** Antimalware Scan Interface. Monitored for buffer and stream extraction. [modules/processing/CAPE.py:70-72]()
*   **NFS Fetch:** High-concurrency report retrieval for distributed clusters. [changelog.md:117-119]()
*   **MWCP:** Malware Configuration Parser. A framework for extracting static configs, integrated into the CAPE pipeline. [lib/cuckoo/common/cape_utils.py:22-31]()

Sources: [changelog.md:96-96](), [changelog.md:108-110](), [modules/processing/CAPE.py:70-72](), [lib/cuckoo/common/cape_utils.py:22-31]()

---

## Architecture Summary Table

| Component | Code Location | Responsibility |
| :--- | :--- | :--- |
| **Scheduler** | [lib/cuckoo/core/scheduler.py:51-74]() | Main loop orchestrating task execution and machine allocation. |
| **Database Manager** | [lib/cuckoo/core/database.py:83-92]() | Handles connections to the Main DB and provides the `_Database` interface. |
| **CAPE Processing** | [modules/processing/CAPE.py:86-128]() | Extracts configuration and identifies malware families from memory dumps. |
| **Machinery Manager** | [lib/cuckoo/common/abstracts.py:109-150]() | Virtualization machinery base class controlling Guest VMs. |

Sources: [lib/cuckoo/core/database.py:83-92](), [modules/processing/CAPE.py:86-128](), [lib/cuckoo/common/abstracts.py:109-150](), [lib/cuckoo/core/scheduler.py:51-74]()