<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/OmniParser · page 4 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [omnitool/readme.md](omnitool/readme.md)

</details>



This document provides comprehensive instructions for installing and configuring both OmniParser and OmniTool. OmniParser is a pure vision-based GUI parsing system that processes screenshots to identify UI elements, while OmniTool extends OmniParser by integrating it with a Windows VM for automated computer control. For information about using these systems after installation, see [Usage Guides](#5).

## Purpose and Scope

This page serves as a high-level guide for setting up the OmniParser and OmniTool systems. It outlines the necessary steps and provides an overview of the components involved. Detailed instructions for each major setup phase are delegated to dedicated child pages.

## System Requirements

Before proceeding with installation, ensure your system meets the following requirements:

| Component | Requirements |
|-----------|--------------|
| OmniParser | • Python 3.12<br>• CUDA-compatible GPU (recommended)<br>• 8GB+ RAM<br>• 2GB+ disk space for model weights |
| OmniTool | • Docker Desktop<br>• 30GB+ free disk space (5GB for ISO, 400MB for Docker container, 20GB for VM storage)<br>• KVM support (Linux) or Hyper-V (Windows) |

Sources: [README.md:27-41](), [omnitool/readme.md:41-46]()

## Installation Architecture

The installation involves setting up multiple components that work together:

```mermaid
flowchart TD
    subgraph "Installation Components"
        Clone["Clone Repository"]
        Conda["Create conda Environment 'omni'"]
        Dependencies["Install Dependencies"]
        Weights["Download Model Weights"]
        
        subgraph "OmniTool Components"
            OPS["OmniParser Server\n(omniparserserver.py)"]
            OB["OmniBox Windows VM\n(manage_vm.sh)"]
            GR["Gradio UI\n(app.py)"]
        end
    end
    
    Clone --> Conda
    Conda --> Dependencies
    Dependencies --> Weights
    Weights --> OPS
    Weights --> OB
    OPS --> GR
    OB --> GR
    
    classDef component stroke:#333,stroke-width:1px;
    class OPS,OB,GR component;
```

Sources: [README.md:27-41](), [omnitool/readme.md:13-33]()

## Prerequisites and Requirements

Before beginning the installation, it's crucial to ensure your system meets all the necessary prerequisites. This includes specific Python versions, system-level dependencies like Docker, and sufficient hardware resources. For a detailed list of all software and hardware requirements, including Python dependencies and prerequisite software, refer to [Prerequisites and Requirements](#4.1).

## Installing OmniParser

The OmniParser system forms the core vision-based GUI parsing capability. Its installation involves setting up the Python environment, installing required libraries, and downloading the pre-trained model weights. This section provides a high-level overview; for step-by-step instructions on environment setup, dependency installation, and model weight download, see [Installing OmniParser](#4.2).

### OmniParser Core Setup Flow

```mermaid
graph TD
    A[Start] --> B{Clone OmniParser Repository};
    B --> C{Create Conda Environment "omni"};
    C --> D{Activate Conda Environment};
    D --> E{Install Python Dependencies\n(requirements.txt)};
    E --> F{Download OmniParser Model Weights\n(icon_detect_v3/model.pt, icon_caption_florence)};
    F --> G[OmniParser Ready];

    style A fill:#f9f,stroke:#333,stroke-width:2px;
    style G fill:#f9f,stroke:#333,stroke-width:2px;
```
Sources: [README.md:29-47]()

## Setting Up OmniBox VM

OmniTool leverages a Windows 11 Virtual Machine, referred to as OmniBox, to execute actions. Setting up OmniBox involves preparing the VM environment, downloading the Windows 11 ISO, and using provided scripts to create and manage the VM. This section introduces the process; for detailed instructions on creating, starting, stopping, and managing the OmniBox Windows 11 VM using `manage_vm.sh` or `manage_vm.ps1`, including ISO placement and `tools_config.json` configuration, refer to [Setting Up OmniBox VM](#4.3).

### OmniBox VM Setup Flow

```mermaid
graph TD
    A[Start] --> B{Ensure Docker Desktop is Installed};
    B --> C{Download Windows 11 Enterprise ISO\n(custom.iso)};
    C --> D{Place custom.iso in\nOmniParser/omnitool/omnibox/vm/win11iso};
    D --> E{Navigate to\nOmniParser/omnitool/omnibox/scripts};
    E --> F{Run ./manage_vm.sh create};
    F --> G[OmniBox VM Ready];

    style A fill:#f9f,stroke:#333,stroke-width:2px;
    style G fill:#f9f,stroke:#333,stroke-width:2px;
```
Sources: [omnitool/readme.md:77-90]()

## Model Weight Management

OmniParser relies on several pre-trained models for its icon detection and captioning capabilities. These models are distributed via Hugging Face. Proper management of these model weights, including understanding the directory structure and handling different versions, is crucial for correct operation. This section provides a brief overview; for a comprehensive explanation of the weights directory structure, HuggingFace model distribution, and version management, see [Model Weight Management](#4.4).

### Model Weight Download Process

```mermaid
graph TD
    A[Start] --> B{Check for existing weights directory};
    B -- No --> C{Create weights directory};
    C -- Yes --> D{Download icon_detect_v3/model.pt\nfrom microsoft/OmniParser-v2.0\n(revision refs/pr/37)};
    D --> E{Download icon_caption/*\nfrom microsoft/OmniParser-v2.0};
    E --> F{Move weights/icon_caption to weights/icon_caption_florence};
    F --> G[Model Weights Ready];

    style A fill:#f9f,stroke:#333,stroke-width:2px;
    style G fill:#f9f,stroke:#333,stroke-width:2px;
```
Sources: [README.md:36-47](), [omnitool/readme.md:66-71]()

---

