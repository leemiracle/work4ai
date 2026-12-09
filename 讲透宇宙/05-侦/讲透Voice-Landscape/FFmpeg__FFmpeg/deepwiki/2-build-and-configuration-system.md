<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · page 2 Build and Configuration System · fetched 2026-12-09 -->

# Build and Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Changelog](Changelog)
- [Makefile](Makefile)
- [compat/android/math.h](compat/android/math.h)
- [compat/windows/makedef](compat/windows/makedef)
- [configure](configure)
- [doc/Makefile](doc/Makefile)
- [doc/examples/Makefile](doc/examples/Makefile)
- [doc/filters.texi](doc/filters.texi)
- [doc/general_contents.texi](doc/general_contents.texi)
- [ffbuild/common.mak](ffbuild/common.mak)
- [ffbuild/library.mak](ffbuild/library.mak)
- [libavcodec/Makefile](libavcodec/Makefile)
- [libavcodec/adpcm.c](libavcodec/adpcm.c)
- [libavcodec/allcodecs.c](libavcodec/allcodecs.c)
- [libavcodec/codec_desc.c](libavcodec/codec_desc.c)
- [libavcodec/codec_id.h](libavcodec/codec_id.h)
- [libavcodec/internal.h](libavcodec/internal.h)
- [libavcodec/utils.c](libavcodec/utils.c)
- [libavcodec/version.h](libavcodec/version.h)
- [libavfilter/Makefile](libavfilter/Makefile)
- [libavfilter/af_whisper.c](libavfilter/af_whisper.c)
- [libavfilter/allfilters.c](libavfilter/allfilters.c)
- [libavfilter/vf_fruc_vulkan.c](libavfilter/vf_fruc_vulkan.c)
- [libavfilter/vf_libplacebo.c](libavfilter/vf_libplacebo.c)
- [libavfilter/vf_owdenoise.c](libavfilter/vf_owdenoise.c)
- [libavfilter/vf_premultiply.c](libavfilter/vf_premultiply.c)
- [libavfilter/vf_vignette.c](libavfilter/vf_vignette.c)
- [libavfilter/vulkan/fruc_grayscale.comp.glsl](libavfilter/vulkan/fruc_grayscale.comp.glsl)
- [libavfilter/vulkan/fruc_interpolate.comp.glsl](libavfilter/vulkan/fruc_interpolate.comp.glsl)
- [libavfilter/wavelet97.c](libavfilter/wavelet97.c)
- [libavfilter/wavelet97.h](libavfilter/wavelet97.h)
- [libavutil/internal.h](libavutil/internal.h)
- [libavutil/mips/libm_mips.h](libavutil/mips/libm_mips.h)
- [libavutil/xga_font_data.c](libavutil/xga_font_data.c)
- [libavutil/xga_font_data.h](libavutil/xga_font_data.h)
- [libswscale/ops_chain.c](libswscale/ops_chain.c)
- [libswscale/ops_chain.h](libswscale/ops_chain.h)
- [libswscale/ops_memcpy.c](libswscale/ops_memcpy.c)
- [libswscale/x86/Makefile](libswscale/x86/Makefile)
- [libswscale/x86/ops.c](libswscale/x86/ops.c)
- [libswscale/x86/ops_common.asm](libswscale/x86/ops_common.asm)
- [libswscale/x86/ops_float.asm](libswscale/x86/ops_float.asm)
- [libswscale/x86/ops_include.asm](libswscale/x86/ops_include.asm)
- [libswscale/x86/ops_int.asm](libswscale/x86/ops_int.asm)
- [tools/Makefile](tools/Makefile)

</details>



FFmpeg's build and configuration system governs which components—codecs, formats, filters, protocols, and libraries—are compiled and included in the final build. It provides flexibility to customize builds for different platforms, licensing requirements, and functionality needs. The system comprises two main parts:

1. **The Configure Script**: A POSIX shell script responsible for detecting system features, processing user options, and generating configuration outputs.
2. **The Makefile System**: Uses the configuration outputs to selectively compile and link only the enabled components via conditional compilation flags.

The configure script outputs files like `ffbuild/config.h` (C preprocessor macros) and `ffbuild/config.mak` (makefile variables) that are widely used throughout the build. Registration source files such as `libavcodec/allcodecs.c` use these macros to expose only enabled components for runtime discovery.

---

## Configure Script and Build Options

The `configure` script [configure:1-55]() orchestrates environment detection, option parsing, and creation of configuration headers and makefiles. It handles a wide range of options spanning standard installation paths, licensing toggles (`--enable-gpl`, `--enable-nonfree`), feature flags, and fine-grained component controls (e.g., enabling or disabling specific encoders, decoders, multiplexers, and demuxers).

For detailed configuration options, external library detection, build customization, compat/ shims, `ffbuild/` utilities, and preset files, see [Configure Script and Build Options](#2.1).

```mermaid
graph TB
    START["configure [configure:1-55]"] --> PARSE["Parse options & arguments"]
    PARSE --> DETECT["Detect target OS, arch, compiler"]
    DETECT --> PROBE["Probe capabilities & external libs"]
    PROBE --> GENERATE["Generate ffbuild/config.h & ffbuild/config.mak"]
    
    GENERATE --> CFG_H["ffbuild/config.h (#define CONFIG_...)"]
    GENERATE --> CFG_MAK["ffbuild/config.mak (CONFIG_...=yes)"]
```
**Diagram: Configure Script Execution and Output Generation**  
Sources: `configure` [configure:1-55]()

---

## Component Registration System

FFmpeg relies on a centralized registration and discovery architecture to make codecs, filters, and formats available at runtime without hardcoding monolithic initialization paths. Using `CONFIG_` preprocessor macros generated by the configure script, source files like `libavcodec/allcodecs.c`, `libavfilter/allfilters.c`, and format registration files selectively compile references to specific component structures (such as `FFCodec` instances).

For details on how codecs, filters, and formats are registered and discovered via `allcodecs.c`, `allfilters.c`, `allformats.c`, and `CONFIG_` macros, see [Component Registration System](#2.2).

```mermaid
graph TD
    subgraph "Code Entity Space"
        CONFIG_MACRO["CONFIG_H264_DECODER"]
        FFCODEC_SYM["ff_h264_decoder [libavcodec/allcodecs.c:151]"]
        MAKEFILE_OBJ["OBJS-$(CONFIG_H264_DECODER) [libavcodec/Makefile:70-111]"]
    end
    
    CONFIG_MACRO -->|guards compilation| FFCODEC_SYM
    CONFIG_MACRO -->|controls object list| MAKEFILE_OBJ
    FFCODEC_SYM -->|registers component| RUNTIME["Runtime Codec Discovery"]
```
**Diagram: Component Registration and Build Macro Association**  
Sources: `libavcodec/allcodecs.c` [libavcodec/allcodecs.c:1-175](), `libavcodec/Makefile` [libavcodec/Makefile:1-111]()

```mermaid
graph LR
    subgraph "Build System Mapping"
        CFG["configure"] -->|defines| MACRO["CONFIG_H264_DECODER"]
        MACRO -->|controls| MAKEFILE["libavcodec/Makefile"]
        MACRO -->|guards| REG["libavcodec/allcodecs.c"]
    end
```
**Diagram: Build System Variable Flow to Registration Sources**  
Sources: `configure` [configure:1-55](), `libavcodec/Makefile` [libavcodec/Makefile:1-111](), `libavcodec/allcodecs.c` [libavcodec/allcodecs.c:1-175]()

---

