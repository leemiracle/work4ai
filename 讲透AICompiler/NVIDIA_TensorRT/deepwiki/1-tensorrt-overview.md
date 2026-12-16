<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT · page 1 TensorRT Overview · fetched 2026-11-17 -->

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

