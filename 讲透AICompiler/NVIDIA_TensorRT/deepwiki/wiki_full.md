# Page: TensorRT Overview

# TensorRT Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [VERSION](VERSION)
- [docker/rockylinux8.Dockerfile](docker/rockylinux8.Dockerfile)
- [docker/rockylinux9.Dockerfile](docker/rockylinux9.Dockerfile)
- [docker/ubuntu-22.04.Dockerfile](docker/ubuntu-22.04.Dockerfile)
- [docker/ubuntu-24.04-aarch64.Dockerfile](docker/ubuntu-24.04-aarch64.Dockerfile)
- [docker/ubuntu-24.04.Dockerfile](docker/ubuntu-24.04.Dockerfile)
- [docker/ubuntu-cross-aarch64.Dockerfile](docker/ubuntu-cross-aarch64.Dockerfile)
- [documents/tensorrt_roadmap_2026q1.pdf](documents/tensorrt_roadmap_2026q1.pdf)
- [include/NvInferVersion.h](include/NvInferVersion.h)
- [parsers/common/ieee_half.h](parsers/common/ieee_half.h)
- [samples/common/half.h](samples/common/half.h)
- [third_party/ieee/half.h](third_party/ieee/half.h)

</details>



## Purpose and scope

This page introduces the NVIDIA/TensorRT Open Source Software (OSS) repository, its relationship to the TensorRT General Availability (GA) release, and the main components and version changes relevant to users. It is a parent page: setup and repository-layout details are covered in [Installation and Setup](#1.1) and [Repository Layout and Quickstart Material](#1.2). [README.md:14-20]()

Sources: [README.md:14-20]()

---

## What This Repository Is

TensorRT OSS contains open-source components that complement the TensorRT GA release. The repository includes TensorRT plugins, the ONNX parser, and sample applications; it is a subset of the GA release, with some extensions and bug fixes. The TensorRT Python package is also available as a prebuilt package, so using Python does not require building the OSS components from source. [README.md:14-16](), [README.md:32-41]()

At a high level, the repository supports model import, network construction, engine building, and inference workflows. Its surrounding materials include samples, tools, and agent skills for TensorRT usage and benchmarking. For the directory map and quickstart material, see [Repository Layout and Quickstart Material](#1.2). [README.md:18-20](), [README.md:29-30]()

Sources: [README.md:14-20](), [README.md:29-41]()

---

## Repository at a Glance

The diagram connects user-facing workflow steps to the component names identified in the repository overview. [README.md:14-20]()

**Workflow and Repository Components**

```mermaid
flowchart LR
    Model["ONNX model"]
    Parser["ONNX parser"]
    Network["TensorRT network"]
    Plugins["TensorRT plugins"]
    Samples["Sample applications"]
    Tools["Developer tools"]
    Skills["Agentic Coding Skills"]

    Model --> Parser
    Parser --> Network
    Plugins --> Network
    Samples --> Network
    Tools --> Model
    Skills --> Samples
```

Sources: [README.md:14-20](), [README.md:29-30]()

---

## Relationship to the TensorRT GA Release

TensorRT OSS is not a standalone replacement for the TensorRT GA release: the repository describes its contents as a subset of that release, with extensions and bug fixes. The GA package is a build prerequisite for OSS, alongside CUDA and other system dependencies. The repository README lists TensorRT 11.4.0.106 as the GA build prerequisite. [README.md:14-16](), [README.md:45-67]()

The project’s version macros identify the current GA version as 11.4.0.106. For prerequisites, package installation, and platform details, see [Installation and Setup](#1.1); for the source tree and quickstarts, see [Repository Layout and Quickstart Material](#1.2). [include/NvInferVersion.h:26-33](), [VERSION:1-1]()

Sources: [README.md:14-16](), [README.md:45-67](), [include/NvInferVersion.h:26-33](), [VERSION:1-1]()

---

## Current Version

| Version field | Value |
|---|---:|
| TensorRT OSS / GA version | `11.4.0.106` |
| `NV_TENSORRT_MAJOR` | `11` |
| `NV_TENSORRT_MINOR` | `4` |
| `NV_TENSORRT_PATCH` | `0` |
| `NV_TENSORRT_BUILD` | `106` |

The version header defines the major, minor, patch, and build macros and marks the release type as General Availability. [include/NvInferVersion.h:26-43](), [VERSION:1-1]()

Sources: [include/NvInferVersion.h:26-43](), [VERSION:1-1]()

---

## Supported Platforms and Setup

The repository provides Docker build environments for Linux targets, including Ubuntu x86-64 and aarch64 variants, Rocky Linux 8 and 9, and an Ubuntu aarch64 cross-compilation environment. The README also identifies CUDA, CMake, and a TensorRT GA build among the source-build prerequisites. Platform coverage and setup instructions—including Jetson, DriveOS, QNX, and Windows—are detailed in [Installation and Setup](#1.1). [README.md:45-67](), [docker/ubuntu-22.04.Dockerfile:18-23](), [docker/ubuntu-24.04.Dockerfile:18-24](), [docker/ubuntu-24.04-aarch64.Dockerfile:18-24](), [docker/ubuntu-cross-aarch64.Dockerfile:18-24](), [docker/rockylinux8.Dockerfile:18-23](), [docker/rockylinux9.Dockerfile:18-23]()

Sources: [README.md:45-67](), [docker/ubuntu-22.04.Dockerfile:18-23](), [docker/ubuntu-24.04.Dockerfile:18-24](), [docker/ubuntu-24.04-aarch64.Dockerfile:18-24](), [docker/ubuntu-cross-aarch64.Dockerfile:18-24](), [docker/rockylinux8.Dockerfile:18-23](), [docker/rockylinux9.Dockerfile:18-23]()

---

## Repository Components

### Plugins, parser, samples, and `trtexec`

The repository contains TensorRT plugin sources, the ONNX parser, and sample applications. These components support common TensorRT workflows, from importing ONNX models to demonstrating platform capabilities. The changelog also records sample and plugin changes across releases, including the movement of `trtexec`-related common files into `samples/trtexecCommon`. [README.md:14-16](), [CHANGELOG.md:3-12]()

For component locations and quickstart material, see [Repository Layout and Quickstart Material](#1.2). [README.md:14-20]()

Sources: [README.md:14-20](), [CHANGELOG.md:3-12]()

### Python and developer tools

The repository offers a prebuilt TensorRT Python package, while OSS samples and tools support development and model workflows. The README points to import-workflow guidance, supported-model information, and agentic coding skills for TensorRT usage and benchmarking. [README.md:18-20](), [README.md:29-41]()

For the repository’s top-level directories, notebooks, Triton example, and skill guides, see [Repository Layout and Quickstart Material](#1.2). [README.md:29-41]()

Sources: [README.md:18-20](), [README.md:29-41]()

### Component relationship

This diagram associates the repository’s named components with the broader model-to-inference workflow. It is a high-level orientation, not a specification of build or runtime call order. [README.md:14-20]()

**From Model Workflow to TensorRT OSS Components**

```mermaid
flowchart TD
    Import["Import Workflows Guide"]
    Parser["ONNX parser"]
    PluginSources["TensorRT plugins"]
    Samples["Sample applications"]
    PythonPackage["TensorRT Python package"]
    ModelSupport["Supported Models"]
    OSS["TensorRT OSS"]

    OSS --> Parser
    OSS --> PluginSources
    OSS --> Samples
    OSS --> PythonPackage
    Import --> Parser
    ModelSupport --> Import
    Samples --> PythonPackage
```

Sources: [README.md:14-20](), [README.md:32-41]()

---

## TensorRT 11.x API Changes

TensorRT 11.x removes several legacy APIs and features. The README identifies three key migrations: weakly typed networks are replaced by strongly typed networks; implicit quantization is replaced by explicit quantization; and `IPluginV2` is replaced by `IPluginV3`. These changes may require updates when moving projects from TensorRT 10.x to 11.x. [README.md:3-10]()

The changelog documents continued migration work, including a Python sample demonstrating `IPluginV2`-to-`IPluginV3` migration in the 11.2 release. See the relevant child pages for more detail on plugins, API usage, and quantization workflows. [CHANGELOG.md:30-39]()

| Legacy feature removed | TensorRT 11.x direction |
|---|---|
| Weakly typed networks and related APIs | Strongly typed networks |
| Implicit quantization and related APIs | Explicit quantization |
| `IPluginV2` and related APIs | `IPluginV3` |

Sources: [README.md:3-10](), [CHANGELOG.md:30-39]()

---

## Child Pages

- [Installation and Setup](#1.1) — Build prerequisites, Python package installation, supported platforms, and submodule layout. [README.md:32-67]()
- [Repository Layout and Quickstart Material](#1.2) — Top-level directories, notebooks, deployment examples, and agent skill guides. [README.md:18-20](), [README.md:29-30]()

Sources: [README.md:18-20](), [README.md:29-30](), [README.md:32-67]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [docker/rockylinux8.Dockerfile](docker/rockylinux8.Dockerfile)
- [docker/rockylinux9.Dockerfile](docker/rockylinux9.Dockerfile)
- [docker/ubuntu-22.04.Dockerfile](docker/ubuntu-22.04.Dockerfile)
- [docker/ubuntu-24.04-aarch64.Dockerfile](docker/ubuntu-24.04-aarch64.Dockerfile)
- [docker/ubuntu-24.04.Dockerfile](docker/ubuntu-24.04.Dockerfile)
- [docker/ubuntu-cross-aarch64.Dockerfile](docker/ubuntu-cross-aarch64.Dockerfile)
- [include/NvInferVersion.h](include/NvInferVersion.h)
- [include/NvOnnxParser.h](include/NvOnnxParser.h)
- [python/docstrings/parsers/pyOnnxDoc.h](python/docstrings/parsers/pyOnnxDoc.h)

</details>



## Purpose and scope

This page describes the TensorRT OSS installation paths, the prerequisites documented for building from source, the TensorRT GA package relationship, the repository submodules, and the platform information confirmed by the supplied repository files. TensorRT OSS contains open-source components of TensorRT, including plugins, the ONNX parser, and sample applications; it is a subset of the TensorRT GA release with extensions and bug fixes. [README.md:14-16]()

Sources: [README.md:14-16]()

## Installation paths

### Prebuilt Python package

For Python use without building or modifying the OSS components, install the prebuilt package with pip. The README says this path lets Python users skip the Build section. [README.md:32-41]()

```bash
pip install tensorrt
```

Sources: [README.md:32-41]()

### Build from source

A source build requires the TensorRT OSS repository and its recursive submodules. The README gives the following clone and submodule initialization commands. [README.md:90-98]()

```bash
git clone -b main https://github.com/nvidia/TensorRT TensorRT
cd TensorRT
git submodule update --init --recursive
```

Sources: [README.md:90-98]()

## Prerequisites

The OSS source build uses a TensorRT GA package together with system build dependencies. The README lists TensorRT `11.4.0.106`, CUDA `13.4.0` or `12.9.0`, optional cuDNN `8.9`, GNU Make `>= 4.1`, CMake `>= 3.31`, Python `>= 3.10` and `<= 3.14.x`, and pip `>= 19.0`. It also calls out `git`, `pkg-config`, and `wget` as essential utilities. [README.md:45-67]()

| Component | Requirement | Notes |
|---|---:|---|
| TensorRT GA | `11.4.0.106` | GA package used by the OSS build. [README.md:49-52]() |
| CUDA | `13.4.0` or `12.9.0` recommended | CUDA Toolkit. [README.md:56-59]() |
| cuDNN | `8.9` | Optional. [README.md:60-61]() |
| GNU Make | `>= 4.1` | Build utility. [README.md:62]() |
| CMake | `>= 3.31` | Build-system generator. [README.md:63]() |
| Python | `>= 3.10`, `<= 3.14.x` | Required system package. [README.md:64]() |
| pip | `>= 19.0` | Python package management. [README.md:65]() |
| Essential utilities | `git`, `pkg-config`, `wget` | Listed as essential utilities. [README.md:66-67]() |

The repository version header defines TensorRT major, minor, patch, and build values as `11`, `4`, `0`, and `106`, respectively. `VERSION` contains `11.4.0.106`, matching the GA version listed in the README. [include/NvInferVersion.h:26-33]()[VERSION:1]()

Sources: [README.md:45-67](), [include/NvInferVersion.h:26-33](), [VERSION:1]()

### Optional dependencies

The README identifies several optional packages and scopes some of their uses: NCCL is needed only when multi-device support is enabled for `sampleDistCollective`; Docker and NVIDIA Container Toolkit support containerized builds; and the listed PyPI packages support demo applications or tests. [README.md:69-86]()

| Package or tool | Requirement or use |
|---|---|
| NCCL | `>= 2.19`, `< 3.0`; needed for multi-device support when building with `-DTRT_BUILD_ENABLE_MULTIDEVICE=ON` for `sampleDistCollective`. [README.md:71]() |
| Docker | `>= 19.03`, for containerized builds. [README.md:72-74]() |
| NVIDIA Container Toolkit | Listed with Docker for containerized builds. [README.md:72-74]() |
| ONNX, ONNX Runtime | Listed for demo applications and tests. [README.md:75-77]() |
| TensorFlow GPU | `>= 2.5.1`; listed for demo applications and tests. [README.md:75-79]() |
| Pillow | `>= 9.0.1`; listed for demo applications and tests. [README.md:75-80]() |
| PyCUDA | `< 2021.1`; listed for demo applications and tests. [README.md:75-81]() |
| NumPy, pytest | Listed for demo applications and tests. [README.md:75-82]() |
| Clang-format, Git-clang-format | Code-formatting tools for contributors. [README.md:83-86]() |

Sources: [README.md:69-86]()

## TensorRT GA package

The OSS source build depends on a TensorRT GA package. The README identifies the required version as `11.4.0.106` and lists Linux x86_64 archives for CUDA `13.4` and `12.9`. [README.md:49-52]()[README.md:100-107]()

For a local build, download and extract the GA package from the NVIDIA Developer Zone, then use the extracted TensorRT installation as the GA dependency. The README notes that users of the TensorRT OSS build container can skip the download step because TensorRT libraries are preinstalled under `/usr/lib/x86_64-linux-gnu`. [README.md:100-107]()

| Linux x86_64 package | CUDA version |
|---|---:|
| TensorRT `11.4.0.106` | `13.4` [README.md:104-107]() |
| TensorRT `11.4.0.106` | `12.9` [README.md:104-107]() |

**Diagram: OSS source build inputs and package relationship**

```mermaid
flowchart LR
    GA["TensorRT GA package 11.4.0.106"]
    CUDA["CUDA Toolkit 13.4.0 or 12.9.0"]
    OSS["TensorRT OSS source repository"]
    SUB["Recursive submodules"]
    BUILD["OSS build"]

    GA --> BUILD
    CUDA --> BUILD
    OSS --> BUILD
    SUB --> OSS
```

Sources: [README.md:14-16](), [README.md:45-59](), [README.md:90-107]()

## Repository setup and submodules

The repository uses three submodules, initialized by the README’s recursive submodule command: `third_party/protobuf`, `third_party/cub`, and `parsers/onnx`. Their configured upstream repositories and branches are recorded in `.gitmodules`. [README.md:90-98]()[.gitmodules:1-12]()

| Repository path | Upstream | Configured branch |
|---|---|---|
| `third_party/protobuf` | `protocolbuffers/protobuf` | `3.20.x` [.gitmodules:1-4]() |
| `third_party/cub` | `NVlabs/cub` | `1.8.0` [.gitmodules:5-8]() |
| `parsers/onnx` | `onnx/onnx-tensorrt` | `release/10.7-GA` [.gitmodules:9-12]() |

The README also states that `onnx-tensorrt`, `cub`, and `protobuf` are downloaded along with TensorRT OSS and do not need to be installed separately. [README.md:88-98]()

**Diagram: Submodule names mapped to repository paths**

```mermaid
flowchart TD
    OSS["TensorRT OSS"]
    PROTO["third_party/protobuf"]
    CUB["third_party/cub"]
    ONNX["parsers/onnx"]

    OSS --> PROTO
    OSS --> CUB
    OSS --> ONNX
```

Sources: [README.md:88-98](), [.gitmodules:1-12]()

## Supported platforms and container targets

The supplied repository files directly document Linux x86_64 TensorRT GA download archives and Docker environments for Ubuntu x86_64, Ubuntu aarch64, aarch64 cross-compilation, and Rocky Linux x86_64. They also configure an aarch64 cross-compilation image with an aarch64 GNU compiler and CUDA SBSA cross-compilation package. [README.md:100-107]()[docker/ubuntu-22.04.Dockerfile:18-23]()[docker/ubuntu-24.04.Dockerfile:18-24]()[docker/ubuntu-24.04-aarch64.Dockerfile:18-24]()[docker/ubuntu-cross-aarch64.Dockerfile:18-24]()[docker/ubuntu-cross-aarch64.Dockerfile:39-54]()[docker/rockylinux8.Dockerfile:18-23]()[docker/rockylinux9.Dockerfile:18-23]()

| Platform target evidenced in supplied files | Evidence |
|---|---|
| Linux x86_64 | GA download entries and Ubuntu/Rocky Linux Dockerfiles. [README.md:104-107]()[docker/ubuntu-24.04.Dockerfile:18-24]()[docker/rockylinux9.Dockerfile:18-23]() |
| Linux aarch64 | Ubuntu aarch64 Dockerfile and aarch64 cross-compilation Dockerfile. [docker/ubuntu-24.04-aarch64.Dockerfile:18-24]()[docker/ubuntu-cross-aarch64.Dockerfile:18-24]() |
| aarch64 cross-compilation | The cross image installs `g++-aarch64-linux-gnu` and the CUDA SBSA cross toolchain. [docker/ubuntu-cross-aarch64.Dockerfile:39-54]()[docker/ubuntu-cross-aarch64.Dockerfile:93-108]() |
| Jetson, DriveOS, QNX, Windows | These platform names are not evidenced by the supplied file contents for this page. | 

The Dockerfiles pin `TRT_VERSION` to `11.4.0.106`. Their CUDA-version mapping selects TensorRT CUDA `13.4` for CUDA versions beginning with `13.` and TensorRT CUDA `12.9` for versions beginning with `12.`; other values cause the Docker build step to fail. [docker/ubuntu-24.04.Dockerfile:112-120]()[docker/ubuntu-24.04-aarch64.Dockerfile:113-121]()[docker/ubuntu-cross-aarch64.Dockerfile:100-108]()[docker/rockylinux9.Dockerfile:87-95]()

**Diagram: Documented platform targets mapped to container definitions**

```mermaid
flowchart LR
    X86["Linux x86_64"]
    ARM["Linux aarch64"]
    CROSS["aarch64 cross-compilation"]
    U22["docker/ubuntu-22.04.Dockerfile"]
    U24["docker/ubuntu-24.04.Dockerfile"]
    ARMIMG["docker/ubuntu-24.04-aarch64.Dockerfile"]
    CROSSIMG["docker/ubuntu-cross-aarch64.Dockerfile"]
    ROCKY8["docker/rockylinux8.Dockerfile"]
    ROCKY9["docker/rockylinux9.Dockerfile"]

    X86 --> U22
    X86 --> U24
    X86 --> ROCKY8
    X86 --> ROCKY9
    ARM --> ARMIMG
    CROSS --> CROSSIMG
```

Sources: [README.md:100-107](), [docker/ubuntu-22.04.Dockerfile:18-23](), [docker/ubuntu-24.04.Dockerfile:18-24](), [docker/ubuntu-24.04-aarch64.Dockerfile:18-24](), [docker/ubuntu-cross-aarch64.Dockerfile:18-24](), [docker/rockylinux8.Dockerfile:18-23](), [docker/rockylinux9.Dockerfile:18-23]()

## Container environment details

The documented Ubuntu and Rocky Linux container definitions install CMake `3.31.11`, Python tooling, and the TensorRT GA package. The Ubuntu aarch64 and cross-compilation images configure `TRT_ROOT`, `TRT_LIBPATH`, and `TRT_OSSPATH`; the Ubuntu x86_64 and Rocky Linux images additionally add build output and TensorRT library locations to `PATH` and `LD_LIBRARY_PATH`. [docker/ubuntu-24.04.Dockerfile:70-97]()[docker/ubuntu-24.04.Dockerfile:112-128]()[docker/ubuntu-24.04-aarch64.Dockerfile:71-91]()[docker/ubuntu-24.04-aarch64.Dockerfile:113-129]()[docker/ubuntu-cross-aarch64.Dockerfile:61-81]()[docker/ubuntu-cross-aarch64.Dockerfile:100-117]()[docker/rockylinux9.Dockerfile:65-80]()[docker/rockylinux9.Dockerfile:87-103]()

**Diagram: Container dependency setup mapped to Dockerfile entities**

```mermaid
flowchart TD
    CUDA["nvidia/cuda development image"]
    CMAKE["CMake 3.31.11"]
    PYTHON["Python and pip"]
    DOWNLOAD["docker/downloadTRT.sh"]
    TRTROOT["TRT_ROOT"]
    TRTLIB["TRT_LIBPATH"]
    OSSPATH["TRT_OSSPATH"]

    CUDA --> CMAKE
    CUDA --> PYTHON
    CUDA --> DOWNLOAD
    DOWNLOAD --> TRTROOT
    TRTROOT --> TRTLIB
    TRTROOT --> OSSPATH
```

Sources: [docker/ubuntu-24.04.Dockerfile:18-24](), [docker/ubuntu-24.04.Dockerfile:70-97](), [docker/ubuntu-24.04.Dockerfile:112-128](), [docker/ubuntu-cross-aarch64.Dockerfile:76-81](), [docker/ubuntu-cross-aarch64.Dockerfile:100-117]()

## Version reference

`VERSION` records `11.4.0.106`. The macros in `include/NvInferVersion.h` expose the same GA version components through `NV_TENSORRT_MAJOR`, `NV_TENSORRT_MINOR`, `NV_TENSORRT_PATCH`, and `NV_TENSORRT_BUILD`. [VERSION:1]()[include/NvInferVersion.h:26-33]()

Sources: [VERSION:1](), [include/NvInferVersion.h:26-33]()

---

# Page: Repository Layout and Quickstart Material

# Repository Layout and Quickstart Material

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [docker/rockylinux8.Dockerfile](docker/rockylinux8.Dockerfile)
- [docker/rockylinux9.Dockerfile](docker/rockylinux9.Dockerfile)
- [docker/ubuntu-22.04.Dockerfile](docker/ubuntu-22.04.Dockerfile)
- [docker/ubuntu-24.04-aarch64.Dockerfile](docker/ubuntu-24.04-aarch64.Dockerfile)
- [docker/ubuntu-24.04.Dockerfile](docker/ubuntu-24.04.Dockerfile)
- [docker/ubuntu-cross-aarch64.Dockerfile](docker/ubuntu-cross-aarch64.Dockerfile)
- [include/NvInferVersion.h](include/NvInferVersion.h)
- [quickstart/IntroNotebooks/0. Running This Guide.ipynb](quickstart/IntroNotebooks/0. Running This Guide.ipynb)
- [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb](quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb)
- [quickstart/README.md](quickstart/README.md)
- [quickstart/deploy_to_triton/README.md](quickstart/deploy_to_triton/README.md)
- [quickstart/deploy_to_triton/config.pbtxt](quickstart/deploy_to_triton/config.pbtxt)
- [quickstart/deploy_to_triton/export_resnet_to_onnx.py](quickstart/deploy_to_triton/export_resnet_to_onnx.py)
- [quickstart/deploy_to_triton/triton_client.py](quickstart/deploy_to_triton/triton_client.py)

</details>



## Purpose and scope

This page maps the requested repository areas and summarizes the quickstart material visible in the supplied repository excerpts. TensorRT-OSS is described as a subset of the TensorRT General Availability (GA) release, containing plugin and ONNX parser sources, sample applications, extensions, and bug fixes. The README identifies TensorRT 11.x migration changes: removal of weakly typed networks, implicit quantization, and `IPluginV2` APIs in favor of strongly typed networks, explicit quantization, and `IPluginV3`. [README.md:5-16]()

The supplied excerpts do not include source contents for most of the requested directories, the Triton deployment files, or individual `.agents` guides. Accordingly, this page distinguishes directly supported details from directory names and filenames supplied only as repository-layout context.

Sources: [README.md:5-16]()

## Top-level directory map

The following table records the requested directory names and the role that can be established from the supplied material. The README identifies the repository’s plugins, ONNX parser, samples, and agentic skills, but does not provide a directory-by-directory inventory for `include/`, `plugin/`, `samples/`, `python/`, `tools/`, `shared/`, or `quickstart/`. [README.md:14-16] [README.md:29-30]()

| Directory | What can be established from the supplied material |
|---|---|
| `include/` | Requested as a top-level area; no directory contents were supplied. |
| `plugin/` | The repository contains TensorRT plugin sources; the supplied excerpt does not show the directory’s internal structure. [README.md:14-16]() |
| `samples/` | The repository contains sample applications demonstrating TensorRT usage and capabilities; the supplied excerpt does not enumerate the directory’s contents. [README.md:14-16]() |
| `python/` | Requested as a top-level area; no directory contents were supplied. |
| `tools/` | Requested as a top-level area; no directory contents were supplied. |
| `quickstart/` | The supplied file list identifies notebooks and a Triton deployment example under this path; see the sections below. |
| `shared/` | Requested as a top-level area; no directory contents were supplied. |
| `.agents/` | The README points to `.agents/skills` for TensorRT usage and benchmarking skills. [README.md:29-30]() |

Sources: [README.md:14-16] [README.md:29-30]()

## Repository and quickstart flow

At a high level, the repository provides OSS components and sample applications, while the quickstart notebooks demonstrate a model-export path into TensorRT’s Python runtime. The PyTorch notebook describes exporting a model to ONNX and then converting it to a TensorRT engine. [README.md:14-16] [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:14-28]()

**Diagram: From repository assets to a TensorRT deployment path**

```mermaid
flowchart LR
    "TensorRT-OSS" --> "Plugin-and-ONNX-parser-sources"
    "TensorRT-OSS" --> "Sample-applications"
    "PyTorch-model" --> "ONNX-export"
    "ONNX-export" --> "TensorRT-engine"
    "TensorRT-engine" --> "TensorRT-Python-runtime"
```

Sources: [README.md:14-16] [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:14-28]()

## Quickstart notebooks

The introductory guide presents a Jupyter notebook sequence for TensorFlow and PyTorch workflows using a Python runtime. Its setup notebook calls out a supported NVIDIA GPU, current GPU drivers, and supported CUDA and cuDNN installations; it also notes optional packages used by some examples, including `cuda-python`, `onnx`, `scikit-image`, and `matplotlib`. [quickstart/IntroNotebooks/0. Running This Guide.ipynb:14-31] [quickstart/IntroNotebooks/0. Running This Guide.ipynb:44-57]()

The sequence listed in that notebook is:

| Notebook | Purpose supported by the supplied excerpt |
|---|---|
| `1. Introduction.ipynb` | Listed as the first notebook in the guide; its contents were not supplied. [quickstart/IntroNotebooks/0. Running This Guide.ipynb:112-120]() |
| `2. Using PyTorch through ONNX.ipynb` | Walks through a PyTorch-to-ONNX-to-TensorRT path and highlights model format, batch size, precision, conversion path, and target runtime. [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:14-28]() |
| `3. Understanding TensorRT Runtimes.ipynb` | Listed as the third notebook; its contents were not supplied. [quickstart/IntroNotebooks/0. Running This Guide.ipynb:112-120]() |

The PyTorch notebook uses ResNet-50 as its example. It loads a pretrained model, sets evaluation mode, chooses a batch size of 32, and exports the model using a dummy input. It then demonstrates preparing an image batch and moving the model and input to the GPU for inference. [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:42-59] [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:65-94] [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:118-170]()

**Diagram: PyTorch quickstart entities and data flow**

```mermaid
flowchart LR
    "torchvision.models.resnet50" --> "resnet50.eval"
    "dummy_input" --> "torch.onnx.export"
    "resnet50" --> "torch.onnx.export"
    "torch.onnx.export" --> "resnet50_pytorch.onnx"
    "input_batch" --> "input_batch_chw"
    "input_batch_chw" --> "input_batch_gpu"
    "resnet50_gpu" --> "GPU-inference"
    "input_batch_gpu" --> "GPU-inference"
```

Sources: [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:42-59] [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:65-94] [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:118-170]()

The notebook’s documented model flow is an import path rather than a complete implementation reference: the supplied excerpt does not show the TensorRT engine-building or execution code. It says the goal is to convert and deploy the model to the TensorRT Python runtime, but the available lines show the model export and GPU input preparation stages. [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:14-28] [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:83-94]()

Sources: [quickstart/IntroNotebooks/0. Running This Guide.ipynb:14-31] [quickstart/IntroNotebooks/0. Running This Guide.ipynb:44-57] [quickstart/IntroNotebooks/0. Running This Guide.ipynb:112-120] [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:14-28] [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:42-59] [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:65-94] [quickstart/IntroNotebooks/2. Using PyTorch through ONNX.ipynb:118-170]()

## Triton deployment example

The supplied repository file list identifies a Triton deployment example containing `quickstart/deploy_to_triton/README.md`, `triton_client.py`, `export_resnet_to_onnx.py`, and `config.pbtxt`. Their contents were not included, so their exact implementation, configuration fields, request flow, and exported model behavior cannot be described from the provided evidence.

At the filename level, the example is organized around an ONNX export script, a Triton client, and a model configuration file. These names indicate the intended components, but do not establish how they interact or which Triton model backend or protocol is used.

**Diagram: Triton example file roles (filename-level only)**

```mermaid
flowchart LR
    "export_resnet_to_onnx.py" --> "ONNX-model"
    "config.pbtxt" --> "Triton-model-configuration"
    "triton_client.py" --> "Triton-inference-request"
```

Sources: `quickstart/deploy_to_triton/export_resnet_to_onnx.py` (file identified; contents not supplied); `quickstart/deploy_to_triton/config.pbtxt` (file identified; contents not supplied); `quickstart/deploy_to_triton/triton_client.py` (file identified; contents not supplied); `quickstart/deploy_to_triton/README.md` (file identified; contents not supplied).

## Agentic skill guides

The repository README describes `.agents/skills` as a collection of skills related to TensorRT usage and benchmarking and directs users to the preferred coding agent’s installation instructions. [README.md:29-30]() The requested guide topics include ONNX and Torch quickstarts, performance analysis, and strong-typing migration. Individual skill files and their contents were not supplied, so their exact procedures, referenced code entities, and tool invocations cannot be documented here.

**Diagram: Agent skill topics in the supplied request**

```mermaid
flowchart TD
    ".agents/skills" --> "ONNX-quickstart"
    ".agents/skills" --> "Torch-quickstart"
    ".agents/skills" --> "Performance-analysis"
    ".agents/skills" --> "Strong-typing-migration"
```

Sources: [README.md:29-30](); individual `.agents/skills` guide files were not supplied.

The README’s migration announcement provides repository-level context for the strong-typing guide: weakly typed networks and related APIs were removed in favor of strongly typed networks; implicit quantization and related APIs were replaced by explicit quantization; and `IPluginV2` APIs were removed in favor of `IPluginV3`. [README.md:5-10]() The excerpts do not show how an individual `.agents` guide turns those changes into migration steps.

Sources: [README.md:5-10] [README.md:29-30]()

---

# Page: Building From Source

# Building From Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VERSION](VERSION)
- [cmake/toolchains/cmake_qnx.toolchain](cmake/toolchains/cmake_qnx.toolchain)
- [cmake/toolchains/cmake_qnx_safe.toolchain](cmake/toolchains/cmake_qnx_safe.toolchain)
- [docker/rockylinux8.Dockerfile](docker/rockylinux8.Dockerfile)
- [docker/rockylinux9.Dockerfile](docker/rockylinux9.Dockerfile)
- [docker/ubuntu-22.04.Dockerfile](docker/ubuntu-22.04.Dockerfile)
- [docker/ubuntu-24.04-aarch64.Dockerfile](docker/ubuntu-24.04-aarch64.Dockerfile)
- [docker/ubuntu-24.04.Dockerfile](docker/ubuntu-24.04.Dockerfile)
- [docker/ubuntu-cross-aarch64.Dockerfile](docker/ubuntu-cross-aarch64.Dockerfile)
- [include/NvInferVersion.h](include/NvInferVersion.h)
- [samples/CMakeLists.txt](samples/CMakeLists.txt)
- [samples/common/CMakeLists.txt](samples/common/CMakeLists.txt)
- [samples/sampleCudla/CMakeLists.txt](samples/sampleCudla/CMakeLists.txt)
- [samples/trtSafeExec/trtSafeExec.cpp](samples/trtSafeExec/trtSafeExec.cpp)
- [samples/trtexec/trtexec.cpp](samples/trtexec/trtexec.cpp)

</details>



## Purpose and scope

This page outlines the source-build path for TensorRT OSS: obtain the repository and its submodules, install the required dependencies and matching TensorRT GA package, then configure and invoke the CMake build. It is a parent overview; for implementation details, see [Build System Architecture](#2.1), [Docker Build Environments](#2.2), and [Cross-Compilation and Toolchains](#2.3). [README.md:43-107]()

Sources: [README.md:43-107]()

## Build workflow at a glance

A source build combines TensorRT OSS code with the TensorRT GA libraries and CUDA toolkit. The root `CMakeLists.txt` configures the build, selects components, and discovers those dependencies. [README.md:45-67]()[CMakeLists.txt:18-21]()[CMakeLists.txt:89-113]()

**Diagram: From repository checkout to configured build**

```mermaid
flowchart LR
    clone["git clone"] --> checkout["TensorRT repository"]
    checkout --> submodules["git submodule update --init --recursive"]
    submodules --> deps["TensorRT GA + CUDA + build dependencies"]
    deps --> cmake["CMakeLists.txt"]
    cmake --> options["BUILD_PLUGINS / BUILD_PARSERS / BUILD_SAMPLES"]
    options --> outputs["Configured TensorRT OSS build"]
```

Sources: [README.md:90-107]()[CMakeLists.txt:48-54]()

## Get the source and prepare dependencies

Clone the `main` branch and initialize its submodules recursively before configuring the build. The repository’s prerequisites include a TensorRT GA build, CUDA, CMake, Python, and common build utilities; cuDNN is listed as optional. The README identifies TensorRT 11.4.0.106 and recommends CUDA 13.4.0 or 12.9.0 for this source snapshot. [README.md:45-67]()[README.md:90-107]()[VERSION:1-1]()

The TensorRT GA libraries can be supplied by an installed or extracted package. The README notes that the OSS build container includes TensorRT libraries, so users building inside that container can skip the separate package-path setup. [README.md:100-107]()

Sources: [README.md:45-67]()[README.md:90-107]()[VERSION:1-1]()

## Configure and build

CMake is the entry point for the build. The root configuration requires CMake 3.31, enables C++ and CUDA, and defines top-level options for plugins, parsers, samples, safety samples, Python bindings, and tests. [CMakeLists.txt:18-21]()[CMakeLists.txt:34-39]()[CMakeLists.txt:48-55]()

Which components are built depends on the selected options and the TensorRT package discovered by CMake. The root configuration finds CUDA and selects a TensorRT package variant based on the safety-sample and safety-inference-only settings. [CMakeLists.txt:89-97]()[CMakeLists.txt:105-113]()

**Diagram: Natural-language build choices mapped to CMake entities**

```mermaid
flowchart TB
    goal["Build plugins"] --> build_plugins["BUILD_PLUGINS"]
    goal2["Build parsers"] --> build_parsers["BUILD_PARSERS"]
    goal3["Build samples"] --> build_samples["BUILD_SAMPLES"]
    goal4["Build safety samples"] --> build_safe_samples["BUILD_SAFE_SAMPLES"]
    build_safe_samples --> safety_mode["TRT_SAFETY_INFERENCE_ONLY"]
    build_plugins --> root["CMakeLists.txt"]
    build_parsers --> root
    build_samples --> root
    safety_mode --> root
```

Sources: [CMakeLists.txt:48-59]()

For the build-system structure, target setup, CMake options, CUDA architecture selection, and helper modules, see [Build System Architecture](#2.1). For the repository’s broader component layout, see [TensorRT Overview](#1). [CMakeLists.txt:18-21]()[CMakeLists.txt:48-55]()

Sources: [CMakeLists.txt:18-21]()[CMakeLists.txt:48-55]()

## Choose a build environment

A native build uses the host’s CUDA toolkit, TensorRT GA package, and CMake installation. Dockerfiles provide an alternative environment with build dependencies and TensorRT setup; the available files include Ubuntu and Rocky Linux configurations, as well as an aarch64 cross-compilation environment. [README.md:45-74]()[docker/ubuntu-22.04.Dockerfile:18-23]()[docker/rockylinux8.Dockerfile:18-23]()[docker/rockylinux9.Dockerfile:18-23]()[docker/ubuntu-cross-aarch64.Dockerfile:18-25]()

The cross-aarch64 Dockerfile installs an aarch64 GNU compiler and CUDA cross-compilation tools. Its TensorRT download logic maps CUDA 13.x to TensorRT’s CUDA 13.4 package and CUDA 12.x to CUDA 12.9. [docker/ubuntu-cross-aarch64.Dockerfile:39-59]()[docker/ubuntu-cross-aarch64.Dockerfile:93-108]()

**Diagram: Build environment names mapped to repository entities**

```mermaid
flowchart LR
    linux["Ubuntu native environment"] --> ubuntu22["docker/ubuntu-22.04.Dockerfile"]
    linux --> rocky8["docker/rockylinux8.Dockerfile"]
    linux --> rocky9["docker/rockylinux9.Dockerfile"]
    arm["aarch64 cross environment"] --> cross_docker["docker/ubuntu-cross-aarch64.Dockerfile"]
    cross_docker --> compiler["g++-aarch64-linux-gnu"]
    cross_docker --> cuda_cross["cuda-cross-sbsa"]
```

Sources: [docker/ubuntu-22.04.Dockerfile:18-23]()[docker/rockylinux8.Dockerfile:18-23]()[docker/rockylinux9.Dockerfile:18-23]()[docker/ubuntu-cross-aarch64.Dockerfile:39-59]()[docker/ubuntu-cross-aarch64.Dockerfile:93-108]()

For supported Dockerfiles, build and launch helper scripts, and CUDA-to-TensorRT package mapping, see [Docker Build Environments](#2.2). For native and cross-compilation toolchain choices, see [Cross-Compilation and Toolchains](#2.3). [docker/ubuntu-cross-aarch64.Dockerfile:18-25]()[docker/ubuntu-cross-aarch64.Dockerfile:93-108]()

Sources: [docker/ubuntu-cross-aarch64.Dockerfile:18-25]()[docker/ubuntu-cross-aarch64.Dockerfile:93-108]()

## Cross-compilation

Cross-compilation adds a target platform and toolchain to the common source-build flow. For example, the QNX toolchain configures an aarch64 target and requires the `QNX_HOST` and `QNX_TARGET` environment variables; it also expects CUDA configuration. [cmake/toolchains/cmake_qnx.toolchain:17-38]()

The QNX-safe toolchain has additional SafeCUDA-specific configuration, including compiler flags and library paths. These platform-specific requirements are handled in the toolchain files rather than in the high-level checkout workflow. [cmake/toolchains/cmake_qnx_safe.toolchain:67-89]()[cmake/toolchains/cmake_qnx_safe.toolchain:109-136]()

For supported toolchains and their platform-specific setup, see [Cross-Compilation and Toolchains](#2.3). [cmake/toolchains/cmake_qnx.toolchain:17-38]()[cmake/toolchains/cmake_qnx_safe.toolchain:67-89]()

Sources: [cmake/toolchains/cmake_qnx.toolchain:17-38]()[cmake/toolchains/cmake_qnx_safe.toolchain:67-89]()[cmake/toolchains/cmake_qnx_safe.toolchain:109-136]

---

# Page: Build System Architecture

# Build System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/modules/find_library_create_target.cmake](cmake/modules/find_library_create_target.cmake)
- [cmake/toolchains/cmake_aarch64-native.toolchain](cmake/toolchains/cmake_aarch64-native.toolchain)
- [cmake/toolchains/cmake_aarch64.toolchain](cmake/toolchains/cmake_aarch64.toolchain)
- [cmake/toolchains/cmake_qnx.toolchain](cmake/toolchains/cmake_qnx.toolchain)
- [cmake/toolchains/cmake_qnx_safe.toolchain](cmake/toolchains/cmake_qnx_safe.toolchain)
- [cmake/toolchains/cmake_x64_win.toolchain](cmake/toolchains/cmake_x64_win.toolchain)
- [cmake/toolchains/cmake_x86_64.toolchain](cmake/toolchains/cmake_x86_64.toolchain)
- [cmake/toolchains/cmake_x86_64_agnostic.toolchain](cmake/toolchains/cmake_x86_64_agnostic.toolchain)
- [plugin/CMakeLists.txt](plugin/CMakeLists.txt)
- [plugin/api/inferPlugin.cpp](plugin/api/inferPlugin.cpp)
- [plugin/scatterPlugin/scatterPlugin.cpp](plugin/scatterPlugin/scatterPlugin.cpp)
- [samples/CMakeLists.txt](samples/CMakeLists.txt)
- [samples/common/CMakeLists.txt](samples/common/CMakeLists.txt)
- [samples/sampleCudla/CMakeLists.txt](samples/sampleCudla/CMakeLists.txt)
- [samples/trtSafeExec/trtSafeExec.cpp](samples/trtSafeExec/trtSafeExec.cpp)
- [samples/trtexec/trtexec.cpp](samples/trtexec/trtexec.cpp)

</details>



## Purpose and scope

This page describes the CMake configuration visible in the supplied source: the root project setup, product-package selection, target aliases, build options, CUDA architecture defaults, and how the plugin and sample subdirectories connect to shared targets. It also summarizes the provided QNX toolchain files and the CMake helper modules included by the root. [CMakeLists.txt:18-168]()

Sources: [CMakeLists.txt:18-168]()

## Root CMake entry point

The root `CMakeLists.txt` requires CMake 3.31, adds `cmake/modules` to `CMAKE_MODULE_PATH`, enables position-independent code, and restricts linking to CMake targets with `CMAKE_LINK_LIBRARIES_ONLY_TARGETS`. It reads the project version from the first line of the repository’s `VERSION` file and declares the `TensorRT` project with C++ and CUDA languages. On Windows, it additionally enables C and defines `TENSORRT_BUILD_LIB=1`. [CMakeLists.txt:18-46]()

The root sets `TRT_EXTERNALS_DIR` to the repository’s `third_party/` directory for OSS components. It also includes the helper modules `InstallUtils`, `BundleLibraries`, `SymbolExports`, `Stubify`, `WindowsLibSuffixes`, `StaticLibSmokeTest`, and `ImportDL`. The available source shows these includes, but not the implementation details of the helpers. [CMakeLists.txt:99-103](), [CMakeLists.txt:148-154]()

### Configuration flow: root CMake to build targets

**Diagram: Root configuration and code entities**

```mermaid
flowchart TD
    Root["CMakeLists.txt"]
    Version["VERSION"]
    Modules["cmake/modules"]
    Package{"BUILD_SAFE_SAMPLES and TRT_SAFETY_INFERENCE_ONLY"}
    Enterprise["find_package TensorRT-Enterprise"]
    Automotive["find_package TensorRT-Automotive"]
    Safe["find_package TensorRT-SafeInference"]
    Aliases["tensorrt and related aliases"]
    Global["trt_global_definitions"]
    Plugins["plugin/CMakeLists.txt"]
    Samples["samples/CMakeLists.txt"]

    Root --> Version
    Root --> Modules
    Root --> Package
    Package -->|"Safe samples off"| Enterprise
    Package -->|"Safe samples on; inference-only off"| Automotive
    Package -->|"Safe samples on; inference-only on"| Safe
    Enterprise --> Aliases
    Automotive --> Aliases
    Safe --> Aliases
    Aliases --> Global
    Global --> Plugins
    Global --> Samples
```

Sources: [CMakeLists.txt:18-21](), [CMakeLists.txt:32-39](), [CMakeLists.txt:99-113](), [CMakeLists.txt:124-168](), [plugin/CMakeLists.txt:91-98](), [samples/common/CMakeLists.txt:70-77]()

## Product packages and target aliases

The root selects a TensorRT product package according to the safety-sample configuration:

| Configuration | Package lookup |
|---|---|
| `BUILD_SAFE_SAMPLES` is off | `find_package(TensorRT-Enterprise CONFIG REQUIRED)` |
| `BUILD_SAFE_SAMPLES` is on and `TRT_SAFETY_INFERENCE_ONLY` is off | `find_package(TensorRT-Automotive CONFIG REQUIRED)` |
| `TRT_SAFETY_INFERENCE_ONLY` is on | `find_package(TensorRT-SafeInference CONFIG REQUIRED)` |

After package discovery, the root copies product flags and version components from the package’s `TensorRT_*` variables into internal `TRT_*` variables. [CMakeLists.txt:105-122]()

Because the OSS plugin and sample directories use unnamespaced target names, the root exposes aliases for targets supplied by the selected package. Outside safety-inference-only mode, it defines `tensorrt` as an alias to the package-namespaced `tensorrt` target and defines `tensorrt_static` as a dummy interface target. If OSS parsers are disabled, it aliases `nvonnxparser` to the package target; if OSS plugins are disabled, it aliases `tensorrt_plugins`. When safe samples are enabled, it also aliases `nvinfer_safe_shared` and `nvinfer_safe_debug`. `tensorrt_headers` and `TRT::cudart` are aliased unconditionally in the shown configuration. [CMakeLists.txt:124-146]()

These aliases let downstream directories use stable, unnamespaced names while the selected package supplies the actual imported targets. For example, `plugin/CMakeLists.txt` compiles plugin objects against `tensorrt`, and `samples/common/CMakeLists.txt` links against `tensorrt_headers` and sample-level aliases. [plugin/CMakeLists.txt:91-98](), [samples/common/CMakeLists.txt:70-77]()

**Diagram: Package names mapped to CMake target names**

```mermaid
flowchart LR
    Enterprise["TensorRT-Enterprise"]
    Automotive["TensorRT-Automotive"]
    Safe["TensorRT-SafeInference"]
    Namespace["TensorRT_CMAKE_NAMESPACE"]
    TRT["Namespace::tensorrt"]
    Headers["Namespace::tensorrt_headers"]
    Cudart["Namespace::trt_cudart"]
    Alias["tensorrt ALIAS"]
    HeaderAlias["tensorrt_headers ALIAS"]
    CudartAlias["TRT::cudart ALIAS"]
    Plugins["plugin/CMakeLists.txt"]
    Common["samples/common/CMakeLists.txt"]

    Enterprise --> Namespace
    Automotive --> Namespace
    Safe --> Namespace
    Namespace --> TRT
    Namespace --> Headers
    Namespace --> Cudart
    TRT --> Alias
    Headers --> HeaderAlias
    Cudart --> CudartAlias
    Alias --> Plugins
    HeaderAlias --> Common
    CudartAlias --> Plugins
    CudartAlias --> Common
```

Sources: [CMakeLists.txt:105-146](), [plugin/CMakeLists.txt:91-98](), [samples/common/CMakeLists.txt:70-83]()

## Build options and safety configuration

The root declares the following options:

| Option | Default | Effect visible in the supplied configuration |
|---|---:|---|
| `BUILD_PLUGINS` | `ON` | Controls whether OSS plugin targets are built or a package-provided plugin target is aliased. |
| `BUILD_PARSERS` | `ON` | Controls whether OSS parser targets are built or a package-provided ONNX parser target is aliased. |
| `BUILD_SAMPLES` | `ON` | Controls ordinary sample selection in `samples/CMakeLists.txt`. |
| `BUILD_SAFE_SAMPLES` | `OFF` | Selects a safety product package and makes safe-sample targets eligible for configuration. |
| `TRT_SAFETY_INFERENCE_ONLY` | `OFF` | Selects SafeInference when safety samples are enabled; forces safe samples on and disables enterprise OSS components in the shown root logic. |
| `BUILD_PYTHON` | `OFF` | Declared as the Python bindings build option. |
| `TRT_BUILD_TESTING` | `OFF` | Controls sample-common GoogleTest target setup in the supplied sample CMake file. |
| `TRT_BUILD_ALLOW_CCACHE` | `ON` | Allows CMake to configure `ccache` as compiler launcher for Makefiles or Ninja when found. |

The root’s inference-only handling automatically forces `BUILD_SAFE_SAMPLES=ON` if needed. In the displayed safety-inference-only block, it forces `BUILD_PLUGINS`, `BUILD_PARSERS`, and `BUILD_SAMPLES` off and starts defining an interface target named `trt_global_definitions`. The supplied root excerpt ends while that target’s link configuration is in progress, so this page does not enumerate its complete interface. [CMakeLists.txt:48-60](), [CMakeLists.txt:62-72](), [CMakeLists.txt:156-168]()

The sample directory uses `TRT_SAFETY_INFERENCE_ONLY` to select only `sampleSafeMNIST`, `sampleSafePluginV3`, and `trtSafeExec`. In non-inference-only configurations, ordinary samples require an `nvonnxparser` target when `TRT_BUILD_SAMPLES` is enabled. [samples/CMakeLists.txt:18-37]()

### `trt_global_definitions` and downstream use

The root defines `trt_global_definitions` as an interface target in the safety-inference-only path. Plugin object targets link it alongside `TRT::cudart`. The sample-common library also links it, together with the headers, threading target, and parser/sample linkage targets. This makes the interface target a shared configuration dependency for these consumers; its full set of propagated definitions and libraries is not visible in the provided root excerpt. [CMakeLists.txt:156-168](), [plugin/CMakeLists.txt:91-98](), [samples/common/CMakeLists.txt:70-77]()

Sources: [CMakeLists.txt:48-72](), [CMakeLists.txt:156-168](), [samples/CMakeLists.txt:18-37](), [samples/common/CMakeLists.txt:70-77]()

## CUDA architecture selection and early dependencies

Before `project()`, the root sets `CMAKE_CUDA_ARCHITECTURES` to `75 80 86 89 90 100 120` only when the caller has not already defined it. It records that this default was selected in `_TRT_CUDA_ARCHS_DEFAULTED`. Setting the variable before project initialization prevents CMake’s CUDA architecture policy from replacing it with a detected host-GPU architecture. [CMakeLists.txt:24-30]()

After `project()`, CMake finds `Threads` except on QNX, where the root creates a global imported interface target named `Threads::Threads` if one does not already exist. It then requires `CUDAToolkit`. If the architecture list was defaulted and the discovered toolkit version is at least 13.0, it appends SM 110. User-specified architecture lists are not modified by this conditional. [CMakeLists.txt:74-97]()

**Diagram: CUDA architecture configuration**

```mermaid
flowchart TD
    Start["CMakeLists.txt before project"]
    Defined{"CMAKE_CUDA_ARCHITECTURES already defined"}
    User["Keep caller-specified architecture list"]
    Defaults["Set defaults: 75 80 86 89 90 100 120"]
    Marker["Set _TRT_CUDA_ARCHS_DEFAULTED"]
    Project["project TensorRT with CXX and CUDA"]
    Toolkit["find_package CUDAToolkit REQUIRED"]
    Version{"Defaulted list and CUDA version >= 13.0"}
    Append["Append SM 110"]
    Report["Report CMAKE_CUDA_ARCHITECTURES"]

    Start --> Defined
    Defined -->|"Yes"| User
    Defined -->|"No"| Defaults
    Defaults --> Marker
    User --> Project
    Marker --> Project
    Project --> Toolkit
    Toolkit --> Version
    Version -->|"Yes"| Append
    Version -->|"No"| Report
    Append --> Report
```

The plugin build iterates over `CMAKE_CUDA_ARCHITECTURES`, converts each entry through `get_numeric_sm`, and adds an `ENABLE_SM${SM}` compile definition to both `trt_plugins` and `trt_vc_plugins`. Thus, the root architecture selection is also consumed by plugin compilation. [CMakeLists.txt:89-97](), [plugin/CMakeLists.txt:100-104]()

Sources: [CMakeLists.txt:24-30](), [CMakeLists.txt:74-97](), [plugin/CMakeLists.txt:100-104]()

## Plugin target composition

`plugin/CMakeLists.txt` includes `ShouldCompileKernel`, declares `TRT_BUILD_INCLUDE_BERT_QKV_PLUGIN`, and creates two object libraries: `trt_plugins` for the main plugin set and `trt_vc_plugins` for the version-compatibility set. The `add_plugin_source` and `add_vc_plugin_source` functions append sources to those respective object libraries. The file lists plugin subdirectories in `TRT_PLUGIN_NAMES`; BERT-related entries are appended when `TRT_BUILD_INCLUDE_BERT_QKV_PLUGIN` is enabled. [plugin/CMakeLists.txt:18-32](), [plugin/CMakeLists.txt:34-80]()

Both object libraries receive plugin include directories, compile-only dependencies on `tensorrt`, and link dependencies on `trt_global_definitions` and `TRT::cudart`. The main shared and static plugin library targets are assembled from the object library; equivalent shared and static targets are created for the VC set. The main shared target is named `tensorrt_plugins` in CMake and has output name `nvinfer_plugin`. [plugin/CMakeLists.txt:82-124](), [plugin/CMakeLists.txt:150-161]()

**Diagram: Plugin sources through library targets**

```mermaid
flowchart LR
    Names["TRT_PLUGIN_NAMES"]
    BERT["TRT_BUILD_INCLUDE_BERT_QKV_PLUGIN"]
    MainSources["add_plugin_source"]
    VCSources["add_vc_plugin_source"]
    MainObjects["trt_plugins OBJECT"]
    VCObjects["trt_vc_plugins OBJECT"]
    Definitions["trt_global_definitions"]
    Cudart["TRT::cudart"]
    Shared["tensorrt_plugins SHARED"]
    Static["tensorrt_plugins_static STATIC"]
    VCShared["tensorrt_vc_plugins SHARED"]
    VCStatic["tensorrt_vc_plugins_static STATIC"]
    Output["OUTPUT_NAME nvinfer_plugin"]

    Names --> MainSources
    BERT --> Names
    MainSources --> MainObjects
    VCSources --> VCObjects
    Definitions --> MainObjects
    Definitions --> VCObjects
    Cudart --> MainObjects
    Cudart --> VCObjects
    MainObjects --> Shared
    MainObjects --> Static
    VCObjects --> VCShared
    MainObjects --> VCStatic
    Shared --> Output
```

The static VC target’s shown object-library dependency is `trt_plugins`, while the VC shared target links `trt_vc_plugins`; the diagram reflects the CMake statements as written. [plugin/CMakeLists.txt:113-124]()

Sources: [plugin/CMakeLists.txt:18-32](), [plugin/CMakeLists.txt:34-80](), [plugin/CMakeLists.txt:82-124](), [plugin/CMakeLists.txt:150-161]()

## Sample targets and linkage

`samples/CMakeLists.txt` creates the aggregate custom target `tensorrt_samples` and collects enabled sample directories through the `add_sample` macro. In ordinary configurations it defines `TRT_SAMPLES::tensorrt` and `TRT_SAMPLES::onnxparser` interface targets. These select static or non-static TensorRT and parser targets according to `TRT_BUILD_SAMPLES_LINK_STATIC_TRT`. The static branch also sets a global link job pool of three jobs to constrain concurrent static-library linking. [samples/CMakeLists.txt:18-58]()

When ordinary samples are enabled, the file adds common and trtexec-common subdirectories and registers the public sample directories, including `trtexec`. Some samples are conditional on product, multi-device, DLA, platform, and target availability. The supplied file then iterates through the collected folders and calls `add_subdirectory` for each. [samples/CMakeLists.txt:60-117]()

`samples/common/CMakeLists.txt` builds `trt_samples_common` as a static library. It links public headers, `trt_shared`, `trt_global_definitions`, `Threads::Threads`, the selected sample TensorRT target as a compile-only dependency, and `TRT_SAMPLES::onnxparser`. It uses the package’s `trt_cudart` target when available and otherwise links `CUDA::cudart_static`. GoogleTest targets are configured when `TRT_BUILD_TESTING` is enabled. [samples/common/CMakeLists.txt:18-34](), [samples/common/CMakeLists.txt:43-64](), [samples/common/CMakeLists.txt:66-94]()

Sources: [samples/CMakeLists.txt:18-58](), [samples/CMakeLists.txt:60-117](), [samples/common/CMakeLists.txt:18-34](), [samples/common/CMakeLists.txt:43-94]()

## CMake modules and toolchain support

The root adds `cmake/modules` to the module search path and includes the named helper modules for installation, library bundling, symbol exports, stubification, Windows library suffixes, static-library smoke tests, and dynamic-library import support. Their implementation files are not included in the supplied contents, so their detailed functions and behavior are outside this page’s evidence. [CMakeLists.txt:18-21](), [CMakeLists.txt:148-154]()

The supplied QNX toolchain files configure cross-compilation for aarch64. `cmake_qnx.toolchain` requires `QNX_HOST`, `QNX_TARGET`, and `CUDA`, sets the QNX sysroot and compiler target, and selects the QNX version and GCC version based on the CUDA environment value. It supports either QNX `qcc`/`q++` or the target-triple GCC compilers, and configures the CUDA host compiler and QNX CUDA include and library paths. [cmake/toolchains/cmake_qnx.toolchain:17-72](), [cmake/toolchains/cmake_qnx.toolchain:107-137]()

`cmake_qnx_safe.toolchain` sets the `IS_QNX_SAFE=1` define and configures SafeCUDA-specific compiler flags, including `--cudadevrt=none`, `-lslog2`, and `--target-directory aarch64-qnx-safe`. It also sets `CMAKE_TRY_COMPILE_TARGET_TYPE` to `STATIC_LIBRARY`, constrains find modes to the target root, and disables CMake-managed CUDA runtime selection because the build handles that linkage manually. [cmake/toolchains/cmake_qnx_safe.toolchain:18-52](), [cmake/toolchains/cmake_qnx_safe.toolchain:67-94](), [cmake/toolchains/cmake_qnx_safe.toolchain:96-136]()

The supplied Linux aarch64 cross toolchain sets `CMAKE_SYSTEM_NAME` to Linux, selects aarch64 compilers and target triples, and uses the host CUDA compiler with the cross C++ compiler as its host compiler. The Windows x64 toolchain configures a Windows Store target, compiler paths, CUDA toolkit location, and platform-specific include and library flags. [cmake/toolchains/cmake_aarch64.toolchain:18-35](), [cmake/toolchains/cmake_x64_win.toolchain:18-44]()

Sources: [CMakeLists.txt:18-21](), [CMakeLists.txt:148-154](), [cmake/toolchains/cmake_qnx.toolchain:17-72](), [cmake/toolchains/cmake_qnx.toolchain:107-137](), [cmake/toolchains/cmake_qnx_safe.toolchain:18-52](), [cmake/toolchains/cmake_qnx_safe.toolchain:67-94](), [cmake/toolchains/cmake_qnx_safe.toolchain:96-136](), [cmake/toolchains/cmake_aarch64.toolchain:18-35](), [cmake/toolchains/cmake_x64_win.toolchain:18-44]()

## Python build option

The root declares `BUILD_PYTHON` with a default of `OFF`. The supplied root excerpt does not show a conditional adding the Python bindings directory or otherwise consuming this option, so this page records the option without asserting how it is acted upon by the rest of the root build. [CMakeLists.txt:48-54]()

Sources: [CMakeLists.txt:48-54]()

---

# Page: Docker Build Environments

# Docker Build Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [cmake/toolchains/cmake_aarch64_cross.toolchain](cmake/toolchains/cmake_aarch64_cross.toolchain)
- [docker/build.sh](docker/build.sh)
- [docker/launch.sh](docker/launch.sh)
- [docker/rockylinux8.Dockerfile](docker/rockylinux8.Dockerfile)
- [docker/rockylinux9.Dockerfile](docker/rockylinux9.Dockerfile)
- [docker/ubuntu-22.04.Dockerfile](docker/ubuntu-22.04.Dockerfile)
- [docker/ubuntu-24.04-aarch64.Dockerfile](docker/ubuntu-24.04-aarch64.Dockerfile)
- [docker/ubuntu-24.04.Dockerfile](docker/ubuntu-24.04.Dockerfile)
- [docker/ubuntu-cross-aarch64.Dockerfile](docker/ubuntu-cross-aarch64.Dockerfile)
- [include/NvInferVersion.h](include/NvInferVersion.h)

</details>



## Purpose and scope

This page documents the TensorRT OSS Docker build environments: the Ubuntu and Rocky Linux Dockerfiles, the `docker/build.sh` and `docker/launch.sh` helpers, and how CUDA versions are mapped to TensorRT GA packages. The containers provide a prepared environment for building the repository; the repository’s build options and targets are covered in [Build System Architecture](#2.1). [README.md:43-74]()

Sources: [README.md:43-74]()

---

## Overview

The Dockerfiles start from NVIDIA CUDA development images and install platform-specific development dependencies, Python, CMake, GoogleTest, and TensorRT GA libraries. Most images create a `trtuser` account whose UID and GID can be supplied as build arguments. [docker/ubuntu-24.04.Dockerfile:18-37](), [docker/ubuntu-cross-aarch64.Dockerfile:18-37](), [docker/rockylinux8.Dockerfile:18-32]()

| Helper | Role |
|---|---|
| `docker/build.sh` | Selects a Dockerfile and image tag, forwards optional CUDA and host UID/GID build arguments, and invokes `docker build`. [docker/build.sh:19-50]() |
| `docker/launch.sh` | Runs a container from a selected image; the existing page describes workspace mounting, GPU selection, and an optional Jupyter mode. [docker/launch.sh:1-58]() |

The README lists Docker 19.03 or newer and NVIDIA Container Toolkit as optional container-build prerequisites; the toolkit is needed for GPU access in the container. [README.md:69-75]()

Sources: [README.md:69-75](), [docker/build.sh:19-50](), [docker/launch.sh:1-58]()

---

## Available Dockerfiles

The supplied Dockerfiles cover Ubuntu 22.04, Ubuntu 24.04 for x86_64, Ubuntu 24.04 for native aarch64, Ubuntu cross-compilation to aarch64, and Rocky Linux 8 and 9. All six set `TRT_VERSION=11.4.0.106`. [docker/ubuntu-22.04.Dockerfile:18-24](), [docker/ubuntu-24.04.Dockerfile:18-24](), [docker/ubuntu-24.04-aarch64.Dockerfile:18-24](), [docker/ubuntu-cross-aarch64.Dockerfile:18-24](), [docker/rockylinux8.Dockerfile:18-23](), [docker/rockylinux9.Dockerfile:18-23]()

| Dockerfile | Base image / architecture | Notable environment setup |
|---|---|---|
| `docker/ubuntu-22.04.Dockerfile` | `nvidia/cuda:${CUDA_VERSION}-devel-ubuntu22.04` | Installs Ubuntu build dependencies, Python, CMake, GoogleTest, and the x86 TensorRT package. [docker/ubuntu-22.04.Dockerfile:18-23](), [docker/ubuntu-22.04.Dockerfile:40-111]() |
| `docker/ubuntu-24.04.Dockerfile` | `nvidia/cuda:${CUDA_VERSION}-devel-ubuntu24.04` | x86_64 image; installs Python in `/opt/venv`, CMake, GoogleTest, NGC CLI, and the x86 TensorRT package. [docker/ubuntu-24.04.Dockerfile:18-24](), [docker/ubuntu-24.04.Dockerfile:70-120]() |
| `docker/ubuntu-24.04-aarch64.Dockerfile` | Ubuntu 24.04 CUDA image for aarch64 | Uses the aarch64 CMake installer and ARM64 NGC client, and downloads the aarch64 TensorRT package. [docker/ubuntu-24.04-aarch64.Dockerfile:18-24](), [docker/ubuntu-24.04-aarch64.Dockerfile:86-121]() |
| `docker/ubuntu-cross-aarch64.Dockerfile` | Ubuntu 24.04 CUDA development image on the cross-build host | Installs `g++-aarch64-linux-gnu` and CUDA SBSA cross-compilation tools, then downloads the aarch64 TensorRT package. [docker/ubuntu-cross-aarch64.Dockerfile:18-24](), [docker/ubuntu-cross-aarch64.Dockerfile:39-59](), [docker/ubuntu-cross-aarch64.Dockerfile:93-108]() |
| `docker/rockylinux8.Dockerfile` | `nvidia/cuda:${CUDA_VERSION}-devel-rockylinux8` | Installs Rocky Linux development tools and Python 3.8, plus CMake, GoogleTest, NGC CLI, and x86 TensorRT. [docker/rockylinux8.Dockerfile:18-24](), [docker/rockylinux8.Dockerfile:34-96]() |
| `docker/rockylinux9.Dockerfile` | `nvidia/cuda:${CUDA_VERSION}-devel-rockylinux9` | Installs Rocky Linux development tools and Python 3.9, plus CMake, GoogleTest, NGC CLI, and x86 TensorRT. [docker/rockylinux9.Dockerfile:18-24](), [docker/rockylinux9.Dockerfile:34-95]() |

The Ubuntu x86_64 and Rocky Linux images install `libnccl`/`libnccl-dev` and OpenMPI packages, along with development tools and `ccache`. The Ubuntu 24.04 aarch64 image installs corresponding ARM64-platform packages; the cross image additionally installs the GNU aarch64 compiler and CUDA cross package. [docker/ubuntu-22.04.Dockerfile:40-64](), [docker/ubuntu-24.04.Dockerfile:44-68](), [docker/ubuntu-24.04-aarch64.Dockerfile:44-69](), [docker/ubuntu-cross-aarch64.Dockerfile:39-59](), [docker/rockylinux8.Dockerfile:34-53](), [docker/rockylinux9.Dockerfile:44-63]()

Sources: [docker/ubuntu-22.04.Dockerfile:18-111](), [docker/ubuntu-24.04.Dockerfile:18-120](), [docker/ubuntu-24.04-aarch64.Dockerfile:18-121](), [docker/ubuntu-cross-aarch64.Dockerfile:18-108](), [docker/rockylinux8.Dockerfile:18-96](), [docker/rockylinux9.Dockerfile:18-95]()

### Shared image setup and differences

The Ubuntu images create `trtuser`, add it to `sudo`, and prepare `/workspace`; the Rocky Linux images add the user to `wheel`. The Ubuntu 24.04 native and cross images account for a pre-existing `ubuntu` user before creating `trtuser`. UID and GID default to 1000 in these images, while `docker/build.sh` forwards the invoking host user’s values. [docker/ubuntu-24.04.Dockerfile:27-37](), [docker/ubuntu-24.04-aarch64.Dockerfile:26-36](), [docker/ubuntu-cross-aarch64.Dockerfile:27-37](), [docker/ubuntu-22.04.Dockerfile:26-32](), [docker/rockylinux8.Dockerfile:26-32](), [docker/rockylinux9.Dockerfile:26-32](), [docker/build.sh:40-46]()

The Ubuntu 24.04 x86_64 image installs the x86_64 CMake distribution; the Ubuntu 24.04 aarch64 image installs the Linux aarch64 distribution. The cross image uses the x86_64 installer because its base is an Ubuntu CUDA development image used to set up a cross compiler. [docker/ubuntu-24.04.Dockerfile:92-97](), [docker/ubuntu-24.04-aarch64.Dockerfile:86-91](), [docker/ubuntu-cross-aarch64.Dockerfile:76-81]()

The Ubuntu 24.04 and Rocky Linux images set `TRT_ROOT`, `TRT_LIBPATH`, and `TRT_OSSPATH`, add the repository build output and TensorRT library directory to `LD_LIBRARY_PATH`, and use `/workspace` as the working directory. The cross image sets `TRT_ROOT`, `TRT_LIBPATH`, and `TRT_OSSPATH`, with `TRT_LIBPATH` pointing into `/opt/TensorRT-$TRT_VERSION/lib`; it also creates a `librt.so` link under `/usr/aarch64-linux-gnu/lib`. [docker/ubuntu-24.04.Dockerfile:122-131](), [docker/ubuntu-24.04-aarch64.Dockerfile:123-132](), [docker/rockylinux8.Dockerfile:98-107](), [docker/rockylinux9.Dockerfile:97-106](), [docker/ubuntu-cross-aarch64.Dockerfile:110-120]()

Sources: [docker/ubuntu-22.04.Dockerfile:26-32](), [docker/ubuntu-24.04.Dockerfile:27-37](), [docker/ubuntu-24.04-aarch64.Dockerfile:26-36](), [docker/ubuntu-cross-aarch64.Dockerfile:27-37](), [docker/ubuntu-cross-aarch64.Dockerfile:110-120](), [docker/rockylinux8.Dockerfile:26-32](), [docker/rockylinux9.Dockerfile:26-32](), [docker/build.sh:40-46]()

### Cross-compilation environment

`docker/ubuntu-cross-aarch64.Dockerfile` defaults to CUDA `13.4.1` and Ubuntu `24.04`. It installs `g++-aarch64-linux-gnu`, downloads and installs the CUDA 13.4 SBSA cross package when using the default CUDA version, and invokes `downloadTRT.sh` with `--aarch64`. [docker/ubuntu-cross-aarch64.Dockerfile:18-21](), [docker/ubuntu-cross-aarch64.Dockerfile:39-59](), [docker/ubuntu-cross-aarch64.Dockerfile:93-108]()

The image’s TensorRT library root is `/opt/TensorRT-$TRT_VERSION`; `TRT_LIBPATH` points to that installation’s `lib` directory. The container sets `TRT_OSSPATH=/workspace/TensorRT` and uses `/workspace` as its working directory. [docker/ubuntu-cross-aarch64.Dockerfile:113-120]()

Sources: [docker/ubuntu-cross-aarch64.Dockerfile:18-21](), [docker/ubuntu-cross-aarch64.Dockerfile:39-59](), [docker/ubuntu-cross-aarch64.Dockerfile:93-120]()

---

## CUDA and TensorRT version mapping

Each supplied Dockerfile defaults `CUDA_VERSION` to `13.4.1` and sets `TRT_VERSION` to `11.4.0.106`. [docker/ubuntu-22.04.Dockerfile:18-24](), [docker/ubuntu-24.04.Dockerfile:18-24](), [docker/ubuntu-24.04-aarch64.Dockerfile:18-24](), [docker/ubuntu-cross-aarch64.Dockerfile:18-24](), [docker/rockylinux8.Dockerfile:18-23](), [docker/rockylinux9.Dockerfile:18-23]()

The Dockerfiles map CUDA major versions to the CUDA version identifier passed to `downloadTRT.sh`:

| Docker `CUDA_VERSION` pattern | `TRT_CUDA_VERSION` passed to `downloadTRT.sh` |
|---|---|
| `13.*` | `13.4` |
| `12.*` | `12.9` |
| Anything else | Build exits with an unsupported-version error |

The x86_64 images call `downloadTRT.sh --x86 --cuda ...`; the Ubuntu aarch64 and cross-aarch64 images call `downloadTRT.sh --aarch64 --cuda ...`. [docker/ubuntu-22.04.Dockerfile:103-111](), [docker/ubuntu-24.04.Dockerfile:112-120](), [docker/ubuntu-24.04-aarch64.Dockerfile:113-121](), [docker/ubuntu-cross-aarch64.Dockerfile:100-108](), [docker/rockylinux8.Dockerfile:88-96](), [docker/rockylinux9.Dockerfile:87-95]()

This mapping is consistent with the repository’s current TensorRT version declaration: `VERSION` is `11.4.0.106`, and `NvInferVersion.h` defines major 11, minor 4, patch 0, build 106. [VERSION:1-1](), [include/NvInferVersion.h:26-33]()

Sources: [docker/ubuntu-22.04.Dockerfile:18-24](), [docker/ubuntu-22.04.Dockerfile:103-111](), [docker/ubuntu-24.04.Dockerfile:18-24](), [docker/ubuntu-24.04.Dockerfile:112-120](), [docker/ubuntu-24.04-aarch64.Dockerfile:18-24](), [docker/ubuntu-24.04-aarch64.Dockerfile:113-121](), [docker/ubuntu-cross-aarch64.Dockerfile:18-24](), [docker/ubuntu-cross-aarch64.Dockerfile:100-108](), [docker/rockylinux8.Dockerfile:18-23](), [docker/rockylinux8.Dockerfile:88-96](), [docker/rockylinux9.Dockerfile:18-23](), [docker/rockylinux9.Dockerfile:87-95](), [VERSION:1-1](), [include/NvInferVersion.h:26-33]()

---

## `docker/build.sh`

`docker/build.sh` defaults to `docker/ubuntu-24.04.Dockerfile` and the image tag `tensorrt-ubuntu`. It parses `--file`, `--tag`, `--cuda`, and `-h`/`--help`; an unrecognized parameter prints an error and exits. [docker/build.sh:19-38]()

| Argument | Default | Behavior |
|---|---|---|
| `--file <dockerfile>` | `docker/ubuntu-24.04.Dockerfile` | Selects the Dockerfile. [docker/build.sh:19-25]() |
| `--tag <imagename>` | `tensorrt-ubuntu` | Sets the generated image tag. [docker/build.sh:19-25]() |
| `--cuda <version>` | Unset | When set, forwards `CUDA_VERSION` and `CUDA_VERSION_MAJOR_MINOR` build arguments. [docker/build.sh:40-46]() |
| `-h` / `--help` | — | Prints usage and exits. [docker/build.sh:31-38]() |

The script always forwards the host’s `id -u` and `id -g` as `uid` and `gid` build arguments. If `--cuda` is omitted, it does not pass CUDA build arguments, so the selected Dockerfile’s default applies. [docker/build.sh:40-46]()

The CUDA major/minor argument is obtained by taking the first four characters of the supplied version string; the script also passes the full supplied value as `CUDA_VERSION`. It then prints the assembled command and invokes `docker build`. [docker/build.sh:40-50]()

Sources: [docker/build.sh:19-50]()

---

## `docker/launch.sh`

`docker/launch.sh` is the companion helper for running a built image. The existing page describes its options as selecting an image tag, controlling GPU visibility, and optionally starting Jupyter instead of an interactive shell. It also describes mounting the current directory at `/workspace/TensorRT`. [docker/launch.sh:1-58]()

| Argument | Existing documented behavior |
|---|---|
| `--tag <imagetag>` | Selects the image to run; the existing page gives `tensorrt-ubuntu24.04` as the default. [docker/launch.sh:1-58]() |
| `--gpus <number>` | Selects GPU visibility; the existing page documents `all` as the default and `none` as disabling GPU access. [docker/launch.sh:1-58]() |
| `--jupyter <port>` | When non-zero, exposes the selected port and starts JupyterLab rather than a shell. [docker/launch.sh:1-58]() |
| `-h` / `--help` | Prints usage. [docker/launch.sh:1-58]() |

The existing page further documents that passing `--gpus none` omits the Docker `--gpus` option, and that Jupyter mode runs `jupyter-lab` bound to `0.0.0.0`. [docker/launch.sh:1-58]()

Sources: [docker/launch.sh:1-58]()

---

## Build and launch data flow

The first diagram maps the human-facing choices—platform, CUDA version, image tag, and run options—to the Docker helper and Dockerfile entities. It also shows the CUDA-to-TensorRT package selection performed in the Dockerfiles. [docker/build.sh:19-50](), [docker/launch.sh:1-58](), [docker/ubuntu-24.04.Dockerfile:112-127](), [docker/ubuntu-cross-aarch64.Dockerfile:100-120]()

**Diagram: From build choices to Docker image and running container**

```mermaid
flowchart LR
    UserChoice["Platform, CUDA version, image tag"] --> buildsh["docker/build.sh"]
    buildsh --> dockerbuild["docker build"]
    dockerbuild --> DFUbuntu22["docker/ubuntu-22.04.Dockerfile"]
    dockerbuild --> DFUbuntu24["docker/ubuntu-24.04.Dockerfile"]
    dockerbuild --> DFAarch64["docker/ubuntu-24.04-aarch64.Dockerfile"]
    dockerbuild --> DFCross["docker/ubuntu-cross-aarch64.Dockerfile"]
    dockerbuild --> DFRocky8["docker/rockylinux8.Dockerfile"]
    dockerbuild --> DFRocky9["docker/rockylinux9.Dockerfile"]
    DFUbuntu24 --> Mapping["CUDA_VERSION 13.* → TRT_CUDA_VERSION 13.4; 12.* → 12.9"]
    DFCross --> Mapping
    Mapping --> downloadTRT["docker/downloadTRT.sh"]
    dockerbuild --> Image["Image selected by --tag"]
    Image --> launchsh["docker/launch.sh"]
    launchsh --> dockerRun["docker run"]
    dockerRun --> Workspace["/workspace/TensorRT mount"]
    dockerRun --> RuntimeChoice["GPU selection, shell or Jupyter"]
```

Sources: [docker/build.sh:19-50](), [docker/launch.sh:1-58](), [docker/ubuntu-24.04.Dockerfile:112-127](), [docker/ubuntu-cross-aarch64.Dockerfile:100-120]()

---

## Platform-to-Dockerfile map

The second diagram links the intended build environment names directly to the Dockerfile entities. `ubuntu-cross-aarch64.Dockerfile` is the cross-toolchain image; `ubuntu-24.04-aarch64.Dockerfile` is the native aarch64 image. [docker/ubuntu-24.04-aarch64.Dockerfile:18-21](), [docker/ubuntu-cross-aarch64.Dockerfile:18-21](), [docker/rockylinux8.Dockerfile:18-20](), [docker/rockylinux9.Dockerfile:18-20]()

**Diagram: Build environment names and Dockerfile entities**

```mermaid
flowchart TD
    Ubuntu22["Ubuntu 22.04 build environment"] --> DFUbuntu22["docker/ubuntu-22.04.Dockerfile"]
    Ubuntu24X86["Ubuntu 24.04 x86_64 build environment"] --> DFUbuntu24["docker/ubuntu-24.04.Dockerfile"]
    Ubuntu24Arm["Ubuntu 24.04 native aarch64 build environment"] --> DFAarch64["docker/ubuntu-24.04-aarch64.Dockerfile"]
    CrossArm["aarch64 cross-compilation environment"] --> DFCross["docker/ubuntu-cross-aarch64.Dockerfile"]
    Rocky8["Rocky Linux 8 x86 build environment"] --> DFRocky8["docker/rockylinux8.Dockerfile"]
    Rocky9["Rocky Linux 9 x86 build environment"] --> DFRocky9["docker/rockylinux9.Dockerfile"]
    DFCross --> Compiler["g++-aarch64-linux-gnu"]
    DFCross --> CudaCross["cuda-cross-sbsa-13-4"]
    DFAarch64 --> Arm64Package["downloadTRT.sh --aarch64"]
```

Sources: [docker/ubuntu-22.04.Dockerfile:18-20](), [docker/ubuntu-24.04.Dockerfile:18-21](), [docker/ubuntu-24.04-aarch64.Dockerfile:18-21](), [docker/ubuntu-cross-aarch64.Dockerfile:18-21](), [docker/ubuntu-cross-aarch64.Dockerfile:39-59](), [docker/ubuntu-cross-aarch64.Dockerfile:93-108](), [docker/rockylinux8.Dockerfile:18-20](), [docker/rockylinux9.Dockerfile:18-20]()

---

## Container environment variables

| Variable | Value or construction | Purpose |
|---|---|---|
| `TRT_VERSION` | `11.4.0.106` | Selects the TensorRT version used in the image. [docker/ubuntu-24.04.Dockerfile:18-24]() |
| `TRT_ROOT` | `/opt/TensorRT-$TRT_VERSION` | TensorRT installation root in the images that declare it. [docker/ubuntu-24.04.Dockerfile:122-125](), [docker/ubuntu-cross-aarch64.Dockerfile:113-116]() |
| `TRT_LIBPATH` | `$TRT_ROOT/lib` | TensorRT library directory in images that declare it. [docker/ubuntu-24.04.Dockerfile:122-125](), [docker/ubuntu-cross-aarch64.Dockerfile:113-116]() |
| `TRT_OSSPATH` | `/workspace/TensorRT` | Repository workspace path in images that declare it. [docker/ubuntu-24.04.Dockerfile:122-127](), [docker/ubuntu-cross-aarch64.Dockerfile:113-117]() |
| `PATH` | Includes `/opt/venv/bin` in Ubuntu 24.04 images; native Ubuntu and Rocky images also add repository output and NGC CLI paths. | Activates the Python virtual environment and/or makes installed tools available. [docker/ubuntu-24.04.Dockerfile:81-83](), [docker/ubuntu-24.04.Dockerfile:122-127](), [docker/rockylinux8.Dockerfile:98-102]() |
| `LD_LIBRARY_PATH` | Includes the repository build output and TensorRT library path in native Ubuntu and Rocky images. | Makes those shared-library directories available to the dynamic loader. [docker/ubuntu-24.04.Dockerfile:122-127](), [docker/rockylinux8.Dockerfile:98-103]() |

The cross image defines `TRT_ROOT`, `TRT_LIBPATH`, and `TRT_OSSPATH`; its Dockerfile does not set the same `PATH` and `LD_LIBRARY_PATH` entries shown in the native Ubuntu and Rocky images. [docker/ubuntu-cross-aarch64.Dockerfile:113-120](), [docker/ubuntu-24.04.Dockerfile:122-128](), [docker/rockylinux8.Dockerfile:98-104]()

Sources: [docker/ubuntu-24.04.Dockerfile:81-83](), [docker/ubuntu-24.04.Dockerfile:122-128](), [docker/ubuntu-cross-aarch64.Dockerfile:113-120](), [docker/rockylinux8.Dockerfile:98-104]()

---

# Page: Cross-Compilation and Toolchains

# Cross-Compilation and Toolchains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/modules/find_library_create_target.cmake](cmake/modules/find_library_create_target.cmake)
- [cmake/toolchains/cmake_aarch64-native.toolchain](cmake/toolchains/cmake_aarch64-native.toolchain)
- [cmake/toolchains/cmake_aarch64.toolchain](cmake/toolchains/cmake_aarch64.toolchain)
- [cmake/toolchains/cmake_qnx.toolchain](cmake/toolchains/cmake_qnx.toolchain)
- [cmake/toolchains/cmake_qnx_safe.toolchain](cmake/toolchains/cmake_qnx_safe.toolchain)
- [cmake/toolchains/cmake_x64_win.toolchain](cmake/toolchains/cmake_x64_win.toolchain)
- [cmake/toolchains/cmake_x86_64.toolchain](cmake/toolchains/cmake_x86_64.toolchain)
- [cmake/toolchains/cmake_x86_64_agnostic.toolchain](cmake/toolchains/cmake_x86_64_agnostic.toolchain)
- [plugin/common/checkMacrosPlugin.cpp](plugin/common/checkMacrosPlugin.cpp)
- [plugin/cropAndResizePlugin/cropAndResizePlugin.cpp](plugin/cropAndResizePlugin/cropAndResizePlugin.cpp)
- [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp](plugin/decodeBbox3DPlugin/decodeBbox3D.cpp)
- [plugin/nvFasterRCNN/nvFasterRCNNPlugin.cpp](plugin/nvFasterRCNN/nvFasterRCNNPlugin.cpp)
- [plugin/pillarScatterPlugin/pillarScatter.cpp](plugin/pillarScatterPlugin/pillarScatter.cpp)
- [plugin/voxelGeneratorPlugin/voxelGenerator.cpp](plugin/voxelGeneratorPlugin/voxelGenerator.cpp)
- [samples/CMakeLists.txt](samples/CMakeLists.txt)
- [samples/common/CMakeLists.txt](samples/common/CMakeLists.txt)
- [samples/sampleCudla/CMakeLists.txt](samples/sampleCudla/CMakeLists.txt)
- [samples/trtSafeExec/trtSafeExec.cpp](samples/trtSafeExec/trtSafeExec.cpp)
- [samples/trtexec/trtexec.cpp](samples/trtexec/trtexec.cpp)
- [scripts/stubify.sh](scripts/stubify.sh)

</details>



## Purpose and scope

This page describes the repository’s CMake toolchain files for Linux aarch64 cross-compilation, native aarch64, x86_64, Windows x64, QNX, and QNX-safe builds. It also covers the root build’s platform-sensitive setup and identifies the roles of `find_library_create_target.cmake` and `stubify.sh`. The available material provides full contents for the root CMake file and three toolchains; for several other files, only their paths are available, so their internal behavior is not inferred here. [CMakeLists.txt:18-21](), [cmake/toolchains/cmake_aarch64.toolchain:18-35](), [cmake/toolchains/cmake_qnx.toolchain:17-38](), [cmake/toolchains/cmake_qnx_safe.toolchain:18-37]()

Sources: `CMakeLists.txt`, `cmake/toolchains/cmake_aarch64.toolchain`, `cmake/toolchains/cmake_qnx.toolchain`, `cmake/toolchains/cmake_qnx_safe.toolchain`

## Toolchain inventory and build flow

The `cmake/toolchains/` inventory includes separate files for aarch64 cross-compilation and native aarch64, x86_64, Windows x64, QNX, QNX-safe, and an x86_64-agnostic configuration. The provided aarch64 cross-toolchain selects Linux as the target system and configures cross compilers; the QNX files select QNX and configure QNX-specific compilers, sysroots, and CUDA paths. The contents of the native, x86_64, Windows, and agnostic toolchains are not included in the supplied material, so their specific flags and compiler-selection behavior cannot be established here. [cmake/toolchains/cmake_aarch64.toolchain:18-35](), [cmake/toolchains/cmake_qnx.toolchain:17-30](), [cmake/toolchains/cmake_qnx_safe.toolchain:18-30](), [cmake/toolchains/cmake_aarch64-native.toolchain:1-1](), [cmake/toolchains/cmake_x86_64.toolchain:1-1](), [cmake/toolchains/cmake_x86_64_agnostic.toolchain:1-1](), [cmake/toolchains/cmake_x64_win.toolchain:1-1]()

The root build uses CMake 3.31 or later, enables C++ and CUDA, and adds `cmake/modules` to `CMAKE_MODULE_PATH`. It sets position-independent code and restricts linking to CMake targets. CUDA architectures are set before `project()` when not provided by the caller, then CUDA 13.0+ can add SM 110 after `find_package(CUDAToolkit)` makes the toolkit version available. [CMakeLists.txt:18-30](), [CMakeLists.txt:34-39](), [CMakeLists.txt:89-97]()

**Diagram: toolchain selection into the root CMake build**

```mermaid
flowchart TD
    A["cmake/toolchains/cmake_aarch64.toolchain"] --> B["CMAKE_SYSTEM_NAME=Linux"]
    A --> C["aarch64-linux-gnu-gcc/g++"]
    D["cmake/toolchains/cmake_qnx.toolchain"] --> E["CMAKE_SYSTEM_NAME=QNX"]
    F["cmake/toolchains/cmake_qnx_safe.toolchain"] --> E
    B --> G["CMake project(TensorRT)"]
    E --> G
    G --> H["find_package(CUDAToolkit REQUIRED)"]
    H --> I["TensorRT product package selection"]
    I --> J["TensorRT-Enterprise"]
    I --> K["TensorRT-Automotive"]
    I --> L["TensorRT-SafeInference"]
```

Sources: `cmake/toolchains/cmake_aarch64.toolchain`, `cmake/toolchains/cmake_qnx.toolchain`, `cmake/toolchains/cmake_qnx_safe.toolchain`, `CMakeLists.txt`

## Linux aarch64 cross-compilation

`cmake_aarch64.toolchain` declares `CMAKE_SYSTEM_NAME` as `Linux` and `CMAKE_SYSTEM_PROCESSOR` as `aarch64`. It selects `/usr/bin/aarch64-linux-gnu-gcc` and `/usr/bin/aarch64-linux-gnu-g++`, clears cached C and C++ flags, and sets compiler targets to `aarch64-linux-gnu`. It marks both compilers as forced, then configures CUDA to use the host-installed `/usr/local/cuda/bin/nvcc` with the cross C++ compiler as `CMAKE_CUDA_HOST_COMPILER`. [cmake/toolchains/cmake_aarch64.toolchain:18-35]()

This arrangement separates CUDA device compilation from CUDA host compilation: `nvcc` is the CUDA compiler, while the aarch64 cross C++ compiler is its host compiler. The toolchain file does not show sysroot configuration or root-path search modes. [cmake/toolchains/cmake_aarch64.toolchain:18-35]()

**Diagram: Linux aarch64 compiler routing**

```mermaid
flowchart LR
    A["cmake_aarch64.toolchain"] --> B["CMAKE_C_COMPILER"]
    A --> C["CMAKE_CXX_COMPILER"]
    A --> D["CMAKE_CUDA_COMPILER"]
    B --> E["/usr/bin/aarch64-linux-gnu-gcc"]
    C --> F["/usr/bin/aarch64-linux-gnu-g++"]
    D --> G["/usr/local/cuda/bin/nvcc"]
    F --> H["CMAKE_CUDA_HOST_COMPILER"]
    G --> I["CUDA compilation for Linux aarch64"]
    H --> I
```

Sources: `cmake/toolchains/cmake_aarch64.toolchain`

## Native aarch64, x86_64, and Windows x64

The toolchain inventory includes `cmake_aarch64-native.toolchain`, `cmake_x86_64.toolchain`, `cmake_x86_64_agnostic.toolchain`, and `cmake_x64_win.toolchain`. Only the filenames are available here; their compiler paths, platform variables, flags, CUDA configuration, search behavior, and intended distinctions are therefore not documented as implementation facts. [cmake/toolchains/cmake_aarch64-native.toolchain:1-1](), [cmake/toolchains/cmake_x86_64.toolchain:1-1](), [cmake/toolchains/cmake_x86_64_agnostic.toolchain:1-1](), [cmake/toolchains/cmake_x64_win.toolchain:1-1]()

The root project has an explicit Windows branch: it enables C because Windows samples use `getOpt.c`, and defines `TENSORRT_BUILD_LIB` for exporting symbols to build `.libs`. This is root-project behavior; it does not specify the details of `cmake_x64_win.toolchain`. [CMakeLists.txt:41-46]()

Sources: `cmake/toolchains/cmake_aarch64-native.toolchain`, `cmake/toolchains/cmake_x86_64.toolchain`, `cmake/toolchains/cmake_x86_64_agnostic.toolchain`, `cmake/toolchains/cmake_x64_win.toolchain`, `CMakeLists.txt`

## QNX cross-compilation

### Target, SDK, and compiler selection

`cmake_qnx.toolchain` sets the target system to `QNX`, the processor to `aarch64`, and compiler targets to `gcc_ntoaarch64le` and `gcc_ntoaarch64le_cxx`. It requires both `QNX_HOST` and `QNX_TARGET` in the environment, assigns them to CMake variables, and sets `CMAKE_SYSROOT` to `QNX_TARGET`. Configuration fails if either path does not exist. [cmake/toolchains/cmake_qnx.toolchain:17-34]()

The file also requires the `CUDA` environment variable. If it matches `cuda-11.4`, the toolchain selects QNX 7.1.0 and GCC 8.3.0; otherwise it selects QNX 8.0.0 and GCC 12.2.0. These values determine `QNX_TRIPLE`, which is used to locate the cross-compilation tools. [cmake/toolchains/cmake_qnx.toolchain:36-48]()

When `USE_QCC` is set, C and C++ compilation use QNX’s `qcc` and `q++`. The toolchain marks pthread support as provided by the system library and explicitly finds the target `objcopy`, since it notes that `q++` does not automatically select the correct platform tool. Without `USE_QCC`, it selects the triple-prefixed GCC and G++ binaries. CUDA host compilation always uses the triple-prefixed cross G++. [cmake/toolchains/cmake_qnx.toolchain:50-72]()

### QNX flags, CUDA paths, and CMake integration

The toolchain defines QNX-specific flags for C, C++, and CUDA, including `_XOPEN_SOURCE=700`, `_POSIX_C_SOURCE=2`, `_QNX_SOURCE`, `QNX=1`, and `__aarch64__`. It adds `__QNX__` for QNX versions earlier than 8.0.0. It also sets `RT_LIB` to an empty string because `librt` is built into QNX. [cmake/toolchains/cmake_qnx.toolchain:92-105]()

CUDA is located through `CUDA_ROOT`, which can be populated from the environment. Configuration fails if that path does not exist; absent an explicit `CMAKE_CUDA_COMPILER`, the toolchain selects `${CUDA_ROOT}/bin/nvcc`. The initial CUDA flags are copied into `CMAKE_CUDA_FLAGS` before compiler identification, and CUDA headers and library/stub directories for `aarch64-qnx` are added to the build. `CUDART_LIB` is set to `cudart`. [cmake/toolchains/cmake_qnx.toolchain:107-137]()

The file provides CMake link-group definitions for whole-archive linking and rescan groups, with QNX-compatible linker options. Separately, the root `CMakeLists.txt` avoids `find_package(Threads)` for QNX and provides a dummy `Threads::Threads` imported interface target when needed, because QNX threading is built into `libc`. [cmake/toolchains/cmake_qnx.toolchain:79-90](), [CMakeLists.txt:78-87]()

**Diagram: QNX environment-to-compiler and CUDA configuration**

```mermaid
flowchart TD
    A["QNX_HOST"] --> B["QNX tool binaries"]
    C["QNX_TARGET"] --> D["CMAKE_SYSROOT"]
    E["CUDA environment variable"] --> F["QNX_VERSION and QNX_GCC_VERSION"]
    F --> G["QNX_TRIPLE"]
    B --> H["qcc/q++ or triple-prefixed gcc/g++"]
    G --> H
    H --> I["CMAKE_CUDA_HOST_COMPILER"]
    J["CUDA_ROOT"] --> K["CUDA_ROOT/bin/nvcc"]
    J --> L["aarch64-qnx include and lib paths"]
    I --> M["QNX aarch64 build"]
    K --> M
    D --> M
    L --> M
```

Sources: `cmake/toolchains/cmake_qnx.toolchain`

## QNX-safe and SafeCUDA

### Compiler and safety-specific configuration

`cmake_qnx_safe.toolchain` targets QNX aarch64 and requires valid `QNX_HOST` and `QNX_TARGET` environment paths, using `QNX_TARGET` as `CMAKE_SYSROOT`. Like the regular QNX toolchain, it maps `CUDA=cuda-11.4` to QNX 7.1.0/GCC 8.3.0 and other CUDA values to QNX 8.0.0/GCC 12.2.0. It selects the triple-prefixed GCC and G++ compilers and uses the triple-prefixed G++ as the CUDA host compiler. Unlike the regular QNX file, the shown safe toolchain does not branch on `USE_QCC`. [cmake/toolchains/cmake_qnx_safe.toolchain:18-52]()

Its QNX compiler flags include `-DIS_QNX_SAFE=1`, in addition to the shared QNX and aarch64 defines. It adds GCC and C++ include paths from the QNX installation, the QNX target’s system headers, and `/usr/include/aarch64-unknown-nto-qnx-safety` for TensorRT safety headers. [cmake/toolchains/cmake_qnx_safe.toolchain:67-85]()

### SafeCUDA-specific handling

The safe toolchain sets `CMAKE_TRY_COMPILE_TARGET_TYPE` to `STATIC_LIBRARY` because CMake’s compiler test normally links against `cudadevrt`, which SafeCUDA does not provide. It restricts library, include, and package searches to the target root while leaving program searches on the host. [cmake/toolchains/cmake_qnx_safe.toolchain:87-94]()

For CUDA, it locates `nvcc` under `CUDA_ROOT` and adds SafeCUDA-specific flags: `--cudadevrt=none` disables the unavailable device runtime; `-lslog2` links the QNX Slogger2 library; `--target-directory aarch64-qnx-safe` selects the safe target directory; and `-legacy-launch-seq` is included in the flag sequence. It explicitly propagates the initial CUDA flags into `CMAKE_CUDA_FLAGS` for compiler identification. [cmake/toolchains/cmake_qnx_safe.toolchain:96-118]()

The include and link paths point to `targets/aarch64-qnx-safe`. The toolchain adds `rpath-link` options for the SafeCUDA library and stubs directories and sets `CMAKE_CUDA_RUNTIME_LIBRARY` to `none`, documenting that TensorRT manages the linkage itself. [cmake/toolchains/cmake_qnx_safe.toolchain:120-136]()

**Diagram: SafeCUDA compiler checks and target paths**

```mermaid
flowchart TD
    A["cmake_qnx_safe.toolchain"] --> B["CMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY"]
    B --> C["Avoid compiler-test link against cudadevrt"]
    A --> D["CMAKE_CUDA_FLAGS_INIT"]
    D --> E["--cudadevrt=none"]
    D --> F["-lslog2"]
    D --> G["--target-directory aarch64-qnx-safe"]
    D --> H["-legacy-launch-seq"]
    I["CUDA_ROOT"] --> J["targets/aarch64-qnx-safe/include"]
    I --> K["targets/aarch64-qnx-safe/lib and stubs"]
    E --> L["SafeCUDA build"]
    F --> L
    G --> L
    H --> L
    J --> L
    K --> L
```

Sources: `cmake/toolchains/cmake_qnx_safe.toolchain`

## Root build integration and platform-dependent behavior

The root build discovers `CUDAToolkit` before product packages and reports the CUDA version. If the default CUDA architecture list was selected and CUDA is 13.0 or newer, it appends architecture 110. This means a caller-provided `CMAKE_CUDA_ARCHITECTURES` is not replaced by the default list or extended through that default-only branch. [CMakeLists.txt:24-30](), [CMakeLists.txt:89-97]()

Product package selection depends on safety mode: `BUILD_SAFE_SAMPLES` selects `TensorRT-SafeInference` when `TRT_SAFETY_INFERENCE_ONLY` is enabled and `TensorRT-Automotive` otherwise; configurations without safe samples select `TensorRT-Enterprise`. The root file then maps package product/version values back to internal `TRT_*` variables. [CMakeLists.txt:105-123]()

For QNX, the root file creates a `Threads::Threads` interface target instead of running `find_package(Threads)`. The QNX toolchain separately explains that threading is built into `libc`; together, these settings let targets use the common thread target without requiring a separate QNX thread library. [CMakeLists.txt:78-87](), [cmake/toolchains/cmake_qnx.toolchain:50-57]()

Sources: `CMakeLists.txt`, `cmake/toolchains/cmake_qnx.toolchain`

## `find_library_create_target.cmake`

The repository includes `cmake/modules/find_library_create_target.cmake`. The root build adds `cmake/modules` to `CMAKE_MODULE_PATH`, making that directory available for CMake module lookup. The supplied material does not include the helper’s contents, so its exact inputs, target-creation rules, and failure behavior cannot be specified here. [CMakeLists.txt:18-21](), [cmake/modules/find_library_create_target.cmake:1-1]()

Sources: `CMakeLists.txt`, `cmake/modules/find_library_create_target.cmake`

## `stubify.sh` and CMake stubification

The repository includes `scripts/stubify.sh`. The root CMake file includes the `Stubify` module alongside other build helpers, showing that stubification is integrated into CMake configuration. The contents of `scripts/stubify.sh` and `cmake/modules/Stubify.cmake` are not included in the supplied material, so the script’s arguments, transformations, and invocation path are not documented here. [CMakeLists.txt:148-154](), [scripts/stubify.sh:1-1]()

Sources: `CMakeLists.txt`, `scripts/stubify.sh`

## Build-target choices relevant to platform builds

The root build exposes options including `BUILD_PLUGINS`, `BUILD_PARSERS`, `BUILD_SAMPLES`, `BUILD_SAFE_SAMPLES`, `BUILD_PYTHON`, `TRT_SAFETY_INFERENCE_ONLY`, and `TRT_BUILD_TESTING`. When safety inference-only mode is enabled without safe samples, the root configuration forces `BUILD_SAFE_SAMPLES` on. In that mode it disables the enterprise OSS plugin, parser, and sample components and creates `trt_global_definitions` as an interface target. [CMakeLists.txt:48-60](), [CMakeLists.txt:156-168]()

This matters for toolchain use because platform selection and product selection are separate concerns: toolchain files configure the target platform and compiler environment, while root options and package discovery determine which TensorRT components participate in the build. [CMakeLists.txt:105-123](), [CMakeLists.txt:156-168]()

**Diagram: platform setup versus component selection**

```mermaid
flowchart LR
    A["CMake toolchain file"] --> B["Target OS and processor"]
    A --> C["C/C++/CUDA compilers"]
    A --> D["Sysroot and target CUDA paths"]
    B --> E["Root CMakeLists.txt"]
    C --> E
    D --> E
    E --> F["BUILD_PLUGINS / BUILD_PARSERS / BUILD_SAMPLES"]
    E --> G["BUILD_SAFE_SAMPLES"]
    E --> H["TRT_SAFETY_INFERENCE_ONLY"]
    G --> I["TensorRT-Automotive or TensorRT-SafeInference"]
    H --> I
    F --> J["Configured build targets"]
    I --> J
```

Sources: `CMakeLists.txt`, `cmake/toolchains/cmake_aarch64.toolchain`, `cmake/toolchains/cmake_qnx.toolchain`, `cmake/toolchains/cmake_qnx_safe.toolchain`

---

# Page: Core API

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [docker/rockylinux8.Dockerfile](docker/rockylinux8.Dockerfile)
- [docker/rockylinux9.Dockerfile](docker/rockylinux9.Dockerfile)
- [docker/ubuntu-22.04.Dockerfile](docker/ubuntu-22.04.Dockerfile)
- [docker/ubuntu-24.04-aarch64.Dockerfile](docker/ubuntu-24.04-aarch64.Dockerfile)
- [docker/ubuntu-24.04.Dockerfile](docker/ubuntu-24.04.Dockerfile)
- [docker/ubuntu-cross-aarch64.Dockerfile](docker/ubuntu-cross-aarch64.Dockerfile)
- [include/NvInfer.h](include/NvInfer.h)
- [include/NvInferImpl.h](include/NvInferImpl.h)
- [include/NvInferLegacyDims.h](include/NvInferLegacyDims.h)
- [include/NvInferPlugin.h](include/NvInferPlugin.h)
- [include/NvInferPluginUtils.h](include/NvInferPluginUtils.h)
- [include/NvInferRuntime.h](include/NvInferRuntime.h)
- [include/NvInferRuntimeBase.h](include/NvInferRuntimeBase.h)
- [include/NvInferRuntimeCommon.h](include/NvInferRuntimeCommon.h)
- [include/NvInferRuntimePlugin.h](include/NvInferRuntimePlugin.h)
- [include/NvInferVersion.h](include/NvInferVersion.h)

</details>



## Purpose and scope

This page orients readers to TensorRT’s public C++ API headers under `include/`: the `nvinfer1` namespace, API version macros, the public-API-over-implementation pattern, and the distinction between build-time and runtime entry points. The detailed network, builder, and inference APIs are covered in the child pages below. [include/NvInfer.h:18-48]()

- For network construction types, see [Network Definition](#3.1).
- For building and optimization, see [Builder and Optimization](#3.2).
- For engine runtime and inference, see [Runtime and Inference](#3.3).

Sources: [include/NvInfer.h:18-48]()

## Public header map

`NvInfer.h` is the top-level API header for TensorRT; it includes `NvInferRuntime.h` and `NvInferLegacyDims.h`. `NvInferRuntime.h` is the top-level header for the extended runtime API and includes the implementation bridge and shared runtime API headers. The resulting relationship is that the build-time-facing header also exposes runtime declarations, while runtime-only consumers can include the runtime entry point directly. [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:18-32]()

**Diagram: From API entry points to header entities**

```mermaid
flowchart LR
  Application["Application API use"] --> NvInfer["NvInfer.h"]
  Application --> RuntimeUse["Runtime-only API use"]
  RuntimeUse --> NvInferRuntime["NvInferRuntime.h"]
  NvInfer --> NvInferRuntime
  NvInfer --> LegacyDims["NvInferLegacyDims.h"]
  NvInferRuntime --> NvInferImpl["NvInferImpl.h"]
  NvInferRuntime --> RuntimeCommon["NvInferRuntimeCommon.h"]
  NvInferRuntime --> PluginBase["NvInferPluginBase.h"]
```

Sources: [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:18-32]()

| Header | Role |
|---|---|
| `NvInfer.h` | Top-level TensorRT API header; includes the runtime header and legacy dimensions header. [include/NvInfer.h:18-22]() |
| `NvInferRuntime.h` | Top-level header for the extended runtime API. [include/NvInferRuntime.h:21-32]() |
| `NvInferVersion.h` | Defines TensorRT version macros, including major, minor, patch, build, and release type. [include/NvInferVersion.h:18-43]() |
| `NvInferImpl.h` | Declares implementation-side interfaces used behind the public API classes. [include/NvInferImpl.h:225-240]() |

Sources: [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:21-32](), [include/NvInferVersion.h:18-43](), [include/NvInferImpl.h:225-240]()

## `nvinfer1` namespace

The public TensorRT API uses the `nvinfer1` namespace, described in `NvInfer.h` as the TensorRT API version 1 namespace. The header defines public API entities such as `LayerType`; `NvInferRuntime.h` declares runtime-related interfaces in the same namespace. [include/NvInfer.h:42-48](), [include/NvInfer.h:50-57](), [include/NvInferRuntime.h:33-39]()

**Diagram: API concepts mapped to code entities**

```mermaid
flowchart LR
  NetworkDefinition["Network definition"] --> Namespace["nvinfer1"]
  Namespace --> ITensor["ITensor"]
  Namespace --> ILayer["ILayer"]
  Namespace --> INetworkDefinition["INetworkDefinition"]
  Namespace --> LayerType["LayerType"]
  RuntimeInference["Runtime inference"] --> Namespace
  Namespace --> IRuntime["IRuntime"]
  Namespace --> ICudaEngine["ICudaEngine"]
  Namespace --> IExecutionContext["IExecutionContext"]
```

Sources: [include/NvInfer.h:42-57](), [include/NvInferImpl.h:56-105](), [include/NvInferImpl.h:129-150]()

The implementation header also uses versioned sub-namespaces for selected interfaces: for example, `IStreamReader` is declared under `nvinfer1::v_1_0` and exposed through an outer `nvinfer1` alias. This is part of the header’s interface organization; applications should use the public API types rather than treat implementation-side declarations as a separate application API. [include/NvInferImpl.h:116-127]()

Sources: [include/NvInferImpl.h:116-127]()

## Version macros

`NvInferVersion.h` defines the enterprise version components and maps them to the public `NV_TENSORRT_MAJOR`, `NV_TENSORRT_MINOR`, `NV_TENSORRT_PATCH`, and `NV_TENSORRT_BUILD` macros. It also defines release-type constants and `NV_TENSORRT_RELEASE_TYPE`. [include/NvInferVersion.h:18-43]()

For this source snapshot, those macros identify version 11.4.0, build 106, with the release type set to general availability. [include/NvInferVersion.h:26-43]()

Sources: [include/NvInferVersion.h:18-43]()

## Build-time and runtime API entry points

The headers provide distinct entry points for code that builds networks and code that consumes engines at runtime. `NvInfer.h` includes `NvInferRuntime.h`, while `NvInferRuntime.h` is itself identified as the top-level header for the extended runtime library. The runtime header forward-declares `IExecutionContext`, `ICudaEngine`, and other runtime-facing interfaces. [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:21-39]()

**Diagram: TensorRT API phases and named interfaces**

```mermaid
flowchart LR
  Build["Build and network definition"] --> NvInfer["NvInfer.h"]
  NvInfer --> IBuilder["IBuilder"]
  NvInfer --> IBuilderConfig["IBuilderConfig"]
  NvInfer --> INetworkDefinition["INetworkDefinition"]
  NvInfer --> ITensor["ITensor"]
  Build --> EngineArtifact["Serialized engine"]
  EngineArtifact --> Runtime["Runtime inference"] --> NvInferRuntime["NvInferRuntime.h"]
  NvInferRuntime --> IRuntime["IRuntime"]
  IRuntime --> ICudaEngine["ICudaEngine"]
  ICudaEngine --> IExecutionContext["IExecutionContext"]
```

Sources: [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:21-39](), [include/NvInferImpl.h:56-105](), [include/NvInferImpl.h:129-150]()

This separation supports choosing the runtime entry point when an application needs runtime APIs without using the network-building entry point. For details on building networks and configuring optimization, see [Builder and Optimization](#3.2); for engine loading and inference, see [Runtime and Inference](#3.3). [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:21-32]()

Sources: [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:21-32]()

## Public API over implementation

`NvInferImpl.h` describes its `apiv` declarations as methods that cross the shared-library boundary and explicitly says they must not be called directly by applications; they are called through the API classes. It declares implementation-side types such as `VRoot` and `VHostMemory`, while public headers declare the corresponding API interfaces. [include/NvInferImpl.h:225-246]()

**Diagram: Public interfaces over implementation-side entities**

```mermaid
flowchart LR
  App["Application"] --> PublicAPI["Public TensorRT API"]
  PublicAPI --> IHostMemory["IHostMemory"]
  PublicAPI --> IRuntime["IRuntime"]
  PublicAPI --> ICudaEngine["ICudaEngine"]
  PublicAPI --> IExecutionContext["IExecutionContext"]
  IHostMemory --> ImplBoundary["nvinfer1::apiv"]
  IRuntime --> ImplBoundary
  ICudaEngine --> ImplBoundary
  IExecutionContext --> ImplBoundary
  ImplBoundary --> VRoot["VRoot"]
  ImplBoundary --> VHostMemory["VHostMemory"]
```

Sources: [include/NvInferImpl.h:225-246](), [include/NvInferRuntime.h:42-59](), [include/NvInferRuntime.h:149-169]()

`NvInferRuntime.h` includes `NvInferImpl.h` as part of the runtime header surface, but application-facing use is through the public API classes. The implementation bridge is an architectural boundary, not an alternate API entry point. [include/NvInferRuntime.h:21-32](), [include/NvInferImpl.h:225-230]()

Sources: [include/NvInferRuntime.h:21-32](), [include/NvInferImpl.h:225-230]()

## Child pages

- [Network Definition](#3.1) — `ITensor`, `ILayer`, `INetworkDefinition`, tensor and dimension types, and dynamic dimensions.
- [Builder and Optimization](#3.2) — `IBuilder`, `IBuilderConfig`, optimization profiles, precision configuration, and ONNX parser interfaces.
- [Runtime and Inference](#3.3) — `IRuntime`, `ICudaEngine`, `IExecutionContext`, engine serialization, and inference execution.

Sources: [include/NvInfer.h:172-176](), [include/NvInferImpl.h:56-105](), [include/NvInferImpl.h:129-150]()

---

# Page: Network Definition

# Network Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/NvInfer.h](include/NvInfer.h)
- [include/NvInferImpl.h](include/NvInferImpl.h)
- [include/NvInferLegacyDims.h](include/NvInferLegacyDims.h)
- [include/NvInferPlugin.h](include/NvInferPlugin.h)
- [include/NvInferPluginUtils.h](include/NvInferPluginUtils.h)
- [include/NvInferRuntime.h](include/NvInferRuntime.h)
- [include/NvInferRuntimeBase.h](include/NvInferRuntimeBase.h)
- [include/NvInferRuntimeCommon.h](include/NvInferRuntimeCommon.h)
- [include/NvInferRuntimePlugin.h](include/NvInferRuntimePlugin.h)

</details>



## Purpose and scope

This page describes the public TensorRT network-definition concepts visible in the supplied API headers: `ITensor`, `ILayer` and layer types, `INetworkDefinition`, `DataType`, dimensions and legacy dimension helpers, weights, and shape-related terminology. The available excerpts include the start of `NvInfer.h`, runtime type definitions, and legacy dimension declarations; they do not include the full method declarations for `ITensor`, `ILayer`, or `INetworkDefinition`. Accordingly, details that depend on those omitted declarations are not inferred here. [include/NvInfer.h:172-177]()[include/NvInferImpl.h:56-105]()[include/NvInferLegacyDims.h:25-37]()

Sources: [include/NvInfer.h:172-177]()[include/NvInferImpl.h:56-105]()[include/NvInferLegacyDims.h:25-37]()

## Network Definition Overview

TensorRT’s API places network-definition types in the `nvinfer1` namespace. The top-level `NvInfer.h` header includes `NvInferLegacyDims.h` and `NvInferRuntime.h`; `INetworkDefinition` and `ITensor` are among the interfaces forward-declared in `NvInferImpl.h`. The `ITensor` documentation identifies it as a tensor in a network definition and points to `INetworkDefinition::removeTensor()` for removing one. [include/NvInfer.h:18-22]()[include/NvInfer.h:43-48]()[include/NvInfer.h:172-177]()[include/NvInferImpl.h:86-105]()[include/NvInferImpl.h:149-150]()

**Diagram: Network-definition concepts and their API declarations**

```mermaid
graph TD
    App["Application code"] --> NvInfer["NvInfer.h"]
    NvInfer --> Network["nvinfer1::INetworkDefinition"]
    NvInfer --> Tensor["nvinfer1::ITensor"]
    NvInfer --> LegacyDims["NvInferLegacyDims.h"]
    Network --> Tensor
    Tensor --> Dims["Dims"]
    LayerType["nvinfer1::LayerType"] --> Layer["nvinfer1::ILayer"]
    Layer --> Tensor
```

Sources: [include/NvInfer.h:18-22]()[include/NvInfer.h:43-57]()[include/NvInfer.h:172-177]()[include/NvInferImpl.h:86-105]()[include/NvInferImpl.h:149-150]()

## Core Components

### `ITensor` — Network Data Representation

`ITensor` is documented as a tensor in a network definition. The available excerpt does not show its member declarations, so it does not establish the exact signatures or behavior of methods for querying dimensions, setting a name, or identifying network inputs and outputs. `NvInferImpl.h` forward-declares `ITensor`, while `NvInfer.h` begins its class documentation and specifies that `INetworkDefinition::removeTensor()` is the mechanism to remove a tensor from a network definition. [include/NvInfer.h:172-177]()[include/NvInferImpl.h:149-150]()

Tensor data types are represented by `nvinfer1::DataType`, described as the type of weights and tensors. The visible enumerators include floating-point, integer, boolean, and low-bit formats; the supplied excerpt shows `kFLOAT`, `kHALF`, `kINT8`, `kINT32`, `kBOOL`, `kUINT8`, `kFP8`, `kBF16`, `kINT64`, `kINT4`, and `kFP4`. [include/NvInferRuntimeBase.h:145-196]()

Sources: [include/NvInfer.h:172-177]()[include/NvInferImpl.h:149-150]()[include/NvInferRuntimeBase.h:145-196]()

### `ILayer` and Layer Subclasses

`ILayer` is forward-declared in `NvInferImpl.h`. The same header forward-declares layer interfaces including `IActivationLayer`, `IConvolutionLayer`, `IElementWiseLayer`, `IMatrixMultiplyLayer`, `IPluginLayer`, `IPluginV2Layer`, `IPluginV3Layer`, `IQuantizeLayer`, and `IShapeLayer`. These declarations identify API entities but do not, in the available excerpt, show their method sets or inheritance definitions. [include/NvInferImpl.h:56-105]()[include/NvInferImpl.h:129-150]()

`LayerType` is an enumeration of layer type values, and its documentation identifies `ILayer::getType()` as the associated query. The visible values cover convolution, activation, pooling, tensor manipulation, control flow, quantization, plugins, attention-related operations, and other layer categories. [include/NvInfer.h:50-57]()[include/NvInfer.h:57-116]()

**Diagram: Layer type names mapped to API entities**

```mermaid
graph LR
    LayerType["LayerType"] --> ConvType["kCONVOLUTION"]
    LayerType --> ActType["kACTIVATION"]
    LayerType --> PluginType["kPLUGIN"]
    LayerType --> PluginV2Type["kPLUGIN_V2"]
    LayerType --> PluginV3Type["kPLUGIN_V3"]
    LayerType --> ShapeType["kSHAPE"]
    ConvType --> ConvLayer["IConvolutionLayer"]
    ActType --> ActLayer["IActivationLayer"]
    PluginV2Type --> PluginV2Layer["IPluginV2Layer"]
    PluginV3Type --> PluginV3Layer["IPluginV3Layer"]
    ShapeType --> ShapeLayer["IShapeLayer"]
    ConvLayer --> BaseLayer["ILayer"]
    ActLayer --> BaseLayer
    PluginV2Layer --> BaseLayer
    PluginV3Layer --> BaseLayer
    ShapeLayer --> BaseLayer
```

Sources: [include/NvInfer.h:50-57]()[include/NvInfer.h:57-116]()[include/NvInferImpl.h:56-105]()[include/NvInferImpl.h:129-150]()

### `INetworkDefinition`

`INetworkDefinition` is forward-declared in `NvInferImpl.h`. The visible `ITensor` documentation references `INetworkDefinition::removeTensor()`, establishing that the network-definition interface includes a tensor-removal operation. The supplied excerpts do not show the interface’s other methods, layer-creation functions, input/output registration functions, or network creation flags, so those details are not specified here. [include/NvInferImpl.h:86-105]()[include/NvInfer.h:172-177]()

Sources: [include/NvInferImpl.h:86-105]()[include/NvInfer.h:172-177]()

## Layer Types and Categories

`LayerType` is declared as `enum class LayerType : int32_t`. Its visible enumerators are stable named identifiers in the public header; the header also specializes `impl::EnumMaxImpl<LayerType>` with the exclusive bound `57`. [include/NvInfer.h:51-57]()[include/NvInfer.h:57-116]()[include/NvInfer.h:118-127]()

| Category | Visible `LayerType` values |
|---|---|
| Neural-network operations | `kCONVOLUTION`, `kACTIVATION`, `kPOOLING`, `kDECONVOLUTION`, `kNORMALIZATION` [include/NvInfer.h:57-65]()[include/NvInfer.h:102-105]() |
| Tensor and indexing operations | `kCONCATENATION`, `kSHUFFLE`, `kSLICE`, `kGATHER`, `kSCATTER`, `kSQUEEZE`, `kUNSQUEEZE` [include/NvInfer.h:66-75]()[include/NvInfer.h:96-97]()[include/NvInfer.h:105-108]() |
| Arithmetic and reductions | `kELEMENTWISE`, `kUNARY`, `kREDUCE`, `kTOPK`, `kMATRIX_MULTIPLY`, `kEINSUM`, `kCUMULATIVE` [include/NvInfer.h:69-75]()[include/NvInfer.h:97-98]()[include/NvInfer.h:107-109]() |
| Shape and control flow | `kSHAPE`, `kTRIP_LIMIT`, `kRECURRENCE`, `kITERATOR`, `kLOOP_OUTPUT`, `kCONDITION`, `kCONDITIONAL_INPUT`, `kCONDITIONAL_OUTPUT` [include/NvInfer.h:81-89]()[include/NvInfer.h:93-96]() |
| Quantization and conversion | `kCAST`, `kQUANTIZE`, `kDEQUANTIZE`, `kDYNAMIC_QUANTIZE` [include/NvInfer.h:59-61]()[include/NvInfer.h:91-92]()[include/NvInfer.h:108-110]() |
| Plugin layers | `kPLUGIN`, `kPLUGIN_V2`, `kPLUGIN_V3` [include/NvInfer.h:67-81]()[include/NvInfer.h:103-106]() |
| Other visible operations | `kNMS`, `kNON_ZERO`, `kGRID_SAMPLE`, `kATTENTION_INPUT`, `kATTENTION_OUTPUT`, `kROTARY_EMBEDDING`, `kKVCACHE_UPDATE`, `kMOE`, `kDIST_COLLECTIVE` [include/NvInfer.h:99-116]() |

`LayerType` documents the type values of layer classes and points to `ILayer::getType()`; the detailed `ILayer` method declaration is not present in the supplied excerpt. [include/NvInfer.h:50-57]()

Sources: [include/NvInfer.h:50-57]()[include/NvInfer.h:57-127]()

## Network Construction Workflow

The supplied headers establish the relevant API entities—`INetworkDefinition`, `ITensor`, `ILayer`, and layer subclasses—but do not provide the method declarations needed to document a complete construction sequence, such as adding inputs, creating layers, connecting tensors, or marking outputs. `INetworkDefinition::removeTensor()` is the one network operation explicitly referenced by the visible `ITensor` documentation. [include/NvInfer.h:172-177]()[include/NvInferImpl.h:56-105]()

**Diagram: API entity relationships visible in the supplied declarations**

```mermaid
flowchart TD
    App["Application"] --> Network["INetworkDefinition"]
    Network --> Tensor["ITensor"]
    Network --> Layer["ILayer"]
    Layer --> LayerType["LayerType"]
    Layer --> OutputTensor["ITensor"]
    Network --> RemoveTensor["removeTensor()"]
    RemoveTensor --> Tensor
```

Sources: [include/NvInfer.h:50-57]()[include/NvInfer.h:172-177]()[include/NvInferImpl.h:86-105]()[include/NvInferImpl.h:149-150]()

## Tensor Management

### Tensor Properties and Metadata

`DataType` identifies the type of weights and tensors. The visible documentation distinguishes “activation datatypes” from `kBOOL`, `kINT32`, and `kINT64`; it also documents `kUINT8` conversion constraints, including that conversions are supported only between `kUINT8` and `{kFLOAT, kHALF}` and are not supported between `kUINT8` and `{kINT8, kINT32, kBOOL}`. [include/NvInferRuntimeBase.h:145-179]()

The `Weights` structure contains a `DataType type`, a `void const* values` pointer to a contiguous array, and an `int64_t count`. Its documentation states that the referenced weight data must be preserved until engine building completes. It also describes a supported build-time placeholder case: positive `count` with null `values` for certain convolution, deconvolution, and scale weights when using the documented refit and weight-stripping build flags. [include/NvInferRuntime.h:106-137]()

Sources: [include/NvInferRuntimeBase.h:145-179]()[include/NvInferRuntime.h:106-137]()

### Shape Tensors vs Execution Tensors

The visible `LayerType` enumeration includes `kSHAPE`, and `NvInferImpl.h` forward-declares `IShapeLayer`. The supplied excerpts do not contain `ITensor::isShapeTensor()` or `ITensor::isExecutionTensor()` declarations or documentation. Therefore they do not establish the precise API rules for distinguishing shape tensors from execution tensors, or the data-flow behavior associated with either category. [include/NvInfer.h:81-84]()[include/NvInferImpl.h:129-150]()

Sources: [include/NvInfer.h:81-84]()[include/NvInferImpl.h:129-150]()

## Dimensions and Data Types

### `DataType`

`DataType` is an `int32_t`-backed enum describing tensor and weight types. In the visible portion, values range from `kFLOAT` through `kFP4`, including floating-point types (`kHALF`, `kFP8`, `kBF16`, `kFP4`), integer types (`kINT8`, `kINT32`, `kUINT8`, `kINT64`, `kINT4`), and `kBOOL`. The excerpt ends at `kFP4`, so this list is limited to the enumerators shown there. [include/NvInferRuntimeBase.h:145-198]()

Sources: [include/NvInferRuntimeBase.h:145-198]()

### `Dims` and legacy dimensions

`NvInferLegacyDims.h` declares legacy dimension types described as using channel semantics in their names. It includes `Dims2`, `DimsHW`, `Dims3`, and `Dims4`; the derived classes set `nbDims` and populate the corresponding entries in `d`. `DimsHW` supplies `h()` and `w()` accessors that refer to `d[0]` and `d[1]`. [include/NvInferLegacyDims.h:25-37]()[include/NvInferLegacyDims.h:39-71]()[include/NvInferLegacyDims.h:73-139]()[include/NvInferLegacyDims.h:141-202]()

`NvInfer.h` includes `NvInferLegacyDims.h`, making the legacy dimension declarations available through the top-level API header. The base `Dims` declaration is not included in the supplied excerpt, so its capacity, member definitions, and general dimension semantics are not described here. [include/NvInfer.h:18-22]()[include/NvInferLegacyDims.h:21-29]()

**Diagram: Legacy dimension types and indexed storage**

```mermaid
classDiagram
    class Dims
    class Dims2 {
        nbDims = 2
        d[0]
        d[1]
    }
    class DimsHW {
        h() -> d[0]
        w() -> d[1]
    }
    class Dims3 {
        nbDims = 3
        d[2]
    }
    class Dims4 {
        nbDims = 4
        d[3]
    }
    Dims <|-- Dims2
    Dims2 <|-- DimsHW
    Dims2 <|-- Dims3
    Dims3 <|-- Dims4
```

Sources: [include/NvInferLegacyDims.h:39-71]()[include/NvInferLegacyDims.h:73-139]()[include/NvInferLegacyDims.h:141-202]()

Sources: [include/NvInfer.h:18-22]()[include/NvInferLegacyDims.h:25-37]()[include/NvInferLegacyDims.h:39-202]()

## Dynamic Dimensions

The supplied excerpts do not show the `ITensor` dimension-accessor declarations, network creation flags, or optimization-profile interfaces needed to document dynamic-dimension configuration and runtime shape constraints. `NvInferImpl.h` does forward-declare `IOptimizationProfile`, but the available lines provide no profile methods or behavior. [include/NvInferImpl.h:86-105]()

Sources: [include/NvInferImpl.h:86-105]()

---

# Page: Builder and Optimization

# Builder and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [include/NvInfer.h](include/NvInfer.h)
- [include/NvInferImpl.h](include/NvInferImpl.h)
- [include/NvInferLegacyDims.h](include/NvInferLegacyDims.h)
- [include/NvInferPlugin.h](include/NvInferPlugin.h)
- [include/NvInferPluginUtils.h](include/NvInferPluginUtils.h)
- [include/NvInferRuntime.h](include/NvInferRuntime.h)
- [include/NvInferRuntimeCommon.h](include/NvInferRuntimeCommon.h)
- [include/NvInferRuntimePlugin.h](include/NvInferRuntimePlugin.h)
- [include/NvOnnxConfig.h](include/NvOnnxConfig.h)
- [include/NvOnnxParser.h](include/NvOnnxParser.h)
- [python/docstrings/parsers/pyOnnxDoc.h](python/docstrings/parsers/pyOnnxDoc.h)

</details>



## Purpose and scope

This page describes the build-time API surface visible in the supplied TensorRT headers: how `IBuilder`, `IBuilderConfig`, and `IOptimizationProfile` fit into the public API; how ONNX parsing exposes models and parser options; and what `NvOnnxConfig.h` configures. The supplied excerpts forward-declare the builder interfaces but do not include their method definitions, so this page does not infer method signatures or detailed build behavior not shown in those excerpts. [include/NvInferImpl.h:56-99](), [include/NvOnnxParser.h:81-113](), [include/NvOnnxConfig.h:23-46]()

Sources: [include/NvInferImpl.h:56-99](), [include/NvOnnxParser.h:81-113](), [include/NvOnnxConfig.h:23-46]()

## Builder API in the public interface

`IBuilder`, `IBuilderConfig`, and `IOptimizationProfile` are declared in the `nvinfer1` namespace through `NvInferImpl.h`. In the supplied excerpt, these are forward declarations: the file establishes that the types are part of the public API, but does not show their member functions. `NvInfer.h` is the top-level TensorRT API header and includes `NvInferRuntime.h`; `NvInferRuntime.h` in turn includes `NvInferImpl.h`. [include/NvInferImpl.h:56-60](), [include/NvInferImpl.h:93-99](), [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:21-32]()

The interface declarations place the builder alongside network-definition and runtime types: `INetworkDefinition`, `ICudaEngine`, `IExecutionContext`, and `IOptimizationProfile` are all declared in `nvinfer1`. This gives the code-level boundary between network construction, building, and inference, without specifying the builder call sequence or configuration methods in the excerpt. [include/NvInferImpl.h:56-99](), [include/NvInferImpl.h:129-149]()

| Code entity | What the supplied header establishes |
|---|---|
| `nvinfer1::IBuilder` | A declared TensorRT API interface. Its members are not shown in the supplied excerpt. [include/NvInferImpl.h:56-60]() |
| `nvinfer1::IBuilderConfig` | A declared TensorRT API interface. Its members are not shown in the supplied excerpt. [include/NvInferImpl.h:56-60]() |
| `nvinfer1::IOptimizationProfile` | A declared TensorRT API interface. Its members are not shown in the supplied excerpt. [include/NvInferImpl.h:93-99]() |
| `nvinfer1::INetworkDefinition` | The network-definition interface is declared in the same API namespace. [include/NvInferImpl.h:91-94]() |
| `nvinfer1::ICudaEngine` | The engine interface is declared in the same API namespace. [include/NvInferImpl.h:62-65]() |

Sources: [include/NvInferImpl.h:56-99]()

### Builder-related names and code entities

This diagram maps the build workflow terms to the names that can be located in the supplied headers. It shows API relationships at the declaration level, not a method-call sequence. [include/NvInferImpl.h:56-99](), [include/NvInferImpl.h:129-149]()

**Diagram: Builder concepts mapped to TensorRT declarations**

```mermaid
flowchart LR
    Network["Network definition"] --> INetworkDefinition["INetworkDefinition"]
    Builder["Builder"] --> IBuilder["IBuilder"]
    Configuration["Builder configuration"] --> IBuilderConfig["IBuilderConfig"]
    Profiles["Optimization profiles"] --> IOptimizationProfile["IOptimizationProfile"]
    BuildOutput["Engine"] --> ICudaEngine["ICudaEngine"]
    INetworkDefinition --> Builder
    IBuilderConfig --> Builder
    IOptimizationProfile --> Builder
    Builder --> ICudaEngine
```

Sources: [include/NvInferImpl.h:56-99](), [include/NvInferImpl.h:129-149]()

## Optimization profiles and dynamic-shape configuration

`IOptimizationProfile` is declared in `NvInferImpl.h` alongside `IBuilder` and `IBuilderConfig`. The supplied excerpt does not show profile methods, profile selectors, or how profiles are attached to a builder configuration; consequently, it supports identifying the interface and its build-time context, but not documenting profile bounds or validation rules. [include/NvInferImpl.h:56-60](), [include/NvInferImpl.h:93-99]()

The same implementation header declares `OptProfileSelector` as an enum type, but the excerpt does not show its enumerators or how it is used. Any details about minimum, optimum, or maximum dimensions therefore require definitions beyond the provided contents. [include/NvInferImpl.h:172-189]()

| Profile-related entity | Available information |
|---|---|
| `IOptimizationProfile` | Forward-declared as a `nvinfer1` API interface. [include/NvInferImpl.h:93-99]() |
| `OptProfileSelector` | Forward-declared as an enum type; enumerators are not shown. [include/NvInferImpl.h:183-189]() |
| `IBuilderConfig` | Forward-declared; profile attachment and configuration methods are not shown. [include/NvInferImpl.h:56-60]() |

Sources: [include/NvInferImpl.h:56-60](), [include/NvInferImpl.h:93-99](), [include/NvInferImpl.h:183-189]()

## Precision and strong-typing context

The implementation header declares `BuilderFlag` and the `BuilderFlags` bitmask alias. This establishes that builder flags are part of the public API vocabulary, but the supplied excerpt does not include the `BuilderFlag` enumerators or the `IBuilderConfig` methods for setting them. It therefore does not support enumerating precision flags or describing their precise effects. [include/NvInferImpl.h:167-177](), [include/NvInferImpl.h:218-223]()

The public header excerpt does enumerate `LayerType` values, including quantize and dequantize layers, and its top-level API documentation identifies `nvinfer1` as the TensorRT API namespace. These declarations show that quantization-related layer types exist in the API, but do not define builder precision behavior or strong-typing rules. [include/NvInfer.h:24-47](), [include/NvInfer.h:57-105]()

| API symbol | What can be established from the supplied excerpt |
|---|---|
| `BuilderFlag` | Declared as an enum type; its values are not shown. [include/NvInferImpl.h:167-177]() |
| `BuilderFlags` | Declared as a `uint32_t` bitmask type. [include/NvInferImpl.h:218-223]() |
| `IBuilderConfig` | Declared as an interface; flag-setting methods are not shown. [include/NvInferImpl.h:56-60]() |
| `LayerType::kQUANTIZE`, `LayerType::kDEQUANTIZE` | Present in the `LayerType` enum. [include/NvInfer.h:91-105]() |

Sources: [include/NvInferImpl.h:56-60](), [include/NvInferImpl.h:167-177](), [include/NvInferImpl.h:218-223](), [include/NvInfer.h:91-105]()

## ONNX parser interface

`NvOnnxParser.h` defines the ONNX parser API in the `nvonnxparser` namespace. It includes `NvInfer.h`, so the parser interface is connected to TensorRT’s network-definition API. The header defines parser version macros and the `NV_ONNX_PARSER_VERSION` value. [include/NvOnnxParser.h:18-42]()

The parser API includes `IParserError`, which exposes an error code, description, source location, and ONNX node information. `IParser` is described as the interface for parsing ONNX models into a TensorRT network definition. The excerpt also warns that a graph output with the same name as a graph input is renamed by prepending `__`. [include/NvOnnxParser.h:122-177](), [include/NvOnnxParser.h:181-197]()

### Parser flags

`OnnxParserFlags` is a `uint32_t` bitmask for one or more `OnnxParserFlag` values. In the supplied definition, the flags describe parser behavior for native InstanceNormalization handling, UINT8 and asymmetric quantization for DLA, DLA capability reporting, plugin override behavior, and DLA-oriented graph adjustments. The DLA capability-reporting flag requires a valid `IBuilderConfig` to be supplied to the parser through `setBuilderConfig()`. [include/NvOnnxParser.h:81-113]()

| Flag | Documented purpose and default |
|---|---|
| `kNATIVE_INSTANCENORM` | Prefer TensorRT’s native layer implementation over the plugin implementation for InstanceNormalization. It is on by default and is required for version-compatible or hardware-compatible engines. [include/NvOnnxParser.h:90-96]() |
| `kENABLE_UINT8_AND_ASYMMETRIC_QUANTIZATION_DLA` | Enables UINT8 quantization and non-zero zero points in Quantize and Dequantize nodes. It is off by default; the resulting engine must target DLA version 3.16 or later. [include/NvOnnxParser.h:97-100]() |
| `kREPORT_CAPABILITY_DLA` | Validates nodes for DLA support and makes `isSubGraphSupported()` report DLA capability. It is off by default and requires a valid builder configuration set on the parser. [include/NvOnnxParser.h:101-105]() |
| `kENABLE_PLUGIN_OVERRIDE` | Allows a loaded plugin whose name matches an ONNX operator type to override the default ONNX implementation, including when the plugin namespace attribute is absent. It is off by default. [include/NvOnnxParser.h:106-110]() |
| `kADJUST_FOR_DLA` | Allows opportunistic rewriting or modification of layers to make them more suitable for DLA. [include/NvOnnxParser.h:111-112]() |

Sources: [include/NvOnnxParser.h:81-119]()

### Parser-to-network data flow

At the interface level, `IParser` converts an ONNX model into a TensorRT network definition. Parser flags modify parsing behavior; where DLA capability reporting is enabled, the parser also requires an `IBuilderConfig`. The supplied excerpt does not show the implementations or all `IParser` methods, so the diagram represents only these documented relationships. [include/NvOnnxParser.h:90-113](), [include/NvOnnxParser.h:181-197]()

**Diagram: ONNX parser names mapped to TensorRT API entities**

```mermaid
flowchart LR
    ONNXModel["Serialized ONNX model"] --> IParser["nvonnxparser::IParser"]
    ParserOptions["Parser options"] --> OnnxParserFlag["OnnxParserFlag"]
    OnnxParserFlag --> OnnxParserFlags["OnnxParserFlags"]
    IParser --> Network["TensorRT network definition"]
    Network --> INetworkDefinition["nvinfer1::INetworkDefinition"]
    IBuilderConfig["nvinfer1::IBuilderConfig"] --> DLAReport["DLA capability reporting"]
    DLAReport --> IParser
    IParser --> IParserError["nvonnxparser::IParserError"]
```

Sources: [include/NvOnnxParser.h:81-113](), [include/NvOnnxParser.h:122-197](), [include/NvInferImpl.h:56-60](), [include/NvInferImpl.h:91-94]()

## ONNX parser errors and refitting

`IParserError` provides structured diagnostics: `code()`, `desc()`, `file()`, `line()`, and `func()` identify the error and source location; `node()` and `nodeName()` identify the ONNX node; `nodeOperator()` identifies its operator; and `localFunctionStack()` plus `localFunctionStackSize()` expose local-function context. The `ErrorCode` enum includes general parsing failures and unsupported graph, node, attribute, input, datatype, dynamic-shape, and shape cases, as well as `kREFIT_FAILED`. [include/NvOnnxParser.h:51-79](), [include/NvOnnxParser.h:122-177]()

The header forward-declares `IRefitterObserver` before the `IParser` declaration. The supplied excerpt does not show the `IParserRefitter` interface or its methods, so no further refitter workflow or callback behavior can be established here. [include/NvOnnxParser.h:179-191]()

| Diagnostic field or code | Meaning documented by the header |
|---|---|
| `IParserError::code()` | Returns an `ErrorCode`. [include/NvOnnxParser.h:127-137]() |
| `IParserError::node()` / `nodeName()` | Identifies the ONNX model node by index and name. [include/NvOnnxParser.h:151-157]() |
| `IParserError::nodeOperator()` | Returns the ONNX node operator name. [include/NvOnnxParser.h:159-161]() |
| `IParserError::localFunctionStack()` | Returns the local-function names in the stack at the error location. [include/NvOnnxParser.h:163-173]() |
| `ErrorCode::kREFIT_FAILED` | A parser/refitter error code. [include/NvOnnxParser.h:51-72]() |
| `IRefitterObserver` | Forward-declared; associated methods and behavior are not shown. [include/NvOnnxParser.h:179-180]() |

Sources: [include/NvOnnxParser.h:51-79](), [include/NvOnnxParser.h:122-180]()

## `NvOnnxConfig.h`

`NvOnnxConfig.h` defines `nvonnxparser::IOnnxConfig`, described as the ONNX parser configuration manager, and declares `createONNXConfig()` as its factory function. The configuration interface covers model data type, ONNX model filename, verbosity, text representations of the network, and whether layer information is printed. [include/NvOnnxConfig.h:23-49](), [include/NvOnnxConfig.h:58-74](), [include/NvOnnxConfig.h:99-128](), [include/NvOnnxConfig.h:131-192](), [include/NvOnnxConfig.h:194-198]()

The model dtype interface accepts and returns `nvinfer1::DataType`; the header documents float as the default and describes half-precision and INT8 options. `IOnnxConfig::Verbosity` is an `int32_t` alias, with methods to get, increment, reduce, or set the verbosity level. [include/NvOnnxConfig.h:50-75](), [include/NvOnnxConfig.h:99-128]()

| Concern | `IOnnxConfig` methods |
|---|---|
| Model type | `setModelDtype()` and `getModelDtype()`. [include/NvOnnxConfig.h:58-75]() |
| ONNX model path | `setModelFileName()` and `getModelFileName()`. [include/NvOnnxConfig.h:77-96]() |
| Verbosity | `getVerbosityLevel()`, `addVerbosity()`, `reduceVerbosity()`, and `setVerbosityLevel()`. [include/NvOnnxConfig.h:99-128]() |
| Text network output | `setTextFileName()` / `getTextFileName()` and `setFullTextFileName()` / `getFullTextFileName()`. The latter pair is documented as including weights. [include/NvOnnxConfig.h:131-174]() |
| Layer information | `setPrintLayerInfo()` and `getPrintLayerInfo()`. [include/NvOnnxConfig.h:176-190]() |
| Factory | `createONNXConfig()`. [include/NvOnnxConfig.h:194-198]() |

Sources: [include/NvOnnxConfig.h:43-49](), [include/NvOnnxConfig.h:50-75](), [include/NvOnnxConfig.h:77-96](), [include/NvOnnxConfig.h:99-128](), [include/NvOnnxConfig.h:131-198]()

## Public API boundary

`NvInferImpl.h` documents that its implementation definitions represent API methods crossing the shared-library boundary and must not be called directly by applications; applications should call through the API classes. `NvInferRuntime.h` includes this header as part of the runtime API, while `NvInfer.h` is the top-level TensorRT API header and includes `NvInferRuntime.h`. [include/NvInferImpl.h:225-231](), [include/NvInferRuntime.h:21-32](), [include/NvInfer.h:18-22](), [include/NvInfer.h:36-40]()

**Diagram: Header path from application-facing TensorRT API to builder declarations**

```mermaid
flowchart TD
    Application["Application"] --> NvInfer["NvInfer.h"]
    NvInfer --> NvInferRuntime["NvInferRuntime.h"]
    NvInferRuntime --> NvInferImpl["NvInferImpl.h"]
    NvInferImpl --> IBuilder["IBuilder declaration"]
    NvInferImpl --> IBuilderConfig["IBuilderConfig declaration"]
    NvInferImpl --> IOptimizationProfile["IOptimizationProfile declaration"]
    NvInferImpl --> Boundary["API methods cross shared-library boundary"]
```

Sources: [include/NvInfer.h:18-22](), [include/NvInfer.h:36-40](), [include/NvInferRuntime.h:21-32](), [include/NvInferImpl.h:56-99](), [include/NvInferImpl.h:225-231]()

---

# Page: Runtime and Inference

# Runtime and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/NvInfer.h](include/NvInfer.h)
- [include/NvInferImpl.h](include/NvInferImpl.h)
- [include/NvInferLegacyDims.h](include/NvInferLegacyDims.h)
- [include/NvInferPlugin.h](include/NvInferPlugin.h)
- [include/NvInferPluginUtils.h](include/NvInferPluginUtils.h)
- [include/NvInferRuntime.h](include/NvInferRuntime.h)
- [include/NvInferRuntimeCommon.h](include/NvInferRuntimeCommon.h)
- [include/NvInferRuntimePlugin.h](include/NvInferRuntimePlugin.h)
- [samples/common/buffers.h](samples/common/buffers.h)
- [samples/common/common.h](samples/common/common.h)

</details>



## Purpose and scope

This page describes the TensorRT runtime API surface visible in the supplied headers: the roles of `IRuntime`, `ICudaEngine`, and `IExecutionContext`; runtime engine capabilities; the public-interface boundary; and sample-side buffer utilities. The supplied file excerpts establish only declarations and selected documentation, so details of serialization, `enqueueV3`, weight streaming, stream readers/writers, and `sampleEngines`/`sampleInference` implementations are limited to what those excerpts support. [include/NvInferRuntime.h:21-39](), [include/NvInferRuntime.h:61-97](), [include/NvInferImpl.h:116-139]()

Sources: [include/NvInferRuntime.h:21-39](), [include/NvInferRuntime.h:61-97](), [include/NvInferImpl.h:116-139]()

## Runtime Architecture Overview

TensorRT exposes runtime objects in the `nvinfer1` namespace. `NvInferRuntime.h` is the top-level header for the extended runtime library and includes the implementation-boundary declarations, plugin base declarations, and runtime-common declarations. The header forward-declares `IExecutionContext` and `ICudaEngine`; `NvInferImpl.h` also forward-declares `IRuntime` and `IHostMemory`. These declarations identify the API entities, but do not by themselves specify their complete lifecycle or method behavior. [include/NvInferRuntime.h:21-39](), [include/NvInferImpl.h:74-80](), [include/NvInferImpl.h:135-139]()

### Diagram: Runtime API names mapped to header entities

```mermaid
graph LR
    NvInferRuntime["NvInferRuntime.h"]
    nvinfer1["nvinfer1"]
    IRuntime["IRuntime"]
    ICudaEngine["ICudaEngine"]
    IExecutionContext["IExecutionContext"]
    IHostMemory["IHostMemory"]
    IStreamReader["IStreamReader"]
    IStreamWriter["IStreamWriter"]
    IStreamReaderV2["IStreamReaderV2"]

    NvInferRuntime --> nvinfer1
    nvinfer1 --> IRuntime
    nvinfer1 --> ICudaEngine
    nvinfer1 --> IExecutionContext
    nvinfer1 --> IHostMemory
    nvinfer1 --> IStreamReader
    nvinfer1 --> IStreamWriter
    nvinfer1 --> IStreamReaderV2
```

Sources: [include/NvInferRuntime.h:33-39](), [include/NvInferImpl.h:116-127](), [include/NvInferImpl.h:135-139]()

The runtime interfaces are not intended to be copied or moved by applications. `INoCopy`, the base class for TensorRT interfaces implemented by the TensorRT libraries, deletes copy and move construction and assignment; its documentation says such objects should be manipulated through pointers. [include/NvInferRuntime.h:41-59]()

Sources: [include/NvInferRuntime.h:41-59]()

## Runtime and Engine Management

### Runtime, engine, and execution context

The public declarations distinguish the runtime, engine, and execution-context entities. `NvInferRuntime.h` forward-declares `ICudaEngine` and `IExecutionContext`, while `NvInferImpl.h` declares `IRuntime`. The provided excerpts do not show the definitions of their creation, deserialization, or execution methods; consequently, method-level sequencing and preconditions cannot be established from these excerpts alone. [include/NvInferRuntime.h:33-39](), [include/NvInferImpl.h:135-139]()

A conceptual mapping of these names is:

| API entity | What the supplied excerpt establishes |
|---|---|
| `IRuntime` | Declared in the runtime API namespace. [include/NvInferImpl.h:135-139]() |
| `ICudaEngine` | Forward-declared for use by runtime interfaces. [include/NvInferRuntime.h:33-39]() |
| `IExecutionContext` | Forward-declared for use by runtime interfaces. [include/NvInferRuntime.h:33-39]() |
| `IHostMemory` | Declared as a TensorRT-owned host-memory interface; its visible methods expose data, byte size, and data type. [include/NvInferRuntime.h:140-171]() |

Sources: [include/NvInferRuntime.h:33-39](), [include/NvInferRuntime.h:140-171](), [include/NvInferImpl.h:135-139]()

### Serialization, deserialization, and memory objects

`IHostMemory` represents memory allocated and owned by the TensorRT library. Its `data()`, `size()`, and `type()` accessors delegate to the implementation object. The excerpt documents that the memory is deallocated when the object’s `destroy` method is called. This makes `IHostMemory` relevant to serialized data handling, but the supplied lines do not show engine serialization or deserialization methods, so their signatures and data flow cannot be documented here. [include/NvInferRuntime.h:140-171]()

Sources: [include/NvInferRuntime.h:140-171]()

### Stream reader and writer declarations

`NvInferImpl.h` aliases versioned `v_1_0` declarations into the `nvinfer1` namespace for `IStreamReader`, `IStreamWriter`, and `IStreamReaderV2`. Their presence identifies stream-oriented API types, but the supplied excerpt does not show their methods or the runtime calls that consume them. It therefore does not establish stream semantics, buffering behavior, or how these types participate in engine serialization or deserialization. [include/NvInferImpl.h:116-127]()

Sources: [include/NvInferImpl.h:116-127]()

## Engine Capability, Safety, and DLA

`EngineCapability` describes supported engine flows and constrains both network functionality at build time and the runtime targeted by the serialized engine. The header documents three values:

| Capability | Documented flow and runtime |
|---|---|
| `EngineCapability::kSTANDARD` | No safety-targeting restrictions; the serialized engine can run through standard TensorRT runtime APIs in `nvinfer1`. This flow supports GPU and DLA device types. [include/NvInferRuntime.h:66-82]() |
| `EngineCapability::kSAFETY` | A restricted set of network operations targeting safe runtime APIs in `nvinfer2::safe`; the documented flow supports GPU only and is supported in NVIDIA Drive products. [include/NvInferRuntime.h:66-90]() |
| `EngineCapability::kDLA_STANDALONE` | A restricted set of DLA-compatible operations targeting standalone DLA runtime APIs; the documented flow supports DLA only. The header points to `sampleCudla` for an example of integrating cuDLA and TensorRT APIs. [include/NvInferRuntime.h:71-96]() |

The capability setting is therefore not just a runtime choice: the documented restrictions apply during network building and determine the runtime intended to execute the resulting serialized engine. [include/NvInferRuntime.h:66-96]()

Sources: [include/NvInferRuntime.h:62-97]()

### Diagram: Capability names mapped to documented runtime targets

```mermaid
flowchart TD
    EngineCapability["EngineCapability"]
    Standard["kSTANDARD"]
    Safety["kSAFETY"]
    DLA["kDLA_STANDALONE"]
    StandardRuntime["nvinfer1 standard runtime APIs"]
    SafeRuntime["nvinfer2::safe safe runtime APIs"]
    StandaloneDLA["standalone DLA runtime APIs"]
    sampleCudla["sampleCudla"]

    EngineCapability --> Standard
    EngineCapability --> Safety
    EngineCapability --> DLA
    Standard --> StandardRuntime
    Safety --> SafeRuntime
    DLA --> StandaloneDLA
    DLA --> sampleCudla
```

Sources: [include/NvInferRuntime.h:66-96]()

## Inference Execution and TensorRT-Owned Memory

The provided excerpts do not include the `IExecutionContext` method definitions or an `enqueueV3` call site. They establish that `IExecutionContext` is a runtime API entity, but do not support detailed claims about tensor-address binding, shape setup, stream submission, synchronization, or enqueue behavior. Those details should be verified against the relevant API definitions and sample implementation before being treated as codebase behavior. [include/NvInferRuntime.h:33-39]()

Sources: [include/NvInferRuntime.h:33-39]()

### Sample buffer utilities

The sample infrastructure shown in `samples/common/buffers.h` provides RAII utilities for host and device buffers. `GenericBuffer` stores a byte-buffer pointer alongside size, capacity, and data type; it uses supplied allocation and free functors and releases its buffer in its destructor. `DeviceAllocator`/`DeviceFree` use `cudaMalloc`/`cudaFree`, while `HostAllocator`/`HostFree` use `malloc`/`free`. [samples/common/buffers.h:36-52](), [samples/common/buffers.h:166-176](), [samples/common/buffers.h:179-217]()

`ManagedBuffer` groups a device buffer and a host buffer. `BufferManager` is documented as a helper for host/device allocation, deallocation, copies, and inference-related buffer interactions; the supplied excerpt shows its declaration and purpose, but not its full implementation. [samples/common/buffers.h:219-237]()

Sources: [samples/common/buffers.h:36-52](), [samples/common/buffers.h:166-176](), [samples/common/buffers.h:179-237]()

### Diagram: Sample buffer types mapped to allocation and transfer roles

```mermaid
graph TD
    GenericBuffer["GenericBuffer"]
    DeviceBuffer["DeviceBuffer"]
    HostBuffer["HostBuffer"]
    DeviceAllocator["DeviceAllocator"]
    DeviceFree["DeviceFree"]
    HostAllocator["HostAllocator"]
    HostFree["HostFree"]
    ManagedBuffer["ManagedBuffer"]
    BufferManager["BufferManager"]
    cudaMalloc["cudaMalloc"]
    cudaFree["cudaFree"]
    malloc["malloc"]
    free["free"]

    GenericBuffer --> DeviceBuffer
    GenericBuffer --> HostBuffer
    DeviceBuffer --> DeviceAllocator
    DeviceBuffer --> DeviceFree
    HostBuffer --> HostAllocator
    HostBuffer --> HostFree
    DeviceAllocator --> cudaMalloc
    DeviceFree --> cudaFree
    HostAllocator --> malloc
    HostFree --> free
    ManagedBuffer --> DeviceBuffer
    ManagedBuffer --> HostBuffer
    BufferManager --> ManagedBuffer
```

Sources: [samples/common/buffers.h:51-78](), [samples/common/buffers.h:179-227]()

## Sample Integration and Scope of Available Evidence

`samples/common/common.h` includes the TensorRT API, sample logger and entrypoints, CUDA runtime headers, and shared utilities; it also exposes a `makeCudaStream()` helper that creates a non-blocking CUDA stream and destroys it through a custom deleter. The excerpt shows DLA-related helper declarations and enables the DLA API macro for aarch64 or QNX builds. [samples/common/common.h:18-34](), [samples/common/common.h:67-71](), [samples/common/common.h:122-139](), [samples/common/common.h:165-168]()

The supplied contents do not include `sampleEngines` or `sampleInference` files, nor do they show calls to `enqueueV3`, engine serialization/deserialization, weight streaming, or runtime stream readers/writers. Those topics are part of the requested runtime scope, but their implementation details cannot be verified or cited from the provided excerpts. [include/NvInferRuntime.h:21-39](), [include/NvInferImpl.h:116-139]()

Sources: [include/NvInferRuntime.h:21-39](), [include/NvInferImpl.h:116-139](), [samples/common/common.h:18-34](), [samples/common/common.h:67-71](), [samples/common/common.h:122-139](), [samples/common/common.h:165-168]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/NvInfer.h](include/NvInfer.h)
- [include/NvInferImpl.h](include/NvInferImpl.h)
- [include/NvInferLegacyDims.h](include/NvInferLegacyDims.h)
- [include/NvInferPlugin.h](include/NvInferPlugin.h)
- [include/NvInferPluginUtils.h](include/NvInferPluginUtils.h)
- [include/NvInferRuntime.h](include/NvInferRuntime.h)
- [include/NvInferRuntimeCommon.h](include/NvInferRuntimeCommon.h)
- [include/NvInferRuntimePlugin.h](include/NvInferRuntimePlugin.h)
- [plugin/CMakeLists.txt](plugin/CMakeLists.txt)
- [plugin/README.md](plugin/README.md)
- [plugin/api/inferPlugin.cpp](plugin/api/inferPlugin.cpp)
- [plugin/multiscaleDeformableAttnPlugin/CMakeLists.txt](plugin/multiscaleDeformableAttnPlugin/CMakeLists.txt)
- [plugin/multiscaleDeformableAttnPlugin/README.md](plugin/multiscaleDeformableAttnPlugin/README.md)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.cu](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.cu)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.h](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.h)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh)
- [plugin/scatterPlugin/scatterPlugin.cpp](plugin/scatterPlugin/scatterPlugin.cpp)

</details>



## Purpose and scope

TensorRT’s plugin system lets applications extend network functionality with plugin layers, represented in the layer-type API as `kPLUGIN`, `kPLUGIN_V2`, and `kPLUGIN_V3`. This page summarizes the plugin interfaces, registry, libraries, and build layout. It is a parent page: for implementation and plugin-family details, see [Creating Custom Plugins](#4.2) and the category pages below. [include/NvInfer.h:57-81]()

Sources: [include/NvInfer.h:57-81]()

## Architecture overview

Plugins connect TensorRT network construction to custom implementations. The public API exposes `IPluginRegistry` and `IPluginV3` declarations, while the plugin library provides registration entry points and built-in plugin creators. In the build, plugin sources are collected into object libraries and then composed into shared or static targets. [include/NvInferImpl.h:101-114]()[plugin/api/inferPlugin.cpp:77-108]()[plugin/CMakeLists.txt:22-32]()[plugin/CMakeLists.txt:113-124]()

**Plugin system: API entities to build targets**

```mermaid
flowchart LR
    App["Application"] --> Init["initLibNvInferPlugins()"]
    Init --> CreatorRegistry["PluginCreatorRegistry"]
    CreatorRegistry --> Registry["IPluginRegistry"]
    Registry --> NetworkLayer["IPluginV3Layer"]
    NetworkLayer --> PluginAPI["IPluginV3"]
    PluginAPI --> PluginSources["plugin/* plugin sources"]
    PluginSources --> Objects["trt_plugins / trt_vc_plugins"]
    Objects --> MainTarget["tensorrt_plugins"]
    Objects --> VCTarget["tensorrt_vc_plugins"]
    MainTarget --> Library["libnvinfer_plugin.so"]
```

Sources: [include/NvInferImpl.h:101-114]()[plugin/api/inferPlugin.cpp:77-108]()[plugin/api/inferPlugin.cpp:170-180]()[plugin/CMakeLists.txt:22-32]()[plugin/CMakeLists.txt:113-124]()[plugin/CMakeLists.txt:150-165]()

## Plugin interfaces and versioning

TensorRT’s layer type enumeration distinguishes plugin layers using `kPLUGIN`, `kPLUGIN_V2`, and `kPLUGIN_V3`; the API also declares `IPluginV3` and `IPluginV3Layer`. This reflects the interface evolution from the V2 family toward V3. The supplied plugin documentation gives a concrete migration example: `MultiscaleDeformableAttnPlugin` version 1 uses `IPluginV2DynamicExt` and is deprecated in favor of version 2, which uses `IPluginV3`. [include/NvInfer.h:57-81]()[include/NvInfer.h:99-106]()[include/NvInferImpl.h:101-114]()[plugin/multiscaleDeformableAttnPlugin/README.md:12-16]()[plugin/multiscaleDeformableAttnPlugin/README.md:58-62]()

| API marker | Role in the codebase |
|---|---|
| `kPLUGIN` | Plugin layer type |
| `kPLUGIN_V2` | V2 plugin layer type |
| `kPLUGIN_V3` | V3 plugin layer type |
| `IPluginV3` | V3 plugin interface declaration |
| `IPluginRegistry` | Registry interface declaration |

Sources: [include/NvInfer.h:57-81]()[include/NvInfer.h:99-106]()[include/NvInferImpl.h:101-114]()

The V3 example implements the core, build, and runtime capability interfaces through `getCapabilityInterface()`. For interface implementation guidance, see [Creating Custom Plugins](#4.2). [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:37-57]()

**V3 capability routing in `MultiscaleDeformableAttnPlugin`**

```mermaid
flowchart TD
    Plugin["MultiscaleDeformableAttnPlugin"] --> Dispatch["getCapabilityInterface(type)"]
    Dispatch --> BuildCheck["PluginCapabilityType::kBUILD"]
    Dispatch --> RuntimeCheck["PluginCapabilityType::kRUNTIME"]
    Dispatch --> CoreCheck["PluginCapabilityType::kCORE"]
    BuildCheck --> BuildInterface["IPluginV3OneBuild"]
    RuntimeCheck --> RuntimeInterface["IPluginV3OneRuntime"]
    CoreCheck --> CoreInterface["IPluginV3OneCore"]
    BuildInterface --> PluginV3["IPluginV3"]
    RuntimeInterface --> PluginV3
    CoreInterface --> PluginV3
```

Sources: [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:32-57]()

## Registration and initialization

The plugin API declares `initLibNvInferPlugins(void* logger, char const* libNamespace)` as the initialization entry point for registering TensorRT-provided plugins. Its implementation uses `PluginCreatorRegistry`, a singleton that guards registration with a mutex and tracks registered plugin identifiers; creators are registered through `getPluginRegistry()->registerCreator(...)`. For initialization, namespaces, and the registered plugin set, see [Plugin Registration and Initialization](#4.1). [include/NvInferPlugin.h:29-38]()[plugin/api/inferPlugin.cpp:77-108]()

Sources: [include/NvInferPlugin.h:29-38]()[plugin/api/inferPlugin.cpp:77-108]()

## Build system and libraries

`plugin/CMakeLists.txt` defines two object libraries, `trt_plugins` and `trt_vc_plugins`, and plugin-specific source-registration functions. It adds the `api`, `vc`, and `common` directories, then iterates through `TRT_PLUGIN_NAMES` to add plugin subdirectories. The object libraries feed shared and static targets; the main shared target is named `tensorrt_plugins` in CMake and has the output name `nvinfer_plugin`. [plugin/CMakeLists.txt:22-32]()[plugin/CMakeLists.txt:34-80]()[plugin/CMakeLists.txt:113-124]()[plugin/CMakeLists.txt:150-165]()

The CMake file also defines a `TRT_BUILD_INCLUDE_BERT_QKV_PLUGIN` option, enabled by default in the shown configuration, that controls whether the BERT QKV, embedding layer-normalization, fully connected, and skip-layer-normalization plugin directories are added to the plugin-name list. For the version-compatibility plugin subset and library details, see [Plugin Registration and Initialization](#4.1). [plugin/CMakeLists.txt:20-20]()[plugin/CMakeLists.txt:65-72]()

| Build entity | High-level role |
|---|---|
| `trt_plugins` | Main plugin object library |
| `trt_vc_plugins` | Version-compatibility plugin object library |
| `tensorrt_plugins` | Shared target with output name `nvinfer_plugin` |
| `tensorrt_plugins_static` | Static plugin target |
| `tensorrt_vc_plugins` | Shared target for the VC plugin objects |
| `tensorrt_vc_plugins_static` | Static target for VC plugin composition |

Sources: [plugin/CMakeLists.txt:22-32]()[plugin/CMakeLists.txt:113-124]()[plugin/CMakeLists.txt:150-165]()[plugin/CMakeLists.txt:180-202]()[plugin/CMakeLists.txt:206-212]()

**Plugin source composition**

```mermaid
flowchart TD
    Root["plugin/CMakeLists.txt"] --> Api["plugin/api"]
    Root --> VC["plugin/vc"]
    Root --> Common["plugin/common"]
    Root --> Names["TRT_PLUGIN_NAMES"]
    Names --> Subdirs["plugin/<plugin-name> subdirectories"]
    Api --> MainObjects["trt_plugins"]
    Common --> MainObjects
    Subdirs --> MainObjects
    VC --> VCObjects["trt_vc_plugins"]
    Subdirs --> VCObjects
    MainObjects --> Shared["tensorrt_plugins"]
    MainObjects --> Static["tensorrt_plugins_static"]
    VCObjects --> VCShared["tensorrt_vc_plugins"]
    VCObjects --> VCStatic["tensorrt_vc_plugins_static"]
```

Sources: [plugin/CMakeLists.txt:22-32]()[plugin/CMakeLists.txt:34-80]()[plugin/CMakeLists.txt:113-124]()

## Plugin directory layout

The top-level plugin directory groups shared API and common code alongside individual plugin directories. `TRT_PLUGIN_NAMES` provides the list used to add plugin subdirectories. The plugin README catalogs plugin names, creator names, versions, and deprecation markers; use it to orient within the library before following a category page. [plugin/CMakeLists.txt:34-80]()[plugin/README.md:1-48]()

| Area | Examples |
|---|---|
| Shared API and support | `plugin/api`, `plugin/vc`, `plugin/common` |
| Language and attention | `bertQKVToContextPlugin`, `embLayerNormPlugin`, `disentangledAttentionPlugin` |
| Detection and spatial operations | `efficientNMSPlugin`, `priorBoxPlugin`, `roiAlignPlugin`, `cropAndResizePlugin` |
| 3D perception | `voxelGeneratorPlugin`, `pillarScatterPlugin`, `decodeBbox3DPlugin` |
| Tensor utilities | `scatterPlugin`, `scatterElementsPlugin`, `topkLastDimPlugin` |

Sources: [plugin/CMakeLists.txt:34-80]()[plugin/README.md:5-48]()

## Plugin categories and child pages

The built-in plugin set spans language and attention, detection, ROI and Mask R-CNN, 3D perception, normalization, and general tensor operations. The links below lead to the detailed pages; this parent page does not describe individual plugin kernels or their implementation contracts. [plugin/README.md:5-48]()[plugin/CMakeLists.txt:34-63]()

| Topic | Details |
|---|---|
| Registration and initialization | For `initLibNvInferPlugins()`, `PluginCreatorRegistry`, namespaces, CMake object libraries, export maps, and the VC subset, see [Plugin Registration and Initialization](#4.1). |
| Custom plugin development | For V3 interfaces, shared helpers, build conventions, and Python plugin options, see [Creating Custom Plugins](#4.2). |
| BERT and NLP | For QKV-to-context, embedding and skip layer normalization, and related plugins, see [BERT and NLP Plugins](#4.3). |
| Detection and NMS | For EfficientNMS, detection utilities, and related plugins, see [Detection and NMS Plugins](#4.4). |
| Mask R-CNN and ROI | For proposal, crop, ROI-align, and detection pipeline plugins, see [Mask R-CNN and ROI Plugins](#4.5). |
| 3D perception | For voxel, pillar-scatter, and bounding-box decode plugins, see [3D Perception Plugins](#4.6). |
| Normalization, attention, and miscellaneous | For normalization, attention, and other tensor-operation plugins, see [Normalization, Attention and Misc Plugins](#4.7). |

Sources: [plugin/README.md:5-48]()[plugin/CMakeLists.txt:34-63]()

## Plugin lifecycle at a glance

At a high level, applications initialize the built-in plugin library before relying on its registered creators. A creator registers with TensorRT’s plugin registry; during network construction, TensorRT can use registered plugin types as plugin layers. The exact implementation and runtime lifecycle vary by interface and plugin, so consult the relevant child page for details. [include/NvInferPlugin.h:29-38]()[plugin/api/inferPlugin.cpp:77-108]()[include/NvInfer.h:57-81]()

Sources: [include/NvInferPlugin.h:29-38]()[plugin/api/inferPlugin.cpp:77-108]()[include/NvInfer.h:57-81]()

---

# Page: Plugin Registration and Initialization

# Plugin Registration and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/CMakeLists.txt](plugin/CMakeLists.txt)
- [plugin/README.md](plugin/README.md)
- [plugin/api/inferPlugin.cpp](plugin/api/inferPlugin.cpp)
- [plugin/multiscaleDeformableAttnPlugin/CMakeLists.txt](plugin/multiscaleDeformableAttnPlugin/CMakeLists.txt)
- [plugin/multiscaleDeformableAttnPlugin/README.md](plugin/multiscaleDeformableAttnPlugin/README.md)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.cu](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.cu)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.h](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.h)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh)
- [plugin/scatterPlugin/scatterPlugin.cpp](plugin/scatterPlugin/scatterPlugin.cpp)

</details>



## Purpose and scope

This page describes how the OSS plugin library registers plugin creators with TensorRT, how creator namespaces and duplicate detection work, and how CMake organizes the main and version-compatibility (VC) plugin objects and library targets. It focuses on `initLibNvInferPlugins()`, `PluginCreatorRegistry`, and the build structure visible in the provided source. [plugin/api/inferPlugin.cpp:77-167](), [plugin/api/inferPlugin.cpp:170-180](), [plugin/CMakeLists.txt:22-32](), [plugin/CMakeLists.txt:113-124]()

Sources: [plugin/api/inferPlugin.cpp:77-180](), [plugin/CMakeLists.txt:22-32](), [plugin/CMakeLists.txt:113-124]()

## Plugin Registration Architecture

`initLibNvInferPlugins()` is the C-linkage entry point shown in `plugin/api/inferPlugin.cpp`. It passes each creator type to `initializePlugin()`, which delegates registration to the singleton `PluginCreatorRegistry`. That registry calls TensorRT’s `getPluginRegistry()->registerCreator(...)`. [plugin/api/inferPlugin.cpp:161-165](), [plugin/api/inferPlugin.cpp:170-180](), [plugin/api/inferPlugin.cpp:105-108]()

The registered entities are *creators*: TensorRT’s registry can use them to discover and create plugins. A concrete example is `MultiscaleDeformableAttnPluginCreator`, declared as an `IPluginCreatorV3One`; its corresponding plugin implements `IPluginV3` and exposes core, build, and runtime capability interfaces. [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h:45-49](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h:96-109](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:37-50]()

**Registration flow: from application entry point to TensorRT registry**

```mermaid
flowchart TD
    Application["User application"]
    Init["initLibNvInferPlugins"]
    Initialize["initializePlugin CreatorType"]
    Singleton["PluginCreatorRegistry getInstance"]
    Add["PluginCreatorRegistry addPluginCreator"]
    Creator["CreatorType instance"]
    Namespace["setPluginNamespace libNamespace"]
    TensorRTRegistry["getPluginRegistry registerCreator"]
    Owned["mRegistry unique_ptr stack"]
    KeySet["mRegistryList duplicate key set"]

    Application --> Init
    Init --> Initialize
    Initialize --> Singleton
    Singleton --> Add
    Add --> Creator
    Creator --> Namespace
    Namespace --> TensorRTRegistry
    TensorRTRegistry --> Owned
    TensorRTRegistry --> KeySet
```

`initLibNvInferPlugins()` is declared with `extern "C"` linkage and takes a logger pointer and a namespace string. The provided source shows it beginning a sequence of `initializePlugin<...>(logger, libNamespace)` calls, including creators for ROI Align, Crop and Resize, Instance Normalization, Scatter Elements, Multiscale Deformable Attention, Modulated Deformable Convolution, and Decode Bbox 3D. The supplied excerpt ends during this list, so it does not establish the complete creator set or the function’s final return behavior. [plugin/api/inferPlugin.cpp:170-180]()

Sources: [plugin/api/inferPlugin.cpp:161-180](), [plugin/api/inferPlugin.cpp:82-108](), [plugin/api/inferPlugin.cpp:110-112]()

## Main entry point: `initLibNvInferPlugins()`

The entry point’s parameters are forwarded to each `initializePlugin<CreatorType>()` call in the visible implementation. `logger` is treated as a `void*` at the entry point and passed to the registry helper; `libNamespace` is passed to creator namespace assignment and to TensorRT’s `registerCreator` call. [plugin/api/inferPlugin.cpp:161-165](), [plugin/api/inferPlugin.cpp:170-180](), [plugin/api/inferPlugin.cpp:88-108]()

| Element | Role in the shown implementation |
|---|---|
| `logger` | Passed to `addPluginCreator`; there it is cast to `nvinfer1::ILogger*` and assigned to `nvinfer1::plugin::gLogger`. If non-null, the function uses it for registration diagnostics. [plugin/api/inferPlugin.cpp:88-100](), [plugin/api/inferPlugin.cpp:124-133]() |
| `libNamespace` | Set on the newly created plugin creator and passed to `getPluginRegistry()->registerCreator(...)`. [plugin/api/inferPlugin.cpp:97-108]() |
| `initializePlugin<CreatorType>()` | Delegates one creator registration to `PluginCreatorRegistry::getInstance().addPluginCreator<CreatorType>(...)`. [plugin/api/inferPlugin.cpp:161-165]() |
| `getPluginRegistry()` | Provides the TensorRT registry receiving the creator. [plugin/api/inferPlugin.cpp:105-108]() |

The function has C linkage, as indicated by the surrounding `extern "C"` block. The source excerpt does not include a header declaration or the remainder of the function, so this page does not infer its complete API contract from the implementation excerpt alone. [plugin/api/inferPlugin.cpp:170-180]()

**Entry point to creator registration: code entities**

```mermaid
flowchart LR
    Init["initLibNvInferPlugins"]
    Call1["initializePlugin ROIAlignV3PluginCreator"]
    Call2["initializePlugin CropAndResizeDynamicPluginCreator"]
    Call3["initializePlugin InstanceNormalizationV3PluginCreator"]
    Call4["initializePlugin ScatterElementsPluginV3Creator"]
    Call5["initializePlugin MultiscaleDeformableAttnPluginCreator"]
    Helper["initializePlugin CreatorType"]
    Registry["PluginCreatorRegistry addPluginCreator"]
    TRT["getPluginRegistry registerCreator"]

    Init --> Call1
    Init --> Call2
    Init --> Call3
    Init --> Call4
    Init --> Call5
    Call1 --> Helper
    Call2 --> Helper
    Call3 --> Helper
    Call4 --> Helper
    Call5 --> Helper
    Helper --> Registry
    Registry --> TRT
```

The named calls in this diagram are the calls visible in the supplied excerpt; they are examples of the entry point’s registration sequence, not a claim that the excerpt contains the complete list. [plugin/api/inferPlugin.cpp:170-180](), [plugin/api/inferPlugin.cpp:161-165](), [plugin/api/inferPlugin.cpp:105-108]()

Sources: [plugin/api/inferPlugin.cpp:88-108](), [plugin/api/inferPlugin.cpp:124-133](), [plugin/api/inferPlugin.cpp:161-180]()

## `PluginCreatorRegistry`

`PluginCreatorRegistry` is an anonymous-namespace singleton. `getInstance()` returns a function-local static instance. Copy construction and assignment are disabled, and the class stores a mutex, a stack of `unique_ptr<IPluginCreatorInterface>`, and a set of strings used for duplicate detection. [plugin/api/inferPlugin.cpp:75-86](), [plugin/api/inferPlugin.cpp:149-159]()

### Registration and duplicate handling

For each creator, `addPluginCreator<CreatorType>()`:

1. Acquires `mRegistryLock` with `std::lock_guard`. [plugin/api/inferPlugin.cpp:88-93]()
2. Constructs the creator in a `std::unique_ptr` and sets its namespace from `libNamespace`. [plugin/api/inferPlugin.cpp:94-99]()
3. Assigns the supplied logger pointer to `nvinfer1::plugin::gLogger`, then constructs a duplicate-detection key from the creator namespace, name, and version. [plugin/api/inferPlugin.cpp:100-104]()
4. If the key is not already in `mRegistryList`, calls TensorRT’s `registerCreator`. On success, it moves the creator into `mRegistry` and inserts the key into `mRegistryList`. [plugin/api/inferPlugin.cpp:105-112]()
5. If registration fails, prepares an error diagnostic; if the key already exists, prepares an “already registered” verbose diagnostic. When a logger was supplied, the method emits the applicable message. [plugin/api/inferPlugin.cpp:113-133]()

The key format is formed as `namespace::pluginName version pluginVersion`. The source constructs it by concatenating the creator’s namespace, name, and version. [plugin/api/inferPlugin.cpp:101-104]()

| Registry member | Purpose |
|---|---|
| `mRegistryLock` | Serializes accesses to the creator registry within `addPluginCreator`. [plugin/api/inferPlugin.cpp:91-93](), [plugin/api/inferPlugin.cpp:152-154]() |
| `mRegistry` | Owns successfully registered creator objects as `unique_ptr<IPluginCreatorInterface>` values in a stack. [plugin/api/inferPlugin.cpp:107-112](), [plugin/api/inferPlugin.cpp:152-154]() |
| `mRegistryList` | Tracks composite namespace/name/version keys to ignore duplicate registration attempts. [plugin/api/inferPlugin.cpp:101-105](), [plugin/api/inferPlugin.cpp:152-154]() |

The destructor locks the mutex and pops the creator stack in LIFO order, then clears the key set. [plugin/api/inferPlugin.cpp:137-147]()

**`PluginCreatorRegistry` ownership and registration**

```mermaid
classDiagram
    class PluginCreatorRegistry {
        -mRegistryLock std::mutex
        -mRegistry std::stack unique_ptr IPluginCreatorInterface
        -mRegistryList std::unordered_set std::string
        +getInstance()
        +addPluginCreator CreatorType logger libNamespace
    }

    class IPluginCreatorInterface {
        <<interface>>
    }

    class TensorRTPluginRegistry {
        +registerCreator creator libNamespace
    }

    PluginCreatorRegistry --> IPluginCreatorInterface : "owns creators"
    PluginCreatorRegistry --> TensorRTPluginRegistry : "registerCreator"
```

The diagram reflects the registry’s declared storage types and its call to `getPluginRegistry()->registerCreator(...)`; it does not imply other interface methods beyond those visible in the supplied implementation. [plugin/api/inferPlugin.cpp:105-108](), [plugin/api/inferPlugin.cpp:149-159]()

Sources: [plugin/api/inferPlugin.cpp:77-159]()

## Namespaces and creator identity

The namespace passed to `initLibNvInferPlugins()` is propagated to each creator by `setPluginNamespace(libNamespace)` before registration. The same namespace is included in the duplicate-detection key and passed as the namespace argument to `registerCreator`. [plugin/api/inferPlugin.cpp:97-108]()

Plugin instances can also carry a namespace. For example, `MultiscaleDeformableAttnPlugin` stores it in `mNamespace`; `setPluginNamespace()` updates that string, `getPluginNamespace()` returns its C-string representation, and `clone()` copies the namespace to the cloned plugin. [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:75-83](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:85-92]()

**Namespace propagation: registration to plugin implementation**

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant Init as "initLibNvInferPlugins"
    participant Add as "PluginCreatorRegistry addPluginCreator"
    participant Creator as "CreatorType"
    participant TRT as "getPluginRegistry registerCreator"
    participant Plugin as "MultiscaleDeformableAttnPlugin"

    Caller->>Init: "logger, libNamespace"
    Init->>Add: "initializePlugin CreatorType"
    Add->>Creator: "construct creator"
    Add->>Creator: "setPluginNamespace libNamespace"
    Add->>TRT: "registerCreator creator, libNamespace"
    Plugin->>Plugin: "store mNamespace"
    Plugin->>Plugin: "clone copies mNamespace"
```

The initialization and creator-registration steps are implemented in `inferPlugin.cpp`; the concrete plugin namespace storage and clone behavior are shown by `MultiscaleDeformableAttnPlugin`. The diagram separates those code paths to avoid implying that the supplied excerpt directly shows creator instantiation of that specific plugin class. [plugin/api/inferPlugin.cpp:88-108](), [plugin/api/inferPlugin.cpp:161-180](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:75-92]()

Sources: [plugin/api/inferPlugin.cpp:88-108](), [plugin/api/inferPlugin.cpp:161-180](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:75-92]()

## Plugin build structure

`plugin/CMakeLists.txt` defines two object libraries:

- `trt_plugins`, populated through `add_plugin_source(...)`.
- `trt_vc_plugins`, populated through `add_vc_plugin_source(...)`.

The file states that the main object library is shared between plugin, internal-plugin, and static-plugin targets, and that the VC object library is used by VC and VC-static targets. The source excerpt shows the public shared and static targets that consume these objects. [plugin/CMakeLists.txt:22-32](), [plugin/CMakeLists.txt:113-124]()

`TRT_PLUGIN_NAMES` lists plugin subdirectories processed by a `foreach` loop. BERT-related plugin directory names are appended only when `TRT_BUILD_INCLUDE_BERT_QKV_PLUGIN` is enabled. The directory list includes, for example, `roiAlignPlugin`, `efficientNMSPlugin`, `instanceNormalizationPlugin`, and `multiscaleDeformableAttnPlugin`. [plugin/CMakeLists.txt:20-21](), [plugin/CMakeLists.txt:34-80]()

The object libraries receive common include directories, compile-only TensorRT dependencies, and link dependencies on `trt_global_definitions` and `TRT::cudart`. The configured CUDA architectures generate `ENABLE_SM...` compile definitions for both object libraries; CUDA sources also receive `--expt-relaxed-constexpr`. [plugin/CMakeLists.txt:82-107]()

| Target | Kind | Composition shown in the supplied CMake excerpt |
|---|---|---|
| `trt_plugins` | Object library | Main plugin objects, populated through `add_plugin_source`. [plugin/CMakeLists.txt:22-26]() |
| `trt_vc_plugins` | Object library | VC plugin objects, populated through `add_vc_plugin_source`; receives `COMPILE_VFC_PLUGIN=1`. [plugin/CMakeLists.txt:28-32](), [plugin/CMakeLists.txt:109-111]() |
| `tensorrt_plugins` | Shared library | Links `trt_plugins`; configured with output name `nvinfer_plugin`. [plugin/CMakeLists.txt:113-115](), [plugin/CMakeLists.txt:154-160]() |
| `tensorrt_plugins_static` | Static library | Bundles `trt_plugins`; configured with output name `nvinfer_plugin_static`. [plugin/CMakeLists.txt:117-118](), [plugin/CMakeLists.txt:189-196]() |
| `tensorrt_vc_plugins` | Shared library | Links `trt_vc_plugins`. [plugin/CMakeLists.txt:120-121]() |
| `tensorrt_vc_plugins_static` | Static library | The shown target bundles `trt_plugins`. [plugin/CMakeLists.txt:123-124]() |

The CMake excerpt ends at line 212, so the later VC target properties, export-map application, and any additional target setup are not described here.

**CMake sources to library targets**

```mermaid
flowchart TD
    Names["TRT_PLUGIN_NAMES"]
    BertOption["TRT_BUILD_INCLUDE_BERT_QKV_PLUGIN"]
    Subdirs["add_subdirectory PLUGIN_NAME"]
    AddSource["add_plugin_source"]
    AddVCSource["add_vc_plugin_source"]
    MainObjects["trt_plugins OBJECT"]
    VCObjects["trt_vc_plugins OBJECT"]
    Shared["tensorrt_plugins SHARED"]
    Static["tensorrt_plugins_static STATIC"]
    VCShared["tensorrt_vc_plugins SHARED"]
    VCStatic["tensorrt_vc_plugins_static STATIC"]

    Names --> Subdirs
    BertOption --> Names
    Subdirs --> AddSource
    Subdirs --> AddVCSource
    AddSource --> MainObjects
    AddVCSource --> VCObjects
    MainObjects --> Shared
    MainObjects --> Static
    VCObjects --> VCShared
    MainObjects --> VCStatic
```

The diagram depicts only the object-library and target relationships visible in the provided portion of `plugin/CMakeLists.txt`. In particular, the shown `tensorrt_vc_plugins_static` declaration bundles `trt_plugins`, not `trt_vc_plugins`. [plugin/CMakeLists.txt:22-32](), [plugin/CMakeLists.txt:34-80](), [plugin/CMakeLists.txt:113-124]()

Sources: [plugin/CMakeLists.txt:20-32](), [plugin/CMakeLists.txt:34-107](), [plugin/CMakeLists.txt:109-124](), [plugin/CMakeLists.txt:150-196]()

## Export maps and symbol visibility

The main shared-library target `tensorrt_plugins` is configured with hidden C++ symbol visibility and an output name of `nvinfer_plugin`. The CMake file then calls `apply_export_map(TARGETS tensorrt_plugins)`. The excerpt does not show the helper’s implementation, the map filename it resolves to, or the map’s exported symbol contents. [plugin/CMakeLists.txt:154-165]()

For non-MSVC builds, the shown main plugin link options include `-z,relro`, `-Bsymbolic`, `--no-undefined`, and `--no-as-needed`; Release builds additionally use `--strip-all`. [plugin/CMakeLists.txt:126-136](), [plugin/CMakeLists.txt:150-152]()

The static target sets `LINK_DEPENDS` to `plugin/exports/nvinfer_plugin.map`; this establishes a build dependency on that map file, but the supplied excerpt does not provide the map contents. [plugin/CMakeLists.txt:189-196]()

| Configuration | What the supplied source establishes |
|---|---|
| `tensorrt_plugins` visibility | `CXX_VISIBILITY_PRESET hidden` and `VISIBILITY_INLINES_HIDDEN ON`. [plugin/CMakeLists.txt:154-160]() |
| Main shared target export setup | `apply_export_map(TARGETS tensorrt_plugins)` is called. [plugin/CMakeLists.txt:163-165]() |
| Main shared target link options | Non-MSVC hardening/link options are set and applied to `tensorrt_plugins`. [plugin/CMakeLists.txt:126-136](), [plugin/CMakeLists.txt:150-152]() |
| Static target map dependency | `tensorrt_plugins_static` depends on `plugin/exports/nvinfer_plugin.map`. [plugin/CMakeLists.txt:189-196]() |

Sources: [plugin/CMakeLists.txt:126-136](), [plugin/CMakeLists.txt:150-165](), [plugin/CMakeLists.txt:189-196]()

## Version-compatibility plugin subset

The build separates VC plugin objects from the main plugin objects through `trt_vc_plugins` and the `add_vc_plugin_source` helper. The VC object library is compiled with the private definition `COMPILE_VFC_PLUGIN=1`; the CMake comment identifies this object library as being used by VC and VC-static targets. [plugin/CMakeLists.txt:28-32](), [plugin/CMakeLists.txt:109-111]()

The visible CMake section creates `tensorrt_vc_plugins` as a shared library linked to `trt_vc_plugins`, and declares `tensorrt_vc_plugins_static`. The shown static declaration bundles `trt_plugins`, so it should not be assumed from this excerpt that the static target uses the VC object library. [plugin/CMakeLists.txt:120-124]()

The provided CMake content stops at line 212, before any later VC-specific link options, export-map application, or target properties can be examined. Consequently, this page does not assert VC library output names, exported symbols, or how TensorRT discovers creators from the VC library. [plugin/CMakeLists.txt:206-212]()

**Main and VC object-library split**

```mermaid
flowchart LR
    MainHelper["add_plugin_source"]
    VCHelper["add_vc_plugin_source"]
    MainObjects["trt_plugins"]
    VCObjects["trt_vc_plugins"]
    VFCDefine["COMPILE_VFC_PLUGIN=1"]
    MainShared["tensorrt_plugins"]
    VCShared["tensorrt_vc_plugins"]

    MainHelper --> MainObjects
    VCHelper --> VCObjects
    VCObjects --> VFCDefine
    MainObjects --> MainShared
    VCObjects --> VCShared
```

The diagram illustrates the distinct object libraries and the shared targets shown in the supplied CMake excerpt. It does not expand on the VC subset’s exact plugin membership or runtime discovery mechanism, which are not established by the provided lines. [plugin/CMakeLists.txt:22-32](), [plugin/CMakeLists.txt:109-121]()

Sources: [plugin/CMakeLists.txt:28-32](), [plugin/CMakeLists.txt:109-124](), [plugin/CMakeLists.txt:206-212]()

## Plugin list and creator identity examples

`plugin/README.md` catalogs plugin names, creator-facing plugin names, and versions. It shows that a plugin may have multiple versions, and some entries are marked deprecated. For example, `MultiscaleDeformableAttnPlugin_TRT` is listed at versions 1 and 2, with version 1 marked deprecated. [plugin/README.md:5-14](), [plugin/README.md:28-32]()

The implementation identifies the version-2 Multiscale Deformable Attention plugin with the name `MultiscaleDeformableAttnPlugin_TRT` and version string `"2"`. Its creator class is `MultiscaleDeformableAttnPluginCreator`, which implements `IPluginCreatorV3One`. [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:26-30](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h:96-109]()

| Registry identity component | Example |
|---|---|
| Plugin namespace | Stored by the plugin in `mNamespace`; set and retrieved through namespace methods. [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:75-83]() |
| Plugin name | `MultiscaleDeformableAttnPlugin_TRT`. [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:28-30]() |
| Plugin version | `"2"`. [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:28-30]() |
| Registration duplicate key | Combines namespace, plugin name, and plugin version. [plugin/api/inferPlugin.cpp:101-105]() |

Sources: [plugin/README.md:5-48](), [plugin/api/inferPlugin.cpp:101-105](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:26-30](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h:96-109]()

---

# Page: Creating Custom Plugins

# Creating Custom Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp](plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp)
- [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h](plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h)
- [plugin/bertQKVToContextPlugin/qkvToContextPlugin.h](plugin/bertQKVToContextPlugin/qkvToContextPlugin.h)
- [plugin/common/bertCommon.h](plugin/common/bertCommon.h)
- [plugin/common/checkMacrosPlugin.h](plugin/common/checkMacrosPlugin.h)
- [plugin/common/common.cuh](plugin/common/common.cuh)
- [plugin/common/plugin.h](plugin/common/plugin.h)
- [plugin/detectionLayerPlugin/DetectionLayer_PluginConfig.yaml](plugin/detectionLayerPlugin/DetectionLayer_PluginConfig.yaml)
- [plugin/flattenConcat/FlattenConcat_PluginConfig.yaml](plugin/flattenConcat/FlattenConcat_PluginConfig.yaml)
- [plugin/generateDetectionPlugin/GenerateDetection_PluginConfig.yaml](plugin/generateDetectionPlugin/GenerateDetection_PluginConfig.yaml)
- [plugin/groupNormalizationPlugin/CMakeLists.txt](plugin/groupNormalizationPlugin/CMakeLists.txt)
- [plugin/groupNormalizationPlugin/GroupNormalizationPlugin_PluginConfig.yaml](plugin/groupNormalizationPlugin/GroupNormalizationPlugin_PluginConfig.yaml)
- [plugin/multilevelCropAndResizePlugin/MultilevelCropAndResize_PluginConfig.yaml](plugin/multilevelCropAndResizePlugin/MultilevelCropAndResize_PluginConfig.yaml)
- [plugin/pillarScatterPlugin/PillarScatterPlugin_PluginConfig.yaml](plugin/pillarScatterPlugin/PillarScatterPlugin_PluginConfig.yaml)
- [plugin/roiAlignPlugin/roiAlignKernel.h](plugin/roiAlignPlugin/roiAlignKernel.h)
- [samples/common/safeCommon.h](samples/common/safeCommon.h)
- [samples/python/python_plugin/requirements.txt](samples/python/python_plugin/requirements.txt)

</details>



## Purpose and scope

This page describes the plugin implementation patterns visible in the TensorRT OSS code: the `IPluginV3` capability interfaces, `IPluginCreatorV3One`, plugin metadata and serialization, shared plugin utilities, error-checking conventions, and per-plugin build and configuration files. It also identifies the Python plugin sample’s declared dependencies. The supplied source excerpts do not include the implementation of `checkMacrosPlugin`’s included VC macros, a complete plugin CMake configuration, or the Python “Quickly Deployable Plugins” sample itself; those topics are limited to what the available files establish.  
Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:43-49](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:128-150](), [plugin/common/checkMacrosPlugin.h:17-33](), [plugin/groupNormalizationPlugin/CMakeLists.txt:18-22](), [samples/python/python_plugin/requirements.txt:1-18]()

## Plugin Interface Architecture

### Core interface structure

`IPluginV3` implementations can expose core, build, and runtime capabilities through `getCapabilityInterface`. The `QKVToContextInterleavedPlugin` declaration inherits `IPluginV3`, `IPluginV3OneCore`, `IPluginV3OneBuild`, and `IPluginV3OneRuntime`. Its creator, `QKVToContextInterleavedPluginCreator`, implements `IPluginCreatorV3One`.  
Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:43-46](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:58-103](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:128-150]()

**Diagram: Plugin class declarations mapped to TensorRT capability interfaces**

```mermaid
classDiagram
    class IPluginV3 {
        +getCapabilityInterface(type)
    }
    class IPluginV3OneCore {
        +getPluginName()
        +getPluginVersion()
        +getPluginNamespace()
        +getFieldsToSerialize()
    }
    class IPluginV3OneBuild {
        +supportsFormatCombination()
        +configurePlugin()
        +getWorkspaceSize()
        +getOutputShapes()
        +getOutputDataTypes()
    }
    class IPluginV3OneRuntime {
        +clone()
        +onShapeChange()
        +enqueue()
        +attachToContext()
    }
    class QKVToContextInterleavedPlugin
    class QKVToContextInterleavedPluginCreator {
        +createPlugin()
        +getFieldNames()
    }
    class IPluginCreatorV3One

    IPluginV3 <|-- QKVToContextInterleavedPlugin
    IPluginV3OneCore <|-- QKVToContextInterleavedPlugin
    IPluginV3OneBuild <|-- QKVToContextInterleavedPlugin
    IPluginV3OneRuntime <|-- QKVToContextInterleavedPlugin
    IPluginCreatorV3One <|-- QKVToContextInterleavedPluginCreator
```

Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:43-46](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:58-103](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:128-150]()

### Capability dispatch

`QKVToContextInterleavedPlugin::getCapabilityInterface` selects the interface corresponding to the requested `PluginCapabilityType`: `kBUILD` returns `IPluginV3OneBuild`, `kRUNTIME` returns `IPluginV3OneRuntime`, and the remaining expected type is asserted to be `kCORE` before returning `IPluginV3OneCore`. The implementation catches `std::exception`, reports it through `caughtError`, and returns `nullptr` on the failure path.  
Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:79-99]()

**Diagram: Capability requests routed by `getCapabilityInterface`**

```mermaid
flowchart TD
    A["getCapabilityInterface(type)"] --> B{"PluginCapabilityType"}
    B -->|"kBUILD"| C["IPluginV3OneBuild"]
    B -->|"kRUNTIME"| D["IPluginV3OneRuntime"]
    B -->|"kCORE"| E["IPluginV3OneCore"]
    C --> F["supportsFormatCombination()"]
    C --> G["configurePlugin()"]
    C --> H["getOutputShapes()"]
    D --> I["clone()"]
    D --> J["onShapeChange()"]
    D --> K["enqueue()"]
    D --> L["attachToContext()"]
    E --> M["getPluginName() / getPluginVersion()"]
```

Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:79-99](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:58-103]()

## Plugin Implementation Structure

### Core, build, and runtime responsibilities

The plugin declaration groups API methods by role. Core methods expose the plugin name, version, and namespace. Build methods describe output count, output types and shapes, supported input/output formats, configuration, and workspace requirements. Runtime methods include cloning, shape-change handling, enqueue, context attachment, and fields to serialize.  
Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:58-103]()

### Build-time shape and format contracts

`QKVToContextInterleavedPlugin::getOutputShapes` expects three inputs, no shape inputs, and one output. It copies the first input’s dimensions and divides dimension 1 by three using `IExprBuilder`; the comments describe the packed QKV input and context output layouts. The method returns a plugin status and catches exceptions.  
Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:118-144]()

`supportsFormatCombination` documents the three inputs as QKV, `cu_seqlens`, and a dummy input. It requires INT8 `kCHW32` for QKV and the output, INT32 `kLINEAR` for `cu_seqlens`, and a one-dimensional dummy input.  
Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:146-175]()

| Position | Tensor role | Constraint shown in the implementation |
|---|---|---|
| `0` | QKV input | INT8, `kCHW32` |
| `1` | `cu_seqlens` input | INT32, `kLINEAR` |
| `2` | Dummy input | One dimension |
| `nbInputs` | Output position | INT8, `kCHW32` |

Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:146-175]()

The example’s `onShapeChange` and `configurePlugin` return success, and `getWorkspaceSize` returns zero. These are implementation choices in this particular plugin, not general requirements for custom plugins.  
Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:177-193]()

### Runtime, cloning, and serialization state

`clone()` constructs a new `QKVToContextInterleavedPlugin` from the existing configuration fields, copies the plugin namespace, and returns the new instance. Exceptions are handled through `caughtError`, with `nullptr` returned on failure. `attachToContext()` delegates to `clone()`. The class declares `getFieldsToSerialize()` and stores serialization fields in `mDataToSerialize` and `mFCToSerialize`.  
Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:101-116](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:74-77](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:97-103](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:123-125]()

**Diagram: Plugin construction, TensorRT build contract, and runtime clone path**

```mermaid
flowchart LR
    A["QKVToContextInterleavedPluginCreator::createPlugin()"] --> B["QKVToContextInterleavedPlugin"]
    B --> C["getCapabilityInterface(kBUILD)"]
    C --> D["getOutputShapes()"]
    C --> E["supportsFormatCombination()"]
    C --> F["configurePlugin()"]
    B --> G["getCapabilityInterface(kRUNTIME)"]
    G --> H["attachToContext()"]
    H --> I["clone()"]
    I --> J["enqueue()"]
    B --> K["getFieldsToSerialize()"]
```

Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:74-77](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:79-116](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:87-103]()

## Plugin Creator Pattern

### Creator declaration and metadata

`QKVToContextInterleavedPluginCreator` implements `IPluginCreatorV3One`. Its declared interface includes `getPluginName`, `getPluginVersion`, `getFieldNames`, `createPlugin`, namespace setting, and namespace retrieval. The plugin implementation defines the name as `CustomQKVToContextPluginDynamic`, version as `"6"`, and registers the creator using `REGISTER_TENSORRT_PLUGIN`.  
Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:128-150](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:38-45]()

### Plugin fields and phase

The creator’s `createPlugin` method receives the plugin name, a `PluginFieldCollection`, and a `TensorRTPhase`. The header also declares `getFieldNames`, while the plugin stores the fields it will serialize separately in `mDataToSerialize` and `mFCToSerialize`. The supplied excerpt does not include the creator’s method body, so it does not establish the exact field-parsing or phase-specific behavior.  
Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:128-150](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:123-125]()

**Diagram: Creator metadata and plugin instance boundary**

```mermaid
flowchart LR
    A["PluginFieldCollection"] --> B["QKVToContextInterleavedPluginCreator::createPlugin(name, fc, phase)"]
    B --> C["QKVToContextInterleavedPlugin"]
    D["getPluginName()"] --> B
    E["getPluginVersion()"] --> B
    F["getFieldNames()"] --> A
    C --> G["getFieldsToSerialize()"]
```

Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:128-150](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:123-125](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:38-45]()

## Shared Plugin Utilities

### `BasePlugin` and `BaseCreator`

`plugin/common/plugin.h` provides `pluginInternal::BasePlugin`, which derives from `IPluginV2`, and `pluginInternal::BaseCreator`, which derives from `IPluginCreator`. Both maintain a namespace string and implement namespace accessors. These are V2-oriented helper base classes; they are distinct from the V3 implementation pattern shown by `QKVToContextInterleavedPlugin`.  
Sources: [plugin/common/plugin.h:47-84](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:43-46]()

The same header provides serialization helpers in `nvinfer1::plugin`: pointer-based `write` and `read` functions copy values to and from byte buffers, while the `std::span<std::byte const>` `read` overload checks that enough bytes remain using `PLUGIN_VALIDATE` before reading and advancing the span.  
Sources: [plugin/common/plugin.h:101-137]()

It also includes device helpers. `DeviceComputeCapability::forDevice` queries the CUDA compute-capability major and minor attributes; `getSmVersion` uses the current device, converts the capability to a decimal SM version, and maps 88 to 87 for plugin cubin reuse. `CudaBind` allocates and releases device memory, and `UniqueDevicePtr` plus `makeUniqueDevice` provide an owning device-array pattern.  
Sources: [plugin/common/plugin.h:144-172](), [plugin/common/plugin.h:178-211]()

### Error checking with `PLUGIN_CHECK` macros

`checkMacrosPlugin.h` declares plugin-specific cuDNN and cuBLAS error types and throwing functions. `PLUGIN_CUBLASASSERT` checks the cuBLAS status and calls `throwCublasError` when it is not successful. `PLUGIN_CUDNNASSERT` obtains an error string from the cuDNN wrapper and calls `throwCudnnError` on failure. `PLUGIN_CHECK_CUDNN` is different: it returns the cuDNN status from the calling function when the status is not successful.  
Sources: [plugin/common/checkMacrosPlugin.h:40-71](), [plugin/common/checkMacrosPlugin.h:77-106]()

`plugin.h` uses `PLUGIN_CUASSERT` for CUDA calls in the shown helpers, and the span-based `read` uses `PLUGIN_VALIDATE` for its bounds check. The definitions of those macros are not included in the supplied `checkMacrosPlugin.h` excerpt; that header includes `vc/checkMacrosPlugin.h`, so this page does not infer their precise implementation.  
Sources: [plugin/common/plugin.h:90-98](), [plugin/common/plugin.h:124-137](), [plugin/common/checkMacrosPlugin.h:17-28]()

### BERT utilities in `bertCommon.h`

`bertCommon.h` includes the plugin checks and shared plugin utilities, and is conditionally enabled for CUDA versions at least 10.1. In the shown section, it defines BERT tensor-dimension indices, supported SM constants, packed-mask sizing constants, and `getMHAMaskPackedSize`. That function selects packed-mask sizes for supported SM values, INT8 or HALF precision, and sequence lengths 64, 96, 128, or 384; otherwise it retains the unfused-mask size.  
Sources: [plugin/common/bertCommon.h:18-37](), [plugin/common/bertCommon.h:53-84](), [plugin/common/bertCommon.h:94-128]()

The header’s `getElementSize` maps supported element types to byte widths and calls `PLUGIN_FAIL` for the listed sub-byte types. `getWeightsSize` multiplies the weight count by that element size, while `volume` multiplies the dimensions in `Dims`. `doesHwSupportBertMHAPlugin` checks the current device capability against the hardware ranges and exclusions encoded in the function.  
Sources: [plugin/common/bertCommon.h:130-158](), [plugin/common/bertCommon.h:160-182]()

### CUDA helpers in `common.cuh`

`common.cuh` defines `HDI` as an inline host/device annotation, aliases CUB key/value-pair types, and supplies device math wrappers including `tanh`, `rsqrt`, and `exp`. Its shown half-precision helpers use native operations where available and float conversions for fallback implementations. The header also includes a templated `layerNorm` helper using CUB `BlockReduce`.  
Sources: [plugin/common/common.cuh:18-45](), [plugin/common/common.cuh:47-85](), [plugin/common/common.cuh:197-260]()

## Error Handling and Validation

### Error paths in plugin methods

The example plugin uses `PLUGIN_ASSERT` to check interface assumptions in `getOutputShapes` and `supportsFormatCombination`. Several methods declared `noexcept` catch `std::exception`, invoke `caughtError`, and return a status or null result as appropriate. For example, `getCapabilityInterface` returns `nullptr` after its exception path, and `clone` returns `nullptr` after its exception path.  
Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:79-99](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:101-116](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:122-144](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:146-175]()

### Macro roles

| Macro | Behavior shown in the supplied source |
|---|---|
| `PLUGIN_CHECK_CUDNN(call)` | Returns the failing cuDNN status from the current function. |
| `PLUGIN_CUBLASASSERT(status)` | Calls `throwCublasError` when the status is not successful. |
| `PLUGIN_CUDNNASSERT(status)` | Gets a cuDNN error string and calls `throwCudnnError` on failure. |
| `PLUGIN_VALIDATE(condition)` | Used by the span-based serialization read to validate available bytes. |
| `PLUGIN_CUASSERT(call)` | Used around CUDA allocation/free and device-query calls in `plugin.h`. |

The supplied excerpts establish these use sites and, for the first three macros, their definitions. They do not show the definitions of `PLUGIN_VALIDATE` or `PLUGIN_CUASSERT`.  
Sources: [plugin/common/checkMacrosPlugin.h:77-106](), [plugin/common/plugin.h:124-137](), [plugin/common/plugin.h:90-98](), [plugin/common/plugin.h:153-160]()

## Build System Integration

### Per-plugin CMake convention

The supplied `plugin/groupNormalizationPlugin/CMakeLists.txt` uses `add_plugin_source` with the plugin’s CUDA kernel, implementation source, and header. This is a concrete per-plugin example of listing a plugin’s source files for the build; the excerpt does not show the definition of `add_plugin_source` or establish additional project-wide CMake conventions.  
Sources: [plugin/groupNormalizationPlugin/CMakeLists.txt:18-22]()

### `PluginConfig.yaml` convention

The supplied `GenerateDetection_PluginConfig.yaml` describes the plugin name, interface, version, attributes, attribute types, lengths, options, and required attributes. For version `"1"`, it lists `num_classes`, `keep_topk`, `score_threshold`, `iou_threshold`, and `image_size`; the first four are required, while `image_size` is declared with length three but is not listed under `attributes_required`.  
Sources: [plugin/generateDetectionPlugin/GenerateDetection_PluginConfig.yaml:17-61]()

**Diagram: Plugin source registration and configuration metadata**

```mermaid
flowchart LR
    A["groupNormalizationPlugin/CMakeLists.txt"] --> B["add_plugin_source()"]
    B --> C["groupNormalizationKernel.cu"]
    B --> D["groupNormalizationPlugin.cpp"]
    B --> E["groupNormalizationPlugin.h"]
    F["GenerateDetection_PluginConfig.yaml"] --> G["name: GenerateDetection_TRT"]
    F --> H["interface: IPluginV2Ext"]
    F --> I["versions: 1"]
    I --> J["attributes / types / lengths / options"]
    I --> K["attributes_required"]
```

Sources: [plugin/groupNormalizationPlugin/CMakeLists.txt:18-22](), [plugin/generateDetectionPlugin/GenerateDetection_PluginConfig.yaml:17-61]()

### Python plugins and quickly deployable plugins

The supplied `samples/python/python_plugin/requirements.txt` declares dependencies for the Python plugin sample, including CUDA Python, CuPy, Numba, PyTorch, Polygraphy, ONNX GraphSurgeon, and PyYAML. It selects a Triton dependency except on Windows and has platform- and Python-version-specific conditions for some packages. The requirements file alone does not describe the Python plugin implementation workflow or the separate “Quickly Deployable Plugins” sample, so those details cannot be established from the available source.  
Sources: [samples/python/python_plugin/requirements.txt:1-18]()

## Implementation Checklist

For a V3 implementation following the supplied example, identify the plugin’s core, build, and runtime interfaces; implement capability dispatch; define the creator’s name, version, field names, and creation entry point; specify output shape and format behavior; and provide runtime methods such as `clone`, `enqueue`, and serialization. Reuse shared helpers where appropriate, and keep plugin build inputs explicit in the per-plugin CMake file. These points summarize the declarations and example implementation cited above; exact requirements depend on the TensorRT plugin API and the plugin’s own contract.  
Sources: [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:58-103](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h:128-150](), [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp:79-193](), [plugin/groupNormalizationPlugin/CMakeLists.txt:18-22]()

---

# Page: BERT and NLP Plugins

# BERT and NLP Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/bertQKVToContextPlugin/README.md](plugin/bertQKVToContextPlugin/README.md)
- [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp](plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp)
- [plugin/embLayerNormPlugin/README.md](plugin/embLayerNormPlugin/README.md)
- [plugin/embLayerNormPlugin/embLayerNormKernel.cu](plugin/embLayerNormPlugin/embLayerNormKernel.cu)
- [plugin/embLayerNormPlugin/embLayerNormPlugin.cpp](plugin/embLayerNormPlugin/embLayerNormPlugin.cpp)
- [plugin/embLayerNormPlugin/embLayerNormPlugin.h](plugin/embLayerNormPlugin/embLayerNormPlugin.h)
- [plugin/embLayerNormPlugin/embLayerNormVarSeqlenKernelHFace.cu](plugin/embLayerNormPlugin/embLayerNormVarSeqlenKernelHFace.cu)
- [plugin/embLayerNormPlugin/embLayerNormVarSeqlenKernelMTron.cu](plugin/embLayerNormPlugin/embLayerNormVarSeqlenKernelMTron.cu)
- [plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.cpp](plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.cpp)
- [plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.h](plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.h)
- [plugin/fcPlugin/fcPlugin.cpp](plugin/fcPlugin/fcPlugin.cpp)
- [plugin/fcPlugin/fcPlugin.h](plugin/fcPlugin/fcPlugin.h)
- [plugin/pillarScatterPlugin/README.md](plugin/pillarScatterPlugin/README.md)
- [plugin/skipLayerNormPlugin/README.md](plugin/skipLayerNormPlugin/README.md)
- [plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedKernelHFace.cu](plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedKernelHFace.cu)
- [plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedKernelMTron.cu](plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedKernelMTron.cu)
- [plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedPlugin.cpp](plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedPlugin.cpp)
- [plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedPlugin.h](plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedPlugin.h)
- [plugin/skipLayerNormPlugin/skipLayerNormKernel.cu](plugin/skipLayerNormPlugin/skipLayerNormKernel.cu)
- [plugin/skipLayerNormPlugin/skipLayerNormPlugin.cpp](plugin/skipLayerNormPlugin/skipLayerNormPlugin.cpp)
- [plugin/skipLayerNormPlugin/skipLayerNormPlugin.h](plugin/skipLayerNormPlugin/skipLayerNormPlugin.h)

</details>



## Purpose and scope

This page describes the BERT- and NLP-oriented plugins covered by the provided source excerpts: `QKVToContextPluginDynamic` and its fused multi-head-attention runners, embedding and variable-sequence embedding plugins, `SkipLayerNormPluginV3`, and the `fcPlugin` GEMM search implementation. The BERT QKV-to-context plugin is deprecated since TensorRT 10.15; its README identifies `IAttention` as the out-of-the-box replacement. [plugin/bertQKVToContextPlugin/README.md:1-2]()

Sources: [plugin/bertQKVToContextPlugin/README.md:1-2]()

## Overview

These components combine operations commonly used in Transformer inference: embedding lookup and normalization, attention over packed Q/K/V values, residual addition with normalization, and fully connected matrix multiplication. The plugin documentation distinguishes fixed-sequence and variable-sequence embedding interfaces; the QKV plugin README describes a fused QKV input layout, while its implementation constructs runners for fused FP16, fused INT8, and unfused attention. [plugin/embLayerNormPlugin/README.md:17-34](), [plugin/embLayerNormPlugin/README.md:36-90](), [plugin/bertQKVToContextPlugin/README.md:17-40](), [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:128-146]()

The supplied files do not include the `fcPlugin` execution path, complete QKV enqueue/dispatch implementation, or the fused-attention kernel source files. This page therefore describes only the behavior established by the shown implementation and documentation excerpts; it does not infer kernel coverage, dispatch conditions, or performance characteristics that are not visible there.

| Component | Role established by the supplied sources |
|---|---|
| `QKVToContextPluginDynamic` | Accepts fused QKV input and produces the context tensor; creates fused FP16/INT8 and unfused runners. [plugin/bertQKVToContextPlugin/README.md:17-40](), [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:128-146]() |
| `EmbLayerNormPluginDynamic` | Looks up word, token-type, and position embeddings, sums them, and applies layer normalization. [plugin/embLayerNormPlugin/README.md:17-20](), [plugin/embLayerNormPlugin/README.md:50-59]() |
| Variable-sequence embedding variants | Consume flattened IDs and cumulative sequence lengths; provide HuggingFace and Megatron variants. [plugin/embLayerNormPlugin/README.md:61-90](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.h:127-168]() |
| `SkipLayerNormPluginV3` | Implements the plugin interface for residual addition and layer normalization; the README also documents optional bias. [plugin/skipLayerNormPlugin/skipLayerNormPlugin.h:46-106](), [plugin/skipLayerNormPlugin/README.md:15-18]() |
| `FCPluginDynamic` / `LtGemmSearch` | Provides a fully connected plugin implementation and a cuBLASLt algorithm search routine. [plugin/fcPlugin/fcPlugin.cpp:42-68](), [plugin/fcPlugin/fcPlugin.cpp:133-141]() |

Sources: [plugin/bertQKVToContextPlugin/README.md:17-40](), [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:128-146](), [plugin/embLayerNormPlugin/README.md:17-20](), [plugin/embLayerNormPlugin/README.md:50-90](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.h:127-168](), [plugin/skipLayerNormPlugin/skipLayerNormPlugin.h:46-106](), [plugin/skipLayerNormPlugin/README.md:15-18](), [plugin/fcPlugin/fcPlugin.cpp:42-68](), [plugin/fcPlugin/fcPlugin.cpp:133-141]()

## Plugin Class Architecture

The diagram connects user-facing NLP operations to the class and runner names present in the supplied files. `QKVToContextPluginDynamic` exposes build, runtime, and core capability interfaces, and its runner construction distinguishes FP16, INT8, and unfused attention. The embedding base and skip-layer-normalization class declarations likewise implement the `IPluginV3` capability interfaces. [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:106-125](), [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:128-146](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.h:46-95](), [plugin/skipLayerNormPlugin/skipLayerNormPlugin.h:46-106]()

**Diagram: NLP operations mapped to plugin code entities**

```mermaid
graph TD
    UserAttention["Fused QKV attention"] --> QKVClass["QKVToContextPluginDynamic"]
    QKVClass --> CoreCapability["IPluginV3OneCore"]
    QKVClass --> BuildCapability["IPluginV3OneBuild"]
    QKVClass --> RuntimeCapability["IPluginV3OneRuntime"]
    QKVClass --> FP16Runner["FusedMHARunnerFP16"]
    QKVClass --> INT8Runner["FusedMHARunnerInt8"]
    QKVClass --> UnfusedRunner["UnfusedMHARunner"]
    UserEmbedding["Token segment position embeddings"] --> FixedEmbedding["EmbLayerNormPluginDynamic"]
    UserEmbedding --> VariableEmbedding["EmbLayerNormVarSeqlenPluginBase"]
    VariableEmbedding --> HFaceVariant["EmbLayerNormVarSeqlenPluginHFace"]
    VariableEmbedding --> MTronVariant["EmbLayerNormVarSeqlenPluginMTron"]
    UserResidual["Residual plus normalization"] --> SkipClass["SkipLayerNormPluginV3"]
    UserLinear["Fully connected GEMM"] --> FCPlugin["FCPluginDynamic"]
    FCPlugin --> SearchFunction["LtGemmSearch"]
```

Sources: [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:106-146](), [plugin/embLayerNormPlugin/embLayerNormPlugin.cpp:40-49](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.h:46-95](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.h:127-168](), [plugin/skipLayerNormPlugin/skipLayerNormPlugin.h:46-106](), [plugin/fcPlugin/fcPlugin.cpp:42-51](), [plugin/fcPlugin/fcPlugin.cpp:133-141]()

## QKV-to-Context Multi-Head Attention

`QKVToContextPluginDynamic` consumes query, key, and value data packed into one tensor and computes scaled multi-head attention. The plugin README defines the operation as scaled dot-product attention, with softmax over attention scores and a weighted sum of values. Its documented input layout is `[S, B, 3 * E, 1, 1]`, with the Q, K, and V heads interleaved in the feature dimension; the output is `[S, B, E, 1, 1]`. [plugin/bertQKVToContextPlugin/README.md:15-40]()

The implementation registers the dynamic and variable-sequence creators, identifies the plugin by the name `CustomQKVToContextPluginDynamic`, and defines plugin versions `"4"` and `"5"` for the standard and variable-sequence forms. The standard plugin constructor records the hidden size, head count, head size, data type, probability dequantization scale, and optional mask setting. [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:42-55](), [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:58-72]()

### Runner construction and plugin interfaces

`getCapabilityInterface()` returns the plugin’s build, runtime, or core interface according to the requested capability. `createMHARunner()` creates `FusedMHARunnerFP16` for half-precision input, `FusedMHARunnerInt8` for INT8 input, and an `UnfusedMHARunner` for the configured type. These are runner-construction facts; the provided excerpt does not show the full execution-time dispatch logic. [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:106-125](), [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:128-146]()

The plugin’s output-shape method requires one output and an input count of one plus the optional mask. It copies the input dimensions, then divides the last dimension by three to describe the context output. [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:170-187]()

**Diagram: QKV input and runner construction**

```mermaid
flowchart LR
    FusedInput["input [S, B, 3*E, 1, 1]"] --> Plugin["QKVToContextPluginDynamic"]
    OptionalMask["input_mask (optional)"] --> Plugin
    Plugin --> RunnerFactory["createMHARunner()"]
    RunnerFactory --> FP16["FusedMHARunnerFP16"]
    RunnerFactory --> INT8["FusedMHARunnerInt8"]
    RunnerFactory --> Unfused["UnfusedMHARunner"]
    Plugin --> ShapeRule["getOutputShapes(): last dimension divided by 3"]
    ShapeRule --> Context["output [S, B, E, 1, 1]"]
```

Sources: [plugin/bertQKVToContextPlugin/README.md:23-40](), [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:128-146](), [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:170-187]()

### Fused input layout, masks, and migration

The QKV input is not merely three contiguous matrices concatenated along the feature axis. The README specifies that the projection weights are arranged so that each head’s Q, K, and V values are adjacent: reshape the concatenated weights into `[E, 3, N, H]`, transpose to `[E, N, 3, H]`, and reshape back to `[E, 3 * E]`. This layout is the convention expected by the plugin. [plugin/bertQKVToContextPlugin/README.md:25-34]()

If an `input_mask` is supplied, it uses the `maskIdx` representation described by the embedding plugin: a count of valid tokens from the start of each sequence. The attention scores are computed only over the valid elements. [plugin/bertQKVToContextPlugin/README.md:32-35](), [plugin/embLayerNormPlugin/README.md:57-59]()

The plugin README marks the QKV plugin deprecated since TensorRT 10.15 and recommends TensorRT’s `IAttention` layer as the functional replacement for multi-head attention. Migration is not drop-in: the README describes splitting the fused QKV input into separate Q, K, and V tensors, converting the compact mask to a compatible mask representation, reshaping the output, and expressing quantization with Q/DQ where needed. It also notes that packed `cu_seqlen` input is not natively consumed by `IAttention`. [plugin/bertQKVToContextPlugin/README.md:1-2](), [plugin/bertQKVToContextPlugin/README.md:43-47](), [plugin/bertQKVToContextPlugin/README.md:66-89](), [plugin/bertQKVToContextPlugin/README.md:113-113]()

Sources: [plugin/bertQKVToContextPlugin/README.md:1-2](), [plugin/bertQKVToContextPlugin/README.md:25-35](), [plugin/bertQKVToContextPlugin/README.md:43-47](), [plugin/bertQKVToContextPlugin/README.md:66-89](), [plugin/bertQKVToContextPlugin/README.md:113-113](), [plugin/embLayerNormPlugin/README.md:57-59]()

### Fused multi-head-attention kernel sets

The visible QKV implementation includes the headers for `fused_multihead_attention` and `fused_multihead_attention_v2`, and constructs `FusedMHARunnerFP16` and `FusedMHARunnerInt8` runner objects. The INT8 runner receives `mDqProbs` in its constructor. The supplied excerpts do not include the kernel-set source files, so they do not establish individual kernel names, supported sequence-length specializations, architecture constraints, or dispatch predicates. [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:22-28](), [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:128-146]()

The QKV README documents the INT8 attention pipeline as a folded operation with quantization-related scale handling, and its migration guidance describes representing Q/K/V and attention output quantization with explicit Q/DQ when moving to `IAttention`. [plugin/bertQKVToContextPlugin/README.md:89-110]()

Sources: [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:22-28](), [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:128-146](), [plugin/bertQKVToContextPlugin/README.md:89-110]()

## Embedding and Layer Normalization

`EmbLayerNormPluginDynamic` fuses the embedding front end: it looks up word, segment/token-type, and position embeddings, sums them, and applies layer normalization. The plugin documentation describes token and segment IDs as integer tensors and the resulting embedding as `[S, B, E]` for its fixed-sequence form. [plugin/embLayerNormPlugin/README.md:17-20](), [plugin/embLayerNormPlugin/README.md:36-59]()

The implementation validates that the beta and gamma vectors have matching counts, that the hidden dimension is positive, and that each embedding table’s element count is divisible by the hidden dimension. It derives vocabulary sizes from those counts, converts/copies the weights into owned storage, and copies the weights to device memory. [plugin/embLayerNormPlugin/embLayerNormPlugin.cpp:42-73]()

The plugin serializes output-type and mask-related settings, the MHA type identifier, layer-normalization beta/gamma, and the embedding tables. The embedding field types depend on whether the plugin is configured for FP16 output. [plugin/embLayerNormPlugin/embLayerNormPlugin.cpp:151-181]()

### Fixed-sequence inputs and mask representation

For the documented fixed-sequence form, `token_id`, `segment_id`, and `input_mask` are int32 tensors shaped `[S, B]`. The output contains the summed and normalized embeddings plus `maskIdx`, a compact count of valid tokens that assumes a contiguous mask. [plugin/embLayerNormPlugin/README.md:36-59]()

The README distinguishes plugin versions: version 1 preprocesses masks into the compact representation, while later versions return the mask after casting and reshaping; it also describes versions 4–6 as the recommended V3-era replacements for older versions. [plugin/embLayerNormPlugin/README.md:15-28](), [plugin/embLayerNormPlugin/README.md:94-110]()

Sources: [plugin/embLayerNormPlugin/README.md:15-28](), [plugin/embLayerNormPlugin/README.md:36-59](), [plugin/embLayerNormPlugin/README.md:94-110](), [plugin/embLayerNormPlugin/embLayerNormPlugin.cpp:42-73](), [plugin/embLayerNormPlugin/embLayerNormPlugin.cpp:151-181]()

### Variable-sequence variants

`EmbLayerNormVarSeqlenPluginBase` is the shared V3 base for the variable-sequence embedding variants. Its header declares `EmbLayerNormVarSeqlenPluginHFace` and `EmbLayerNormVarSeqlenPluginMTron`; the implementation registers creators for both variants. [plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.h:46-95](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.h:127-168](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.cpp:131-132]()

The documented variable-sequence inputs include flattened token IDs and segment IDs, `cu_seqlen` with shape `[B+1]`, and scalar `max_seqlen`. The HuggingFace and Megatron variants differ in the documented `maskIdx` output: the HuggingFace forms return an empty tensor for compatibility, while the Megatron forms return mask data cast to half and shaped like the embedding output. [plugin/embLayerNormPlugin/README.md:61-90]()

The MTron kernel uses `cuSeqlens[b]` and `cuSeqlens[b + 1]` to determine each batch element’s sequence range, skips positions beyond that sequence’s length, reads word and token IDs, and adds word, token-type, and position embeddings. It writes the summed value to both `output` and `skip`, accumulates normalization statistics, and calls `layerNorm`. [plugin/embLayerNormPlugin/embLayerNormVarSeqlenKernelMTron.cu:38-58](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenKernelMTron.cu:68-103]()

**Diagram: variable-sequence embedding data flow**

```mermaid
flowchart LR
    TokenIds["inputIds [S*B]"] --> Kernel["embLayerNormKernelMTron"]
    SegmentIds["tokenIds [S*B]"] --> Kernel
    CuSeqlens["cuSeqlens [B+1]"] --> Range["Select sequence range for batch b"]
    Range --> Kernel
    WordTable["wordEmb"] --> Sum["word + token + position"]
    TokenTable["tokEmb"] --> Sum
    PositionTable["posEmb"] --> Sum
    Kernel --> Sum
    Sum --> LayerNorm["layerNorm<T, T, float, TPB>"]
    Sum --> SkipOutput["skip output"]
    LayerNorm --> EmbeddedOutput["output"]
```

Sources: [plugin/embLayerNormPlugin/README.md:61-90](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenKernelMTron.cu:38-58](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenKernelMTron.cu:68-103]()

## Skip Connections and Layer Normalization

`SkipLayerNormPluginV3` is declared as an `IPluginV3` implementation with core, build, and runtime interfaces. Its constructor takes the layer name, data type, leading dimension, beta, gamma, and bias weights. The plugin header declares both `computeSkipLayerNorm` and `computeSkipLayerNormDQQ` helper templates. [plugin/skipLayerNormPlugin/skipLayerNormPlugin.h:37-53](), [plugin/skipLayerNormPlugin/skipLayerNormPlugin.h:46-106]()

The plugin README describes the operation as adding a residual tensor and applying layer normalization, with optional bias added before normalization. It documents two inputs, `input` and `skip`, and an output with the same dimensions as the input. The supported shape layouts differ by plugin version, including `[S, B, E, 1, 1]` and an accumulated-sequence layout `[1, E, S', 1]`. [plugin/skipLayerNormPlugin/README.md:15-37]()

The header includes a variable-sequence `SkipLayerNormVarSeqlenPluginV3` declaration in addition to `SkipLayerNormPluginV3`. The supplied excerpt does not include that class’s full method declarations or either plugin’s enqueue implementation, so the exact runtime dispatch and supported format combinations are not specified here. [plugin/skipLayerNormPlugin/skipLayerNormPlugin.h:46-106](), [plugin/skipLayerNormPlugin/skipLayerNormPlugin.h:159-181]()

### INT8 interleaved residual and normalization kernel

The shown MTron INT8 interleaved CUDA kernel loads packed input and residual values, dequantizes each with its own scale, and adds the two values. It then accumulates local mean/variance statistics, combines partial results across warps, and derives the normalization mean and reciprocal standard deviation. [plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedKernelMTron.cu:36-50](), [plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedKernelMTron.cu:95-109](), [plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedKernelMTron.cu:130-183]()

The kernel’s shown code is specialized around a head size of 64, vectorized loads, per-block shared-memory reduction, and INT8 input/residual scales. The supplied excerpt ends before the full normalization and output-store portion, so those later details are not asserted here. [plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedKernelMTron.cu:47-68](), [plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedKernelMTron.cu:111-119](), [plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedKernelMTron.cu:163-183]()

Sources: [plugin/skipLayerNormPlugin/README.md:15-37](), [plugin/skipLayerNormPlugin/skipLayerNormPlugin.h:37-53](), [plugin/skipLayerNormPlugin/skipLayerNormPlugin.h:46-106](), [plugin/skipLayerNormPlugin/skipLayerNormPlugin.h:159-181](), [plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedKernelMTron.cu:36-50](), [plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedKernelMTron.cu:95-109](), [plugin/skipLayerNormPlugin/skipLayerNormInt8InterleavedKernelMTron.cu:130-183]()

## Fully Connected Plugin

`FCPluginDynamic` is identified in the implementation by the plugin name `CustomFCPluginDynamic`, version `"1"`, and creator registration through `FCPluginDynamicCreator`. Its implementation includes cuBLASLt support and defines a 4 MiB maximum workspace constant. [plugin/fcPlugin/fcPlugin.cpp:20-51]()

`LtGemmSearch` accepts matrix dimensions, transpose operations, input/output types, compute and scale types, workspace, and a CUDA stream. The implementation creates cuBLASLt operation, layout, and preference objects and tries algorithm configurations. `customMatmulRun` checks whether a candidate algorithm is valid, verifies that its workspace fits, executes repeated matmuls on the stream, and records timing and workspace information in the performance result. [plugin/fcPlugin/fcPlugin.cpp:70-130](), [plugin/fcPlugin/fcPlugin.cpp:133-165]()

The header defines `GemmTypes` specializations for half and float, a `Gemm` structure carrying matrix dimensions, transpose operations, data pointers, and alpha/beta values, and search constants including the number of algorithm combinations and repeats. [plugin/fcPlugin/fcPlugin.h:100-131](), [plugin/fcPlugin/fcPlugin.h:133-201]()

**Diagram: cuBLASLt algorithm search**

```mermaid
flowchart LR
    Problem["LtGemmSearch matrix and type parameters"] --> Candidate["Candidate cuBLASLt algorithm"]
    Candidate --> Check["cublasLtMatmulAlgoCheck"]
    Check --> Workspace{"Workspace fits?"}
    Workspace -->|"yes"| Run["customMatmulRun repeated matmul"]
    Workspace -->|"no"| Reject["CUBLAS_STATUS_NOT_SUPPORTED"]
    Run --> Timing["CUDA event timing and perfResults"]
    Timing --> Selection["Recorded algorithm performance"]
```

Sources: [plugin/fcPlugin/fcPlugin.cpp:70-130](), [plugin/fcPlugin/fcPlugin.cpp:133-165](), [plugin/fcPlugin/fcPlugin.h:198-216]()

## Natural Language Operations to Code Entities

This diagram links BERT model concepts directly to symbols and files for code search. The embedding and attention output shapes and mask semantics are taken from the plugin READMEs; the associated implementation names are from the supplied C++ and CUDA excerpts. [plugin/embLayerNormPlugin/README.md:36-59](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenKernelMTron.cu:38-103](), [plugin/bertQKVToContextPlugin/README.md:23-40](), [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:128-146]()

**Diagram: BERT tensor flow mapped to code entities**

```mermaid
flowchart LR
    TextTokens["Token IDs"] --> EmbPlugin["EmbLayerNormPluginDynamic"]
    Segments["Segment IDs"] --> EmbPlugin
    Positions["Position IDs and positions"] --> EmbPlugin
    EmbPlugin --> EmbOutput["embedded_output [S, B, E]"]
    EmbOutput --> Projection["Upstream QKV projection with interleaved head layout"]
    Projection --> QKVInput["input [S, B, 3*E, 1, 1]"]
    QKVInput --> QKVPlugin["QKVToContextPluginDynamic"]
    MaskIdx["maskIdx valid-token count"] --> QKVPlugin
    QKVPlugin --> Context["output [S, B, E, 1, 1]"]
    Context --> Residual["input and skip"]
    Residual --> SkipPlugin["SkipLayerNormPluginV3"]
```

Sources: [plugin/embLayerNormPlugin/README.md:36-59](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenKernelMTron.cu:38-103](), [plugin/bertQKVToContextPlugin/README.md:23-40](), [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:128-146](), [plugin/skipLayerNormPlugin/README.md:23-37](), [plugin/skipLayerNormPlugin/skipLayerNormPlugin.h:46-53]()

## Integration and plugin registration

The supplied implementations register plugin creators with `REGISTER_TENSORRT_PLUGIN`: the QKV implementation registers the standard and variable-sequence creators, the fixed-sequence embedding implementation registers `EmbLayerNormPluginDynamicCreator`, and the variable-sequence embedding implementation registers both the HuggingFace and MTron creators. [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:50-55](), [plugin/embLayerNormPlugin/embLayerNormPlugin.cpp:33-40](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.cpp:131-132]()

The visible excerpts do not establish a complete end-to-end BERT network builder, nor do they show registration or initialization for every plugin discussed on this page. The diagram summarizes the supported conceptual connection from text inputs through the named embedding, attention, and residual-normalization entities. [plugin/embLayerNormPlugin/README.md:17-20](), [plugin/bertQKVToContextPlugin/README.md:17-40](), [plugin/skipLayerNormPlugin/README.md:15-37]()

Sources: [plugin/bertQKVToContextPlugin/qkvToContextPlugin.cpp:50-55](), [plugin/embLayerNormPlugin/embLayerNormPlugin.cpp:33-40](), [plugin/embLayerNormPlugin/embLayerNormVarSeqlenPlugin.cpp:131-132](), [plugin/embLayerNormPlugin/README.md:17-20](), [plugin/bertQKVToContextPlugin/README.md:17-40](), [plugin/skipLayerNormPlugin/README.md:15-37]()

---

# Page: Detection and NMS Plugins

# Detection and NMS Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/common/bboxUtils.h](plugin/common/bboxUtils.h)
- [plugin/common/kernels/allClassNMS.cu](plugin/common/kernels/allClassNMS.cu)
- [plugin/common/kernels/gatherTopDetections.cu](plugin/common/kernels/gatherTopDetections.cu)
- [plugin/common/kernels/gridAnchorLayer.cu](plugin/common/kernels/gridAnchorLayer.cu)
- [plugin/common/kernels/kernel.h](plugin/common/kernels/kernel.h)
- [plugin/common/kernels/lReLU.cu](plugin/common/kernels/lReLU.cu)
- [plugin/common/kernels/permuteData.cu](plugin/common/kernels/permuteData.cu)
- [plugin/common/kernels/sortScoresPerClass.cu](plugin/common/kernels/sortScoresPerClass.cu)
- [plugin/common/kernels/sortScoresPerImage.cu](plugin/common/kernels/sortScoresPerImage.cu)
- [plugin/common/nmsHelper.cpp](plugin/common/nmsHelper.cpp)
- [plugin/common/plugin.cpp](plugin/common/plugin.cpp)
- [plugin/common/templates.h](plugin/common/templates.h)
- [plugin/efficientNMSPlugin/EfficientNMSPlugin_PluginConfig.yaml](plugin/efficientNMSPlugin/EfficientNMSPlugin_PluginConfig.yaml)
- [plugin/efficientNMSPlugin/README.md](plugin/efficientNMSPlugin/README.md)
- [plugin/efficientNMSPlugin/efficientNMSInference.cu](plugin/efficientNMSPlugin/efficientNMSInference.cu)
- [plugin/efficientNMSPlugin/efficientNMSInference.h](plugin/efficientNMSPlugin/efficientNMSInference.h)
- [plugin/efficientNMSPlugin/efficientNMSParameters.h](plugin/efficientNMSPlugin/efficientNMSParameters.h)
- [plugin/efficientNMSPlugin/efficientNMSPlugin.cpp](plugin/efficientNMSPlugin/efficientNMSPlugin.cpp)
- [plugin/efficientNMSPlugin/efficientNMSPlugin.h](plugin/efficientNMSPlugin/efficientNMSPlugin.h)
- [plugin/efficientNMSPlugin/tftrt/CMakeLists.txt](plugin/efficientNMSPlugin/tftrt/CMakeLists.txt)
- [plugin/efficientNMSPlugin/tftrt/efficientNMSExplicitTFTRTPlugin.cpp](plugin/efficientNMSPlugin/tftrt/efficientNMSExplicitTFTRTPlugin.cpp)
- [plugin/efficientNMSPlugin/tftrt/efficientNMSExplicitTFTRTPlugin.h](plugin/efficientNMSPlugin/tftrt/efficientNMSExplicitTFTRTPlugin.h)
- [plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.cpp](plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.cpp)
- [plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.h](plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.h)
- [plugin/flattenConcat/flattenConcat.cpp](plugin/flattenConcat/flattenConcat.cpp)
- [plugin/gridAnchorPlugin/gridAnchorPlugin.cpp](plugin/gridAnchorPlugin/gridAnchorPlugin.cpp)
- [plugin/gridAnchorPlugin/gridAnchorPlugin.h](plugin/gridAnchorPlugin/gridAnchorPlugin.h)
- [plugin/groupNormalizationPlugin/groupNormalizationPlugin.cpp](plugin/groupNormalizationPlugin/groupNormalizationPlugin.cpp)
- [plugin/nvFasterRCNN/nvFasterRCNNPlugin.h](plugin/nvFasterRCNN/nvFasterRCNNPlugin.h)
- [plugin/priorBoxPlugin/priorBoxPlugin.cpp](plugin/priorBoxPlugin/priorBoxPlugin.cpp)
- [plugin/priorBoxPlugin/priorBoxPlugin.h](plugin/priorBoxPlugin/priorBoxPlugin.h)
- [plugin/regionPlugin/regionPlugin.cpp](plugin/regionPlugin/regionPlugin.cpp)
- [plugin/reorgPlugin/reorgPlugin.cpp](plugin/reorgPlugin/reorgPlugin.cpp)

</details>



## Purpose and scope

This page documents detection-related TensorRT plugins and their CUDA support: EfficientNMS and its TF-TRT compatibility variants, batched NMS kernels, prior-box and anchor generation, and related detection plugins named in the repository. The available source excerpts provide implementation detail for EfficientNMS, parts of the batched NMS kernels, PriorBox, and shared kernel interfaces; they do not expose the implementation bodies for every plugin named in this page’s scope.

`EfficientNMS_TRT` is deprecated since TensorRT 10.12, and the `EfficientNMS_ONNX_TRT` plugin was removed in TensorRT 10.16. The README identifies `INMSLayer` as the replacement for the removed ONNX plugin and as an appropriate replacement for `EfficientNMS_TRT`. [plugin/efficientNMSPlugin/README.md:1-3]()

Sources: [plugin/efficientNMSPlugin/README.md:1-3]()

## Overview

The detection plugin set spans two complementary kinds of work:

- **Detection post-processing:** threshold scores, rank candidates, suppress overlapping boxes, and assemble per-image outputs. The shared kernel API exposes `sortScoresPerClass`, `allClassNMS`, `sortScoresPerImage`, and `gatherTopDetections` entry points. [plugin/common/kernels/kernel.h:40-72]()
- **Detection inputs and transforms:** generate prior boxes or anchors, transform feature-map data, and produce region-proposal or detection tensors. The shared kernel API declares `priorBoxInference`, `anchorGridInference`, `regionInference`, `reorgInference`, and `bboxDeltas2Proposals`. [plugin/common/kernels/kernel.h:95-137]()

EfficientNMS supports standard box-and-score inputs and a fused box-decoder mode that also accepts anchors. Its README describes the plugin as intended for EfficientDet and also applicable to SSD and Faster R-CNN. [plugin/efficientNMSPlugin/README.md:23-37]()

Sources: [plugin/efficientNMSPlugin/README.md:23-37](), [plugin/common/kernels/kernel.h:40-72](), [plugin/common/kernels/kernel.h:95-137]()

## Plugin Architecture

The following diagram connects detection-stage concepts to the implementation symbols visible in the supplied source excerpts. The shared kernel declarations are the interface boundary for the batched-NMS and detection utility functions. [plugin/common/kernels/kernel.h:40-72]()

**Diagram: Detection operations and code entities**

```mermaid
flowchart LR
    DetectionInputs["Detection boxes and scores"] --> EfficientNMSPlugin["EfficientNMSPlugin"]
    EfficientNMSPlugin --> EfficientNMSInference["EfficientNMSInference"]
    EfficientNMSInference --> DetectionOutputs["Detection outputs"]
    DetectionInputs --> sortScoresPerClass["sortScoresPerClass"]
    sortScoresPerClass --> allClassNMS["allClassNMS"]
    allClassNMS --> sortScoresPerImage["sortScoresPerImage"]
    sortScoresPerImage --> gatherTopDetections["gatherTopDetections"]
    gatherTopDetections --> DetectionOutputs
    FeatureMap["Feature map"] --> PriorBox["PriorBox"]
    PriorBox --> priorBoxInference["priorBoxInference"]
    FeatureMap --> anchorGridInference["anchorGridInference"]
    FeatureMap --> regionInference["regionInference"]
    FeatureMap --> reorgInference["reorgInference"]
```

Sources: [plugin/efficientNMSPlugin/efficientNMSPlugin.cpp:18-27](), [plugin/efficientNMSPlugin/efficientNMSInference.cu:18-23](), [plugin/common/kernels/kernel.h:40-72](), [plugin/common/kernels/kernel.h:95-109]()

## Batched NMS Plugin and CUDA Kernels

### Kernel roles and data flow

`kernel.h` declares the public shared-kernel interfaces for the batched NMS sequence. `sortScoresPerClass` takes class scores, a background label, a confidence threshold, workspace, score precision/shift controls, and an index array. `allClassNMS` consumes boxes and pre-NMS score/index buffers and produces post-NMS score/index buffers. `sortScoresPerImage` sorts per-image candidate results, while `gatherTopDetections` assembles the retained detections and count. [plugin/common/kernels/kernel.h:40-72]()

The visible `sortScoresPerClass.cu` implementation prepares data for CUB radix sorting. `prepareSortData` clears background-class and below-threshold entries by assigning the score shift and index `-1`; eligible scores are shifted and their indices retained. The wrapper lays out temporary scores, indices, offsets, and CUB workspace in the caller-provided workspace, then launches the preparation kernel. [plugin/common/kernels/sortScoresPerClass.cu:49-134](), [plugin/common/kernels/sortScoresPerClass.cu:136-169]()

The visible portion of `allClassNMS.cu` defines box-size, intersection, and IoU helpers used by its NMS kernel. Invalid boxes have zero area; intersection returns an empty box when coordinates do not overlap. IoU accounts for normalized coordinates and an optional Caffe-style convention. The kernel begins processing per-image/per-class regions and receives thresholds, location-sharing behavior, box data, scores, and index buffers. [plugin/common/kernels/allClassNMS.cu:25-47](), [plugin/common/kernels/allClassNMS.cu:49-70](), [plugin/common/kernels/allClassNMS.cu:124-159](), [plugin/common/kernels/allClassNMS.cu:172-187]()

`gatherTopDetections_kernel` iterates over images and retained candidates. For a valid index it maps the candidate to its box and class, subtracts the score shift, clips coordinates with `__saturatef`, writes the seven-field detection record, and increments the per-image keep count. An invalid index produces a sentinel record with label `-1` and zero score/coordinates. [plugin/common/kernels/gatherTopDetections.cu:40-112]()

Sources: [plugin/common/kernels/kernel.h:40-72](), [plugin/common/kernels/sortScoresPerClass.cu:49-134](), [plugin/common/kernels/sortScoresPerClass.cu:136-169](), [plugin/common/kernels/allClassNMS.cu:25-70](), [plugin/common/kernels/allClassNMS.cu:124-159](), [plugin/common/kernels/allClassNMS.cu:172-187](), [plugin/common/kernels/gatherTopDetections.cu:40-112]()

### Batched NMS data-flow diagram

**Diagram: Shared batched-NMS kernel pipeline**

```mermaid
flowchart LR
    Scores["Confidence scores"] --> sortScoresPerClass["sortScoresPerClass"]
    Boxes["Bounding boxes"] --> allClassNMS["allClassNMS"]
    sortScoresPerClass --> SortedScores["Sorted score and index buffers"]
    SortedScores --> allClassNMS
    allClassNMS --> PerClassResults["Post-NMS scores and indices"]
    PerClassResults --> sortScoresPerImage["sortScoresPerImage"]
    sortScoresPerImage --> PerImageResults["Per-image sorted candidates"]
    PerImageResults --> gatherTopDetections["gatherTopDetections"]
    Boxes --> gatherTopDetections
    gatherTopDetections --> DetectionRecords["Detection records and keepCount"]
```

Sources: [plugin/common/kernels/kernel.h:40-72](), [plugin/common/kernels/sortScoresPerClass.cu:136-169](), [plugin/common/kernels/gatherTopDetections.cu:40-112]()

## EfficientNMS Plugin

### Class and compatibility modes

`EfficientNMSPlugin` is an `IPluginV2DynamicExt` implementation. Its header defines plugin identity/version methods, output-type and output-dimension methods, configuration and format checks, workspace sizing, enqueue, clone, serialization, and namespace handling. The class is explicitly marked deprecated since TensorRT 10.12, with `INMSLayer` named as the replacement. [plugin/efficientNMSPlugin/efficientNMSPlugin.h:30-74]()

The implementation registers the plugin identity as `EfficientNMS_TRT`, version `1`. It stores an `EfficientNMSParameters` value, serializes that structure, and restores it during deserialization. Standard mode reports four outputs; when `outputONNXIndices` is enabled it reports one output for ONNX NonMaxSuppression compatibility. [plugin/efficientNMSPlugin/efficientNMSPlugin.cpp:28-50](), [plugin/efficientNMSPlugin/efficientNMSPlugin.cpp:52-72]()

The README documents two input configurations:

| Mode | Inputs | Description |
|---|---|---|
| Standard NMS | Boxes and scores | Boxes contain final coordinates. |
| Fused box decoder | Localization predictions, scores, and anchors | The plugin decodes box offsets against anchors as part of NMS. |

The box input can be `[batch_size, number_boxes, 4]` for shared class locations or `[batch_size, number_boxes, number_classes, 4]` for class-specific boxes. Scores have shape `[batch_size, number_boxes, number_classes]`; optional anchors have shape `[1, number_boxes, 4]` or `[batch_size, number_boxes, 4]`. [plugin/efficientNMSPlugin/README.md:29-64]()

Sources: [plugin/efficientNMSPlugin/efficientNMSPlugin.h:30-74](), [plugin/efficientNMSPlugin/efficientNMSPlugin.cpp:28-72](), [plugin/efficientNMSPlugin/README.md:29-64]()

### Output dimensions, types, and initialization

In standard mode the plugin produces `num_detections`, `detection_boxes`, `detection_scores`, and `detection_classes`. The README gives their shapes as `[batch_size, 1]`, `[batch_size, max_output_boxes, 4]`, `[batch_size, max_output_boxes]`, and `[batch_size, max_output_boxes]`; the count and classes are `int32`, while boxes and scores use `float32` or `float16`. [plugin/efficientNMSPlugin/README.md:80-95]()

`getOutputDimensions` expresses output sizes using TensorRT dimension expressions. For per-class padding, it computes the output-box upper bound as the minimum of configured `numOutputBoxes` and `numOutputBoxesPerClass * numClasses`. In ONNX-indices mode the output is a two-dimensional tensor with a trailing dimension of three; in standard mode it defines count, boxes, scores, and classes dimensions separately. [plugin/efficientNMSPlugin/efficientNMSPlugin.cpp:166-216]()

The output-type method returns `INT32` for ONNX indices. In standard mode outputs 0 and 3 (count and classes) are `INT32`; the remaining outputs use the first input’s data type. Initialization queries CUDA device properties and sets `numSelectedBoxes` to 5000 when `regsPerBlock >= 65536`, otherwise 2000. [plugin/efficientNMSPlugin/efficientNMSPlugin.cpp:62-94](), [plugin/efficientNMSPlugin/efficientNMSPlugin.cpp:133-149]()

Sources: [plugin/efficientNMSPlugin/README.md:80-95](), [plugin/efficientNMSPlugin/efficientNMSPlugin.cpp:62-94](), [plugin/efficientNMSPlugin/efficientNMSPlugin.cpp:133-149](), [plugin/efficientNMSPlugin/efficientNMSPlugin.cpp:166-216]()

### EfficientNMS CUDA inference path

`EfficientNMSInference.cu` contains device helpers for IoU, box decoding, candidate mapping, and result writing. IoU is computed in `BoxCorner` form after reordering coordinates; non-positive intersection or union areas return zero. `DecodeBoxes` either wraps input boxes directly or decodes localization predictions against anchors. [plugin/efficientNMSPlugin/efficientNMSInference.cu:30-67]()

`MapNMSData` maps a sorted candidate back through sorted scores and indices to its class, anchor, and original box location. It handles both shared-location and class-specific box layouts, as well as shared or per-image anchors. `WriteNMSResult` writes score, class, and box outputs, optionally applies sigmoid or score adjustment, optionally clips boxes to `[0,1]`, and updates the per-image detection count. [plugin/efficientNMSPlugin/efficientNMSInference.cu:69-116](), [plugin/efficientNMSPlugin/efficientNMSInference.cu:118-146]()

For ONNX-index output, `WriteONNXResult` atomically reserves an output row and writes `[image, class, box]` indices. `PadONNXResult` extends the final valid row to the configured output length when at least one result exists. [plugin/efficientNMSPlugin/efficientNMSInference.cu:148-175]()

Sources: [plugin/efficientNMSPlugin/efficientNMSInference.cu:30-67](), [plugin/efficientNMSPlugin/efficientNMSInference.cu:69-116](), [plugin/efficientNMSPlugin/efficientNMSInference.cu:118-175]()

## TF-TRT CombinedNMS Variants

The TF-TRT implicit-batch plugin is named `EfficientNMS_Implicit_TF_TRT`, version `1`. Its source explicitly describes it as CombinedNMS compatibility for TF-TRT implicit-batch mode and legacy backward compatibility. It has four outputs and invokes `EfficientNMSInference` with boxes and scores from its two inputs and no anchors. [plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.cpp:24-37](), [plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.cpp:66-68](), [plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.cpp:169-186]()

Its output-dimension method returns a scalar-like count dimension, `[numOutputBoxes, 4]` boxes, and `[numOutputBoxes]` scores and classes. When per-class padding is enabled, it can reduce `numOutputBoxes` to `numOutputBoxesPerClass * numClasses`. [plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.cpp:112-162]()

The README deprecates both `EfficientNMS_Explicit_TF_TRT` and `EfficientNMS_Implicit_TF_TRT` since TensorRT 10.12. The supplied excerpts identify the explicit variant’s source file but do not include its implementation, so its detailed execution behavior is not described here. [plugin/efficientNMSPlugin/README.md:1-3](), [plugin/efficientNMSPlugin/README.md:19-25]()

Sources: [plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.cpp:24-37](), [plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.cpp:66-68](), [plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.cpp:112-186](), [plugin/efficientNMSPlugin/README.md:1-3](), [plugin/efficientNMSPlugin/README.md:19-25]()

## PriorBox and GridAnchor

### PriorBox

`PriorBox` implements the `IPluginV2Ext` interface and has a corresponding `PriorBoxPluginCreator`. The class exposes output dimensions, initialization, enqueue, serialization, format support, configuration, and context attachment methods. Its stored state includes `PriorBoxParameters`, feature-map height and width, prior count, host copies of min/max sizes and aspect ratios, and GPU `Weights` buffers for those arrays. [plugin/priorBoxPlugin/priorBoxPlugin.h:30-103](), [plugin/priorBoxPlugin/priorBoxPlugin.h:105-124]()

Construction copies the parameter arrays into plugin-owned vectors and calls `setupDeviceMemory`. That helper validates positive minimum sizes, builds an aspect-ratio set that includes `1.0`, removes duplicates, optionally adds reciprocal ratios when `flip` is enabled, and calculates priors per feature-map cell. If max sizes are supplied, their count must match the min-size count and each max size must exceed its corresponding min size; each adds a prior. [plugin/priorBoxPlugin/priorBoxPlugin.cpp:35-55](), [plugin/priorBoxPlugin/priorBoxPlugin.cpp:57-135]()

`getOutputDimensions` requires two input dimensions, takes height and width from the first input, and returns one output shaped as `Dims3(2, H * W * numPriors * 4, 1)`. The source comments identify the two output channels as prior coordinates and variance values. The shared kernel API declares `priorBoxInference` as the inference entry point. [plugin/priorBoxPlugin/priorBoxPlugin.cpp:168-188](), [plugin/common/kernels/kernel.h:95-97]()

Sources: [plugin/priorBoxPlugin/priorBoxPlugin.h:30-103](), [plugin/priorBoxPlugin/priorBoxPlugin.h:105-124](), [plugin/priorBoxPlugin/priorBoxPlugin.cpp:35-55](), [plugin/priorBoxPlugin/priorBoxPlugin.cpp:57-135](), [plugin/priorBoxPlugin/priorBoxPlugin.cpp:168-188](), [plugin/common/kernels/kernel.h:95-97]()

### GridAnchor

The shared kernel interface declares `anchorGridInference`, which takes `GridAnchorParameters`, aspect-ratio and scale inputs, and an output buffer. The supplied source excerpts do not include the `GridAnchor` plugin class implementation or the CUDA kernel body, so this documents the available inference boundary rather than its anchor-coordinate algorithm. [plugin/common/kernels/kernel.h:104-105]()

Sources: [plugin/common/kernels/kernel.h:104-105]()

## Region, Reorg, and FlattenConcat

### Region and Reorg

The shared kernel API declares `regionInference` with batch, channel, spatial, class/coordinate, softmax-tree, input, and output arguments. It also declares `reorgInference` with batch, channel, height, width, stride, and input/output arguments. These signatures identify the respective inference boundaries; the supplied excerpts do not include the kernel bodies or complete plugin classes. [plugin/common/kernels/kernel.h:101-109]()

Sources: [plugin/common/kernels/kernel.h:101-109]()

### FlattenConcat

`plugin/flattenConcat/flattenConcat.cpp` is listed among the detection-plugin cluster files, but its contents were not supplied. Accordingly, this page does not infer its tensor layout, implementation, or execution behavior.

Sources: No supplied line-numbered source excerpt for `plugin/flattenConcat/flattenConcat.cpp`.

## nvFasterRCNN Plugins

The repository’s detection-plugin cluster includes `plugin/nvFasterRCNN/nvFasterRCNNPlugin.h`. The shared kernel declarations include `bboxDeltas2Proposals`, which accepts batch size, anchor count, feature-map dimensions, stride, image information, anchors, box deltas, layouts, and proposal output buffers. The visible declarations establish proposal-generation support but do not expose the nvFasterRCNN plugin class implementation or call sites. [plugin/common/kernels/kernel.h:122-137]()

Sources: [plugin/common/kernels/kernel.h:122-137]()

## Implementation reference map

| Code entity | Role documented by the supplied excerpts |
|---|---|
| `EfficientNMSPlugin` | Dynamic plugin class; plugin identity, serialization, output typing and dimensions, and initialization. [plugin/efficientNMSPlugin/efficientNMSPlugin.h:30-74](), [plugin/efficientNMSPlugin/efficientNMSPlugin.cpp:28-94]() |
| `EfficientNMSInference.cu` helpers | IoU, box decoding and mapping, standard output writing, and ONNX-index output writing. [plugin/efficientNMSPlugin/efficientNMSInference.cu:30-175]() |
| `EfficientNMSImplicitTFTRTPlugin` | Legacy implicit-batch TF-TRT CombinedNMS compatibility; four outputs and a call to `EfficientNMSInference`. [plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.cpp:24-37](), [plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.cpp:169-186]() |
| `sortScoresPerClass` | Filters and prepares scores/indices and lays out CUB radix-sort workspace. [plugin/common/kernels/sortScoresPerClass.cu:49-134](), [plugin/common/kernels/sortScoresPerClass.cu:136-169]() |
| `allClassNMS` | Shared per-class NMS entry point; its CUDA source includes box intersection and IoU helpers. [plugin/common/kernels/kernel.h:40-43](), [plugin/common/kernels/allClassNMS.cu:25-70]() |
| `gatherTopDetections` | Produces detection records and per-image valid-result counts. [plugin/common/kernels/gatherTopDetections.cu:40-112]() |
| `PriorBox` | Prior-generation plugin with owned parameter arrays and calculated output dimensions. [plugin/priorBoxPlugin/priorBoxPlugin.h:30-103](), [plugin/priorBoxPlugin/priorBoxPlugin.cpp:57-135](), [plugin/priorBoxPlugin/priorBoxPlugin.cpp:168-188]() |
| `priorBoxInference`, `anchorGridInference`, `regionInference`, `reorgInference`, `bboxDeltas2Proposals` | Shared inference interfaces for prior boxes, grid anchors, region processing, reorganization, and proposal generation. [plugin/common/kernels/kernel.h:95-137]() |

Sources: [plugin/efficientNMSPlugin/efficientNMSPlugin.h:30-74](), [plugin/efficientNMSPlugin/efficientNMSPlugin.cpp:28-94](), [plugin/efficientNMSPlugin/efficientNMSInference.cu:30-175](), [plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.cpp:24-37](), [plugin/efficientNMSPlugin/tftrt/efficientNMSImplicitTFTRTPlugin.cpp:169-186](), [plugin/common/kernels/sortScoresPerClass.cu:49-169](), [plugin/common/kernels/allClassNMS.cu:25-70](), [plugin/common/kernels/gatherTopDetections.cu:40-112](), [plugin/priorBoxPlugin/priorBoxPlugin.h:30-103](), [plugin/priorBoxPlugin/priorBoxPlugin.cpp:57-188](), [plugin/common/kernels/kernel.h:95-137]()

---

# Page: Mask R-CNN and ROI Plugins

# Mask R-CNN and ROI Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/common/kernels/maskRCNNKernels.cu](plugin/common/kernels/maskRCNNKernels.cu)
- [plugin/common/kernels/maskRCNNKernels.h](plugin/common/kernels/maskRCNNKernels.h)
- [plugin/cropAndResizePlugin/cropAndResizePlugin.h](plugin/cropAndResizePlugin/cropAndResizePlugin.h)
- [plugin/detectionLayerPlugin/README.md](plugin/detectionLayerPlugin/README.md)
- [plugin/detectionLayerPlugin/detectionLayerPlugin.cpp](plugin/detectionLayerPlugin/detectionLayerPlugin.cpp)
- [plugin/detectionLayerPlugin/detectionLayerPlugin.h](plugin/detectionLayerPlugin/detectionLayerPlugin.h)
- [plugin/generateDetectionPlugin/CMakeLists.txt](plugin/generateDetectionPlugin/CMakeLists.txt)
- [plugin/generateDetectionPlugin/README.md](plugin/generateDetectionPlugin/README.md)
- [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp](plugin/generateDetectionPlugin/generateDetectionPlugin.cpp)
- [plugin/generateDetectionPlugin/generateDetectionPlugin.h](plugin/generateDetectionPlugin/generateDetectionPlugin.h)
- [plugin/multilevelCropAndResizePlugin/CMakeLists.txt](plugin/multilevelCropAndResizePlugin/CMakeLists.txt)
- [plugin/multilevelCropAndResizePlugin/README.md](plugin/multilevelCropAndResizePlugin/README.md)
- [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp](plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp)
- [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.h](plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.h)
- [plugin/multilevelProposeROI/MultilevelProposeROI_PluginConfig.yaml](plugin/multilevelProposeROI/MultilevelProposeROI_PluginConfig.yaml)
- [plugin/multilevelProposeROI/README.md](plugin/multilevelProposeROI/README.md)
- [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp](plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp)
- [plugin/multilevelProposeROI/multilevelProposeROIPlugin.h](plugin/multilevelProposeROI/multilevelProposeROIPlugin.h)
- [plugin/proposalLayerPlugin/ProposalLayer_PluginConfig.yaml](plugin/proposalLayerPlugin/ProposalLayer_PluginConfig.yaml)
- [plugin/proposalLayerPlugin/README.md](plugin/proposalLayerPlugin/README.md)
- [plugin/proposalLayerPlugin/proposalLayerPlugin.cpp](plugin/proposalLayerPlugin/proposalLayerPlugin.cpp)
- [plugin/proposalLayerPlugin/proposalLayerPlugin.h](plugin/proposalLayerPlugin/proposalLayerPlugin.h)
- [plugin/pyramidROIAlignPlugin/README.md](plugin/pyramidROIAlignPlugin/README.md)
- [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.cpp](plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.cpp)
- [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.h](plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.h)
- [plugin/resizeNearestPlugin/resizeNearestPlugin.cpp](plugin/resizeNearestPlugin/resizeNearestPlugin.cpp)
- [plugin/resizeNearestPlugin/resizeNearestPlugin.h](plugin/resizeNearestPlugin/resizeNearestPlugin.h)
- [plugin/voxelGeneratorPlugin/voxelGenerator.h](plugin/voxelGeneratorPlugin/voxelGenerator.h)

</details>



## Purpose and scope

This section documents the Mask R-CNN and ROI-related plugin implementations represented in the supplied source excerpts: `MultilevelProposeROI`, `MultilevelCropAndResize`, `GenerateDetection`, `ProposalLayer`, `PyramidROIAlign`, and the shared `maskRCNNKernels`. The requested plugin family also includes `DetectionLayer`, `CropAndResize`, and `ResizeNearest`; their filenames are identified in the supplied file list, but their implementations and line-numbered contents are not included here, so implementation details for those plugins are not asserted below.

The plugins shown are TensorRT `IPluginV2Ext` implementations. Their creators expose plugin names, versions, and attribute fields, while the plugin classes provide lifecycle, shape, format, serialization, and enqueue interfaces. [plugin/multilevelProposeROI/multilevelProposeROIPlugin.h:35-90](), [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.h:36-90](), [plugin/generateDetectionPlugin/generateDetectionPlugin.h:36-91](), [plugin/proposalLayerPlugin/proposalLayerPlugin.h:34-92](), [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.h:35-90]()

Sources: [plugin/multilevelProposeROI/multilevelProposeROIPlugin.h:35-90](), [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.h:36-90](), [plugin/generateDetectionPlugin/generateDetectionPlugin.h:36-91](), [plugin/proposalLayerPlugin/proposalLayerPlugin.h:34-92](), [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.h:35-90]()

## Pipeline map

The plugins fit into two related paths. In the multilevel proposal path, `MultilevelProposeROI` creates candidate ROIs from RPN predictions and generated pyramid anchors; `MultilevelCropAndResize` consumes ROIs and five feature maps to produce pooled ROI features. In the detection path, `ProposalLayer` creates first-stage ROI candidates from RPN objectness scores, refinement deltas, and predefined anchors, while `GenerateDetection` configures detection filtering and NMS parameters. The supplied sources establish these roles and interfaces but do not establish every model-level connection between plugins. [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp:130-158](), [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:184-223](), [plugin/proposalLayerPlugin/README.md:14-29](), [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp:127-150]()

### Diagram: pipeline concepts mapped to code entities

```mermaid
flowchart LR
    RPN["RPN scores and deltas"] --> PL["ProposalLayer"]
    ANCHORS["Generated pyramid anchors"] --> PL
    RPN2["Multilevel RPN predictions"] --> MP["MultilevelProposeROI"]
    ANCHORS2["generate_pyramid_anchors()"] --> MP
    MP --> ROIS["ROI candidates"]
    ROIS --> MCR["MultilevelCropAndResize"]
    P2P6["p2, p3, p4, p5, p6 feature maps"] --> MCR
    MCR --> POOLED["Pooled ROI features"]
    DET["Detection inputs"] --> GD["GenerateDetection"]
    GD --> NMS["RefineNMSParameters"]
```

Sources: [plugin/proposalLayerPlugin/README.md:14-29](), [plugin/proposalLayerPlugin/proposalLayerPlugin.h:89-108](), [plugin/multilevelProposeROI/multilevelProposeROIPlugin.h:88-115](), [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:184-223](), [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp:127-150]()

## Plugin creators and configuration

The plugin creators publish attribute metadata through `PluginFieldCollection`, validate required fields, and construct plugin instances. The plugin names and version strings in the supplied implementations are `MultilevelProposeROI_TRT` version `1`, `MultilevelCropAndResize_TRT` version `1`, `GenerateDetection_TRT` version `1`, and `ProposalLayer_TRT` version `1`. [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp:34-65](), [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:31-60](), [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp:31-63](), [plugin/proposalLayerPlugin/proposalLayerPlugin.cpp:32-62]()

| Plugin | Creator fields visible in source | Construction and validation notes |
|---|---|---|
| `MultilevelProposeROI` | `prenms_topk`, `keep_topk`, `fg_threshold`, `iou_threshold`, `image_size` | Requires the four proposal/NMS fields; defaults `image_size` from `TLTMaskRCNNConfig::IMAGE_SHAPE`. Constructor validates positive top-K values, thresholds, and a positive 3D image shape. [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp:40-50](), [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp:68-107](), [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp:130-145]() |
| `MultilevelCropAndResize` | `pooled_size`, `image_size` | Requires `pooled_size`; defaults image shape from `TLTMaskRCNNConfig::IMAGE_SHAPE`. Constructor requires positive pooled size and a positive 3D image shape. [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:37-45](), [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:62-87](), [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:110-122]() |
| `GenerateDetection` | `num_classes`, `keep_topk`, `score_threshold`, `iou_threshold`, `image_size` | Requires the four detection/NMS fields; defaults image shape from `TLTMaskRCNNConfig::IMAGE_SHAPE`. Constructor sets background label ID to `0` and validates class count, top-K, thresholds, and image shape. [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp:37-48](), [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp:65-104](), [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp:127-150]() |
| `ProposalLayer` | `prenms_topk`, `keep_topk`, `iou_threshold`, `image_size` | Requires pre-NMS top-K, keep top-K, and IoU threshold; defaults image shape from `MaskRCNNConfig::IMAGE_SHAPE`. Its constructor validates image channel count of 3 and caps pre-NMS top-K at 1024. [plugin/proposalLayerPlugin/proposalLayerPlugin.cpp:38-48](), [plugin/proposalLayerPlugin/proposalLayerPlugin.cpp:65-98](), [plugin/proposalLayerPlugin/proposalLayerPlugin.cpp:120-144]() |
| `PyramidROIAlign` | `fpn_scale`, `pooled_size`, `image_size`, coordinate flags, `sampling_ratio`, `legacy` | Creator defaults include pooled size 7, FPN scale 224, absolute coordinates enabled, sampling ratio 0, and legacy disabled; it validates supplied sizes and sampling ratio. [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.cpp:35-50](), [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.cpp:67-143]() |

The creator implementations also provide `deserializePlugin` methods that reconstruct plugin objects from serialized data. For example, the `MultilevelCropAndResizePluginCreator` returns a `MultilevelCropAndResize(data, length)` instance, and the same pattern is present in the supplied `GenerateDetection`, `ProposalLayer`, and `PyramidROIAlign` creator excerpts. [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:96-108](), [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp:113-125](), [plugin/proposalLayerPlugin/proposalLayerPlugin.cpp:107-118](), [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.cpp:152-164]()

Sources: [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp:34-107](), [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp:130-145](), [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:31-122](), [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp:31-150](), [plugin/proposalLayerPlugin/proposalLayerPlugin.cpp:32-144](), [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.cpp:35-143]()

## `MultilevelProposeROI`

`MultilevelProposeROI` is an `IPluginV2Ext` plugin with one output. Its constructor stores pre-NMS and final top-K limits, foreground and IoU thresholds, and the image dimensions; configures `RefineNMSParameters` with one class and background label `-1`; sets the plugin’s working type to float; derives the feature-level count from `TLTMaskRCNNConfig::MAX_LEVEL` and `MIN_LEVEL`; and calls `generate_pyramid_anchors`. [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp:130-162]()

The creator accepts `prenms_topk`, `keep_topk`, `fg_threshold`, and `iou_threshold` as required fields. `image_size` is optional in the creator path and starts from `TLTMaskRCNNConfig::IMAGE_SHAPE`; if supplied, its three integer dimensions replace that default. The plugin validates pre-NMS top-K as positive and no greater than 4096, final top-K as positive, both thresholds as nonnegative, and all three image dimensions as positive. [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp:68-107](), [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp:130-145]()

The class declaration shows persistent proposal state: per-level anchor counts and host anchor boxes, device anchor boxes, valid counts, float and half temporary score/box buffers, regression weights, image dimensions, and `RefineNMSParameters`. The class exposes `check_valid_inputs` and `generate_pyramid_anchors` alongside the standard plugin methods. [plugin/multilevelProposeROI/multilevelProposeROIPlugin.h:88-117]()

During `initialize`, the implementation allocates and copies four unit regression weights to device memory, initializes per-batch valid counts to `mPreNMSTopK`, and begins copying generated anchor data to device buffers for each feature level. [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp:165-185]()

Sources: [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp:68-107](), [plugin/multilevelProposeROI/multilevelProposeROIPlugin.cpp:130-185](), [plugin/multilevelProposeROI/multilevelProposeROIPlugin.h:35-117]()

## `ProposalLayer`

`ProposalLayer` is the first-stage candidate-generation plugin described by its README: it uses RPN `object_score`, RPN `object_delta`, and predefined anchors to generate ROI candidates. The documented input layouts are `[N, anchors, 2, 1]` for objectness scores and `[N, anchors, 4, 1]` for deltas `[dy, dx, dh, dw]`; the documented output is `[N, keep_topk, 4]` with ROI coordinates `[y1, x1, y2, x2]`. [plugin/proposalLayerPlugin/README.md:14-29]()

The creator requires `prenms_topk`, `keep_topk`, and `iou_threshold`, and accepts optional `image_size` defaulting to `MaskRCNNConfig::IMAGE_SHAPE`. The constructor configures one class, background label `-1`, score threshold `0.0`, and the requested IoU threshold; validates positive top-K values and IoU threshold; limits `prenms_topk` to 1024; and requires a 3D image shape with channel dimension 3. [plugin/proposalLayerPlugin/proposalLayerPlugin.cpp:65-98](), [plugin/proposalLayerPlugin/proposalLayerPlugin.cpp:120-144]()

At initialization, the plugin allocates a device valid-count buffer initialized to the pre-NMS top-K value for each maximum batch entry. It also allocates device anchor storage and copies the generated host anchor array into each batch slot. [plugin/proposalLayerPlugin/proposalLayerPlugin.cpp:151-171]()

The README marks `ProposalLayer` deprecated since TensorRT 10.12 and states that it will be removed in a future release with no planned alternative. It also documents the 1024 pre-NMS/top-K-related anchor limitation, and identifies `sampleUffMaskRCNN` as a use case. [plugin/proposalLayerPlugin/README.md:1-3](), [plugin/proposalLayerPlugin/README.md:14-16](), [plugin/proposalLayerPlugin/README.md:54-65]()

Sources: [plugin/proposalLayerPlugin/README.md:1-29](), [plugin/proposalLayerPlugin/README.md:54-65](), [plugin/proposalLayerPlugin/proposalLayerPlugin.cpp:65-98](), [plugin/proposalLayerPlugin/proposalLayerPlugin.cpp:120-171](), [plugin/proposalLayerPlugin/proposalLayerPlugin.h:34-108]()

## `MultilevelCropAndResize`

`MultilevelCropAndResize` has one output and stores pooled dimensions, input spatial dimensions, a feature-level count of five, per-level spatial sizes, ROI count, feature length, precision, and a threshold used for level selection. The constructor makes the pooled output square from `pooled_size`, stores image height and width from the supplied CHW shape, and sets `mThresh` to `(224 * 224) / 4.0F`. [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:110-127](), [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.h:88-102]()

Input validation describes the expected arrangement: one ROI tensor followed by five feature maps (`p2` through `p6`). The ROI tensor must have rank 2 with its second dimension equal to 4. Each feature map must be rank 3, and all feature maps must have the same channel count. [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:184-202]()

The output dimensions are rank 4: ROI count from the first dimension of the ROI tensor, feature length from the channel dimension of the first feature map, and height/width from the configured pooled size. The plugin advertises linear float or half support; its workspace size is zero and `initialize` returns success without additional setup. [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:124-149](), [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:184-223]()

Sources: [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:110-149](), [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.cpp:184-223](), [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.h:36-102]()

## `GenerateDetection`

`GenerateDetection` exposes one output and stores class count, keep top-K, score and IoU thresholds, maximum batch size, anchor count, valid-count storage, regression weights, image dimensions, and `RefineNMSParameters`. Its class declaration exposes the standard `IPluginV2Ext` lifecycle, enqueue, serialization, format, cloning, namespace, and configuration methods. [plugin/generateDetectionPlugin/generateDetectionPlugin.h:36-108]()

The creator requires `num_classes`, `keep_topk`, `score_threshold`, and `iou_threshold`; `image_size` defaults to `TLTMaskRCNNConfig::IMAGE_SHAPE` and can be supplied as three integer dimensions. The constructor sets background label `0`, copies the values into `RefineNMSParameters`, and validates positive class count and keep top-K, nonnegative score threshold, positive IoU threshold, and positive 3D image dimensions. [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp:65-104](), [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp:127-150]()

Initialization copies `TLTMaskRCNNConfig::DETECTION_REG_WEIGHTS` to device memory and initializes the per-batch valid counts to `mAnchorsCnt`. The implementation excerpt shows float linear format support. [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp:157-185]()

Sources: [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp:65-104](), [plugin/generateDetectionPlugin/generateDetectionPlugin.cpp:127-185](), [plugin/generateDetectionPlugin/generateDetectionPlugin.h:36-108]()

## `PyramidROIAlign`

`PyramidROIAlign` is declared as an `IPluginV2Ext` plugin and marked deprecated with the reason “Outdated use case. No alternatives planned.” Its creator supports configurable pooling size, FPN scale, image dimensions, coordinate interpretation and transformations, sampling ratio, and a legacy mode. [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.h:35-46](), [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.h:92-129]()

When fields are omitted, the creator initializes pooled size to 7, transform mode to 2, absolute coordinates to true, coordinate swapping and plus-one adjustment to false, legacy mode to false, sampling ratio to 0, image size from `MaskRCNNConfig::IMAGE_SHAPE`, and FPN scale to 224. Supplied integer fields are checked; `fpn_scale`, `pooled_size`, image dimensions, and sampling ratio receive positive/nonnegative validation as appropriate. [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.cpp:67-143]()

The class stores pooled and image dimensions, feature length, ROI count, FPN scale, coordinate options, sampling ratio, legacy mode, and feature-map spatial sizes. Its declaration sets the feature-map count to four. [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.h:88-107]()

Sources: [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.cpp:67-143](), [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.h:35-46](), [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.h:88-107]()

## Shared `maskRCNNKernels`

The Mask R-CNN kernel source includes CUDA, CUB, and Thrust support and defines shared box and reduction utilities. `BBoxT` stores box coordinates as `y1`, `x1`, `y2`, and `x2`. The half-precision helpers `mul_fb` and `add_fb` use native half arithmetic for CUDA architectures at least 530 and fall back to float conversion for older architectures. [plugin/common/kernels/maskRCNNKernels.cu:18-62]()

The visible kernels include `argMaxReset_kernel`, which retains the score for each sample’s selected class and zeros other class scores, `resetMemValue_kernel`, which fills output memory with a value (including a half specialization), and `argMaxGroup_kernel`, which performs a block reduction over classes and writes the winning score, label, and corresponding four-coordinate box. `argMaxGroup_kernel` uses `cub::BlockReduce` and per-sample valid counts. [plugin/common/kernels/maskRCNNKernels.cu:64-118](), [plugin/common/kernels/maskRCNNKernels.cu:119-185]()

The shared header is included by the visible plugin headers for `MultilevelProposeROI`, `MultilevelCropAndResize`, `GenerateDetection`, `ProposalLayer`, and `PyramidROIAlign`, establishing it as a common kernel dependency for this plugin group. The supplied excerpt does not include the complete kernel declarations or the later kernel implementations, so this page limits kernel-level descriptions to the visible portion. [plugin/multilevelProposeROI/multilevelProposeROIPlugin.h:26-29](), [plugin/multilevelCropAndResizePlugin/multilevelCropAndResizePlugin.h:26-29](), [plugin/generateDetectionPlugin/generateDetectionPlugin.h:26-29](), [plugin/proposalLayerPlugin/proposalLayerPlugin.h:25-28](), [plugin/pyramidROIAlignPlugin/pyramidROIAlignPlugin.h:25-28](), [plugin/common/kernels/maskRCNNKernels.cu:18-185]()

### Diagram: visible `maskRCNNKernels.cu` operations

```mermaid
flowchart TD
    SCORES["in_scores"] --> RESET["argMaxReset_kernel"]
    MAXIDX["maxIdx"] --> RESET
    RESET --> FILTERED["out_scores"]
    SCORES2["inScore"] --> ARGMAX["argMaxGroup_kernel"]
    BOXES["inBbox"] --> ARGMAX
    VALID["validSampleCount"] --> ARGMAX
    ARGMAX --> OS["outScore"]
    ARGMAX --> OL["outLabel"]
    ARGMAX --> OB["outBbox"]
    INPUT["memory pointer and fill value"] --> FILL["resetMemValue_kernel"]
    FILL --> CLEARED["filled output"]
```

Sources: [plugin/common/kernels/maskRCNNKernels.cu:64-118](), [plugin/common/kernels/maskRCNNKernels.cu:119-185]()

## Related plugin names with source details unavailable here

The requested cluster also names `DetectionLayer`, `CropAndResize`, and `ResizeNearest`. The supplied file list identifies `plugin/detectionLayerPlugin/detectionLayerPlugin.cpp`, `plugin/detectionLayerPlugin/detectionLayerPlugin.h`, `plugin/cropAndResizePlugin/cropAndResizePlugin.h`, and the `plugin/resizeNearestPlugin` source files, but does not provide their line-numbered contents. Consequently, their creator attributes, tensor layouts, kernel behavior, and plugin lifecycle details cannot be documented with the required code citations from the material available for this page.

Likewise, the supplied material lists README and configuration files for several plugins without showing their contents. No additional implementation claims are inferred from those filenames. 

Sources: [plugin/detectionLayerPlugin/detectionLayerPlugin.cpp](), [plugin/detectionLayerPlugin/detectionLayerPlugin.h](), [plugin/cropAndResizePlugin/cropAndResizePlugin.h](), [plugin/resizeNearestPlugin/resizeNearestPlugin.cpp](), [plugin/resizeNearestPlugin/resizeNearestPlugin.h]()

---

# Page: 3D Perception Plugins

# 3D Perception Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/common/checkMacrosPlugin.cpp](plugin/common/checkMacrosPlugin.cpp)
- [plugin/common/kernels/decodeBbox3DKernels.cu](plugin/common/kernels/decodeBbox3DKernels.cu)
- [plugin/common/kernels/pillarScatterKernels.cu](plugin/common/kernels/pillarScatterKernels.cu)
- [plugin/common/kernels/voxelGeneratorKernels.cu](plugin/common/kernels/voxelGeneratorKernels.cu)
- [plugin/cropAndResizePlugin/cropAndResizePlugin.cpp](plugin/cropAndResizePlugin/cropAndResizePlugin.cpp)
- [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp](plugin/decodeBbox3DPlugin/decodeBbox3D.cpp)
- [plugin/decodeBbox3DPlugin/decodeBbox3D.h](plugin/decodeBbox3DPlugin/decodeBbox3D.h)
- [plugin/nvFasterRCNN/nvFasterRCNNPlugin.cpp](plugin/nvFasterRCNN/nvFasterRCNNPlugin.cpp)
- [plugin/pillarScatterPlugin/pillarScatter.cpp](plugin/pillarScatterPlugin/pillarScatter.cpp)
- [plugin/pillarScatterPlugin/pillarScatter.h](plugin/pillarScatterPlugin/pillarScatter.h)
- [plugin/voxelGeneratorPlugin/voxelGenerator.cpp](plugin/voxelGeneratorPlugin/voxelGenerator.cpp)
- [scripts/stubify.sh](scripts/stubify.sh)

</details>



This page documents the LiDAR and point-cloud plugins `VoxelGeneratorPlugin`, `PillarScatterPlugin`, and `DecodeBbox3DPlugin`, including their tensor interfaces and the CUDA kernels visible in the provided source. It focuses on point-cloud voxelization, pillar-to-BEV scattering, and decoding network predictions into 3D detections.

Sources: [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:131-167](), [plugin/pillarScatterPlugin/pillarScatter.cpp:108-149](), [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:131-163]()

## Overview

The plugin interfaces describe a preprocessing path from point clouds to voxel features and a spatial feature grid. The detection decoder is a separate stage that accepts classification, box, and direction predictions and produces 3D box records. The available source shows these component interfaces and kernels; it does not establish that a particular model graph wires all three plugins together. [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:131-160](), [plugin/pillarScatterPlugin/pillarScatter.cpp:108-149](), [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:131-163]()

**Point-cloud and detection data flow (plugin entities)**

```mermaid
flowchart LR
    PointCloud["Point cloud points and point counts"] --> VoxelGeneratorPlugin["VoxelGeneratorPlugin"]
    VoxelGeneratorPlugin --> VoxelFeatures["Voxel features"]
    VoxelGeneratorPlugin --> PillarCoords["Pillar coordinates"]
    VoxelGeneratorPlugin --> VoxelCounts["Voxel counts"]
    VoxelFeatures --> PillarScatterPlugin["PillarScatterPlugin"]
    PillarCoords --> PillarScatterPlugin
    VoxelCounts --> PillarScatterPlugin
    PillarScatterPlugin --> SpatialFeature["Spatial feature map"]
    Predictions["cls_preds, box_preds, dir_cls_preds"] --> DecodeBbox3DPlugin["DecodeBbox3DPlugin"]
    DecodeBbox3DPlugin --> Bboxes["3D bounding box records"]
    DecodeBbox3DPlugin --> ObjectCounter["Object counter"]
```

Sources: [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:131-160](), [plugin/pillarScatterPlugin/pillarScatter.cpp:116-147](), [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:131-156](), [plugin/common/kernels/decodeBbox3DKernels.cu:45-64]()

## Point Cloud Preprocessing Plugins

### `VoxelGeneratorPlugin`

`VoxelGeneratorPlugin` is an `IPluginV2DynamicExt` plugin with a creator class, `VoxelGeneratorPluginCreator`. Its configuration includes maximum voxel and point counts, feature count, spatial ranges, voxel dimensions, point-feature count, and grid dimensions. The constructor stores these settings; the deserialization constructor restores them from the serialized buffer. [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:51-112]()

The plugin declares three outputs. Output 0 has dimensions `[batch, mPillarNum, mPointNum, mFeatureNum]`; output 1 has dimensions `[batch, mPillarNum, 4]`; output 2 has dimensions `[batch]`. Its format-combination checks identify the point-cloud input as linear FP32 and the point-count input as linear INT32; the shown checks also identify the voxel-feature output as linear FP32 and the pillar-coordinate output as linear INT32. [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:131-160](), [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:169-195]()

The `npRound` helper is documented in the source as mimicking NumPy rounding used in a `spconv` voxel generator. It implements a nearest-even adjustment for halfway cases. [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:39-49]()

| Interface detail | Meaning |
|---|---|
| `mPillarNum` | Maximum pillar/voxel count used for the first two output dimensions. [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:51-64](), [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:138-155]() |
| `mPointNum` | Maximum points per voxel dimension. [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:51-55](), [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:138-145]() |
| `mFeatureNum` | Feature dimension of the voxel-feature output. [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:51-55](), [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:138-145]() |
| Spatial bounds and voxel sizes | Configuration held by the plugin for its point-cloud grid. [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:51-64]() |
| Grid dimensions | Additional configuration stored by the extended constructor and deserialized from the buffer. [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:68-87](), [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:95-111]() |

Sources: [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:39-49](), [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:51-112](), [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:131-195]()

### Voxelization CUDA kernels

`generateVoxels_kernel` assigns a CUDA thread to a point in the batched input. It derives the batch and within-frame point indices, skips points beyond the supplied per-batch point count, reads the point coordinates, and rejects points outside the configured x/y/z bounds. It maps the remaining point to a grid cell using the x and y voxel sizes, increments that cell’s mask with `atomicAdd`, and writes point values only when the returned point index is below the per-voxel limit. The shown kernel handles four point values and an optional fifth value. [plugin/common/kernels/voxelGeneratorKernels.cu:24-63]()

`generateBaseFeatures_kernel` scans grid cells. For nonempty cells, it caps the count at `max_points_per_voxel`, atomically allocates a pillar index for the batch, writes the point count and coordinates, then copies the points into the compacted voxel-feature output. [plugin/common/kernels/voxelGeneratorKernels.cu:65-101]()

The launch helpers use 256 threads per block for `generateVoxels_kernel` and 1024 threads per block for `generateBaseFeatures_kernel`. [plugin/common/kernels/voxelGeneratorKernels.cu:103-158]()

**Voxel kernel stages and code entities**

```mermaid
flowchart TD
    Points["points, points_size"] --> GenerateVoxels["generateVoxels_kernel"]
    Bounds["min/max ranges, pillar sizes"] --> GenerateVoxels
    GenerateVoxels --> Mask["mask: per-cell point counts"]
    GenerateVoxels --> Voxels["voxels: bounded per-cell point storage"]
    Mask --> GenerateBase["generateBaseFeatures_kernel"]
    Voxels --> GenerateBase
    GenerateBase --> Features["voxel_features"]
    GenerateBase --> VoxelNumPoints["voxel_num_points"]
    GenerateBase --> Coords["coords"]
    GenerateVoxelsLaunch["generateVoxels_launch"] --> GenerateVoxels
    GenerateBaseLaunch["generateBaseFeatures_launch"] --> GenerateBase
```

Sources: [plugin/common/kernels/voxelGeneratorKernels.cu:24-63](), [plugin/common/kernels/voxelGeneratorKernels.cu:65-101](), [plugin/common/kernels/voxelGeneratorKernels.cu:103-158]()

### `PillarScatterPlugin`

`PillarScatterPlugin` derives from `IPluginV2DynamicExt`; its header declares `clone`, `getOutputDimensions`, `supportsFormatCombination`, `configurePlugin`, `getWorkspaceSize`, and `enqueue`, along with the standard plugin serialization and identity methods. The plugin stores output height and width as `feature_y_size_` and `feature_x_size_`. [plugin/pillarScatterPlugin/pillarScatter.h:32-71]()

The output shape is `[batch, input[0].d[2], feature_y_size_, feature_x_size_]`. The format checks require three inputs and one output: input 0 is linear FP32 or FP16; inputs 1 and 2 are linear INT32; and the output matches input 0’s type and uses linear format. [plugin/pillarScatterPlugin/pillarScatter.cpp:57-94]()

In `enqueue`, the plugin reads batch size, maximum pillar count, and feature count from the first input descriptor. For FP16 and FP32 paths, it clears the output asynchronously on the supplied CUDA stream, then calls `pillarScatterKernelLaunch` with the feature data, coordinates, parameters, and configured spatial dimensions. [plugin/pillarScatterPlugin/pillarScatter.cpp:108-149]()

| Tensor | Role and constraints |
|---|---|
| `inputs[0]` | Pillar features; linear FP16 or FP32. Its descriptor supplies batch size, maximum pillar count, and feature count. [plugin/pillarScatterPlugin/pillarScatter.cpp:71-80](), [plugin/pillarScatterPlugin/pillarScatter.cpp:116-120]() |
| `inputs[1]` | Coordinates; linear INT32. [plugin/pillarScatterPlugin/pillarScatter.cpp:81-85]() |
| `inputs[2]` | Parameters; linear INT32. [plugin/pillarScatterPlugin/pillarScatter.cpp:86-89]() |
| `outputs[0]` | Spatial feature map with the input feature type and dimensions `[batch, features, feature_y_size_, feature_x_size_]`. [plugin/pillarScatterPlugin/pillarScatter.cpp:57-68](), [plugin/pillarScatterPlugin/pillarScatter.cpp:90-93]() |

Sources: [plugin/pillarScatterPlugin/pillarScatter.h:32-71](), [plugin/pillarScatterPlugin/pillarScatter.cpp:57-94](), [plugin/pillarScatterPlugin/pillarScatter.cpp:108-149]()

### Pillar-scatter CUDA kernel

`pillarScatterKernelLaunch` launches `scatterBEV_kernel` once per batch item on the supplied stream. It passes batch-offset pointers for pillar features, coordinates, parameters, and spatial output, and checks the CUDA launch status with `cudaGetLastError`. Explicit template instantiations are provided for `half` and `float`. [plugin/common/kernels/pillarScatterKernels.cu:60-112]()

`scatterBEV_kernel` uses 64 pillars per block and a shared-memory tile sized for 64 features per pillar. It uses `params_data[0]` as the number of pillars, loads pillar features into shared memory, reads each pillar’s coordinates as an `int4`, and writes its 64 feature values into the spatial map at the coordinate’s `x` and `y` location. [plugin/common/kernels/pillarScatterKernels.cu:26-58]()

The kernel’s feature indexing and shared-memory tile are fixed at 64, while the plugin passes `num_features` from the input descriptor to the launch function. The provided kernel source does not show a generalized feature loop size beyond that fixed kernel constant. [plugin/common/kernels/pillarScatterKernels.cu:26-58](), [plugin/common/kernels/pillarScatterKernels.cu:60-81]()

**PillarScatterPlugin-to-kernel mapping**

```mermaid
flowchart LR
    Enqueue["PillarScatterPlugin::enqueue"] --> Clear["cudaMemsetAsync"]
    Clear --> Launch["pillarScatterKernelLaunch"]
    Launch --> Kernel["scatterBEV_kernel"]
    Features["pillar_features_data"] --> Kernel
    Coords["coords_data"] --> Kernel
    Params["params_data"] --> Kernel
    Kernel --> Spatial["spatial_feature_data"]
    Kernel --> CoordRead["int4 coord: x=coord.w, y=coord.z"]
    CoordRead --> Spatial
```

Sources: [plugin/pillarScatterPlugin/pillarScatter.cpp:108-149](), [plugin/common/kernels/pillarScatterKernels.cu:26-58](), [plugin/common/kernels/pillarScatterKernels.cu:60-112]()

## 3D Detection Generation

### `DecodeBbox3DPlugin`

`DecodeBbox3DPlugin` derives from `IPluginV2DynamicExt` and has a corresponding `DecodeBbox3DPluginCreator`. Its configuration includes spatial ranges, direction-bin parameters, anchor bottom heights, anchor values, score threshold, and optional feature height and width. The constructor derives `mNumClasses` from the anchor-bottom-height vector and validates that the anchor array contains `mNumClasses * 2 * 4` values. [plugin/decodeBbox3DPlugin/decodeBbox3D.h:31-67](), [plugin/decodeBbox3DPlugin/decodeBbox3D.h:88-105](), [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:39-79]()

The plugin declares two outputs. Output 0 has shape `[batch, featureH * featureW * (mNumClasses * 2), 9]`; output 1 has shape `[batch]`. The format checks shown require the three prediction inputs—classification, box, and direction predictions—to be linear FP32. [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:131-163](), [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:165-193]()

The kernel source identifies the three input arrays as `cls_input`, `box_input`, and `dir_cls_input`. It calculates a sigmoid score for each class and keeps the highest-scoring class for each anchor. Candidates meeting `score_thresh` are decoded and appended to the output using an atomic increment of the per-batch `object_counter`. [plugin/common/kernels/decodeBbox3DKernels.cu:45-64](), [plugin/common/kernels/decodeBbox3DKernels.cu:79-95](), [plugin/common/kernels/decodeBbox3DKernels.cu:117-133]()

The output record has nine values: decoded x, y, z, dimensions, yaw, class ID, and score. The kernel derives x/y positions from the feature-map location and configured x/y ranges; decodes box offsets relative to anchors; and combines the box yaw with direction-bin classification. [plugin/common/kernels/decodeBbox3DKernels.cu:75-78](), [plugin/common/kernels/decodeBbox3DKernels.cu:95-121](), [plugin/common/kernels/decodeBbox3DKernels.cu:122-132]()

| Output | Shape | Meaning visible in the implementation |
|---|---|---|
| Output 0 | `[batch, featureH * featureW * (mNumClasses * 2), 9]` | Capacity for decoded box records; the kernel writes decoded geometry, class ID, and score. [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:139-151](), [plugin/common/kernels/decodeBbox3DKernels.cu:122-132]() |
| Output 1 | `[batch]` | Per-batch object counter used by the CUDA kernel when appending accepted detections. [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:153-156](), [plugin/common/kernels/decodeBbox3DKernels.cu:122-123]() |

Sources: [plugin/decodeBbox3DPlugin/decodeBbox3D.h:31-67](), [plugin/decodeBbox3DPlugin/decodeBbox3D.h:88-105](), [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:39-79](), [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:131-193](), [plugin/common/kernels/decodeBbox3DKernels.cu:45-64](), [plugin/common/kernels/decodeBbox3DKernels.cu:75-133]()

### `postprocess_kernal` and `decodeBbox3DLaunch`

`postprocess_kernal` assigns a block to a batch/location pair and a thread to an anchor. It calculates a feature-map row and column, derives x/y offsets from the configured range, computes class probabilities with `sigmoid`, and applies the score threshold before decoding a box. [plugin/common/kernels/decodeBbox3DKernels.cu:45-94]()

For accepted predictions, the kernel decodes center coordinates and box dimensions from anchor-relative encodings. It selects a direction label from the two direction scores, wraps the yaw using `dir_offset`, `dir_limit_offset`, and `num_dir_bins`, and writes the nine-value record at the slot reserved by `atomicAdd(object_counter + batch_idx, 1)`. [plugin/common/kernels/decodeBbox3DKernels.cu:95-133]()

`decodeBbox3DLaunch` computes the number of feature-map locations across the batch, launches one block per location, and configures the thread count to `num_anchors`. [plugin/common/kernels/decodeBbox3DKernels.cu:137-170]()

**DecodeBbox3D kernel data path**

```mermaid
flowchart TD
    Inputs["cls_input, box_input, dir_cls_input"] --> Postprocess["postprocess_kernal"]
    Anchors["anchors, anchors_bottom_height"] --> Postprocess
    Ranges["min/max x/y ranges"] --> Postprocess
    Direction["dir_offset, dir_limit_offset, num_dir_bins"] --> Postprocess
    Postprocess --> Sigmoid["sigmoid class scores"]
    Sigmoid --> Threshold["score_thresh"]
    Threshold --> Decode["anchor-relative box and yaw decode"]
    Decode --> Counter["atomicAdd object_counter"]
    Counter --> Records["bndbox_output: 9 values per record"]
    Launch["decodeBbox3DLaunch"] --> Postprocess
```

Sources: [plugin/common/kernels/decodeBbox3DKernels.cu:43-64](), [plugin/common/kernels/decodeBbox3DKernels.cu:75-133](), [plugin/common/kernels/decodeBbox3DKernels.cu:137-170]()

## Plugin Interface and Serialization

The three plugins documented here use `IPluginV2DynamicExt`. Their interfaces include dynamic output-shape reporting and format negotiation; `PillarScatterPlugin` and `DecodeBbox3DPlugin` declare plugin creators in their headers, and `VoxelGeneratorPlugin` source refers to `VoxelGeneratorPluginCreator`. [plugin/pillarScatterPlugin/pillarScatter.h:32-61](), [plugin/decodeBbox3DPlugin/decodeBbox3D.h:31-65](), [plugin/decodeBbox3DPlugin/decodeBbox3D.h:88-105](), [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:28-30]()

`PillarScatterPlugin` identifies itself as plugin version `"1"` and serializes its configured y and x feature-map sizes. Its reported serialization size is `3 * sizeof(size_t)`, while the shown `serialize` implementation writes those two values. [plugin/pillarScatterPlugin/pillarScatter.cpp:26-40](), [plugin/pillarScatterPlugin/pillarScatter.cpp:164-196]()

`VoxelGeneratorPlugin` deserializes its voxel limits, spatial ranges, voxel sizes, point-feature count, and grid dimensions from a buffer, then checks that the read cursor matches the supplied buffer length. [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:90-112]()

`DecodeBbox3DPlugin` similarly restores its configured ranges, direction settings, score threshold, feature dimensions, and anchor vectors from serialized data, and validates that the read cursor reaches the end of the buffer. [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:81-112]()

**Plugin names mapped to implementation entities**

```mermaid
flowchart LR
    VoxelName["VoxelGeneratorPlugin"] --> VoxelClass["VoxelGeneratorPlugin"]
    VoxelClass --> VoxelSource["voxelGenerator.cpp"]
    VoxelSource --> VoxelKernel["voxelGeneratorKernels.cu"]
    VoxelKernel --> VoxelStages["generateVoxels_kernel, generateBaseFeatures_kernel"]
    PillarName["PillarScatterPlugin"] --> PillarClass["PillarScatterPlugin"]
    PillarClass --> PillarSource["pillarScatter.cpp"]
    PillarSource --> PillarLaunch["pillarScatterKernelLaunch"]
    PillarLaunch --> PillarKernel["scatterBEV_kernel"]
    DecodeName["DecodeBbox3DPlugin"] --> DecodeClass["DecodeBbox3DPlugin"]
    DecodeClass --> DecodeSource["decodeBbox3D.cpp"]
    DecodeSource --> DecodeLaunch["decodeBbox3DLaunch"]
    DecodeLaunch --> DecodeKernel["postprocess_kernal"]
```

Sources: [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:28-30](), [plugin/common/kernels/voxelGeneratorKernels.cu:24-33](), [plugin/common/kernels/voxelGeneratorKernels.cu:65-75](), [plugin/pillarScatterPlugin/pillarScatter.cpp:108-110](), [plugin/common/kernels/pillarScatterKernels.cu:30-33](), [plugin/common/kernels/pillarScatterKernels.cu:60-70](), [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:30-36](), [plugin/common/kernels/decodeBbox3DKernels.cu:45-64](), [plugin/common/kernels/decodeBbox3DKernels.cu:137-159]()

Sources: [plugin/pillarScatterPlugin/pillarScatter.cpp:26-40](), [plugin/pillarScatterPlugin/pillarScatter.cpp:164-196](), [plugin/voxelGeneratorPlugin/voxelGenerator.cpp:90-112](), [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:81-112]()

## Implementation Notes

- `PillarScatterPlugin::enqueue` clears the output before launching the scatter kernel, so locations not written by the kernel remain zeroed for that invocation. [plugin/pillarScatterPlugin/pillarScatter.cpp:130-147]()
- The scatter kernel uses a fixed 64-feature tile and reads coordinates through `int4`; the coordinate components used for placement are `coord.w` for x and `coord.z` for y. [plugin/common/kernels/pillarScatterKernels.cu:26-28](), [plugin/common/kernels/pillarScatterKernels.cu:44-57]()
- `generateVoxels_kernel` uses atomic increments for per-cell point allocation, and `generateBaseFeatures_kernel` uses atomic increments to assign compact pillar indices. [plugin/common/kernels/voxelGeneratorKernels.cu:47-63](), [plugin/common/kernels/voxelGeneratorKernels.cu:82-90]()
- `postprocess_kernal` uses an atomic counter to reserve output slots for threshold-passing detections. [plugin/common/kernels/decodeBbox3DKernels.cu:122-133]()
- The shown `DecodeBbox3DPlugin::supportsFormatCombination` checks the three prediction inputs as linear FP32; the available lines do not show the corresponding output-format checks. [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:165-193]()

Sources: [plugin/pillarScatterPlugin/pillarScatter.cpp:130-147](), [plugin/common/kernels/pillarScatterKernels.cu:26-57](), [plugin/common/kernels/voxelGeneratorKernels.cu:47-63](), [plugin/common/kernels/voxelGeneratorKernels.cu:82-90](), [plugin/common/kernels/decodeBbox3DKernels.cu:122-133](), [plugin/decodeBbox3DPlugin/decodeBbox3D.cpp:165-193]()

---

# Page: Normalization, Attention and Misc Plugins

# Normalization, Attention and Misc Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/README.md](plugin/README.md)
- [plugin/disentangledAttentionPlugin/CMakeLists.txt](plugin/disentangledAttentionPlugin/CMakeLists.txt)
- [plugin/disentangledAttentionPlugin/README.md](plugin/disentangledAttentionPlugin/README.md)
- [plugin/disentangledAttentionPlugin/disentangledAttentionPlugin.cpp](plugin/disentangledAttentionPlugin/disentangledAttentionPlugin.cpp)
- [plugin/disentangledAttentionPlugin/disentangledAttentionPlugin.h](plugin/disentangledAttentionPlugin/disentangledAttentionPlugin.h)
- [plugin/disentangledAttentionPlugin/disentangledKernel.cu](plugin/disentangledAttentionPlugin/disentangledKernel.cu)
- [plugin/instanceNormalizationPlugin/CMakeLists.txt](plugin/instanceNormalizationPlugin/CMakeLists.txt)
- [plugin/instanceNormalizationPlugin/README.md](plugin/instanceNormalizationPlugin/README.md)
- [plugin/instanceNormalizationPlugin/instanceNormCommon.h](plugin/instanceNormalizationPlugin/instanceNormCommon.h)
- [plugin/instanceNormalizationPlugin/instanceNormFwd.h](plugin/instanceNormalizationPlugin/instanceNormFwd.h)
- [plugin/instanceNormalizationPlugin/instanceNormFwdImpl.cu](plugin/instanceNormalizationPlugin/instanceNormFwdImpl.cu)
- [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.cu](plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.cu)
- [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.h](plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.h)
- [plugin/instanceNormalizationPlugin/instanceNormalizationPluginLegacy.cu](plugin/instanceNormalizationPlugin/instanceNormalizationPluginLegacy.cu)
- [plugin/instanceNormalizationPlugin/instanceNormalizationPluginLegacy.h](plugin/instanceNormalizationPlugin/instanceNormalizationPluginLegacy.h)
- [plugin/modulatedDeformConvPlugin/CMakeLists.txt](plugin/modulatedDeformConvPlugin/CMakeLists.txt)
- [plugin/modulatedDeformConvPlugin/CustomModulatedDeformConv2d_PluginConfig.yaml](plugin/modulatedDeformConvPlugin/CustomModulatedDeformConv2d_PluginConfig.yaml)
- [plugin/modulatedDeformConvPlugin/README.md](plugin/modulatedDeformConvPlugin/README.md)
- [plugin/modulatedDeformConvPlugin/commonCudaHelper.h](plugin/modulatedDeformConvPlugin/commonCudaHelper.h)
- [plugin/modulatedDeformConvPlugin/modulatedDeformConvCudaHelper.cu](plugin/modulatedDeformConvPlugin/modulatedDeformConvCudaHelper.cu)
- [plugin/modulatedDeformConvPlugin/modulatedDeformConvCudaHelper.h](plugin/modulatedDeformConvPlugin/modulatedDeformConvCudaHelper.h)
- [plugin/modulatedDeformConvPlugin/modulatedDeformConvPlugin.cpp](plugin/modulatedDeformConvPlugin/modulatedDeformConvPlugin.cpp)
- [plugin/modulatedDeformConvPlugin/modulatedDeformConvPlugin.h](plugin/modulatedDeformConvPlugin/modulatedDeformConvPlugin.h)
- [plugin/multiscaleDeformableAttnPlugin/CMakeLists.txt](plugin/multiscaleDeformableAttnPlugin/CMakeLists.txt)
- [plugin/multiscaleDeformableAttnPlugin/README.md](plugin/multiscaleDeformableAttnPlugin/README.md)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.cu](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.cu)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.h](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.h)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh)
- [plugin/regionPlugin/regionPlugin.h](plugin/regionPlugin/regionPlugin.h)
- [plugin/reorgPlugin/reorgPlugin.h](plugin/reorgPlugin/reorgPlugin.h)
- [plugin/scatterPlugin/scatterPlugin.h](plugin/scatterPlugin/scatterPlugin.h)

</details>



## Purpose and scope

This page documents the normalization, attention, and miscellaneous TensorRT plugins identified in the supplied plugin inventory. The available implementation details cover the InstanceNormalization V3 and legacy implementations, DeBERTa disentangled attention, and multiscale deformable attention. The inventory also identifies GroupNormalization, ModulatedDeformConv, ScatterND, ScatterElements, TopkLastDim, and ROIAlign; the supplied files do not include their implementation details. No supplied file identifies an `fftPlugin`. [plugin/README.md:5-48]()

Sources: [plugin/README.md:5-48]()

## Plugin inventory and version notes

The plugin inventory lists plugin names, creator names, and versions. It marks several entries as deprecated and records multiple versions for others. Those labels and version numbers identify compatibility variants; they do not, by themselves, describe each plugin’s behavior or implementation. [plugin/README.md:5-48]()

| Plugin family | Creator name in inventory | Listed versions | Inventory status |
|---|---|---:|---|
| Instance normalization | `InstanceNormalization_TRT` | 1, 2, 3 | Versions 1–2 marked deprecated |
| Group normalization | `GroupNormalizationPlugin` | 1 | Deprecated |
| Disentangled attention | `DisentangledAttention_TRT` | 1, 2 | Version 1 marked deprecated |
| Multiscale deformable attention | `MultiscaleDeformableAttnPlugin_TRT` | 1, 2 | Version 1 marked deprecated |
| Modulated deformable convolution | `ModulatedDeformConv2d` | 1, 2 | Version 1 marked deprecated |
| ScatterElements | `ScatterElements` | 1, 2 | Version 1 marked deprecated |
| ScatterND | `ScatterND` | 1 | Deprecated |
| Top-k on final dimension | `TopkLastDim` | 1 | No deprecated marker in inventory |
| ROI Align | `ROIAlign_TRT` | 1, 2 | Version 1 marked deprecated |
| FFT | Not present in supplied inventory | — | Not documented by supplied files |

Sources: [plugin/README.md:5-48]()

### Plugin families and code entities

The diagram maps plugin names from the inventory to the supplied source files where implementation details are available. Other inventory entries are shown as families only; their implementation files were not supplied. [plugin/README.md:5-48]()

**Diagram: Plugin names mapped to source entities**

```mermaid
flowchart LR
    InstanceNormalization_TRT["InstanceNormalization_TRT"] --> InstanceNormalizationV3Plugin["InstanceNormalizationV3Plugin"]
    InstanceNormalization_TRT --> InstanceNormalizationPlugin["InstanceNormalizationPlugin"]
    InstanceNormalizationV3Plugin --> instanceNormalizationPlugin_cu["instanceNormalizationPlugin.cu"]
    InstanceNormalizationPlugin --> instanceNormalizationPluginLegacy_cu["instanceNormalizationPluginLegacy.cu"]

    DisentangledAttention_TRT["DisentangledAttention_TRT"] --> DisentangledAttentionPlugin["DisentangledAttentionPlugin"]
    DisentangledAttentionPlugin --> disentangledAttentionPlugin_cpp["disentangledAttentionPlugin.cpp"]
    DisentangledAttentionPlugin --> GatherAddGatherTransposeAddMul_fused["GatherAddGatherTransposeAddMul_fused"]

    MultiscaleDeformableAttnPlugin_TRT["MultiscaleDeformableAttnPlugin_TRT"] --> MultiscaleDeformableAttnPlugin["MultiscaleDeformableAttnPlugin"]
    MultiscaleDeformableAttnPlugin --> multiscaleDeformableAttnPlugin_cpp["multiscaleDeformableAttnPlugin.cpp"]
    MultiscaleDeformableAttnPlugin --> ms_deform_attn_im2col_bilinear["ms_deform_attn_im2col_bilinear"]

    GroupNormalizationPlugin["GroupNormalizationPlugin"]
    ModulatedDeformConv2d["ModulatedDeformConv2d"]
    ScatterND["ScatterND"]
    ScatterElements["ScatterElements"]
    TopkLastDim["TopkLastDim"]
    ROIAlign_TRT["ROIAlign_TRT"]
```

Sources: [plugin/README.md:23-47](), [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.h:40-44](), [plugin/instanceNormalizationPlugin/instanceNormalizationPluginLegacy.h:40-40](), [plugin/disentangledAttentionPlugin/disentangledAttentionPlugin.cpp:31-37](), [plugin/disentangledAttentionPlugin/disentangledKernel.cu:67-86](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:26-30](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh:48-50]()

## Instance normalization

### V3 implementation and plugin contract

`InstanceNormalizationV3Plugin` implements `IPluginV3` and the V3 core, build, and runtime capability interfaces. Its declared interface includes output shape and data-type queries, format support, configuration, shape-change handling, workspace sizing, enqueue, context attachment, and serialization fields. Its creator is `InstanceNormalizationV3PluginCreator`, implementing `IPluginCreatorV3One`. [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.h:40-99]()

The plugin stores epsilon, optional activation settings (`mRelu` and `mAlpha`), channel count, host scale and bias, device scale and bias, cuDNN handle and tensor descriptors, and an `InstanceNormFwdContext` for the NDHWC implementation. Constructors accept scale and bias as vectors or TensorRT weights and validate that their element counts match. [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.h:101-128](), [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.cu:39-83]()

`initializeContext()` creates cuDNN handles and descriptors, queries the current CUDA device and records its multiprocessor count, shared-memory capacity, and SM version, allocates device scale and bias arrays, copies the host parameters to the device, and retrieves the CUDA driver version. `exitContext()` destroys the descriptors and handle and frees the device parameter buffers when initialization has occurred. [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.cu:118-167]()

**Diagram: V3 plugin lifecycle and implementation resources**

```mermaid
flowchart TD
    Creator["InstanceNormalizationV3PluginCreator"] --> Plugin["InstanceNormalizationV3Plugin"]
    Plugin --> Capability["getCapabilityInterface"]
    Capability --> Build["IPluginV3OneBuild"]
    Capability --> Runtime["IPluginV3OneRuntime"]
    Capability --> Core["IPluginV3OneCore"]

    Plugin --> Initialize["initializeContext"]
    Initialize --> Cudnn["cudnnHandle_t and tensor descriptors"]
    Initialize --> Parameters["mDeviceScale and mDeviceBias"]
    Initialize --> Context["InstanceNormFwdContext"]
    Plugin --> Workspace["getWorkspaceSize"]
    Plugin --> Enqueue["enqueue"]
    Plugin --> Cleanup["exitContext"]
```

Sources: [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.h:40-128](), [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.cu:96-167]()

### Data flow and kernel strategy

The custom forward implementation is defined in `instanceNormFwdImpl.cu`. Its `instanceNormFwd` kernel uses per-thread running `mean` and `m2` values and documents a single-pass online variance algorithm. The kernel parameters select storage and input/output types, thread and pixel counts, loading behavior, and occupancy. The file also declares parameter specializations for 16-bit storage and several INT8 SM targets. [plugin/instanceNormalizationPlugin/instanceNormFwdImpl.cu:34-67](), [plugin/instanceNormalizationPlugin/instanceNormFwdImpl.cu:69-129]()

`instanceNormCommon.h` provides packing and conversion helpers for float, 16-bit, and INT8 data, together with device load/store helpers. For example, `PackedStorage` specializes the packed element count and storage type for `uint16_t` and `int8_t`; conversion helpers unpack or pack those representations for computation. [plugin/instanceNormalizationPlugin/instanceNormCommon.h:27-55](), [plugin/instanceNormalizationPlugin/instanceNormCommon.h:57-144]()

The plugin’s workspace query asserts a 4D or 5D input. For `kLINEAR`, it computes workspace for per-batch scale and bias copies based on batch and channel counts. The shown code also has a separate branch for `kDHWC8` and `kCDHW32`; the details of that branch are outside the supplied excerpt. [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.cu:169-192]()

**Diagram: Instance-normalization data and setup flow**

```mermaid
flowchart LR
    Input["Input tensor"] --> Shape["4D or 5D descriptor"]
    Scale["Host scale"] --> Initialize["initializeContext"]
    Bias["Host bias"] --> Initialize
    Initialize --> DeviceParams["Device scale and bias"]
    Shape --> Workspace["getWorkspaceSize"]
    Shape --> Kernel["instanceNormFwd"]
    DeviceParams --> Kernel
    Common["PackedStorage and conversion helpers"] --> Kernel
    Kernel --> Output["Output tensor"]
```

Sources: [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.cu:118-150](), [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.cu:169-192](), [plugin/instanceNormalizationPlugin/instanceNormFwdImpl.cu:34-49](), [plugin/instanceNormalizationPlugin/instanceNormFwdImpl.cu:69-129](), [plugin/instanceNormalizationPlugin/instanceNormCommon.h:27-55](), [plugin/instanceNormalizationPlugin/instanceNormCommon.h:57-99]()

### Legacy implementation and compatibility

The legacy `InstanceNormalizationPlugin` implements `IPluginV2DynamicExt`. It retains the same broad parameter model—epsilon, scale, bias, ReLU, and alpha—and exposes the legacy dynamic-plugin methods for output dimensions, initialization, termination, workspace sizing, enqueue, serialization, format support, cloning, namespace, and context attachment. The legacy header also declares `InstanceNormalizationPluginCreator` and the compatibility subclass `InstanceNormalizationPluginV2`. [plugin/instanceNormalizationPlugin/instanceNormalizationPluginLegacy.h:40-103](), [plugin/instanceNormalizationPlugin/instanceNormalizationPluginLegacy.h:134-168]()

The legacy implementation deserializes epsilon, channel count, scale, bias, ReLU, and alpha. Its output dimensions are copied from the first input. Initialization creates cuDNN resources, queries device properties, allocates and uploads scale and bias, and stores the driver version; `terminate()` releases those resources. [plugin/instanceNormalizationPlugin/instanceNormalizationPluginLegacy.cu:88-114](), [plugin/instanceNormalizationPlugin/instanceNormalizationPluginLegacy.cu:116-163]()

The legacy header explains why version 2 remains available: a 3D instance-normalization variant was introduced as version 2 in TensorRT 8.0, then fused into version 1 in TensorRT 8.2; version 2 is retained for backward compatibility. The inventory lists versions 1 and 2 as deprecated and version 3 without a deprecated marker. [plugin/instanceNormalizationPlugin/instanceNormalizationPluginLegacy.h:164-168](), [plugin/README.md:23-26]()

**Diagram: Legacy and V3 InstanceNormalization variants**

```mermaid
flowchart LR
    Inventory["InstanceNormalization_TRT versions 1, 2, 3"] --> Legacy["InstanceNormalizationPlugin"]
    Legacy --> IPluginV2DynamicExt["IPluginV2DynamicExt"]
    Legacy --> LegacyV2["InstanceNormalizationPluginV2"]
    Inventory --> V3["InstanceNormalizationV3Plugin"]
    V3 --> IPluginV3["IPluginV3"]
    Legacy --> LegacyCreator["InstanceNormalizationPluginCreator"]
    V3 --> V3Creator["InstanceNormalizationV3PluginCreator"]
```

Sources: [plugin/README.md:23-26](), [plugin/instanceNormalizationPlugin/instanceNormalizationPluginLegacy.h:40-48](), [plugin/instanceNormalizationPlugin/instanceNormalizationPluginLegacy.h:134-168](), [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.h:40-44](), [plugin/instanceNormalizationPlugin/instanceNormalizationPlugin.h:130-153]()

## Group normalization

The inventory lists `GroupNormalizationPlugin` version 1 and marks it deprecated. The supplied files do not include its class declaration, creator, kernels, input/output contract, or execution behavior, so those implementation details cannot be established from the available sources. [plugin/README.md:23-23]()

Sources: [plugin/README.md:23-23]()

## Disentangled attention (DeBERTa)

### Plugin identity and build-time contract

`DisentangledAttentionPlugin` is registered with TensorRT through `REGISTER_TENSORRT_PLUGIN(DisentangledAttentionPluginCreator)`. The implementation reports plugin name `DisentangledAttention_TRT` and version `2`; its constructor stores `span` and `factor`. The V3 core methods report one output, preserve the namespace during cloning, and serialize `span` and `factor` as plugin fields. [plugin/disentangledAttentionPlugin/disentangledAttentionPlugin.cpp:27-49](), [plugin/disentangledAttentionPlugin/disentangledAttentionPlugin.cpp:53-80](), [plugin/disentangledAttentionPlugin/disentangledAttentionPlugin.cpp:122-141]()

The build contract requires three inputs and one output. The output shape equals input 0’s shape, and the output data type equals input 0’s type. Configuration checks that all input ranks match and that all inputs and the output have the same type. Format support is restricted to linear format and matching `INT8`, `HALF`, or `FLOAT` types. [plugin/disentangledAttentionPlugin/disentangledAttentionPlugin.cpp:145-192](), [plugin/disentangledAttentionPlugin/disentangledAttentionPlugin.cpp:194-212](), [plugin/disentangledAttentionPlugin/disentangledAttentionPlugin.cpp:214-227]()

The supplied kernel comments identify the three attention components: content-to-content (`QcKcᵀ`), content-to-position (`QcKrᵀ`), and position-to-content (`KcQrᵀ`). The fused `GatherAddGatherTransposeAddMul_fused` kernel gathers the position-to-content input, combines the three components, and applies the scaling factor. The comments define the factor as `1/sqrt(3d)`, with `d` the hidden size per head, and identify `span` as a relative-distance parameter. [plugin/disentangledAttentionPlugin/disentangledKernel.cu:67-86]()

### Kernel data flow

The fused kernel uses a tiled CUDA block and shared-memory tile. For version 2, it computes logarithmic relative-position buckets, applies a small epsilon when deriving the bucket scale, and clamps the resulting index to the valid range before gathering the position-to-content values. [plugin/disentangledAttentionPlugin/disentangledKernel.cu:83-117](), [plugin/disentangledAttentionPlugin/disentangledKernel.cu:124-165]()

The device helper `compute_attention` expresses the fusion operation as `(res0 + res1 + res2) * factor` for floating-point types. Separate overloads handle half precision, including a float-conversion fallback for architectures below SM 5.3, and INT8 types. [plugin/disentangledAttentionPlugin/disentangledKernel.cu:35-65]()

**Diagram: Disentangled attention code and tensor flow**

```mermaid
flowchart LR
    Input0["data0: QcKcᵀ"] --> Fused["GatherAddGatherTransposeAddMul_fused"]
    Input1["data1: QcKrᵀ"] --> Fused
    Input2["data2: KcQrᵀ"] --> Gather["Relative-position gather"]
    Span["span"] --> Gather
    Gather --> Fused
    Factor["factor"] --> Combine["compute_attention"]
    Fused --> Combine
    Combine --> Result["result"]
```

Sources: [plugin/disentangledAttentionPlugin/disentangledKernel.cu:35-41](), [plugin/disentangledAttentionPlugin/disentangledKernel.cu:43-65](), [plugin/disentangledAttentionPlugin/disentangledKernel.cu:67-86](), [plugin/disentangledAttentionPlugin/disentangledKernel.cu:102-117](), [plugin/disentangledAttentionPlugin/disentangledKernel.cu:124-165]()

### Versioning

The inventory lists `DisentangledAttention_TRT` versions 1 and 2, with version 1 marked deprecated. The supplied implementation constants identify the shown implementation as version 2. The supplied excerpts do not establish the version 1 implementation or the full plugin creator and runtime dispatch path. [plugin/README.md:11-12](), [plugin/disentangledAttentionPlugin/disentangledAttentionPlugin.cpp:33-37]()

Sources: [plugin/README.md:11-12](), [plugin/disentangledAttentionPlugin/disentangledAttentionPlugin.cpp:33-37]()

## Multiscale deformable attention

### Purpose and input/output contract

The plugin performs attention over a small set of sampling points around reference points, using feature maps at multiple scales. Its README gives five inputs, in order: `value`, `spatial_shapes`, `level_start_index`, `sampling_locations`, and `attention_weights`. The output has shape `[N, Lq, M, D]`. [plugin/multiscaleDeformableAttnPlugin/README.md:12-37]()

| Input | Documented shape | Role |
|---|---|---|
| `value` | `[N, S, M, D]` | Flattened feature maps from multiple scales |
| `spatial_shapes` | `[L, 2]` | Spatial shape of each feature map |
| `level_start_index` | `[L]` | Start offsets for flattened feature levels |
| `sampling_locations` | `[N, Lq, M, L, P, 2]` | Sampling coordinates |
| `attention_weights` | `[N, Lq, M, L, P]` | Weights for sampled values |
| Output | `[N, Lq, M, D]` | Attention result |

The V3 implementation requires five inputs and one output. It defines the output dimensions as `[N, Lq, M, D]`, taking batch size, head count, and per-head dimension from input 0, and query length from input 3. It sets the output type to the first input’s type. [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:101-148]()

### Type and format checks

The V3 `supportsFormatCombination` implementation requires linear format. Inputs 1 and 2 (`spatial_shapes` and `level_start_index`) must be `INT32`; the value-like inputs and output must use a matching `FLOAT` or `HALF` type. The plugin’s `configurePlugin` checks that the input and output pointers are non-null, that the plugin has five inputs and one output, and begins validating input dimensions. [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:150-192](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:194-206]()

The README states that the plugin does not require build parameters. It identifies version 2 as the recommended V3 implementation and version 1, using `IPluginV2DynamicExt`, as deprecated since TensorRT 10.11. The README says version 2 mirrors version 1 in inputs, outputs, and attributes. [plugin/multiscaleDeformableAttnPlugin/README.md:14-16](), [plugin/multiscaleDeformableAttnPlugin/README.md:39-43](), [plugin/multiscaleDeformableAttnPlugin/README.md:58-62]()

### Sampling and interpolation

The CUDA helper `ms_deform_attn_im2col_bilinear` calculates the four neighboring spatial positions for a sampling coordinate, reads valid neighbors, and returns their bilinear weighted sum. The half-precision specialization uses native half operations when the architecture supports them and a float-based fallback otherwise. [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh:48-98](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh:100-177]()

**Diagram: Multiscale deformable attention data flow**

```mermaid
flowchart LR
    Value["value: [N,S,M,D]"] --> Sample["Sample feature values"]
    Shapes["spatial_shapes: [L,2]"] --> Sample
    Starts["level_start_index: [L]"] --> Sample
    Locations["sampling_locations: [N,Lq,M,L,P,2]"] --> Bilinear["ms_deform_attn_im2col_bilinear"]
    Sample --> Bilinear
    Bilinear --> Weight["Apply attention_weights"]
    Weights["attention_weights: [N,Lq,M,L,P]"] --> Weight
    Weight --> Output["Output: [N,Lq,M,D]"]
```

Sources: [plugin/multiscaleDeformableAttnPlugin/README.md:20-37](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp:123-148](), [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh:48-98]()

## Modulated deformable convolution

The inventory lists `ModulatedDeformConv2d` versions 1 and 2, marking version 1 as deprecated. The supplied file list names implementation, helper, CMake, configuration, and README files for this plugin, but their contents were not provided. Its inputs, output shape, supported types and formats, execution flow, and version differences therefore cannot be detailed from the available excerpts. [plugin/README.md:26-27]()

Sources: [plugin/README.md:26-27]()

## ScatterND and ScatterElements

The inventory lists `ScatterND` version 1 as deprecated, and `ScatterElements` versions 1 and 2, with version 1 deprecated. The supplied files do not include their implementation or plugin contracts; behavior, shape handling, type support, and version-specific differences are not established here. [plugin/README.md:42-44]()

Sources: [plugin/README.md:42-44]()

## Top-k on the final dimension

The inventory lists `TopkLastDim` version 1 under the name `TopkLastDim`. No implementation or README for this plugin was supplied, so its API, data flow, constraints, and kernel behavior cannot be described from the available sources. [plugin/README.md:47-47]()

Sources: [plugin/README.md:47-47]()

## ROI Align

The inventory lists `ROIAlign_TRT` versions 1 and 2, marking version 1 as deprecated. The supplied files do not include the ROI Align implementation, so its input/output contract, sampling behavior, supported data formats, and version differences are not documented here. [plugin/README.md:39-40]()

Sources: [plugin/README.md:39-40]()

## FFT plugin

No FFT plugin appears in the supplied plugin inventory, and no FFT implementation file was supplied. Its presence, name, version, and behavior cannot be verified from these materials. [plugin/README.md:5-48]()

Sources: [plugin/README.md:5-48]()

---

# Page: Samples and Demo Applications

# Samples and Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/toolchains/cmake_qnx.toolchain](cmake/toolchains/cmake_qnx.toolchain)
- [cmake/toolchains/cmake_qnx_safe.toolchain](cmake/toolchains/cmake_qnx_safe.toolchain)
- [samples/CMakeLists.txt](samples/CMakeLists.txt)
- [samples/README.md](samples/README.md)
- [samples/common/CMakeLists.txt](samples/common/CMakeLists.txt)
- [samples/sampleCudla/CMakeLists.txt](samples/sampleCudla/CMakeLists.txt)
- [samples/sampleOnnxMNIST/README.md](samples/sampleOnnxMNIST/README.md)
- [samples/trtSafeExec/trtSafeExec.cpp](samples/trtSafeExec/trtSafeExec.cpp)
- [samples/trtexec/trtexec.cpp](samples/trtexec/trtexec.cpp)

</details>



## Purpose and scope

This section maps TensorRT’s samples and demo applications to their roles in the repository: shared C++ infrastructure, `trtexec`, safety-focused examples, Python samples and bindings, and model-specific demos. The root CMake configuration exposes options for building samples, safety samples, and Python bindings; the sample build also organizes shared infrastructure and individual sample targets. For details, see the child pages linked below. [CMakeLists.txt:48-54]()[samples/CMakeLists.txt:18-20]()

Sources: [CMakeLists.txt:48-54](), [samples/CMakeLists.txt:18-20]()

## How the sample areas fit together

The samples connect TensorRT’s build and runtime APIs to runnable examples. In the regular sample build, `samples/common` and `samples/trtexecCommon` are added as shared components, and CMake collects enabled sample folders under the `tensorrt_samples` target. `trtexec` uses common utilities for options, engine management, inference, and reporting. [samples/CMakeLists.txt:18-20]()[samples/CMakeLists.txt:60-73]()[samples/trtexec/trtexec.cpp:53-62]()

**Diagram: Sample categories mapped to repository entities**

```mermaid
flowchart TD
    Samples["Samples and demos"]
    Shared["Shared C++ infrastructure"]
    Exec["Engine build and inference tool"]
    Cpp["C++ examples"]
    Safe["Safety examples"]
    Py["Python samples and bindings"]
    Demo["Model demo applications"]
    Common["samples/common"]
    TrtexecCommon["samples/trtexecCommon"]
    Trtexec["trtexec"]
    MNIST["sampleOnnxMNIST"]
    SafeMNIST["sampleSafeMNIST"]
    PythonDir["samples/python and python"]
    DemoDir["demo"]

    Samples --> Shared
    Samples --> Exec
    Samples --> Cpp
    Samples --> Safe
    Samples --> Py
    Samples --> Demo
    Shared --> Common
    Shared --> TrtexecCommon
    Exec --> Trtexec
    Cpp --> MNIST
    Safe --> SafeMNIST
    Py --> PythonDir
    Demo --> DemoDir
```

Sources: [samples/CMakeLists.txt:60-73](), [samples/CMakeLists.txt:105-108](), [samples/README.md:5-10](), [samples/README.md:32-36](), [samples/trtexec/trtexec.cpp:53-62]()

The build configuration determines which components are available. Regular samples are gated by `TRT_BUILD_SAMPLES`; safety-only mode selects `sampleSafeMNIST`, `sampleSafePluginV3`, and `trtSafeExec`. Other sample targets are conditional on build settings and platform support, including the multi-device and cuDLA examples. [CMakeLists.txt:48-54]()[samples/CMakeLists.txt:29-37]()[samples/CMakeLists.txt:64-103]()

**Diagram: Build options mapped to sample targets**

```mermaid
flowchart LR
    BuildSamples["BUILD_SAMPLES"]
    SafeOnly["TRT_SAFETY_INFERENCE_ONLY"]
    SafeSamples["BUILD_SAFE_SAMPLES"]
    RegularTargets["sampleOnnxMNIST and other regular targets"]
    SafeTargets["sampleSafeMNIST"]
    PluginTarget["sampleSafePluginV3"]
    SafeExecTarget["trtSafeExec"]
    CMake["samples/CMakeLists.txt"]

    BuildSamples --> CMake
    SafeOnly --> CMake
    SafeSamples --> CMake
    CMake --> RegularTargets
    CMake --> SafeTargets
    CMake --> PluginTarget
    CMake --> SafeExecTarget
```

Sources: [CMakeLists.txt:48-60](), [samples/CMakeLists.txt:29-37](), [samples/CMakeLists.txt:64-73](), [samples/CMakeLists.txt:105-108]()

## Child pages

| Section | Topic | Overview |
|---|---|---|
| [Sample Infrastructure](#5.1) | Shared C++ support | Common utilities used across samples and `trtexec`, including logging, buffers, and helper libraries. [samples/common/CMakeLists.txt:18-34]()[samples/trtexec/trtexec.cpp:53-62]() |
| [trtexec and Build-Route Tuning](#5.2) | Engine build and execution | `trtexec` is a reusable implementation for engine-building and inference workflows, separated from `main()`. [samples/trtexec/trtexec.cpp:18-24]() |
| [C++ Samples Catalog](#5.3) | API examples | C++ examples range from ONNX MNIST to dynamic shapes, I/O formats, named dimensions, and platform-specific cuDLA. [samples/README.md:5-21]()[samples/CMakeLists.txt:64-103]() |
| [Safety Samples and Safe Runtime](#5.4) | Safety build path | Safety sample targets are selected by safety build settings; `trtSafeExec` is included in safety-inference-only mode. [CMakeLists.txt:48-60]()[samples/CMakeLists.txt:29-32]() |
| [Python Samples](#5.5) | Python-based examples | The sample catalog includes Python parser, network API, refit, and plugin examples. [samples/README.md:9-10]()[samples/README.md:22-30]() |
| [Python Bindings](#5.6) | Python API implementation and packaging | The top-level build provides a `BUILD_PYTHON` option for TensorRT Python bindings. [CMakeLists.txt:48-54]() |
| [Demo Applications](#5.7) | Model-oriented demos | This page covers the `demo/` applications as a separate category from the reusable samples; see the child page for the DeBERTa and EfficientDet walkthroughs. |

Sources: [samples/common/CMakeLists.txt:18-34](), [samples/trtexec/trtexec.cpp:18-24](), [samples/README.md:5-30](), [samples/CMakeLists.txt:29-32](), [samples/CMakeLists.txt:64-103](), [CMakeLists.txt:48-54]()

### 5.1 Sample Infrastructure

`samples/common` builds the `trt_samples_common` static library from shared headers and sources, including `buffers.h`, `common.h`, `logger.h`, `sampleUtils`, `ErrorRecorder.h`, and safety helpers. The sample build also includes `samples/trtexecCommon`, while `trtexec.cpp` consumes helpers for device selection, engines, inference, options, reporting, tuning, and utilities. For details, see [Sample Infrastructure](#5.1). [samples/common/CMakeLists.txt:18-34]()[samples/CMakeLists.txt:60-62]()[samples/trtexec/trtexec.cpp:53-62]()

Sources: [samples/common/CMakeLists.txt:18-34](), [samples/CMakeLists.txt:60-62](), [samples/trtexec/trtexec.cpp:53-62]()

### 5.2 trtexec and Build-Route Tuning

`trtexec` is both a command-line sample and a reusable implementation: its source describes separating the implementation from `main()` so custom command-line tools can build on its engine-building and inference workflow. The implementation uses shared sample modules such as `sampleEngines`, `sampleInference`, `sampleOptions`, and `sampleReporting`. For details, see [trtexec and Build-Route Tuning](#5.2). [samples/trtexec/trtexec.cpp:18-24]()[samples/trtexec/trtexec.cpp:53-62]()

Sources: [samples/trtexec/trtexec.cpp:18-24](), [samples/trtexec/trtexec.cpp:53-62]()

### 5.3 C++ Samples Catalog

The C++ catalog includes `sampleOnnxMNIST` as a “Hello World” ONNX example and API-focused examples such as `sampleDynamicReshape`, `sampleIOFormats`, `sampleNamedDimensions`, and `sampleProgressMonitor`. The CMake configuration conditionally includes `sampleDistCollective` and `sampleCudla`; cuDLA is limited to supported aarch64 configurations with the required target. For details, see [C++ Samples Catalog](#5.3). [samples/README.md:5-21]()[samples/CMakeLists.txt:64-103]()

Sources: [samples/README.md:5-21](), [samples/CMakeLists.txt:64-103]()

### 5.4 Safety Samples and Safe Runtime

Safety samples have their own build path. `TRT_SAFETY_INFERENCE_ONLY` enables `BUILD_SAFE_SAMPLES` when needed, and the sample CMake configuration selects `sampleSafeMNIST`, `sampleSafePluginV3`, and `trtSafeExec` in safety-inference-only mode. `trtSafeExec.cpp` includes the safe runtime, safe allocator, and safe error-recorder interfaces. For details, see [Safety Samples and Safe Runtime](#5.4). [CMakeLists.txt:48-60]()[samples/CMakeLists.txt:29-32]()[samples/trtSafeExec/trtSafeExec.cpp:18-23]()

Sources: [CMakeLists.txt:48-60](), [samples/CMakeLists.txt:29-32](), [samples/trtSafeExec/trtSafeExec.cpp:18-23]()

### 5.5 Python Samples

Python examples are cataloged alongside the C++ samples. The README identifies `network_api_pytorch_mnist` as a Python “Hello World” sample and lists parser, ONNX inference, engine refit, and Python plugin examples. The Python sample tree complements the C++ API examples with workflows built around Python interfaces. For details, see [Python Samples](#5.5). [samples/README.md:5-10]()[samples/README.md:22-30]()

Sources: [samples/README.md:5-10](), [samples/README.md:22-30]()

### 5.6 Python Bindings

Python bindings are a separate build concern from the Python sample catalog: the root CMake configuration exposes `BUILD_PYTHON`, disabled by default. The bindings child page covers the binding implementation, its build process, and packaging; this parent page does not duplicate those details. For details, see [Python Bindings](#5.6). [CMakeLists.txt:48-54]()

Sources: [CMakeLists.txt:48-54]()

### 5.7 Demo Applications

Demo applications are distinct from the sample targets registered in `samples/CMakeLists.txt`. The child page covers the `demo/DeBERTa` and `demo/EfficientDet` application material; consult it for their model-specific workflows. [samples/CMakeLists.txt:18-20]()

Sources: [samples/CMakeLists.txt:18-20]()

---

# Page: Sample Infrastructure

# Sample Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [parsers/common/ieee_half.h](parsers/common/ieee_half.h)
- [samples/common/buffers.h](samples/common/buffers.h)
- [samples/common/common.h](samples/common/common.h)
- [samples/common/half.h](samples/common/half.h)
- [samples/common/sampleUtils.h](samples/common/sampleUtils.h)
- [third_party/ieee/half.h](third_party/ieee/half.h)

</details>



## Purpose and scope

TensorRT sample infrastructure supplies reusable components for sample applications. The provided source excerpts establish the roles of `common.h`, `buffers.h`, `sampleUtils.h`, and the half-precision headers: shared TensorRT/CUDA helpers, host/device buffer management, argument-validation and sanitization declarations, and half-precision support. The excerpts do not include the implementations for `logger.h`, the `sample*` components, `ErrorRecorder`, `safeCommon`, or `samples/trtexecCommon`; those components therefore cannot be characterized in implementation detail here. [samples/common/common.h:18-26](), [samples/common/buffers.h:17-24](), [samples/common/sampleUtils.h:18-60]()

Sources: [samples/common/common.h:18-26](), [samples/common/buffers.h:17-24](), [samples/common/sampleUtils.h:18-60]()

## Architecture Overview

The common layer shown here has three documented roles. `common.h` gathers TensorRT, CUDA, logging, entry-point, and cache utility headers and defines shared helpers and error-checking macros. `buffers.h` builds on `common.h` and defines RAII host/device buffers. `sampleUtils.h` declares argument-validation and credential-sanitization utilities in namespace `sample`. [samples/common/common.h:18-26](), [samples/common/common.h:73-110](), [samples/common/buffers.h:17-24](), [samples/common/sampleUtils.h:25-57]()

**Diagram: Shared-header names mapped to code entities**

```mermaid
graph TB
    Common["samples/common/common.h"]
    TensorRT["NvInfer.h"]
    Plugin["NvInferPlugin.h"]
    Logger["logger.h"]
    Entrypoints["sampleEntrypoints.h"]
    Cache["utils/cacheUtils.h"]
    Buffers["samples/common/buffers.h"]
    Utils["samples/common/sampleUtils.h"]
    Generic["samplesCommon::GenericBuffer"]
    Manager["samplesCommon::BufferManager"]
    Validation["sample::validateNonEmpty"]
    Sanitize["sample::sanitizeArgv"]
    Common --> TensorRT
    Common --> Plugin
    Common --> Logger
    Common --> Entrypoints
    Common --> Cache
    Buffers --> Common
    Buffers --> Generic
    Buffers --> Manager
    Utils --> Validation
    Utils --> Sanitize
```

Sources: [samples/common/common.h:18-26](), [samples/common/buffers.h:17-24](), [samples/common/buffers.h:51-52](), [samples/common/buffers.h:222-237](), [samples/common/sampleUtils.h:25-57]()

### Shared error handling and CUDA stream utility

`common.h` defines `CHECK_RETURN_W_MSG` and `CHECK_RETURN` for logging a failure and returning a caller-selected value; the message form includes source file, function, and line information. `ASSERT` logs an assertion failure and exits. `CHECK_WITH_STREAM` checks a CUDA status, prints the CUDA error string and source location to a supplied stream, and exits; `CHECK` selects `std::cerr`. [samples/common/common.h:73-110]()

Within `samplesCommon`, `isDebug()` tests whether `TENSORRT_DEBUG` is present in the environment. `makeCudaStream()` creates a non-blocking CUDA stream and returns it in a `unique_ptr` whose deleter destroys the stream and releases its allocation; if stream creation fails, the returned pointer is reset to null. [samples/common/common.h:112-139]()

`common.h` also imports `buildTimingCacheFromFile` and `updateTimingCacheFile` from `nvinfer1::utils`, and defines `argMagnitudeSort` and `classify` helpers. `argMagnitudeSort` returns indices ordered by descending magnitude; `classify` uses those indices to select the requested top entries from a reference vector. [samples/common/common.h:112-115](), [samples/common/common.h:141-163]()

Sources: [samples/common/common.h:73-110](), [samples/common/common.h:112-163]()

### Data flow from shared helpers to buffer management

The buffer layer uses the shared byte-count helper `samplesCommon::getNbBytes` when reporting or allocating storage. A `GenericBuffer` stores its logical size, capacity, TensorRT `DataType`, and raw allocation. Its allocator and deallocator are template parameters, so the same RAII implementation can back device or host allocations. `BufferManager` groups host and device buffers and is documented as handling allocation, deallocation, host/device copies, and inference-oriented buffer interaction. [samples/common/buffers.h:36-52](), [samples/common/buffers.h:128-138](), [samples/common/buffers.h:171-177](), [samples/common/buffers.h:216-237]()

**Diagram: Buffer-management entities and ownership path**

```mermaid
graph LR
    Type["nvinfer1::DataType"]
    Dims["nvinfer1::Dims"]
    Generic["samplesCommon::GenericBuffer"]
    Alloc["samplesCommon::DeviceAllocator"]
    Free["samplesCommon::DeviceFree"]
    HostAlloc["samplesCommon::HostAllocator"]
    HostFree["samplesCommon::HostFree"]
    Device["samplesCommon::DeviceBuffer"]
    Host["samplesCommon::HostBuffer"]
    Managed["samplesCommon::ManagedBuffer"]
    Manager["samplesCommon::BufferManager"]
    Type --> Generic
    Dims --> Generic
    Generic --> Alloc
    Generic --> Free
    Generic --> HostAlloc
    Generic --> HostFree
    Alloc --> Device
    Free --> Device
    HostAlloc --> Host
    HostFree --> Host
    Device --> Managed
    Host --> Managed
    Managed --> Manager
```

Sources: [samples/common/buffers.h:51-52](), [samples/common/buffers.h:58-78](), [samples/common/buffers.h:128-164](), [samples/common/buffers.h:179-217](), [samples/common/buffers.h:222-237]()

## Engine Management System

The provided source material does not include `sampleEngines` declarations or implementations, so it does not establish engine-loading, deserialization, or build behavior. `common.h` does expose timing-cache utility names through `samplesCommon`, but the imported functions’ implementation and their relationship to engine management are not included in the excerpts. [samples/common/common.h:112-115]()

Sources: [samples/common/common.h:112-115]()

### Network Configuration and Optimization

The provided source material does not include the `sampleEngines` configuration implementation, and therefore does not establish network-build options, optimization-profile handling, or precision configuration. The available shared declarations show only that `common.h` includes TensorRT headers and imports timing-cache helper functions. [samples/common/common.h:18-26](), [samples/common/common.h:112-115]()

Sources: [samples/common/common.h:18-26](), [samples/common/common.h:112-115]()

## Configuration Management

### Configuration Architecture

`sampleUtils.h` declares common argument utilities in namespace `sample`: `validateNonEmpty`, `validateRemoteAutoTuningConfig`, `normalizeDirectoryPath`, `sanitizeRemoteAutoTuningConfig`, and `sanitizeArgv`. The header documents `normalizeDirectoryPath` as ensuring a non-empty directory path ends in `/`. It describes the sanitization functions as removing sensitive credentials from URL-style remote auto-tuning configuration strings and from command-line arguments. [samples/common/sampleUtils.h:25-57]()

**Diagram: Argument utility API mapped to declared functions**

```mermaid
graph LR
    Args["Command-line arguments"]
    Config["Remote auto-tuning config"]
    Validate["sample::validateNonEmpty"]
    ValidateRemote["sample::validateRemoteAutoTuningConfig"]
    SanitizeConfig["sample::sanitizeRemoteAutoTuningConfig"]
    SanitizeArgs["sample::sanitizeArgv"]
    Normalize["sample::normalizeDirectoryPath"]
    Args --> SanitizeArgs
    Config --> ValidateRemote
    Config --> SanitizeConfig
    Args --> Validate
    Config --> Normalize
```

Sources: [samples/common/sampleUtils.h:28-57]()

### Key Configuration Components

| Component | Documented role |
|---|---|
| `validateNonEmpty` | Declared to validate a non-empty value and log an error if it is empty. [samples/common/sampleUtils.h:28-31]() |
| `validateRemoteAutoTuningConfig` | Declared to validate the remote auto-tuning configuration format. [samples/common/sampleUtils.h:33-34]() |
| `normalizeDirectoryPath` | Appends `/` to a non-empty path if the path does not already end with `/`. [samples/common/sampleUtils.h:36-45]() |
| `sanitizeRemoteAutoTuningConfig` | Declared to sanitize credentials in a URL-style configuration string. [samples/common/sampleUtils.h:47-50]() |
| `sanitizeArgv` | Declared to return sanitized command-line arguments, including sanitization of sensitive remote-auto-tuning arguments. [samples/common/sampleUtils.h:52-57]() |

The header provides declarations and documentation for these functions; their implementations are not included in the supplied source. [samples/common/sampleUtils.h:25-60]()

Sources: [samples/common/sampleUtils.h:25-60]()

## Inference Execution Framework

`BufferManager` is the provided buffer-facing abstraction for engine interaction. Its class documentation states that it manages host/device allocation and release, copies between host and device buffers to assist inference, and supports debug dumps for validating inference. The excerpt begins the class interface but does not include its complete methods or establish how it is called by an inference environment. [samples/common/buffers.h:229-237]()

Sources: [samples/common/buffers.h:229-237]()

### Memory Allocation Strategies

`GenericBuffer<AllocFunc, FreeFunc>` is an RAII template whose allocator takes a pointer-to-pointer and a byte count and reports success as a boolean; the free functor accepts the resulting pointer. Construction allocates `nbBytes()` and throws `std::bad_alloc` on failure. Move construction transfers the allocation and resets the source object. Resizing updates the logical size and reallocates only when the requested element count exceeds capacity. [samples/common/buffers.h:36-52](), [samples/common/buffers.h:66-107](), [samples/common/buffers.h:142-156]()

The concrete allocator functors use `cudaMalloc`/`cudaFree` for device storage and `malloc`/`free` for host storage. `DeviceBuffer` and `HostBuffer` bind those functors to `GenericBuffer`. [samples/common/buffers.h:179-217]()

| Buffer type | Allocation and release behavior |
|---|---|
| `DeviceBuffer` | Uses `DeviceAllocator` and `DeviceFree`, backed by `cudaMalloc` and `cudaFree`. [samples/common/buffers.h:179-195](), [samples/common/buffers.h:216-217]() |
| `HostBuffer` | Uses `HostAllocator` and `HostFree`, backed by `malloc` and `free`. [samples/common/buffers.h:197-214](), [samples/common/buffers.h:216-217]() |
| `ManagedBuffer` | Holds one `DeviceBuffer` and one `HostBuffer`. [samples/common/buffers.h:219-227]() |

Sources: [samples/common/buffers.h:36-52](), [samples/common/buffers.h:66-107](), [samples/common/buffers.h:142-156](), [samples/common/buffers.h:179-227]()

## Performance Analysis and Reporting

The provided excerpts do not include `sampleReporting` or its timing, profiling, statistical-analysis, or output implementations. `common.h` imports timing-cache helpers, but this does not document reporting behavior. [samples/common/common.h:112-115]()

Sources: [samples/common/common.h:112-115]()

## Common Utilities and Types

### Memory Management Utilities

`common.h` provides `makeCudaStream()` with RAII ownership for the stream handle. `buffers.h` provides RAII-managed host and device byte buffers, including move construction/assignment and capacity-aware resizing. These are separate helpers: the stream utility owns a CUDA stream, while `GenericBuffer` owns a raw host or device allocation according to its allocator/free-functor types. [samples/common/common.h:122-139](), [samples/common/buffers.h:51-52](), [samples/common/buffers.h:80-107](), [samples/common/buffers.h:142-169]()

Sources: [samples/common/common.h:122-139](), [samples/common/buffers.h:51-52](), [samples/common/buffers.h:80-107](), [samples/common/buffers.h:142-169]()

### Timing and Profiling Infrastructure

The supplied `common.h` excerpt imports `buildTimingCacheFromFile` and `updateTimingCacheFile` from `nvinfer1::utils`; it does not include the `sampleTuning` or `sampleReporting` implementations or define profiler and timer classes. [samples/common/common.h:112-115]()

Sources: [samples/common/common.h:112-115]()

### Data Processing Utilities

The visible `common.h` declarations and inline helpers include `isDebug`, `makeCudaStream`, `argMagnitudeSort`, `classify`, and the beginning of `enableDLA`. The shown `argMagnitudeSort` orders indices by descending absolute value; `classify` maps the resulting top indices into reference labels. The `enableDLA` signature accepts a builder, config, DLA core index, and optional GPU-fallback setting; its implementation is not fully present in the excerpt. [samples/common/common.h:117-139](), [samples/common/common.h:141-168]()

`buffers.h` overloads `GenericBuffer::resize` for `nvinfer1::Dims`, converting dimensions to a volume before resizing. Its byte-size calculation delegates to `samplesCommon::getNbBytes`. [samples/common/buffers.h:128-164]()

Sources: [samples/common/common.h:117-168](), [samples/common/buffers.h:128-164]()

## Half-Precision Support

`samples/common/half.h` identifies itself as an IEEE 754-based half-precision floating-point library and records version 1.12.0. Its header notes that its default tie handling is ties-away-from-zero, unlike IEEE round-to-nearest-even, and that defining `HALF_ROUND_TIES_TO_EVEN=1` opts into IEEE-conformant rounding. It also notes that `parsers/onnxOpenSource/half.h` does so. [samples/common/half.h:1-16](), [samples/common/half.h:35-45]()

The repository also contains `third_party/ieee/half.h`, likewise identified as version 1.12.0 and as a half-precision functionality header. The provided excerpts do not establish which sample targets use either header or how the half types are integrated with sample inference. [third_party/ieee/half.h:18-40]()

Sources: [samples/common/half.h:1-45](), [third_party/ieee/half.h:18-40]()

---

# Page: trtexec and Build-Route Tuning

# trtexec and Build-Route Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/toolchains/cmake_qnx.toolchain](cmake/toolchains/cmake_qnx.toolchain)
- [cmake/toolchains/cmake_qnx_safe.toolchain](cmake/toolchains/cmake_qnx_safe.toolchain)
- [samples/CMakeLists.txt](samples/CMakeLists.txt)
- [samples/common/CMakeLists.txt](samples/common/CMakeLists.txt)
- [samples/sampleCudla/CMakeLists.txt](samples/sampleCudla/CMakeLists.txt)
- [samples/trtSafeExec/trtSafeExec.cpp](samples/trtSafeExec/trtSafeExec.cpp)
- [samples/trtexec/README.md](samples/trtexec/README.md)
- [samples/trtexec/trtexec.cpp](samples/trtexec/trtexec.cpp)
- [tools/polygraphy-extension-trtexec/CHANGELOG.md](tools/polygraphy-extension-trtexec/CHANGELOG.md)
- [tools/polygraphy-extension-trtexec/polygraphy_trtexec/__init__.py](tools/polygraphy-extension-trtexec/polygraphy_trtexec/__init__.py)
- [tools/polygraphy-extension-trtexec/polygraphy_trtexec/args/runner.py](tools/polygraphy-extension-trtexec/polygraphy_trtexec/args/runner.py)
- [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py](tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py)
- [tools/polygraphy-extension-trtexec/setup.py](tools/polygraphy-extension-trtexec/setup.py)
- [tools/polygraphy-extension-trtexec/tests/requirements.txt](tools/polygraphy-extension-trtexec/tests/requirements.txt)
- [tools/polygraphy-extension-trtexec/tests/test_runner_args.py](tools/polygraphy-extension-trtexec/tests/test_runner_args.py)
- [tools/polygraphy-extension-trtexec/tests/test_trtexec.py](tools/polygraphy-extension-trtexec/tests/test_trtexec.py)

</details>



## Purpose and scope

This page documents `trtexec` as a reusable command-line sample for building or loading TensorRT engines, running inference, and measuring performance. It covers the implementation details visible in the supplied source excerpts, the build-route tuning feature referenced by the `trtexec` documentation, and the Polygraphy extension that invokes the `trtexec` executable as a backend. [samples/trtexec/trtexec.cpp:18-23](), [samples/trtexec/README.md:29-37](), [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:18-23]()

Sources: [samples/trtexec/trtexec.cpp:18-23](), [samples/trtexec/README.md:29-37](), [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:18-23]()

---

## Role and build integration

`trtexec` is a command-line wrapper in `samples/` for generating serialized TensorRT engines and benchmarking inference. Its README describes two primary uses: benchmarking with random or user-provided inputs, and generating serialized engines for use by other applications. The sample build is registered in `samples/CMakeLists.txt` alongside shared sample infrastructure. [samples/trtexec/README.md:29-39](), [samples/CMakeLists.txt:64-73]()

The reusable implementation is separated from `main()` so that other command-line programs can build on its engine-building and inference workflow. `trtexec.cpp` includes the common sample modules for devices, engines, inference, options, reporting, tuning, utilities, buffers, and logging. This makes `trtexec` a coordinator over shared sample components rather than a standalone implementation of each subsystem. [samples/trtexec/trtexec.cpp:18-23](), [samples/trtexec/trtexec.cpp:53-63]()

**Natural-language workflow mapped to code entities**
```mermaid
flowchart LR
    User["User requests build or benchmark"]
    Cli["trtexec command-line sample"]
    Impl["samples/trtexec/trtexec.cpp"]
    Entrypoint["trtexecMain"]
    Options["sampleOptions"]
    Engines["sampleEngines"]
    Inference["sampleInference"]
    Reporting["sampleReporting"]
    Tuning["sampleTuning"]
    User --> Cli
    Cli --> Impl
    Impl --> Entrypoint
    Entrypoint --> Options
    Entrypoint --> Engines
    Entrypoint --> Inference
    Entrypoint --> Reporting
    Entrypoint --> Tuning
```

Sources: [samples/trtexec/trtexec.cpp:18-23](), [samples/trtexec/trtexec.cpp:53-63](), [samples/CMakeLists.txt:64-73]()

### Build dependencies

The root CMake configuration enables `BUILD_SAMPLES` by default and discovers TensorRT targets before building sample targets. The samples build creates `tensorrt_samples`, adds `samples/common` and `samples/trtexecCommon`, and registers `trtexec` when regular samples are enabled. The sample build requires an ONNX parser target when samples are enabled. [CMakeLists.txt:48-54](), [samples/CMakeLists.txt:18-20](), [samples/CMakeLists.txt:34-37](), [samples/CMakeLists.txt:60-73]()

The common sample library supplies shared headers and utilities, including `buffers.h`, `common.h`, `ErrorRecorder.h`, `logger.h`, `sampleUtils.h`, and `safeCommon.h`. It links against TensorRT headers, sample-wide definitions, threads, the selected TensorRT sample target, and the ONNX parser target. [samples/common/CMakeLists.txt:18-34](), [samples/common/CMakeLists.txt:66-83]()

Sources: [CMakeLists.txt:48-54](), [samples/CMakeLists.txt:18-20](), [samples/CMakeLists.txt:34-37](), [samples/CMakeLists.txt:60-73](), [samples/common/CMakeLists.txt:18-34](), [samples/common/CMakeLists.txt:66-83]()

---

## `trtexecMain` flow and runtime initialization

The implementation provides factory functions for TensorRT objects. `createRuntime()` initializes the TensorRT library and invokes the resolved runtime factory; `createBuilder()` follows the same pattern for the builder; `createRefitter()` constructs a refitter for a supplied engine. ONNX parsing is similarly mediated by `createONNXParser()` and `createONNXRefitter()`. Each factory passes the sample logger and the corresponding TensorRT or ONNX parser version to its internal creation function. [samples/trtexec/trtexec.cpp:140-190]()

For dynamic-library builds, `initNvinfer()` resolves internal entry points from the runtime library selected by `gUseRuntime`. The runtime factory is required; the refitter factory is attempted and warns if unavailable; the builder factory is resolved when the selected runtime mode is `RuntimeMode::kFULL`. In static builds, the corresponding internal functions are assigned directly. `initNvonnxparser()` applies the analogous dynamic-versus-static setup for the ONNX parser and parser refitter. [samples/trtexec/trtexec.cpp:79-89](), [samples/trtexec/trtexec.cpp:91-119](), [samples/trtexec/trtexec.cpp:121-136]()

The excerpt establishes the object factories and shared component dependencies, but does not include the definition of `trtexecMain` or its complete call sequence. The diagram below therefore maps the visible responsibilities and named components; it does not assert an unshown exact ordering of every operation. [samples/trtexec/trtexec.cpp:53-63](), [samples/trtexec/trtexec.cpp:140-190]()

**Runtime setup and workflow components**
```mermaid
flowchart TD
    Main["trtexecMain"]
    Parse["sampleOptions"]
    InitTRT["initNvinfer"]
    Runtime["createRuntime"]
    Builder["createBuilder"]
    InitParser["initNvonnxparser"]
    Parser["createONNXParser"]
    BuildOrLoad["sampleEngines"]
    Execute["sampleInference"]
    Report["sampleReporting"]
    Tune["sampleTuning"]
    Main --> Parse
    Main --> InitTRT
    InitTRT --> Runtime
    InitTRT --> Builder
    Main --> InitParser
    InitParser --> Parser
    Main --> BuildOrLoad
    Main --> Execute
    Main --> Report
    Main --> Tune
```

Sources: [samples/trtexec/trtexec.cpp:53-63](), [samples/trtexec/trtexec.cpp:91-136](), [samples/trtexec/trtexec.cpp:140-190]()

Sources: [samples/trtexec/trtexec.cpp:53-63](), [samples/trtexec/trtexec.cpp:91-136](), [samples/trtexec/trtexec.cpp:140-190]()

---

## Options, inputs, and engine build or load

The implementation includes `sampleOptions.h` and delegates reusable option handling to the sample infrastructure. The README describes command-line controls for inputs and outputs, iteration counts, precision, and other inference settings. For custom inputs, the documented `--loadInputs` option associates an input tensor name with a binary file; absent custom data, `trtexec` uses randomly generated inputs. [samples/trtexec/trtexec.cpp:53-63](), [samples/trtexec/README.md:35-50]()

The README describes ONNX as a supported model input for engine building and explains that a serialized engine can be saved for inference by another application. In code, the available ONNX parser factory is `createONNXParser()`, while `createBuilder()` provides the TensorRT builder object. The supplied excerpt does not include the engine serialization, engine-file loading, or option-to-builder implementation details, so those internal steps are not specified here. [samples/trtexec/README.md:31-37](), [samples/trtexec/README.md:65-68](), [samples/trtexec/trtexec.cpp:140-179]()

| Concern | Code or interface | Documented role |
|---|---|---|
| Command-line options | `sampleOptions` | Shared option handling used by `trtexec`; the README describes controls for inputs, outputs, iterations, and precision. [samples/trtexec/trtexec.cpp:53-63](), [samples/trtexec/README.md:35-37]() |
| ONNX model parsing | `createONNXParser()` | Creates an ONNX parser for an `INetworkDefinition`. [samples/trtexec/trtexec.cpp:170-179]() |
| Engine building | `createBuilder()` | Creates an `IBuilder` using the configured runtime library and logger. [samples/trtexec/trtexec.cpp:150-158]() |
| Engine serialization | `--saveEngine` | The README identifies this option in the workflow for producing an engine plan. [samples/trtexec/README.md:39-50]() |
| User-provided inputs | `--loadInputs` | Reads binary tensor data associated with an input name. [samples/trtexec/README.md:39-50]() |

Sources: [samples/trtexec/trtexec.cpp:53-63](), [samples/trtexec/trtexec.cpp:140-179](), [samples/trtexec/README.md:31-50](), [samples/trtexec/README.md:65-68]()

---

## Inference and reporting

The implementation includes the shared `sampleInference` and `sampleReporting` modules, along with device, buffer, and utility components. The README characterizes `trtexec` as a tool for running inference, measuring execution time, and reporting performance to help understand bottlenecks. [samples/trtexec/trtexec.cpp:53-63](), [samples/trtexec/README.md:59-62]()

The README documents random inputs by default and binary-file input through `--loadInputs`. It also points to options for timing iterations and network precision, and describes profiling output such as timing traces and layer information in its examples and command-line sections. Exact implementation details for the inference loop and the complete set of report fields are not visible in the supplied excerpts. [samples/trtexec/README.md:35-50](), [samples/trtexec/README.md:3-23]()

**Inference and reporting data flow**
```mermaid
flowchart LR
    Input["Random input or --loadInputs data"]
    Options["sampleOptions"]
    Buffers["buffers.h"]
    Device["sampleDevice"]
    Inference["sampleInference"]
    Reporting["sampleReporting"]
    Output["Latency and profiling output"]
    Options --> Input
    Input --> Buffers
    Device --> Inference
    Buffers --> Inference
    Inference --> Reporting
    Reporting --> Output
```

Sources: [samples/trtexec/trtexec.cpp:53-63](), [samples/trtexec/README.md:35-50](), [samples/trtexec/README.md:59-62]()

---

## Build-route tuning and `--helpBuildRoute`

The `trtexec` README includes a “Global performance tuner” section and names tuning activities including discovering tunable knobs, building a specific configuration, sweeping a configuration space, choosing a search algorithm, accuracy-aware tuning, and use of a tuning cache. It also lists caveats of tuning. These headings establish the documented feature areas, but the supplied README excerpt ends before their detailed instructions. [samples/trtexec/README.md:14-20]()

The implementation includes `sampleTuning.h`, indicating that tuning functionality is integrated into the reusable `trtexec` application. The provided `trtexec.cpp` excerpt does not show the implementation or call sites for `--helpBuildRoute`, nor does it expose the parent/child tuning loop’s data structures, route names, stopping conditions, or persistence behavior. Those details cannot be stated reliably from the supplied source excerpts. [samples/trtexec/trtexec.cpp:53-63](), [samples/trtexec/README.md:14-20]()

**Tuning feature map**
```mermaid
flowchart TD
    User["Global performance tuning"]
    Help["--helpBuildRoute"]
    Tuning["sampleTuning"]
    Discover["Discover tunable knobs"]
    Config["Build one configuration"]
    Sweep["Sweep configuration space"]
    Search["Choose search algorithm"]
    Accuracy["Accuracy-aware tuning"]
    Cache["Tuning cache and resume"]
    User --> Help
    User --> Tuning
    Tuning --> Discover
    Tuning --> Config
    Tuning --> Sweep
    Tuning --> Search
    Tuning --> Accuracy
    Tuning --> Cache
```

Sources: [samples/trtexec/trtexec.cpp:53-63](), [samples/trtexec/README.md:14-20]()

Sources: [samples/trtexec/trtexec.cpp:53-63](), [samples/trtexec/README.md:14-20]()

---

## Polygraphy `trtexec` extension

`tools/polygraphy-extension-trtexec` adds a Polygraphy runner backend that delegates inference to an external `trtexec` executable. `TrtexecRunner` implements Polygraphy’s `BaseRunner` interface and accepts an ONNX model path plus configuration for the executable, timing, device, streams, input shapes, precision, plugins, and engine output. The constructor defaults the executable path to `trtexec` and checks whether it is available on `PATH`. [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:18-23](), [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:44-51](), [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:134-149](), [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:140-143]()

The runner translates Polygraphy inputs into `trtexec` argument formats. `convert_shape()` serializes a named shape using `x` separators; `parse_input_shapes()` joins named shapes; `parse_profile_dicts()` converts the first profile’s minimum, optimum, and maximum shapes into the corresponding shape specifications. `parse_layer_precisions()` maps supported Polygraphy precision names to `trtexec` precision strings and reports an unsupported precision through `G_LOGGER.critical`. [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:53-88](), [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:90-114]()

The extension extracts inference statistics by scanning the `trtexec` performance output for a `Latency:` line and parsing its comma-separated metrics. If no such line is found, it reports a critical logger message. The package registers an entry point in the `polygraphy.run.plugins` group, allowing Polygraphy to discover the extension’s argument-group exporter. [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:116-132](), [tools/polygraphy-extension-trtexec/setup.py:41-49]()

**Polygraphy extension integration path**
```mermaid
flowchart LR
    CLI["polygraphy run"]
    PluginEntry["trtexec-runner entry point"]
    ArgGroups["export_argument_groups"]
    Runner["TrtexecRunner"]
    Shapes["parse_input_shapes / parse_profile_dicts"]
    Precision["parse_layer_precisions"]
    Process["trtexec subprocess"]
    ParseStats["get_inference_time"]
    Result["Polygraphy runner result"]
    CLI --> PluginEntry
    PluginEntry --> ArgGroups
    ArgGroups --> Runner
    Runner --> Shapes
    Runner --> Precision
    Runner --> Process
    Process --> ParseStats
    ParseStats --> Result
```

Sources: [tools/polygraphy-extension-trtexec/setup.py:41-49](), [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:53-114](), [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:116-149]()

### Packaging and tests

The package metadata names the distribution `polygraphy_trtexec`, takes its version from `polygraphy_trtexec.__version__`, and declares `polygraphy>=0.49.0` as a runtime dependency. The provided test requirements pin Polygraphy and several related packages and include `pytest`. The supplied files identify test modules for the runner and its argument group, but their test cases are not included in the excerpts. [tools/polygraphy-extension-trtexec/setup.py:18-52](), [tools/polygraphy-extension-trtexec/tests/requirements.txt:1-7]()

Sources: [tools/polygraphy-extension-trtexec/setup.py:18-52](), [tools/polygraphy-extension-trtexec/tests/requirements.txt:1-7]()

---

# Page: C++ Samples Catalog

# C++ Samples Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/README.md](samples/README.md)
- [samples/sampleCudla/sampleCudla.cpp](samples/sampleCudla/sampleCudla.cpp)
- [samples/sampleDynamicReshape/README.md](samples/sampleDynamicReshape/README.md)
- [samples/sampleIOFormats/CMakeLists.txt](samples/sampleIOFormats/CMakeLists.txt)
- [samples/sampleIOFormats/README.md](samples/sampleIOFormats/README.md)
- [samples/sampleIOFormats/sampleIOFormats.cpp](samples/sampleIOFormats/sampleIOFormats.cpp)
- [samples/sampleOnnxMNIST/README.md](samples/sampleOnnxMNIST/README.md)

</details>



## Purpose and scope

This page catalogs the C++ samples named for section 5.3: `sampleOnnxMNIST`, `sampleDynamicReshape`, `sampleIOFormats`, `sampleNamedDimensions`, `sampleNonZeroPlugin`, `sampleProgressMonitor`, `sampleEditableTimingCache`, `sampleDistCollective`, and `sampleCudla`. The samples README classifies several as “Hello World” or TensorRT API samples and provides short descriptions; the available sample-specific documentation gives implementation detail for `sampleOnnxMNIST`, `sampleDynamicReshape`, and `sampleIOFormats`, plus part of `sampleCudla`’s implementation. [samples/README.md:5-21]()

Implementation details for `sampleNamedDimensions`, `sampleNonZeroPlugin`, `sampleProgressMonitor`, `sampleEditableTimingCache`, and `sampleDistCollective` are not present in the supplied file contents. This page therefore identifies their stated roles without inferring their internal behavior. [samples/README.md:12-21]()

Sources: [samples/README.md:5-21]()

## Catalog at a glance

| Sample | Catalog description and available detail |
|---|---|
| `sampleOnnxMNIST` | “Hello World” for TensorRT with ONNX. Its README describes parsing an MNIST ONNX model, building a TensorRT engine, and running inference. [samples/README.md:5-10]() [samples/sampleOnnxMNIST/README.md:18-31]() |
| `sampleDynamicReshape` | Digit recognition with dynamic shapes. Its README describes a dynamic-shape preprocessing network followed by an ONNX MNIST network. [samples/README.md:12-18]() [samples/sampleDynamicReshape/README.md:20-32]() |
| `sampleIOFormats` | Specifies TensorRT I/O formats for an MNIST ONNX model. Its README discusses `kLINEAR`, `kHWC`, and `kCHW32`. [samples/README.md:12-21]() [samples/sampleIOFormats/README.md:15-21]() |
| `sampleNamedDimensions` | Works with named input dimensions in an ONNX sample. [samples/README.md:12-19]() |
| `sampleNonZeroPlugin` | Demonstrates adding a plugin with data-dependent output shapes. [samples/README.md:12-20]() |
| `sampleProgressMonitor` | Demonstrates Progress Monitor API usage. [samples/README.md:12-21]() |
| `sampleEditableTimingCache` | Demonstrates creating a deterministic build using an editable timing cache. [samples/README.md:12-18]() |
| `sampleDistCollective` | Named in the requested page scope, but not described in the supplied sample catalog. [samples/README.md:5-37]() |
| `sampleCudla` | Uses the cuDLA API to run a TensorRT engine; the catalog labels it aarch64-only. The available C++ excerpt shows device setup, task submission, and resource cleanup. [samples/README.md:12-16]() [samples/sampleCudla/sampleCudla.cpp:69-94]() |

Sources: [samples/README.md:5-37](), [samples/sampleOnnxMNIST/README.md:18-31](), [samples/sampleDynamicReshape/README.md:20-32](), [samples/sampleIOFormats/README.md:15-21](), [samples/sampleCudla/sampleCudla.cpp:69-94]()

## `sampleOnnxMNIST`: ONNX parsing through inference

The README presents `sampleOnnxMNIST` as a TensorRT “Hello World” sample that converts an MNIST model in ONNX format into a TensorRT network and runs inference. Its described stages are ONNX parsing, engine construction, and inference. [samples/README.md:5-10]() [samples/sampleOnnxMNIST/README.md:18-31]()

### Network construction and engine build

The documented parser is created with `nvonnxparser::createParser(*network, sample::gLogger.getTRTLogger())`. The model file is passed to `parseFromFile`; if parsing fails, the sample logs an error and exits. Once parsing has populated the network, the README describes creating an `IBuilder` and building a serialized engine with `builder->buildSerializedNetwork(*network, *config)`. [samples/sampleOnnxMNIST/README.md:33-61]()

The README identifies representative network operations: ReLU activation, convolution, matrix multiplication, pooling, scale, and shuffle. It notes that the fully connected layer is deprecated in favor of matrix multiplication, with bias addable using an elementwise sum. [samples/sampleOnnxMNIST/README.md:69-92]()

### Input and execution flow

The sample input is a PGM image. The model expects an image of shape `1x28x28`, scaled to `[0,1]`; the documented execution goal is to run inference with the generated TensorRT engine and compare the result with the expected MNIST output. [samples/sampleOnnxMNIST/README.md:61-67]()

**Diagram: `sampleOnnxMNIST` natural-language stages mapped to code entities**

Sources: [samples/sampleOnnxMNIST/README.md:33-67]()

```mermaid
flowchart LR
    ONNX_Model["MNIST ONNX model"] --> parseFromFile["parser->parseFromFile"]
    parseFromFile --> network["INetworkDefinition"]
    network --> buildSerializedNetwork["builder->buildSerializedNetwork"]
    buildSerializedNetwork --> plan["IHostMemory serialized plan"]
    plan --> inference["TensorRT inference"]
    PGM["PGM input scaled to [0,1]"] --> inference
    inference --> result["MNIST output"]
```

Sources: [samples/sampleOnnxMNIST/README.md:33-67]()

## `sampleDynamicReshape`: two-engine dynamic-shape pipeline

`sampleDynamicReshape` demonstrates accepting dynamically shaped input and resizing it for an ONNX MNIST model that expects a fixed-size input. The README describes two networks and two engines: a preprocessing network with a dynamic input, and a parsed MNIST prediction network. [samples/README.md:12-18]() [samples/sampleDynamicReshape/README.md:20-32]()

### Preprocessor network and optimization profile

The preprocessor network is created with `NetworkDefinitionCreationFlag::kSTRONGLY_TYPED`. Its input is declared with `Dims4{-1, 1, -1, -1}`, where the `-1` dimensions are supplied at runtime. A resize layer sets the output dimensions to the prediction model’s expected input dimensions, and that tensor is marked as the network output. [samples/sampleDynamicReshape/README.md:34-47]()

The preprocessor’s builder configuration receives an optimization profile. The documented profile uses `kMIN` dimensions `{1, 1, 1, 1}`, `kOPT` dimensions `{1, 1, 28, 28}`, and `kMAX` dimensions `{1, 1, 56, 56}`. The README explains that these selectors define the valid range and the shape TensorRT optimizes for. [samples/sampleDynamicReshape/README.md:62-76]()

### Prediction network and execution data flow

The MNIST model is parsed into a second strongly typed network. Before building that engine, the sample adds a Softmax layer, sets its axis to `1`, unmarks the original output, and marks the Softmax output instead. The README describes building and deserializing both serialized plans into `ICudaEngine` objects. [samples/sampleDynamicReshape/README.md:49-60] [samples/sampleDynamicReshape/README.md:97-120]()

At inference time, the sample copies the input to device memory, calls `mPreprocessorContext->setInputShape(inputTensorName, inputDims)`, and executes the preprocessing engine with `executeV2`. The preprocessor output is written directly to the prediction engine’s input device buffer; the prediction engine then runs with its own `executeV2` call, and the output is copied back to host memory. [samples/sampleDynamicReshape/README.md:123-148]()

**Diagram: `sampleDynamicReshape` natural-language pipeline mapped to code entities**

Sources: [samples/sampleDynamicReshape/README.md:34-47](), [samples/sampleDynamicReshape/README.md:62-76](), [samples/sampleDynamicReshape/README.md:123-148]()

```mermaid
flowchart LR
    input["Runtime input dimensions"] --> setInputShape["mPreprocessorContext->setInputShape"]
    setInputShape --> preprocessor["mPreprocessorContext->executeV2"]
    preprocessor --> predictionInput["mPredictionInput device buffer"]
    predictionInput --> prediction["mPredictionContext->executeV2"]
    prediction --> output["mOutput.deviceBuffer"]
    output --> hostCopy["cudaMemcpy device-to-host"]
    profile["Optimization profile kMIN/kOPT/kMAX"] --> preprocessor
```

Sources: [samples/sampleDynamicReshape/README.md:62-76](), [samples/sampleDynamicReshape/README.md:123-148]()

## `sampleIOFormats`: explicit TensorRT I/O format constraints

`sampleIOFormats` builds an engine from an MNIST ONNX model and performs inference, comparing outputs with a golden reference. Its documented purpose is to specify input formats `TensorFormat::kLINEAR`, `TensorFormat::kHWC`, and `TensorFormat::kCHW32` for Float32. [samples/README.md:12-21]() [samples/sampleIOFormats/README.md:15-17]()

The README identifies `ITensor::setAllowedFormats` as the API used to state which format the input supports. The sample implementation declares `SampleIOFormats::build`, `verify`, and `infer`; `constructNetwork` is documented as parsing the MNIST ONNX model and creating a TensorRT network. [samples/sampleIOFormats/README.md:19-31]() [samples/sampleIOFormats/sampleIOFormats.cpp:201-235]()

The implementation excerpt defines `BufferDesc`, which computes buffer layout differently for `kLINEAR`, `kCHW32`, and `kHWC`. For `kCHW32`, it rounds the channel dimension up in groups of 32 and records a vector width of 32. For `kHWC`, it reorders the dimensions and sets `channelPivot`. `SampleBuffer` uses this descriptor to allocate storage sized for the chosen format. [samples/sampleIOFormats/sampleIOFormats.cpp:72-125]() [samples/sampleIOFormats/sampleIOFormats.cpp:136-199]()

The sample’s CMake target is `sample_io_formats`; it links `trt_samples_common` and `TRT_SAMPLES::tensorrt`, and is added as a dependency of `tensorrt_samples`. [samples/sampleIOFormats/CMakeLists.txt:17-25]()

Sources: [samples/sampleIOFormats/README.md:15-31](), [samples/sampleIOFormats/sampleIOFormats.cpp:72-125](), [samples/sampleIOFormats/sampleIOFormats.cpp:136-199](), [samples/sampleIOFormats/sampleIOFormats.cpp:201-235](), [samples/sampleIOFormats/CMakeLists.txt:17-25]()

### Format verification matrix

| Format | Layout behavior documented in the implementation excerpt | Sample-level purpose |
|---|---|---|
| `kLINEAR` | Copies the four dimensions into the descriptor and uses a final extent of `1`. [samples/sampleIOFormats/sampleIOFormats.cpp:77-87]() | One of the explicitly tested Float32 input formats. [samples/sampleIOFormats/README.md:15-17]() |
| `kCHW32` | Rounds channels up by 32, uses a final extent of `32`, and records `scalarPerVector = 32`. [samples/sampleIOFormats/sampleIOFormats.cpp:88-96]() | One of the explicitly tested Float32 input formats. [samples/sampleIOFormats/README.md:15-17]() |
| `kHWC` | Reorders the descriptor dimensions and sets `channelPivot = true`. [samples/sampleIOFormats/sampleIOFormats.cpp:97-105]() | One of the explicitly tested Float32 input formats. [samples/sampleIOFormats/README.md:15-17]() |

Sources: [samples/sampleIOFormats/sampleIOFormats.cpp:77-105](), [samples/sampleIOFormats/README.md:15-17]()

## `sampleNamedDimensions`, `sampleNonZeroPlugin`, and `sampleProgressMonitor`

The catalog describes `sampleNamedDimensions` as working with named input dimensions. It describes `sampleNonZeroPlugin` as adding a plugin with data-dependent output shapes, and `sampleProgressMonitor` as demonstrating the Progress Monitor API. The supplied contents do not include their READMEs or C++ implementations, so class names, call sequences, and runtime details cannot be established here. [samples/README.md:12-21]()

| Sample | Stated focus |
|---|---|
| `sampleNamedDimensions` | Named input dimensions in an ONNX sample. [samples/README.md:16-19]() |
| `sampleNonZeroPlugin` | Plugin integration for data-dependent output shapes. [samples/README.md:17-20]() |
| `sampleProgressMonitor` | Progress Monitor API usage. [samples/README.md:18-21]() |

Sources: [samples/README.md:12-21]()

## `sampleEditableTimingCache`

The catalog describes `sampleEditableTimingCache` as creating a deterministic build using an editable timing cache. No sample-specific README or implementation excerpt was supplied, so this page does not infer how the sample edits or applies the cache. [samples/README.md:12-18]()

Sources: [samples/README.md:12-18]()

## `sampleDistCollective`

`sampleDistCollective` is part of the requested page scope, but it is not listed or described in the supplied `samples/README.md` excerpt, and no implementation file was provided. Its purpose and code-level behavior therefore cannot be documented from the available sources. [samples/README.md:1-37]()

Sources: [samples/README.md:1-37]()

## `sampleCudla`: cuDLA task submission

The catalog identifies `sampleCudla` as a C++ sample that uses the cuDLA API to run a TensorRT engine and labels it aarch64-only. [samples/README.md:12-16]()

### `DlaContext` lifecycle and execution

The provided C++ excerpt defines `DlaContext` under `#if ENABLE_DLA`. Its constructor initializes CUDA, selects device 0, creates a cuDLA device using `CUDLA_CUDA_DLA`, checks that at least one engine is available, creates a non-blocking CUDA stream, deserializes loadable data, and creates I/O tensors. [samples/sampleCudla/sampleCudla.cpp:69-94]()

`DlaContext::submit` copies each host input buffer to its corresponding GPU buffer asynchronously on `mStream`. It then populates `mTask` with the module handle, registered input and output tensors, tensor counts, and null wait/signal event pointers, before calling `cudlaSubmitTask`. After submission, it queues asynchronous copies from GPU output buffers to the host output buffers. `synchronize` waits for the stream to finish. [samples/sampleCudla/sampleCudla.cpp:135-179]()

The destructor unregisters input and output memory from cuDLA, frees the GPU buffers, clears tensor descriptors, destroys the CUDA stream, unloads the cuDLA module, and destroys the cuDLA device. [samples/sampleCudla/sampleCudla.cpp:96-133]()

**Diagram: `DlaContext` lifecycle mapped to cuDLA and CUDA entities**

Sources: [samples/sampleCudla/sampleCudla.cpp:69-94](), [samples/sampleCudla/sampleCudla.cpp:96-133](), [samples/sampleCudla/sampleCudla.cpp:135-179]()

```mermaid
flowchart LR
    loadable["loadable data"] --> DlaContext["DlaContext constructor"]
    DlaContext --> cudlaCreateDevice["cudlaCreateDevice"]
    DlaContext --> cudaStream["cudaStreamCreateWithFlags"]
    DlaContext --> deserialize["deserialize"]
    DlaContext --> createIoTensors["createIoTensors"]
    hostInput["inputBufVec host buffers"] --> cudaMemcpyHtoD["cudaMemcpyAsync HostToDevice"]
    cudaMemcpyHtoD --> cudlaSubmitTask["cudlaSubmitTask"]
    cudlaSubmitTask --> cudaMemcpyDtoH["cudaMemcpyAsync DeviceToHost"]
    cudaMemcpyDtoH --> hostOutput["outputBufVec host buffers"]
    hostOutput --> synchronize["DlaContext::synchronize"]
    synchronize --> cleanup["DlaContext destructor"]
    cleanup --> cudlaMemUnregister["cudlaMemUnregister"]
    cleanup --> cudlaModuleUnload["cudlaModuleUnload"]
    cleanup --> cudlaDestroyDevice["cudlaDestroyDevice"]
```

Sources: [samples/sampleCudla/sampleCudla.cpp:69-94](), [samples/sampleCudla/sampleCudla.cpp:96-133](), [samples/sampleCudla/sampleCudla.cpp:135-179]()

### Error handling and supported execution context

The sample defines `CHECK_CUDLA(expr)` to check cuDLA status and log an error before exiting on failure. The visible implementation also uses CUDA checks around device, stream, memory-copy, and cleanup operations. [samples/sampleCudla/sampleCudla.cpp:50-58]() [samples/sampleCudla/sampleCudla.cpp:74-93]()

The excerpt only shows the `ENABLE_DLA`-guarded context and methods through `synchronize`; it does not show the rest of the sample’s entry point or any additional DLA configuration. [samples/sampleCudla/sampleCudla.cpp:69-94]() [samples/sampleCudla/sampleCudla.cpp:135-185]()

Sources: [samples/sampleCudla/sampleCudla.cpp:50-58](), [samples/sampleCudla/sampleCudla.cpp:69-94](), [samples/sampleCudla/sampleCudla.cpp:135-185]()

## Sample data and running prerequisites

The samples README says many samples require the TensorRT sample data package unless data is already mounted under `/usr/src/tensorrt/data`. It documents setting `TRT_DATADIR` to the extracted data directory and shows `mnist/` among the expected data subdirectories. [samples/README.md:38-62]()

The `sampleOnnxMNIST` and `sampleIOFormats` READMEs refer users to the shared sample-data preparation instructions. `sampleOnnxMNIST` documents invocation with `--datadir` and an optional `--useDLACore`; `sampleIOFormats` documents `--datadir` and `--useDLACore` options. [samples/sampleOnnxMNIST/README.md:94-106]() [samples/sampleIOFormats/README.md:33-49]()

Sources: [samples/README.md:38-62](), [samples/sampleOnnxMNIST/README.md:94-106](), [samples/sampleIOFormats/README.md:33-49]()

---

# Page: Safety Samples and Safe Runtime

# Safety Samples and Safe Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/toolchains/cmake_qnx.toolchain](cmake/toolchains/cmake_qnx.toolchain)
- [cmake/toolchains/cmake_qnx_safe.toolchain](cmake/toolchains/cmake_qnx_safe.toolchain)
- [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp](plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.cpp)
- [plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h](plugin/bertQKVToContextPlugin/qkvToContextInt8InterleavedPlugin.h)
- [plugin/bertQKVToContextPlugin/qkvToContextPlugin.h](plugin/bertQKVToContextPlugin/qkvToContextPlugin.h)
- [plugin/common/bertCommon.h](plugin/common/bertCommon.h)
- [plugin/common/checkMacrosPlugin.h](plugin/common/checkMacrosPlugin.h)
- [plugin/common/common.cuh](plugin/common/common.cuh)
- [plugin/common/plugin.h](plugin/common/plugin.h)
- [plugin/roiAlignPlugin/roiAlignKernel.h](plugin/roiAlignPlugin/roiAlignKernel.h)
- [samples/CMakeLists.txt](samples/CMakeLists.txt)
- [samples/README.md](samples/README.md)
- [samples/common/CMakeLists.txt](samples/common/CMakeLists.txt)
- [samples/common/safeCommon.h](samples/common/safeCommon.h)
- [samples/sampleCudla/CMakeLists.txt](samples/sampleCudla/CMakeLists.txt)
- [samples/sampleOnnxMNIST/README.md](samples/sampleOnnxMNIST/README.md)
- [samples/trtSafeExec/trtSafeExec.cpp](samples/trtSafeExec/trtSafeExec.cpp)
- [samples/trtexec/trtexec.cpp](samples/trtexec/trtexec.cpp)

</details>



## Purpose and scope

This page documents the safety-oriented build modes and sample targets visible in the supplied TensorRT OSS build and sample configuration. It covers how `TRT_SAFETY_INFERENCE_ONLY` and `BUILD_SAFE_SAMPLES` select safety dependencies and sample targets, the shared safety helpers in `safeCommon.h`, and the repository’s named safety applications. The supplied source excerpts identify `trtSafeExec`, `sampleSafeMNIST`, and `sampleSafePluginV3`, but do not include their implementation bodies; accordingly, details of their graph, allocator, and CUDA Graph behavior are not inferred here. [CMakeLists.txt:48-60](); [CMakeLists.txt:105-113](); [samples/CMakeLists.txt:29-32](); [samples/README.md:32-36](); [samples/common/safeCommon.h:18-24]()

Sources: `CMakeLists.txt`, `samples/CMakeLists.txt`, `samples/README.md`, `samples/common/safeCommon.h`

## Safety build modes

The root CMake configuration declares `BUILD_SAFE_SAMPLES` with a default of `OFF` and `TRT_SAFETY_INFERENCE_ONLY` with a default of `OFF`. If safety inference-only mode is enabled while safe samples are disabled, CMake turns `BUILD_SAFE_SAMPLES` on in the cache. [CMakeLists.txt:48-60]()

When `BUILD_SAFE_SAMPLES` is enabled, dependency discovery selects `TensorRT-SafeInference` for inference-only builds and `TensorRT-Automotive` otherwise. In the shown configuration, the non-safety path instead discovers `TensorRT-Enterprise`. The build then exposes safety runtime aliases `nvinfer_safe_shared` and `nvinfer_safe_debug` when safe samples are enabled. [CMakeLists.txt:105-113](); [CMakeLists.txt:140-143]()

The `TRT_SAFETY_INFERENCE_ONLY` branch disables the OSS plugins, parsers, and regular samples by forcing `BUILD_PLUGINS`, `BUILD_PARSERS`, and `BUILD_SAMPLES` off. It also creates the `trt_global_definitions` interface target; the excerpt shows it beginning to link against `TRTSAFE::nvinfer_safe_shared`, but does not include the remainder of that target’s definition. [CMakeLists.txt:156-168]()

| Mode | Configuration effect | Sample selection |
|---|---|---|
| `BUILD_SAFE_SAMPLES=ON`, `TRT_SAFETY_INFERENCE_ONLY=OFF` | Finds `TensorRT-Automotive`; defines safe runtime aliases. [CMakeLists.txt:105-110](); [CMakeLists.txt:140-143]() | In the regular sample configuration, safe samples are added when unified builder plus samples are enabled, or when `BUILD_SAFE_SAMPLES` is enabled. [samples/CMakeLists.txt:105-108]() |
| `TRT_SAFETY_INFERENCE_ONLY=ON` | Automatically enables `BUILD_SAFE_SAMPLES` if needed; finds `TensorRT-SafeInference`; disables plugins, parsers, and regular samples. [CMakeLists.txt:57-60](); [CMakeLists.txt:105-108](); [CMakeLists.txt:156-163]() | Selects `sampleSafeMNIST`, `sampleSafePluginV3`, and `trtSafeExec`. [samples/CMakeLists.txt:29-32]() |
| Neither safety option enabled | Finds `TensorRT-Enterprise`. [CMakeLists.txt:105-113]() | Uses the regular sample selection path; safety samples are not added by the shown safety-specific conditions. [samples/CMakeLists.txt:29-33](); [samples/CMakeLists.txt:105-108]() |

Sources: `CMakeLists.txt`, `samples/CMakeLists.txt`

### Build-mode selection diagram

This diagram maps the build options to the CMake branches and resulting targets. [CMakeLists.txt:48-60](); [CMakeLists.txt:105-113](); [CMakeLists.txt:140-143](); [CMakeLists.txt:156-168](); [samples/CMakeLists.txt:29-32](); [samples/CMakeLists.txt:105-108]()

```mermaid
flowchart TD
    "TRT_SAFETY_INFERENCE_ONLY=ON" --> "BUILD_SAFE_SAMPLES=ON"
    "BUILD_SAFE_SAMPLES=ON" --> "find_package_TensorRT_SafeInference"
    "BUILD_SAFE_SAMPLES=ON_and_inference_only_OFF" --> "find_package_TensorRT_Automotive"
    "TRT_SAFETY_INFERENCE_ONLY=OFF_and_BUILD_SAFE_SAMPLES=OFF" --> "find_package_TensorRT_Enterprise"
    "TRT_SAFETY_INFERENCE_ONLY=ON" --> "BUILD_PLUGINS_OFF"
    "TRT_SAFETY_INFERENCE_ONLY=ON" --> "BUILD_PARSERS_OFF"
    "TRT_SAFETY_INFERENCE_ONLY=ON" --> "BUILD_SAMPLES_OFF"
    "TRT_SAFETY_INFERENCE_ONLY=ON" --> "trt_global_definitions"
    "TRT_SAFETY_INFERENCE_ONLY_sample_branch" --> "sampleSafeMNIST"
    "TRT_SAFETY_INFERENCE_ONLY_sample_branch" --> "sampleSafePluginV3"
    "TRT_SAFETY_INFERENCE_ONLY_sample_branch" --> "trtSafeExec"
    "BUILD_SAFE_SAMPLES_or_unified_builder_and_samples" --> "sampleSafeMNIST"
    "BUILD_SAFE_SAMPLES_or_unified_builder_and_samples" --> "sampleSafePluginV3"
```

Sources: `CMakeLists.txt`, `samples/CMakeLists.txt`

## Safety targets and sample roles

The sample README lists two safety samples: `sampleSafeMNIST`, described as building a safety engine for MNIST, and `sampleSafePluginV3`, described as using safety-supported plugins with safety engines. The safety-inference-only branch of `samples/CMakeLists.txt` adds these samples plus `trtSafeExec`. [samples/README.md:32-36](); [samples/CMakeLists.txt:29-32]()

| Target or sample | What the supplied sources establish |
|---|---|
| `trtSafeExec` | Included in the safety-inference-only sample list. Its implementation file is named `samples/trtSafeExec/trtSafeExec.cpp`, but its contents were not supplied; execution flow, safe graph handling, allocator behavior, and CUDA Graph behavior cannot be detailed from the excerpts. [samples/CMakeLists.txt:29-32]() |
| `sampleSafeMNIST` | Listed as a C++ ONNX safety sample for building a safety engine for MNIST. It is selected in safety-inference-only mode and can also be selected in the regular branch under the safety/unified-builder condition. [samples/README.md:32-36](); [samples/CMakeLists.txt:29-32](); [samples/CMakeLists.txt:105-108]() |
| `sampleSafePluginV3` | Listed as a C++ ONNX sample using safety-supported plugins with safety engines. It is selected alongside `sampleSafeMNIST` in the safety-inference-only and regular safety-enabled conditions. [samples/README.md:32-36](); [samples/CMakeLists.txt:29-32](); [samples/CMakeLists.txt:105-108]() |

Sources: `samples/README.md`, `samples/CMakeLists.txt`

## Shared safety helpers

`samples/common/safeCommon.h` includes the safe runtime, safe recorder, and runtime base headers, alongside CUDA runtime support. For QNX-safe builds, it conditionally includes `cuda_runtime_api_safe_ex.h` and `sys/procmgr.h`. [samples/common/safeCommon.h:21-24](); [samples/common/safeCommon.h:43-55]()

The header defines `CUDA_CHECK` through `CHECK_WITH_STREAM`: a non-success CUDA status is reported with source file and line information, then terminates the process. `SAFE_ASSERT` likewise reports a failed condition and exits. `SAFE_API_CALL` checks an `nvinfer2::safe` API result, logs and throws the returned `ErrorCode` on failure, and logs a verbose success message otherwise. [samples/common/safeCommon.h:59-72](); [samples/common/safeCommon.h:122-145]()

Safety logging helpers prepend a timestamp and severity marker, then forward messages through `ISafeRecorder` methods: `reportDebug`, `reportVerbose`, `reportInfo`, `reportWarn`, and `reportError`. [samples/common/safeCommon.h:76-120]()

The shared sample library includes `safeCommon.h` and `safeErrorRecorder.h` among its sources. It links `trt_global_definitions` and the TensorRT headers, and uses either the discovered TensorRT CUDA runtime target or `CUDA::cudart_static`. [samples/common/CMakeLists.txt:18-34](); [samples/common/CMakeLists.txt:66-83]()

Sources: `samples/common/safeCommon.h`, `samples/common/CMakeLists.txt`

### Safety API and error-handling flow

The following associates the safety-oriented concepts with identifiers present in the supplied code. [samples/common/safeCommon.h:21-24](); [samples/common/safeCommon.h:59-72](); [samples/common/safeCommon.h:91-120](); [samples/common/safeCommon.h:122-145]()

```mermaid
flowchart LR
    "safe_sample" --> "SAFE_API_CALL"
    "SAFE_API_CALL" --> "nvinfer2_safe_ErrorCode"
    "SAFE_API_CALL" --> "safeLogError"
    "SAFE_API_CALL" --> "safeLogVerbose"
    "safeLogError" --> "ISafeRecorder_reportError"
    "safeLogVerbose" --> "ISafeRecorder_reportVerbose"
    "CUDA_CHECK" --> "CHECK_WITH_STREAM"
    "CHECK_WITH_STREAM" --> "cudaGetErrorString"
    "CHECK_WITH_STREAM" --> "exit_FAILURE"
    "SAFE_ASSERT" --> "exit_FAILURE"
```

Sources: `samples/common/safeCommon.h`

## `trtexec` safety-related integration visible in the excerpt

The reusable `samples/trtexec/trtexec.cpp` source conditionally includes the `nvinfer2::safe` namespace when `ENABLE_UNIFIED_BUILDER` is defined. In that same conditional block it declares a weak global `gSafeRecorder`, initialized as a `SampleSafeRecorder` at `Severity::kINFO`. [samples/trtexec/trtexec.cpp:70-74]()

A later conditional section defines `processSafetyPluginLibrary`. The supplied excerpt shows that it receives an `ISafePluginRegistry`, a dynamic-library handle, and `SafetyPluginLibraryArgument`; it rejects a null library and looks up the symbol `getSafetyPluginCreator`. The remaining function body is not included, so further plugin-registration behavior is not described here. [samples/trtexec/trtexec.cpp:192-206]()

The file also tracks a `RuntimeMode` in `gUseRuntime`, and `createRuntime()` initializes the selected library and invokes the internal runtime-creation function. The excerpt does not establish how that runtime-mode mechanism relates to the safety sample’s `trtSafeExec` graph execution. [samples/trtexec/trtexec.cpp:87-90](); [samples/trtexec/trtexec.cpp:140-148]()

Sources: `samples/trtexec/trtexec.cpp`

## QNX-safe build considerations

The QNX-safe toolchain configures an AArch64 QNX target, requires `QNX_HOST`, `QNX_TARGET`, and `CUDA`, and adds the `IS_QNX_SAFE=1` compile definition. It directs CUDA compilation to the `aarch64-qnx-safe` target directory and supplies SafeCUDA-related flags, including `--cudadevrt=none`, `-lslog2`, and `-legacy-launch-seq`. [cmake/toolchains/cmake_qnx_safe.toolchain:18-38](); [cmake/toolchains/cmake_qnx_safe.toolchain:48-52](); [cmake/toolchains/cmake_qnx_safe.toolchain:67-73](); [cmake/toolchains/cmake_qnx_safe.toolchain:109-136]()

The toolchain sets `CMAKE_TRY_COMPILE_TARGET_TYPE` to `STATIC_LIBRARY` because SafeCUDA does not provide `cudadevrt`, which the default CMake test compilation would otherwise try to link. It also configures QNX-safe include and library paths and disables CMake’s CUDA runtime linkage because TensorRT manages that linkage manually. [cmake/toolchains/cmake_qnx_safe.toolchain:87-94](); [cmake/toolchains/cmake_qnx_safe.toolchain:120-136]()

By comparison, the non-safe QNX toolchain selects QNX and GCC versions based on the `CUDA` environment value, configures CUDA for `aarch64-qnx`, and adds the safety headers from the non-safe QNX include path. The supplied excerpts distinguish these toolchain configurations but do not document a complete build invocation. [cmake/toolchains/cmake_qnx.toolchain:17-46](); [cmake/toolchains/cmake_qnx.toolchain:107-137]()

Sources: `cmake/toolchains/cmake_qnx_safe.toolchain`, `cmake/toolchains/cmake_qnx.toolchain`

### QNX-safe toolchain mapping

This diagram connects the QNX-safe platform configuration to the corresponding toolchain entities. [cmake/toolchains/cmake_qnx_safe.toolchain:18-38](); [cmake/toolchains/cmake_qnx_safe.toolchain:67-94](); [cmake/toolchains/cmake_qnx_safe.toolchain:109-136]()

```mermaid
flowchart TD
    "QNX_HOST_and_QNX_TARGET" --> "cmake_qnx_safe.toolchain"
    "CUDA_ROOT" --> "cmake_qnx_safe.toolchain"
    "cmake_qnx_safe.toolchain" --> "CMAKE_SYSTEM_NAME_QNX"
    "cmake_qnx_safe.toolchain" --> "CMAKE_SYSTEM_PROCESSOR_aarch64"
    "cmake_qnx_safe.toolchain" --> "IS_QNX_SAFE_1"
    "cmake_qnx_safe.toolchain" --> "aarch64-qnx-safe"
    "aarch64-qnx-safe" --> "SafeCUDA_include_and_lib_paths"
    "SafeCUDA" --> "cudadevrt_none"
    "SafeCUDA" --> "lslog2"
    "SafeCUDA" --> "CMAKE_TRY_COMPILE_TARGET_TYPE_STATIC_LIBRARY"
    "CMAKE_CUDA_RUNTIME_LIBRARY_none" --> "TensorRT_managed_CUDA_linkage"
```

Sources: `cmake/toolchains/cmake_qnx_safe.toolchain`

## Build and target wiring

At the root level, safe runtime aliases are created when `BUILD_SAFE_SAMPLES` is enabled. The safety-inference-only branch sets `BUILD_SAMPLES` off, but `samples/CMakeLists.txt` has an explicit branch for `TRT_SAFETY_INFERENCE_ONLY` that adds the three safety targets. Thus the sample list in that branch is distinct from the ordinary `TRT_BUILD_SAMPLES` selection. [CMakeLists.txt:140-143](); [CMakeLists.txt:156-163](); [samples/CMakeLists.txt:29-37]()

In the non-inference-only sample configuration, `samples/CMakeLists.txt` also adds `sampleSafeMNIST` and `sampleSafePluginV3` when unified builder and regular samples are enabled, or when `BUILD_SAFE_SAMPLES` is enabled. The excerpt does not show the individual sample subdirectory build definitions, so it does not establish their exact source files, linked libraries, or executable names. [samples/CMakeLists.txt:105-108]()

Sources: `CMakeLists.txt`, `samples/CMakeLists.txt`

## Evidence boundaries

The provided repository excerpts do not include the contents of `samples/trtSafeExec/trtSafeExec.cpp`, `samples/sampleSafeMNIST`, or `samples/sampleSafePluginV3`. Therefore, the detailed safe-runtime graph lifecycle, safe allocator classes, CUDA Graph capture/replay calls, and the samples’ internal data flow cannot be substantiated here. The available evidence supports the build selection, sample descriptions, shared safety API/error helpers, the partial `trtexec` safety integration, and QNX-safe toolchain setup documented above. [samples/CMakeLists.txt:29-32](); [samples/README.md:32-36](); [samples/common/safeCommon.h:21-24](); [samples/trtexec/trtexec.cpp:192-206](); [cmake/toolchains/cmake_qnx_safe.toolchain:109-136]()

Sources: `samples/CMakeLists.txt`, `samples/README.md`, `samples/common/safeCommon.h`, `samples/trtexec/trtexec.cpp`, `cmake/toolchains/cmake_qnx_safe.toolchain`

---

# Page: Python Samples

# Python Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/python/engine_refit_onnx_bidaf/requirements.txt](samples/python/engine_refit_onnx_bidaf/requirements.txt)
- [samples/python/introductory_parser_samples/requirements.txt](samples/python/introductory_parser_samples/requirements.txt)
- [samples/python/network_api_pytorch_mnist/requirements.txt](samples/python/network_api_pytorch_mnist/requirements.txt)
- [samples/python/non_zero_plugin/requirements.txt](samples/python/non_zero_plugin/requirements.txt)
- [samples/python/onnx_custom_plugin/requirements.txt](samples/python/onnx_custom_plugin/requirements.txt)
- [samples/python/onnx_packnet/requirements.txt](samples/python/onnx_packnet/requirements.txt)
- [samples/python/python_plugin/requirements.txt](samples/python/python_plugin/requirements.txt)
- [samples/python/sample_weight_stripping/notebooks/weight_stripping.ipynb](samples/python/sample_weight_stripping/notebooks/weight_stripping.ipynb)
- [samples/python/sample_weight_stripping/requirements.txt](samples/python/sample_weight_stripping/requirements.txt)

</details>



## Purpose and scope

The `samples/python/` collection is intended to demonstrate Python-based TensorRT workflows. This page covers the sample families named for section 5.5, while distinguishing workflow details visible in the supplied files from topics for which those files provide only dependency metadata. The available weight-stripping notebook introduces a ResNet-50 workflow that builds full and weight-stripped engines, runs inference, compares plan sizes, and includes an advanced lean-runtime topic. [samples/python/sample_weight_stripping/notebooks/weight_stripping.ipynb:33-52]()

Sources: [samples/python/sample_weight_stripping/notebooks/weight_stripping.ipynb:33-52]()

## Sample groups

| Sample | What the available files establish |
|---|---|
| `introductory_parser_samples` | Its requirements include Pillow, CUDA Python, NumPy, and supporting packages. The supplied file does not show its parser implementation. [samples/python/introductory_parser_samples/requirements.txt:1-7]() |
| `network_api_pytorch_mnist` | Its requirements include PyTorch and TorchVision, in addition to CUDA Python and supporting packages. The supplied file does not show its network construction or inference code. [samples/python/network_api_pytorch_mnist/requirements.txt:1-9]() |
| `onnx_packnet` | Its requirements include ONNX, ONNX GraphSurgeon, PyTorch, and TorchVision. The supplied file does not show model conversion or engine execution. [samples/python/onnx_packnet/requirements.txt:1-9]() |
| `engine_refit_onnx_bidaf` | Its requirements include ONNX and NLTK. The supplied file does not show the engine build, refit, or inference path. [samples/python/engine_refit_onnx_bidaf/requirements.txt:1-10]() |
| `sample_weight_stripping` | Its notebook presents a ResNet-50 example covering full and weight-stripped engine builds, inference, optional serialization, benchmarking, plan-size comparison, and lean-runtime use. [samples/python/sample_weight_stripping/notebooks/weight_stripping.ipynb:33-52]() |
| `python_plugin` | Its requirements include CuPy, Numba, Numba CUDA, PyTorch, Polygraphy, and ONNX GraphSurgeon; Triton is included on non-Windows platforms. The supplied file does not show plugin implementation details. [samples/python/python_plugin/requirements.txt:1-18]() |
| `non_zero_plugin` | Its requirements include CuPy, PyTorch, Polygraphy, and ONNX GraphSurgeon. The supplied file does not show the plugin’s implementation or execution flow. [samples/python/non_zero_plugin/requirements.txt:1-14]() |
| `onnx_custom_plugin` | Its requirements include ONNX, ONNX GraphSurgeon, NLTK, and CUDA Python. The supplied file does not show how the ONNX graph or plugin is constructed. [samples/python/onnx_custom_plugin/requirements.txt:1-12]() |
| `quickly_deployable_plugins` | The sample is in the requested scope, but no corresponding file contents were supplied here to document its code entities or workflow. |
| `aliased_io_plugin` | The sample is in the requested scope, but no corresponding file contents were supplied here to document its code entities or workflow. |
| `cute_dsl_plugin` | The sample is in the requested scope, but no corresponding file contents were supplied here to document its code entities or workflow. |
| `V2→V3 migration` | This topic is in the requested scope, but no corresponding file contents were supplied here to document migration steps or code entities. |
| `strongly_type_autocast` | The sample is in the requested scope, but no corresponding file contents were supplied here to document its behavior. |
| `dds_faster_rcnn` | The sample is in the requested scope, but no corresponding file contents were supplied here to document its implementation or data flow. |
| `stream_writer` | The sample is in the requested scope, but no corresponding file contents were supplied here to document its implementation or usage. |

Sources: [samples/python/introductory_parser_samples/requirements.txt:1-7](), [samples/python/network_api_pytorch_mnist/requirements.txt:1-9](), [samples/python/onnx_packnet/requirements.txt:1-9](), [samples/python/engine_refit_onnx_bidaf/requirements.txt:1-10](), [samples/python/sample_weight_stripping/notebooks/weight_stripping.ipynb:33-52](), [samples/python/python_plugin/requirements.txt:1-18](), [samples/python/non_zero_plugin/requirements.txt:1-14](), [samples/python/onnx_custom_plugin/requirements.txt:1-12]()

## Weight-stripping notebook: workflow outline

The notebook frames weight stripping as a way to produce a smaller engine plan by omitting refittable weights and supplying them later through refitting. Its ResNet-50 outline compares full and weight-stripped builds and inference, optionally serializes the refitted engine, benchmarks inference, compares plan sizes, and discusses weight stripping with the lean runtime. [samples/python/sample_weight_stripping/notebooks/weight_stripping.ipynb:33-52]()

**ResNet-50 notebook workflow**

```mermaid
flowchart TD
    "ResNet50 model and test image" --> "Build full TensorRT engine"
    "ResNet50 model and test image" --> "Build weight-stripped TensorRT engine"
    "Build full TensorRT engine" --> "Run inference with full engine"
    "Build weight-stripped TensorRT engine" --> "Refit weights"
    "Refit weights" --> "Run inference with weight-stripped engine"
    "Run inference with weight-stripped engine" --> "Optional serialization"
    "Run inference with full engine" --> "Inference benchmarking"
    "Run inference with weight-stripped engine" --> "Inference benchmarking"
    "Build full TensorRT engine" --> "Compare engine plan sizes"
    "Build weight-stripped TensorRT engine" --> "Compare engine plan sizes"
    "Weight-stripped engine" --> "Advanced topic: lean runtime"
```

Sources: [samples/python/sample_weight_stripping/notebooks/weight_stripping.ipynb:33-52]()

The notebook introduction explains the deployment motivation: separate engine plans can duplicate weights across SKU-specific plans. It describes building a refittable engine under the assumption that refitted weights match the build weights, then stripping refittable weights to reduce plan size and supplying weights later through the refit API. [samples/python/sample_weight_stripping/notebooks/weight_stripping.ipynb:35-41]()

Sources: [samples/python/sample_weight_stripping/notebooks/weight_stripping.ipynb:35-41]()

## Dependency map

The provided requirements files document sample-level Python dependencies. They are dependency declarations, not evidence of the samples’ complete runtime behavior.

| Sample | Declared packages of interest |
|---|---|
| `introductory_parser_samples` | `Pillow`, `cuda-python`, `numpy`, `pyyaml`, `requests`, `tqdm`; `pywin32` on Windows. [samples/python/introductory_parser_samples/requirements.txt:1-7]() |
| `network_api_pytorch_mnist` | `torch`, `torchvision`, `Pillow`, `cuda-python`, `numpy`, `pyyaml`, `requests`, `tqdm`; `pywin32` on Windows. [samples/python/network_api_pytorch_mnist/requirements.txt:1-9]() |
| `onnx_packnet` | `onnx`, `onnx-graphsurgeon`, `torch`, `torchvision`, `numpy`, `pyyaml`, `requests`, `tqdm`. [samples/python/onnx_packnet/requirements.txt:1-9]() |
| `engine_refit_onnx_bidaf` | `onnx`, `nltk`, `wget`, `cuda-python`, `numpy`, `pyyaml`, `requests`, `tqdm`; `pywin32` on Windows. [samples/python/engine_refit_onnx_bidaf/requirements.txt:1-10]() |
| `python_plugin` | `cupy-cuda12x`, `numba`, `numba-cuda[cu12]`, `torch`, `polygraphy`, `onnx-graphsurgeon`; `triton` on non-Windows platforms. [samples/python/python_plugin/requirements.txt:1-18]() |
| `non_zero_plugin` | `cupy-cuda12x`, `torch`, `polygraphy`, `onnx-graphsurgeon`, `cuda-python`. [samples/python/non_zero_plugin/requirements.txt:1-14]() |
| `onnx_custom_plugin` | `onnx`, `onnx-graphsurgeon`, `nltk`, `wget`, `cuda-python`; ONNX GraphSurgeon is specified with a minimum version. [samples/python/onnx_custom_plugin/requirements.txt:1-12]() |
| `sample_weight_stripping` | `Pillow`, `cuda-python`, `numpy`, `pyyaml`, `requests`, `tqdm`; `pywin32` on Windows. [samples/python/sample_weight_stripping/requirements.txt:1-7]() |

Sources: [samples/python/introductory_parser_samples/requirements.txt:1-7](), [samples/python/network_api_pytorch_mnist/requirements.txt:1-9](), [samples/python/onnx_packnet/requirements.txt:1-9](), [samples/python/engine_refit_onnx_bidaf/requirements.txt:1-10](), [samples/python/python_plugin/requirements.txt:1-18](), [samples/python/non_zero_plugin/requirements.txt:1-14](), [samples/python/onnx_custom_plugin/requirements.txt:1-12](), [samples/python/sample_weight_stripping/requirements.txt:1-7]()

## Dependency relationships and code entities

The following map associates sample directory names with the dependency entities explicitly declared in their requirements files. It does not imply that a package is used in a particular function or code path; the supplied files do not include those implementations.

**Sample names to declared package names**

```mermaid
flowchart LR
    "introductory_parser_samples" --> "cuda-python"
    "introductory_parser_samples" --> "Pillow"
    "network_api_pytorch_mnist" --> "torch"
    "network_api_pytorch_mnist" --> "torchvision"
    "onnx_packnet" --> "onnx"
    "onnx_packnet" --> "onnx-graphsurgeon"
    "engine_refit_onnx_bidaf" --> "onnx"
    "engine_refit_onnx_bidaf" --> "nltk"
    "python_plugin" --> "numba-cuda[cu12]"
    "python_plugin" --> "polygraphy"
    "python_plugin" --> "onnx-graphsurgeon"
    "non_zero_plugin" --> "cupy-cuda12x"
    "non_zero_plugin" --> "polygraphy"
    "onnx_custom_plugin" --> "onnx"
    "onnx_custom_plugin" --> "onnx-graphsurgeon"
    "sample_weight_stripping" --> "cuda-python"
    "sample_weight_stripping" --> "Pillow"
```

Sources: [samples/python/introductory_parser_samples/requirements.txt:1-7](), [samples/python/network_api_pytorch_mnist/requirements.txt:1-9](), [samples/python/onnx_packnet/requirements.txt:1-9](), [samples/python/engine_refit_onnx_bidaf/requirements.txt:1-10](), [samples/python/python_plugin/requirements.txt:1-18](), [samples/python/non_zero_plugin/requirements.txt:1-14](), [samples/python/onnx_custom_plugin/requirements.txt:1-12](), [samples/python/sample_weight_stripping/requirements.txt:1-7]()

**Weight-stripping terms to notebook workflow stages**

```mermaid
flowchart LR
    "ResNet50" --> "Full TensorRT engine"
    "ResNet50" --> "Weight-stripped TensorRT engine"
    "Weight-stripped TensorRT engine" --> "Refit weights"
    "Refit weights" --> "Inference"
    "Refitted engine" --> "Optional serialization"
    "Full engine and refitted engine" --> "Inference benchmarking"
    "Full engine and weight-stripped engine" --> "Plan size comparison"
    "Weight stripping" --> "Lean runtime topic"
```

Sources: [samples/python/sample_weight_stripping/notebooks/weight_stripping.ipynb:33-52]()

## Evidence limits

The supplied source excerpts include requirements files for several samples and only the introductory portion of the weight-stripping notebook. They do not include sample implementation files for parser construction, network definition, plugin classes, ONNX graph edits, refit calls, or stream writing. Accordingly, this page records dependency declarations and the notebook’s stated outline but does not infer function-level behavior for those areas. [samples/python/introductory_parser_samples/requirements.txt:1-7](), [samples/python/network_api_pytorch_mnist/requirements.txt:1-9](), [samples/python/onnx_packnet/requirements.txt:1-9](), [samples/python/engine_refit_onnx_bidaf/requirements.txt:1-10](), [samples/python/sample_weight_stripping/notebooks/weight_stripping.ipynb:33-52](), [samples/python/python_plugin/requirements.txt:1-18](), [samples/python/non_zero_plugin/requirements.txt:1-14](), [samples/python/onnx_custom_plugin/requirements.txt:1-12]()

Sources: [samples/python/introductory_parser_samples/requirements.txt:1-7](), [samples/python/network_api_pytorch_mnist/requirements.txt:1-9](), [samples/python/onnx_packnet/requirements.txt:1-9](), [samples/python/engine_refit_onnx_bidaf/requirements.txt:1-10](), [samples/python/sample_weight_stripping/notebooks/weight_stripping.ipynb:33-52](), [samples/python/python_plugin/requirements.txt:1-18](), [samples/python/onnx_custom_plugin/requirements.txt:1-12]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [include/NvOnnxParser.h](include/NvOnnxParser.h)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/docstrings/infer/pyCoreDoc.h](python/docstrings/infer/pyCoreDoc.h)
- [python/docstrings/infer/pyGraphDoc.h](python/docstrings/infer/pyGraphDoc.h)
- [python/docstrings/infer/pyPluginDoc.h](python/docstrings/infer/pyPluginDoc.h)
- [python/docstrings/parsers/pyOnnxDoc.h](python/docstrings/parsers/pyOnnxDoc.h)
- [python/include/utils.h](python/include/utils.h)
- [python/requirements.txt](python/requirements.txt)
- [python/src/infer/pyCore.cpp](python/src/infer/pyCore.cpp)
- [python/src/infer/pyFoundationalTypes.cpp](python/src/infer/pyFoundationalTypes.cpp)
- [python/src/infer/pyGraph.cpp](python/src/infer/pyGraph.cpp)
- [python/src/infer/pyPlugin.cpp](python/src/infer/pyPlugin.cpp)
- [python/src/parsers/pyOnnx.cpp](python/src/parsers/pyOnnx.cpp)
- [python/src/utils.cpp](python/src/utils.cpp)

</details>



## Purpose and scope

The `python/` tree provides pybind11 bindings between Python and TensorRT’s C++ interfaces. This page describes the binding areas visible in the supplied source: core inference, network construction, foundational types, plugins, and ONNX parsing; shared conversion and error utilities; and the CMake setup for building module variants across Python versions. Packaging-wheel internals and `build.sh` behavior are not described here because their implementation files were not included in the source material.

Sources: [python/CMakeLists.txt:18-63](), [python/src/infer/pyCore.cpp:18-32](), [python/src/infer/pyGraph.cpp:18-36](), [python/src/infer/pyFoundationalTypes.cpp:18-29](), [python/src/infer/pyPlugin.cpp:18-25](), [python/src/parsers/pyOnnx.cpp:18-30]()

---

## Binding architecture

The binding implementation is split by API area. `pyCore.cpp` covers core objects such as builders, loggers, engines, runtimes, and execution contexts; `pyGraph.cpp` adapts `INetworkDefinition`; `pyFoundationalTypes.cpp` adapts types such as `Dims` and `Weights`; `pyPlugin.cpp` contains plugin bindings; and `pyOnnx.cpp` adapts the ONNX parser interface. These translation units include `ForwardDeclarations.h` and shared utilities, and several include their corresponding docstring headers. [python/src/infer/pyCore.cpp:18-28](), [python/src/infer/pyGraph.cpp:18-32](), [python/src/infer/pyFoundationalTypes.cpp:18-25](), [python/src/infer/pyPlugin.cpp:18-25](), [python/src/parsers/pyOnnx.cpp:18-26]()

**Diagram: Python-facing API areas and implementation files**

```mermaid
flowchart LR
  Python["Python API"]
  Core["pyCore.cpp"]
  Graph["pyGraph.cpp"]
  Types["pyFoundationalTypes.cpp"]
  Plugin["pyPlugin.cpp"]
  Onnx["pyOnnx.cpp"]
  Infer["TensorRT inference API"]
  Network["INetworkDefinition"]
  Foundational["Dims / Weights / DataType"]
  PluginAPI["TensorRT plugin interfaces"]
  Parser["nvonnxparser::IParser"]

  Python --> Core
  Python --> Graph
  Python --> Types
  Python --> Plugin
  Python --> Onnx
  Core --> Infer
  Graph --> Network
  Types --> Foundational
  Plugin --> PluginAPI
  Onnx --> Parser
```

Sources: [python/src/infer/pyCore.cpp:18-32](), [python/src/infer/pyGraph.cpp:18-36](), [python/src/infer/pyFoundationalTypes.cpp:18-29](), [python/src/infer/pyPlugin.cpp:18-25](), [python/src/parsers/pyOnnx.cpp:18-30]()

---

## Core inference bindings: `pyCore`

`pyCore.cpp` holds adapters for TensorRT’s core runtime and build interfaces. Its lambdas expose optimization-profile shape operations and execution-context functions to Python. [python/src/infer/pyCore.cpp:18-38]()

For `IOptimizationProfile`, `opt_profile_set_shape` calls `setDimensions` for the `kMIN`, `kOPT`, and `kMAX` selectors and raises a Python runtime error if a call fails. `opt_profile_get_shape` retrieves those three dimension sets when a minimum shape is present. The corresponding shape-input adapters use `setShapeValuesV2`, `getNbShapeValues`, and `getShapeValuesV2`; the getter returns the minimum, optimum, and maximum values when shape data is available. [python/src/infer/pyCore.cpp:36-88]()

The binding also converts CUDA stream handles between Python-compatible integer values and `cudaStream_t`. For execution contexts, `execute_v2` passes a vector of integer addresses as binding pointers, while `execute_async_v3` forwards a stream handle to `enqueueV3`. Tensor-address helpers similarly translate between integer handles and pointers for `setTensorAddress` and `getTensorAddress`. [python/src/infer/pyCore.cpp:90-110](), [python/src/infer/pyCore.cpp:131-159]()

`infer_shapes` allocates space for names based on the engine’s I/O tensor count, calls `IExecutionContext::inferShapes`, raises a Python `RuntimeError` on a negative result, and returns the names reported by the API. [python/src/infer/pyCore.cpp:113-129]()

Sources: [python/src/infer/pyCore.cpp:18-38](), [python/src/infer/pyCore.cpp:47-88](), [python/src/infer/pyCore.cpp:90-110](), [python/src/infer/pyCore.cpp:113-159]()

---

## Network bindings: `pyGraph`

`pyGraph.cpp` adapts the network-definition API and supplies helper lambdas where C++ pointer-array signatures need Python-friendly containers. For example, `add_concatenation` accepts a vector of `ITensor*` and passes its data and size to `INetworkDefinition::addConcatenation`. The plugin helpers similarly adapt vectors of execution tensors and shape tensors for `addPluginV2` and `addPluginV3`. [python/src/infer/pyGraph.cpp:18-32](), [python/src/infer/pyGraph.cpp:93-116]()

The Python plugin-function adapter supports a creation request selected from the network’s `kPREFER_AOT_PYTHON_PLUGINS` and `kPREFER_JIT_PYTHON_PLUGINS` flags. It rejects the case where both flags are set, then invokes the Python function with a request describing the preferred implementation. A second adapter makes the request strict, choosing AOT or JIT based on its `aot` argument. [python/src/infer/pyGraph.cpp:118-137]()

The file also provides helpers for optional weights and for converting Python vectors into `Permutation` values. These helpers validate dimension bounds before writing the C++ representation. [python/src/infer/pyGraph.cpp:40-61]()

Sources: [python/src/infer/pyGraph.cpp:40-61](), [python/src/infer/pyGraph.cpp:93-137]()

---

## Foundational types

`pyFoundationalTypes.cpp` adapts `Weights`, `Dims`, and related fundamental types. Its `Weights` constructors support an empty typed weight object, a pointer-and-count representation, and a NumPy array. The NumPy path requires a valid, contiguous C-style array and derives the TensorRT data type from the array dtype. [python/src/infer/pyFoundationalTypes.cpp:18-25](), [python/src/infer/pyFoundationalTypes.cpp:31-48]()

The `Dims` adapters construct dimensions from a vector, enforce the `Dims::MAX_DIMS` limit, and provide tuple-like string formatting, length, indexing, slicing, and assignment. Negative indexes are translated relative to the dimension count, and indexing operations perform bounds checks. Specialized constructors validate the expected sizes for `Dims2`, `DimsHW`, `Dims3`, and `Dims4`. [python/src/infer/pyFoundationalTypes.cpp:50-80](), [python/src/infer/pyFoundationalTypes.cpp:82-134](), [python/src/infer/pyFoundationalTypes.cpp:136-162]()

Sources: [python/src/infer/pyFoundationalTypes.cpp:18-48](), [python/src/infer/pyFoundationalTypes.cpp:50-80](), [python/src/infer/pyFoundationalTypes.cpp:82-162]()

---

## Plugin bindings

`pyPlugin.cpp` contains the plugin-related bindings and includes `NvInferPythonPlugin.h`. It defines wrapper and implementation types for plugin interfaces, including `PyIPluginV2DynamicExtImpl`. [python/src/infer/pyPlugin.cpp:18-25](), [python/src/infer/pyPlugin.cpp:65-92]()

The shown `PyIPluginV2DynamicExtImpl` methods bridge C++ virtual calls to Python overrides. For example, `supportsFormatCombination` acquires the Python GIL, looks up the `supports_format_combination` override, converts the input/output descriptors into a vector, calls the Python method, and converts the result to `bool`. Missing overrides and conversion or runtime exceptions are handled through the file’s plugin exception macros. [python/src/infer/pyPlugin.cpp:32-47](), [python/src/infer/pyPlugin.cpp:109-141]()

`initialize` also acquires the GIL and invokes a Python override when one exists; if no override exists, it defaults to success. `terminate` invokes a Python override if provided. [python/src/infer/pyPlugin.cpp:143-187]()

Sources: [python/src/infer/pyPlugin.cpp:18-25](), [python/src/infer/pyPlugin.cpp:32-47](), [python/src/infer/pyPlugin.cpp:65-92](), [python/src/infer/pyPlugin.cpp:109-187]()

---

## ONNX parser bindings: `pyOnnx`

`pyOnnx.cpp` is the pybind11 adapter for `nvonnxparser`. Its lambdas convert Python buffers into the pointer-and-byte-count form expected by parser methods. `parse` obtains a `py::buffer_info`, releases the GIL, and calls `IParser::parse`; `parseFromFile` forwards a filename to `IParser::parseFromFile`. [python/src/parsers/pyOnnx.cpp:18-26](), [python/src/parsers/pyOnnx.cpp:35-45]()

Other adapters expose model-support checks, subgraph queries, used version-compatible plugin library names, model-proto loading, and initializer loading. The file also defines corresponding buffer and pointer adapters for `IParserRefitter`, including `refitFromBytes` and `refitFromFile`. [python/src/parsers/pyOnnx.cpp:47-89](), [python/src/parsers/pyOnnx.cpp:106-123]()

`pyonnx2trt::errorCodeStr` maps parser error codes to string names. `parserErrorStr` assembles an error description using node information and parser error details, except for model-deserialization and refit errors, for which it returns the error information without node context. [python/src/parsers/pyOnnx.cpp:128-168]()

The visible beginning of `bindOnnx` registers a `NodeIndices` vector type and starts registering `IParser` as the Python-visible `OnnxParser` class. [python/src/parsers/pyOnnx.cpp:170-174]()

Sources: [python/src/parsers/pyOnnx.cpp:18-26](), [python/src/parsers/pyOnnx.cpp:35-89](), [python/src/parsers/pyOnnx.cpp:91-123](), [python/src/parsers/pyOnnx.cpp:128-174]()

---

## Docstring headers

Long-form binding documentation is stored separately from binding logic in headers under `python/docstrings/infer/`. `pyCoreDoc.h` contains documentation strings for core API items, including `ILogger`, `Logger`, and `IProfiler`; the `ILogger` documentation describes the logger’s relationship to builders, engines, and runtimes and the requirements for a custom logger implementation. [python/docstrings/infer/pyCoreDoc.h:18-55](), [python/docstrings/infer/pyCoreDoc.h:57-74](), [python/docstrings/infer/pyCoreDoc.h:115-140]()

`pyGraphDoc.h` stores documentation strings for network-related enums and concepts, including `LayerType` and tensor formats. Its `LayerTypeDoc` namespace names layer categories such as convolution, pooling, plugin, quantize, dequantize, and attention-related layers. [python/docstrings/infer/pyGraphDoc.h:18-87]()

`pyPluginDoc.h` stores plugin-interface documentation. The shown `IPluginV2Doc` strings describe plugin purpose and lifecycle methods, including configuration, initialization, execution, serialization, destruction, and cloning. [python/docstrings/infer/pyPluginDoc.h:18-38](), [python/docstrings/infer/pyPluginDoc.h:40-120]()

The ONNX parser translation unit includes `parsers/pyOnnxDoc.h`, but the contents of that header were not included in the supplied source material. [python/src/parsers/pyOnnx.cpp:18-23]()

Sources: [python/docstrings/infer/pyCoreDoc.h:18-55](), [python/docstrings/infer/pyCoreDoc.h:57-74](), [python/docstrings/infer/pyCoreDoc.h:115-140](), [python/docstrings/infer/pyGraphDoc.h:18-87](), [python/docstrings/infer/pyPluginDoc.h:18-38](), [python/docstrings/infer/pyPluginDoc.h:40-120](), [python/src/parsers/pyOnnx.cpp:18-23]()

---

## Shared utilities

`python/include/utils.h` declares shared helpers in `tensorrt::utils`. These include dynamic-library operations (`nvdllOpen`, `dllClose`, `dllGetSym`), TensorRT-to-NumPy dtype conversion (`nptype`), NumPy-to-TensorRT dtype conversion (`type`), and `throwPyError` for raising Python exceptions from C++. The header also defines `weights_to_numpy`, which creates a NumPy view over supported weight data while retaining the C++ object as the view’s base. [python/include/utils.h:52-95](), [python/include/utils.h:190-192]()

`utils.cpp` implements platform-specific library loading: Windows uses `LoadLibraryA`, `FreeLibrary`, and `GetProcAddress`; non-Windows builds use `dlopen`, `dlclose`, and `dlsym`. [python/src/utils.cpp:20-28](), [python/src/utils.cpp:43-76]()

The data-type helpers map supported TensorRT types to byte sizes and NumPy dtypes. Types without a NumPy mapping in `nptype` return `nullptr`; unsupported NumPy input types produce a Python `ValueError` through `PY_ASSERT_VALUE_ERROR`. `throwPyError` sets the Python error and throws `py::error_already_set`. [python/src/utils.cpp:78-97](), [python/src/utils.cpp:99-118](), [python/src/utils.cpp:121-164]()

Sources: [python/include/utils.h:52-95](), [python/include/utils.h:103-116](), [python/include/utils.h:190-192](), [python/src/utils.cpp:20-28](), [python/src/utils.cpp:35-76](), [python/src/utils.cpp:78-164]()

---

## CMake build and module variants

`python/CMakeLists.txt` defines a CMake project named `TRTPyBinds` and sets C++20 as the required language standard. It lists Python versions 3.8 through 3.14 as the default build set, exposes `TRT_BUILD_PYTHON_PY_VERSIONS` as a cache string, and requires a Python 3 interpreter. [python/CMakeLists.txt:18-34](), [python/CMakeLists.txt:51-59]()

The build disables pybind11’s automatic Python detection with `PYBIND11_NOPYTHON` and includes `FetchPyBind11`. It creates an aggregate custom target named `tensorrt_python_bindings`. [python/CMakeLists.txt:61-72]()

For non-RTX products, the configured module names are `tensorrt`, `tensorrt_lean`, and `tensorrt_dispatch`; RTX products use `tensorrt_rtx`. The `tensorrt` module is removed from the module list when `TRT_BUILD_ONNX_PARSER` is disabled. [python/CMakeLists.txt:36-49]()

`createBindingLibrary(moduleName, pyVersion)` creates a module target named `tensorrt_bindings_${moduleName}_${pyVersion}` and adds the `src` subdirectory for that target. It marks `tensorrt` and `tensorrt_rtx` as full bindings using `TRT_PYTHON_IS_FULL_BINDINGS`; other module names receive the non-full setting. [python/CMakeLists.txt:74-103]()

The target links to `pybind11::module`. On Windows it additionally links `pybind11::windows_extras`; on other platforms it disables build RPATH and sets an `$ORIGIN` link option so the module can use TensorRT libraries shipped with standalone wheels. Python headers are located beneath the configured externals path, and the shown platform logic selects an architecture-specific `pyconfig.h` path for x86 or aarch64. [python/CMakeLists.txt:105-117](), [python/CMakeLists.txt:119-157]()

For the `tensorrt` module, the shown CMake logic links `tensorrt` and `nvonnxparser`; it also links `tensorrt_plugins` when plugins are built, or `nvinfer_plugin` when that target exists in a build where plugins are not built in the current graph. [python/CMakeLists.txt:164-173]()

**Diagram: CMake module selection and target creation**

```mermaid
flowchart TD
  Versions["TRT_BUILD_PYTHON_PY_VERSIONS"]
  Product["TRT_PRODUCT_IS_RTX"]
  Modules["TRT_PYTHON_MODULE_NAMES"]
  Parser["TRT_BUILD_ONNX_PARSER"]
  Create["createBindingLibrary(moduleName, pyVersion)"]
  Target["tensorrt_bindings_moduleName_pyVersion"]
  Sources["add_subdirectory(src)"]
  Pybind["pybind11::module"]
  Aggregate["tensorrt_python_bindings"]

  Product --> Modules
  Parser --> Modules
  Versions --> Create
  Modules --> Create
  Create --> Target
  Target --> Sources
  Target --> Pybind
  Target --> Aggregate
```

Sources: [python/CMakeLists.txt:29-49](), [python/CMakeLists.txt:61-72](), [python/CMakeLists.txt:74-107]()

---

## Packaging and build-script coverage

The supplied source material does not include `python/build.sh` or the packaging directory contents. As a result, this page cannot verify the script’s invocation parameters or document the implementation, contents, and relationships of `bindings_wheel`, `libs_wheel`, `frontend_sdist`, and `metapackage`. `python/requirements.txt` does show version-conditioned NumPy pins and a placeholder wheel path pattern, but it does not establish the full wheel-build or packaging workflow. [python/requirements.txt:1-6]()

Sources: [python/requirements.txt:1-6]()

---

# Page: Demo Applications

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/DeBERTa/.gitignore](demo/DeBERTa/.gitignore)
- [demo/DeBERTa/README.md](demo/DeBERTa/README.md)
- [demo/DeBERTa/deberta_onnx_modify.py](demo/DeBERTa/deberta_onnx_modify.py)
- [demo/DeBERTa/deberta_ort_inference.py](demo/DeBERTa/deberta_ort_inference.py)
- [demo/DeBERTa/deberta_pytorch2onnx.py](demo/DeBERTa/deberta_pytorch2onnx.py)
- [demo/DeBERTa/deberta_tensorrt_inference.py](demo/DeBERTa/deberta_tensorrt_inference.py)
- [demo/DeBERTa/requirements.txt](demo/DeBERTa/requirements.txt)
- [demo/EfficientDet/notebooks/EfficientDet-TensorRT8.ipynb](demo/EfficientDet/notebooks/EfficientDet-TensorRT8.ipynb)
- [demo/EfficientDet/notebooks/README.md](demo/EfficientDet/notebooks/README.md)

</details>



## Purpose and scope

This page documents the DeBERTa and EfficientDet demonstrations under `demo/`: the DeBERTa export, ONNX transformation, and inference workflows, and the EfficientDet TensorRT notebook. The DeBERTa demo provides paths through TensorRT and ONNX Runtime with the TensorRT execution provider; the EfficientDet material is a Jupyter walkthrough for building a TensorRT engine from a pretrained TensorFlow checkpoint. [demo/DeBERTa/README.md:15-20]() [demo/EfficientDet/notebooks/README.md:1-7]()

Sources: [demo/DeBERTa/README.md:15-20]() [demo/EfficientDet/notebooks/README.md:1-7]()

## DeBERTa demo

DeBERTa’s disentangled attention performs more attention computation than regular BERT attention and involves indirect memory accesses for gather operations. The demo shows how to export a Hugging Face DeBERTa V2 model, prepare its ONNX graph for TensorRT, optionally replace the disentangled-attention subgraph with a plugin node, and measure inference performance and correctness. [demo/DeBERTa/README.md:15-20]()

The workflow is split across `deberta_pytorch2onnx.py`, `deberta_onnx_modify.py`, `deberta_tensorrt_inference.py`, and `deberta_ort_inference.py`. The export script creates the ONNX model; the graph-modification script removes unsupported `UINT8` casts and can insert `DisentangledAttention_TRT` nodes; the inference scripts exercise TensorRT engines or ONNX Runtime sessions. [demo/DeBERTa/deberta_pytorch2onnx.py:18-23] [demo/DeBERTa/deberta_onnx_modify.py:18-32] [demo/DeBERTa/deberta_tensorrt_inference.py:18-36] [demo/DeBERTa/deberta_ort_inference.py:18-32]()

Sources: [demo/DeBERTa/README.md:15-20]() [demo/DeBERTa/deberta_pytorch2onnx.py:18-23]() [demo/DeBERTa/deberta_onnx_modify.py:18-32]() [demo/DeBERTa/deberta_tensorrt_inference.py:18-36]() [demo/DeBERTa/deberta_ort_inference.py:18-32]()

### Workflow mapped to code entities

The diagram connects the model-preparation and inference stages to the script names and principal functions/classes that implement them. [demo/DeBERTa/deberta_pytorch2onnx.py:54-107] [demo/DeBERTa/deberta_onnx_modify.py:57-121] [demo/DeBERTa/deberta_tensorrt_inference.py:119-149] [demo/DeBERTa/deberta_ort_inference.py:96-128]()

**Diagram: DeBERTa model path from framework export to inference**

```mermaid
flowchart LR
    A["HuggingFace DebertaV2ForSequenceClassification"] --> B["deberta_pytorch2onnx.py:export"]
    B --> C["ONNX model"]
    C --> D["deberta_onnx_modify.py:remove_uint8_cast"]
    D --> E["TensorRT-compatible ONNX"]
    D --> F["insert_disentangled_attention_all"]
    F --> G["DisentangledAttention_TRT nodes"]
    E --> H["deberta_tensorrt_inference.py:TRTModel"]
    G --> H
    E --> I["deberta_ort_inference.py:test_engine"]
    G --> I
```

Sources: [demo/DeBERTa/deberta_pytorch2onnx.py:54-107]() [demo/DeBERTa/deberta_onnx_modify.py:57-121]() [demo/DeBERTa/deberta_tensorrt_inference.py:119-149]() [demo/DeBERTa/deberta_ort_inference.py:96-128]()

### PyTorch-to-ONNX export

`deberta_pytorch2onnx.py` accepts an output filename and either a Hugging Face model variant or a sequence length; its argument validation disallows using `--variant` and `--seq-len` together, and it requires CUDA to be available. [demo/DeBERTa/deberta_pytorch2onnx.py:18-41]()

When no pretrained variant is given, `export()` constructs a `DebertaV2Config` with defaults including hidden size 384, 12 layers, 6 attention heads, intermediate size four times the hidden size, relative attention, and a maximum relative distance of 256. It creates a sequence-classification model and calls `randomize_model()`, which initializes linear and embedding weights and resets LayerNorm parameters. [demo/DeBERTa/deberta_pytorch2onnx.py:43-52] [demo/DeBERTa/deberta_pytorch2onnx.py:54-78]()

With `--variant`, the script loads the model and configuration using `from_pretrained`; the sequence length is taken from the configuration’s `max_position_embeddings`. The model is moved to CUDA and set to evaluation mode. [demo/DeBERTa/deberta_pytorch2onnx.py:78-87]()

The exporter creates random `input_ids` and `attention_mask` inputs, names the inputs `input_ids` and `attention_mask`, and names the output `output`. It exports with ONNX opset 13, constant folding, and a dynamic batch axis for each input and output. [demo/DeBERTa/deberta_pytorch2onnx.py:88-107]()

After export, the script runs ten PyTorch FP32 inference trials and prints the average time. It then converts the model to half precision and prints the average FP16 time; the script explicitly performs the ONNX export before this conversion so the exported weights remain FP32. [demo/DeBERTa/deberta_pytorch2onnx.py:109-126]()

Sources: [demo/DeBERTa/deberta_pytorch2onnx.py:18-41]() [demo/DeBERTa/deberta_pytorch2onnx.py:43-52]() [demo/DeBERTa/deberta_pytorch2onnx.py:54-87]() [demo/DeBERTa/deberta_pytorch2onnx.py:88-107]() [demo/DeBERTa/deberta_pytorch2onnx.py:109-126]()

### ONNX modification and plugin insertion

`deberta_onnx_modify.py` exposes `--plugin`, `--correctness-check`, and `--output`. Without an explicit output path, it appends `_plugin` when plugin insertion is requested and `_original` otherwise. [demo/DeBERTa/deberta_onnx_modify.py:41-55]()

The first transformation, `remove_uint8_cast(graph)`, finds `Cast` nodes whose `to` attribute is `TensorProto.UINT8`, reconnects each node’s input producer to its outputs, and clears the removed node’s outputs. This addresses the script’s documented TensorRT incompatibility with the `UINT8` cast operation. [demo/DeBERTa/deberta_onnx_modify.py:18-27] [demo/DeBERTa/deberta_onnx_modify.py:57-74]()

For plugin insertion, `insert_disentangled_attention_all(graph)` locates `GatherElements` nodes and pairs them, treating two gather nodes as the entry points for one attention layer. It derives the plugin inputs, output, scaling factor, and relative-distance span from the surrounding graph, then calls `graph.insert_disentangled_attention(...)`. [demo/DeBERTa/deberta_onnx_modify.py:95-121]()

`insert_disentangled_attention` disconnects the prior graph flow at the target outputs and inserts a node with operator name `DisentangledAttention_TRT`; it records `factor` and `span` as attributes. The implementation documents the fused subgraph as Add, Gather, Gather, Transpose, Add, and Div operations. [demo/DeBERTa/deberta_onnx_modify.py:76-93]()

For correctness checks, the script can add per-layer intermediate tensors as outputs to both an original graph copy and the plugin graph, allowing downstream inference checks to compare intermediate results as well as model outputs. [demo/DeBERTa/deberta_onnx_modify.py:123-145]()

Sources: [demo/DeBERTa/deberta_onnx_modify.py:18-27]() [demo/DeBERTa/deberta_onnx_modify.py:41-55]() [demo/DeBERTa/deberta_onnx_modify.py:57-74]() [demo/DeBERTa/deberta_onnx_modify.py:76-93]() [demo/DeBERTa/deberta_onnx_modify.py:95-121]() [demo/DeBERTa/deberta_onnx_modify.py:123-145]()

### TensorRT engine build and inference

`deberta_tensorrt_inference.py` accepts `--onnx` and one or more precisions for `--build`, `--test`, or `--correctness-check`. The supported precision names are `fp32`, `tf32`, and `fp16`; the script validates the requested values before proceeding. [demo/DeBERTa/deberta_tensorrt_inference.py:83-117]()

The `TRTModel` class loads an engine using a TensorRT logger and runtime, allocates input and output buffers, and creates an execution context. Its nested `HostDeviceMem` helper holds paired host and device memory references. [demo/DeBERTa/deberta_tensorrt_inference.py:119-149]()

Engine filenames are documented as model-, GPU-, and precision-specific; the script also derives a GPU abbreviation from the current device name. Its usage notes caution that engines are specific to both GPU architecture and TensorRT version. [demo/DeBERTa/deberta_tensorrt_inference.py:27-36] [demo/DeBERTa/deberta_tensorrt_inference.py:57-81]()

For correctness checking, the script expects separately prepared original and plugin ONNX models and engines, and accepts a model stem for locating them. The README’s described procedure exports correctness-check ONNX variants, builds both engines, and then invokes the TensorRT inference script in correctness-check mode. [demo/DeBERTa/deberta_tensorrt_inference.py:27-36] [demo/DeBERTa/deberta_tensorrt_inference.py:89-104] [demo/DeBERTa/README.md:7-11]()

Sources: [demo/DeBERTa/deberta_tensorrt_inference.py:27-36]() [demo/DeBERTa/deberta_tensorrt_inference.py:57-81]() [demo/DeBERTa/deberta_tensorrt_inference.py:83-117]() [demo/DeBERTa/deberta_tensorrt_inference.py:119-149]() [demo/DeBERTa/README.md:7-11]()

### ONNX Runtime with TensorRT execution provider

`deberta_ort_inference.py` tests ONNX models through ONNX Runtime. Its supported precision names are `fp32` and `fp16`; the `--test` and `--correctness-check` options accept one or more precision values. [demo/DeBERTa/deberta_ort_inference.py:70-94]()

In `test_engine()`, the script configures `TensorrtExecutionProvider` ahead of `CUDAExecutionProvider`, sets a 2 GiB TensorRT workspace limit, enables FP16 according to the selected precision, and enables the engine cache. It creates an `InferenceSession`, generates random integer inputs, runs inference, and reports average latency over 100 runs. [demo/DeBERTa/deberta_ort_inference.py:96-137]()

`correctness_check_engines()` uses distinct cache paths for the original and plugin models and creates sessions for `<stem>_original.onnx` and `<stem>_plugin.onnx`. The script checks that both cached engines exist before running the comparison workflow. [demo/DeBERTa/deberta_ort_inference.py:139-173]()

Sources: [demo/DeBERTa/deberta_ort_inference.py:70-94]() [demo/DeBERTa/deberta_ort_inference.py:96-137]() [demo/DeBERTa/deberta_ort_inference.py:139-173]()

### Inference paths mapped to code entities

The two execution routes share prepared ONNX inputs but use different runtime entry points: `TRTModel` for direct TensorRT engine execution and `ort.InferenceSession` with execution providers for ORT. [demo/DeBERTa/deberta_tensorrt_inference.py:119-149] [demo/DeBERTa/deberta_ort_inference.py:96-128]()

**Diagram: Runtime choices and their implementation symbols**

```mermaid
flowchart TB
    A["deberta_onnx_modify.py output"] --> B["deberta_tensorrt_inference.py"]
    A --> C["deberta_ort_inference.py"]
    B --> D["TRTModel"]
    D --> E["trt.Runtime"]
    D --> F["engine.create_execution_context"]
    C --> G["ort.InferenceSession"]
    G --> H["TensorrtExecutionProvider"]
    G --> I["CUDAExecutionProvider"]
    E --> J["TensorRT engine inference"]
    H --> J
    I --> J
```

Sources: [demo/DeBERTa/deberta_onnx_modify.py:41-55]() [demo/DeBERTa/deberta_tensorrt_inference.py:137-149]() [demo/DeBERTa/deberta_ort_inference.py:96-128]()

### Dependencies and generated artifacts

The DeBERTa requirements file pins PyTorch 1.11.0 for CUDA 11.3 and Transformers 4.18.0, and lists `onnxruntime-gpu`, `argparse`, and `polygraphy`. [demo/DeBERTa/requirements.txt:18-24]()

The directory’s `.gitignore` excludes generated ONNX models, TensorRT engines, profile files, and Python cache directories. [demo/DeBERTa/.gitignore:1-5]()

Sources: [demo/DeBERTa/requirements.txt:18-24]() [demo/DeBERTa/.gitignore:1-5]()

## EfficientDet demo

The EfficientDet demo is provided as a Jupyter notebook, `EfficientDet-TensorRT8.ipynb`. Its README instructs users to set up and build the TensorRT-OSS Docker container, launch Jupyter Lab with a selected `--jupyter <port>`, and then use the notebook’s walkthrough for building an EfficientDet TensorRT engine from a pretrained TensorFlow checkpoint. [demo/EfficientDet/notebooks/README.md:1-7]()

The notebook describes optimizing a pretrained TensorFlow EfficientDet-D0 checkpoint with TensorRT 8.0.1 and presents object-detection inference as its workload. Its overview reports throughput improvements of up to 2x to 3x over native TensorFlow, depending on batch size and TensorRT conversion precision. [demo/EfficientDet/notebooks/EfficientDet-TensorRT8.ipynb:35-52]()

Sources: [demo/EfficientDet/notebooks/README.md:1-7]() [demo/EfficientDet/notebooks/EfficientDet-TensorRT8.ipynb:35-52]()

### EfficientDet walkthrough mapped to artifacts

The notebook is the walkthrough artifact, while the README describes the container and Jupyter launch prerequisites and identifies the checkpoint-to-engine task. [demo/EfficientDet/notebooks/README.md:1-7] [demo/EfficientDet/notebooks/EfficientDet-TensorRT8.ipynb:35-52]()

**Diagram: EfficientDet notebook entry path**

```mermaid
flowchart LR
    A["TensorRT-OSS build environment"] --> B["Docker container"]
    B --> C["Jupyter Lab: --jupyter port"]
    C --> D["EfficientDet-TensorRT8.ipynb"]
    D --> E["Pretrained TensorFlow EfficientDet-D0 checkpoint"]
    E --> F["TensorRT engine"]
    F --> G["Object detection inference"]
```

Sources: [demo/EfficientDet/notebooks/README.md:1-7]() [demo/EfficientDet/notebooks/EfficientDet-TensorRT8.ipynb:35-52]()

---

# Page: ONNX GraphSurgeon

# ONNX GraphSurgeon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/onnx-graphsurgeon/CHANGELOG.md](tools/onnx-graphsurgeon/CHANGELOG.md)
- [tools/onnx-graphsurgeon/CONTRIBUTING.md](tools/onnx-graphsurgeon/CONTRIBUTING.md)
- [tools/onnx-graphsurgeon/LICENSE](tools/onnx-graphsurgeon/LICENSE)
- [tools/onnx-graphsurgeon/Makefile](tools/onnx-graphsurgeon/Makefile)
- [tools/onnx-graphsurgeon/docs/conf.py](tools/onnx-graphsurgeon/docs/conf.py)
- [tools/onnx-graphsurgeon/docs/ir/toc.rst](tools/onnx-graphsurgeon/docs/ir/toc.rst)
- [tools/onnx-graphsurgeon/examples/08_replacing_a_subgraph/replace.py](tools/onnx-graphsurgeon/examples/08_replacing_a_subgraph/replace.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py)
- [tools/onnx-graphsurgeon/tests/ir/test_graph.py](tools/onnx-graphsurgeon/tests/ir/test_graph.py)
- [tools/onnx-graphsurgeon/tests/onnx_models.py](tools/onnx-graphsurgeon/tests/onnx_models.py)
- [tools/onnx-graphsurgeon/tests/requirements.txt](tools/onnx-graphsurgeon/tests/requirements.txt)
- [tools/onnx-graphsurgeon/tests/test_api.py](tools/onnx-graphsurgeon/tests/test_api.py)
- [tools/onnx-graphsurgeon/tests/test_importers.py](tools/onnx-graphsurgeon/tests/test_importers.py)
- [tools/onnx-graphsurgeon/tests/test_ir.py](tools/onnx-graphsurgeon/tests/test_ir.py)
- [tools/pytorch-quantization/docs/source/_templates/layout.html](tools/pytorch-quantization/docs/source/_templates/layout.html)

</details>



## Purpose and scope

ONNX GraphSurgeon is a Python tool in `tools/onnx-graphsurgeon` for representing and modifying ONNX graphs. Its public package exposes graph IR types and the `import_onnx` and `export_onnx` entry points, providing a path between an ONNX model and an editable GraphSurgeon representation. This parent page summarizes the package, versioning, documentation, and examples; see [Graph Manipulation](#6.1), [Import and Export](#6.2), and [GraphSurgeon Examples and Tests](#6.3) for details. [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-52]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-52]()

## Package overview

The package’s public module, `onnx_graphsurgeon`, re-exports `Graph`, `Node`, `Tensor`, `Variable`, `Constant`, `Function`, `import_onnx`, and `export_onnx`. The implementation is organized around the IR under `onnx_graphsurgeon/ir/`, with ONNX conversion code in `importers/` and `exporters/`; tests are organized under `tests/`. [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:24-27]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:25-35]() [tools/onnx-graphsurgeon/tests/ir/test_graph.py:23-33]()

**Diagram: User task mapped to GraphSurgeon entities**

```mermaid
flowchart LR
    Model["ONNX model"] -->|"import_onnx"| Graph["Graph"]
    Graph -->|"nodes"| Node["Node"]
    Graph -->|"inputs and outputs"| Tensor["Tensor"]
    Tensor --> Variable["Variable"]
    Tensor --> Constant["Constant"]
    Graph --> Function["Function"]
    Graph -->|"export_onnx"| ModelOut["ONNX model"]
```

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-7]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:24-27]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:27-73]()

**Diagram: Package paths mapped to workflow responsibilities**

```mermaid
flowchart TD
    User["Model editing workflow"] --> Public["onnx_graphsurgeon/__init__.py"]
    Public --> Import["import_onnx"]
    Import --> Importer["importers/onnx_importer.py"]
    Importer --> IR["ir/Graph, Node, Tensor"]
    IR --> Export["export_onnx"]
    Export --> Exporter["exporters/onnx_exporter.py"]
    Exporter --> Model["ONNX model"]
    Tests["tests/ir and tests"] --> IR
```

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:25-35]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:24-27]() [tools/onnx-graphsurgeon/tests/ir/test_graph.py:23-33]()

## Installation and versioning

The available package source is in `tools/onnx-graphsurgeon`. The public module declares `__version__ = "0.6.2"`; the changelog identifies v0.6.2 and records support for `FLOAT4E2M1` tensors and an ONNX dependency update to version 1.20 or newer. Consult the package’s installation and contribution documentation for environment and installation instructions. [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:10]() [tools/onnx-graphsurgeon/CHANGELOG.md:13-17]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:10]() [tools/onnx-graphsurgeon/CHANGELOG.md:13-17]()

## Documentation and examples

The repository includes GraphSurgeon documentation under `tools/onnx-graphsurgeon/docs/` and examples under `tools/onnx-graphsurgeon/examples/`. The test suite provides additional examples of IR construction and graph registration, including operations created through `Graph.layer` and `Graph.register`. The numbered examples and test workflow are covered in [GraphSurgeon Examples and Tests](#6.3). [tools/onnx-graphsurgeon/tests/ir/test_graph.py:38-79]() [tools/onnx-graphsurgeon/CHANGELOG.md:6-17]()

Sources: [tools/onnx-graphsurgeon/tests/ir/test_graph.py:38-79]() [tools/onnx-graphsurgeon/CHANGELOG.md:6-17]()

## Child pages

- [Graph Manipulation](#6.1) — IR objects and graph editing operations.
- [Import and Export](#6.2) — ONNX conversion, type handling, and round trips.
- [GraphSurgeon Examples and Tests](#6.3) — Numbered examples and the test workflow.

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()

---

# Page: Graph Manipulation

# Graph Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/onnx-graphsurgeon/CHANGELOG.md](tools/onnx-graphsurgeon/CHANGELOG.md)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/logger/logger.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/logger/logger.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/util/exception.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/util/exception.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py)
- [tools/onnx-graphsurgeon/tests/ir/test_graph.py](tools/onnx-graphsurgeon/tests/ir/test_graph.py)
- [tools/onnx-graphsurgeon/tests/test_api.py](tools/onnx-graphsurgeon/tests/test_api.py)
- [tools/onnx-graphsurgeon/tests/test_importers.py](tools/onnx-graphsurgeon/tests/test_importers.py)
- [tools/onnx-graphsurgeon/tests/test_ir.py](tools/onnx-graphsurgeon/tests/test_ir.py)

</details>



## Purpose and scope

This page describes ONNX GraphSurgeon’s graph IR and the main operations used to inspect and modify it. It covers `Graph`, `Node`, tensor types, `Function`, synchronized connectivity lists, and graph construction and transformation methods. ONNX protobuf import and export are outside this page’s scope; see [Import and Export](#6.2). [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()

## Graph IR Architecture

`Graph` is the container for ordered nodes, graph inputs and outputs, and function definitions. A `Node` describes an operation and links its input and output tensors; each tensor also tracks the nodes connected to it. `Variable` represents a value not known until inference time, while `Constant` represents a tensor with stored values. The package’s public initializer re-exports these IR classes, including `Function`. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-52]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:95-142]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:43-73]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:25-34]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:171-193]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()

**Diagram: Graph IR terms mapped to code entities**

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-52]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:95-142]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:43-73]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:25-34]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:171-193]()

```mermaid
graph TD
    Graph["Graph"] --> Nodes["Graph.nodes"]
    Graph --> Inputs["Graph.inputs"]
    Graph --> Outputs["Graph.outputs"]
    Graph --> Functions["Graph.functions"]
    Nodes --> Node["Node.op"]
    Node --> NodeInputs["Node.inputs"]
    Node --> NodeOutputs["Node.outputs"]
    NodeInputs --> Tensor["Tensor"]
    NodeOutputs --> Tensor
    Tensor --> Variable["Variable"]
    Tensor --> Constant["Constant"]
```

The core fields established by `Graph.__init__` are `nodes`, `inputs`, and `outputs`; graph metadata includes `name`, `doc_string`, `opset`, producer information, `import_domains`, and `ir_version`. Its default opset is `Graph.DEFAULT_OPSET` (11). Function definitions are stored internally as `_functions`, with comments directing callers to use the `functions` property. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-52]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:95-142]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-52]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:95-142]()

### Tensor and node connectivity

`Node` stores an operation name (`op`), optional node name, ordered attributes, input and output tensors, and an optional domain. `Node.i()` and `Node.o()` provide indexed navigation through tensor connections. `Tensor.i()` and `Tensor.o()` provide corresponding navigation from a tensor to neighboring tensors through connected nodes. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:43-73]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:75-112]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:115-152]()

**Diagram: Connectivity from operation input to operation output**

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:43-73]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:75-112]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:115-152]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py:133-169]()

```mermaid
graph LR
    Producer["ProducerNode.outputs"] --> Tensor["Tensor"]
    Tensor --> Consumer["ConsumerNode.inputs"]
    Consumer --> Operation["Node.op"]
    Operation --> Result["Node.outputs"]
```

`Node.inputs` and `Node.outputs` are `SynchronizedList` instances configured to update the reciprocal connection list on each tensor. The implementation uses the corresponding field name on elements: a node’s input list synchronizes with tensor `outputs`, and a node’s output list synchronizes with tensor `inputs`. This keeps graph connectivity consistent when elements are appended, removed, replaced, or cleared through these lists. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:64-73]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py:133-187]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:64-73]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py:133-187]()

### Variables, constants, and tensor identity

`Tensor` is abstract. Its `DYNAMIC` sentinel is `-1`; `is_empty()` instead checks whether a tensor’s **name** is empty, which is used to represent omitted optional inputs or outputs. Tensor equality compares names, and the implementation’s documentation states that a graph must not contain tensors with duplicate names. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:25-34]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:52-62]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:162-168]()

A `Variable` has a name and may carry dtype, shape, and tensor type metadata; its value is not known until inference time. A `Constant` carries values. A tensor can be converted in place with `to_constant()` or `to_variable()`: the methods change the object’s class and update its value or variable metadata, so existing node connections still refer to that same object. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:64-113]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:171-193]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:25-34]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:52-62]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:64-113]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:162-193]()

### Lazy and sparse values

The importer uses `LazyValues` and `SparseValues` alongside `Constant`, `Tensor`, and `Variable`. These names identify value representations used in ONNX import; the available source excerpts do not show their implementations or their materialization behavior. [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:25-35]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:25-35]()

## Core Manipulation Operations

### Graph cleanup

`cleanup()` is a graph-pruning operation described by the existing API documentation as removing unused graph content through backward reachability from outputs. Its documented options include handling unused node outputs, nested subgraphs, unused graph inputs, and functions. Use cleanup after rewiring or removing graph outputs/nodes when the remaining graph should contain only content needed by its outputs. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:380-477]()

| Option | Purpose |
|---|---|
| `remove_unused_node_outputs` | Remove unused node output tensors. |
| `recurse_subgraphs` | Apply cleanup within nested subgraphs. |
| `remove_unused_graph_inputs` | Remove graph inputs that are unused. |
| `recurse_functions` | Apply cleanup to function definitions. |

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:380-477]()

**Diagram: Cleanup concept**

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:380-477]()

```mermaid
flowchart TD
    Start["Graph.cleanup()"] --> Outputs["Graph.outputs"]
    Outputs --> Reachable["Retain required producers and tensors"]
    Reachable --> Prune["Remove unused graph content"]
    Prune --> Recurse["Optionally process subgraphs and functions"]
```

### Topological sorting

`toposort()` orders graph nodes according to dependencies, so producers precede consumers. The existing API documentation identifies modes for sorting nodes, functions, or both (`"nodes"`, `"functions"`, and `"full"`). The changelog records that function recursion and the mode argument were introduced for function-aware graphs. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:479-639]()[tools/onnx-graphsurgeon/CHANGELOG.md:110-120]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:479-639]()[tools/onnx-graphsurgeon/CHANGELOG.md:110-120]()

**Diagram: Topological ordering and function mode**

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:479-639]()[tools/onnx-graphsurgeon/CHANGELOG.md:110-120]()

```mermaid
flowchart LR
    Producer["Producer Node"] --> Consumer["Consumer Node"]
    Consumer --> Later["Downstream Node"]
    Sort["Graph.toposort(mode)"] --> Nodes["Node ordering"]
    Sort --> Functions["Function ordering"]
    Nodes --> Producer
    Functions --> Consumer
```

### Constant folding

`fold_constants()` evaluates foldable graph portions whose inputs are constant and replaces their computed results with constants. The existing API documentation describes a multi-pass process including lowering `Constant` nodes, shape-tensor cast elision, identifying constant subgraphs, folding eligible `Shape` operations, and execution through ONNX Runtime. Options described there include shape folding, partitioning, `error_ok`, size thresholding, recursion, and excluding selected nodes. The changelog also records fixes for omitted optional inputs and quantization nodes that should remain runtime operations. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:692-970]()[tools/onnx-graphsurgeon/CHANGELOG.md:146-156]()[tools/onnx-graphsurgeon/CHANGELOG.md:179-189]()

**Diagram: Constant-folding data flow**

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:692-970]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:64-89]()

```mermaid
flowchart LR
    Inputs["Constant inputs"] --> Candidate["Foldable node or subgraph"]
    Candidate --> Evaluate["Evaluate eligible computation"]
    Evaluate --> Result["Constant result"]
    Result --> Rewrite["Replace graph values"]
```

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:692-970]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:64-89]()

## Node and Tensor Management

### Graph layer API

`layer()` is the graph construction helper for adding an operation with inputs, outputs, and attributes. The existing API documentation describes accepting names and arrays as convenient tensor specifications, constructing the corresponding tensor objects, creating a node, and appending it to the graph. The test registrations demonstrate the typical use: invoke `self.layer(...)` with an operator name and input/output tensors, then use the returned output tensor. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:971-1055]()[tools/onnx-graphsurgeon/tests/ir/test_graph.py:38-47]()

**Diagram: `Graph.layer()` maps graph-building language to IR entities**

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:971-1055]()[tools/onnx-graphsurgeon/tests/ir/test_graph.py:38-47]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:43-73]()

```mermaid
flowchart LR
    Call["Graph.layer(op, inputs, outputs, attrs)"] --> Node["Node(op, inputs, outputs)"]
    Call --> InputTensors["Tensor inputs"]
    Call --> OutputTensors["Tensor outputs"]
    Node --> GraphNodes["Graph.nodes"]
    OutputTensors --> Return["Returned output tensors"]
```

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:971-1055]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/tests/ir/test_graph.py:38-47]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:43-73]()

### Tensor map generation

`tensors()` creates an ordered mapping of graph tensors by walking nodes and their inputs and outputs. Its duplicate-checking option is used to detect conflicting tensor names. Tensor identity is name-based, so unique names are important when building or merging graph structures. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:640-691]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:162-168]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:640-691]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py:162-168]()

## Function Registration System

`Graph.register()` adds a Python function to the graph’s method lookup system. With no `opsets` argument, the function is stored in `GLOBAL_FUNC_MAP`; with an opset sequence, it is registered in `OPSET_FUNC_MAP` for each listed opset. `Graph.__getattr__` resolves opset-specific registrations ahead of global registrations and also considers local `Function` definitions. A registration that shadows an existing `Graph` attribute or method produces a warning. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:50-52]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:54-93]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:146-170]()

**Diagram: `Graph.register()` resolution mapped to code entities**

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:50-52]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:54-93]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:146-170]()

```mermaid
flowchart TD
    Decorator["Graph.register(opsets)"] --> Scope{"opsets is None?"}
    Scope -->|Yes| Global["Graph.GLOBAL_FUNC_MAP"]
    Scope -->|No| Specific["Graph.OPSET_FUNC_MAP[opset]"]
    Lookup["graph.method_name"] --> GetAttr["Graph.__getattr__(name)"]
    GetAttr --> SpecificFirst["Current opset registration"]
    SpecificFirst --> GlobalNext["Global registration"]
    GlobalNext --> Local["Graph.functions Function.name"]
```

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:50-52]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:54-93]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:146-170]()

A registered function can build a node by calling `self.layer()`. The test suite demonstrates registered helpers such as `shape`, `cast`, `add`, and `relu`; each turns a graph-level convenience call into a node and returns an output tensor. [tools/onnx-graphsurgeon/tests/ir/test_graph.py:38-79]()

Sources: [tools/onnx-graphsurgeon/tests/ir/test_graph.py:38-79]()

## Subgraph Operations

### Subgraph traversal

`Node.subgraphs()` iterates over `Graph` objects found among a node’s attribute values. With `recursive=True`, traversal continues into nodes in discovered subgraphs. A visited set prevents repeated traversal of the same graph object and guards against infinite recursion in cyclic structures. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:114-139]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:114-139]()

### Function management

`Graph` accepts function definitions at construction and stores them in `_functions`; its source comments note that ONNX shares the function list among graphs and functions in a model, and direct callers to access or modify it through `graph.functions`. The package exports `Function` as a public IR type. The supplied source excerpts do not include the `Function` class implementation, so its internal representation is not detailed here. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:95-142]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()

**Diagram: Graph and function references in the IR**

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:95-142]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:146-170]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()

```mermaid
graph TD
    Graph["Graph"] --> FunctionList["Graph._functions"]
    FunctionList --> Function["Function"]
    Graph --> Lookup["Graph.__getattr__(name)"]
    Lookup --> FunctionName["Function.name"]
```

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:95-142]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:146-170]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()

## Graph Validation and Utilities

### Node ID management

`NodeIDAdder` assigns temporary sequential IDs to the nodes currently in `graph.nodes` when entering its context and deletes those IDs when leaving. The graph source describes this as a way to distinguish list positions, including cases where the same object appears more than once. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:30-43]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:30-43]()

### Graph equality

The existing API documentation describes graph equality in terms of graph metadata, input/output and node sequences, and functions. The supplied `Graph` source excerpt does not include the equality implementation, so the comparison details are not expanded beyond that documented scope. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:220-236]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:220-236]()

---

# Page: Import and Export

# Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/onnx-graphsurgeon/CHANGELOG.md](tools/onnx-graphsurgeon/CHANGELOG.md)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py)
- [tools/onnx-graphsurgeon/setup.py](tools/onnx-graphsurgeon/setup.py)
- [tools/onnx-graphsurgeon/tests/ir/test_graph.py](tools/onnx-graphsurgeon/tests/ir/test_graph.py)
- [tools/onnx-graphsurgeon/tests/test_api.py](tools/onnx-graphsurgeon/tests/test_api.py)
- [tools/onnx-graphsurgeon/tests/test_exporters.py](tools/onnx-graphsurgeon/tests/test_exporters.py)
- [tools/onnx-graphsurgeon/tests/test_importers.py](tools/onnx-graphsurgeon/tests/test_importers.py)
- [tools/onnx-graphsurgeon/tests/test_ir.py](tools/onnx-graphsurgeon/tests/test_ir.py)

</details>



This document describes conversion between ONNX protobuf models and ONNX GraphSurgeon’s intermediate representation (IR). It covers the public `import_onnx` and `export_onnx` APIs, tensor and dtype conversion, opset/domain metadata, local functions, and round-trip considerations. For graph editing operations, see [Graph Manipulation](#6.1).

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()

## Overview

`onnx_graphsurgeon` exposes `import_onnx` and `export_onnx` at package level. The importer converts ONNX protobuf objects into `Graph`, `Node`, and tensor IR objects; the exporter converts that IR back to ONNX protobuf objects. Import and export are conversions, not a guarantee that every model will be byte-for-byte identical after a round trip. In particular, export constructs protobuf objects from current IR state and may update opset imports. [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:97-121]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:97-121]()

## Conversion Architecture

**Diagram: Public APIs and conversion classes**

```mermaid
flowchart LR
    ModelProto["onnx.ModelProto"] --> import_onnx["import_onnx"]
    import_onnx --> OnnxImporter["OnnxImporter"]
    OnnxImporter --> Graph["Graph"]
    Graph --> OnnxExporter["OnnxExporter"]
    OnnxExporter --> export_onnx["export_onnx"]
    export_onnx --> ModelProtoOut["onnx.ModelProto"]
```

The package-level API exports both conversion functions. The import and export implementations are organized around `OnnxImporter` and `OnnxExporter`; the latter also contains dtype and opset-domain helpers. [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:202-530]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:41-121]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:202-530](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:41-121]()

## Import Process

The importer maps ONNX graph structure and metadata into GraphSurgeon IR. Its tensor helpers extract shapes and dtypes from ONNX `TensorProto`, `SparseTensorProto`, and `ValueInfoProto` objects. For dimensions, symbolic `dim_param` values are retained as strings, numeric `dim_value` values as integers, and unspecified dimensions as `None`. [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:64-82]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:64-82]()

### Import Flow

**Diagram: ONNX importer entities and graph construction**

```mermaid
flowchart TD
    ModelProto["onnx.ModelProto"] --> OnnxImporter["OnnxImporter"]
    OnnxImporter --> import_graph["import_graph"]
    import_graph --> import_tensor["import_tensor"]
    import_graph --> import_node["import_node"]
    import_graph --> import_attributes["import_attributes"]
    import_graph --> Graph["Graph"]
    import_tensor --> Constant["Constant"]
    import_tensor --> Variable["Variable"]
    import_node --> Node["Node"]
    import_attributes --> GraphAttribute["Graph attribute or subgraph"]
```

`import_graph` and the associated importer methods form the bridge from ONNX model components to IR objects. The package-level `import_onnx` function is the public entry point. [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:202-530]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:202-530]()

### Tensor Import

The importer distinguishes constant data from tensor metadata. ONNX tensor data types are converted to NumPy dtypes where supported; for types that cannot be represented by NumPy, the original ONNX dtype enum is preserved. `get_itemsize` includes explicit handling for `BFLOAT16`, 8-bit floating-point formats, and `FLOAT4E2M1`. [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:91-134]()

| ONNX representation | GraphSurgeon representation | Notes |
|---|---|---|
| `TensorProto` | `Constant` | Represents tensor data. |
| `SparseTensorProto` | `Constant` with sparse values | The importer obtains its dtype from the sparse tensor’s values. |
| `ValueInfoProto` | `Variable` | Represents tensor type and shape metadata. |

The importer’s `get_onnx_tensor_dtype` handles tensor, sequence, map, optional, sparse-tensor, and opaque type fields in `ValueInfoProto`. If conversion to a NumPy dtype is not available, it warns and returns the original ONNX type. [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:113-167]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:64-82](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:91-167]()

## Export Process

The exporter serializes GraphSurgeon IR objects to ONNX protobuf objects. It provides helpers for tensors, value information, nodes, graphs, functions, and attributes. The public `export_onnx` function is exposed at package level. [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:152-173]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:152-173]()

### Export Flow

**Diagram: Graph IR to ONNX protobuf entities**

```mermaid
flowchart TD
    Graph["Graph"] --> OnnxExporter["OnnxExporter"]
    OnnxExporter --> export_graph["export_graph"]
    export_graph --> export_node["export_node"]
    export_graph --> export_value_info_proto["export_value_info_proto"]
    export_graph --> export_tensor_proto["export_tensor_proto"]
    export_graph --> update_import_domains["update_import_domains"]
    export_graph --> export_function["export_function"]
    export_node --> NodeProto["onnx.NodeProto"]
    export_value_info_proto --> ValueInfoProto["onnx.ValueInfoProto"]
    export_tensor_proto --> TensorProto["onnx.TensorProto"]
    export_function --> FunctionProto["onnx.FunctionProto"]
    update_import_domains --> ModelProto["onnx.ModelProto opset imports"]
```

The exporter includes duplicate-node-name checking and domain-import updating helpers. Its tensor conversion code handles constants and their export dtypes; graph and function export are implemented by `OnnxExporter`. [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:76-121]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:152-173]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:174-407]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:76-121](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:152-173](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:174-407]()

### Tensor Export

`export_tensor_proto` converts constants to `TensorProto`; sparse constants are handled through sparse tensor export, while variables are represented by value information. The exporter tests verify that lazy constant values are not loaded just to export them, and that array-backed constants produce tensor data with the expected name, shape, dtype, and values. [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:152-191]()[tools/onnx-graphsurgeon/tests/test_exporters.py:65-95]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:152-191](), [tools/onnx-graphsurgeon/tests/test_exporters.py:65-95]()

## Core Classes

### OnnxImporter

`OnnxImporter` is the ONNX-to-IR conversion implementation. Its methods import tensors, nodes, graphs, functions, and attributes; the importer’s dtype and shape helpers extract tensor metadata and preserve ONNX dtypes that NumPy cannot represent. [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:64-167]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:202-530]()

| Method | Role |
|---|---|
| `import_tensor` | Converts ONNX tensor representations into GraphSurgeon tensor objects. |
| `import_node` | Converts an ONNX node into a GraphSurgeon `Node`. |
| `import_graph` | Converts an ONNX graph into a GraphSurgeon `Graph`. |
| `import_function` | Converts an ONNX function into a GraphSurgeon `Function`. |
| `import_attributes` | Converts ONNX attributes, including graph-valued attributes. |

The importer also defines mappings for ONNX attribute types and Python protobuf properties, and provides UTF-8 decoding for ONNX string attributes. Invalid UTF-8 strings are reported through the GraphSurgeon logger. [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:39-62]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:39-62](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:64-167](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:202-530]()

### OnnxExporter

`OnnxExporter` converts GraphSurgeon IR objects to ONNX protobuf objects. `dtype_to_onnx` accepts an ONNX dtype enum directly, maps supported `ml_dtypes` dtypes, or delegates native NumPy dtype conversion to ONNX. If the installed ONNX package lacks the enum for a requested `ml_dtypes` type, it raises a `RuntimeError` instructing the user to upgrade ONNX. [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:41-74]()

| Method or helper | Role |
|---|---|
| `export_tensor_proto` | Converts a GraphSurgeon constant to an ONNX tensor. |
| `export_value_info_proto` | Converts a GraphSurgeon tensor’s metadata to ONNX value information. |
| `export_node` | Converts a GraphSurgeon node to an ONNX node. |
| `export_graph` | Converts a GraphSurgeon graph to an ONNX graph. |
| `export_function` | Converts a GraphSurgeon function to an ONNX function. |
| `export_attributes` | Converts GraphSurgeon attributes to ONNX attributes. |
| `update_import_domains` | Ensures opset imports include graph-used domains. |

The exporter checks for duplicate nonempty node names and logs duplicates at the configured severity. [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:76-95]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:41-95](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:152-407]()

## Data Type Handling

The import and export paths accommodate ONNX types that NumPy does not natively represent. On import, `get_numpy_type` returns `None` for the explicitly listed unsupported types, and `get_onnx_tensor_dtype` preserves the ONNX enum in the IR. On export, `dtype_to_onnx` maps `ml_dtypes` values and NumPy-native dtypes back to ONNX enums. [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:113-167]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:41-74]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:113-167](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:41-74]()

### Type Conversion During Import

**Diagram: ONNX dtype to GraphSurgeon dtype**

```mermaid
flowchart LR
    OnnxDataType["onnx.TensorProto.DataType"] --> get_numpy_type["get_numpy_type"]
    get_numpy_type --> Supported["NumPy-supported dtype"]
    get_numpy_type --> Unsupported["Preserve ONNX enum"]
    Supported --> TensorDtype["GraphSurgeon tensor dtype"]
    Unsupported --> TensorDtype
    Unsupported --> LowBit["BFLOAT16, FLOAT8 variants, FLOAT4E2M1"]
```

The importer explicitly excludes `BFLOAT16`, the listed float8 formats, and `FLOAT4E2M1` from NumPy dtype conversion. `get_itemsize` reports 2 bytes for `BFLOAT16`, 1 byte for the listed float8 formats, and 0.5 bytes for `FLOAT4E2M1`. [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:91-134]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:91-134]()

### Type Conversion During Export

**Diagram: GraphSurgeon dtype to ONNX enum**

```mermaid
flowchart LR
    TensorDtype["GraphSurgeon tensor dtype"] --> dtype_to_onnx["dtype_to_onnx"]
    dtype_to_onnx --> OnnxEnum["Already an ONNX enum"]
    dtype_to_onnx --> MlDtypes["ml_dtypes mapping"]
    dtype_to_onnx --> NumpyDtype["NumPy dtype mapping"]
    MlDtypes --> OnnxSupport["ONNX enum available"]
    MlDtypes --> UpgradeError["Missing enum raises RuntimeError"]
    OnnxEnum --> TensorProtoType["ONNX TensorProto dtype"]
    OnnxSupport --> TensorProtoType
    NumpyDtype --> TensorProtoType
```

The `ml_dtypes` mapping includes `BFLOAT16`, float8 formats, `UINT4`, `INT4`, and `FLOAT4E2M1`. Constant export uses the tensor dtype and `export_dtype`; when they differ, the shown conversion path requires a float32 source and a supported converter for the target dtype. [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:41-74]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:152-173]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:41-74](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:152-173]()

## Opset and Domain Handling

`Graph` stores an ONNX `opset`, `import_domains`, and optional `ir_version`; its default opset is 11. On export, `update_import_domains` initializes the standard ONNX domain import from `graph.opset` when imports are absent, then scans graph nodes and recursive subgraphs for used domains. Any missing custom domain is added with default version 1. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-52]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:95-141]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:97-121]()

Node domains are part of the GraphSurgeon `Node` representation. This allows domain information to be carried with nodes and considered when constructing opset imports. [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:43-73]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:97-121]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-52](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:95-141](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:43-73](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:97-121]()

## Functions

`Graph` holds a `functions` collection, and the package exports the GraphSurgeon `Function` class alongside `Graph`. The exporter has a dedicated `export_function` path. ONNX functions do not have a graph initializer field; GraphSurgeon’s exporter handles constants in functions by generating `Constant` nodes, as covered by the exporter implementation and its tests. [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:95-141]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:174-407]()[tools/onnx-graphsurgeon/tests/test_exporters.py:41-48]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:95-141](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:174-407](), [tools/onnx-graphsurgeon/tests/test_exporters.py:41-48]()

## Lazy Values and Memory Efficiency

`LazyValues` lets a constant retain its source ONNX tensor rather than immediately materializing the values as a NumPy array. Exporter tests verify that exporting a constant backed by `LazyValues` does not load those values. For array-backed constants, tests check that exported raw data, name, shape, and data type match the source. [tools/onnx-graphsurgeon/tests/test_exporters.py:65-95]()

Sources: [tools/onnx-graphsurgeon/tests/test_exporters.py:65-95]()

## Round-Trip Behavior

A round trip consists of importing a model to a `Graph`, modifying or retaining that IR, then exporting it to a new ONNX model. The exporter derives ONNX output from the IR and applies domain-import updates; therefore, callers should validate the resulting model rather than assume protobuf identity. In particular, verify tensor data and dtype, graph inputs and outputs, function and subgraph content, and opset imports when these are important to the workflow. [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()[tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:97-121]()[tools/onnx-graphsurgeon/tests/test_exporters.py:65-95]()

The test suite exercises exporter behavior for lazy values, native and `ml_dtypes` constants, dtype conversion, and unsupported ONNX enum handling. The changelog also records fixes for graph import edge cases, including unsupported tensor data types and invalid UTF-8 string attributes. [tools/onnx-graphsurgeon/tests/test_exporters.py:65-180]()[tools/onnx-graphsurgeon/CHANGELOG.md:6-16]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10](), [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/onnx_exporter.py:97-121](), [tools/onnx-graphsurgeon/tests/test_exporters.py:65-180](), [tools/onnx-graphsurgeon/CHANGELOG.md:6-16]()

---

# Page: GraphSurgeon Examples and Tests

# GraphSurgeon Examples and Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/onnx-graphsurgeon/examples/04_modifying_a_model/modify.py](tools/onnx-graphsurgeon/examples/04_modifying_a_model/modify.py)
- [tools/onnx-graphsurgeon/examples/07_creating_a_model_with_the_layer_api/README.md](tools/onnx-graphsurgeon/examples/07_creating_a_model_with_the_layer_api/README.md)
- [tools/onnx-graphsurgeon/examples/07_creating_a_model_with_the_layer_api/generate.py](tools/onnx-graphsurgeon/examples/07_creating_a_model_with_the_layer_api/generate.py)
- [tools/onnx-graphsurgeon/examples/08_replacing_a_subgraph/generate.py](tools/onnx-graphsurgeon/examples/08_replacing_a_subgraph/generate.py)
- [tools/onnx-graphsurgeon/examples/09_shape_operations_with_the_layer_api/generate.py](tools/onnx-graphsurgeon/examples/09_shape_operations_with_the_layer_api/generate.py)
- [tools/onnx-graphsurgeon/examples/10_dynamic_batch_size/README.md](tools/onnx-graphsurgeon/examples/10_dynamic_batch_size/README.md)
- [tools/onnx-graphsurgeon/examples/10_dynamic_batch_size/generate.py](tools/onnx-graphsurgeon/examples/10_dynamic_batch_size/generate.py)
- [tools/onnx-graphsurgeon/examples/10_dynamic_batch_size/modify.py](tools/onnx-graphsurgeon/examples/10_dynamic_batch_size/modify.py)
- [tools/onnx-graphsurgeon/examples/resources/10_dynamic.onnx.png](tools/onnx-graphsurgeon/examples/resources/10_dynamic.onnx.png)
- [tools/onnx-graphsurgeon/examples/resources/10_model.onnx.png](tools/onnx-graphsurgeon/examples/resources/10_model.onnx.png)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/base_exporter.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/exporters/base_exporter.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/base_importer.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/base_importer.py)
- [tools/onnx-graphsurgeon/tests/test_examples.py](tools/onnx-graphsurgeon/tests/test_examples.py)

</details>



## Purpose and scope

This page describes how the ONNX GraphSurgeon examples demonstrate graph creation and transformation, and how `test_examples.py` runs and checks those examples. It covers the layer API, model modification, subgraph replacement as represented in the test matrix, and dynamic batch size. The provided files do not include Makefile contents, so this page does not specify Make targets or their prerequisites. [tools/onnx-graphsurgeon/tests/test_examples.py:29-59]()

Sources: [tools/onnx-graphsurgeon/tests/test_examples.py:29-59]()

## Example suite at a glance

The example suite defines named example directories and their expected ONNX artifacts in `EXAMPLES`. The test matrix includes model creation, initializer-based creation, subgraph isolation, model modification, constant folding, node removal, the layer API, subgraph replacement, shape operations, dynamic batch size, local functions, and unsupported NumPy data types. Each `Artifact` records a filename and whether the test should run inference on it. [tools/onnx-graphsurgeon/tests/test_examples.py:33-59]()

The test reads each example’s `README.md`, extracts commands from fenced `bash` blocks, skips lines containing `pip`, and runs the remaining commands with the example directory as the working directory. The artifacts listed for that example are then checked for existence; those marked for inference are loaded, checked, imported, and run through ONNX Runtime. [tools/onnx-graphsurgeon/tests/test_examples.py:62-78]()[tools/onnx-graphsurgeon/tests/test_examples.py:106-125]()

**Diagram: README commands and artifacts mapped to test entities**

Sources: [tools/onnx-graphsurgeon/tests/test_examples.py:29-59]()[tools/onnx-graphsurgeon/tests/test_examples.py:62-78]()[tools/onnx-graphsurgeon/tests/test_examples.py:106-125]()

```mermaid
flowchart LR
    EXAMPLES["EXAMPLES"] --> PARAM["test_examples(example_dir, artifacts)"]
    PARAM --> ROOT["EXAMPLES_ROOT / example_dir"]
    ROOT --> README["README.md"]
    README --> LOAD["load_commands_from_readme(readme)"]
    LOAD --> COMMANDS["bash commands"]
    COMMANDS --> RUN["sp.run(..., cwd=example_dir)"]
    PARAM --> ARTIFACT["Artifact(name, infer)"]
    ARTIFACT --> EXISTS["os.path.exists(artifact_path)"]
    EXISTS --> INFER{"artifact.infer"}
    INFER -->| "true" | CHECK["infer_model(artifact_path)"]
    INFER -->| "false" | CLEANUP["os.remove(artifact_path)"]
    CHECK --> CLEANUP
```

### Running and validating an example

The test parameterizes `test_examples` with each `(example_dir, artifacts)` entry. It runs commands extracted from that example’s README and asserts that each subprocess exits successfully. The subprocess environment sets `PYTHONPATH` to `ROOT_DIR`, the GraphSurgeon package root computed from the test file’s location. [tools/onnx-graphsurgeon/tests/test_examples.py:29-30]()[tools/onnx-graphsurgeon/tests/test_examples.py:106-118]()

For each expected artifact, the test asserts that the file exists. If its `infer` flag is true, `infer_model` loads the ONNX model, validates it with `onnx.checker.check_model`, imports it into GraphSurgeon to obtain input and output names, and executes it using ONNX Runtime’s `CPUExecutionProvider`. Dynamic input dimensions are assigned a size of `1` when building the random input feed. The test removes each artifact after checking it. [tools/onnx-graphsurgeon/tests/test_examples.py:81-103]()[tools/onnx-graphsurgeon/tests/test_examples.py:120-125]()

Sources: [tools/onnx-graphsurgeon/tests/test_examples.py:29-30]()[tools/onnx-graphsurgeon/tests/test_examples.py:81-103]()[tools/onnx-graphsurgeon/tests/test_examples.py:106-125]()

## Creating and modifying models

The test matrix identifies two initial model-creation examples: `01_creating_a_model` and `02_creating_a_model_with_initializer`. Their expected artifacts are `test_globallppool.onnx` and `test_conv.onnx`, respectively. The provided files establish their place in the suite, but do not include their generator scripts, so their graph construction details are not described here. [tools/onnx-graphsurgeon/tests/test_examples.py:39-44]()

The provided model-modification example, `04_modifying_a_model`, expects both `model.onnx` and `modified.onnx`. Its `modify.py` imports the source model with `gs.import_onnx`, finds the first `Add` node, removes the input named `b`, changes the operator to `LeakyRelu`, and sets `alpha` to `0.02`. It then appends an `Identity` node connected to the modified node’s outputs and makes the identity output the graph output. [tools/onnx-graphsurgeon/tests/test_examples.py:43-44]()[tools/onnx-graphsurgeon/examples/04_modifying_a_model/modify.py:23-39]()

Because the new identity node is appended to the node list, the script calls `graph.cleanup(remove_unused_graph_inputs=True).toposort()` to remove unused graph content and produce a topologically sorted graph. It exports the graph to ONNX, runs ONNX shape inference, and saves `modified.onnx`. [tools/onnx-graphsurgeon/examples/04_modifying_a_model/modify.py:41-49]()

**Diagram: model modification from ONNX input to exported artifact**

Sources: [tools/onnx-graphsurgeon/examples/04_modifying_a_model/modify.py:23-49]()

```mermaid
flowchart LR
    MODEL["model.onnx"] --> IMPORT["gs.import_onnx(onnx.load(...))"]
    IMPORT --> FIND["first_add: first Add node"]
    FIND --> INPUTS["remove input named b"]
    INPUTS --> OP["set op to LeakyRelu"]
    OP --> ATTR["set attrs alpha to 0.02"]
    ATTR --> IDENTITY["append Identity node"]
    IDENTITY --> OUTPUT["set graph.outputs to identity_out"]
    OUTPUT --> GRAPH["graph.cleanup(...).toposort()"]
    GRAPH --> EXPORT["gs.export_onnx(graph)"]
    EXPORT --> INFER["onnx.shape_inference.infer_shapes(...)"]
    INFER --> SAVE["modified.onnx"]
```

Sources: [tools/onnx-graphsurgeon/examples/04_modifying_a_model/modify.py:23-49]()

## Layer API and registered graph helpers

Example `07_creating_a_model_with_the_layer_api` uses `Graph.layer()` together with `Graph.register()` to reduce the work of adding nodes and intermediate tensors. The README notes that `Graph.layer()` adds a node, creates its inputs and outputs, and inserts it into the graph, but graph inputs and outputs still need to be set explicitly. [tools/onnx-graphsurgeon/examples/07_creating_a_model_with_the_layer_api/README.md:3-14]()

In `generate.py`, the example registers `add`, `mul`, and `gemm` as methods on `gs.Graph`. Each helper calls `self.layer(...)`, specifying the ONNX operator and its inputs and outputs; `gemm` additionally passes `transA` and `transB` attributes. It registers `relu` for opset 11 and defines a separate, unimplemented `relu` for opset 1, illustrating opset-specific registration. [tools/onnx-graphsurgeon/examples/07_creating_a_model_with_the_layer_api/generate.py:26-64]()

The graph uses those helpers to build `ReLU((A * X^T) + B) * C + D`. `X` is the graph input; NumPy arrays passed as operands are accepted as values, while `C` is explicitly constructed as a `gs.Constant`. The script sets output data types, exports the graph, applies ONNX shape inference, and saves `model.onnx`. [tools/onnx-graphsurgeon/examples/07_creating_a_model_with_the_layer_api/generate.py:69-100]()

Example `09_shape_operations_with_the_layer_api` applies the same registration pattern to `Shape`, `ReduceProd`, `Reshape`, `Gather`, and `Concat`. It declares dynamic dimensions with `gs.Tensor.DYNAMIC`, computes a flattened output and a partially flattened output from the runtime shape, sets output names, types, and shapes, and exports the inferred ONNX model. [tools/onnx-graphsurgeon/examples/09_shape_operations_with_the_layer_api/generate.py:23-55]()[tools/onnx-graphsurgeon/examples/09_shape_operations_with_the_layer_api/generate.py:58-98]()

**Diagram: registered helpers connect graph construction to ONNX export**

Sources: [tools/onnx-graphsurgeon/examples/07_creating_a_model_with_the_layer_api/generate.py:26-64]()[tools/onnx-graphsurgeon/examples/07_creating_a_model_with_the_layer_api/generate.py:69-100]()

```mermaid
flowchart LR
    REGISTER["gs.Graph.register()"] --> HELPERS["add / mul / gemm / relu"]
    HELPERS --> LAYER["Graph.layer(op, inputs, outputs, attrs)"]
    LAYER --> NODES["Graph nodes and intermediate tensors"]
    INPUT["gs.Variable X"] --> NODES
    VALUES["NumPy arrays and gs.Constant C"] --> NODES
    NODES --> IO["graph.inputs and graph.outputs"]
    IO --> EXPORT["gs.export_onnx(graph)"]
    EXPORT --> SHAPES["onnx.shape_inference.infer_shapes(...)"]
    SHAPES --> MODEL["model.onnx"]
```

Sources: [tools/onnx-graphsurgeon/examples/07_creating_a_model_with_the_layer_api/generate.py:26-64]()[tools/onnx-graphsurgeon/examples/07_creating_a_model_with_the_layer_api/generate.py:69-100]()

## Subgraph isolation and replacement

The test matrix covers subgraph isolation in `03_isolating_a_subgraph`, with expected artifacts `model.onnx` and `subgraph.onnx`. It covers subgraph replacement in `08_replacing_a_subgraph`, with expected artifacts `model.onnx` and `replaced.onnx`. These entries establish that both workflows are exercised by the example suite; the supplied files do not include the corresponding example implementations, so their node-selection and rewiring steps cannot be detailed here. [tools/onnx-graphsurgeon/tests/test_examples.py:39-50]()

The suite treats the listed artifacts like those from other examples: it runs the README’s non-installation shell commands, checks that each artifact exists, performs ONNX validation and inference where `infer=True`, and removes the artifact afterward. [tools/onnx-graphsurgeon/tests/test_examples.py:62-78]()[tools/onnx-graphsurgeon/tests/test_examples.py:106-125]()

**Diagram: subgraph examples as represented in the test suite**

Sources: [tools/onnx-graphsurgeon/tests/test_examples.py:39-50]()[tools/onnx-graphsurgeon/tests/test_examples.py:106-125]()

```mermaid
flowchart LR
    ISOLATE["03_isolating_a_subgraph"] --> MODEL_A["model.onnx"]
    ISOLATE --> SUBGRAPH["subgraph.onnx"]
    REPLACE["08_replacing_a_subgraph"] --> MODEL_B["model.onnx"]
    REPLACE --> REPLACED["replaced.onnx"]
    MODEL_A --> TEST["test_examples"]
    SUBGRAPH --> TEST
    MODEL_B --> TEST
    REPLACED --> TEST
    TEST --> ASSERT["artifact existence and optional inference"]
```

Sources: [tools/onnx-graphsurgeon/tests/test_examples.py:39-50]()[tools/onnx-graphsurgeon/tests/test_examples.py:106-125]()

## Dynamic batch size

Example `10_dynamic_batch_size` starts with a static input of shape `(1, 3, 28, 28)`. Its generator registers helpers for `Conv`, `Reshape`, and `MatMul`, builds the model, sets the graph output, applies ONNX shape inference, and saves `model.onnx`. The reshape input is initialized with a fixed shape array containing batch size `1`. [tools/onnx-graphsurgeon/examples/10_dynamic_batch_size/generate.py:28-56]()[tools/onnx-graphsurgeon/examples/10_dynamic_batch_size/generate.py:62-82]()

The modification script imports `model.onnx`, changes dimension zero of every graph input to the symbolic dimension `"N"`, then finds `Reshape` nodes and changes the first value of each reshape shape input to `-1`. That `-1` lets the reshape determine the dimension rather than preserving the generator’s fixed batch value. The modified graph is exported and saved as `dynamic.onnx`. [tools/onnx-graphsurgeon/examples/10_dynamic_batch_size/modify.py:22-38]()

The test matrix expects both `model.onnx` and `dynamic.onnx` and marks both for inference. During inference, the test substitutes `1` for dynamic input dimensions when creating its test feed, so the check validates execution with a concrete batch of one rather than sweeping multiple batch sizes. [tools/onnx-graphsurgeon/tests/test_examples.py:52-52]()[tools/onnx-graphsurgeon/tests/test_examples.py:81-103]()

**Diagram: static model generation and dynamic-batch transformation**

Sources: [tools/onnx-graphsurgeon/examples/10_dynamic_batch_size/generate.py:28-82]()[tools/onnx-graphsurgeon/examples/10_dynamic_batch_size/modify.py:22-38]()[tools/onnx-graphsurgeon/tests/test_examples.py:52-52]()[tools/onnx-graphsurgeon/tests/test_examples.py:81-103]()

```mermaid
flowchart LR
    INPUT["input_1: (1, 3, 28, 28)"] --> CONV["graph.conv(...)"]
    CONV --> RESHAPE["graph.reshape(..., [1, 21632])"]
    RESHAPE --> MATMUL["graph.matmul(...)"]
    MATMUL --> STATIC["model.onnx"]
    STATIC --> IMPORT["gs.import_onnx(onnx.load(...))"]
    IMPORT --> SYMBOL["input.shape[0] = N"]
    SYMBOL --> FIND["find Reshape nodes"]
    FIND --> DYNAMIC_VALUE["node.inputs[1].values[0] = -1"]
    DYNAMIC_VALUE --> EXPORT["gs.export_onnx(graph)"]
    EXPORT --> DYNAMIC["dynamic.onnx"]
```

Sources: [tools/onnx-graphsurgeon/examples/10_dynamic_batch_size/generate.py:28-82]()[tools/onnx-graphsurgeon/examples/10_dynamic_batch_size/modify.py:22-38]()

## Test-suite behavior and workflow boundaries

The test suite’s validation path has three stages: execute README commands, check each declared artifact, and optionally run inference. `infer_model` additionally checks the ONNX model before importing it, creates random NumPy inputs using the graph input types and shapes, and requests outputs by their graph names from ONNX Runtime. The test uses the CPU execution provider. [tools/onnx-graphsurgeon/tests/test_examples.py:81-103]()[tools/onnx-graphsurgeon/tests/test_examples.py:106-125]()

Two entries explicitly skip inference: `06_removing_nodes` marks its source `model.onnx` with `infer=False`, and `12_using_numpy_unsupported_dtypes` marks `test_conv_bf16.onnx` with `infer=False`. The test file comments that the latter skips inference because ONNX Runtime does not yet support BF16. [tools/onnx-graphsurgeon/tests/test_examples.py:45-58]()

The provided test file does not define a Makefile target or show how a Makefile invokes pytest. Consequently, the supported Makefile workflow, target names, and their dependency chain cannot be established from the supplied code. The observable test entry point here is the parametrized pytest function `test_examples`; the examples themselves document their shell commands in README fenced `bash` blocks. [tools/onnx-graphsurgeon/tests/test_examples.py:62-78]()[tools/onnx-graphsurgeon/tests/test_examples.py:106-118]()

Sources: [tools/onnx-graphsurgeon/tests/test_examples.py:45-58]()[tools/onnx-graphsurgeon/tests/test_examples.py:62-78]()[tools/onnx-graphsurgeon/tests/test_examples.py:81-103]()[tools/onnx-graphsurgeon/tests/test_examples.py:106-125]()

---

# Page: Quantization Tools

# Quantization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/pytorch-quantization/README.md](tools/pytorch-quantization/README.md)
- [tools/tensorflow-quantization/README.md](tools/tensorflow-quantization/README.md)
- [tools/tensorflow-quantization/docs/source/docs/installation.md](tools/tensorflow-quantization/docs/source/docs/installation.md)
- [tools/tensorflow-quantization/examples/README.md](tools/tensorflow-quantization/examples/README.md)
- [tools/tensorflow-quantization/examples/infer_engine.py](tools/tensorflow-quantization/examples/infer_engine.py)
- [tools/tensorflow-quantization/examples/requirements.txt](tools/tensorflow-quantization/examples/requirements.txt)
- [tools/tensorflow-quantization/install.sh](tools/tensorflow-quantization/install.sh)

</details>



## Purpose and scope

The quantization toolkits under `tools/` support preparing models for reduced-precision TensorRT inference. This parent page summarizes explicit quantization through Quantize/Dequantize (Q/DQ, or QDQ) nodes, distinguishes the training-oriented workflows described by the toolkits, and points to the child pages for implementation details. The TensorFlow toolkit inserts QDQ nodes in TensorFlow 2.x Keras models for QAT; the PyTorch toolkit supports simulated quantization during training and evaluation and exporting quantized models to ONNX. [tools/tensorflow-quantization/README.md:3-15](), [tools/pytorch-quantization/README.md:3-5]()

**Sources:** [tools/tensorflow-quantization/README.md:3-15](), [tools/pytorch-quantization/README.md:3-5]()

## Explicit quantization and training approaches

In explicit quantization, QDQ nodes represent quantization and dequantization operations in the model graph. The TensorFlow toolkit automates or allows manual insertion of these nodes, then provides an example path from QAT through ONNX conversion to TensorRT engine building. [tools/tensorflow-quantization/README.md:5-15](), [tools/tensorflow-quantization/examples/README.md:4-10]()

PTQ and QAT are different ways to prepare a model for quantized inference. The TensorFlow toolkit documents QAT as its supported method; the PyTorch toolkit describes simulated quantization for training and evaluation. The supplied toolkit documentation does not describe PTQ as a supported workflow for either toolkit, so consult the child pages before selecting a workflow. [tools/tensorflow-quantization/README.md:69-72](), [tools/pytorch-quantization/README.md:3-5]()

**Sources:** [tools/tensorflow-quantization/README.md:5-15](), [tools/tensorflow-quantization/README.md:69-72](), [tools/tensorflow-quantization/examples/README.md:4-10](), [tools/pytorch-quantization/README.md:3-5]()

### From model preparation to code entities

This diagram connects the high-level task of quantizing and deploying a TensorFlow model to the named workflow steps and files in the repository.

```mermaid
flowchart LR
    Model["TensorFlow Keras model"] --> Quantize["quantize_model"]
    Quantize --> QAT["QAT fine-tuning"]
    QAT --> SavedModel["SavedModel"]
    SavedModel --> ONNX["ONNX conversion"]
    ONNX --> Engine["TensorRT engine build"]
    Engine --> Infer["infer_engine.py"]
```

**Sources:** [tools/tensorflow-quantization/README.md:5-15](), [tools/tensorflow-quantization/examples/README.md:4-10](), [tools/tensorflow-quantization/examples/README.md:48-67]()

### Toolkit-to-code map

The toolkits serve similar model-quantization goals, but expose different framework workflows. The TensorFlow example documents the `quantize_model` entry point and a QAT-to-ONNX path; the PyTorch README describes simulated quantization and ONNX export. [tools/tensorflow-quantization/examples/README.md:4-10](), [tools/pytorch-quantization/README.md:3-5]()

```mermaid
flowchart TB
    subgraph TensorFlow["TensorFlow toolkit"]
        TFModel["TensorFlow 2.x Keras model"] --> Quantize["quantize_model"]
        Quantize --> TFQAT["QAT workflow"]
        TFQAT --> TFONNX["ONNX"]
        TFONNX --> TFTRT["TensorRT engine"]
        TFTRT --> Infer["infer_engine.py"]
    end
    subgraph PyTorch["PyTorch toolkit"]
        PTModel["PyTorch model"] --> SimQuant["Simulated quantization"]
        SimQuant --> PTONNX["ONNX export"]
        PTONNX --> PTTRT["TensorRT import"]
    end
```

**Sources:** [tools/tensorflow-quantization/examples/README.md:4-10](), [tools/tensorflow-quantization/examples/README.md:48-67](), [tools/pytorch-quantization/README.md:3-5]()

## TensorFlow Quantization Toolkit

`tools/tensorflow-quantization` is a TensorFlow 2.x toolkit for QAT that inserts QDQ nodes into Keras models. Its examples describe quantization and fine-tuning, conversion to SavedModel and ONNX, then building and evaluating a TensorRT engine. The documented example model families include ResNet, EfficientNet, MobileNet, and Inception. [tools/tensorflow-quantization/README.md:3-16](), [tools/tensorflow-quantization/examples/README.md:4-10](), [tools/tensorflow-quantization/examples/README.md:35-50]()

For the toolkit’s `quantize_model()` workflow, `CustomQDQInsertionCase`, QDQ placement tests, model-zoo results, and MobileNet/Inception examples, see [TensorFlow Quantization Toolkit](#7.1). [tools/tensorflow-quantization/README.md:8-16]()

**Sources:** [tools/tensorflow-quantization/README.md:3-16](), [tools/tensorflow-quantization/examples/README.md:4-10](), [tools/tensorflow-quantization/examples/README.md:35-50]()

## PyTorch Quantization Toolkit

`tools/pytorch-quantization` provides simulated quantization for training and evaluating PyTorch models. Its README describes adding quantization automatically or manually, tuning models for accuracy and performance, and exporting quantized models to ONNX for TensorRT import. [tools/pytorch-quantization/README.md:3-5]()

For details on `tensor_quant`, `TensorQuantizer`, `quant_modules`, calibrators, examples, notebooks, and user-guide documentation, see [PyTorch Quantization Toolkit](#7.2). The toolkit README notes that development has transitioned to TensorRT Model Optimizer and that this code remains available but will receive no further development. [tools/pytorch-quantization/README.md:1-5]()

**Sources:** [tools/pytorch-quantization/README.md:1-5]()

## Toolkit status and setup

Both toolkit READMEs state that development has transitioned to TensorRT Model Optimizer; the existing toolkits remain available but will receive no further development. Their setup paths differ: the TensorFlow toolkit provides an `install.sh` script and a test command, while PyTorch documents binary installation, source installation, and availability in an NVIDIA PyTorch container. [tools/tensorflow-quantization/README.md:1-2](), [tools/tensorflow-quantization/README.md:28-63](), [tools/pytorch-quantization/README.md:1-2](), [tools/pytorch-quantization/README.md:7-39]()

| Toolkit | Framework and workflow | Setup information |
|---|---|---|
| TensorFlow | TensorFlow 2.x Keras; QAT with QDQ insertion. [tools/tensorflow-quantization/README.md:3-15]() | `install.sh`; README lists Python, TensorFlow, and `tf2onnx` requirements. [tools/tensorflow-quantization/README.md:18-26](), [tools/tensorflow-quantization/README.md:52-63]() |
| PyTorch | PyTorch; simulated quantization for training and evaluation. [tools/pytorch-quantization/README.md:3-5]() | Binary, source, and NVIDIA container installation options. [tools/pytorch-quantization/README.md:7-39]() |

**Sources:** [tools/tensorflow-quantization/README.md:1-2](), [tools/tensorflow-quantization/README.md:18-26](), [tools/tensorflow-quantization/README.md:28-63](), [tools/pytorch-quantization/README.md:1-2](), [tools/pytorch-quantization/README.md:7-39]()

---

# Page: TensorFlow Quantization Toolkit

# TensorFlow Quantization Toolkit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/tensorflow-quantization/README.md](tools/tensorflow-quantization/README.md)
- [tools/tensorflow-quantization/docs/source/docs/installation.md](tools/tensorflow-quantization/docs/source/docs/installation.md)
- [tools/tensorflow-quantization/docs/source/docs/model_zoo.md](tools/tensorflow-quantization/docs/source/docs/model_zoo.md)
- [tools/tensorflow-quantization/examples/README.md](tools/tensorflow-quantization/examples/README.md)
- [tools/tensorflow-quantization/examples/data/data_loader.py](tools/tensorflow-quantization/examples/data/data_loader.py)
- [tools/tensorflow-quantization/examples/inception/README.md](tools/tensorflow-quantization/examples/inception/README.md)
- [tools/tensorflow-quantization/examples/inception/run_qat_workflow.py](tools/tensorflow-quantization/examples/inception/run_qat_workflow.py)
- [tools/tensorflow-quantization/examples/inception/test_qdq_node_placement.py](tools/tensorflow-quantization/examples/inception/test_qdq_node_placement.py)
- [tools/tensorflow-quantization/examples/infer_engine.py](tools/tensorflow-quantization/examples/infer_engine.py)
- [tools/tensorflow-quantization/examples/mobilenet/test_qdq_node_placement.py](tools/tensorflow-quantization/examples/mobilenet/test_qdq_node_placement.py)
- [tools/tensorflow-quantization/examples/requirements.txt](tools/tensorflow-quantization/examples/requirements.txt)
- [tools/tensorflow-quantization/examples/utils.py](tools/tensorflow-quantization/examples/utils.py)
- [tools/tensorflow-quantization/install.sh](tools/tensorflow-quantization/install.sh)
- [tools/tensorflow-quantization/tensorflow_quantization/custom_qdq_cases.py](tools/tensorflow-quantization/tensorflow_quantization/custom_qdq_cases.py)
- [tools/tensorflow-quantization/tensorflow_quantization/quantize.py](tools/tensorflow-quantization/tensorflow_quantization/quantize.py)
- [tools/tensorflow-quantization/tests/onnx_graph_qdq_validator.py](tools/tensorflow-quantization/tests/onnx_graph_qdq_validator.py)

</details>



The TensorFlow Quantization Toolkit is NVIDIA's comprehensive solution for Quantization-Aware Training (QAT) of TensorFlow 2.x Keras models, designed to achieve optimal INT8 inference performance with TensorRT. This toolkit implements NVIDIA's quantization recipe and provides automated QDQ (Quantize/Dequantize) node insertion with architecture-specific optimizations.

**Note**: Development has transitioned to the [TensorRT Model Optimizer](https://github.com/NVIDIA/TensorRT-Model-Optimizer). While this toolkit remains available, all new development efforts are focused on the Model Optimizer for the latest quantization and compression advancements.

For information about the broader quantization ecosystem, see [Quantization Tools](#7).

Sources: [tools/tensorflow-quantization/README.md:1-83]()

## Architecture Overview

The toolkit provides a complete workflow from TensorFlow model quantization through TensorRT engine deployment, with specialized handling for popular CNN architectures.

### High-Level Workflow

Diagram: High-Level Quantization and Deployment Flow (`quantize_model`, `convert_saved_model_to_onnx`, `infer`)
```mermaid
graph TD
    TF_MODEL["TensorFlow2.xModel"] --> QUANTIZE["quantize_model()"]
    QUANTIZE --> QAT_MODEL["QuantizedModel\n(QDQ nodes inserted)"]
    QAT_MODEL --> FINETUNE["Fine-tuning\n(QAT Training)"]
    FINETUNE --> SAVEDMODEL["SavedModel Format"]
    SAVEDMODEL --> ONNX_CONV["convert_saved_model_to_onnx()"]
    ONNX_CONV --> ONNX_MODEL["ONNXModel\n(with QDQ nodes)"]
    ONNX_MODEL --> TRT_ENGINE["TensorRTEngine\n(INT8 Inference)"]
    
    subgraph "Custom QDQ Cases"
        RESNET_CASE["ResNetQDQCase"]
        EFFICIENT_CASE["EfficientNetQDQCase"] 
        MOBILE_CASE["MobileNetQDQCase"]
        INCEPTION_CASE["InceptionQDQCase"]
    end
    
    QUANTIZE --> RESNET_CASE
    QUANTIZE --> EFFICIENT_CASE
    QUANTIZE --> MOBILE_CASE
    QUANTIZE --> INCEPTION_CASE
```
Sources: [tools/tensorflow-quantization/README.md:1-83](), [tools/tensorflow-quantization/examples/README.md:1-103]()

## Core Quantization System

The quantization system centers around the `quantize_model` function [tools/tensorflow-quantization/tensorflow_quantization/quantize.py:22()] and customizable QDQ insertion rules implemented through `CustomQDQInsertionCase` classes.

### Quantization Components

Diagram: Quantization Components and Specifications (`quantize_model`, `QuantizationSpec`, `LayerConfig`)
```mermaid
graph TD
    QUANTIZE_MODEL["quantize_model()"] --> QSPEC["QuantizationSpec"]
    QUANTIZE_MODEL --> CUSTOM_CASES["List[CustomQDQInsertionCase]"]
    QUANTIZE_MODEL --> MODE["quantization_mode"]
    
    CUSTOM_CASES --> BN_CASE["BNQDQCase"]
    CUSTOM_CASES --> RES_CASE["ResidualConnectionQDQCase"] 
    CUSTOM_CASES --> ARCH_CASES["Architecture-Specific Cases"]
    
    ARCH_CASES --> RESNET_V1["ResNetV1QDQCase"]
    ARCH_CASES --> RESNET_V2["ResNetV2QDQCase"]
    ARCH_CASES --> EFFICIENT["EfficientNetQDQCase"]
    ARCH_CASES --> MOBILE["MobileNetQDQCase"]
    ARCH_CASES --> INCEPTION["InceptionQDQCase"]
    
    QSPEC --> LAYER_CONFIG["LayerConfig\n(quantize_input, quantize_weight)"]
    
    BN_CASE --> QDQ_LOGIC["QDQ Insertion Logic"]
    RES_CASE --> QDQ_LOGIC
    ARCH_CASES --> QDQ_LOGIC
```
Sources: [tools/tensorflow-quantization/tensorflow_quantization/quantize.py:40-157](), [tools/tensorflow-quantization/tensorflow_quantization/custom_qdq_cases.py:1-363]()

## Custom QDQ Cases

The toolkit implements specialized quantization rules for different architectural patterns through `CustomQDQInsertionCase` subclasses that determine optimal QDQ node placement.

### Architecture-Specific Rules

| Architecture | QDQ Cases Applied | Purpose |
|-------------|------------------|---------|
| ResNet-v1 | `ResidualConnectionQDQCase` | Quantize residual connections for INT8 kernel fusion |
| ResNet-v2 | `ResidualConnectionQDQCase`, `BNQDQCase`, `MaxPoolQDQCase` | Handle pre-activation structure and pooling |
| EfficientNet | `ResidualConnectionQDQCase`, SE block handling | Quantize Squeeze-Excite multiply operations |
| MobileNet | `ResidualConnectionQDQCase` | Handle depthwise separable convolutions |
| Inception-v3 | `MaxPoolQDQCase` | Enable horizontal fusion in Concat layers |

Sources: [tools/tensorflow-quantization/tensorflow_quantization/custom_qdq_cases.py:83-149]()

## Example Workflows

The toolkit provides complete end-to-end examples for popular model architectures, demonstrating the full QAT pipeline from model loading through TensorRT deployment.

### Model Support Matrix

Diagram: Example Workflow Infrastructure (`data_loader.py`, `run_qat_workflow.py`, `test_qdq_node_placement.py`, `infer_engine.py`)
```mermaid
graph LR
    subgraph "Supported Models"
        RESNET["ResNet\n(v1/v2, 50/101/152)"]
        MOBILENET["MobileNet\n(v1/v2)"] 
        EFFICIENTNET["EfficientNet\n(B0/B3)"]
        INCEPTION["Inception-v3"]
    end
    
    subgraph "Workflow Components"
        DATA_LOADER["data_loader.py\nImageNet TFRecord loading"]
        QAT_SCRIPT["run_qat_workflow.py\nQuantization + Fine-tuning"]
        VALIDATION["test_qdq_node_placement.py\nONNX QDQ Validation"]
        TRT_INFER["infer_engine.py\nTensorRT Inference"]
    end
    
    RESNET --> DATA_LOADER
    MOBILENET --> DATA_LOADER
    EFFICIENTNET --> DATA_LOADER  
    INCEPTION --> DATA_LOADER
    
    DATA_LOADER --> QAT_SCRIPT
    QAT_SCRIPT --> VALIDATION
    VALIDATION --> TRT_INFER
```
Sources: [tools/tensorflow-quantization/examples/README.md:35-103](), [tools/tensorflow-quantization/examples/data/data_loader.py:53-350]()

## Validation and Testing Infrastructure

The toolkit includes comprehensive validation tools to ensure correct QDQ node placement in the generated ONNX models through the `ONNXQDQValidator` class [tools/tensorflow-quantization/tests/onnx_graph_qdq_validator.py:46()].

### ONNX Validation Pipeline

Diagram: Validation Pipeline (`ONNXQDQValidator`, `convert_saved_model_to_onnx`)
```mermaid
graph TD
    QUANTIZED_MODEL["Quantized Keras Model"] --> SAVE_MODEL["Save as SavedModel"]
    SAVE_MODEL --> ONNX_CONVERT["convert_saved_model_to_onnx()"]
    ONNX_CONVERT --> ONNX_MODEL["ONNX Model"]
    
    EXPECTED_QDQ["Expected QDQ Insertion\nget_expected_qdq_insertion()"] --> VALIDATOR["ONNXQDQValidator"]
    ONNX_MODEL --> VALIDATOR
    ORIGINAL_MODEL["Original Keras Model"] --> VALIDATOR
    
    VALIDATOR --> LOAD_GRAPH["_load_onnx_graph()"]
    VALIDATOR --> UNINTENDED_CHECK["_unintended_layer_quantize_check_pass()"]
    VALIDATOR --> INSERTION_CHECK["_qdq_insertion_check_pass()"]
    VALIDATOR --> INTENDED_CHECK["_intended_layer_quantize_check_pass()"]
```
Sources: [tools/tensorflow-quantization/tests/onnx_graph_qdq_validator.py:46-162]()

## Model Zoo Results

The toolkit achieves competitive accuracy with significant performance improvements across popular architectures when deployed with TensorRT INT8 inference on NVIDIA A100 GPUs using TensorRT 8.4.

### Model Zoo Performance

| Model | Baseline Accuracy (%) | QAT Accuracy (%) | TensorRT Latency (ms, bs=1) | Speedup |
|-------|---------------------|------------------|---------------------------|---------|
| ResNet50-v1 | 75.05 | 75.12 | 0.45 | 17.7x |
| ResNet50-v2 | 75.36 | 75.65 | 0.57 | 10.8x |
| EfficientNet-B0 | 76.97 | 75.82 | 0.68 | 10.0x |
| MobileNet-v1 | 70.60 | 70.43 | 0.16 | 12.4x |
| Inception-v3 | 77.86 | 78.08 | 0.82 | 11.0x |

Sources: [tools/tensorflow-quantization/docs/source/docs/model_zoo.md:1-97]()

## Data Loading and Preprocessing

The toolkit provides specialized data loading infrastructure optimized for ImageNet workflows with model-specific preprocessing pipelines in `data_loader.py` [tools/tensorflow-quantization/examples/data/data_loader.py:1-351].

### Data Pipeline Components

Diagram: Data Loading and Preprocessing Pipeline (`load_data_tfrecord_tf`, `_deserialize_image_record`, `_aspect_preserving_resize`)
```mermaid
graph TD
    TFRECORD["ImageNet TFRecord Files"] --> GET_FILENAMES["get_filenames()"]
    GET_FILENAMES --> DATASET["tf.data.TFRecordDataset"]
    DATASET --> DESERIALIZE["_deserialize_image_record()"]
    
    DESERIALIZE --> DECODE["tf.image.decode_jpeg()"]
    DECODE --> RESIZE["_aspect_preserving_resize()"]
    RESIZE --> CROP["_central_crop()"]
    CROP --> PREPROCESS["preprocess_model_func()"]
    
    subgraph "Model Constants"
        IMAGE_SIZE["_DEFAULT_IMAGE_SIZE"]
        RESIZE_MIN["_RESIZE_MIN"]
        SUPPORTED_MODELS["_SUPPORTED_MODEL_NAMES"]
    end
```
Sources: [tools/tensorflow-quantization/examples/data/data_loader.py:53-191]()

## TensorRT Integration

The final deployment step involves converting the quantized ONNX model to a TensorRT engine for optimized INT8 inference with comprehensive accuracy validation using `infer_engine.py` [tools/tensorflow-quantization/examples/infer_engine.py:1-277].

### Inference Pipeline

Diagram: TensorRT Inference Engine Pipeline (`infer`, `allocate_buffers`, `context.execute_v2`)
```mermaid
graph TD
    ONNX_MODEL["Quantized ONNX Model"] --> TRTEXEC["trtexec --int8"]
    TRTEXEC --> TRT_ENGINE["TensorRT INT8 Engine"]
    
    TRT_ENGINE --> LOAD_ENGINE["Runtime.deserialize_cuda_engine()"]
    LOAD_ENGINE --> ALLOCATE["allocate_buffers()"]
    ALLOCATE --> CONTEXT["ExecutionContext"]
    
    CONTEXT --> SET_SHAPES["set_binding_shape()\nDynamic Shape Resolution"]
    SET_SHAPES --> INFERENCE_LOOP["Inference Loop"]
    
    INFERENCE_LOOP --> COPY_H2D["cuda.memcpy_htod()"]
    COPY_H2D --> EXECUTE["context.execute_v2()"]
    EXECUTE --> COPY_D2H["cuda.memcpy_dtoh()"]
    COPY_D2H --> ACCURACY["SparseTopKCategoricalAccuracy"]
    
    subgraph "Memory Management"
        HOST_MEM["HostDeviceMem.host"]
        DEVICE_MEM["HostDeviceMem.device"] 
        BINDINGS["Device Bindings List"]
    end
```
Sources: [tools/tensorflow-quantization/examples/infer_engine.py:35-176]()

---

# Page: PyTorch Quantization Toolkit

# PyTorch Quantization Toolkit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/pytorch-quantization/CONTRIBUTING.md](tools/pytorch-quantization/CONTRIBUTING.md)
- [tools/pytorch-quantization/README.md](tools/pytorch-quantization/README.md)
- [tools/pytorch-quantization/VERSION](tools/pytorch-quantization/VERSION)
- [tools/pytorch-quantization/docs/source/userguide.rst](tools/pytorch-quantization/docs/source/userguide.rst)
- [tools/pytorch-quantization/examples/calibrate_quant_resnet50.ipynb](tools/pytorch-quantization/examples/calibrate_quant_resnet50.ipynb)
- [tools/pytorch-quantization/examples/torchvision/classification_flow.py](tools/pytorch-quantization/examples/torchvision/classification_flow.py)
- [tools/pytorch-quantization/examples/torchvision/models/classification/resnet.py](tools/pytorch-quantization/examples/torchvision/models/classification/resnet.py)
- [tools/pytorch-quantization/pytorch_quantization/__init__.py](tools/pytorch-quantization/pytorch_quantization/__init__.py)
- [tools/pytorch-quantization/pytorch_quantization/calib/histogram.py](tools/pytorch-quantization/pytorch_quantization/calib/histogram.py)
- [tools/pytorch-quantization/pytorch_quantization/nn/__init__.py](tools/pytorch-quantization/pytorch_quantization/nn/__init__.py)
- [tools/pytorch-quantization/pytorch_quantization/nn/modules/tensor_quantizer.py](tools/pytorch-quantization/pytorch_quantization/nn/modules/tensor_quantizer.py)
- [tools/pytorch-quantization/pytorch_quantization/quant_modules.py](tools/pytorch-quantization/pytorch_quantization/quant_modules.py)
- [tools/pytorch-quantization/pytorch_quantization/tensor_quant.py](tools/pytorch-quantization/pytorch_quantization/tensor_quant.py)
- [tools/pytorch-quantization/tests/calibrator_test.py](tools/pytorch-quantization/tests/calibrator_test.py)
- [tools/pytorch-quantization/tests/quant_conv_transposed_test.py](tools/pytorch-quantization/tests/quant_conv_transposed_test.py)
- [tools/pytorch-quantization/tests/tensor_quantizer_test.py](tools/pytorch-quantization/tests/tensor_quantizer_test.py)

</details>



## Purpose and Scope
The PyTorch Quantization Toolkit (`tools/pytorch-quantization`) is designed to train and evaluate PyTorch models with simulated quantization. It bridges PyTorch training workflows with high-performance integer kernels that leverage NVIDIA integer Tensor Cores via TensorRT. The toolkit supports both Post-Training Quantization (PTQ) and Quantization-Aware Training (QAT), automatically or manually inserting quantization layers, calibrating activation ranges, and exporting models via ONNX [tools/pytorch-quantization/README.md:1-46]. 

*Note: PyTorch Quantization development has transitioned to the TensorRT Model Optimizer, but the codebase remains available for TensorRT integration workflows [tools/pytorch-quantization/README.md:1-2].*

---

## 1. Core Quantization Primitives (`tensor_quant` & `ScaledQuantDescriptor`)

The foundation of the toolkit resides in `pytorch_quantization/tensor_quant.py`, which defines the `ScaledQuantDescriptor` class and low-level quantization functions (`tensor_quant`, `fake_tensor_quant`).

### `ScaledQuantDescriptor`
`ScaledQuantDescriptor` specifies how a tensor should be quantized, storing configuration attributes such as bit-width (`num_bits`), activation maximum range (`amax`), scaling factors, calibration methods (`calib_method`), and quantization axes (`axis`) [tools/pytorch-quantization/pytorch_quantization/tensor_quant.py:33-121].

- **Bit-width**: Supports integer quantization (`num_bits=8`, `4`, etc.) and floating-point quantization (`num_bits=(4,3)` for NVIDIA E4M3 FP8 emulations) [tools/pytorch-quantization/pytorch_quantization/tensor_quant.py:39-46].
- **Axis**: Controls quantization granularity. `axis=None` implies per-tensor quantization, while specific axes (e.g., `axis=(0)` for weights) enable per-channel or per-row quantization [tools/pytorch-quantization/pytorch_quantization/tensor_quant.py:53-57].

### Basic Quantization Functions
- `fake_tensor_quant(inputs, amax, ...)`: Quantizes and dequantizes tensors in floating-point space, simulating quantization noise.
- `tensor_quant(inputs, amax, ...)`: Returns discrete integer tensors along with their scaling factors [tools/pytorch-quantization/docs/source/userguide.rst:7-16].
- **Backward Pass**: Both functions implement the Straight-Through Estimator (STE) via PyTorch `Function` subclasses to permit gradient flow through non-differentiable quantization operations [tools/pytorch-quantization/docs/source/userguide.rst:37].

```mermaid
graph TD
    Input["torch.Tensor x"] -->|ScaledQuantDescriptor| Quantizer["TensorQuantizer"]
    Quantizer -->|fake_quant=True| FakeQuant["fake_tensor_quant"]
    Quantizer -->|fake_quant=False| RealQuant["tensor_quant"]
    FakeQuant -->|STE Backward| Grad["Gradient Flow"]
    RealQuant -->|Integer Output + Scale| TRT["TensorRT Export"]

    subcode ["Code Entities"]
    style subcode fill:none
    end
```
*Diagram 1: Quantization Primitive Data Flow bridging `ScaledQuantDescriptor`, `TensorQuantizer`, and execution functions.*

**Sources:**
- `tools/pytorch-quantization/pytorch_quantization/tensor_quant.py` [tools/pytorch-quantization/pytorch_quantization/tensor_quant.py:33-181]
- `tools/pytorch-quantization/docs/source/userguide.rst` [tools/pytorch-quantization/docs/source/userguide.rst:1-38]

---

## 2. TensorQuantizer Module

`TensorQuantizer` wraps `ScaledQuantDescriptor` into a PyTorch `nn.Module`. It manages runtime states such as whether quantization or calibration is active.

- **Modes**:
  - `enable()` / `disable()`: Controls whether quantization is applied during the forward pass.
  - `enable_calib()` / `disable_calib()`: Switches the quantizer into calibration mode, where incoming tensors are collected by an associated calibrator [tools/pytorch-quantization/docs/source/userguide.rst:126-142].
  - `load_calib_amax()`: Finalizes calibration by computing the optimal absolute maximum range (`amax`) from collected histograms or statistics and loading it into the descriptor [tools/pytorch-quantization/docs/source/userguide.rst:136-140].

**Sources:**
- `tools/pytorch-quantization/pytorch_quantization/nn/modules/tensor_quantizer.py` [tools/pytorch-quantization/pytorch_quantization/nn/modules/tensor_quantizer.py:1-250]
- `tools/pytorch-quantization/docs/source/userguide.rst` [tools/pytorch-quantization/docs/source/userguide.rst:39-64]

---

## 3. Quantized Modules and Automatic Insertion (`quant_modules`)

To avoid manually refactoring complex models, `quant_modules.initialize()` scans PyTorch's namespace and dynamically replaces standard layers (`torch.nn.Conv2d`, `torch.nn.Linear`, `torch.nn.RNN`, etc.) with their quantized equivalents (`quant_nn.QuantConv2d`, `quant_nn.QuantLinear`, etc.) [tools/pytorch-quantization/pytorch_quantization/quant_modules.py:1-200].

### Quantized Module Catalog
The `pytorch_quantization.nn` package exports drop-in replacements configured with input and weight quantization descriptors:
- `QuantConv2d`, `QuantConv1d`, `QuantConv3d` [tools/pytorch-quantization/pytorch_quantization/nn/__init__.py:20]
- `QuantLinear` [tools/pytorch-quantization/pytorch_quantization/nn/__init__.py:21]
- `QuantPooling` [tools/pytorch-quantization/pytorch_quantization/nn/__init__.py:22]
- `QuantInstanceNorm2d` [tools/pytorch-quantization/pytorch_quantization/nn/__init__.py:25]

```mermaid
graph TD
    Init["quant_modules.initialize()"] --> Scan["Scan torch.nn Modules"]
    Scan --> Replace["Monkey-patch nn.Conv2d / nn.Linear"]
    Replace --> QuantInst["Instantiate QuantConv2d / QuantLinear"]
    QuantInst --> InQ["_input_quantizer: TensorQuantizer"]
    QuantInst --> WtQ["_weight_quantizer: TensorQuantizer"]

    subcode ["Code Entities"]
    style subcode fill:none
    end
```
*Diagram 2: Dynamic monkey-patching and module initialization workflow in `quant_modules`.*

**Sources:**
- `tools/pytorch-quantization/pytorch_quantization/quant_modules.py` [tools/pytorch-quantization/pytorch_quantization/quant_modules.py:1-200]
- `tools/pytorch-quantization/pytorch_quantization/nn/__init__.py` [tools/pytorch-quantization/pytorch_quantization/nn/__init__.py:1-26]

---

## 4. Calibration Engine (`calib`)

Calibration determines the optimal activation scale (`amax`) without requiring full training. The toolkit provides multiple calibrator implementations under `pytorch_quantization/calib/`:

- `MaxCalibrator`: Tracks the global absolute maximum value across calibration batches [tools/pytorch-quantization/tests/calibrator_test.py:37-48].
- `HistogramCalibrator`: Collects a frequency histogram of activation values (using either NumPy or `torch.histc`) and computes `amax` via advanced criteria [tools/pytorch-quantization/pytorch_quantization/calib/histogram.py:34-118]:
  - **Entropy (KL-divergence)**: Minimizes information loss between floating-point and quantized distributions.
  - **Mean Squared Error (MSE)**: Minimizes reconstruction error between original and quantized tensors.
  - **Percentile**: Discards extreme outliers based on a user-defined threshold (e.g., `99.99%`) [tools/pytorch-quantization/pytorch_quantization/calib/histogram.py:124-152].

**Sources:**
- `tools/pytorch-quantization/pytorch_quantization/calib/histogram.py` [tools/pytorch-quantization/pytorch_quantization/calib/histogram.py:34-153]
- `tools/pytorch-quantization/tests/calibrator_test.py` [tools/pytorch-quantization/tests/calibrator_test.py:37-184]

---

## 5. Torchvision Classification Flow Example and Notebooks

The toolkit includes end-to-end reference flows under `tools/pytorch-quantization/examples/`.

### Classification Flow Script (`classification_flow.py`)
`tools/pytorch-quantization/examples/torchvision/classification_flow.py` implements a complete pipeline for training, calibrating, evaluating, and exporting torchvision models (such as ResNet50) [tools/pytorch-quantization/examples/torchvision/classification_flow.py:63-110]:
1. Parses CLI arguments for data directories, calibrators (`max` or `histogram`), and evaluation flags [tools/pytorch-quantization/examples/torchvision/classification_flow.py:63-110].
2. Prepares models using `quant_modules` or explicit module wrappers [tools/pytorch-quantization/examples/torchvision/classification_flow.py:113-160].
3. Executes batch calibration and optional fine-tuning (QAT) before exporting to ONNX for TensorRT deployment [tools/pytorch-quantization/docs/source/userguide.rst:109-152].

### Interactive Notebooks
`examples/calibrate_quant_resnet50.ipynb` provides a step-by-step Jupyter notebook demonstrating how to initialize `QuantConv2d` layers, apply histogram calibration, and inspect tensor quantizers on ResNet models [tools/pytorch-quantization/examples/calibrate_quant_resnet50.ipynb:1-150].

**Sources:**
- `tools/pytorch-quantization/examples/torchvision/classification_flow.py` [tools/pytorch-quantization/examples/torchvision/classification_flow.py:63-110]
- `tools/pytorch-quantization/examples/calibrate_quant_resnet50.ipynb` [tools/pytorch-quantization/examples/calibrate_quant_resnet50.ipynb:1-150]

---

## 6. User Guide Documentation

The user guide (`tools/pytorch-quantization/docs/source/userguide.rst`) outlines best practices for PTQ and QAT:
- **Post-Training Quantization (PTQ)**: Recommends initializing modules, enabling calibration on `_quantizer` modules, running forward passes on a representative subset of data, and calling `load_calib_amax()` prior to ONNX export [tools/pytorch-quantization/docs/source/userguide.rst:96-152].
- **Quantization-Aware Training (QAT)**: Recommends fine-tuning with a small learning rate (approximately 1% of the initial training rate) using a cosine annealing schedule to accommodate STE approximation noise [tools/pytorch-quantization/docs/source/userguide.rst:153-181].

**Sources:**
- `tools/pytorch-quantization/docs/source/userguide.rst` [tools/pytorch-quantization/docs/source/userguide.rst:1-181]

---

# Page: Debugging and Performance Tools

# Debugging and Performance Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/trtexec/README.md](samples/trtexec/README.md)
- [tools/Polygraphy/README.md](tools/Polygraphy/README.md)
- [tools/Polygraphy/polygraphy/backend/tf/README.md](tools/Polygraphy/polygraphy/backend/tf/README.md)
- [tools/Polygraphy/polygraphy/backend/tf/requirements.txt](tools/Polygraphy/polygraphy/backend/tf/requirements.txt)

</details>



## Purpose and Scope

TensorRT provides a comprehensive suite of tools designed to assist developers in debugging numerical discrepancies, profiling layer performance, isolating flaky execution tactics, and benchmarking inference workflows across multiple runtimes [tools/Polygraphy/README.md:15-34](), [samples/trtexec/README.md:29-38](). The primary tooling ecosystem centers around **Polygraphy**, its extensions, and the `trtexec` command-line utility [tools/Polygraphy/README.md:15-24](), [samples/trtexec/README.md:1-38]().

This page provides a high-level overview of these debugging and performance tools. For in-depth technical specifications, refer to the child pages linked below:
- [Polygraphy Architecture](#8.1)
- [Polygraphy CLI and Examples](#8.2)
- [Polygraphy trtexec Extension](#8.3)

```mermaid
flowchart TB
    subgraph "Tooling Ecosystem"
        Poly["PolygraphyToolkit\n(tools/Polygraphy/)"]
        TrtExec["TrtExecWrapper\n(samples/trtexec/)"]
        Ext["TrtexecExtension\n(tools/polygraphy-extension-trtexec)"]
        
        Poly -->|"Compare Backends"| Backends["BackendModules\n(polygraphy/backend/)"]
        Ext -->|"Integrates"| TrtExec
        TrtExec -->|"Benchmarks & Profiles"| Engine["SerializedEngine\n(ICudaEngine)"]
    end
```
Sources: `tools/Polygraphy/README.md:15-24`, `samples/trtexec/README.md:29-38`

---

## 1. Polygraphy Architecture Overview

Polygraphy is a deep learning inference prototyping and debugging toolkit designed to run and compare models across multiple backends such as TensorRT and ONNX-Runtime [tools/Polygraphy/README.md:15-24](). It features modular backend integration (`trt`, `onnxrt`, `onnx`, `tf`), flexible loaders and runners, a robust comparator, and configuration management facilities [tools/Polygraphy/README.md:1-24](), [tools/Polygraphy/README.md:113-125]().

For detailed documentation on the Polygraphy library structure, modules, loaders, runners, comparator, and lazy import/export systems, see [Polygraphy Architecture](#8.1).

Sources: `tools/Polygraphy/README.md:1-24`, `tools/Polygraphy/README.md:113-125`

---

## 2. Polygraphy CLI and Examples

Polygraphy provides an extensive command-line interface (CLI) built on top of its Python API [tools/Polygraphy/README.md:17-19](). The CLI includes subtools for running inference (`run`), inspecting models (`inspect`), modifying graphs (`surgeon`), converting models (`convert`), and debugging execution issues (`debug`) [tools/Polygraphy/README.md:21-34]().

For comprehensive guides on the CLI subtools, argument-group framework, and how-to examples, see [Polygraphy CLI and Examples](#8.2).

Sources: `tools/Polygraphy/README.md:17-34`

---

## 3. Polygraphy trtexec Extension

The `tools/polygraphy-extension-trtexec` package bridges Polygraphy and the native TensorRT `trtexec` utility [samples/trtexec/README.md:1-38](). It provides the `TrtexecRunner` backend and dedicated CLI argument groups to seamlessly integrate `trtexec` functionality into Polygraphy workflows and testing pipelines.

For details on the implementation of `TrtexecRunner`, packaging, and test suites, see [Polygraphy trtexec Extension](#8.3).

Sources: `tools/Polygraphy/README.md:1-19`, `samples/trtexec/README.md:1-38`

---

## 4. trtexec Benchmarking and Reporting

`trtexec` is the standard command-line wrapper included with TensorRT [samples/trtexec/README.md:29-38](). It serves two primary purposes: benchmarking network inference performance on random or user-provided input data, and generating serialized engine files [samples/trtexec/README.md:31-34]().

Key capabilities of `trtexec` include:
- Profiling custom layers and plugins registered in `IPluginRegistry` [samples/trtexec/README.md:69-71]()
- Running networks on DLA (Deep Learning Accelerator) [samples/trtexec/README.md:9]()
- Handling full dimensions and dynamic shapes [samples/trtexec/README.md:10]()
- Collecting timing traces and tuning throughput with multi-streaming [samples/trtexec/README.md:11-12]()
- Global performance tuning, search algorithms, and accuracy-aware tuning [samples/trtexec/README.md:14-19]()

```mermaid
flowchart LR
    subgraph "trtexec Workflow"
        Model["InputModel\n(ONNX/Plugin)"] --> TrtExec["trtexec\n(samples/trtexec/)"]
        TrtExec -->|"Build Engine"| Engine["ICudaEngine"]
        TrtExec -->|"Profile & Benchmark"| Report["Performance Report\n& Timing Traces"]
    end
```
Sources: `samples/trtexec/README.md:29-38`, `samples/trtexec/README.md:69-71`

---

# Page: Polygraphy Architecture

# Polygraphy Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/Polygraphy/.gitignore](tools/Polygraphy/.gitignore)
- [tools/Polygraphy/CHANGELOG.md](tools/Polygraphy/CHANGELOG.md)
- [tools/Polygraphy/examples/cli/inspect/05_inspecting_inference_outputs/README.md](tools/Polygraphy/examples/cli/inspect/05_inspecting_inference_outputs/README.md)
- [tools/Polygraphy/examples/cli/inspect/06_inspecting_input_data/README.md](tools/Polygraphy/examples/cli/inspect/06_inspecting_input_data/README.md)
- [tools/Polygraphy/polygraphy/README.md](tools/Polygraphy/polygraphy/README.md)
- [tools/Polygraphy/polygraphy/__init__.py](tools/Polygraphy/polygraphy/__init__.py)
- [tools/Polygraphy/polygraphy/backend/onnxrt/runner.py](tools/Polygraphy/polygraphy/backend/onnxrt/runner.py)
- [tools/Polygraphy/polygraphy/backend/trt/calibrator.py](tools/Polygraphy/polygraphy/backend/trt/calibrator.py)
- [tools/Polygraphy/polygraphy/backend/trt/loader.py](tools/Polygraphy/polygraphy/backend/trt/loader.py)
- [tools/Polygraphy/polygraphy/backend/trt/util.py](tools/Polygraphy/polygraphy/backend/trt/util.py)
- [tools/Polygraphy/polygraphy/config.py](tools/Polygraphy/polygraphy/config.py)
- [tools/Polygraphy/polygraphy/logger/logger.py](tools/Polygraphy/polygraphy/logger/logger.py)
- [tools/Polygraphy/polygraphy/mod/exporter.py](tools/Polygraphy/polygraphy/mod/exporter.py)
- [tools/Polygraphy/polygraphy/mod/importer.py](tools/Polygraphy/polygraphy/mod/importer.py)
- [tools/Polygraphy/polygraphy/tools/args/util/util.py](tools/Polygraphy/polygraphy/tools/args/util/util.py)
- [tools/Polygraphy/polygraphy/tools/inspect/subtool/data.py](tools/Polygraphy/polygraphy/tools/inspect/subtool/data.py)
- [tools/Polygraphy/tests/backend/trt/test_calibrator.py](tools/Polygraphy/tests/backend/trt/test_calibrator.py)
- [tools/Polygraphy/tests/backend/trt/test_loader.py](tools/Polygraphy/tests/backend/trt/test_loader.py)
- [tools/Polygraphy/tests/logger/test_logger.py](tools/Polygraphy/tests/logger/test_logger.py)
- [tools/Polygraphy/tests/requirements.txt](tools/Polygraphy/tests/requirements.txt)
- [tools/Polygraphy/tests/test_examples.py](tools/Polygraphy/tests/test_examples.py)
- [tools/Polygraphy/tests/tools/test_inspect.py](tools/Polygraphy/tests/tools/test_inspect.py)
- [tools/Polygraphy/tests/tools/test_run.py](tools/Polygraphy/tests/tools/test_run.py)

</details>



## Purpose and Scope

Polygraphy is an extensible Python framework designed for deep learning model validation, debugging, comparison, and benchmarking across multiple backend execution engines—principally TensorRT, ONNX Runtime, ONNX, and TensorFlow. This page documents the internal architecture of the Polygraphy library (`tools/Polygraphy/polygraphy/`), including backend abstractions, loaders and runners, the verification comparator, global configuration [tools/Polygraphy/polygraphy/config.py:1-65](), logging subsystems [tools/Polygraphy/polygraphy/logger/logger.py:1-206](), module lazy-import/export mechanisms, and version tracking [tools/Polygraphy/CHANGELOG.md:1-133].

---

## Backend Modules and Abstraction Layer

Polygraphy structures backend integrations around two core concepts: **Loaders** (which instantiate or convert models and networks) and **Runners** (which manage execution contexts and execute inference). The library includes backend packages for TensorRT (`trt`), ONNX Runtime (`onnxrt`), pure ONNX (`onnx`), and TensorFlow (`tf`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Artifacts"] --> B["Backend Loaders"]
        B --> C["Engine/Session Objects"]
        C --> D["Backend Runners"]
        D --> E["Inference Outputs"]
    end
    subgraph "Code Entity Space"
        FA["NetworkFromOnnxPath / EngineFromNetwork"] --> FB["tools/Polygraphy/polygraphy/backend/trt/loader.py"]
        FB --> FC["trt.ICudaEngine"]
        FC --> FD["TrtRunner"]
        FD --> FE["BaseRunner.infer()"]
    end
```
*Diagram 1: Polygraphy Backend Lifecycle mapping from abstract pipeline stages to concrete code entities.*

Sources: `tools/Polygraphy/polygraphy/README.md:34-105`, `tools/Polygraphy/polygraphy/backend/trt/loader.py:23-51`

---

## Loaders and Runners

### Loaders
A `Loader` is a callable functor or function that builds, loads, or transforms model assets. Loaders support composition to construct complex processing graphs (e.g., parsing an ONNX model, creating a network, and building an engine) [tools/Polygraphy/polygraphy/README.md:40-66]:

```python
from polygraphy.backend.trt import EngineFromNetwork, NetworkFromOnnxPath

build_engine = EngineFromNetwork(NetworkFromOnnxPath("/path/to/model.onnx"))
```

Functional equivalents use `snake_case` naming (e.g., `engine_from_network`, `network_from_onnx_path`) and execute immediately to return the finalized object rather than a deferred callable [tools/Polygraphy/polygraphy/README.md:55-66].

### Runners
A `Runner` wraps an underlying execution session or engine to process inputs and produce outputs [tools/Polygraphy/polygraphy/README.md:68-105]. Runners inherit from `BaseRunner` and must implement core execution logic:
* `infer_impl(feed_dict)`: Accepts a dictionary of NumPy input buffers, executes inference, and returns a dictionary of output buffers [tools/Polygraphy/polygraphy/README.md:89-96].
* `get_input_metadata_impl()`: Returns a `TensorMetadata` structure mapping input tensor names to shapes and data types [tools/Polygraphy/polygraphy/README.md:95-96].
* `activate_impl()` and `deactivate_impl()`: Manage heavy resource allocation, such as loading shared libraries or creating TensorRT execution contexts [tools/Polygraphy/polygraphy/README.md:97-102].

Sources: `tools/Polygraphy/polygraphy/README.md:34-105`

---

## Comparator and Accuracy Validation

The `Comparator` coordinates execution across multiple runners using a shared data loader and evaluates numerical discrepancies [tools/Polygraphy/polygraphy/README.md:106-134].

```mermaid
graph TD
    subgraph "Natural Language Space"
        X["Input Data Generator"] -->|DataLoader| Y["Comparator.run(runners)"]
        Y -->|RunResults| Z["Comparator.compare_accuracy()"]
    end
    subgraph "Code Entity Space"
        CA["DataLoader / tools/Polygraphy/polygraphy/comparator/data_loader.py"] --> CB["Comparator.run()"]
        CB --> CC["RunResults (struct.py)"]
        CC --> CD["Comparator.compare_accuracy()"]
    end
```
*Diagram 2: Comparator execution flow and result structure integration.*

Sources: `tools/Polygraphy/polygraphy/README.md:106-134`

---

## Configuration and Constants

Polygraphy maintains runtime configuration parameters via environment variables in `tools/Polygraphy/polygraphy/config.py`. These control internal checks, autoinstall behavior, array swapping, and backend selection:

| Configuration Variable | Environment Variable | Default | Description |
| :--- | :--- | :--- | :--- |
| `INTERNAL_CORRECTNESS_CHECKS` | `POLYGRAPHY_INTERNAL_CORRECTNESS_CHECKS` | `False` | Enables extra internal assertions and validation checks [tools/Polygraphy/polygraphy/config.py:20-26]. |
| `AUTOINSTALL_DEPS` | `POLYGRAPHY_AUTOINSTALL_DEPS` | `False` | Automatically installs missing Python packages at runtime [tools/Polygraphy/polygraphy/config.py:28-32]. |
| `ASK_BEFORE_INSTALL` | `POLYGRAPHY_ASK_BEFORE_INSTALL` | `False` | Prompts user confirmation prior to automatic package installation [tools/Polygraphy/polygraphy/config.py:34-39]. |
| `INSTALL_CMD` | `POLYGRAPHY_INSTALL_CMD` | `python -m pip install` | Command string used when autoinstalling dependencies [tools/Polygraphy/polygraphy/config.py:41-49]. |
| `ARRAY_SWAP_THRESHOLD_MB` | `POLYGRAPHY_ARRAY_SWAP_THRESHOLD_MB` | `-1` | Threshold in MB above which arrays are paged to disk; negative values disable swapping [tools/Polygraphy/polygraphy/config.py:51-59]. |
| `USE_TENSORRT_RTX` | `POLYGRAPHY_USE_TENSORRT_RTX` | `False` | Configures the TensorRT backend to utilize TensorRT-RTX [tools/Polygraphy/polygraphy/config.py:61-65]. |

Sources: `tools/Polygraphy/polygraphy/config.py:1-66`

---

## Logger Subsystem

The global logging framework (`G_LOGGER`) supports hierarchical severities, custom color mappings via the `colored` package, path-based verbosity filtering via `SeverityTrie`, and context-managed indentation and verbosity overrides [tools/Polygraphy/polygraphy/logger/logger.py:45-206].

### Key Classes and Functions
* `Logger`: Manages output formatting, timestamping, line info, and severity filtering ranging from `ULTRA_VERBOSE` (-20) to `CRITICAL` (50) [tools/Polygraphy/polygraphy/logger/logger.py:139-190].
* `SeverityTrie`: Resolves path-specific verbosity overrides relative to the `polygraphy/` package layout [tools/Polygraphy/polygraphy/logger/logger.py:86-137].
* `LoggerIndent`: Context manager that modifies `logger.logging_indent` dynamically [tools/Polygraphy/polygraphy/logger/logger.py:46-58].
* `LoggerVerbosity`: Context manager that temporarily overrides module severity levels [tools/Polygraphy/polygraphy/logger/logger.py:61-73].

Sources: `tools/Polygraphy/polygraphy/logger/logger.py:26-206`

---

## Module Lazy-Import/Export System

To optimize startup latency and handle optional third-party dependencies (such as `tensorrt`, `tensorflow`, and `onnxrt`), Polygraphy implements a lazy-import and export subsystem.
* `lazy_import_trt()`: Defers importing the heavy `tensorrt` Python bindings until an operation in `polygraphy.backend.trt` is explicitly invoked [tools/Polygraphy/polygraphy/backend/trt/util.py:25-34].
* `@mod.export()`: Decorator that explicitly registers public API symbols for clean module namespace exposure.

Sources: `tools/Polygraphy/polygraphy/backend/trt/util.py:24-35`

---

## CUDA and JSON Utilities, Versioning, and Changelog

### CUDA and JSON Utilities
Polygraphy integrates robust helper utilities for runtime CUDA context setup, library path resolution (`_find_cuda_lib_dirs`) [tools/Polygraphy/CHANGELOG.md:119-122], and structured serialization of comparison results and configurations via `polygraphy.json` (`load_json`, `save_json`).

### Versioning and Change Log
The package version is defined in `polygraphy/__init__.py` and tracked across releases in `tools/Polygraphy/CHANGELOG.md` [tools/Polygraphy/CHANGELOG.md:1-133, tools/Polygraphy/polygraphy/__init__.py:1-4]. Recent updates include:
* **v0.53.6**: Added `save_input_blob_path` to `Comparator.run()` for `trtexec` raw binary export compatibility; enforced Python >= 3.8 package metadata [tools/Polygraphy/CHANGELOG.md:6-23].
* **v0.53.5**: Added `graph_optimization_level` to `SessionFromOnnx` for ONNX Runtime optimization tuning [tools/Polygraphy/CHANGELOG.md:25-39].
* **v0.53.0**: Introduced accuracy comparison result serialization and the `polygraphy check accuracy` subtool [tools/Polygraphy/CHANGELOG.md:84-115].

Sources: `tools/Polygraphy/CHANGELOG.md:1-133`, `tools/Polygraphy/polygraphy/__init__.py:1-4`

---

# Page: Polygraphy CLI and Examples

# Polygraphy CLI and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/python/engine_refit_onnx_bidaf/README.md](samples/python/engine_refit_onnx_bidaf/README.md)
- [tools/Polygraphy/Makefile](tools/Polygraphy/Makefile)
- [tools/Polygraphy/README.md](tools/Polygraphy/README.md)
- [tools/Polygraphy/docs/index.rst](tools/Polygraphy/docs/index.rst)
- [tools/Polygraphy/examples/api/02_validating_on_a_dataset/README.md](tools/Polygraphy/examples/api/02_validating_on_a_dataset/README.md)
- [tools/Polygraphy/examples/api/03_interoperating_with_tensorrt/README.md](tools/Polygraphy/examples/api/03_interoperating_with_tensorrt/README.md)
- [tools/Polygraphy/examples/api/05_using_tensorrt_network_api/README.md](tools/Polygraphy/examples/api/05_using_tensorrt_network_api/README.md)
- [tools/Polygraphy/examples/cli/inspect/01_inspecting_a_tensorrt_network/README.md](tools/Polygraphy/examples/cli/inspect/01_inspecting_a_tensorrt_network/README.md)
- [tools/Polygraphy/examples/cli/inspect/02_inspecting_a_tensorrt_engine/README.md](tools/Polygraphy/examples/cli/inspect/02_inspecting_a_tensorrt_engine/README.md)
- [tools/Polygraphy/examples/cli/inspect/03_inspecting_an_onnx_model/README.md](tools/Polygraphy/examples/cli/inspect/03_inspecting_an_onnx_model/README.md)
- [tools/Polygraphy/examples/cli/run/01_comparing_frameworks/README.md](tools/Polygraphy/examples/cli/run/01_comparing_frameworks/README.md)
- [tools/Polygraphy/polygraphy/backend/tf/README.md](tools/Polygraphy/polygraphy/backend/tf/README.md)
- [tools/Polygraphy/polygraphy/backend/tf/requirements.txt](tools/Polygraphy/polygraphy/backend/tf/requirements.txt)
- [tools/Polygraphy/polygraphy/tools/surgeon/README.md](tools/Polygraphy/polygraphy/tools/surgeon/README.md)

</details>



Polygraphy is a deep learning inference prototyping and debugging toolkit designed to assist in running, inspecting, modifying, and debugging models across multiple backends (such as TensorRT, ONNX-Runtime, and TensorFlow) [tools/Polygraphy/README.md:1-35](). This page documents the Polygraphy command-line interface (CLI) subtools (`run`, `inspect`, `surgeon`, `convert`, and `debug`), its modular argument-group framework, the organization of the `examples/` and `how-to/` directories, the documentation build system, and the test suite infrastructure defined in `tools/Polygraphy/Makefile` [tools/Polygraphy/README.md:1-168](), [tools/Polygraphy/Makefile:1-85]().

---

## 1. CLI Subtools Architecture

The Polygraphy CLI is built as a hierarchical command-line application on top of its core Python API [tools/Polygraphy/README.md:15-20](). It exposes distinct subtools tailored for specific tasks.

```mermaid
graph TD
    CLI["polygraphy CLI Entrypoint"] --> Run["run [Tools: RunSubtool]"]
    CLI --> Inspect["inspect [Tools: InspectSubtool]"]
    CLI --> Surgeon["surgeon [Tools: SurgeonSubtool]"]
    CLI --> Convert["convert [Tools: ConvertSubtool]"]
    CLI --> Debug["debug [Tools: DebugSubtool]"]

    Run --> RunBackend["Compare Frameworks & Tensors"]
    Inspect --> InspectModel["Inspect ONNX/TRT Models & Engines"]
    Surgeon --> SurgeonMod["Modify ONNX Graphs (ONNX-GraphSurgeon)"]
    Convert --> ConvertEngine["Build TRT Engines & Quantization"]
    Debug --> DebugTactic["Isolate Faulty Tactics & Reduce Models"]
```
*Figure 1: Architectural mapping of the Polygraphy CLI subtools to underlying execution modules.*

Sources: `tools/Polygraphy/README.md:15-35](), [tools/Polygraphy/polygraphy/tools/surgeon/README.md:1-35]()`

### Core Subtools Overview
- **`run`**: Executes inference across multiple backends (e.g., TensorRT and ONNX-Runtime) and compares outputs using customizable tolerances (`--atol`, `--rtol`) and statistical metrics (`--check-error-stat`) [tools/Polygraphy/examples/cli/run/01_comparing_frameworks/README.md:1-164](). It supports inspecting per-layer intermediate tensors via wildcard matching (`--trt-outputs`, `--onnx-outputs`) or op types [tools/Polygraphy/examples/cli/run/01_comparing_frameworks/README.md:111-147]().
- **`inspect`**: Displays structural information about ONNX models, TensorRT networks, and serialized TensorRT plan files (`.engine`) [tools/Polygraphy/examples/cli/inspect/01_inspecting_a_tensorrt_network/README.md:1-35](), [tools/Polygraphy/examples/cli/inspect/02_inspecting_a_tensorrt_engine/README.md:1-62](). It supports text-based output (`--show layers attrs weights`) as well as an interactive web-based DAG visualization tool (`--visual`) that starts a local HTTP server [tools/Polygraphy/examples/cli/inspect/01_inspecting_a_tensorrt_network/README.md:39-54](), [tools/Polygraphy/examples/cli/inspect/03_inspecting_an_onnx_model/README.md:40-57]().
- **`surgeon`**: Wraps [ONNX-GraphSurgeon](https://github.com/NVIDIA/TensorRT/tree/main/tools/onnx-graphsurgeon) to modify ONNX models on the command line [tools/Polygraphy/polygraphy/tools/surgeon/README.md:1-14](). Subcommands include `extract` (subgraph extraction and dynamic shape adjustments), `sanitize` (constant folding and dead-node elimination), `insert` (node insertion), `prune` (2:4 structured sparsity injection), `weight-strip`, and `weight-reconstruct` [tools/Polygraphy/polygraphy/tools/surgeon/README.md:17-34]().
- **`convert`**: Converts models from alternative formats (such as ONNX) into TensorRT engines, facilitating post-training quantization (PTQ) and INT8 calibration workflows [tools/Polygraphy/README.md:25-26]().
- **`debug`**: Isolates flaky TensorRT tactics and assists in automatically bisecting or reducing failing ONNX models [tools/Polygraphy/README.md:32-33]().

Sources: `tools/Polygraphy/README.md:15-35](), [tools/Polygraphy/polygraphy/tools/surgeon/README.md:1-35]()`

---

## 2. Argument-Group Framework

Polygraphy uses a modular argument-group framework to compose CLI parsers. Instead of defining arguments monolithically, each backend, loader, runner, and comparator exposes reusable argument groups that can be mixed and matched across different subtools.

```mermaid
graph LR
    Subtool["Polygraphy Subtool Parser"] --> BaseArgs["Base Arguments"]
    Subtool --> LoaderArgs["Model Loader Options"]
    Subtool --> RunnerArgs["Backend Runner Options"]
    Subtool --> CompArgs["Comparator Options"]

    LoaderArgs --> TrtLoader["TensorRT Network Loader"]
    LoaderArgs --> OnnxLoader["ONNX Model Loader"]
    RunnerArgs --> TrtRunner["TrtRunner Options"]
    RunnerArgs --> OrtRunner["OnnxRuntimeRunner Options"]
    CompArgs --> Tolerances["Atol / Rtol / Metrics"]
```
*Figure 2: Composition flow of the Polygraphy argument-group framework.*

Sources: `tools/Polygraphy/README.md:15-20](), [tools/Polygraphy/examples/cli/run/01_comparing_frameworks/README.md:1-109]()`

- **Loaders**: Encapsulate how models are loaded from disk or constructed programmatically (e.g., parsing ONNX files, importing custom Python network definition scripts).
- **Runners**: Configure execution parameters for specific backends, such as optimization profiles (`--trt-min-shapes`, `--trt-opt-shapes`, `--trt-max-shapes`), precision flags (`--tf32`, `--fp16`, `--int8`), and workspace sizes [tools/Polygraphy/examples/cli/inspect/02_inspecting_a_tensorrt_engine/README.md:12-19](), [tools/Polygraphy/examples/cli/run/01_comparing_frameworks/README.md:48-57]().
- **Comparators**: Define numerical comparison criteria, including absolute/relative tolerances (`--atol`, `--rtol`) and error statistics (`--check-error-stat elemwise|mean|median|max`) [tools/Polygraphy/examples/cli/run/01_comparing_frameworks/README.md:64-79]().

Sources: `tools/Polygraphy/README.md:15-20](), [tools/Polygraphy/examples/cli/run/01_comparing_frameworks/README.md:1-109]()`

---

## 3. Examples and How-To Guides

Polygraphy provides a comprehensive collection of self-contained examples and how-to guides demonstrating both the Python API and the CLI toolkit [tools/Polygraphy/README.md:150-164]().

- **`examples/cli/`**: Contains shell scripts and walkthroughs for running multi-backend comparisons [tools/Polygraphy/examples/cli/run/01_comparing_frameworks/README.md:1-27](), inspecting networks/engines [tools/Polygraphy/examples/cli/inspect/01_inspecting_a_tensorrt_network/README.md:1-17](), [tools/Polygraphy/examples/cli/inspect/02_inspecting_a_tensorrt_engine/README.md:10-29](), performing graph surgery, and debugging execution errors [tools/Polygraphy/README.md:21-34]().
- **`examples/api/`**: Demonstrates programmatic usage of Polygraphy classes, such as interoperating directly with TensorRT Python bindings, defining networks manually using decorators, and validating models on custom datasets [tools/Polygraphy/examples/api/05_using_tensorrt_network_api/README.md:1-31]().
- **Dependency Management**: Polygraphy maintains minimal hard dependencies. It features an optional autoinstall mechanism controlled via the `POLYGRAPHY_AUTOINSTALL_DEPS` environment variable, or individual backend requirements files located under backend directories (e.g., `tools/Polygraphy/polygraphy/backend/tf/requirements.txt`) [tools/Polygraphy/README.md:104-135](), [tools/Polygraphy/polygraphy/backend/tf/requirements.txt:1]().

Sources: `tools/Polygraphy/README.md:104-164](), [tools/Polygraphy/polygraphy/backend/tf/requirements.txt:1]()`

---

## 4. Test Suite and Documentation Build

The Polygraphy test suite and documentation build system are orchestrated via `tools/Polygraphy/Makefile` [tools/Polygraphy/Makefile:1-85]().

### Makefile Target Specifications
The primary targets defined in `tools/Polygraphy/Makefile` include:
- **`test`**: Executes the test suite using `pytest`. It enforces internal correctness checks (`POLYGRAPHY_INTERNAL_CORRECTNESS_CHECKS=1`) and lazy CUDA module loading (`CUDA_MODULE_LOADING=LAZY`) [tools/Polygraphy/Makefile:39-45](). It splits tests into serial execution (`-m "serial"`) and parallel execution across multiple CPU cores using `pytest-xdist` (`-n $(NPROC)`) [tools/Polygraphy/Makefile:43-45]().
- **`test_multigpu`**: Runs tests marked with the `multigpu` tag using `mpirun` and `NCCL` initialization [tools/Polygraphy/Makefile:50-57]().
- **`docs`**: Builds Sphinx documentation from `tools/Polygraphy/docs/index.rst` [tools/Polygraphy/docs/index.rst:1-49]() into HTML format inside `build/docs/` using parallel jobs (`-j $(NPROC)`) and treating warnings as errors (`-W`) [tools/Polygraphy/Makefile:83-85]().
- **`install`**: Builds a Python wheel using `python3 -m build --wheel` and performs a force-reinstall [tools/Polygraphy/Makefile:68-81]().

Sources: `tools/Polygraphy/Makefile:1-86](), [tools/Polygraphy/docs/index.rst:1-49]()`

---

# Page: Polygraphy trtexec Extension

# Polygraphy trtexec Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/trtexec/README.md](samples/trtexec/README.md)
- [tools/polygraphy-extension-trtexec/CHANGELOG.md](tools/polygraphy-extension-trtexec/CHANGELOG.md)
- [tools/polygraphy-extension-trtexec/polygraphy_trtexec/__init__.py](tools/polygraphy-extension-trtexec/polygraphy_trtexec/__init__.py)
- [tools/polygraphy-extension-trtexec/polygraphy_trtexec/args/runner.py](tools/polygraphy-extension-trtexec/polygraphy_trtexec/args/runner.py)
- [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py](tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py)
- [tools/polygraphy-extension-trtexec/setup.py](tools/polygraphy-extension-trtexec/setup.py)
- [tools/polygraphy-extension-trtexec/tests/requirements.txt](tools/polygraphy-extension-trtexec/tests/requirements.txt)
- [tools/polygraphy-extension-trtexec/tests/test_runner_args.py](tools/polygraphy-extension-trtexec/tests/test_runner_args.py)
- [tools/polygraphy-extension-trtexec/tests/test_trtexec.py](tools/polygraphy-extension-trtexec/tests/test_trtexec.py)

</details>



The `tools/polygraphy-extension-trtexec` package integrates TensorRT's native command-line benchmarking and engine generation utility (`trtexec`) into the Polygraphy framework. It defines `TrtexecRunner`, a backend runner that executes ONNX models or serialized engines by invoking the external `trtexec` binary via subprocess, managing tensor serialization, shape configurations, and performance metric extraction.

Sources: `tools/polygraphy-extension-trtexec/setup.py:27-52`(), `tools/polygraphy-extension-trtexec/polygraphy_trtexec/__init__.py:18-18`()

---

## TrtexecRunner Backend Architecture

The core execution logic resides in `TrtexecRunner`, which implements Polygraphy's standard `BaseRunner` interface [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:22-42](). It translates Polygraphy input specifications, profiling shapes, memory configurations, and precision constraints into command-line arguments compatible with the `trtexec` binary.

Helper functions in `tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py` handle shape formatting and performance parsing:
- `convert_shape()`: Maps individual tensor dimensions to `trtexec` format (`name:dim1xdim2`) [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:53-58]().
- `parse_input_shapes()`: Assembles static input shapes [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:60-71]().
- `parse_profile_dicts()`: Constructs dynamic optimization profile parameters (`--minShapes`, `--optShapes`, `--maxShapes`) [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:73-88]().
- `parse_layer_precisions()`: Translates Polygraphy layer precision types (`trt.float32`, `trt.float16`, `trt.int8`, etc.) into `--layerPrecisions` strings [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:90-114]().
- `get_inference_time()`: Scans standard output streams from `trtexec` for `Latency:` indicators to parse performance metrics [tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:116-133]().

### Diagram: TrtexecRunner Execution Flow

```mermaid
graph TD
    A["PolygraphyFramework"] -->|"Passes model_path & options"| B[TrtexecRunner]
    B -->|"parse_input_shapes() / parse_profile_dicts()"| C["CLI Argument Builder"]
    C -->|"Subprocess invocation"| D["trtexec Binary"]
    D -->|"Execution & Profiling"| E["Performance Summary Output"]
    E -->|"get_inference_time()"| F["Extracted Latency Statistics"]
    F --> |"Return Results"| A
```
Sources: `tools/polygraphy-extension-trtexec/polygraphy_trtexec/backend/runner.py:47-171`()

---

## CLI Argument Integration (`TrtexecRunnerArgs`)

The `TrtexecRunnerArgs` class inherits from `BaseRunnerArgs` and registers command-line arguments exposed by Polygraphy's CLI tool [tools/polygraphy-extension-trtexec/polygraphy_trtexec/args/runner.py:17-31](). It hooks into Polygraphy via entry points defined in `setup.py` [tools/polygraphy-extension-trtexec/setup.py:45-49]().

Key configuration options parsed by `TrtexecRunnerArgs` include:
- `--trtexec-path`: Specifies custom filesystem locations for the `trtexec` binary [tools/polygraphy-extension-trtexec/polygraphy_trtexec/args/runner.py:50-54]().
- `--use-cuda-graph`: Enables CUDA graph capture for engine execution [tools/polygraphy-extension-trtexec/polygraphy_trtexec/args/runner.py:56-61]().
- `--avg-runs`, `--duration`, `--trtexec-iterations`, `--trtexec-warmup`: Controls performance benchmarking parameters [tools/polygraphy-extension-trtexec/polygraphy_trtexec/args/runner.py:63-82]().
- `--streams`, `--device`, `--expose-dma`, `--no-data-transfers`: Manages execution concurrency and data transfer behaviors [tools/polygraphy-extension-trtexec/polygraphy_trtexec/args/runner.py:84-124]().
- `--trtexec-export-times`, `--trtexec-export-output`, `--trtexec-export-profile`, `--trtexec-export-layer-info`: Triggers artifact exports from `trtexec` [tools/polygraphy-extension-trtexec/polygraphy_trtexec/args/runner.py:140-162]().

### Diagram: Argument Group Registration

```mermaid
graph TD
    A["setup.py"] -->|"polygraphy.run.plugins entry point"| B["polygraphy_trtexec.export:export_argument_groups"]
    B --> C[TrtexecRunnerArgs]
    C -->|"Inherits BaseRunnerArgs"| D["Polygraphy CLI Parser"]
    D -->|"Parses args"| E["TrtexecRunner Initialization"]
```
Sources: `tools/polygraphy-extension-trtexec/setup.py:45-49`(), `tools/polygraphy-extension-trtexec/polygraphy_trtexec/args/runner.py:17-44`()

---

## Packaging, Dependencies, and Test Suite

The extension is packaged as a standalone setuptools-compatible Python module [tools/polygraphy-extension-trtexec/setup.py:27-52](). It depends on `polygraphy>=0.49.0` [tools/polygraphy-extension-trtexec/setup.py:41-43]() and requires support utilities defined in `tests/requirements.txt` (`pytest`, `onnx`, `onnxruntime`, etc.) [tools/polygraphy-extension-trtexec/tests/requirements.txt:1-7]().

The test suite validates correct parameter translation, shape handling, and execution accuracy:
- `TestModelEngine` (`tests/test_trtexec.py`): Validates ONNX model loading, engine serialization (`--save-engine`), and engine re-loading via `trtexec` [tools/polygraphy-extension-trtexec/tests/test_trtexec.py:24-35]().
- `TestProfileShapes` (`tests/test_trtexec.py`): Checks shape parameter mapping for dynamic inputs (`--input-shapes`, `--trt-min-shapes`, `--trt-opt-shapes`, `--trt-max-shapes`) [tools/polygraphy-extension-trtexec/tests/test_trtexec.py:36-60]().
- `TestParameterMapping` (`tests/test_trtexec.py`): Verifies boolean and keyword flags (precision flags like `--fp16`, `--int8`, `--tf32`, streaming, memory limits) [tools/polygraphy-extension-trtexec/tests/test_trtexec.py:61-76]().
- `TestAccuracyComparision` (`tests/test_trtexec.py`): Compares numerical outputs between `trtexec` and native TensorRT (`--trt`) or ONNX Runtime (`--onnxrt`) runners [tools/polygraphy-extension-trtexec/tests/test_trtexec.py:78-85]().
- `TestTrtexecRunnerArgs` (`tests/test_runner_args.py`): Parametrizes and asserts CLI argument parsing behavior against script generation routines [tools/polygraphy-extension-trtexec/tests/test_runner_args.py:33-160]().

Sources: `tools/polygraphy-extension-trtexec/setup.py:27-52`(), `tools/polygraphy-extension-trtexec/tests/requirements.txt:1-8`(), `tools/polygraphy-extension-trtexec/tests/test_trtexec.py:24-86`(), `tools/polygraphy-extension-trtexec/tests/test_runner_args.py:33-44`()

---

# Page: Repository Infrastructure

# Repository Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [LICENSE](LICENSE)
- [parsers/common/ieee_half.h](parsers/common/ieee_half.h)
- [samples/common/half.h](samples/common/half.h)
- [third_party/ieee/half.h](third_party/ieee/half.h)

</details>



## Purpose and Scope

This page provides a high-level overview of the project governance, CI automation workflows, issue management policies, licensing, and repository administration structures governing the TensorRT open-source codebase. 

For detailed technical specifications, exact workflow step definitions, and deep dives into individual automation scripts, refer to the child pages:
- [CI Workflows and Issue Management](#9.1)
- [Licensing, Third-Party Code and Roadmap](#9.2)

---

## 9.1 CI Workflows and Issue Management

The repository relies on automated GitHub Actions and community management templates to maintain code quality, triage bug reports, and route code reviews to appropriate maintainers. Default code ownership and review responsibilities are enforced globally via configuration rules defined in `[.github/CODEOWNERS:4-4]`.

```mermaid
graph TD
    PR["PullRequestEvent"] --> BlossomCI["blossom-ci Workflow"]
    PR --> LabelIssue["label_issue Workflow"]
    Issue["IssueEvent"] --> BugTemplate["Bug Report Template"]
    PR --> CodeOwners["Code Ownership Routing [.github/CODEOWNERS:4-4]"]

    style PR fill:none,stroke:#000,stroke-width:1px
    style BlossomCI fill:none,stroke:#000,stroke-width:1px
    style LabelIssue fill:none,stroke:#000,stroke-width:1px
    style Issue fill:none,stroke:#000,stroke-width:1px
    style BugTemplate fill:none,stroke:#000,stroke-width:1px
    style CodeOwners fill:none,stroke:#000,stroke-width:1px
```

For complete documentation on pipeline triggers, container image build setups (`docker-image`), and template configurations, see [CI Workflows and Issue Management](#9.1).

Sources: `[.github/CODEOWNERS:4-4]()`

---

## 9.2 Licensing, Third-Party Code and Roadmap

TensorRT is made available under the Apache License Version 2.0, permitting wide commercial and research usage, modification, and redistribution under specific attribution terms (`[LICENSE:1-126]()`). The repository includes select third-party components, such as the IEEE 754-based half-precision floating-point library (`[third_party/ieee/half.h:1-170]()`, `[samples/common/half.h:1-35]()`, `[parsers/common/ieee_half.h:1-170]()`), which manage half-precision conversions across parsers and test samples.

```mermaid
graph TD
    Root["TensorRT OSS Repository"] --> ApacheLicense["Apache License 2.0 [LICENSE:1-126]"]
    Root --> ThirdParty["Third-Party Code"]
    ThirdParty --> IEEEHalf["IEEE Half-Precision Library [third_party/ieee/half.h:1-170]"]
    ThirdParty --> SamplesHalf["Samples Half Header [samples/common/half.h:1-35]"]
    ThirdParty --> ParsersHalf["Parsers Half Header [parsers/common/ieee_half.h:1-170]"]

    style Root fill:none,stroke:#000,stroke-width:1px
    style ApacheLicense fill:none,stroke:#000,stroke-width:1px
    style ThirdParty fill:none,stroke:#000,stroke-width:1px
    style IEEEHalf fill:none,stroke:#000,stroke-width:1px
    style SamplesHalf fill:none,stroke:#000,stroke-width:1px
    style ParsersHalf fill:none,stroke:#000,stroke-width:1px
```

For further details regarding submodule dependencies, copyright notices, third-party attribution policies, and roadmap documentation, see [Licensing, Third-Party Code and Roadmap](#9.2).

Sources: `[LICENSE:1-126]()`, `[third_party/ieee/half.h:1-170]()`, `[samples/common/half.h:1-35]()`, `[parsers/common/ieee_half.h:1-170]()`

---

# Page: CI Workflows and Issue Management

# CI Workflows and Issue Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/workflows/blossom-ci.yml](.github/workflows/blossom-ci.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/label_issue.yml](.github/workflows/label_issue.yml)
- [cmake/toolchains/cmake_aarch64_cross.toolchain](cmake/toolchains/cmake_aarch64_cross.toolchain)

</details>



This page documents the repository automation infrastructure configured under `.github/`, including continuous integration (CI) workflows, Docker build pipelines, issue labeling agents, bug report templates, and code ownership routing. 

---

## 1. GitHub Workflows and CI Automation

The repository leverages GitHub Actions for continuous integration, image building, and automated triage. These workflows are located in `.github/workflows/`.

### Blossom-CI Hybrid Infrastructure
The `Blossom-CI` workflow (`.github/workflows/blossom-ci.yml:1-101`) triggers hybrid CI jobs combining GitHub-hosted runners and self-hosted secure infrastructure (referred to as `blossom`) [.github/workflows/blossom-ci.yml:18-34]. 

It supports two main entry points:
1. **Issue Comments**: Triggered when an authorized member comments `/blossom-ci` on a pull request [.github/workflows/blossom-ci.yml:21-22, 38-48].
2. **Workflow Dispatch**: Manual execution via GitHub UI with optional platform and argument inputs [.github/workflows/blossom-ci.yml:23-30].

The execution pipeline consists of four sequential jobs:
- `Authorization`: Runs on the `blossom` runner to verify that the actor commenting is in the whitelist of authorized reviewers (`rajeevsrao`, `kevinch-nv`, `ttyio`, `zerollzeng`, `nvpohanh`, `poweiw`) [.github/workflows/blossom-ci.yml:32-56].
- `Vulnerability-scan`: Runs on `ubuntu-latest` using `actions/checkout@v2` and the `NVIDIA/blossom-action@main` composite action to check repository code and submodules [.github/workflows/blossom-ci.yml:57-77].
- `Job-trigger`: Dispatches the actual CI job onto the internal CI server (`CI_SERVER`) via `blossom-ci` script execution [.github/workflows/blossom-ci.yml:78-89].
- `Upload-Log`: Handles post-processing log collection for workflow dispatches [.github/workflows/blossom-ci.yml:90-101].

### Docker Image CI
The `Docker Image CI` workflow (`.github/workflows/docker-image.yml:1-20`) ensures containerized build integrity on pushes and pull requests to the `main` branch [.github/workflows/docker-image.yml:1-7]. It checks out the repository and executes a Docker build using `docker/ubuntu-20.04.Dockerfile` with UID and GID mapping set to `1000` [.github/workflows/docker-image.yml:11-19].

### Automated Issue Labeling
The `Label New Issues` workflow (`.github/workflows/label_issue.yml:1-47`) runs automatically whenever a new issue is opened (`issues: types: [opened]`) [.github/workflows/label_issue.yml:1-5]. It checks out the private action repository `NVIDIA/goggles_action` at reference `v1.3.0` and invokes the LLM labeling step (`llm_label`) [.github/workflows/label_issue.yml:15-23]. The Large Language Model processes the issue title and body against a system prompt to assign the single most appropriate categorical label while excluding administrative tags like `Investigating` or `stale` [.github/workflows/label_issue.yml:39-47].

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Issue / PR Event Space"]
        A["User Comment '/blossom-ci'"] --> B["Authorization Job"]
        C["New GitHub Issue"] --> D["Label New Issues Workflow"]
    end

    subgraph CodeEntitySpace ["GitHub Actions Workflow Code Entities"]
        B --> E[".github/workflows/blossom-ci.yml:32"]
        E --> F[".github/workflows/blossom-ci.yml:57"]
        F --> G[".github/workflows/blossom-ci.yml:78"]
        D --> H[".github/workflows/label_issue.yml:12"]
        H --> I[".github/workflows/label_issue.yml:23"]
    end

    style NaturalLanguageSpace fill:none,stroke:black,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:black,stroke-width:2px
```

*Sources: [.github/workflows/blossom-ci.yml:1-100](), [.github/workflows/docker-image.yml:1-18](), [.github/workflows/label_issue.yml:1-46]()*

---

## 2. Issue Management and Bug Reporting Template

To standardize issue triage, the repository provides a structured bug report template located at `.github/ISSUE_TEMPLATE/bug_report.md:1-68`. 

The template guides users to supply critical environment metrics and reproduction details required by developers to diagnose failures:

| Section | Target Fields | Purpose |
| :--- | :--- | :--- |
| **Description** | Title, Summary | Clear 2-3 line error description and failure context [.github/ISSUE_TEMPLATE/bug_report.md:4-16] |
| **Environment** | TensorRT Version, GPU, Driver, CUDA, cuDNN, OS, Python/TF/PyTorch versions, Baremetal/Container | Hardware and software stack fingerprint [.github/ISSUE_TEMPLATE/bug_report.md:19-43] |
| **Relevant Files** | Model link | Links to reproducible models, weights, or scripts [.github/ISSUE_TEMPLATE/bug_report.md:45-50] |
| **Steps To Reproduce** | Commands/scripts, Latest release check, Framework comparison (`polygraphy run`) | Minimal reproducible examples and fallback validations [.github/ISSUE_TEMPLATE/bug_report.md:52-67] |

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Bug Report Submission"]
        TR["User Fills Issue Template"] --> TRT["Description Section"]
        TR --> ENV["Environment Specification"]
        TR --> REP["Steps To Reproduce"]
    end

    subgraph CodeEntitySpace ["Markdown Template Entities"]
        TRT --> E1[".github/ISSUE_TEMPLATE/bug_report.md:10"]
        ENV --> E2[".github/ISSUE_TEMPLATE/bug_report.md:19"]
        REP --> E3[".github/ISSUE_TEMPLATE/bug_report.md:52"]
    end

    style NaturalLanguageSpace fill:none,stroke:black,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:black,stroke-width:2px
```

*Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-68]*

---

## 3. Repository Governance and Code Ownership

Code ownership and automated review routing are governed by the `.github/CODEOWNERS` file [.github/CODEOWNERS:1-5]. 

The configuration assigns default code review responsibilities across the entire repository to the TensorRT developer team group:

```text
* @NVIDIA/trt-devs
```

*Sources: [.github/CODEOWNERS:1-5]*

---

# Page: Licensing, Third-Party Code and Roadmap

# Licensing, Third-Party Code and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [documents/tensorrt_roadmap_2025q1.pdf](documents/tensorrt_roadmap_2025q1.pdf)
- [documents/tensorrt_roadmap_2026q1.pdf](documents/tensorrt_roadmap_2026q1.pdf)
- [parsers/common/ieee_half.h](parsers/common/ieee_half.h)
- [samples/common/half.h](samples/common/half.h)
- [third_party/ieee/half.h](third_party/ieee/half.h)

</details>



## Purpose and Scope

This page documents project governance, licensing terms, third-party software integrations, Git submodule dependencies, and official product roadmaps provided within the TensorRT open-source repository. Understanding these components is essential for commercial compliance, build-system dependency management, and tracking upcoming feature tracks across TensorRT releases.

---

## 9.2.1 Licensing Structure

The TensorRT open-source codebase is made available under the **Apache License, Version 2.0** [LICENSE:2-4](). This permissive license grants users a worldwide, royalty-free, non-exclusive copyright and patent license to use, reproduce, modify, and distribute the software and its derivative works, subject to preserving copyright notices and providing a copy of the license [LICENSE:67-126]().

Key licensing attributes across the repository include:
- **SPDX Identifiers**: Source files incorporate standard header markers such as `SPDX-License-Identifier: Apache-2.0` [samples/common/half.h:19-20]().
- **Contributions**: Submissions are governed under contributor agreements ensuring patent and copyright grants to NVIDIA CORPORATION & AFFILIATES.

```mermaid
graph TD
    Root["TensorRT OSS Root"] --> License["LICENSE (Apache 2.0)"]
    Root --> Headers["Source Code Headers (SPDX-License-Identifier: Apache-2.0)"]
    Root --> Notice["NOTICE File & Attribution"]
    
    License --> Terms["Copyright & Patent Grants"]
    Headers --> Compliance["Build & Runtime Compliance"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Licensing and Compliance Governance Structure.*

**Sources:** [LICENSE:1-126](), [samples/common/half.h:1-33]()

---

## 9.2.2 Third-Party IEEE Half-Precision Code

TensorRT integrates a robust half-precision floating-point library (`half`) originally authored by Christian Rau [third_party/ieee/half.h:1-21](). This library provides full IEEE 754-based `half` precision data types and mathematical operator overloads.

### Integration Paths and Rounding Behavior
The half-precision code is embedded across multiple paths in the repository:
- `third_party/ieee/half.h`: Primary repository source for IEEE 754 half-precision support [third_party/ieee/half.h:1-35]().
- `samples/common/half.h`: Shared sample utility header [samples/common/half.h:1-40]().
- `parsers/common/ieee_half.h`: Parser-specific half-precision definitions [parsers/common/ieee_half.h:1-35]().

> **Note on Rounding**: The library defaults to `HALF_ROUND_TIES_TO_EVEN=0` (rounding ties away from zero). Certain parsers (such as `parsers/onnxOpenSource/half.h`) define `HALF_ROUND_TIES_TO_EVEN=1` prior to header inclusion to strictly adhere to IEEE-conformant round-to-nearest-even semantics [samples/common/half.h:37-39]().

```mermaid
graph TD
    Subdir["third_party/ieee/half.h"] --> CoreHalf["Christian Rau Half Library v1.12.0"]
    CoreHalf --> SampleHalf["samples/common/half.h"]
    CoreHalf --> ParserHalf["parsers/common/ieee_half.h"]
    
    CoreHalf --> RoundingOpt["HALF_ROUND_TIES_TO_EVEN Config"]
    RoundingOpt --> DefaultMode["Ties Away From Zero (Default)"]
    RoundingOpt --> IEEE_Mode["Round-To-Nearest-Even (Parser Opt-in)"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Third-Party Half-Precision Library Architecture and Integration.*

**Sources:** [third_party/ieee/half.h:1-35](), [samples/common/half.h:1-40](), [parsers/common/ieee_half.h:1-35]()

---

## 9.2.3 Submodule Dependencies

The repository manages external dependencies using Git submodules configured in `.gitmodules` [.gitmodules:1-12](). These submodules pin specific stable branches required for parsing, graph compilation, and primitive operations.

| Submodule Path | Repository URL | Branch / Version | Role |
| --- | --- | --- | --- |
| `third_party/protobuf` | `https://github.com/protocolbuffers/protobuf.git` [.gitmodules:1-3]() | `3.20.x` [.gitmodules:4]() | Protocol buffer serialization support |
| `third_party/cub` | `https://github.com/NVlabs/cub.git` [.gitmodules:5-7]() | `1.8.0` [.gitmodules:8]() | CUDA block-level primitive algorithms |
| `parsers/onnx` | `https://github.com/onnx/onnx-tensorrt.git` [.gitmodules:9-11]() | `release/10.7-GA` [.gitmodules:12]() | ONNX-to-TensorRT parser backend |

```mermaid
graph LR
    GitModules[".gitmodules"] --> Protobuf["third_party/protobuf (branch: 3.20.x)"]
    GitModules --> CUB["third_party/cub (branch: 1.8.0)"]
    GitModules --> OnnxParser["parsers/onnx (branch: release/10.7-GA)"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Git Submodule Dependency Layout.*

**Sources:** [.gitmodules:1-12]()

---

## 9.2.4 Published Product Roadmaps

TensorRT publishes periodic product roadmaps in PDF format within the `documents/` directory. These documents detail future milestones, hardware enablement targets, API evolution, and optimization features.

- `documents/tensorrt_roadmap_2025q1.pdf`: Outlines 2025 Q1 strategic goals, transformer optimizations, and safety runtime milestones [documents/tensorrt_roadmap_2025q1.pdf:1-148]().
- `documents/tensorrt_roadmap_2026q1.pdf`: Outlines 2026 Q1 forward-looking architectural roadmaps, advanced quantization, and execution provider integrations [documents/tensorrt_roadmap_2026q1.pdf:1-36]().

```mermaid
graph TD
    DocRoot["documents/ Directory"] --> Roadmap2025["tensorrt_roadmap_2025q1.pdf"]
    DocRoot --> Roadmap2026["tensorrt_roadmap_2026q1.pdf"]
    
    Roadmap2025 --> Milestone2025["2025 Q1 Strategic Targets & Safety Milestones"]
    Roadmap2026 --> Milestone2026["2026 Q1 Advanced Quantization & Execution Pipelines"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 4: Product Roadmap Artifact Hierarchy.*

**Sources:** [documents/tensorrt_roadmap_2025q1.pdf:1-148](), [documents/tensorrt_roadmap_2026q1.pdf:1-36]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VERSION](VERSION)
- [cmake/toolchains/cmake_qnx.toolchain](cmake/toolchains/cmake_qnx.toolchain)
- [cmake/toolchains/cmake_qnx_safe.toolchain](cmake/toolchains/cmake_qnx_safe.toolchain)
- [docker/rockylinux8.Dockerfile](docker/rockylinux8.Dockerfile)
- [docker/rockylinux9.Dockerfile](docker/rockylinux9.Dockerfile)
- [docker/ubuntu-22.04.Dockerfile](docker/ubuntu-22.04.Dockerfile)
- [docker/ubuntu-24.04-aarch64.Dockerfile](docker/ubuntu-24.04-aarch64.Dockerfile)
- [docker/ubuntu-24.04.Dockerfile](docker/ubuntu-24.04.Dockerfile)
- [docker/ubuntu-cross-aarch64.Dockerfile](docker/ubuntu-cross-aarch64.Dockerfile)
- [include/NvInfer.h](include/NvInfer.h)
- [include/NvInferImpl.h](include/NvInferImpl.h)
- [include/NvInferLegacyDims.h](include/NvInferLegacyDims.h)
- [include/NvInferPlugin.h](include/NvInferPlugin.h)
- [include/NvInferPluginUtils.h](include/NvInferPluginUtils.h)
- [include/NvInferRuntime.h](include/NvInferRuntime.h)
- [include/NvInferRuntimeCommon.h](include/NvInferRuntimeCommon.h)
- [include/NvInferRuntimePlugin.h](include/NvInferRuntimePlugin.h)
- [include/NvInferVersion.h](include/NvInferVersion.h)
- [plugin/README.md](plugin/README.md)
- [plugin/multiscaleDeformableAttnPlugin/CMakeLists.txt](plugin/multiscaleDeformableAttnPlugin/CMakeLists.txt)
- [plugin/multiscaleDeformableAttnPlugin/README.md](plugin/multiscaleDeformableAttnPlugin/README.md)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.cu](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.cu)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.h](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.h)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh)
- [samples/CMakeLists.txt](samples/CMakeLists.txt)
- [samples/common/CMakeLists.txt](samples/common/CMakeLists.txt)
- [samples/sampleCudla/CMakeLists.txt](samples/sampleCudla/CMakeLists.txt)
- [samples/trtSafeExec/trtSafeExec.cpp](samples/trtSafeExec/trtSafeExec.cpp)
- [samples/trtexec/trtexec.cpp](samples/trtexec/trtexec.cpp)
- [tools/onnx-graphsurgeon/CHANGELOG.md](tools/onnx-graphsurgeon/CHANGELOG.md)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py)
- [tools/onnx-graphsurgeon/tests/ir/test_graph.py](tools/onnx-graphsurgeon/tests/ir/test_graph.py)
- [tools/onnx-graphsurgeon/tests/test_api.py](tools/onnx-graphsurgeon/tests/test_api.py)
- [tools/onnx-graphsurgeon/tests/test_importers.py](tools/onnx-graphsurgeon/tests/test_importers.py)
- [tools/onnx-graphsurgeon/tests/test_ir.py](tools/onnx-graphsurgeon/tests/test_ir.py)

</details>



## Purpose and Scope

This page provides a comprehensive technical glossary of codebase-specific terms, architectural abstractions, core C++ classes, Python toolkits, and hardware concepts used across the NVIDIA TensorRT Open Source Software (OSS) repository and General Availability (GA) runtime ecosystem. Each entry defines the theoretical concept, its architectural role, and maps it directly to the corresponding source code entities, namespaces, or build configurations.

---

## 1. General & Build Concepts

### TensorRT GA vs OSS
* **TensorRT GA (General Availability)**: The complete, precompiled enterprise binary release of the TensorRT inference engine distributed through NVIDIA developer channels. It contains the proprietary core runtime libraries (`libnvinfer.so`), parsers, and proprietary optimization heuristics.
* **TensorRT OSS**: The open-source companion repository (`https://github.com/NVIDIA/TensorRT`) providing source code for TensorRT plugins, ONNX and safety parsers, sample applications, Python bindings, and tooling (Polygraphy, ONNX GraphSurgeon). OSS components are built alongside or linked against the TensorRT GA headers and runtime libraries.
* **Sources**: `README.md:14-17()`, `CMakeLists.txt:100-114()`

### Strongly Typed Network
* **Definition**: A strict network definition discipline introduced in TensorRT 10.x/11.x where every tensor, layer parameter, and weight must be explicitly assigned a non-default data type (`DataType`). Weakly-typed networks (which relied heavily on automatic precision casting or implicit defaults) have been completely removed. Strong typing ensures deterministic precision boundaries, especially when mixing FP32, FP16, BF16, INT8, and INT4 types.
* **Sources**: `README.md:5-9()`

### Engine Capability (`EngineCapability`)
* **Definition**: An enumeration specifying the operational target constraints of an engine during the builder phase. Controls whether an engine targets standard desktop/server GPUs, safety-certified runtimes (`kSAFETY`), or Direct Learning Accelerators (`kDLA`).
* **Sources**: `CHANGELOG.md:103-103()`, `include/NvInfer.h:1-50()`

### SM Architectures (`CMAKE_CUDA_ARCHITECTURES`)
* **Definition**: Target Streaming Multiprocessor (SM) architectures for CUDA compilation. TensorRT builds PTX and SASS code tailored to specific NVIDIA GPU compute capabilities (e.g., SM 75 for Turing, SM 80/86/89 for Ampere/Ada Lovelace, SM 90 for Hopper, and SM 100/120/110 for Blackwell/Thor).
* **Sources**: `CMakeLists.txt:24-30()`, `CMakeLists.txt:92-97()`

### Safe Runtime (`trtSafeExec`)
* **Definition**: A hardened, deterministic execution runtime designed for automotive and safety-critical environments (ISO 26262 ASIL-D). Uses safety-certified allocators (`nvinfer_safe_shared`), static memory graphs, and disallows dynamic runtime re-allocations.
* **Sources**: `CHANGELOG.md:90-91()`, `CMakeLists.txt:140-143()`

### trtexec Build Route (`--helpBuildRoute`)
* **Definition**: A diagnostic and benchmarking feature in `trtexec` that inspects, tunes, and replays engine build phases. It allows developers to capture the exact optimization sequence, timing cache states, and layer builder choices as parent/child execution profiles.
* **Sources**: `CHANGELOG.md:49-49()`, `samples/trtexec/trtexec.cpp:1-50()`

---

Diagram: System-to-Code Mapping for Build & Runtime Infrastructure
```mermaid
graph TD
    A["TensorRTGA_Binary"] -->|Links| B["nvinfer1::IRuntime"]
    C["TensorRTOSS_Source"] -->|Builds| D["trt_plugins"]
    C -->|Builds| E["nvonnxparser"]
    F["SafeRuntime_Target"] -->|Enforces| G["nvinfer_safe_shared"]
    H["trtexecTool"] -->|Executes| I["trtexecMain"]

    subgraph "Code Entity Space"
        B
        D
        E
        G
        I
    end

    subgraph "Natural Language Space"
        A
        C
        F
        H
    end
```
*Sources: `README.md:14-17()`, `CMakeLists.txt:127-147()`, `samples/trtexec/trtexec.cpp:1-50()`*

---

## 2. Core API & Network Concepts

### `nvinfer1` Namespace
* **Definition**: The primary C++ namespace encapsulating all public interfaces of the TensorRT inference library, including network definition (`INetworkDefinition`), builders (`IBuilder`), execution contexts (`IExecutionContext`), and serialization primitives.
* **Sources**: `include/NvInferVersion.h:20-45()`, `include/NvInfer.h:1-50()`

### Explicit Quantization / QDQ
* **Definition**: A model quantization paradigm where quantization parameters (scale and zero-point) are explicitly represented in the network graph using `QuantizeLinear` and `DequantizeLinear` (QDQ) nodes. Implicit quantization modes have been removed. TensorRT parses QDQ nodes to fuse them directly into kernel execution descriptors (e.g., INT8/FP8 GEMMs).
* **Sources**: `README.md:5-10()`, `tools/onnx-graphsurgeon/tests/ir/test_graph.py:149-170()`

### Optimization Profile (`IOptimizationProfile`)
* **Definition**: A specification object used during the build phase to define allowable minimum, optimum, and maximum dimensions for dynamic input tensors. Multiple profiles can be packed into a single serialized engine to handle varying batch sizes or sequence lengths at runtime.
* **Sources**: `include/NvInfer.h:1-50()`

### Shape vs Execution Tensor
* **Definition**: 
  * **Shape Tensor**: A 1D integer tensor that encodes dimensions or indices (e.g., output of a `Shape` or `Gather` operator) processed at runtime to dynamically compute downstream layer parameters.
  * **Execution Tensor**: A standard multi-dimensional tensor containing feature maps, activations, or weights subjected to arithmetic and neural network layers.
* **Sources**: `tools/onnx-graphsurgeon/tests/ir/test_graph.py:38-58()`

### Weight Stripping and Refit (`IParserRefitter`)
* **Definition**: The capability to serialize an inference engine without embedding large parameter weight arrays ("stripped"), followed by dynamically injecting or updating weights post-serialization using `IParserRefitter` or `IRefitterObserver`. This enables rapid model updates without full engine recompilation.
* **Sources**: `CHANGELOG.md:5-6()`, `CHANGELOG.md:147-148()`

---

## 3. Plugin & Extension System

### `IPluginV2` vs `IPluginV3`
* **Definition**: 
  * `IPluginV2` and its subclasses have been completely removed in TensorRT 11.x.
  * `IPluginV3` is the modern plugin architecture separating plugin creation (`IPluginCreatorV3One`), runtime execution, and metadata negotiation into distinct modular interfaces (`BasePlugin` in `plugin/common/plugin.h`).
* **Sources**: `README.md:5-10()`, `CHANGELOG.md:32-32()`

### `IPluginRegistry`
* **Definition**: A global registry singleton that tracks all available plugin creators (`IPluginCreator`) loaded within the process space. Libraries such as `libnvinfer_plugin.so` automatically register their plugins here upon initialization via `initLibNvInferPlugins()`.
* **Sources**: `include/NvInferPlugin.h:1-50()`

### Version Compatibility Plugin (VC Plugin)
* **Definition**: A specialized plugin compilation subset (`trt_vc_plugins`) structured to maintain binary forward and backward compatibility across minor TensorRT versions, isolating custom layer implementations from core internal ABI shifts.
* **Sources**: `CMakeLists.txt:127-152()`

### QKV Fused MHA (Multi-Head Attention)
* **Definition**: Highly optimized fused CUDA kernel sets (e.g., `QKVToContextPlugin` / `CustomQKVToContextPluginDynamic`) that combine Query-Key-Value projections, batched matrix multiplications, softmax scaling, and context output accumulation into a single kernel execution pass to eliminate intermediate global memory round-trips.
* **Sources**: `plugin/README.md:5-7()`

### NMS (Non-Maximum Suppression)
* **Definition**: Object detection post-processing routines (implemented via `EfficientNMSPlugin` and legacy TF-TRT variants) that filter overlapping bounding boxes based on Intersection over Union (IoU) scores directly on the GPU.
* **Sources**: `plugin/README.md:13-15()`

### ROI & Feature Pyramid (`PyramidROIAlign`, `MultilevelProposeROI`)
* **Definition**: Specialized spatial pooling and region-of-interest extraction plugins used in multi-scale object detection architectures (such as Mask R-CNN and Feature Pyramid Networks) to map arbitrary proposal boxes to fixed-size feature grids.
* **Sources**: `plugin/README.md:28-36()`

### DLA / cuDLA
* **Definition**: 
  * **DLA (Deep Learning Accelerator)**: NVIDIA's fixed-function hardware accelerator designed for executing deep learning inferences with low power consumption.
  * **cuDLA**: The low-level CUDA driver API (`sampleCudla`) that enables direct interaction, stream management, and TensorRT engine execution on DLA sub-devices.
* **Sources**: `CHANGELOG.md:94-94()`, `CHANGELOG.md:103-103()`

---

Diagram: Plugin & Core API Code Entity Mapping
```mermaid
graph TD
    A["PluginExtension"] -->|Implements| B["nvinfer1::IPluginV3"]
    B -->|ManagedBy| C["nvinfer1::IPluginRegistry"]
    D["NetworkDefinition"] -->|Builds| E["nvinfer1::INetworkDefinition"]
    E -->|OptimizedBy| F["nvinfer1::IBuilder"]
    F -->|Produces| G["nvinfer1::ICudaEngine"]

    subgraph "Code Entity Space"
        B
        C
        E
        F
        G
    end

    subgraph "Natural Language Space"
        A
        D
    end
```
*Sources: `include/NvInfer.h:1-50()`, `include/NvInferPlugin.h:1-50()`*

---

## 4. Tools & IR Ecosystem

### ONNX GraphSurgeon IR Terms
* **`Graph`**: The root container representing an ONNX compute graph consisting of nodes, inputs, outputs, and local functions (`tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-120()`).
* **`LazyValues`**: A deferred-evaluation mechanism for tensor weights or constants where raw NumPy arrays are loaded or computed on-demand rather than immediately populated in memory (`tools/onnx-graphsurgeon/onnx_graphsurgeon/tests/ir/test_graph.py:28-28()`).
* **`SynchronizedList`**: A specialized Python collection wrapper used across GraphSurgeon entities to maintain bidirectional consistency between node inputs/outputs and tensor producer/consumer references (`tools/onnx-graphsurgeon/tests/ir/test_graph.py:32-32()`).
* **Foreign Tensor**: A tensor reference that belongs to a parent or subgraph boundary scope outside the immediate local graph context.
* **Sources**: `tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-140()`, `tools/onnx-graphsurgeon/onnx_graphsurgeon/tests/ir/test_graph.py:28-33()`

### Polygraphy Components
* **Loader**: Modular backend parsers that ingest ONNX, TensorRT, or TensorFlow models into unified runtime representations.
* **Runner**: Execution wrappers (`TrtexecRunner`, `OnnxRuntimeRunner`) that execute inference across disparate backends under a common API interface.
* **Comparator**: Numerical validation engines that cross-reference output tensors between reference and test backends to compute absolute/relative tolerances (e.g., mean squared error).
* **Sources**: `CHANGELOG.md:28-28()`, `tools/onnx-graphsurgeon/CHANGELOG.md:1-20()`

### TF-TRT
* **Definition**: TensorFlow-TensorRT integration framework that identifies subgraphs within a TensorFlow model graph that can be accelerated by TensorRT, converting them into TensorRT execution nodes while leaving unsupported operations to the native TensorFlow runtime.
* **Sources**: `plugin/README.md:14-15()`

---

## Summary Table of Key API Namespaces and Artifacts

| Term / Concept | Primary Namespace / Module | Key Code Entity / Class | Purpose |
| :--- | :--- | :--- | :--- |
| **Core Inference** | `nvinfer1` | `ICudaEngine`, `IExecutionContext` | Runtime execution and inference dispatch (`enqueueV3`) |
| **Network API** | `nvinfer1` | `INetworkDefinition`, `ITensor` | Programmatic construction of layers and tensors |
| **Custom Plugins** | `nvinfer1` | `IPluginV3`, `BasePlugin` | Extending TensorRT with custom CUDA operations |
| **Graph Manipulation** | `onnx_graphsurgeon` | `Graph`, `Node`, `Constant` | Programmatic ONNX model surgery and refactoring |
| **Debugging / Validation** | `polygraphy` | `TrtexecRunner`, `Comparator` | Cross-backend execution comparison and profiling |

*Sources: `include/NvInfer.h:1-50()`, `tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-11()`*