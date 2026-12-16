<!-- source: DeepWiki mcp.deepwiki.com · repo vgmstream/vgmstream · page 4 Decoding Systems · fetched 2026-11-16 -->

# Decoding Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/base/codec_info.c](src/base/codec_info.c)
- [src/base/codec_info.h](src/base/codec_info.h)
- [src/base/decode.c](src/base/decode.c)
- [src/base/decode.h](src/base/decode.h)
- [src/base/render.c](src/base/render.c)
- [src/base/render.h](src/base/render.h)
- [src/base/seek.c](src/base/seek.c)
- [src/coding/ka1a_decoder.c](src/coding/ka1a_decoder.c)
- [src/layout/blocked.c](src/layout/blocked.c)
- [src/layout/flat.c](src/layout/flat.c)
- [src/layout/interleave.c](src/layout/interleave.c)
- [src/layout/layered.c](src/layout/layered.c)
- [src/layout/layout.h](src/layout/layout.h)
- [src/layout/segmented.c](src/layout/segmented.c)

</details>



## Purpose and Scope

This page documents vgmstream's multi-layer decoding architecture, which separates audio data access (layouts) from audio decompression (codecs). This separation allows any codec to work with any layout, enabling support for complex audio formats without code duplication.

For information about format detection and metadata parsing, see [Format Parsers](#3). For details on layout implementations, see [Layout Types](#4.1). For native codec implementations, see [Native Codecs](#4.2).

---

## Architecture Overview

vgmstream's decoding system consists of three conceptual layers that work together during playback:

```mermaid
graph TD
    subgraph "Application Layer"
        APP["render_vgmstream2()"]
    end
    
    subgraph "Layout Layer"
        LAYOUT_DISPATCH["Layout Dispatcher<br/>base/render.c"]
        LAYOUT_NONE["layout_none<br/>Direct sequential"]
        LAYOUT_INT["layout_interleave<br/>Channel-based offsets"]
        LAYOUT_BLOCKED["layout_blocked_*<br/>Variable block handling"]
        LAYOUT_SEG["layout_segmented<br/>Multi-stream chaining"]
        LAYOUT_LAY["layout_layered<br/>Parallel mixing"]
    end
    
    subgraph "Codec Layer"
        CODEC_DISPATCH["Codec Dispatcher<br/>base/decode.c"]
        NATIVE["Native Decoders<br/>coding/*.c"]
        FFMPEG["FFmpeg Wrapper<br/>coding/ffmpeg_decoder.c"]
        VORBIS["Vorbis Wrapper<br/>coding/ogg_vorbis_decoder.c"]
        MPEG["MPEG Wrapper<br/>coding/mpeg_decoder.c"]
    end
    
    subgraph "Data Access Layer"
        SF["STREAMFILE Interface<br/>ch[].streamfile"]
        DECRYPT["Decryption Wrappers<br/>io_custom_streamfile"]
    end
    
    APP --> LAYOUT_DISPATCH
    LAYOUT_DISPATCH --> LAYOUT_NONE
    LAYOUT_DISPATCH --> LAYOUT_INT
    LAYOUT_DISPATCH --> LAYOUT_BLOCKED
    LAYOUT_DISPATCH --> LAYOUT_SEG
    LAYOUT_DISPATCH --> LAYOUT_LAY
    
    LAYOUT_NONE --> CODEC_DISPATCH
    LAYOUT_INT --> CODEC_DISPATCH
    LAYOUT_BLOCKED --> CODEC_DISPATCH
    LAYOUT_SEG --> CODEC_DISPATCH
    LAYOUT_LAY --> CODEC_DISPATCH
    
    CODEC_DISPATCH --> NATIVE
    CODEC_DISPATCH --> FFMPEG
    CODEC_DISPATCH --> VORBIS
    CODEC_DISPATCH --> MPEG
    
    NATIVE --> SF
    FFMPEG --> SF
    VORBIS --> SF
    MPEG --> SF
    
    SF --> DECRYPT
```

**Sources:** [src/vgmstream.h:151-244](), [src/base/render.c](), [src/base/decode.c]()

### Layer Responsibilities

| Layer | Responsibility | Configured By |
|-------|---------------|---------------|
| **Layout Layer** | Determines which bytes to read from which channels at which offsets | `vgmstream->layout_type` |
| **Codec Layer** | Decompresses raw bytes into PCM samples | `vgmstream->coding_type` |
| **Data Access Layer** | Handles I/O, decryption, deblocking, and other transformations | `vgmstream->ch[].streamfile` |

The key insight is that layouts and codecs are **orthogonal**: any codec can work with any layout. For example, NGC DSP ADPCM can be used with interleaved layout (standard), blocked layout (EA games), or segmented layout (intro + loop).

---

## Codec Types and Categories

vgmstream supports over 100 codec types defined in the `coding_t` enumeration. These fall into several categories:

### Codec Type Enumeration

```mermaid
graph LR
    subgraph "PCM Codecs"
        PCM16LE["coding_PCM16LE"]
        PCM16BE["coding_PCM16BE"]
        PCM8["coding_PCM8"]
        PCMFLOAT["coding_PCMFLOAT"]
    end
    
    subgraph "ADPCM Codecs"
        DSP["coding_NGC_DSP"]
        PSX["coding_PSX"]
        IMA["coding_IMA"]
        MSADPCM["coding_MSADPCM"]
        XBOX_IMA["coding_XBOX_IMA"]
    end
    
    subgraph "Proprietary Codecs"
        ADX["coding_CRI_ADX"]
        HCA["coding_CRI_HCA"]
        EA_XA["coding_EA_XA"]
        MTAF["coding_MTAF"]
    end
    
    subgraph "External Library Codecs"
        VORBIS["coding_OGG_VORBIS<br/>coding_VORBIS_custom"]
        MPEG["coding_MPEG_custom<br/>coding_MPEG_layer3"]
        FFMPEG["coding_FFmpeg"]
        ATRAC9["coding_ATRAC9"]
    end
    
    subgraph "Transform Codecs"
        HCA2["coding_CRI_HCA<br/>(MDCT-based)"]
        TAC["coding_TAC<br/>(tri-Ace)"]
        BINKA["coding_BINKA"]
    end
```

**Sources:** [src/vgmstream_types.h:6-196](), [src/formats.c:829-1002]()

### Codec Categories

| Category | Examples | Implementation | Characteristics |
|----------|----------|----------------|-----------------|
| **PCM** | PCM16LE, PCM8, PCMFLOAT | Direct copy | No decompression needed |
| **ADPCM** | NGC_DSP, PSX, IMA, MSADPCM | Native decoders | 4-bit compression, frame-based |
| **Proprietary** | CRI ADX, CRI HCA, EA XA | Native decoders | Company-specific algorithms |
| **Standard** | Vorbis, MPEG, Opus | External libraries | Industry-standard codecs |
| **Transform** | ATRAC9, BINKA, TAC | External/native | Frequency-domain compression |

**Sources:** [src/vgmstream_types.h:6-196](), [src/coding/coding.h:1-450]()

---

## Decode Flow

The decode flow follows a hierarchical dispatch pattern where the layout determines data access, then the codec performs decompression:

### Main Decode Loop

```mermaid
graph TD
    START["render_vgmstream2()<br/>base/render.c"] --> LOOP_CHECK{"samples_done <<br/>sample_count?"}
    
    LOOP_CHECK -->|No| CALC_TODO["Calculate samples_to_do<br/>Min of: remaining, tmpbuf size"]
    CALC_TODO --> LAYOUT_DECODE["render_layout()<br/>base/render.c"]
    
    LAYOUT_DECODE --> LAYOUT_SWITCH{"vgmstream->layout_type"}
    
    LAYOUT_SWITCH -->|"layout_none"| DECODE_DIRECT["Direct decode_vgmstream()<br/>base/decode.c"]
    LAYOUT_SWITCH -->|"layout_interleave"| INTERLEAVE["Calculate per-channel offsets<br/>+ interleave_block_size"]
    LAYOUT_SWITCH -->|"layout_blocked"| BLOCKED["render_layout_blocked()<br/>layout/blocked.c"]
    LAYOUT_SWITCH -->|"layout_segmented"| SEGMENTED["render_layout_segmented()<br/>layout/segmented.c"]
    LAYOUT_SWITCH -->|"layout_layered"| LAYERED["render_layout_layered()<br/>layout/layered.c"]
    
    INTERLEAVE --> DECODE_DIRECT
    BLOCKED --> BLOCK_UPDATE["block_update()<br/>Parse block headers"]
    BLOCK_UPDATE --> DECODE_DIRECT
    SEGMENTED --> SEG_DECODE["Decode from active segment<br/>Switch at boundaries"]
    LAYERED --> LAY_DECODE["Decode all layers<br/>Mix into output"]
    
    DECODE_DIRECT --> CODEC_SWITCH{"vgmstream->coding_type"}
    
    CODEC_SWITCH -->|"PCM"| PCM_DEC["decode_pcm16le/be()<br/>coding/pcm_decoder.c"]
    CODEC_SWITCH -->|"ADPCM"| ADPCM_DEC["decode_ngc_dsp()<br/>decode_psx()<br/>decode_*_ima()"]
    CODEC_SWITCH -->|"External"| EXT_DEC["decode_vorbis_custom()<br/>decode_mpeg_custom()<br/>decode_ffmpeg()"]
    
    PCM_DEC --> UPDATE_POS["Update offsets<br/>vgmstream->current_sample++<br/>ch[].offset += frame_size"]
    ADPCM_DEC --> UPDATE_POS
    EXT_DEC --> UPDATE_POS
    SEG_DECODE --> UPDATE_POS
    LAY_DECODE --> UPDATE_POS
    
    UPDATE_POS --> MIX_CHECK{"Mixer enabled?"}
    MIX_CHECK -->|Yes| APPLY_MIX["mixer_process()<br/>base/mixer.c"]
    MIX_CHECK -->|No| FADE_CHECK
    APPLY_MIX --> FADE_CHECK{"Fade active?"}
    
    FADE_CHECK -->|Yes| APPLY_FADE["Apply fade calculation<br/>fade_left samples"]
    FADE_CHECK -->|No| LOOP_POS_CHECK
    APPLY_FADE --> LOOP_POS_CHECK{"Loop point<br/>reached?"}
    
    LOOP_POS_CHECK -->|Yes| LOOP_HANDLE["Handle loop:<br/>Check loop_target<br/>Reset or fade"]
    LOOP_POS_CHECK -->|No| SAMPLES_DONE
    LOOP_HANDLE --> SAMPLES_DONE["samples_done += samples_to_do"]
    
    SAMPLES_DONE --> LOOP_CHECK
    LOOP_CHECK -->|Yes| RETURN["Return samples_done"]
```

**Sources:** [src/base/render.c:34-112](), [src/base/decode.c:1-203](), [src/layout/flat.c:13-40](), [src/layout/interleave.c:154-197](), [src/layout/blocked.c:30-103](), [src/layout/segmented.c:32-103](), [src/layout/layered.c:25-73]()

### Decoder Dispatch Mechanism

The `decode_vgmstream()` function in [src/base/decode.c]() uses a large switch statement to dispatch to codec-specific decoders:

```mermaid
graph TD
    DISPATCH["decode_vgmstream()<br/>base/decode.c:15-16"]
    
    DISPATCH --> SWITCH{"switch(coding_type)"}
    
    SWITCH -->|"coding_PCM16LE"| PCM16LE["for each ch:<br/>decode_pcm16le(stream, outbuf,<br/>channelspacing, first_sample, samples_to_do)"]
    
    SWITCH -->|"coding_NGC_DSP"| DSP["for each ch:<br/>decode_ngc_dsp(stream, outbuf,<br/>channelspacing, first_sample, samples_to_do)"]
    
    SWITCH -->|"coding_PSX"| PSX["for each ch:<br/>decode_psx(stream, outbuf,<br/>channelspacing, first_sample, samples_to_do,<br/>is_badflags, config)"]
    
    SWITCH -->|"coding_OGG_VORBIS"| VORBIS["decode_vorbis_custom(vgmstream,<br/>outbuf, samples_to_do)"]
    
    SWITCH -->|"coding_FFmpeg"| FFMPEG["decode_ffmpeg(vgmstream,<br/>outbuf, samples_to_do, channels)"]
    
    PCM16LE --> FRAME["Per-frame decode:<br/>Read bytes from ch[].streamfile<br/>at ch[].offset"]
    DSP --> FRAME
    PSX --> FRAME
    VORBIS --> FRAME
    FFMPEG --> FRAME
    
    FRAME --> STATE["Update decoder state:<br/>ch[].adpcm_history1_16<br/>ch[].adpcm_history2_16<br/>ch[].offset += frame_size"]
```

**Sources:** [src/base/decode.c:15-16](), [src/base/codec_info.c:5-117]()

---

## Decoder Selection and Initialization

Format parsers select and configure codecs during the initialization phase. The codec type is stored in `vgmstream->coding_type` and determines which decoder function is called during playback.

### Codec Configuration During Format Parsing

```mermaid
graph TD
    META["Format Parser<br/>meta/*.c<br/>init_vgmstream_*()"] --> ALLOC["allocate_vgmstream(channels, loop_flag)"]
    
    ALLOC --> VGMS["VGMSTREAM* vgmstream<br/>calloc'd structure"]
    
    META --> READ_HDR["Read format header:<br/>codec ID, channels,<br/>sample_rate, etc."]
    
    READ_HDR --> MAP_CODEC{"Map format ID<br/>to coding_t"}
    
    MAP_CODEC -->|"RIFF fmt=0x0002"| SET_MSADPCM["vgmstream->coding_type =<br/>coding_MSADPCM"]
    MAP_CODEC -->|"DSP header"| SET_DSP["vgmstream->coding_type =<br/>coding_NGC_DSP"]
    MAP_CODEC -->|"XMA2 chunk"| SET_XMA["vgmstream->coding_type =<br/>coding_FFmpeg"]
    MAP_CODEC -->|"ADX signature"| SET_ADX["vgmstream->coding_type =<br/>coding_CRI_ADX"]
    
    SET_MSADPCM --> SET_PARAMS["Set codec params:<br/>frame_size<br/>block_align<br/>codec_config"]
    SET_DSP --> SET_PARAMS
    SET_XMA --> SET_PARAMS
    SET_ADX --> SET_PARAMS
    
    SET_PARAMS --> INIT_CODEC{"Needs codec_data?"}
    
    INIT_CODEC -->|"FFmpeg"| INIT_FF["init_ffmpeg_offset(sf, start, size)<br/>Returns ffmpeg_codec_data*"]
    INIT_CODEC -->|"Vorbis"| INIT_VORB["init_vorbis_custom(sf, start, type)<br/>Returns vorbis_custom_codec_data*"]
    INIT_CODEC -->|"HCA"| INIT_HCA["init_hca(sf, start, key)<br/>Returns hca_codec_data*"]
    INIT_CODEC -->|"Native ADPCM"| NO_CODEC["codec_data = NULL<br/>(state in ch[])"]
    
    INIT_FF --> STORE_DATA["vgmstream->codec_data = data"]
    INIT_VORB --> STORE_DATA
    INIT_HCA --> STORE_DATA
    NO_CODEC --> STORE_DATA
    
    STORE_DATA --> SET_LAYOUT["vgmstream->layout_type =<br/>layout_interleave/blocked/etc."]
    
    SET_LAYOUT --> OPEN_STREAM["vgmstream_open_stream(vgmstream, sf, start_offset)"]
    
    OPEN_STREAM --> RETURN["return vgmstream"]
```

**Sources:** [src/base/decode.c:209-228]()

### Example: NGC DSP Configuration

In [src/meta/ngc_dsp_std.c](), the parser configures NGC DSP ADPCM:

1. **Codec Selection** ([src/meta/ngc_dsp_std.c:100-150]()):
   - Read DSP header magic
   - Set `vgmstream->coding_type = coding_NGC_DSP`

2. **Coefficient Reading** ([src/meta/ngc_dsp_std.c:200-250]()):
   - Call `dsp_read_coefs_be(vgmstream, sf, 0x1C, 0x60)`
   - Populates `vgmstream->ch[i].adpcm_coef[16]`

3. **History Reading** ([src/meta/ngc_dsp_std.c:300-350]()):
   - Call `dsp_read_hist_be(vgmstream, sf, 0x3C, 0x60)`
   - Sets `vgmstream->ch[i].adpcm_history1_16` and `adpcm_history2_16`

**Sources:** [src/coding/ngc_dsp_decoder.c:62-68]()

### Example: FFmpeg Codec Initialization

For complex codecs like XMA or Opus, vgmstream wraps FFmpeg:

```mermaid
graph TD
    PARSER["Format Parser<br/>meta/xwb.c"] --> DETECT["Detect XMA2 format"]
    
    DETECT --> SET_TYPE["vgmstream->coding_type =<br/>coding_FFmpeg"]
    
    SET_TYPE --> INIT_CALL["data = init_ffmpeg_offset(<br/>sf, start_offset, data_size)"]
    
    INIT_CALL --> FF_CREATE["ffmpeg_codec_data* data =<br/>calloc(sizeof(ffmpeg_codec_data))"]
    
    FF_CREATE --> FF_IO["data->ioCtx =<br/>avio_alloc_context(buffer,<br/>read_callback, seek_callback)"]
    
    FF_IO --> FF_FORMAT["avformat_open_input(&data->formatCtx,<br/>NULL, NULL, NULL)"]
    
    FF_FORMAT --> FF_STREAM["avformat_find_stream_info(data->formatCtx)"]
    
    FF_STREAM --> FF_CODEC["data->codecCtx =<br/>avcodec_alloc_context3(codec)"]
    
    FF_CODEC --> FF_OPEN["avcodec_open2(data->codecCtx,<br/>codec, NULL)"]
    
    FF_OPEN --> STORE["vgmstream->codec_data = data"]
    
    STORE --> DONE["FFmpeg ready for decode"]
```

**Sources:** [src/base/codec_info.c:69-72]()

---

## Decoder State Management

Decoders maintain state in two places depending on codec complexity:

### State Storage Locations

| Codec Category | State Location | Purpose |
|----------------|---------------|---------|
| **Simple ADPCM** | `VGMSTREAMCHANNEL` fields | Per-channel history samples, step indices |
| **Complex codecs** | `vgmstream->codec_data` | Opaque pointer to codec-specific structure |

```mermaid
graph TD
    subgraph "VGMSTREAM Structure"
        VGM["VGMSTREAM*"]
        CH["ch[]<br/>VGMSTREAMCHANNEL array"]
        CODEC_DATA["codec_data<br/>void* (opaque)"]
    end
    
    subgraph "VGMSTREAMCHANNEL Fields"
        SF["streamfile<br/>STREAMFILE*"]
        OFFSET["offset<br/>Current read position"]
        COEF["adpcm_coef[16]<br/>DSP coefficients"]
        HIST1["adpcm_history1_16<br/>Previous sample"]
        HIST2["adpcm_history2_16<br/>Sample before that"]
        STEP["adpcm_step_index<br/>IMA step"]
    end
    
    subgraph "codec_data Examples"
        FF["ffmpeg_codec_data<br/>AVCodecContext*<br/>AVFrame*<br/>AVPacket*"]
        VORBIS["vorbis_custom_codec_data<br/>OggVorbis_File<br/>Custom packet state"]
        HCA["hca_codec_data<br/>clHCA_Context<br/>Encryption keys"]
    end
    
    VGM --> CH
    VGM --> CODEC_DATA
    
    CH --> SF
    CH --> OFFSET
    CH --> COEF
    CH --> HIST1
    CH --> HIST2
    CH --> STEP
    
    CODEC_DATA -.FFmpeg.-> FF
    CODEC_DATA -.Vorbis.-> VORBIS
    CODEC_DATA -.HCA.-> HCA
```

**Sources:** [src/vgmstream.h:95-148](), [src/vgmstream.h:151-244]()

### State Reset for Seeking

When seeking or looping, decoder state must be restored. vgmstream maintains snapshots:

**State Snapshot Fields:**

| Field | Purpose |
|-------|---------|
| `vgmstream->start_vgmstream` | Full VGMSTREAM state at stream start |
| `vgmstream->start_ch[]` | Channel state at stream start |
| `vgmstream->loop_ch[]` | Channel state at loop point |

**Reset Operations:**

1. **Loop Reset** ([src/base/seek.c:93-104]()):
   ```c
   /* only called after hit loop */
   if (!vgmstream->hit_loop)
       return;

   vgmstream->loop_count = loop_count - 1; /* seeking to first loop must become ++ > 0 */
   vgmstream->current_sample = vgmstream->loop_end_sample;
   decode_do_loop(vgmstream);
   ```

2. **Codec-Specific Reset** ([src/base/decode.c:145-203]()):
   - For FFmpeg: call `ffmpeg_reset()`
   - For Vorbis: call `reset_vorbis_custom()`
   - For native ADPCM: reset history samples from `start_ch[]`

**Sources:** [src/base/decode.c:145-203](), [src/base/seek.c:93-104]()

---

## Per-Codec Implementation Details

### Native ADPCM Decoders

Native ADPCM decoders are implemented as simple functions that decode one frame at a time:

**Function Signature Pattern:**
```c
void decode_<codec>(VGMSTREAMCHANNEL* stream, sample_t* outbuf, 
                    int channelspacing, int32_t first_sample, 
                    int32_t samples_to_do);
```

**Example: NGC DSP Decoder** ([src/coding/ngc_dsp_decoder.c:1-60]()):

```mermaid
graph TD
    ENTRY["decode_ngc_dsp(stream, outbuf, ...)"] --> READ_FRAME["Read 8 bytes from<br/>stream->streamfile at stream->offset"]
    
    READ_FRAME --> EXTRACT["Extract:<br/>- header byte (predictor + scale)<br/>- 7 bytes of nibble data"]
    
    EXTRACT --> LOOP["For each sample (0 to 13):"]
    
    LOOP --> GET_NIBBLE["Get 4-bit nibble<br/>from frame data"]
    
    GET_NIBBLE --> PREDICT["sample = nibble << scale<br/>+ coef[0] * hist1<br/>+ coef[1] * hist2"]
    
    PREDICT --> CLAMP["Clamp to int16 range"]
    
    CLAMP --> WRITE["outbuf[i*channelspacing] = sample"]
    
    WRITE --> UPDATE_HIST["hist2 = hist1<br/>hist1 = sample"]
    
    UPDATE_HIST --> NEXT{"More samples<br/>in frame?"}
    
    NEXT -->|Yes| LOOP
    NEXT -->|No| UPDATE_OFFSET["stream->offset += 8"]
    
    UPDATE_OFFSET --> DONE["Store hist1, hist2<br/>back to stream"]
```

**Sources:** [src/coding/ngc_dsp_decoder.c:1-60]()

### FFmpeg Codec Wrapper

The FFmpeg wrapper provides a bridge between vgmstream's I/O and FFmpeg's decoder:

**Architecture:**

```mermaid
graph TD
    VGMS["vgmstream->codec_data<br/>ffmpeg_codec_data*"]
    
    subgraph "FFmpeg State"
        IOCTL["ioCtx<br/>AVIOContext*"]
        FMT["formatCtx<br/>AVFormatContext*"]
        CODEC["codecCtx<br/>AVCodecContext*"]
        FRAME["frame<br/>AVFrame*"]
        PKT["packet<br/>AVPacket*"]
    end
    
    subgraph "Custom I/O Callbacks"
        READ_CB["ffmpeg_read()<br/>Calls stream->read()"]
        SEEK_CB["ffmpeg_seek()<br/>Calls stream->get_offset()"]
    end
    
    VGMS --> IOCTL
    VGMS --> FMT
    VGMS --> CODEC
    VGMS --> FRAME
    VGMS --> PKT
    
    IOCTL --> READ_CB
    IOCTL --> SEEK_CB
    
    READ_CB --> SF["STREAMFILE*<br/>ch[].streamfile"]
    SEEK_CB --> SF
```

**Decode Flow** ([src/coding/ffmpeg_decoder.c:600-900]()):

1. `av_read_frame()` → reads packet via custom I/O
2. `avcodec_send_packet()` → sends compressed data to decoder
3. `avcodec_receive_frame()` → gets decompressed PCM
4. Convert sample format and copy to output buffer
5. Handle channel remapping if needed

**Sources:** [src/coding/ffmpeg_decoder.c:1-1184]()

### Custom Vorbis Decoder

vgmstream implements custom Vorbis packet parsing for middleware variants (Wwise, FSB, OGL):

**Packet Reconstruction:**

```mermaid
graph TD
    INIT["init_vorbis_custom(sf, start, type)"] --> READ_SETUP["Read format-specific headers"]
    
    READ_SETUP --> TYPE_CHECK{"Vorbis Type"}
    
    TYPE_CHECK -->|"Wwise"| WWISE_HDR["Parse Wwise header<br/>Extract setup packet<br/>Rebuild codebooks"]
    TYPE_CHECK -->|"FSB"| FSB_HDR["Parse FSB header<br/>Use embedded codebooks<br/>or rebuild from fsb_codebooks.h"]
    TYPE_CHECK -->|"OGL"| OGL_HDR["Parse Ogg header<br/>Use custom packet layout"]
    
    WWISE_HDR --> BUILD_SETUP["Build Vorbis setup:<br/>- Info packet (channels, rate)<br/>- Comment packet (empty)<br/>- Setup packet (codebooks)"]
    FSB_HDR --> BUILD_SETUP
    OGL_HDR --> BUILD_SETUP
    
    BUILD_SETUP --> VORBIS_INIT["vorbis_synthesis_headerin()<br/>vorbis_synthesis_init()"]
    
    VORBIS_INIT --> READY["Ready for decode"]
    
    READY --> DECODE["decode_vorbis_custom()"]
    
    DECODE --> READ_PKT["Read audio packet<br/>from STREAMFILE"]
    
    READ_PKT --> PARSE_PKT["Parse packet<br/>(may need reconstruction)"]
    
    PARSE_PKT --> VORBIS_DEC["vorbis_synthesis()<br/>vorbis_synthesis_pcmout()"]
    
    VORBIS_DEC --> COPY["Copy PCM samples<br/>to output buffer"]
```

**Sources:** [src/coding/vorbis_custom_decoder.c:1-329]()

---

## Encryption Handling

Some formats encrypt audio data, which is handled transparently through STREAMFILE wrappers:

### Encryption Architecture

```mermaid
graph TD
    DECODER["Codec Decoder"] --> READ["read(offset, size)"]
    
    READ --> SF_IO["io_streamfile<br/>custom read callback"]
    
    SF_IO --> DECRYPT{"Decryption type"}
    
    DECRYPT -->|"XOR"| XOR_DEC["Apply XOR<br/>data[i] ^= key[(offset+i) % keysize]"]
    DECRYPT -->|"Blowfish"| BF_DEC["Decrypt block<br/>using cipher_blowfish"]
    DECRYPT -->|"AES"| AES_DEC["Decrypt block<br/>using OpenSSL/mbedTLS"]
    
    XOR_DEC --> BASE_READ["Read from base STREAMFILE"]
    BF_DEC --> BASE_READ
    AES_DEC --> BASE_READ
    
    BASE_READ --> RETURN["Return decrypted data"]
```

**Key Discovery for CRI Formats:**

```mermaid
graph TD
    PARSER["HCA/ADX Parser"] --> CHECK_EXT{"External<br/>.hcakey file?"}
    
    CHECK_EXT -->|Yes| LOAD_EXT["Load external key"]
    CHECK_EXT -->|No| CHECK_AWB{"AWB subkey<br/>at 0x0E?"}
    
    CHECK_AWB -->|Yes| DERIVE["Derive key:<br/>base_key * subkey math"]
    CHECK_AWB -->|No| TRY_DB["Try built-in database"]
    
    TRY_DB --> ITERATE["For each key in hca_keys.h:"]
    
    ITERATE --> TEST["test_hca_key(sf, offset, key):<br/>Try decode test frame<br/>Score audio quality"]
    
    TEST --> SCORE{"Best score<br/>> threshold?"}
    
    SCORE -->|Yes| FOUND["Use this key"]
    SCORE -->|No| NEXT["Try next key"]
    
    NEXT --> ITERATE
    ITERATE -.all tried.-> FAIL["No key found"]
    
    LOAD_EXT --> FOUND
    DERIVE --> FOUND
    FOUND --> INIT_DEC["init_hca() with key"]
```

**Sources:** [src/meta/hca.c:1-181]()

---

## Special Codec Cases

### XMA Sample Calculation

XMA (Xbox Media Audio) requires complex sample counting due to encoder padding and packet structure:

**Problem:** XMA packets have headers that specify skip samples, and the actual audio may not align with packet boundaries. The total sample count must account for:
- Encoder delay at start
- Padding at end
- Packet boundaries
- Loop point alignment

**Solution** ([src/coding/coding_utils.c:1-400]()):

```mermaid
graph TD
    START["Parse XMA stream"] --> READ_HEADER["Read XMA header:<br/>- encoded_samples<br/>- block_count<br/>- samples_per_block"]
    
    READ_HEADER --> SCAN["Scan all packets:<br/>For each packet at offset i:"]
    
    SCAN --> PKT_HDR["Read packet header:<br/>- skip_count<br/>- frame_count"]
    
    PKT_HDR --> ACCUM["Accumulate samples:<br/>total += (frame_count * 512)<br/>- skip_count"]
    
    ACCUM --> NEXT_PKT{"More packets?"}
    
    NEXT_PKT -->|Yes| SCAN
    NEXT_PKT -->|No| CALC_DELAY["Calculate encoder_delay:<br/>difference between encoded_samples<br/>and actual decoded samples"]
    
    CALC_DELAY --> ADJUST["num_samples =<br/>encoded_samples - encoder_delay"]
```

**Sources:** [src/coding/coding_utils.c:29-450]()

### Blocked Layout Sample Counting

For blocked layouts (EA, Wwise, etc.), sample counts must be calculated by scanning blocks:

**Sources:** [src/layout/blocked.c](), [src/meta/ea_schl.c]()

---

## Summary

The vgmstream decoding system separates concerns through three layers:

1. **Layout Layer** handles data organization (interleaving, blocking, segmenting)
2. **Codec Layer** performs actual decompression (ADPCM, Vorbis, FFmpeg-wrapped codecs)
3. **I/O Layer** provides transparent decryption and data access

This architecture allows:
- Any codec to work with any layout without code duplication
- Easy addition of new codecs by implementing a single decode function
- Complex features like encryption and multi-file streams through STREAMFILE composition
- External library integration (FFmpeg, Vorbis, mpg123) without modifying decoders

**Key Implementation Files:**
- Decode dispatch: [src/base/decode.c]()
- Layout dispatch: [src/base/render.c]()
- Native decoders: [src/coding/*_decoder.c]()
- FFmpeg wrapper: [src/coding/ffmpeg_decoder.c]()
- Codec types: [src/vgmstream_types.h]()

---

