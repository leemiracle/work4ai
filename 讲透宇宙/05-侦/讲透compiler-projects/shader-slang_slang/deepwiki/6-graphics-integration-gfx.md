<!-- source: DeepWiki mcp.deepwiki.com · repo shader-slang/slang · page 6 Graphics Integration (GFX) · fetched 2026-11-19 -->

# Graphics Integration (GFX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/gfx/immediate-renderer-base.cpp](tools/gfx/immediate-renderer-base.cpp)
- [tools/gfx/open-gl/render-gl.cpp](tools/gfx/open-gl/render-gl.cpp)
- [tools/gfx/renderer-shared.cpp](tools/gfx/renderer-shared.cpp)
- [tools/gfx/renderer-shared.h](tools/gfx/renderer-shared.h)

</details>



## Purpose and scope

The `gfx` namespace provides graphics and rendering abstractions used by the codebase. Its shared declarations identify interfaces for devices, resources, shader objects, pipeline state, command buffers, encoders, and queues; implementations can build on common support or provide backend-specific behavior. This page introduces how those areas fit together and links to child pages for details. [tools/gfx/renderer-shared.h:10-48]()

For target-specific shader code generation, see [Target Platforms & Code Generation](#5). For details about the compiler pipeline, see [Compiler Architecture](#2). These links provide broader context; this page focuses on GFX’s rendering integration. [tools/gfx/renderer-shared.h:3-8]()

Sources: [tools/gfx/renderer-shared.h:3-10](), [tools/gfx/renderer-shared.h:13-48]()

---

## Overview

GFX’s shared declarations name interfaces such as `IDevice`, `IShaderObject`, `IPipelineState`, `ICommandBuffer`, and `ICommandQueue`. The same interface list includes resources, resource views, framebuffers, swapchains, shader caches, and command encoders, providing a code-level map of the concepts exposed by the abstraction. [tools/gfx/renderer-shared.h:13-48]()

The implementation illustrates two complementary approaches: shared base support in `renderer-shared.h` and `renderer-shared.cpp`, and an OpenGL `GLDevice` derived from `ImmediateRendererBase`. In the immediate-renderer implementation, a command buffer owns a `CommandWriter` and creates encoder implementations that write commands to it. For details on each subsystem, follow the child-page links below. [tools/gfx/renderer-shared.h:10-12]()[tools/gfx/renderer-shared.cpp:90-103]()[tools/gfx/open-gl/render-gl.cpp:98-105]()[tools/gfx/immediate-renderer-base.cpp:24-48]()

Sources: [tools/gfx/renderer-shared.h:10-48](), [tools/gfx/renderer-shared.cpp:90-103](), [tools/gfx/open-gl/render-gl.cpp:98-105](), [tools/gfx/immediate-renderer-base.cpp:24-48]()

### Concept-to-code map

This diagram maps rendering concepts to interface names declared in the shared GFX code. [tools/gfx/renderer-shared.h:18-48]()

```mermaid
graph LR
    Device["Graphics device"] --> IDevice["IDevice"]
    ShaderBinding["Shader parameters and binding"] --> IShaderObject["IShaderObject"]
    Pipeline["Pipeline state"] --> IPipelineState["IPipelineState"]
    RecordedWork["Recorded command work"] --> ICommandBuffer["ICommandBuffer"]
    Submission["Command submission"] --> ICommandQueue["ICommandQueue"]
```

Sources: [tools/gfx/renderer-shared.h:18-48]()

### Immediate-renderer command path

This diagram connects command recording concepts to the implementation entities in `immediate-renderer-base.cpp`: `CommandBufferImpl` owns a `CommandWriter`, and its `ResourceCommandEncoderImpl` forwards buffer operations to that writer. [tools/gfx/immediate-renderer-base.cpp:24-48]()[tools/gfx/immediate-renderer-base.cpp:50-59]()[tools/gfx/immediate-renderer-base.cpp:83-98]()

```mermaid
graph LR
    Client["Client records resource operation"] --> ResourceEncoder["ResourceCommandEncoderImpl"]
    ResourceEncoder --> CommandWriter["CommandWriter"]
    CommandBuffer["CommandBufferImpl"] --> ResourceEncoder
    CommandBuffer --> CommandWriter
    QueueConcept["Command queue interface"] --> ICommandQueue["ICommandQueue"]
```

Sources: [tools/gfx/immediate-renderer-base.cpp:24-48](), [tools/gfx/immediate-renderer-base.cpp:50-59](), [tools/gfx/immediate-renderer-base.cpp:83-98](), [tools/gfx/renderer-shared.h:40-45]()

---

## GFX Device Abstraction

`IDevice` is one of the interfaces named in the shared GFX declarations. The OpenGL implementation defines `GLDevice` as a subclass of `ImmediateRendererBase`; its declared overrides include initialization, swapchain and framebuffer operations, and creation of texture and buffer resources. [tools/gfx/renderer-shared.h:28-30]()[tools/gfx/open-gl/render-gl.cpp:98-148]()

See [GFX Device Abstraction](#6.1) for details on the device interface, `RendererBase`, and platform-specific implementations. [tools/gfx/renderer-shared.h:28-30]()[tools/gfx/open-gl/render-gl.cpp:98-148]()

Sources: [tools/gfx/renderer-shared.h:28-30](), [tools/gfx/open-gl/render-gl.cpp:98-148]()

---

## Shader Objects & Resource Management

The shared GFX interface identifiers include `IShaderObject` and `IShaderObjectLayout`, alongside resource interfaces such as `IResource`, `IBufferResource`, and `ITextureResource`. The shared implementation also defines `BreakableReference<T>` for holding a strong reference that can later be broken; its accompanying comments describe its use to avoid reference cycles between device implementations and created objects. [tools/gfx/renderer-shared.h:25-32]()[tools/gfx/renderer-shared.h:54-68]()[tools/gfx/renderer-shared.h:103-145]()

See [Shader Objects & Resource Management](#6.2) for shader-object layouts, resource views, descriptor management, and binding details. [tools/gfx/renderer-shared.h:25-32]()

Sources: [tools/gfx/renderer-shared.h:25-32](), [tools/gfx/renderer-shared.h:54-68](), [tools/gfx/renderer-shared.h:103-145]()

---

## Pipeline State & Specialization

`IPipelineState` and `IShaderCache` appear among the shared GFX interface identifiers. These names locate pipeline and shader-cache concepts within the abstraction; detailed pipeline creation, specialization, and caching behavior belongs on the child page. [tools/gfx/renderer-shared.h:18-20]()[tools/gfx/renderer-shared.h:29-32]()

See [Pipeline State & Specialization](#6.3) for details. [tools/gfx/renderer-shared.h:18-20]()[tools/gfx/renderer-shared.h:29-32]()

Sources: [tools/gfx/renderer-shared.h:18-20](), [tools/gfx/renderer-shared.h:29-32]()

---

## Command Buffers & Execution

The shared interface identifiers include `ICommandBuffer`, `ICommandQueue`, and resource, render, compute, and ray-tracing command encoders. In the immediate-renderer implementation, `CommandBufferImpl` stores a `CommandWriter`; its resource encoder forwards operations such as `copyBuffer`, `uploadBufferData`, and `writeTimestamp` to that writer. [tools/gfx/renderer-shared.h:33-45]()[tools/gfx/immediate-renderer-base.cpp:24-48]()[tools/gfx/immediate-renderer-base.cpp:50-59]()[tools/gfx/immediate-renderer-base.cpp:83-104]()

See [Command Buffers & Execution](#6.4) for encoder types, queue execution, immediate versus deferred behavior, and command replay. [tools/gfx/renderer-shared.h:33-45]()[tools/gfx/immediate-renderer-base.cpp:24-48]()

Sources: [tools/gfx/renderer-shared.h:33-45](), [tools/gfx/immediate-renderer-base.cpp:24-59](), [tools/gfx/immediate-renderer-base.cpp:83-104]()

---

## Summary

The shared GFX declarations provide a map of the abstraction’s principal interfaces, while the OpenGL and immediate-renderer files illustrate concrete implementation entities and a command-recording path. The child pages expand on these related areas. [tools/gfx/renderer-shared.h:13-48]()[tools/gfx/open-gl/render-gl.cpp:98-148]()[tools/gfx/immediate-renderer-base.cpp:24-59]()

- [GFX Device Abstraction](#6.1) — `IDevice`, renderer base classes, and device implementations.
- [Shader Objects & Resource Management](#6.2) — Shader objects and resource management.
- [Pipeline State & Specialization](#6.3) — Pipeline state and shader specialization.
- [Command Buffers & Execution](#6.4) — Command buffers, encoders, queues, and execution.

Sources: [tools/gfx/renderer-shared.h:13-48](), [tools/gfx/open-gl/render-gl.cpp:98-148](), [tools/gfx/immediate-renderer-base.cpp:24-59]()

---

