<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-ai-integrations · page 5 ComfyUI Integration · fetched 2026-11-16 -->

# ComfyUI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/src/folders.rs](crates/ai-client/src/folders.rs)
- [crates/ai-client/tests/folders.rs](crates/ai-client/tests/folders.rs)
- [crates/ai-comfy-env/src/detect.rs](crates/ai-comfy-env/src/detect.rs)
- [crates/ai-comfy-env/src/extra_paths.rs](crates/ai-comfy-env/src/extra_paths.rs)
- [crates/ai-comfy-env/src/lib.rs](crates/ai-comfy-env/src/lib.rs)
- [crates/ai-comfy-env/src/model_folder_scan.rs](crates/ai-comfy-env/src/model_folder_scan.rs)
- [crates/ai-comfy-env/src/model_folder_scan_tests.rs](crates/ai-comfy-env/src/model_folder_scan_tests.rs)
- [crates/ai-comfyui/Cargo.toml](crates/ai-comfyui/Cargo.toml)
- [crates/ai-comfyui/src/lib.rs](crates/ai-comfyui/src/lib.rs)
- [crates/ai-comfyui/src/sam3_point.rs](crates/ai-comfyui/src/sam3_point.rs)
- [crates/ai-comfyui/src/sam3_session.rs](crates/ai-comfyui/src/sam3_session.rs)
- [crates/ai-comfyui/tests/sam3_point.rs](crates/ai-comfyui/tests/sam3_point.rs)
- [crates/ai-comfyui/tests/sam3_session.rs](crates/ai-comfyui/tests/sam3_session.rs)
- [crates/ai-openai/tests/support/mod.rs](crates/ai-openai/tests/support/mod.rs)

</details>



## Purpose and Scope

The ComfyUI integration tier within `craft-ai-integrations` bridges Craft applications to local ComfyUI installations, executing API-format workflow graphs, managing local segmentation models, discovering installations, scanning model folders, and downloading verified model weights. 

This capability is split across two specialized native-only crates:
- **`ai-comfyui`**: Handles runtime provider integration, API workflow execution, media input/output mapping, durability, and the SAM 3 interactive segmentation sessions (`Sam3Session`).
- **`ai-comfy-env`**: Handles ComfyUI installation discovery (`ComfyInstall`), extra model paths parsing (`parse_extra_paths`), hardware scanning, folder scans (`scan_model_folder`), resumable downloads, and file verification.

This is a parent wiki page. For deep technical specifications, consult the child pages linked throughout.

```mermaid
graph TD
    subgraph "Natural Language Space: ComfyUI Ecosystem"
      Env["Environment Discovery"] --> Install["ComfyInstall Detection"]
      Install --> Scan["Model Folder Scan"]
      WorkflowEngine["Workflow Engine"] --> Provider["ComfyProvider Execution"]
      Segmentation["SAM 3 Interactive Sessions"] --> Session["Sam3Session State"]
    end

    subgraph "Code Entity Space: ComfyUI Crates"
      CE["craft-ai-comfy-env"] --> CI["ComfyInstall (crates/ai-comfy-env/src/detect.rs:14-20)"]
      CE --> FS["scan_model_folder (crates/ai-comfy-env/src/model_folder_scan.rs:156-158)"]
      CU["craft-ai-comfyui"] --> CP["ComfyProvider (crates/ai-comfyui/src/provider.rs)"]
      CU --> SS["Sam3Session (crates/ai-comfyui/src/sam3_session.rs:52-62)"]
    end

    Install -.-> CI
    Scan -.-> FS
    WorkflowEngine -.-> CP
    Segmentation -.-> SS

    classDef default stroke:#000,fill:none;
```
Sources: `crates/ai-comfy-env/src/lib.rs:1-32`, `crates/ai-comfy-env/src/detect.rs:14-20`, `crates/ai-comfy-env/src/model_folder_scan.rs:156-158`, `crates/ai-comfyui/src/lib.rs:23-32`, `crates/ai-comfyui/src/sam3_session.rs:52-62`

---

## 5.1 ComfyUI Provider and Workflows

The `ai-comfy-ui` crate implements a local API-format graph execution provider (`ComfyProvider`) and workflow mapper (`Workflow`) [crates/ai-comfyui/src/lib.rs:1-33](). It converts generic job payloads into ComfyUI queue requests, manages image/video media inputs and outputs, and supports workflow library path/hash reconciliation.

For full implementation details, see [ComfyUI Provider and Workflows](#5.1).

Sources: `crates/ai-comfyui/Cargo.toml:1-34`, `crates/ai-comfyui/src/lib.rs:1-34`

---

## 5.2 SAM 3 Segmentation Sessions

The SAM 3 segmentation component provides low-latency image embedding preparation, point/text prompt collectors, candidates, hover states, and slot lease mechanisms (`Sam3Session`) [crates/ai-comfyui/src/sam3_session.rs:52-62](). It interacts strictly over loopback interfaces (`127.0.0.1`), enforces slot limitations via file-system locks, and provides live test suites for segmentation tasks [crates/ai-comfyui/tests/sam3_point.rs:84-121]().

For detailed architectures and session lifecycles, see [SAM 3 Segmentation Sessions](#5.2).

```mermaid
graph TD
    Client["Application Thread"] -->|"prepare(image)"| Session["Sam3Session (crates/ai-comfyui/src/sam3_session.rs:52)"]
    Session -->|"SlotLease::acquire"| LockDir["Lock Directory (craft-ai-sam3)"]
    Session -->|"POST /prompt"| ComfyServer["Local ComfyUI Loopback Server"]
    ComfyServer -->|"Mask Output"| Session
    Session -->|"Sam3Canceller"| Interrupt["Targeted /interrupt"]

    classDef default stroke:#000,fill:none;
```
Sources: `crates/ai-comfyui/src/sam3_session.rs:52-185`, `crates/ai-comfyui/tests/sam3_point.rs:40-72`

For full details, see [SAM 3 Segmentation Sessions](#5.2).

---

## 5.3 Environment Detection and Hardware Scan

The `ai-comfy-env` crate discovers existing ComfyUI installations by parsing desktop config files (`config.json`), handling extra model paths (`parse_extra_paths`), and scanning model directories (`scan_model_folder`) [crates/ai-comfy-env/src/detect.rs:24-38,106-165, crates/ai-comfy-env/src/model_folder_scan.rs:156-158](). It operates entirely read-only, ensuring local files are never modified during discovery.

```mermaid
graph TD
    Config["config.json / extra_models_config.yaml"] -->|"parse"| Discover["ComfyInstall::discover_in (crates/ai-comfy-env/src/detect.rs:29)"]
    Discover -->|"Build Model Dirs"| BaseInstall["ComfyInstall (crates/ai-comfy-env/src/detect.rs:14)"]
    BaseInstall -->|"scan_model_folder"| FolderScan["FolderScan (crates/ai-comfy-env/src/model_folder_scan.rs:57)"]
    FolderScan -->|"Basis: Recipe / FolderName / FileHeader"| Inventory["Inventory / Analysis"]

    classDef default stroke:#000,fill:none;
```
Sources: `crates/ai-comfy-env/src/detect.rs:14-38`, `crates/ai-comfy-env/src/model_folder_scan.rs:37-65`, `crates/ai-client/src/folders.rs:31-86`

For detailed heuristic rules and scanner limits, see [Environment Detection and Hardware Scan](#5.3).

---

## 5.4 Model Downloads and Verification

To acquire missing weights safely, `ai-comfy-env` provides resumable downloads (`Downloader`) supporting `.part` temporary files, token scoping restricted to non-storage hosts, strict redirect/proxy policies, and cryptographic hash checks (`verify_file`) [crates/ai-comfy-env/src/lib.rs:5-6,24-31]().

For download configuration options and verification flows, see [Model Downloads and Verification](#5.4).

Sources: `crates/ai-comfy-env/src/lib.rs:1-32`

---

## 5.5 Model Sources and Node Packs

The `source/` module manages model resolution APIs, third-party registries, licenses, install flows, node pack operational status, and robust archive-safety defenses against path traversal vulnerabilities [crates/ai-comfy-env/src/lib.rs:19]().

For registry specifications and security boundaries, see [Model Sources and Node Packs](#5.5).

Sources: `crates/ai-comfy-env/src/lib.rs:1-32`

---

