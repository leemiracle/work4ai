<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumeblanc/ozz-animation · page 6 Sample Framework · fetched 2026-11-12 -->

# Sample Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/CMakeLists.txt
- samples/framework/imgui.h
- samples/framework/internal/imgui_impl.cc
- samples/framework/internal/imgui_impl.h
- samples/framework/internal/immediate.h
- samples/framework/internal/renderer_impl.cc
- samples/framework/internal/renderer_impl.h
- samples/framework/internal/shader.cc
- samples/framework/internal/shader.h
- samples/framework/renderer.h
- samples/framework/utils.cc
- samples/framework/utils.h
- samples/motion_blend/CMakeLists.txt
- samples/motion_extraction/sample_motion_extraction.cc
- samples/motion_playback/README.md
- samples/motion_playback/sample_motion_playback.cc

</details>



The Sample Framework is a collection of components that provide a unified infrastructure for building, visualizing, and interacting with example applications that demonstrate ozz-animation library features. It abstracts away the boilerplate code required for window management, rendering, user interface, and animation playback, allowing sample applications to focus on demonstrating specific animation techniques and features.

This page provides an overview of the Sample Framework architecture and its core components. For information about specific animation techniques shown in the samples, refer to the respective sections in the [Animation Pipeline](#2) and [Runtime Animation System](#3) pages.

## Architecture Overview

The Sample Framework consists of several interconnected components that work together to provide a complete application framework for animation demonstrations.

```mermaid
graph TD
    subgraph "Sample Framework Components"
        Application["Application Base Class"]
        Renderer["Renderer"]
        ImGuiSystem["Immediate Mode GUI"]
        Utils["Utilities"]
        
        subgraph "Rendering"
            OpenGLRenderer["OpenGL Renderer"]
            Shaders["Shader System"]
            Immediate["Immediate Mode Drawing"]
        end
        
        subgraph "Animation Utilities"
            PlaybackCtrl["Playback Controller"]
            MotionSampler["Motion Sampler"]
            ResourceLoaders["Resource Loaders"]
        end
    end
    
    Application --> Renderer
    Application --> ImGuiSystem
    Application --> Utils
    
    Renderer --> OpenGLRenderer
    OpenGLRenderer --> Shaders
    OpenGLRenderer --> Immediate
    
    Utils --> PlaybackCtrl
    Utils --> MotionSampler
    Utils --> ResourceLoaders
    
    SampleApps["Sample Applications"] --> Application
    
    CoreLib["ozz-animation Core Library"] -.-> SampleApps
    CoreLib -.-> PlaybackCtrl
    CoreLib -.-> MotionSampler
```

Sources: [samples/framework/internal/renderer_impl.h:27-370](), [samples/CMakeLists.txt:1-25](), [samples/framework/utils.h:27-195]()

## Application Base Class

At the heart of the Sample Framework is the `Application` base class, which provides the foundation for all sample applications. It handles the application lifecycle, input processing, and interaction with the rendering and GUI systems.

Sample applications derive from this base class and implement specific animation demonstrations by overriding virtual methods:

```mermaid
classDiagram
    class Application {
        <<abstract>>
        +Run(argc, argv, version, title) int
        #OnInitialize() bool
        #OnDestroy() bool
        #OnUpdate(dt, elapsed_time) bool
        #OnDisplay(renderer) bool
        #OnGui(imgui) bool
        #GetSceneBounds(bound) void
    }
    
    class SampleApplication {
        -skeleton_
        -animation_
        -locals_[]
        -models_[]
        -context_
        -controller_
        +OnInitialize() bool
        +OnUpdate(dt, elapsed_time) bool
        +OnDisplay(renderer) bool
        +OnGui(imgui) bool
    }
    
    Application <|-- SampleApplication
```

The key lifecycle methods that sample applications implement are:

| Method | Purpose |
|--------|---------|
| `OnInitialize()` | Load resources, setup animation data structures |
| `OnUpdate(dt, elapsed_time)` | Update animation state, control playback |
| `OnDisplay(renderer)` | Render the scene, character, and debug visuals |
| `OnGui(imgui)` | Handle user interface interactions |
| `GetSceneBounds(bound)` | Calculate scene boundaries for camera setup |

Sources: [samples/motion_playback/sample_motion_playback.cc:59-307](), [samples/motion_extraction/sample_motion_extraction.cc:64-402]()

## Renderer System

The `Renderer` system provides an abstraction layer over OpenGL rendering capabilities. It enables sample applications to visualize skeletons, animations, and various debugging information without having to deal with low-level graphics programming.

```mermaid
classDiagram
    class Renderer {
        <<interface>>
        +Initialize() bool
        +DrawAxes(transform) bool
        +DrawGrid(cell_count, cell_size) bool
        +DrawSkeleton(skeleton, transform, draw_joints) bool
        +DrawPosture(skeleton, matrices, transform, draw_joints) bool
        +DrawPoints(positions, sizes, colors, transform, screen_space) bool
        +DrawBoxIm(box, transform, color) bool
        +DrawSphereIm(radius, transform, color) bool
        +DrawMesh(mesh, transform, options) bool
        +DrawLines(vertices, color, transform) bool
    }
    
    class RendererImpl {
        -camera_
        -models_[2]
        -dynamic_array_bo_
        -dynamic_index_bo_
        -immediate_
        -ambient_shader
        -points_shader
        +RendererImpl(camera)
        +Initialize() bool
        +immediate_renderer() GlImmediateRenderer*
    }
    
    class Model {
        -vbo
        -mode
        -count
        -shader
    }
    
    Renderer <|.. RendererImpl
    RendererImpl o-- Model
```

The `Renderer` provides drawing functions for various primitive types that are useful for visualizing animation data:

| Function | Purpose |
|----------|---------|
| `DrawSkeleton` | Render skeleton in its rest pose |
| `DrawPosture` | Render skeleton with a specific animation pose |
| `DrawPoints` | Visualize points in 3D space |
| `DrawLines` | Draw lines for trajectories or vectors |
| `DrawMesh` | Render character meshes |
| `DrawBoxIm` | Visualize bounding boxes |

Sources: [samples/framework/renderer.h:27-214](), [samples/framework/internal/renderer_impl.h:27-370](), [samples/framework/internal/renderer_impl.cc:27-1025]()

## Immediate Mode GUI

The Sample Framework includes an immediate mode GUI system that allows sample applications to create interactive controls. This enables users to adjust animation parameters, toggle features, and control playback in real-time.

```mermaid
classDiagram
    class ImGui {
        <<interface>>
        +DoButton(label, enabled, state) bool
        +DoSlider(label, min, max, value, pow, enabled) bool
        +DoSlider2D(label, min, max, value, enabled) bool
        +DoCheckBox(label, state, enabled) bool
        +DoRadioButton(ref, label, value, enabled) bool
        +DoLabel(label, justification, single_line) void
        +DoGraph(label, min, max, mean, value_cursor, value_begin, value_end) void
    }
    
    class ImGuiImpl {
        -hot_item_
        -active_item_
        -containers_[]
        -inputs_
        -renderer_
        +BeginFrame(inputs, rect, renderer) void
        +EndFrame() void
        +FillRect(rect, radius, color) void
        +StrokeRect(rect, radius, color) void
        +Print(text, rect, layout, color) float
    }
    
    class Form {
        +Form(imgui, title, rect, open, constrain)
        +~Form()
    }
    
    class OpenClose {
        +OpenClose(imgui, title, open)
        +~OpenClose()
    }
    
    ImGui <|.. ImGuiImpl
    ImGui -- Form
    ImGui -- OpenClose
```

The GUI system provides various widget types for interactive controls:

| Widget | Purpose |
|--------|---------|
| Button | Trigger actions or toggle states |
| Slider | Adjust numeric values (float/int) |
| CheckBox | Toggle boolean settings |
| RadioButton | Select from multiple options |
| Label | Display text information |
| Graph | Visualize time-varying data |

Sources: [samples/framework/imgui.h:27-195](), [samples/framework/internal/imgui_impl.h:27-236](), [samples/framework/internal/imgui_impl.cc:27-236]()

## Utility Components

The Sample Framework includes several utility components that simplify common tasks in animation sample applications.

### PlaybackController

The `PlaybackController` manages animation playback time, speed, and looping behavior:

```mermaid
classDiagram
    class PlaybackController {
        -time_ratio_
        -previous_time_ratio_
        -playback_speed_
        -play_
        -loop_
        +set_time_ratio(time) int
        +time_ratio() float
        +previous_time_ratio() float
        +set_playback_speed(speed) void
        +playback_speed() float
        +set_loop(loop) void
        +loop() bool
        +playing() bool
        +Update(animation, dt) int
        +Reset() void
        +OnGui(animation, imgui, enabled, allow_set_time) bool
    }
```

The controller provides:
- Playback control (play/pause)
- Time tracking and manipulation
- Speed adjustment
- Looping behavior
- GUI controls for adjusting playback settings

Sources: [samples/framework/utils.h:69-132](), [samples/framework/utils.cc:54-140]()

### Resource Loading Utilities

The Sample Framework provides utility functions for loading animation resources:

| Function | Purpose |
|----------|---------|
| `LoadSkeleton` | Load skeleton data from ozz archive |
| `LoadAnimation` | Load animation data from ozz archive |
| `LoadRawAnimation` | Load raw animation data for processing |
| `LoadTrack` | Load animation tracks of various types |
| `LoadMesh` | Load character mesh data |

Sources: [samples/framework/utils.h:165-211](), [samples/framework/utils.cc:287-457]()

### Motion Utilities

The framework includes utilities for handling motion extraction and accumulation:

```mermaid
classDiagram
    class MotionTrack {
        +Float3Track position
        +QuaternionTrack rotation
    }
    
    class MotionSampler {
        +Transform previous
        +Transform current
        +Update(track, ratio, loops, delta_rotation) bool
        +Teleport(transform) void
    }
```

These utilities allow samples to demonstrate root motion techniques: extracting translation and rotation from animations and applying them to character movement.

Sources: [samples/motion_playback/sample_motion_playback.cc:67-109](), [samples/motion_extraction/sample_motion_extraction.cc:74-109]()

## Sample Application Workflow

A typical sample application workflow follows these steps:

1. **Initialization** - Load resources, setup animation data structures
   ```
   OnInitialize() {
     LoadSkeleton(skeleton_file, &skeleton_);
     LoadAnimation(animation_file, &animation_);
     
     // Allocate runtime buffers
     locals_.resize(skeleton_.num_soa_joints());
     models_.resize(skeleton_.num_joints());
     
     // Setup animation context
     context_.Resize(skeleton_.num_joints());
   }
   ```

2. **Update** - Sample animation, update transforms
   ```
   OnUpdate(float dt) {
     // Update animation time
     controller_.Update(animation_, dt);
     
     // Sample animation at current time
     SamplingJob sampling_job;
     sampling_job.animation = &animation_;
     sampling_job.context = &context_;
     sampling_job.ratio = controller_.time_ratio();
     sampling_job.output = make_span(locals_);
     sampling_job.Run();
     
     // Convert to model space
     LocalToModelJob ltm_job;
     ltm_job.skeleton = &skeleton_;
     ltm_job.input = make_span(locals_);
     ltm_job.output = make_span(models_);
     ltm_job.Run();
   }
   ```

3. **Display** - Render the animated character and debug visuals
   ```
   OnDisplay(Renderer* renderer) {
     // Draw the character
     renderer->DrawPosture(skeleton_, make_span(models_), transform_);
     
     // Draw debug information
     renderer->DrawAxes(transform_);
     renderer->DrawGrid(10, 1.0f);
   }
   ```

4. **GUI** - Provide interactive controls
   ```
   OnGui(ImGui* imgui) {
     ImGui::OpenClose oc(imgui, "Animation control", &open);
     if (open) {
       controller_.OnGui(animation_, imgui);
       imgui->DoCheckBox("Show skeleton", &show_skeleton_);
     }
   }
   ```

Sources: [samples/motion_playback/sample_motion_playback.cc:154-239](), [samples/motion_extraction/sample_motion_extraction.cc:226-346]()

## Build and Integration

Sample applications are typically built using CMake. The framework provides a common structure that makes it easy to create new samples.

The Sample Framework provides an isolated environment for each sample, with dedicated resource files and independent execution context. This allows samples to showcase specific animation techniques without interference from other components.

```mermaid
flowchart TD
    CMake["CMake Build System"]
    ozz["ozz-animation Core Library"]
    framework["Sample Framework Library"]
    samples["Sample Applications"]
    
    CMake --> ozz
    CMake --> framework
    CMake --> samples
    
    ozz --> framework
    framework --> samples
    
    subgraph "Sample Directory Structure"
        sample_dir["sample_name/"]
        sample_code["sample_name.cc"]
        sample_readme["README.md"]
        sample_media["media/"]
        sample_media_files["skeleton.ozz, animation.ozz, etc."]
    end
    
    samples --> sample_dir
    sample_dir --> sample_code
    sample_dir --> sample_readme
    sample_dir --> sample_media
    sample_media --> sample_media_files
```

Sources: [samples/CMakeLists.txt:1-25](), [samples/motion_blend/CMakeLists.txt:1-75]()

## Summary

The Sample Framework provides a comprehensive infrastructure for building animation demonstrations. By abstracting common tasks like rendering, user interface, and animation playback, it allows sample applications to focus on showcasing specific animation techniques.

Sample applications follow a consistent pattern of initialization, update, display, and user interaction, making them easy to understand and extend. The framework's modular design enables the creation of diverse examples that cover the full range of ozz-animation library features.

---

