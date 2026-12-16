<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT · page 8 Debugging and Performance Tools · fetched 2026-11-17 -->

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

