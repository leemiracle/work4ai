<!-- source: DeepWiki mcp.deepwiki.com · repo vgmstream/vgmstream · page 7 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/changelog.py](.github/changelog.py)
- [.github/formats-info.py](.github/formats-info.py)
- [README.md](README.md)
- [cli/tools/txtp_dumper.py](cli/tools/txtp_dumper.py)
- [cli/tools/txtp_maker.py](cli/tools/txtp_maker.py)
- [cli/tools/txtp_segmenter.py](cli/tools/txtp_segmenter.py)
- [cli/tools/vrts.py](cli/tools/vrts.py)
- [doc/BUILD-LIB.md](doc/BUILD-LIB.md)
- [doc/BUILD.md](doc/BUILD.md)
- [doc/CMAKE.md](doc/CMAKE.md)
- [doc/DEV.md](doc/DEV.md)
- [doc/USAGE.md](doc/USAGE.md)
- [src/meta/atsl.c](src/meta/atsl.c)
- [src/meta/iivb.c](src/meta/iivb.c)
- [src/meta/ktsc.c](src/meta/ktsc.c)
- [src/meta/ktsr.c](src/meta/ktsr.c)
- [vspf.py](vspf.py)

</details>



This document provides an overview of vgmstream's development environment, source code organization, and contribution workflow. It is intended for developers who want to build vgmstream from source, add support for new audio formats, or contribute improvements to the project.

For detailed build instructions across platforms, see [Build System](#7.1). For a complete guide on implementing format parsers, see [Adding New Formats](#7.4).

---

## Development Environment

### Required Tools

The minimum toolchain depends on your target platform:

**All platforms:**
- Git (optional, for version numbering and source control)
- A C99-compatible compiler (GCC, Clang, or MSVC)
- Make or equivalent build system

**Windows:**
- Visual Studio 2019+ with C++ and MFC/ATL support (for foobar2000 plugin)
- OR MinGW-w64 with MSYS2/Git for Windows (for CLI/Winamp)
- PowerShell (for automated build scripts)

**Linux/macOS:**
- GCC or Clang
- pkg-config
- Development packages for optional codecs (libvorbis-dev, libmpg123-dev, libavcodec-dev, etc.)
- libao-dev (for vgmstream123 player)
- audacious-dev (for Audacious plugin)

**Build system tools:**
- CMake 3.6+ (recommended for all platforms)
- Autotools (autoconf, automake, libtool) for Linux
- MSBuild (bundled with Visual Studio) for Windows plugins

Sources: [doc/BUILD.md:1-114](), [README.md:1-102]()

---

## Repository Structure

```mermaid
graph TB
    ROOT["vgmstream/ (repository root)"]
    
    ROOT --> SRC["src/ (core library)"]
    ROOT --> CLI["cli/ (command-line tools)"]
    ROOT --> WINAMP["winamp/ (Winamp plugin)"]
    ROOT --> FB2K["fb2k/ (foobar2000 plugin)"]
    ROOT --> XMP["xmp/ (XMPlay plugin)"]
    ROOT --> AUD["audacious/ (Audacious plugin)"]
    ROOT --> DOC["doc/ (documentation)"]
    ROOT --> EXT_LIBS["ext_libs/ (external DLLs)"]
    ROOT --> EXT_INCLUDES["ext_includes/ (external headers)"]
    ROOT --> BUILD_SCRIPTS["Build scripts"]
    ROOT --> GITHUB_WORKFLOWS[".github/workflows/ (CI)"]
    
    SRC --> META["src/meta/ (format parsers)"]
    SRC --> CODING["src/coding/ (decoders)"]
    SRC --> LAYOUT["src/layout/ (data layouts)"]
    SRC --> BASE["src/base/ (core VGMSTREAM)"]
    SRC --> UTIL["src/util/ (utilities)"]
    
    META --> KTSR["ktsr.c"]
    META --> ATSL["atsl.c"]
    META --> IIVB["iivb.c"]
    META --> KTSC["ktsc.c"]
    META --> OTHERS["500+ other parsers"]
    
    BUILD_SCRIPTS --> MSVC_BUILD_BAT["msvc-build.bat"]
    BUILD_SCRIPTS --> MAKE_BUILD_CMAKE_SH["make-build-cmake.sh"]
    BUILD_SCRIPTS --> MAKEFILE["Makefile (root)"]
    
    DOC --> BUILD_MD["BUILD.md"]
    DOC --> CMAKE_MD["CMAKE.md"]
    DOC --> USAGE["USAGE.md"]
    DOC --> DEV_MD["DEV.md"]

    CLI --> CLI_TOOLS["cli/tools/ (Python scripts)"]
    CLI_TOOLS --> TXTP_MAKER["txtp_maker.py"]
    CLI_TOOLS --> TXTP_SEGMENTER["txtp_segmenter.py"]
    CLI_TOOLS --> VRTS["vrts.py"]
    
    GITHUB_WORKFLOWS --> VS_WIN_YML["vs-win.yml"]
    GITHUB_WORKFLOWS --> CMAKE_LX_MAC_WASM_YML["cmake-lx-mac-wasm.yml"]
```

The repository separates **core library code** (`src/`) from **user-facing components** (plugin directories) and **build infrastructure** (scripts and project files). The `src/` directory contains the format detection, decoding, and I/O systems that all components share.

**Key directories:**
- **src/meta/**: ~500 format parser files, one per format family (e.g., [src/meta/ktsr.c:1-784]())
- **src/coding/**: Codec implementations (ADPCM, Vorbis, FFmpeg wrappers, etc.)
- **src/layout/**: Layout handlers (interleaved, blocked, segmented, layered)
- **src/base/**: Core `VGMSTREAM` structure and playback functions
- **src/util/**: Helper functions (endianness, companion files, STREAMFILE wrappers)
- **ext_libs/**: Pre-compiled Windows DLLs for external codecs (FFmpeg, mpg123, libvorbis, etc.)
- **ext_includes/**: Headers for external libraries.
- **.github/workflows/**: GitHub Actions CI/CD workflows.
- **cli/tools/**: Python scripts for various utilities like `txtp_maker.py` [cli/tools/txtp_maker.py:1-112]() and `vrts.py` [cli/tools/vrts.py:1-158]().

Sources: [doc/DEV.md:90-109](), [src/meta/ktsr.c:1-784](), [src/meta/atsl.c:1-220](), [src/meta/iivb.c:1-35](), [src/meta/ktsc.c:1-60](), [cli/tools/txtp_maker.py:1-112](), [cli/tools/vrts.py:1-158]()

---

## Build Systems Overview

vgmstream supports multiple build systems to accommodate different platforms and workflows. The choice depends on your target and available tools:

| Build System | Platform | Use Case | Configuration |
|--------------|----------|----------|---------------|
| **CMake** | All | Recommended, cross-platform, most features | `cmake ..` then `make` or open project |
| **MSVC/Visual Studio** | Windows | Required for foobar2000, easiest for Windows | `msvc-build.bat` or open `vgmstream_full.sln` |
| **Autotools** | Linux/Unix | Traditional configure/make workflow | `./bootstrap && ./configure && make` |
| **Simple Makefiles** | Windows/Linux | Minimal, no auto-detection | `make vgmstream_cli` with manual flags |

**Quick start examples:**

Windows (MSVC):
```batch
# Run automated build script (downloads dependencies, compiles all components)
msvc-build.bat
# Output: ./bin/vgmstream-cli.exe, ./bin/in_vgmstream.dll, etc.
```

Linux (CMake):
```bash
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
make -j$(nproc)
# Output: build/cli/vgmstream-cli, build/audacious/vgmstream.so
```

For detailed instructions including dependency installation, compiler configuration, and troubleshooting, see [Build System](#7.1).

Sources: [doc/BUILD.md:1-114](), [doc/CMAKE.md:1-141](), [README.md:18-92]()

---

## Development Workflow

```mermaid
graph LR
    CLONE["Clone repository<br/>(git clone)"]
    DEPS["Install dependencies<br/>(libvorbis, FFmpeg, etc.)"]
    CONFIG["Configure build<br/>(cmake/configure/open .sln)"]
    BUILD["Build<br/>(make/msbuild)"]
    TEST["Test changes<br/>(run vgmstream-cli)"]
    DEBUG["Debug if needed<br/>(gdb/Visual Studio)"]
    COMMIT["Commit changes<br/>(git commit)"]
    PR["Submit pull request<br/>(GitHub)"]
    
    CLONE --> DEPS
    DEPS --> CONFIG
    CONFIG --> BUILD
    BUILD --> TEST
    TEST --> DEBUG
    DEBUG --> BUILD
    TEST --> COMMIT
    COMMIT --> PR
    
    style TEST fill:#f9f9f9
    style DEBUG fill:#f9f9f9
```

### Typical Development Cycle

1. **Clone and setup:**
   ```bash
   git clone https://github.com/vgmstream/vgmstream
   cd vgmstream
   # Install dependencies (see Build System page)
   ```

2. **Make changes:**
   - Add new format parser in `src/meta/yourformat.c`
   - Modify existing decoder in `src/coding/`
   - Update documentation in `doc/`

3. **Build and test:**
   ```bash
   # Rebuild after changes (CMake example)
   cd build
   make -j$(nproc)
   
   # Test on sample files
   ./cli/vgmstream-cli -m test_file.ext
   ./cli/vgmstream-cli -o output.wav test_file.ext
   ```

4. **Debug:**
   - Use logging: `#define VGM_DEBUG_OUTPUT` in code, check stderr
   - GDB on Linux: `gdb ./cli/vgmstream-cli`
   - Visual Studio debugger on Windows: set breakpoints in `.c` files

5. **Verify:**
   - Check that format detection works correctly
   - Verify audio decodes without glitches
   - Test loop points if applicable
   - Ensure no memory leaks (valgrind on Linux)

6. **Commit and submit:**
   ```bash
   git add src/meta/yourformat.c
   git commit -m "Add support for YOURFORMAT [Game Name]"
   git push origin your-branch
   # Open pull request on GitHub
   ```

**Important development notes:**
- If adding/removing source files, re-run CMake: `cmake ..` (configuration time file collection)
- Version numbers are auto-generated from Git tags if repository is cloned
- External libraries in `ext_libs/` are Windows-only; Linux uses system packages
- Test files should be small (<1MB) and legally redistributable when submitting examples

Sources: [doc/BUILD.md:18-100](), [doc/CMAKE.md:28-107](), [README.md:1-102]()

---

## Source Code Organization: Core Library

The `src/` directory implements the core vgmstream functionality as a library that plugins link against. Understanding this structure is essential for development.

```mermaid
graph TB
    INIT["init_vgmstream<br/>(format detection entry)"]
    
    INIT --> DETECT["detect_vgmstream_format()<br/>iterate init_vgmstream_functions[]"]
    
    DETECT --> PARSER_KTSR["init_vgmstream_ktsr()<br/>src/meta/ktsr.c"]
    DETECT --> PARSER_ATSL["init_vgmstream_atsl()<br/>src/meta/atsl.c"]
    DETECT --> PARSER_IIVB["init_vgmstream_iivb()<br/>src/meta/iivb.c"]
    DETECT --> PARSER_KTSC["init_vgmstream_ktsc()<br/>src/meta/ktsc.c"]
    DETECT --> PARSER_OTHER["500+ other parsers<br/>src/meta/*.c"]
    
    PARSER_KTSR --> VGMSTREAM_STRUCT["VGMSTREAM*<br/>(populated structure)"]
    PARSER_ATSL --> VGMSTREAM_STRUCT
    PARSER_IIVB --> VGMSTREAM_STRUCT
    PARSER_KTSC --> VGMSTREAM_STRUCT
    PARSER_OTHER --> VGMSTREAM_STRUCT
    
    VGMSTREAM_STRUCT --> SETUP["setup_vgmstream()<br/>prepare for playback"]
    SETUP --> RENDER["render_vgmstream()<br/>decode audio"]
    
    RENDER --> CODEC["Codec layer<br/>coding/*.c"]
    RENDER --> LAYOUT["Layout layer<br/>layout/*.c"]
    
    CODEC --> DECODER_NATIVE["Native decoders<br/>(ADPCM, DSP, PSX)"]
    CODEC --> DECODER_FFMPEG["FFmpeg wrapper<br/>(XMA, ATRAC, Opus)"]
    CODEC --> DECODER_VORBIS["Vorbis custom<br/>(Wwise, FSB)"]
    
    LAYOUT --> LAYOUT_INT["Interleaved"]
    LAYOUT --> LAYOUT_BLK["Blocked"]
    LAYOUT --> LAYOUT_SEG["Segmented"]
    LAYOUT --> LAYOUT_LAY["Layered"]
    
    DECODER_NATIVE --> STREAMFILE["STREAMFILE I/O<br/>util/streamfile.h"]
    DECODER_FFMPEG --> STREAMFILE
    DECODER_VORBIS --> STREAMFILE
    
    STREAMFILE --> SF_BUFFER["Buffer wrapper"]
    STREAMFILE --> SF_CLAMP["Clamp wrapper"]
    STREAMFILE --> SF_IO["I/O callback wrapper"]
    
    SF_BUFFER --> SF_STDIO["stdio/file I/O"]
    SF_CLAMP --> SF_STDIO
    SF_IO --> SF_STDIO
```

**Execution flow:**
1. Application calls `init_vgmstream()` with a file path
2. `detect_vgmstream_format()` tries each parser in `init_vgmstream_functions[]`
3. First matching parser populates `VGMSTREAM*` structure with format details
4. `render_vgmstream()` decodes audio using configured codec + layout
5. STREAMFILE abstraction handles all file I/O with composable wrappers

**Key files:**
- `src/base/decode.c`: `render_vgmstream()`, main decode loop
- `src/base/api.c`: High-level API (`libvgmstream_create()`, etc.)
- `src/vgmstream.h`: `VGMSTREAM` structure definition
- `src/formats.c`: `init_vgmstream_functions[]` array of all format parsers
- `src/util/streamfile.h`: STREAMFILE interface definition

Sources: [src/meta/ktsr.c:54-332](), [src/meta/atsl.c:1-220](), [src/meta/iivb.c:1-35](), [src/meta/ktsc.c:1-60]()

---

## Format Parser Implementation Pattern

When adding support for a new audio format, follow this established pattern used throughout the codebase:

```mermaid
graph TD
    START["init_vgmstream_yourformat(STREAMFILE* sf)"]
    
    START --> CHECK_MAGIC["Check magic bytes<br/>is_id32be(0x00, sf, 'MAGIC')"]
    CHECK_MAGIC -->|fail| RETURN_NULL["return NULL"]
    
    CHECK_MAGIC -->|pass| CHECK_EXT["Check extensions<br/>check_extensions(sf, 'ext1,ext2')"]
    CHECK_EXT -->|fail| RETURN_NULL
    
    CHECK_EXT -->|pass| PARSE_HEADER["Parse header<br/>read_u32le/be(), etc."]
    PARSE_HEADER --> SUBSONGS{"Has subsongs?"}
    
    SUBSONGS -->|yes| COUNT_SUBSONGS["Count unique subsongs<br/>iterate entries"]
    COUNT_SUBSONGS --> SELECT_TARGET["Select target_subsong<br/>from sf->stream_index"]
    
    SUBSONGS -->|no| ALLOCATE["allocate_vgmstream(channels, loop_flag)"]
    SELECT_TARGET --> ALLOCATE
    
    ALLOCATE --> SET_META["Set metadata<br/>vgmstream->sample_rate<br/>vgmstream->num_samples<br/>vgmstream->meta_type"]
    
    SET_META --> DETERMINE_CODEC["Determine codec<br/>from header fields"]
    
    DETERMINE_CODEC --> SUBFILE_CHECK{"Subfile?<br/>(RIFF/OGG/etc)"}
    
    SUBFILE_CHECK -->|yes| SETUP_SUBFILE["temp_sf = setup_subfile_streamfile()<br/>return init_vgmstream_riff(temp_sf)"]
    SETUP_SUBFILE --> RETURN_VGMSTREAM
    
    SUBFILE_CHECK -->|no| SETUP_CODEC["Setup codec<br/>vgmstream->coding_type<br/>init codec_data if needed"]
    
    SETUP_CODEC --> SETUP_LAYOUT["Setup layout<br/>vgmstream->layout_type"]
    
    SETUP_LAYOUT --> OPEN_STREAM["vgmstream_open_stream()<br/>open STREAMFILE"]
    
    OPEN_STREAM --> RETURN_VGMSTREAM["return vgmstream"]
    RETURN_VGMSTREAM --> END["Success"]
```

**Example from KTSR parser:**

```c
// src/meta/ktsr.c structure
VGMSTREAM* init_vgmstream_ktsr(STREAMFILE* sf) {
    // 1. Magic + extension check
    if (!is_id32be(0x00, sf, "KTSR")) return NULL;
    if (!check_extensions(sf, "ktsl2asbin,asbin")) return NULL;
    
    // 2. Parse header, handle subsongs
    ktsr_header_t ktsr = {0};
    if (!parse_ktsr(&ktsr, sf)) return NULL;
    
    // 3. Check for subfile (RIFF_ATRAC9, KOVS, KTSS, etc.)
    if (ktsr.codec == KOVS) {
        vgmstream = init_vgmstream_ktsr_sub(sf_b, info->st_offset, 
            &ktsr, init_vgmstream_ogg_vorbis, "kvs");
        return vgmstream;
    }
    
    // 4. Allocate and configure VGMSTREAM
    vgmstream = allocate_vgmstream(ktsr.channels, ktsr.loop_flag);
    if (!vgmstream) goto fail; // Added check for allocation failure
    vgmstream->sample_rate = ktsr.sample_rate;
    vgmstream->num_samples = ktsr.num_samples;
    vgmstream->meta_type = meta_KTSR;
    
    // 5. Setup codec (MSADPCM, DSP, ATRAC9, etc.)
    switch(ktsr.codec) {
        case MSADPCM:
            vgmstream->coding_type = coding_MSADPCM_mono;
            vgmstream->layout_type = layout_none;
            vgmstream->frame_size = read_u16le(ktsr.extra_offset + 0x02, sf_b);
            break;
        // ... other codecs
    }
    
    // 6. Open stream
    if (!vgmstream_open_stream_bf(vgmstream, sf_b, ktsr.stream_offsets[0], 1))
        goto fail;
    
    return vgmstream;

fail: // Added fail label for goto
    close_vgmstream(vgmstream);
    return NULL;
}
```

**Common patterns:**
- **Subfiles:** Many formats contain standard files (RIFF, OGG) - use `setup_subfile_streamfile()` + existing parser [src/meta/ktsr.c:218-220]()
- **Companion files:** Use `open_streamfile_by_ext()` for header+body splits [src/meta/ktsr.c:155-163]()
- **TXTM mappings:** For hardcoded companion names, use `read_filemap_file()` [src/meta/ktsr.c:148-150]()
- **Subsong iteration:** Parse all entries, count unique offsets, store target [src/meta/atsl.c:80-150]()
- **Segmented files:** Use `init_layout_segmented()` for intro+loop+outro (e.g., `src/meta/sps_n1.c`)

For complete format implementation guide, see [Adding New Formats](#7.4).

Sources: [src/meta/ktsr.c:54-332](), [src/meta/atsl.c:6-220](), [src/meta/iivb.c:1-35](), [src/meta/ktsc.c:1-60]()

---

## Build Output Artifacts

Different build configurations and platforms produce different output files:

```mermaid
graph TB
    BUILD["Build Process"]
    
    BUILD --> WINDOWS["Windows Build"]
    BUILD --> LINUX["Linux Build"]
    BUILD --> MACOS["macOS Build"]
    BUILD --> WEB["Web/WASM Build"]
    
    WINDOWS --> WIN_CLI["vgmstream-cli.exe<br/>(CLI converter)"]
    WINDOWS --> WIN_WINAMP["in_vgmstream.dll<br/>(Winamp plugin)"]
    WINDOWS --> WIN_FB2K["foo_input_vgmstream.fb2k-component<br/>(foobar2000 plugin)"]
    WINDOWS --> WIN_XMP["xmp-vgmstream.dll<br/>(XMPlay plugin)"]
    WINDOWS --> WIN_DLLS["External DLLs<br/>(libvorbis.dll, avcodec-vgmstream-59.dll, etc.)"]
    
    LINUX --> LIN_CLI["vgmstream-cli<br/>(CLI converter)"]
    LINUX --> LIN_V123["vgmstream123<br/>(CLI player with libao)"]
    LINUX --> LIN_AUD["vgmstream.so<br/>(Audacious plugin)"]
    LINUX --> LIN_LIB["libvgmstream.a / .so<br/>(static/shared library)"]
    
    MACOS --> MAC_CLI["vgmstream-cli<br/>(CLI converter)"]
    MACOS --> MAC_V123["vgmstream123<br/>(CLI player)"]
    
    WEB --> WEB_WASM["vgmstream-cli.wasm<br/>(WebAssembly binary)"]
    WEB --> WEB_JS["vgmstream-cli.js<br/>(JavaScript loader)"]
    
    style WIN_DLLS fill:#f9f9f9
    style LIN_LIB fill:#f9f9f9
```

**Typical output locations:**

| Platform | Build System | Output Directory | Key Files |
|----------|--------------|------------------|-----------|
| Windows | MSVC | `bin/` or `Release/` | `vgmstream-cli.exe`, `in_vgmstream.dll` |
| Windows | CMake+MinGW | `build/cli/`, `build/winamp/` | `vgmstream-cli.exe`, `in_vgmstream.dll` |
| Linux | CMake | `build/cli/`, `build/audacious/` | `vgmstream-cli`, `vgmstream.so` |
| Linux | Autotools | `cli/`, `audacious/` | `vgmstream-cli`, installed to `/usr/local/lib/` |
| macOS | CMake | `build/cli/` | `vgmstream-cli` |
| Web | Emscripten | `build/cli/` | `vgmstream-cli.wasm`, `vgmstream-cli.js` |

**External dependencies (Windows):**
Pre-compiled DLLs must be distributed with Windows executables. These are located in `ext_libs/` (source tree) or `bin/` (build output):
- `libvorbis.dll`, `libmpg123-0.dll` (required)
- `avcodec-vgmstream-59.dll`, `avformat-vgmstream-59.dll`, `avutil-vgmstream-57.dll`, `swresample-vgmstream-4.dll` (for FFmpeg codecs)
- `libatrac9.dll`, `libcelt-0061.dll`, `libcelt-0110.dll`, `libspeex-1.dll`, `libg719_decode.dll` (optional codecs)

On Linux, these are system libraries installed via package manager and linked at compile time.

Sources: [doc/BUILD.md:1-114](), [doc/USAGE.md:3-33](), [README.md:30-92]()

---

## Plugin Architecture

Each user-facing component (plugin or CLI) wraps the core library differently to integrate with its host application:

```mermaid
graph TB
    subgraph "Winamp Plugin (in_vgmstream.dll)"
        WA_ENTRY["winampGetInModule2()<br/>Export In_Module struct"]
        WA_ENTRY --> WA_INIT["winamp_Init()<br/>Load config, build extension list"]
        WA_ENTRY --> WA_ISOURS["winamp_IsOurFile()<br/>Format validation"]
        WA_ENTRY --> WA_PLAY["winamp_Play()<br/>Create decode thread"]
        WA_PLAY --> WA_DECODE["decode() thread<br/>libvgmstream_fill() loop"]
        WA_DECODE --> WA_OUTPUT["outMod->Write()<br/>Send to Winamp output"]
    end
    
    subgraph "foobar2000 Plugin (foo_input_vgmstream)"
        FB_ENTRY["DECLARE_COMPONENT_VERSION<br/>Component registration"]
        FB_ENTRY --> FB_INPUT["input_vgmstream class<br/>Implements input_impl"]
        FB_INPUT --> FB_OPEN["open() / get_info()<br/>libvgmstream_create()"]
        FB_INPUT --> FB_DECODE["decode() / run()<br/>libvgmstream_fill()"]
    end
    
    subgraph "CLI (vgmstream-cli)"
        CLI_MAIN["main(argc, argv)<br/>Parse arguments"]
        CLI_MAIN --> CLI_CONVERT["convert_file()<br/>libvgmstream_create()"]
        CLI_CONVERT --> CLI_WRITE["write_wav_file()<br/>libvgmstream_fill() loop"]
    end
    
    subgraph "Core Library (libvgmstream)"
        LIB_CREATE["libvgmstream_create()<br/>Allocate, init format"]
        LIB_FILL["libvgmstream_fill()<br/>Decode samples"]
        LIB_FREE["libvgmstream_free()<br/>Cleanup"]
    end
    
    WA_DECODE --> LIB_FILL
    FB_DECODE --> LIB_FILL
    CLI_WRITE --> LIB_FILL
    
    WA_INIT --> LIB_CREATE
    FB_OPEN --> LIB_CREATE
    CLI_CONVERT --> LIB_CREATE
```

**Integration points:**
- **Winamp:** Uses `In_Module` struct with function pointers, separate decode thread.
- **foobar2000:** Implements `input_impl` interface (C++), needs Visual Studio with ATL/MFC support.
- **XMPlay:** Exports `winampGetInModule2()` like Winamp, but with XMPlay-specific extensions.
- **Audacious:** Uses GLib and GTK, implements Audacious plugin API (C).
- **CLI:** Direct calls to libvgmstream API.

All components use `STREAMFILE` abstraction to open files appropriate to their environment (stdio, Win32 API, plugin callbacks).

Sources: [doc/USAGE.md:36-246](), [README.md:30-56]()

---

## Testing and Debugging

### Testing Checklist

When implementing or modifying format support:

1. **Format detection:**
   - [ ] Correct magic bytes checked
   - [ ] Appropriate extensions validated
   - [ ] Doesn't false-positive on other formats

2. **Metadata parsing:**
   - [ ] Sample rate, channels, sample count correct
   - [ ] Loop points accurate (if applicable)
   - [ ] Subsongs enumerated correctly (if applicable)

3. **Audio quality:**
   - [ ] No audible glitches or pops
   - [ ] Proper stereo separation (not swapped channels)
   - [ ] Loops seamlessly (if applicable)
   - [ ] Correct playback speed

4. **Edge cases:**
   - [ ] Handles files with 0 samples gracefully
   - [ ] Doesn't crash on truncated/corrupted files
   - [ ] Memory leaks checked (valgrind on Linux)
   - [ ] Large files don't overflow 32-bit integers

### Debugging Techniques

**Enable debug logging:**
```c
// In your format parser or decoder
#define VGM_DEBUG_OUTPUT
#include "vgmstream.h"

VGM_LOG("KTSR: parsed header, channels=%d, sample_rate=%d\n", 
    ktsr.channels, ktsr.sample_rate);
```

**Command-line testing:**
```bash
# Print metadata without decoding
vgmstream-cli -m file.ext

# Decode and check for errors (stderr)
vgmstream-cli -o test.wav file.ext 2> errors.txt

# Test specific subsong
vgmstream-cli -s 5 -m file.bank

# Force loop count for testing
vgmstream-cli -l 2.0 -f 5.0 file.ext
```

**Debugger breakpoints:**
- `init_vgmstream_yourformat()`: Format detection entry
- `parse_ktsr()` or similar: Header parsing logic
- `render_vgmstream()`: Decode loop
- `decode_*()` codec functions: Audio decoding
- `read_*()` STREAMFILE functions: I/O operations

**Memory debugging (Linux):**
```bash
valgrind --leak-check=full ./vgmstream-cli -o /dev/null test.ext
```

Sources: [src/meta/ktsr.c:462](), [doc/USAGE.md:44-68](), [README.md:42-58]()

---

## Contributing

### Submission Guidelines

Pull requests are welcome for:
- New format support (see [Adding New Formats](#7.4))
- Bug fixes
- Build system improvements
- Documentation updates

**Before submitting:**
1. Test your changes with sample files
2. Ensure code compiles on at least one platform
3. Follow existing code style (see below)
4. Update documentation if adding features
5. Include small test files (<1MB) if possible

### Code Style

vgmstream uses a loose C99 style with these conventions:

**Naming:**
- Functions: `snake_case` (e.g., `init_vgmstream_ktsr`)
- Structs/types: `snake_case_t` (e.g., `ktsr_header_t`)
- Macros: `SCREAMING_CASE` (e.g., `VGM_DEBUG_OUTPUT`)
- File names: Match primary function (e.g., `ktsr.c` for `init_vgmstream_ktsr()`)

**Structure:**
- Declare variables at block start (C89 style, for MSVC compatibility)
- Use `goto fail` for error cleanup
- Close allocated resources in reverse order
- Prefer stack allocation for small structs

**Example:**
```c
VGMSTREAM* init_vgmstream_yourformat(STREAMFILE* sf) {
    VGMSTREAM* vgmstream = NULL;
    STREAMFILE* temp_sf = NULL;
    
    /* checks */
    if (!is_id32be(0x00, sf, "MAGIC"))
        return NULL;
    if (!check_extensions(sf, "ext"))
        return NULL;
    
    /* parse header */
    uint32_t sample_rate = read_u32le(0x04, sf);
    
    /* allocate */
    vgmstream = allocate_vgmstream(channels, loop_flag);
    if (!vgmstream) goto fail;
    
    /* setup */
    vgmstream->sample_rate = sample_rate;
    
    return vgmstream;

fail:
    close_streamfile(temp_sf);
    close_vgmstream(vgmstream);
    return NULL;
}
```

**Comments:**
- Use `/* */` style (not `//`)
- Document complex logic and format quirks
- Include game names and platform in meta file comments

### Resources

- **GitHub Issues:** Bug reports and feature requests
- **Pull Requests:** Code contributions
- **Discussions:** General help and format identification
- **IRC/Discord:** Real-time development discussion (links in README)

**Useful references:**
- [FORMATS.md](https://github.com/vgmstream/vgmstream/blob/master/doc/FORMATS.md): List of supported formats
- [TXTH.md](https://github.com/vgmstream/vgmstream/blob/master/doc/TXTH.md): Adding formats without code
- [TXTP.md](https://github.com/vgmstream/vgmstream/blob/master/doc/TXTP.md): Runtime configuration system

Sources: [doc/DEV.md:1-89](), [src/meta/ktsr.c:54-75](), [src/meta/atsl.c:6-40](), [README.md:1-102]()

---

