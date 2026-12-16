<!-- source: DeepWiki mcp.deepwiki.com · repo vgmstream/vgmstream · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [doc/FORMATS.md](doc/FORMATS.md)
- [doc/TXTH.md](doc/TXTH.md)
- [doc/TXTP.md](doc/TXTP.md)
- [src/Makefile](src/Makefile)
- [src/base/mixer.c](src/base/mixer.c)
- [src/base/mixer.h](src/base/mixer.h)
- [src/base/mixer_ops_common.c](src/base/mixer_ops_common.c)
- [src/base/mixer_ops_fade.c](src/base/mixer_ops_fade.c)
- [src/base/mixer_priv.h](src/base/mixer_priv.h)
- [src/base/mixing.c](src/base/mixing.c)
- [src/base/mixing.h](src/base/mixing.h)
- [src/base/mixing_commands.c](src/base/mixing_commands.c)
- [src/base/mixing_macros.c](src/base/mixing_macros.c)
- [src/base/rc.h](src/base/rc.h)
- [src/base/render.c](src/base/render.c)
- [src/base/render.h](src/base/render.h)
- [src/base/sbuf.c](src/base/sbuf.c)
- [src/base/sbuf.h](src/base/sbuf.h)
- [src/coding/coding.h](src/coding/coding.h)
- [src/coding/ima_decoder.c](src/coding/ima_decoder.c)
- [src/formats.c](src/formats.c)
- [src/layout/blocked.c](src/layout/blocked.c)
- [src/layout/flat.c](src/layout/flat.c)
- [src/layout/interleave.c](src/layout/interleave.c)
- [src/layout/layered.c](src/layout/layered.c)
- [src/layout/layout.h](src/layout/layout.h)
- [src/layout/segmented.c](src/layout/segmented.c)
- [src/libvgmstream.vcxproj](src/libvgmstream.vcxproj)
- [src/libvgmstream.vcxproj.filters](src/libvgmstream.vcxproj.filters)
- [src/meta/genh.c](src/meta/genh.c)
- [src/meta/meta.h](src/meta/meta.h)
- [src/meta/ngc_dsp_std.c](src/meta/ngc_dsp_std.c)
- [src/meta/txth.c](src/meta/txth.c)
- [src/meta/txth_streamfile.h](src/meta/txth_streamfile.h)
- [src/meta/txtp.c](src/meta/txtp.c)
- [src/streamfile.c](src/streamfile.c)
- [src/streamfile.h](src/streamfile.h)
- [src/streamtypes.h](src/streamtypes.h)
- [src/util.c](src/util.c)
- [src/util.h](src/util.h)
- [src/vgmstream.c](src/vgmstream.c)
- [src/vgmstream.h](src/vgmstream.h)
- [src/vgmstream_init.c](src/vgmstream_init.c)
- [src/vgmstream_types.h](src/vgmstream_types.h)
- [winamp/in_vgmstream.c](winamp/in_vgmstream.c)

</details>


This page defines key terms, jargon, abbreviations, and domain concepts specific to the vgmstream codebase. It aims to provide a comprehensive reference for developers and users to understand the internal workings and terminology used throughout the project.

## VGMSTREAM
The central data structure in the vgmstream library, defined as `VGMSTREAM` [src/vgmstream.h:163-163](). It encapsulates all necessary information to play a video game audio stream, including its format, decoding parameters, looping points, and current playback state. A `VGMSTREAM` object is created after successful format detection and parsing of an audio file.

**Key fields:**
*   `channels`: Number of audio channels [src/vgmstream.h:165-165]().
*   `sample_rate`: Playback sample rate in Hz [src/vgmstream.h:166-166]().
*   `num_samples`: Total number of samples in the stream [src/vgmstream.h:167-167]().
*   `coding_type`: The audio encoding type (e.g., PCM, ADPCM, Vorbis) [src/vgmstream.h:168-168](). See `coding_t` [src/vgmstream_types.h:6-6]() for possible values.
*   `layout_type`: The data layout of the audio stream (e.g., interleaved, blocked) [src/vgmstream.h:169-169](). See `layout_t` for possible values.
*   `meta_type`: The metadata format detected (e.g., ADX, BRSTM, TXTH) [src/vgmstream.h:170-170](). See `meta_t` for possible values.
*   `loop_flag`, `loop_start_sample`, `loop_end_sample`: Parameters for audio looping [src/vgmstream.h:173-175]().
*   `interleave_block_size`: Size of data blocks for interleaved formats [src/vgmstream.h:179-179]().
*   `num_streams`, `stream_index`: For multi-stream formats (subsongs) [src/vgmstream.h:188-189]().

**Lifecycle:**
1.  **Initialization:** A `VGMSTREAM` object is typically created by `init_vgmstream_from_STREAMFILE` [src/vgmstream.c:40-40](), which calls `detect_vgmstream_format` [src/vgmstream.c:41-41]() to identify the format and populate the structure.
2.  **Preparation:** `prepare_vgmstream` [src/vgmstream.c:45-45]() performs sanity checks on the parsed data (e.g., `num_samples`, `sample_rate`, loop points) and applies some initial configurations.
3.  **Setup:** `setup_vgmstream` [src/vgmstream.c:132-132]() saves the initial state for seeking and resets.
4.  **Playback:** The `render_vgmstream` function [src/base/render.c:10-10]() uses the `VGMSTREAM` object's parameters to decode and output audio samples.
5.  **Reset:** `reset_vgmstream` [src/vgmstream.c:173-173]() restores the `VGMSTREAM` to its initial state, useful for seeking to the beginning.
6.  **Cleanup:** `close_vgmstream` [src/vgmstream.c:790-790]() frees allocated resources.

```mermaid
graph TD
    A[User Request: Play File] --> B{open_stdio_streamfile};
    B --> C[STREAMFILE Object];
    C --> D[init_vgmstream_from_STREAMFILE];
    D --> E[detect_vgmstream_format];
    E --> F{Format-Specific init_vgmstream_XYZ};
    F --> G[Populate VGMSTREAM Object];
    G --> H[prepare_vgmstream];
    H --> I[setup_vgmstream];
    I --> J[Ready VGMSTREAM for Playback];
    J --> K[render_vgmstream (Playback Loop)];
    K --> L[close_vgmstream];
```
Sources:
*   src/vgmstream.c
*   src/vgmstream.h
*   src/vgmstream_types.h
*   src/base/render.c

## STREAMFILE
An abstract I/O interface defined in `streamfile.h` [src/streamfile.h:1-1]() that provides a unified way to read data from various sources (e.g., disk files, memory buffers, compressed archives, virtual files). It uses a wrapper composition pattern, allowing different functionalities (like buffering, clamping, or multi-file access) to be layered on top of a base I/O mechanism.

**Key functions:**
*   `open_streamfile`: Creates a new `STREAMFILE` object [src/streamfile.c:10-10]().
*   `read_streamfile`: Reads data from the stream [src/streamfile.c:19]().
*   `get_streamfile_size`: Returns the total size of the stream [src/streamfile.c:19]().
*   `get_streamfile_offset`: Returns the current read offset [src/streamfile.c:19]().
*   `seek_streamfile`: Changes the current read offset [src/streamfile.c:19]().
*   `close_streamfile`: Closes the stream and frees resources [src/streamfile.c:19]().

**Wrapper Composition:**
`STREAMFILE` objects can be composed to add functionality:
*   **`buffer_streamfile`**: Adds a read buffer for performance [src/streamfile.c:19]().
*   **`clamp_streamfile`**: Restricts reads to a specific range within the underlying stream [src/streamfile.c:19]().
*   **`io_streamfile`**: Provides a generic interface for custom I/O operations [src/streamfile.c:19]().
*   **`multifile_streamfile`**: Allows treating multiple physical files as a single logical stream [src/streamfile.c:19]().

```mermaid
graph TD
    A[Base I/O: stdio_streamfile] --> B[buffer_streamfile];
    B --> C[clamp_streamfile];
    C --> D[multifile_streamfile];
    D --> E[io_streamfile];
    E --> F[Any STREAMFILE operation];
```
Sources:
*   src/streamfile.h
*   src/streamfile.c

## meta
Refers to the metadata format of an audio file. In vgmstream, `meta_t` [src/vgmstream_types.h:600-600]() is an enum that identifies the specific header or container format of a video game audio file. Each `meta_t` value corresponds to a dedicated parser function (e.g., `init_vgmstream_adx` for `meta_ADX` [src/meta/meta.h:17-17](), `init_vgmstream_brstm` for `meta_BRSTM` [src/meta/meta.h:26-26]()) responsible for extracting audio parameters from the file's header. These parsers are located in the `src/meta` directory.

Sources:
*   src/vgmstream_types.h
*   src/meta/meta.h

## coding
Refers to the audio encoding or codec used for the raw audio data. `coding_t` [src/vgmstream_types.h:6-6]() is an enum that specifies the compression algorithm (e.g., PCM, ADPCM, Vorbis, XMA). The `src/coding` directory contains the decoder implementations for these various audio codecs. For example, `decode_ngc_dsp` [src/coding/coding.h:60-60]() handles Nintendo DSP ADPCM.

Sources:
*   src/vgmstream_types.h
*   src/coding/coding.h

## layout
Describes how audio data is arranged within a file, particularly for multi-channel or multi-block streams. `layout_t` [src/vgmstream_types.h:690-690]() is an enum defining different data organization patterns. The `src/layout` directory contains functions that manage reading data according to these layouts.

**Types of layouts:**
*   **`layout_none`**: Simple, contiguous data for each channel.
*   **`layout_interleave`**: Channels are interleaved at a fixed block size [src/layout/interleave.c:1-1]().
*   **`layout_blocked`**: Data is organized into blocks, often with headers, and may contain multiple channels or interleaved data within blocks [src/layout/blocked.c:1-1]().
*   **`layout_segmented`**: Audio is split into multiple segments, each potentially with its own parameters [src/layout/segmented.c:1-1]().
*   **`layout_layered`**: Multiple audio streams are played simultaneously, often for music layers [src/layout/layered.c:1-1]().

Sources:
*   src/vgmstream_types.h
*   src/layout/layout.h
*   src/layout/interleave.c
*   src/layout/blocked.c
*   src/layout/segmented.c
*   src/layout/layered.c

## subsong
A distinct audio track or stream within a single file. Many video game audio formats can contain multiple logical songs or sound effects in one physical file. vgmstream supports selecting and playing individual subsongs.

*   The `VGMSTREAM` struct contains `num_streams` (total subsongs) and `stream_index` (the currently selected subsong, 1-based) [src/vgmstream.h:188-189]().
*   Plugins like the Winamp plugin (`in_vgmstream.c`) handle subsong selection, often by parsing special syntax in the filename (e.g., `file.fsb|1` for the first subsong) [winamp/in_vgmstream.c:105-116]().
*   The `TXTP` format also allows defining subsongs and their playback order.

Sources:
*   src/vgmstream.h
*   winamp/in_vgmstream.c

## TXTH (Text Header)
A plain text file format (`.txth` extension) that allows users to define custom audio formats for headerless or unsupported streams. It acts as a virtual header, providing all necessary parameters (codec, channels, sample rate, offsets, loop points, etc.) that vgmstream would normally read from a native header.

*   Defined in `src/meta/txth.c` [src/meta/txth.c:1-1]().
*   The `txth_header` struct [src/meta/txth.c:82-189]() stores all parsed parameters from the `.txth` file.
*   Supports various `txth_codec_t` [src/meta/txth.c:27-78]() values, mapping to internal `coding_t` types.
*   Can define complex layouts, including interleave, blocked data, and even multi-file setups.
*   The `init_vgmstream_txth` function [src/meta/txth.c:199-199]() parses the `.txth` file and creates a `VGMSTREAM` object.
*   A similar, older format is `GENH` [src/meta/genh.c:1-1](), which is a binary header.

Sources:
*   src/meta/txth.c
*   doc/TXTH.md
*   src/meta/genh.c

## TXTP (Text Playlist)
A plain text file format (`.txtp` extension) that allows users to create custom playlists or define complex playback behaviors for existing audio files. It can combine multiple audio files, specify looping, fading, mixing, and even layer different streams.

*   Defined in `src/meta/txtp.c` [src/meta/txtp.c:1-1]().
*   Allows commands for `loop`, `fade`, `volume`, `segment`, `layer`, and `subsong` selection.
*   Can reference other `.txtp` files or native audio files.
*   The `init_vgmstream_txtp` function [src/meta/txtp.c:19-19]() parses the `.txtp` file and constructs a `VGMSTREAM` object, potentially with multiple internal `VGMSTREAM` layers.

Sources:
*   src/meta/txtp.c
*   doc/TXTP.md

## blocked layout
A data layout where audio samples are organized into discrete blocks. Each block may contain data for one or more channels, and often includes a small header with metadata specific to that block (e.g., predictor coefficients, sample count). This layout is common in console audio formats.

*   Handled by `layout_blocked` [src/vgmstream_types.h:693-693]().
*   The `src/layout/blocked.c` file [src/layout/blocked.c:1-1]() contains the implementation for reading and processing blocked data.
*   Block headers often contain information needed to decode the samples within that block, such as ADPCM predictor/scale values.
*   `block_update` functions are crucial for advancing the read pointer and updating decoder state when moving to the next block.

Sources:
*   src/vgmstream_types.h
*   src/layout/blocked.c

## prefetch
A mechanism to read a small amount of data ahead of the current playback position. This is particularly useful for codecs that require future data to decode the current samples (e.g., some ADPCM variants that use look-ahead samples) or for optimizing I/O by reducing the number of read calls.

*   In vgmstream, prefetch is often managed by the layout handlers or specific codec implementations.
*   For example, some ADPCM decoders might read the next block's header to prepare for decoding.

## DARE (Digital Audio Realtime Engine)
Ubisoft's proprietary audio engine, primarily used in games developed by Ubisoft Montreal. It features a unique audio format family, often identified by `.sb` (sound bank) and `.bao` (audio data) files.

*   vgmstream includes parsers for DARE formats, such as `init_vgmstream_ubi_bao` [src/meta/ubi_bao.c:19-19]().
*   DARE formats often involve complex subsong structures, layering, and custom IMA ADPCM variants.

## BAO (Binary Audio Object)
A file extension commonly associated with Ubisoft's DARE audio engine. These files typically contain the raw audio data, often compressed with a custom IMA ADPCM variant, and are referenced by `.sb` (sound bank) files.

*   Parsed by `init_vgmstream_ubi_bao` [src/meta/ubi_bao.c:19-19]().
*   Often found alongside `.sb` files, which provide metadata and structure.

## SCHl (Sound CHunk List)
A chunk identifier used in some Electronic Arts (EA) audio formats, particularly in the EA-XAS (Electronic Arts eXtended Audio Stream) family. It typically points to a list of sound chunks or audio streams within a larger container file.

*   Part of the EA audio format ecosystem.
*   Handled by EA-specific parsers like `init_vgmstream_ea_xas` [src/meta/ea_xas.c:19-19]().

## EAAC (Electronic Arts Audio Codec)
A family of proprietary audio codecs developed and used by Electronic Arts. These codecs often have multiple versions and variations across different games and platforms.

*   vgmstream supports several EAAC variants, such as `coding_EA_XA` and `coding_EA_XAS_V0`/`V1` [src/vgmstream_types.h:58-63]().
*   Parsers for these formats are found in `src/meta/ea_eacs.c` [src/meta/ea_eacs.c:1-1](), `src/meta/ea_xas.c` [src/meta/ea_xas.c:1-1](), and related files.

## HCA subkey
A decryption key used in CRI Middleware's HCA (High Compression Audio) format. HCA files are often encrypted, and a specific subkey is required to decrypt and decode the audio. These subkeys can be derived from various sources or embedded within game executables.

*   The `init_vgmstream_hca_subkey` function [src/meta/meta.h:146-146]() allows specifying a subkey for HCA decryption.
*   Key management and decryption logic are handled in `src/coding/libs/clhca.h` [src/coding/libs/clhca.h:1-1]() and related files.

## sbuf (Sample Buffer)
A buffer used to store decoded audio samples, typically in a 16-bit PCM format. `sbuf_t` [src/base/sbuf.h:10-10]() is the internal type for these buffers.

*   Defined in `src/base/sbuf.h` [src/base/sbuf.h:1-1]().
*   `sbuf_init` [src/base/sbuf.c:10-10]() initializes an `sbuf_t`.
*   `sbuf_get_base` [src/base/sbuf.c:20-20]() retrieves the underlying sample array.
*   `sbuf_set_channels` [src/base/sbuf.c:30-30]() sets the number of channels.
*   `sbuf_set_size` [src/base/sbuf.c:40-40]() allocates memory for the buffer.
*   `sbuf_fill_silence` [src/base/sbuf.c:50-50]() fills the buffer with silence.
*   `sbuf_free` [src/base/sbuf.c:60-60]() frees the buffer.
*   Used extensively in the `render_vgmstream` [src/base/render.c:10-10]() function to hold decoded samples before mixing and output.

```mermaid
graph TD
    A[Decoder Output] --> B[sbuf_t];
    B --> C[Mixer];
    C --> D[Output (e.g., PCM16)];
```
Sources:
*   src/base/sbuf.h
*   src/base/sbuf.c
*   src/base/render.c

## mixing
The process of combining multiple audio streams or channels into a single output stream. In vgmstream, mixing is handled by the mixer component, which can apply various effects like volume adjustments, channel remapping, and fading.

*   The `src/base/mixing.h` [src/base/mixing.h:1-1]() and `src/base/mixer.h` [src/base/mixer.h:1-1]() headers define the mixing interface.
*   `mixing_init` [src/base/mixing.c:10-10]() initializes the mixer.
*   `mixing_render` [src/base/mixing.c:20-20]() performs the actual mixing operations.
*   The mixer supports commands for fading (`mixer_cmd_fade_in`, `mixer_cmd_fade_out` [src/base/mixer_ops_fade.c:10-10]()), volume control, and channel remapping.
*   `sbuf_t` buffers are used as input and output for mixing operations.

```mermaid
graph TD
    A[VGMSTREAM 1 (sbuf)] --> B[Mixer];
    C[VGMSTREAM 2 (sbuf)] --> B;
    D[VGMSTREAM N (sbuf)] --> B;
    B --> E[Output sbuf];
    E --> F[Final Output (e.g., Winamp)];
```
Sources:
*   src/base/mixing.h
*   src/base/mixing.c
*   src/base/mixer.h
*   src/base/mixer_ops_fade.c