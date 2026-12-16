<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 15 Color Management and Image Buffer · fetched 2026-11-12 -->

# Color Management and Image Buffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- release/datafiles/colormanagement/config.ocio
- release/datafiles/colormanagement/icc/srgb_rec709_display.icc
- release/datafiles/colormanagement/luts/AgX_Rec2100-HLG_p3_lim.cube
- scripts/startup/bl_ui/properties_output.py
- source/blender/gpu/intern/gpu_viewport.cc
- source/blender/imbuf/IMB_colormanagement.hh
- source/blender/imbuf/intern/colormanagement.cc
- source/blender/imbuf/movie/intern/movie_write.cc
- source/blender/imbuf/movie/intern/movie_write.hh
- source/blender/imbuf/movie/intern/movie_write_audio.cc
- source/blender/imbuf/opencolorio/CMakeLists.txt
- source/blender/imbuf/opencolorio/OCIO_colorspace.hh
- source/blender/imbuf/opencolorio/OCIO_config.hh
- source/blender/imbuf/opencolorio/OCIO_display.hh
- source/blender/imbuf/opencolorio/OCIO_gpu_shader_binder.hh
- source/blender/imbuf/opencolorio/OCIO_role_names.hh
- source/blender/imbuf/opencolorio/OCIO_view.hh
- source/blender/imbuf/opencolorio/intern/gpu_shader_binder.cc
- source/blender/imbuf/opencolorio/intern/gpu_shader_binder_internal.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_config.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_config.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_display.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_display.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_display_processor.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_gpu_shader_binder.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_view.hh
- source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_fallback_lib.glsl
- source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_frag.glsl
- source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_lib.glsl
- source/blender/imbuf/tests/IMB_colormanagement_test.cc
- source/blender/windowmanager/intern/wm_files.cc
- tests/files/sequence_editing/video_output/video_output_hlg_12bit_agx_mov.blend
- tests/files/sequence_editing/video_output/video_output_pq_12bit_agx_mov.blend

</details>



This section covers Blender's systems for processing color data and managing image/video buffers. The architecture is split between the **OpenColorIO (OCIO)** integration for color space transformations and the **ImBuf** system for in-memory image representation and media I/O.

## Overview

Blender utilizes a linear color pipeline where most internal calculations (rendering, compositing, mixing) occur in a scene-linear color space. The color management system ensures that data from various sources (images, videos, colors) is correctly transformed into this linear space and subsequently transformed for display or file output.

The **ImBuf (Image Buffer)** system serves as the primary data structure for pixel data in RAM, handling both static images and video frames. It integrates with **FFmpeg** for movie file I/O and provides the infrastructure for proxy generation to improve performance in the Sequencer and Movie Clip Editor.

### Color Management and Image Buffer Data Flow

The following diagram illustrates how color management settings and image buffers interact during a typical render-to-display or file-output cycle.

```mermaid
graph TD
    subgraph "ColorManagement_OCIO"
        Config["ocio::Config"]
        Processor["ColormanageProcessor"]
        ViewSettings["ColorManagedViewSettings"]
    end

    subgraph "ImageBufferSystem_ImBuf"
        IBuf["ImBuf (struct)"]
        DisplayBuf["GPU Texture (Cache)"]
        FFmpegIO["FFmpeg (movie_write.cc)"]
    end

    IBuf -->|Input Transform| Processor
    Processor -->|Scene Linear Data| IBuf
    IBuf -->|Display Transform| Processor
    Processor -->|View/Look Applied| DisplayBuf
    IBuf -->|Encoding| FFmpegIO
    ViewSettings --> Processor
    Config --> Processor
```
Sources: [source/blender/imbuf/intern/colormanagement.cc:152-209](), [source/blender/imbuf/IMB_colormanagement.hh:47-63](), [source/blender/imbuf/movie/intern/movie_write.cc:57-90]()

## OpenColorIO and Color Spaces

Blender uses the **OpenColorIO (OCIO)** library to handle all color space conversions. This includes transforming textures from sRGB or non-color data to scene-linear, applying "Looks," and performing the final display transform (e.g., Filmic or AgX) for the user's monitor.

### Key Components
*   **Global Config**: Blender maintains a global OCIO configuration, typically loaded from `config.ocio` [source/blender/imbuf/IMB_colormanagement.hh:19-19](). The `IMB_colormanagement_get_config()` function provides access to this configuration [source/blender/imbuf/IMB_colormanagement.hh:80-80](). The active configuration is stored in `g_config_active` [source/blender/imbuf/intern/colormanagement.cc:119-123]().
*   **Processors**: The system creates `ocio::CPUProcessor` for software-based pixel manipulation [source/blender/imbuf/intern/colormanagement.cc:140-144]() and uses GLSL shaders for high-performance GPU-based display transforms [source/blender/imbuf/opencolorio/intern/libocio/libocio_display_processor.cc:1-1](). The `ColormanageProcessor` class encapsulates these transformations [source/blender/imbuf/IMB_colormanagement.hh:27-27]().
*   **Roles**: Standardized color spaces are assigned to roles such as `OCIO_ROLE_DATA`, `OCIO_ROLE_SCENE_LINEAR`, and `OCIO_ROLE_COLOR_PICKING` [source/blender/imbuf/intern/colormanagement.cc:147-155](). These roles are exposed via `IMB_colormanagement_role_colorspace_name_get()` [source/blender/imbuf/IMB_colormanagement.hh:130-130]().
*   **Built-in Fallbacks**: Blender can detect if a color space is scene-linear or sRGB by testing it against known identity transforms [source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.cc:176-181](), [source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.cc:183-188]().
*   **CICP Support**: For video and HDR workflows, Blender supports CICP (Coding-Independent Code Points) for describing color spaces [source/blender/imbuf/IMB_colormanagement.hh:161-167]().

For details, see [OpenColorIO and Color Spaces](#15.1).

## Image Buffer and Media I/O

The `ImBuf` struct is the fundamental unit of image data in Blender. It supports various pixel formats, including `byte_buffer` (RGBA8) and `float_buffer` (RGBA32), and manages GPU texture synchronization via the `ImBufGPU` structure [source/blender/imbuf/IMB_imbuf_types.hh:136-161]() within the `ImageRuntime` [source/blender/blenkernel/BKE_image.hh:67-96]().

### Media I/O and FFmpeg
Blender relies on **FFmpeg** for reading and writing movie files. The `movie_read.cc` and `movie_write.cc` [source/blender/imbuf/movie/intern/movie_write.cc:10-10]() logic encapsulates the complexities of stream management and codec selection.

*   **Reading**: The `MovieReader` structure maintains the FFmpeg context (`pFormatCtx`, `pCodecCtx`) for frame-by-frame access.
*   **Writing**: The system handles container-specific extensions (e.g., `.mp4`, `.mov`, `.mkv`) [source/blender/imbuf/movie/intern/movie_write.cc:94-155]() and supports HDR metadata injection during the encoding process [source/blender/imbuf/movie/intern/movie_write.cc:161-213]().
*   **Metadata**: Image and movie metadata (EXIF, FFmpeg tags) is managed via the `IMB_metadata` API [source/blender/imbuf/IMB_imbuf_types.hh:246-246]().

### Code Entity Map: ImBuf and Media
This diagram bridges high-level I/O concepts to the specific code structures and functions.

```mermaid
graph LR
    subgraph "Core Data Structures"
        IBuf["ImBuf (struct)"]
        ImageID["Image (ID struct)"]
        MovieReader["MovieReader (struct)"]
        ImBufGPU["ImBufGPU (struct)"]
        ImageRuntime["bke::ImageRuntime (struct)"]
        MovieWriter["MovieWriter (struct)"]
    end

    subgraph "I/O Implementations"
        MovieWriteCC["movie_write.cc"]
        MovieReadCC["movie_read.cc"]
        BKEImageCC["image.cc"]
        IMBImbufHH["IMB_imbuf.hh"]
    end

    subgraph "Key Functions"
        MOV_open_file["MOV_open_file()"]
        BKE_image_free_buffers["BKE_image_free_buffers()"]
        probe_video_colorspace["probe_video_colorspace()"]
        add_hdr_mastering_display_metadata["add_hdr_mastering_display_metadata()"]
        IMB_allocImBuf["IMB_allocImBuf()"]
        IMB_load_image_from_filepath["IMB_load_image_from_filepath()"]
        IMB_save_image["IMB_save_image()"]
        IMB_ensure_host_buffer["IMB_ensure_host_buffer()"]
    end

    ImageID -- "contains" --> ImageRuntime
    ImageRuntime -- "manages cache of" --> IBuf
    IBuf -- "contains" --> ImBufGPU
    IBuf -- "allocated by" --> IMB_allocImBuf[source/blender/imbuf/IMB_imbuf.hh:130-130]()
    ImageID -- "acquires" --> BKE_image_acquire_ibuf[source/blender/blenkernel/BKE_image.hh:197-197]()
    MovieReadCC -- "uses" --> MOV_open_file
    MovieReadCC -- "determines" --> probe_video_colorspace
    MovieWriteCC -- "uses" --> MovieWriter
    MovieWriter -- "writes metadata" --> add_hdr_mastering_display_metadata[source/blender/imbuf/movie/intern/movie_write.cc:161-161]()
    BKEImageCC -- "frees" --> BKE_image_free_buffers
    IMBImbufHH -- "loads" --> IMB_load_image_from_filepath[source/blender/imbuf/IMB_imbuf.hh:63-63]()
    IMBImbufHH -- "saves" --> IMB_save_image[source/blender/imbuf/IMB_imbuf.hh:70-70]()
    IMBImbufHH -- "syncs GPU" --> IMB_ensure_host_buffer[source/blender/imbuf/IMB_imbuf.hh:167-167]()
```
Sources: [source/blender/imbuf/movie/intern/movie_read.cc:142-177](), [source/blender/imbuf/movie/intern/movie_write.cc:161-213](), [source/blender/blenkernel/intern/image.cc:190-218](), [source/blender/blenkernel/BKE_image.hh:108-108](), [source/blender/imbuf/IMB_imbuf_types.hh:136-161](), [source/blender/blenkernel/BKE_image.hh:67-96](), [source/blender/imbuf/IMB_imbuf.hh:130-130](), [source/blender/imbuf/IMB_imbuf.hh:63-63](), [source/blender/imbuf/IMB_imbuf.hh:70-70](), [source/blender/imbuf/IMB_imbuf.hh:167-167](), [source/blender/imbuf/movie/intern/movie_write.hh:48-90]()

For details, see [Image Buffer and Media I/O](#15.2).

## Pipeline Integration

Color management and image buffers are integrated across multiple subsystems:

*   **View3D Navigation**: The NDOF (3D Mouse) system uses viewport information to calculate pan speeds and leveling, which affects how images are perceived during navigation.
*   **UI Integration**: The `SpaceImage` editor manages zoom and aspect ratios for displaying `ImBuf` data, with runtime state stored in `ImageRuntime` [source/blender/blenkernel/BKE_image.hh:72-73]().
*   **Render Result**: Render slots in the `Image` ID type store `RenderResult` pointers, which contain the actual pixel data generated by engines like Cycles or EEVEE. The `RenderResult` itself contains `ImBuf` instances for each render pass.
*   **Partial Updates**: To optimize GPU performance, the system tracks "dirty" regions of an image for partial texture updates using `imbuf::partial_update::Tracker` [source/blender/imbuf/IMB_imbuf_types.hh:231-232]().

Sources: [source/blender/editors/space_view3d/view3d_navigate_view_ndof.cc:78-87](), [source/blender/blenkernel/BKE_image.hh:72-73](), [source/blender/blenkernel/intern/image.cc:168-170](), [source/blender/render/intern/render_result.cc:198-206](), [source/blender/imbuf/IMB_imbuf_types.hh:231-232]()

---

