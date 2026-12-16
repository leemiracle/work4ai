<!-- source: DeepWiki mcp.deepwiki.com · repo Zfinix/eleven · page 5 GPU & ML Model Analysis · fetched 2026-11-16 -->

# GPU & ML Model Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/agents/launch.ts](app/src/agents/launch.ts)
- [app/src/chat/AgentPicker.tsx](app/src/chat/AgentPicker.tsx)
- [app/src/chat/OptionMenu.tsx](app/src/chat/OptionMenu.tsx)
- [app/src/debug/adapter.ts](app/src/debug/adapter.ts)
- [app/src/gpu/ModelView.tsx](app/src/gpu/ModelView.tsx)
- [app/src/gpu/ProfileView.tsx](app/src/gpu/ProfileView.tsx)
- [app/src/gpu/ShaderView.tsx](app/src/gpu/ShaderView.tsx)
- [app/src/gpu/metal.ts](app/src/gpu/metal.ts)
- [app/src/gpu/trace.ts](app/src/gpu/trace.ts)
- [app/src/workbench/Inspector.tsx](app/src/workbench/Inspector.tsx)

</details>



## Purpose and Scope

The GPU & ML Model Analysis subsystem provides dedicated visualization, disassembly, tracing, and tensor inspection tools for hardware acceleration targets and machine learning model weights. It bridges low-level compute workloads (such as Metal shaders, CUDA/HIP kernels, and LLVM/AIR IR) with high-level structural analysis of AI model formats (such as GGUF, ONNX, CoreML, and PyTorch pickles). 

This is a parent page providing a high-level overview. For deep technical details, see the child pages:
- [Shaders, Traces & Profiles](#5.1) — Covers Metal/trace/live capture, `ShaderView`, `ProfileView`, timelines, kernel rewrites, and compute parsers.
- [Model Formats (GGUF, ONNX, PyTorch)](#5.2) — Covers model loaders, fact extraction, `ModelView`, and model sidebar sections.

---

## Shader & Trace Architecture

The shader and profiling pipeline parses, disassembles, and inspects GPU binary assets and execution traces. Using external tools like Apple's `metal-objdump` (`[app/src/gpu/metal.ts:20-21]()`), the engine extracts AIR (Apple Intermediate Representation) and LLVM-style IR from compiled libraries (`[app/src/gpu/metal.ts:88-92]()`). Execution metrics and system traces (`[app/src/gpu/trace.ts:94-101]()`) are parsed to generate frame breakdowns, latency measurements, and optimization advice.

Title: Shader and Trace Subsystem Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        ShaderAnalysis["Shader Disassembly & IR"]
        TraceCapture["GPU System Trace & Profiling"]
    end

    subgraph CodeSpace["Code Entity Space"]
        MetalParser["metal.ts readMetalLibrary()"]
        TraceParser["trace.ts readGpuRun()"]
        ShaderUI["ShaderView.tsx CodeLinesOf()"]
        ProfileUI["ProfileView.tsx ProfileView"]
    end

    ShaderAnalysis --> MetalParser
    MetalParser --> ShaderUI
    TraceCapture --> TraceParser
    TraceParser --> ProfileUI
```
*Sources: [app/src/gpu/metal.ts:13-92](), [app/src/gpu/ShaderView.tsx:46-80](), [app/src/gpu/trace.ts:94-131](), [app/src/gpu/ProfileView.tsx:46-69]()*

For details on trace exports, live capture integration, and timeline rendering, see [Shaders, Traces & Profiles](#5.1).

---

## ML Model & Tensor Inspection

Model files loaded into Eleven undergo structural fact extraction, tensor layout categorization, and weight type distribution analysis (`[app/src/gpu/ModelView.tsx:68-101]()`). The workbench inspector dynamically inspects individual tensors, mapping their dimensions, data types, file offsets, and quantized block structures (`[app/src/workbench/Inspector.tsx:45-80]()`).

Title: ML Model Subsystem Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        ModelInspection["Model Layers & Weights Inspection"]
        TensorSelection["Tensor Details & Offsets"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ModelRenderer["ModelView.tsx Layers() & Mix()"]
        TensorInspector["Inspector.tsx TensorInspector()"]
        FactExtraction["facts.ts modelFacts()"]
    end

    ModelInspection --> ModelRenderer
    ModelRenderer --> FactExtraction
    TensorSelection --> TensorInspector
```
*Sources: [app/src/gpu/ModelView.tsx:56-101](), [app/src/workbench/Inspector.tsx:45-80](), [app/src/gpu/models/facts.ts:1-12]() (external reference)*

For details on parsing GGUF/ONNX/pickle structures, metadata extraction, and tensor group categorization, see [Model Formats (GGUF, ONNX, PyTorch)](#5.2).

---

