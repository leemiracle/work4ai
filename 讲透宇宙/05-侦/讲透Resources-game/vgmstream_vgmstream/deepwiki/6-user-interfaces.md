<!-- source: DeepWiki mcp.deepwiki.com · repo vgmstream/vgmstream · page 6 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/vgmstream123.c](cli/vgmstream123.c)
- [cli/vgmstream_cli.c](cli/vgmstream_cli.c)
- [cli/vgmstream_cli.h](cli/vgmstream_cli.h)
- [cli/vgmstream_cli_utils.c](cli/vgmstream_cli_utils.c)
- [cli/vjson.h](cli/vjson.h)
- [doc/BUILD.md](doc/BUILD.md)
- [doc/CMAKE.md](doc/CMAKE.md)
- [doc/USAGE.md](doc/USAGE.md)
- [src/meta/atsl.c](src/meta/atsl.c)
- [src/meta/ktsc.c](src/meta/ktsc.c)
- [src/meta/ktsr.c](src/meta/ktsr.c)

</details>



This document provides an overview of the user-facing components that provide playback and conversion capabilities for vgmstream. These interfaces wrap the core libvgmstream library and present it through various platforms and use cases.

For details on specific user interfaces, see their dedicated pages:
- [vgmstream-cli Tool](#6.1) - Command-line WAV converter
- [vgmstream123 Player](#6.2) - Command-line audio player
- [Winamp Plugin](#6.3) - Windows media player plugin
- [foobar2000 Plugin](#6.4) - Windows audiophile player plugin
- [Other Plugins](#6.5) - XMPlay, Audacious, and platform-specific integrations
- [Tagging and Stream Info](#6.6) - Shared tagging and information display mechanisms

For information about the core library that all UIs use, see [Core Architecture](#2).

## Overview

vgmstream provides multiple user interfaces targeting different platforms and workflows. All interfaces share a common architecture: they wrap the libvgmstream core library, which handles format detection, decoding, and audio processing. The interfaces differ primarily in their output method (file vs. real-time playback), platform integration, and user interaction model.

### Available Interfaces

| Interface | Platform | Type | Primary Use Case |
|-----------|----------|------|------------------|
| vgmstream-cli | Cross-platform | CLI converter | Batch conversion to WAV files |
| vgmstream123 | Unix/Linux | CLI player | Real-time playback with libao |
| in_vgmstream | Windows | Winamp plugin | Media library and playback |
| foo_input_vgmstream | Windows | foobar2000 component | Audiophile playback and tagging |
| xmp-vgmstream | Windows | XMPlay plugin | Lightweight playback |
| vgmstream.so | Linux | Audacious plugin | GTK-based playback |

Sources: [README.md:32-37]()

## Common Architecture Pattern

All user interfaces follow the same initialization and playback pipeline:

```mermaid
graph TD
    UI["User Interface Layer<br/>(Winamp, CLI, etc)"]
    
    UI --> OPEN["open_streamfile()<br/>or platform-specific variant"]
    OPEN --> SF["libstreamfile_t*"]
    
    SF --> CONFIG["libvgmstream_config_t<br/>Loop count, fade time<br/>downmix, subsong"]
    
    CONFIG --> CREATE["libvgmstream_create()<br/>or libvgmstream_init() +<br/>libvgmstream_open_stream()"]
    
    CREATE --> VGM["libvgmstream_t*<br/>Initialized decoder"]
    
    VGM --> DECODE{Output Type}
    
    DECODE -->|File| FILE_LOOP["Loop:<br/>libvgmstream_fill() or<br/>libvgmstream_render()<br/>Write to file"]
    
    DECODE -->|Real-time| RT_LOOP["Loop:<br/>libvgmstream_fill()<br/>Send to audio device"]
    
    FILE_LOOP --> CLOSE["libvgmstream_free()"]
    RT_LOOP --> CLOSE
    
    CLOSE --> END["Cleanup"]
    
    style UI fill:#f9f9f9
    style VGM fill:#f9f9f9
    style CONFIG fill:#f9f9f9
```

**Diagram: Common UI Architecture**

Sources: [cli/vgmstream_cli.c:466-489](), [cli/vgmstream123.c:250-277]()

### STREAMFILE Abstraction

Each UI implements the STREAMFILE interface differently based on platform capabilities:

```mermaid
graph LR
    subgraph "Platform-Specific Implementations"
        STDIO["stdio Implementation<br/>libstreamfile_open_from_stdio()"]
        WINAMP["Winamp Implementation<br/>open_winamp_streamfile_by_ipath()"]
        FB2K["foobar2000 Implementation<br/>Uses file_ptr"]
    end
    
    subgraph "libvgmstream Core"
        SF_IFACE["STREAMFILE interface<br/>read(), get_size(), get_name()"]
    end
    
    STDIO --> SF_IFACE
    WINAMP --> SF_IFACE
    FB2K --> SF_IFACE
    
    SF_IFACE --> PARSERS["Format Parsers<br/>meta/ directory"]
```

**Diagram: STREAMFILE Platform Implementations**

- **CLI tools** use `libstreamfile_open_from_stdio()` for standard file I/O
- **Winamp** uses `open_winamp_streamfile_by_ipath()` to support protocols and Winamp's path format
- **foobar2000** uses custom implementation with `file_ptr` for Unicode support and archive extraction
- **XMPlay/Audacious** use platform-specific file APIs

Sources: [cli/vgmstream_cli.c:468]()

## Configuration System

All interfaces configure playback through `libvgmstream_config_t`. Each UI defines its own config structure and maps it to the library config:

```mermaid
graph TD
    subgraph "UI Configuration Structures"
        CLI_CFG["cli_config_t<br/>loop_count, fade_time<br/>subsong_index, downmix_channels<br/>ignore_loop, force_loop"]
        
        SONG_CFG["song_config_t (vgmstream123)<br/>min_time, loop_count<br/>fade_time, fade_delay<br/>play_forever"]
        
        WINAMP_CFG["winamp_settings_t<br/>loop_forever, loop_count<br/>fade_time, fade_delay<br/>ignore_loop, downmix_channels"]
    end
    
    subgraph "libvgmstream Core"
        VCFG["libvgmstream_config_t<br/>Unified configuration"]
    end
    
    CLI_CFG --> LOAD_CLI["load_vconfig()"]
    SONG_CFG --> LOAD_SONG["load_vconfig()"]
    WINAMP_CFG --> LOAD_WINAMP["load_vconfig()"]
    
    LOAD_CLI --> VCFG
    LOAD_SONG --> VCFG
    LOAD_WINAMP --> VCFG
    
    VCFG --> CREATE["libvgmstream_create()<br/>or libvgmstream_setup()"]
```

**Diagram: Configuration Mapping**

### Common Configuration Options

| Option | libvgmstream_config_t Field | Purpose |
|--------|----------------------------|---------|
| Loop count | `loop_count` | Number of times to repeat looped sections |
| Fade time | `fade_time` | Duration of fade-out after loops (seconds) |
| Fade delay | `fade_delay` | Delay before starting fade-out (seconds) |
| Ignore loop | `ignore_loop` | Play entire stream once, ignoring loop points |
| Force loop | `force_loop` | Enable looping even if file has no loop points |
| Really force loop | `really_force_loop` | Force loop even if file has explicit loop points |
| Play forever | `play_forever` | Loop indefinitely (requires `allow_play_forever = true`) |
| Downmix channels | `auto_downmix_channels` | Reduce channel count to specified maximum |
| Sample format | `force_sfmt` | Force output format (PCM16, PCM24, PCM32, float) |
| Stereo track | `stereo_track` | Select specific stereo pair from multi-channel file |

Sources: [cli/vgmstream_cli.h:19-30](), [cli/vgmstream123.c:78-95]()

### Configuration Loading Functions

Each UI implements a `load_vconfig()` function that maps UI-specific settings to `libvgmstream_config_t`:

**vgmstream-cli:**
```c
static void load_vconfig(libvgmstream_config_t* vcfg, cli_config_t* cfg)
```
[cli/vgmstream_cli.c:318-351]()

**vgmstream123:**
```c
static void load_vconfig(libvgmstream_config_t* vcfg, song_config_t* cfg, libvgmstream_t* vgmstream)
```
[cli/vgmstream123.c:191-222]()

## Audio Output Methods

Interfaces use different audio output strategies based on their use case:

```mermaid
graph TD
    VGMSTREAM["libvgmstream_t"]
    
    VGMSTREAM --> DECODE_TYPE{Output Method}
    
    DECODE_TYPE -->|File Writer| CLI["vgmstream-cli<br/>Write WAV file"]
    DECODE_TYPE -->|Real-time Player| V123["vgmstream123<br/>libao output"]
    DECODE_TYPE -->|Plugin| WINAMP["Winamp/foobar2000<br/>Plugin API output"]
    
    CLI --> WAV["WAV File Generation<br/>wav_make_header()<br/>wav_swap_samples_le()"]
    
    V123 --> AO["libao Device<br/>ao_play()<br/>set_sample_format()"]
    
    WINAMP --> OUT_MOD["output_module->Write()<br/>DSP processing<br/>Visualization"]
    
    WAV --> FILE["fwrite() to disk"]
    AO --> DEVICE["Audio device<br/>(ALSA, PulseAudio, etc)"]
    OUT_MOD --> WIN_DEVICE["Winamp output plugin<br/>(DirectSound, WASAPI, etc)"]
```

**Diagram: Audio Output Architectures**

Sources: [cli/vgmstream_cli.c:353-449](), [cli/vgmstream123.c:141-189]()

### File Output (vgmstream-cli)

The CLI tool writes decoded audio to WAV files using custom header generation. For details, see [vgmstream-cli Tool](#6.1).

**Key functions:**
- `wav_make_header()` - Creates RIFF WAV header with optional `smpl` chunk for loop metadata.
- `wav_swap_samples_le()` - Converts sample endianness for RIFF format.
- `write_file()` - Main decode loop writing to FILE*.

**WAV header structure (`wav_header_t`):**
```c
typedef struct {
    bool is_float;              // PCM or IEEE float
    int sample_size;            // 1, 2, 3, or 4 bytes
    int32_t sample_count;
    int32_t sample_rate;
    int channels;
    bool write_smpl_chunk;      // Include RIFF smpl chunk for loops
    int32_t loop_start;
    int32_t loop_end;
} wav_header_t;
```
Sources: [cli/vgmstream_cli.c:353-449]()

### Real-time Output (vgmstream123)

`vgmstream123` uses `libao` for cross-platform audio output. For details, see [vgmstream123 Player](#6.2).

**Initialization flow:**
1. `ao_initialize()` - Initialize `libao` library [cli/vgmstream123.c:776]().
2. `ao_default_driver_id()` - Select default output driver [cli/vgmstream123.c:777]().
3. `set_sample_format()` - Configure audio device with current format [cli/vgmstream123.c:141-189]().
4. `ao_open_live()` or `ao_open_file()` - Open audio device [cli/vgmstream123.c:178-180]().

**Playback loop:**
```c
while (!vgmstream->decoder->done && !interrupted) {
    int err = libvgmstream_fill(vgmstream, buffer, max_buffer_samples);
    wav_swap_samples_le(buf, vgmstream->format->channels * buf_samples, sample_size);
    if (!ao_play(device, buf, buf_bytes)) {
        // error handling
    }
}
```
[cli/vgmstream123.c:376-433]()

Sources: [cli/vgmstream123.c:141-189](), [cli/vgmstream123.c:280-468]()

### Plugin Output (Winamp/foobar2000)

Media player plugins use the host application's output module. For details, see [Winamp Plugin](#6.3) and [foobar2000 Plugin](#6.4).

**Winamp architecture:**
- Decode thread (`decode()` function) runs separately from UI.
- Output via `input_module.outMod->Write()`.
- DSP processing via `input_module.dsp_dosamples()`.
- Visualization data via `input_module.SAAddPCMData()` and `input_module.VSAAddPCMData()`.

Sources: [README.md:33]()

## Subsong Handling

Many game audio formats contain multiple subsongs (tracks) in a single file. All UIs support subsong selection.

```mermaid
graph TD
    FILE["Game Audio File<br/>Multiple subsongs"]
    
    FILE --> DETECT["libvgmstream_create()<br/>with subsong_index parameter"]
    
    DETECT --> CHECK{subsong_count > 1?}
    
    CHECK -->|No| SINGLE["Play single stream<br/>subsong_index = 0"]
    
    CHECK -->|Yes| MULTI["Multiple subsongs available<br/>subsong_count field set"]
    
    MULTI --> UI_CHOICE{UI Behavior}
    
    UI_CHOICE -->|CLI -s N| CLI_SINGLE["Play specified subsong"]
    UI_CHOICE -->|CLI -S N| CLI_RANGE["Play subsongs 1 to N<br/>or all if N=0"]
    UI_CHOICE -->|Winamp| SPLIT["split_subsongs()<br/>Add all to playlist"]
    UI_CHOICE -->|vgmstream123 -s N| V123_SINGLE["Play specified subsong"]
    UI_CHOICE -->|vgmstream123 -S N| V123_RANGE["Play subsongs 1 to N"]
    
    SPLIT --> PLAYLIST["Playlist entries:<br/>file.ext|$s=1<br/>file.ext|$s=2<br/>..."]
```

**Diagram: Subsong Selection Flow**

### CLI Subsong Options

**vgmstream-cli:**
- `-s N` - Select subsong N [cli/vgmstream_cli.c:162-164]().
- `-S N` - Select end subsong (0 for all) [cli/vgmstream_cli.c:165-171]().
- Range processing via `convert_subsongs()`.

**vgmstream123:**
- `-s N` - Play subsong N.
- `-S N` - Play up to subsong N.
- Range processing in `play_standard()`.

Sources: [cli/vgmstream_cli.c:162-171](), [cli/vgmstream123.c:825-834]()

### Winamp Subsong Splitting

Winamp automatically adds all subsongs to the playlist using a fakename format. For details, see [Winamp Plugin](#6.3).

**Format:** `filename|$s=N`

Example: `bgm.fsb|$s=1`, `bgm.fsb|$s=2`, etc.

The `split_subsongs()` function handles this:
```c
if (split_subsongs(filename, stream_index, vgmstream)) {
    libvgmstream_free(vgmstream);
    vgmstream = NULL;
    return 1;
}
```
The fakename is parsed by `parse_fn_string()` and `parse_fn_int()` to extract subsong index.

Sources: [doc/USAGE.md:138-144]()

## Tag Support

For a comprehensive overview of tagging and stream information, see [Tagging and Stream Info](#6.6).

### M3U Tag Files

vgmstream supports external tag files (typically `!tags.m3u`) in extended M3U format.

**Format:**
```
# Comment
::TITLE=Track Name
::ARTIST=Artist Name
::ALBUM=Album Name
path/to/file.ext
```

**CLI usage:**
- `-t` flag reads tags from `!tags.m3u` [cli/vgmstream_cli.c:198-199]().
- `print_tags()` function displays found tags [cli/vgmstream_cli_utils.c:191-206]().

**Tag API:**
```c
libvgmstream_tags_t* tags = libvgmstream_tags_init(sf_tags);
libvgmstream_tags_find(tags, filename);
while (libvgmstream_tags_next_tag(tags)) {
    // tags->key, tags->val
}
libvgmstream_tags_free(tags);
```
Sources: [cli/vgmstream_cli.c:198-199](), [cli/vgmstream_cli_utils.c:191-206]()

### vgmstream123 Extended M3U

vgmstream123 supports extended M3U playlists with vgmstream-specific metadata. For details, see [vgmstream123 Player](#6.2).

**Format:**
```m3u
#EXT-X-VGMSTREAM:FADETIME=10.0,LOOPCOUNT=2.0,FADEDELAY=0.0,STREAMINDEX=1
path/to/file.ext
```

**Supported parameters:**
- `FADETIME` - Fade duration in seconds
- `FADEDELAY` - Fade delay in seconds
- `LOOPCOUNT` - Number of loops
- `STREAMINDEX` - Subsong index

The `play_playlist()` function parses these tags and applies them per-file [cli/vgmstream123.c:470-546]().

Sources: [cli/vgmstream123.c:500-525]()

## Title Generation

All interfaces can generate display titles from filenames and stream metadata.

```mermaid
graph TD
    INPUT["Filename + libvgmstream_t"]
    
    INPUT --> TITLE_CFG["libvgmstream_title_t config<br/>force_title<br/>subsong_range<br/>remove_extension"]
    
    TITLE_CFG --> GET_TITLE["libvgmstream_get_title()"]
    
    GET_TITLE --> CHECK{stream_name present?}
    
    CHECK -->|Yes| USE_STREAM["Use format->stream_name"]
    CHECK -->|No| USE_FILE["Use filename"]
    
    USE_STREAM --> FORMAT["Format with subsong info<br/>if subsong_range=true"]
    USE_FILE --> FORMAT
    
    FORMAT --> CLEAN["Remove extension<br/>if remove_extension=true"]
    
    CLEAN --> OUTPUT["Display title"]
```

**Diagram: Title Generation Flow**

**CLI usage:**
- `-T` flag prints title [cli/vgmstream_cli.c:194-196]().
- `print_title()` function [cli/vgmstream_cli_utils.c:172-187]().

**Output filename wildcards (CLI):**
- `?n` - Stream name or filename [cli/vgmstream_cli_utils.c:70-81]()
- `?f` - Input filename [cli/vgmstream_cli_utils.c:84-93]()
- `?s` - Subsong number [cli/vgmstream_cli_utils.c:96-110]()
- `?0Ns` - Zero-padded subsong number [cli/vgmstream_cli_utils.c:112-126]()

Example: `vgmstream-cli -o "?f#?02s.wav" file.fsb` produces `file#01.wav`, `file#02.wav`, etc.

Sources: [cli/vgmstream_cli.c:194-196](), [cli/vgmstream_cli_utils.c:47-139]()

## Build Configuration

### CMake

The build system primarily uses CMake to configure and build vgmstream's components, including the user interfaces.

```mermaid
graph TD
    CMAKE_CONFIG["CMake Configuration<br/>(cmake ..)"]
    
    CMAKE_CONFIG --> USE_MPEG["USE_MPEG (BOOL)"]
    CMAKE_CONFIG --> USE_VORBIS["USE_VORBIS (BOOL)"]
    CMAKE_CONFIG --> USE_FFMPEG["USE_FFMPEG (BOOL)"]
    CMAKE_CONFIG --> USE_G7221["USE_G7221 (BOOL)"]
    CMAKE_CONFIG --> USE_G719["USE_G719 (BOOL)"]
    CMAKE_CONFIG --> USE_ATRAC9["USE_ATRAC9 (BOOL)"]
    CMAKE_CONFIG --> USE_SPEEX["USE_SPEEX (BOOL)"]
    CMAKE_CONFIG --> USE_CELT["USE_CELT (BOOL)"]
    
    CMAKE_CONFIG --> BUILD_CLI["BUILD_CLI (BOOL)"]
    CMAKE_CONFIG --> BUILD_VGMSTREAM123["BUILD_VGMSTREAM123 (BOOL)"]
    CMAKE_CONFIG --> BUILD_WINAMP["BUILD_WINAMP (BOOL)"]
    CMAKE_CONFIG --> BUILD_FOOBAR2000["BUILD_FOOBAR2000 (BOOL)"]
    CMAKE_CONFIG --> BUILD_XMPLAY["BUILD_XMPLAY (BOOL)"]
    CMAKE_CONFIG --> BUILD_AUDACIOUS["BUILD_AUDACIOUS (BOOL)"]
    
    BUILD_CLI --> VGMSTREAM_CLI["vgmstream-cli executable"]
    BUILD_VGMSTREAM123 --> VGMSTREAM123["vgmstream123 executable"]
    BUILD_WINAMP --> IN_VGMSTREAM_DLL["in_vgmstream.dll"]
    BUILD_FOOBAR2000 --> FOO_INPUT_VGMSTREAM_DLL["foo_input_vgmstream.dll"]
    BUILD_XMPLAY --> XMP_VGMSTREAM_DLL["xmp-vgmstream.dll"]
    BUILD_AUDACIOUS --> VGMSTREAM_SO["vgmstream.so"]
    
    VGMSTREAM_CLI --> LIBVGMSTREAM_A["libvgmstream.a"]
    VGMSTREAM123 --> LIBVGMSTREAM_A
    IN_VGMSTREAM_DLL --> LIBVGMSTREAM_A
    FOO_INPUT_VGMSTREAM_DLL --> LIBVGMSTREAM_A
    XMP_VGMSTREAM_DLL --> LIBVGMSTREAM_A
    VGMSTREAM_SO --> LIBVGMSTREAM_A
```

**Diagram: CMake Build Options for User Interfaces**

**Dependencies:**
- `vgmstream-cli`: `libvgmstream` only.
- `vgmstream123`: `libvgmstream` + `libao`.
- Plugins: `libvgmstream` + specific player SDKs/headers.

Sources: [doc/CMAKE.md:122-141]()

### Autotools (CLI tools)

The CLI tools can also use Autotools for cross-platform building:

```makefile
bin_PROGRAMS = vgmstream-cli

if HAVE_LIBAO
bin_PROGRAMS += vgmstream123
endif
```
Sources: [doc/BUILD.md:43]()

### Core Library Makefile

The core library provides static and shared library targets:

```makefile
libvgmstream.a: $(OBJECTS)
	$(AR) crs libvgmstream.a $(OBJECTS)

libvgmstream.so: $(OBJECTS)
	$(LD) -shared -o libvgmstream.so $(OBJECTS)
```
Sources: [doc/BUILD.md:43]()

## Platform-Specific Features

### Windows Unicode Support (CLI)

On Windows, `vgmstream-cli` uses a custom `wmain()` entry point for Unicode filename support:

```c
int wmain(int argc, wchar_t** argv_w) {
    uint32_t codepage = windows_setup_codepage_utf8();
    
    // Convert wchar_t** to char** UTF-8
    bool ok = windows_wargs_to_args_stack(argc, argv_w, argv_stack, ...);
    if (ok) {
        main_result = main(argc, argv_stack);
    }
    
    windows_restore_codepage(codepage);
    return main_result;
}
```
[cli/vgmstream_cli.c:718-722]()

This allows proper handling of non-ASCII filenames on Windows. The conversion happens in two passes: first trying stack allocation, then heap allocation if needed.

Sources: [cli/vgmstream_cli.c:704-722]()

### Compressed File Support (vgmstream123)

`vgmstream123` can decompress files on-the-fly on Unix-like systems. For details, see [vgmstream123 Player](#6.2).

**Supported formats:**
- `.bz2` - bzip2 (`bzip2 -cd`)
- `.gz` - gzip (`gzip -cd`)
- `.lzma` - LZMA (`lzma -cd`)
- `.xz` - XZ (`xz -cd`)

The `play_compressed_file()` function creates a temporary file and pipes decompression through shell commands [cli/vgmstream123.c:548-628]().

Sources: [cli/vgmstream123.c:548-628](), [cli/vgmstream123.c:664-679]()

### Interrupt Handling (vgmstream123)

`vgmstream123` implements graceful interrupt handling on Unix. For details, see [vgmstream123 Player](#6.2).

```c
signal(SIGHUP,  interrupt_handler);
signal(SIGINT,  interrupt_handler);
signal(SIGQUIT, interrupt_handler);
```
[cli/vgmstream123.c:772-774]()

Double-interrupt within 1 second exits immediately, while single interrupt stops current file and continues to next [cli/vgmstream123.c:115-136]().

Sources: [cli/vgmstream123.c:115-136](), [cli/vgmstream123.c:772-774]()

## Summary

vgmstream's user interfaces demonstrate consistent architectural patterns while adapting to different platform requirements:

| Aspect | CLI Tools | Media Player Plugins |
|--------|-----------|---------------------|
| **Output** | File (WAV) or stdout | Real-time to audio device |
| **Threading** | Single-threaded | Multi-threaded (decode thread) |
| **Subsongs** | Manual selection or range | Automatic playlist expansion |
| **Tags** | Optional display | Full integration with media library |
| **Configuration** | Command-line flags | GUI preferences + INI files |
| **Platform** | Cross-platform | Platform-specific |

All interfaces share the same core initialization pattern (STREAMFILE → libvgmstream_config_t → libvgmstream_create → decode loop) but differ in their integration with the host environment and user interaction model.

For implementation details of specific interfaces, refer to their dedicated pages:
- [vgmstream-cli Tool](#6.1)
- [vgmstream123 Player](#6.2)
- [Winamp Plugin](#6.3)
- [foobar2000 Plugin](#6.4)
- [Other Plugins](#6.5)
- [Tagging and Stream Info](#6.6)

---

