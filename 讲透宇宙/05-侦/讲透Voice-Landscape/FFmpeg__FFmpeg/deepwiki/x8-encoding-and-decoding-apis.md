<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Encoding and Decoding APIs · fetched 2026-12-09 -->

# Encoding and Decoding APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavcodec/avcodec_internal.h](libavcodec/avcodec_internal.h)
- [libavcodec/bsf/lcevc_metadata.c](libavcodec/bsf/lcevc_metadata.c)
- [libavcodec/cbs_lcevc.c](libavcodec/cbs_lcevc.c)
- [libavcodec/cbs_lcevc.h](libavcodec/cbs_lcevc.h)
- [libavcodec/cbs_lcevc_syntax_template.c](libavcodec/cbs_lcevc_syntax_template.c)
- [libavcodec/codec.h](libavcodec/codec.h)
- [libavcodec/decode.c](libavcodec/decode.c)
- [libavcodec/decode.h](libavcodec/decode.h)
- [libavcodec/encode.c](libavcodec/encode.c)
- [libavcodec/encode.h](libavcodec/encode.h)
- [libavcodec/lcevcdec.c](libavcodec/lcevcdec.c)
- [libavcodec/lcevcdec.h](libavcodec/lcevcdec.h)
- [libavcodec/libaomdec.c](libavcodec/libaomdec.c)
- [libavcodec/libaomenc.c](libavcodec/libaomenc.c)
- [libavcodec/libkvazaar.c](libavcodec/libkvazaar.c)
- [libavcodec/libsvtav1.c](libavcodec/libsvtav1.c)
- [libavcodec/libvpxenc.c](libavcodec/libvpxenc.c)
- [libavcodec/libx264.c](libavcodec/libx264.c)
- [libavcodec/libx265.c](libavcodec/libx265.c)
- [libavcodec/libxavs.c](libavcodec/libxavs.c)
- [libavcodec/libxeve.c](libavcodec/libxeve.c)
- [libavcodec/libxvid.c](libavcodec/libxvid.c)
- [libavcodec/options.c](libavcodec/options.c)
- [libavcodec/pthread_frame.c](libavcodec/pthread_frame.c)
- [libavcodec/videotoolbox.c](libavcodec/videotoolbox.c)

</details>



This page provides an in-depth technical overview of FFmpeg's encoding and decoding APIs as implemented in the `libavcodec` library. It explains the design and usage of the send/receive API, the threading models for codec parallelization, the integration of external encoder wrappers, and the internal workings of core implementation files such as `libavcodec/decode.c` and `libavcodec/encode.c` [libavcodec/decode.c:1-50](), [libavcodec/encode.c:1-40]().

---

## Send/Receive API Model

`libavcodec` uses a unified send/receive API to decouple input submission from output retrieval for both encoding and decoding. This paradigm provides precise control over buffering and supports codecs with internal frame reordering and asynchronous latency.

### Decoding
- **Input:** Compressed packets are submitted via `avcodec_send_packet()` [libavcodec/avcodec.h:91-172]().
- **Output:** Decoded frames are retrieved using `avcodec_receive_frame()` [libavcodec/avcodec.h:91-172]().

### Encoding
- **Input:** Uncompressed raw frames are submitted via `avcodec_send_frame()` [libavcodec/avcodec.h:91-172]().
- **Output:** Encoded packets are retrieved using `avcodec_receive_packet()` [libavcodec/avcodec.h:91-172]().

### Return Codes and Flow Control

| Return Code          | Description                                                      |
|---------------------|------------------------------------------------------------------|
| `0`                 | Success; output frame/packet is available or input accepted      |
| `AVERROR(EAGAIN)`   | Operation would block; try again later (need to send/receive)    |
| `AVERROR_EOF`       | End of stream reached; no more output is available               |
| `< 0` (other errors)| Error occurred; decode/encode failed                             |

Sources: [libavcodec/avcodec.h:91-172]()

---

## Codec Initialization and Lifecycle

### Codec Opening (`avcodec_open2`)
- Validates or infers codec parameters (`codec_type`, `codec_id`, `extradata_size`).
- Allocates internal codec state (`AVCodecInternal`) according to encoder or decoder requirements [libavcodec/decode.c:63-65](), [libavcodec/encode.c:40-42]().
- Applies options from user dictionaries to `AVCodecContext` via `av_opt_set_dict2`.
- Sets up threading models by calling `ff_thread_init()`, covering frame and slice threading.
- Invokes codec-specific `init()` callbacks with thread-safety guarantees if required.

Sources: [libavcodec/avcodec.c:144-379]()

---

## Decoding API Internals (`decode.c`)

The generic decoding layer is implemented in `libavcodec/decode.c` [libavcodec/decode.c:1-50](). It handles packet buffering, bitstream filter initialization (`decode_bsfs_init`), parameter changes (`apply_param_change`), and timestamp correction.

```mermaid
flowchart TD
    US["UserCall: avcodec_send_packet"]
    BUF["BufferPacket: avci->buffer_pkt"]
    DRI["InternalDecode: decode_receive_frame_internal"]
    FTHREAD{"FrameThreadingActive"}
    FF_THREAD["ff_thread_receive_frame"]
    NO_FTHREAD["SingleThreadDecode"]
    CB_TYPE{"CodecCallbackType"}
    RFCALL["codec->cb.receive_frame"]
    DSIMPLE["decode_simple_receive_frame"]
    DECODE_CB["codec->cb.decode"]

    US --> BUF --> DRI
    DRI --> FTHREAD
    FTHREAD -- "yes" --> FF_THREAD
    FTHREAD -- "no" --> NO_FTHREAD
    NO_FTHREAD --> CB_TYPE
    CB_TYPE -- "receive_frame" --> RFCALL
    CB_TYPE -- "decode" --> DSIMPLE
    DSIMPLE --> DECODE_CB
```
*Diagram 1: Decoding Pipeline Data Flow and Control Logic.*

Sources: [libavcodec/decode.c:117-226](), [libavcodec/decode.c:600-825]()

### Parameter Changes and Side Data
When input packets carry parameter changes (`AV_PKT_DATA_PARAM_CHANGE`), `apply_param_change()` dynamically updates dimensions or sample rates on `AVCodecContext` [libavcodec/decode.c:118-177](). Bitstream filters are parsed and initialized via `decode_bsfs_init()` [libavcodec/decode.c:190-223]().

Sources: [libavcodec/decode.c:117-226]()

---

## Encoding API Internals (`encode.c`)

The generic encoding layer in `libavcodec/encode.c` manages input frames, output packet allocation, padding for audio frames, and draining behavior [libavcodec/encode.c:1-40]().

### Packet Allocation and Buffering
Encoders allocate packets through `ff_get_encode_buffer()`, which wraps `avcodec_default_get_encode_buffer()` or custom callbacks to manage packet data and padding buffers (`AV_INPUT_BUFFER_PADDING_SIZE`) [libavcodec/encode.c:62-135](). Audio frames that fall short of required sample counts are padded with silence via `pad_last_frame()` [libavcodec/encode.c:157-202]().

Sources: [libavcodec/encode.c:62-135](), [libavcodec/encode.c:157-202]()

---

## Threading Models in libavcodec

### Frame Multithreading (`pthread_frame.c`)
Frame-level parallelization is implemented in `libavcodec/pthread_frame.c` [libavcodec/pthread_frame.c:1-40](). Worker threads maintain independent `PerThreadContext` instances managed by a parent `FrameThreadContext` [libavcodec/pthread_frame.c:75-152](). Condition variables coordinate input packet distribution, decoding execution, and output frame collection. Thread-unsafe hardware accelerators are serialized via explicit mutexes (`hwaccel_mutex`) [libavcodec/pthread_frame.c:125-130]().

Sources: [libavcodec/pthread_frame.c:30-160]()

---

## External Encoder Wrappers

`libavcodec` interfaces with external libraries to provide encoders via adapter wrappers:
- **libaomenc.c:** AV1 encoder wrapper utilizing `libaom` and managing compressed frame lists (`FrameListData`) and dynamic metadata [libavcodec/libaomenc.c:20-145]().
- **libx265.c:** HEVC encoder wrapper managing `x265_param`, master display metadata, and reordered data buffers [libavcodec/libx265.c:52-92]().
- **libsvtav1.c:** SVT-AV1 encoder wrapper translating configuration parameters and handling buffer queues [libavcodec/libsvtav1.c:53-78]().
- **libvpxenc.c:** VP8/VP9 encoder wrapper managing multi-pass stats and temporal layering [libavcodec/vpxenc.c:80-153]().

Sources: [libavcodec/libaomenc.c:20-145](), [libavcodec/libx265.c:52-92](), [libavcodec/libsvtav1.c:53-78](), [libavcodec/libvpxenc.c:80-153]()

---

## Natural Language to Code Entity Mapping

The following diagrams map abstract architectural components to their concrete implementation symbols in the codebase.

```mermaid
flowchart TD
    API_SendPacket["avcodec_send_packet()"] --> CodecDecodeFile["libavcodec/decode.c"]
    API_ReceiveFrame["avcodec_receive_frame()"] --> CodecDecodeFile
    API_SendFrame["avcodec_send_frame()"] --> CodecEncodeFile["libavcodec/encode.c"]
    API_ReceivePacket["avcodec_receive_packet()"] --> CodecEncodeFile
    ThreadManager["Frame Multithreading"] --> PThreadFrame["libavcodec/pthread_frame.c"]
    ExternalWrapper["External Encoders"] --> LibAomEnc["libavcodec/libaomenc.c"]
    ExternalWrapper --> LibX265["libavcodec/libx265.c"]
```
*Diagram 2: Bridging High-Level API Concepts to Source Files.*

Sources: [libavcodec/decode.c:1-50](), [libavcodec/encode.c:1-40](), [libavcodec/pthread_frame.c:30-116](), [libavcodec/libaomenc.c:20-75](), [libavcodec/libx265.c:52-92]()

```mermaid
classDiagram
    class AVCodecContext {
        +AVCodecInternal *internal
        +const AVCodec *codec
    }
    class AVCodecInternal {
        +AVPacket *buffer_pkt
        +AVFrame *buffer_frame
        +AVBSFContext *bsf
    }
    class DecodeContext {
        +AVCodecInternal avci
        +int intra_only_flag
        +int nb_draining_errors
    }
    class EncodeContext {
        +AVCodecInternal avci
        +int intra_only_flag
        +int last_audio_frame
    }
    AVCodecContext --> AVCodecInternal : internal
    DecodeContext --|> AVCodecInternal
    EncodeContext --|> AVCodecInternal
```
*Diagram 3: Core Context Data Structure Relationships.*

Sources: [libavcodec/decode.c:63-111](), [libavcodec/encode.c:40-55]()

---

## References

- Send/Receive API: [libavcodec/avcodec.h:91-172]()
- Generic Decoding Layer: [libavcodec/decode.c:1-225]()
- Generic Encoding Layer: [libavcodec/encode.c:1-135]()
- Frame Threading: [libavcodec/pthread_frame.c:30-160]()
- External Encoders: [libavcodec/libaomenc.c:20-145](), [libavcodec/libx265.c:52-92]()

Sources: [libavcodec/avcodec.h](), [libavcodec/decode.c](), [libavcodec/encode.c](), [libavcodec/pthread_frame.c]()

---

