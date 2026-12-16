<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/Vulkan-Samples · page 7 Performance Samples · fetched 2026-11-12 -->

# Performance Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- framework/CMakeLists.txt
- samples/extensions/descriptor_indexing/descriptor_indexing.cpp
- samples/extensions/portability/portability.cpp
- samples/performance/afbc/afbc.cpp
- samples/performance/afbc/afbc.h
- samples/performance/async_compute/async_compute.cpp
- samples/performance/async_compute/async_compute.h
- samples/performance/command_buffer_usage/command_buffer_usage.cpp
- samples/performance/command_buffer_usage/command_buffer_usage.h
- samples/performance/constant_data/constant_data.h
- samples/performance/layout_transitions/layout_transitions.cpp
- samples/performance/layout_transitions/layout_transitions.h
- samples/performance/multithreading_render_passes/multithreading_render_passes.cpp
- samples/performance/multithreading_render_passes/multithreading_render_passes.h
- samples/performance/pipeline_barriers/pipeline_barriers.cpp
- samples/performance/pipeline_barriers/pipeline_barriers.h
- samples/performance/render_passes/render_passes.cpp
- samples/performance/subpasses/subpasses.cpp
- samples/performance/subpasses/subpasses.h

</details>



The **Performance Samples** category provides a comprehensive suite of examples demonstrating GPU optimization techniques. These samples are designed to show the performance impact of various Vulkan features and coding patterns, often providing a "Good vs. Bad" comparison with real-time hardware statistics.

The performance samples are categorized into two main areas: rendering pipeline optimizations and compute/memory management strategies.

## Performance Architecture Overview

The performance samples leverage the framework's `Stats` system to provide real-time feedback on hardware counters such as GPU cycles, fragment jobs, and memory bandwidth. Most samples extend `vkb::VulkanSampleC` [framework/api_vulkan_sample.h:39-39]() and use the `vkb::rendering::RenderPipelineC` [framework/rendering/render_pipeline.h:109-109]() to manage subpasses and render passes.

### System Mapping: Performance Logic to Code Entities

The following diagram illustrates how performance configuration and statistics are mapped to the framework classes.

"Performance Sample Logic to Framework Mapping"
```mermaid
graph TD
    subgraph "Sample Logic Space"
        A["Sample::prepare()"]
        B["Sample::update()"]
        C["Sample::draw_gui()"]
    end

    subgraph "Code Entity Space"
        D["vkb::VulkanSampleC"]
        E["vkb::Stats"]
        F["vkb::rendering::RenderContextC"]
        G["vkb::rendering::RenderPipelineC"]
    end

    A -- "Requests Stats" --> E
    A -- "Initializes" --> G
    B -- "Begins Frame" --> F
    C -- "Displays HW Counters" --> E
    F -- "Manages" --> G
    D -- "Inherits From" --> A
```
Sources: [framework/api_vulkan_sample.cpp:64-64](), [framework/stats/stats.cpp:201-201](), [framework/rendering/render_context.h:107-107]()

## Rendering Optimization Samples

These samples focus on the graphics pipeline, specifically targeting tile-based rendering architectures (common in mobile GPUs) and desktop efficiency. Key topics include:

*   **Subpasses vs. Render Passes**: Demonstrates bandwidth savings by using subpasses to keep data in on-chip tile memory instead of writing out to external memory [samples/performance/subpasses/subpasses.cpp:55-99]().
*   **Layout Transitions**: Explores the performance impact of `VK_IMAGE_LAYOUT_UNDEFINED` versus preserving layouts during transitions [samples/performance/layout_transitions/layout_transitions.cpp:142-147]().
*   **Pipeline Barriers**: Shows how to minimize pipeline stalls by using more precise dependency types (e.g., `BOTTOM_TO_TOP` vs `FRAG_TO_VERT`) [samples/performance/pipeline_barriers/pipeline_barriers.cpp:34-41]().
*   **AFBC (Arm Frame Buffer Compression)**: Illustrates the benefits of hardware-level compression for reducing memory bandwidth [samples/performance/afbc/afbc.cpp:1-1]().

For detailed documentation, see [Rendering Optimization Samples](#7.1).

## Compute and Memory Optimization Samples

These samples address the efficiency of command submission, parallel execution, and memory access patterns.

*   **Async Compute**: Demonstrates overlapping compute workloads (like post-processing) with graphics workloads using multiple queues [samples/performance/async_compute/async_compute.cpp:162-167]().
*   **Command Buffer Usage**: Compares different strategies for command buffer recording, including multi-threaded recording and different reset modes (`ResetPool` vs `ResetIndividually`) [samples/performance/command_buffer_usage/command_buffer_usage.cpp:33-52]().
*   **Multithreading Render Passes**: Shows how to distribute the recording of multiple render passes across different CPU threads to reduce frame time [samples/performance/multithreading_render_passes/multithreading_render_passes.cpp:188-191]().
*   **Descriptor Management**: Covers bindless techniques and descriptor indexing to reduce CPU overhead during draw calls [samples/extensions/descriptor_indexing/descriptor_indexing.cpp:109-114]().

For detailed documentation, see [Compute and Memory Optimization Samples](#7.2).

### Resource and Execution Flow

This diagram shows how the `RenderContext` coordinates with `CommandBuffers` and `Stats` during a typical performance-monitored frame.

"Performance Execution and Profiling Flow"
```mermaid
sequenceDiagram
    participant S as Performance Sample
    participant RC as RenderContextC
    participant CB as CommandBufferC
    participant ST as Stats

    S->>RC: begin()
    RC->>CB: Request Buffer
    S->>CB: begin(USAGE_ONE_TIME_SUBMIT)
    S->>ST: begin_sampling(CB)
    Note over S, CB: Record Draw/Compute Commands
    S->>ST: end_sampling(CB)
    S->>CB: end()
    S->>RC: submit(CB)
    ST->>S: update_stats(delta_time)
```
Sources: [samples/performance/command_buffer_usage/command_buffer_usage.cpp:130-142](), [framework/stats/stats.cpp:201-201]()

## Related Pages
*   [Rendering Optimization Samples](#7.1)
*   [Compute and Memory Optimization Samples](#7.2)
*   [Statistics System](#5.1)

Sources: [samples/performance/subpasses/subpasses.h:31-31](), [samples/performance/async_compute/async_compute.h:29-29](), [samples/performance/command_buffer_usage/command_buffer_usage.h:114-114](), [samples/performance/pipeline_barriers/pipeline_barriers.h:35-35]()

---

