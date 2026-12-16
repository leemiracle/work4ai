<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/psxrecomp · page 5 Graphics and Presentation · fetched 2026-11-16 -->

# Graphics and Presentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/CMakeLists.txt](recompiler/CMakeLists.txt)
- [recompiler/include/code_generator.h](recompiler/include/code_generator.h)
- [recompiler/src/code_generator.cpp](recompiler/src/code_generator.cpp)
- [recompiler/src/config_loader.cpp](recompiler/src/config_loader.cpp)
- [recompiler/src/config_loader.h](recompiler/src/config_loader.h)
- [recompiler/src/main_psx.cpp](recompiler/src/main_psx.cpp)
- [runtime/CMakeLists.txt](runtime/CMakeLists.txt)
- [runtime/include/dirty_ram_interp.h](runtime/include/dirty_ram_interp.h)
- [runtime/include/gpu.h](runtime/include/gpu.h)
- [runtime/include/gpu_gl_renderer.h](runtime/include/gpu_gl_renderer.h)
- [runtime/include/gpu_render.h](runtime/include/gpu_render.h)
- [runtime/include/gpu_sw_renderer.h](runtime/include/gpu_sw_renderer.h)
- [runtime/include/mod_plugins.h](runtime/include/mod_plugins.h)
- [runtime/runtime.cmake](runtime/runtime.cmake)
- [runtime/src/debug_server.c](runtime/src/debug_server.c)
- [runtime/src/dirty_ram_interp.c](runtime/src/dirty_ram_interp.c)
- [runtime/src/gpu.c](runtime/src/gpu.c)
- [runtime/src/gpu_gl_renderer.c](runtime/src/gpu_gl_renderer.c)
- [runtime/src/gpu_render.c](runtime/src/gpu_render.c)
- [runtime/src/gpu_sw_renderer.c](runtime/src/gpu_sw_renderer.c)
- [runtime/src/gpu_uv.h](runtime/src/gpu_uv.h)
- [runtime/src/gpu_vk_renderer.c](runtime/src/gpu_vk_renderer.c)
- [runtime/src/main.cpp](runtime/src/main.cpp)
- [runtime/tests/test_gpu_uv.c](runtime/tests/test_gpu_uv.c)

</details>



This section (5) provides a high-level overview of the graphics and presentation subsystem in psxrecomp. It covers the emulated PlayStation GPU hardware, the different rendering backend implementations (software, OpenGL, Vulkan), and the display and presentation pipeline that delivers rendered frames to the player. Detailed technical information and implementation specifics are covered in the child pages linked below.

---

## 5.1 GPU Emulation and Command Processing

The GPU emulation in the runtime simulates the PS1's GPU hardware including VRAM management, GP0/GP1 command handling, and the attributes of the GPUSTAT register. It manages the 1024x512 pixel VRAM (16-bit color) and parses the GPU commands issued by the PlayStation software.

Key features include:
- Correct implementation of GPUSTAT register bits and GP1 commands 00h to 08h for reset and display configuration.
- GP0 command write handling with a state machine for command collection, although many GP0 commands are still partially or not fully implemented.
- VRAM as a 2D pixel array with software rasterization primitives and display scanout.
- Tracking of VRAM dirty regions to optimize updates.
- Integration with widescreen proportion correction and visual enhancement hooks including HUD anchors and culling sites.

This GPU emulation forms the central authoritative model of PS1 graphics memory and command flow in the runtime.

For a comprehensive technical deep-dive, see the child page [GPU Command Processing & Software Renderer](#5.1).

**Sources:**  
`runtime/src/gpu.c:1-167`(), `runtime/src/gpu_sw_renderer.c`(), `runtime/include/gpu.h`()

---

## 5.2 Renderer Backends: OpenGL and Vulkan

psxrecomp offers multiple GPU rendering backends, with OpenGL (GL) currently the default and Vulkan as a modern alternative.

### OpenGL Renderer Architecture

- Uses an authoritative Framebuffer Object (FBO) texture (`s_hr_tex`) as the primary VRAM store at native resolution scaled by the user’s internal resolution setting.
- Supports mask-bit emulation where the PS1's 15th bit mask is carried in the alpha channel and mirrored with the stencil buffer.
- Implements rendering of polygons, lines, fills, and VRAM transfers using OpenGL primitives and shaders.
- Texture sampling uses a native-resolution R16UI texture mirror of VRAM for accurate color lookup and filtering.
- Handles CPU->VRAM transfers by staging and lazy flushing into GPU textures maintaining operation ordering.
- Handles CPU readbacks and screenshots by synchronizing GPU resources and performing direct pixel reads.
- Ensures deterministic presentation by always blitting from the authoritative FBO with 4:3 letterboxing, simplifying frame comparision.
- Supports internal scaling constrained by driver and hardware limits, auto-adjusting to the highest supported scaling factor.

### Vulkan Backend

- Implements a similar architecture and feature set as OpenGL but uses Vulkan API calls.
- Integrates Vulkan present stages for efficient swapchain management.
- Shares logic for readback regions, masking, and texture filtering with the GL renderer.

The renderer backends integrate tightly with the GPU emulation layer and the presentation pipeline aiming for both accuracy and performance. 

For implementation details and architecture, see [OpenGL and Vulkan Renderers](#5.2).

**Sources:**  
`runtime/src/gpu_gl_renderer.c:1-153`(), `runtime/src/gpu_vk_renderer.c`(), `runtime/include/gpu_gl_renderer.h`()

---

## 5.3 Visual Enhancements and Widescreen Support

psxrecomp incorporates multiple widescreen and presentation enhancements beyond basic GPU emulation:

- **Widescreen Culling Hooks:** Runtime hooks (e.g., `ws_cull_edge`) modify guest rendering logic to cull geometry dynamically for widescreen aspect ratios.
- **Screen Masks and HUD Anchors:** Implements mask layers and anchors to correctly position HUD/UI elements at native or widescreen coordinates.
- **UI Groups:** Primitive grouping for stable UI rendering even during visual adjustments.
- **Native-Wide Rendering:** Supports rendering at native-wide resolutions and aspect ratios to produce wider fields of view.
- **HD Texture Packs:** Supports replacing textures with HD assets for visual improvement.
- **Draw Distance:** Implements draw distance modifications to simulate enhanced or corrected view distances.

These features are largely configurable via the game.toml configuration and use injected runtime modifications and overlays to adjust rendering behavior.

See [Widescreen and Visual Enhancements](#5.3) for detailed discussion and technical implementation.

**Sources:**  
`runtime/src/gpu.c:1-167`(), `recompiler/src/config_loader.h:1-146`(), `recompiler/src/config_loader.cpp:1-183`()

---

## 5.4 Render Passes, Frame Pacing, and Interpolation

The presentation pipeline includes sophisticated host-timed render passes and frame pacing to:

- Manage render pass plans that schedule GPU draw calls and overlays in a deterministic order.
- Support sandboxed execution of render passes to detect and abort problematic guest draw calls safely.
- Integrate frame interpolation and motion estimation techniques for smooth playback beyond PS1’s native framerate.
- Regulate frame pacing and presentation cadence for consistent visual output and latency control.

These mechanisms allow balancing accuracy, performance, and smoothness of rendering and presentation on modern hardware.

Consult [Render Passes, Frame Pacing and Interpolation](#5.4) for in-depth explanations and source.

**Source:**  
`runtime/src/gpu_gl_renderer.c`(), `runtime/src/frame_pacing.c` (not fully listed)

---

## 5.5 OpenXR / VR Rendering Integration

The engine also includes experimental and advanced OpenXR (VR) support features for immersive display:

- Manages OpenXR session and input device state through `psx_openxr`.
- Handles color space and gamma conversion to match VR headset requirements.
- Submits GL rendering commands via the OpenXR runtime, maintaining synchronization.
- Wires runtime dependencies for OpenXR context creation and runtime management.

This allows psxrecomp to output PS1 graphics to virtual reality devices, opening new presentation and interaction possibilities.

More technical details are available in [OpenXR / VR Rendering](#5.5).

**Sources:**  
`runtime/src/gpu_gl_renderer.c`(), `runtime/src/psx_openxr.c` (not shown)

---

## Architecture Overview Diagram: GPU Emulation and Renderers

```mermaid
graph TD
    GPU[GPU Emulation (runtime/src/gpu.c)]
    SW[Software Renderer (runtime/src/gpu_sw_renderer.c)]
    GL[OpenGL Renderer (runtime/src/gpu_gl_renderer.c)]
    VK[Vulkan Renderer (runtime/src/gpu_vk_renderer.c)]
    VRAM[VRAM 1024x512 Storage]
    PRESENT[Display & Presentation Pipeline]

    GPU --> VRAM
    GPU --> SW
    GPU --> GL
    GPU --> VK
    GL --> PRESENT
    VK --> PRESENT
    SW --> PRESENT
```

**Legend:**
- `GPU`: Core GPU hardware emulation layer handling register state and commands.
- `SW`: Software rasterizer fallback renderer.
- `GL`: OpenGL-based GPU rendering backend.
- `VK`: Vulkan-based GPU rendering backend.
- `VRAM`: Emulated VRAM buffer accessed authoritatively.
- `PRESENT`: Frame output pipeline handling display synchronization and output.

**Sources:**  
`runtime/src/gpu.c:1-167`(), `runtime/src/gpu_sw_renderer.c`(), `runtime/src/gpu_gl_renderer.c`(), `runtime/src/gpu_vk_renderer.c`(), `runtime/src/main.cpp:1-197`()

---

## Graphics & Presentation Subsystem in Runtime Architecture

```mermaid
flowchart LR
    maincpp["main.cpp\n- Initializes GPU\n- Calls gpu_vblank_tick() for VBlank\n- Drives frame timing"]
    gpu["gpu.c\n- GPUSTAT\n- GP0/GP1 Command Processing\n- VRAM Management"]
    glrenderer["gpu_gl_renderer.c\n- GL FBO VRAM authoritative\n- Mask bit stencil\n- Texturing & filtering"]
    vkrenderer["gpu_vk_renderer.c\n- Vulkan backend\n- Presents frames to host"]
    swrenderer["gpu_sw_renderer.c\n- Software rasterizer\n- Fallback rendering path"]
    display["display_scanout.c\n- Scanout and frame presentation\n- Window management"]

    maincpp --> gpu
    gpu --> glrenderer
    gpu --> vkrenderer
    gpu --> swrenderer
    glrenderer --> display
    vkrenderer --> display
    swrenderer --> display
```

This diagram correlates runtime source modules with their system responsibilities, linking the main entrypoint, GPU command processing, multiple render backends, and final display output handling.

**Sources:**  
`runtime/src/main.cpp:1-197`(), `runtime/src/gpu.c:1-167`(), `runtime/src/gpu_gl_renderer.c`(), `runtime/src/gpu_vk_renderer.c`(), `runtime/src/gpu_sw_renderer.c`(), `runtime/src/display_scanout.c`()

---

## Summary

The graphics and presentation subsystem in psxrecomp is composed of:

- A detailed PS1 GPU emulation layer implementing critical GPU registers, VRAM and command processing.
- Multiple renderer backends including software, OpenGL, and Vulkan that draw and present frames.
- A sophisticated widescreen and enhancement system that transforms original PS1 output for modern displays.
- Frame pacing, render passes, and interpolation to smooth and synchronize output.
- Experimental VR/OpenXR support for immersive rendering.

This module ties closely into game configuration, the recompiled guest code execution, and plugin/mod support for visualization and user experience improvements.

The child pages linked below cover these topics in depth:

- [GPU Command Processing & Software Renderer](#5.1)  
- [OpenGL and Vulkan Renderers](#5.2)  
- [Widescreen and Visual Enhancements](#5.3)  
- [Render Passes, Frame Pacing and Interpolation](#5.4)  
- [OpenXR / VR Rendering](#5.5)  

---

# Child Pages Links

### 5.1 GPU Command Processing & Software Renderer  
Focuses on the GP0/GP1 command pipeline, VRAM model, software rasterization, and display scanout details.

### 5.2 OpenGL and Vulkan Renderers  
Describes the architecture of the hardware-accelerated rendering backends, including FBO management, texture filtering, and Vulkan present handling.

### 5.3 Widescreen and Visual Enhancements  
Details widescreen culling hooks, screen masking, HUD and UI anchor support, native-wide rendering, and HD texture integration.

### 5.4 Render Passes, Frame Pacing and Interpolation  
Explains how render passes are planned and timed, including motion estimation, frame interpolation, and presentation cadence control.

### 5.5 OpenXR / VR Rendering  
Covers the runtime integration with OpenXR for VR session management, input handling, and color space conversions.

---

# References for Further Exploration

- `runtime/src/gpu.c` — GPU emulation core  
- `runtime/src/gpu_gl_renderer.c` — OpenGL renderer backend  
- `runtime/src/gpu_vk_renderer.c` — Vulkan renderer backend  
- `runtime/src/gpu_sw_renderer.c` — Software renderer backend  
- `runtime/src/main.cpp` — Runtime main entry, GPU initialization, VBlank dispatch  
- `recompiler/src/config_loader.h/cpp` — Configuration fields relevant to graphics and widescreen enhancements  
- `runtime/include/mod_plugins.h` — Hooks relevant to rendering and presentation plugins  


---

*This page serves as an anchor and introduction to the graphics and presentation subsystem of psxrecomp. For implementation details, see the corresponding child pages.*

---

