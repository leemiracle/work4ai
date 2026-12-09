<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page FilterGraph Integration · fetched 2026-12-09 -->

# FilterGraph Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ffmpeg.texi](doc/ffmpeg.texi)
- [fftools/cmdutils.c](fftools/cmdutils.c)
- [fftools/cmdutils.h](fftools/cmdutils.h)
- [fftools/ffmpeg.c](fftools/ffmpeg.c)
- [fftools/ffmpeg.h](fftools/ffmpeg.h)
- [fftools/ffmpeg_dec.c](fftools/ffmpeg_dec.c)
- [fftools/ffmpeg_demux.c](fftools/ffmpeg_demux.c)
- [fftools/ffmpeg_enc.c](fftools/ffmpeg_enc.c)
- [fftools/ffmpeg_filter.c](fftools/ffmpeg_filter.c)
- [fftools/ffmpeg_mux_init.c](fftools/ffmpeg_mux_init.c)
- [fftools/ffmpeg_opt.c](fftools/ffmpeg_opt.c)
- [fftools/graph/graphprint.h](fftools/graph/graphprint.h)
- [libavfilter/buffersink.c](libavfilter/buffersink.c)
- [libavfilter/buffersink.h](libavfilter/buffersink.h)
- [libavfilter/buffersrc.c](libavfilter/buffersrc.c)
- [libavfilter/buffersrc.h](libavfilter/buffersrc.h)
- [libavfilter/version_major.h](libavfilter/version_major.h)
- [libavfilter/vf_format.c](libavfilter/vf_format.c)
- [libavfilter/vf_hqdn3d.c](libavfilter/vf_hqdn3d.c)
- [libavfilter/vf_hqdn3d.h](libavfilter/vf_hqdn3d.h)
- [libavfilter/vf_lcevc.c](libavfilter/vf_lcevc.c)
- [libavfilter/vf_null.c](libavfilter/vf_null.c)
- [libavfilter/vf_scale.c](libavfilter/vf_scale.c)
- [libavutil/bprint.c](libavutil/bprint.c)

</details>



## Purpose and Scope

This page documents how the `ffmpeg` command-line tool integrates filter graphs into its transcoding pipeline [[fftools/ffmpeg_filter.c:1-224]()]. It covers the abstraction and lifecycle of filtergraphs created with `fg_create` and `fg_create_simple`; the binding of inputs via `ifilter_bind_ist`, `ifilter_bind_dec`, and `ifilter_bind_fg`; output binding with `ofilter_bind_enc`; handling subtitle-to-video conversion (`sub2video`); lazy encoder opening; the use of `buffersrc` and `buffersink` filters for data input/output; and hardware acceleration setup during filtergraph configuration and encoding [[fftools/ffmpeg_filter.c:44-162](), [fftools/ffmpeg_enc.c:159-208]()].

This page relies primarily on the implementation in `fftools/ffmpeg_filter.c` and data structures from `fftools/ffmpeg.h`, along with cross-interactions in encoder setup (`fftools/ffmpeg_enc.c`) and scheduler connections (`fftools/ffmpeg_sched.c`) [[fftools/ffmpeg_filter.c:44-67](), [fftools/ffmpeg.h:1-237]()]. For foundational filtergraph design and libavfilter APIs, see the core [Filter Architecture and Graph System](#8.1).

Sources: `[fftools/ffmpeg_filter.c:1-224]()`, `[fftools/ffmpeg.h:1-237]()`, `[fftools/ffmpeg_enc.c:159-208]()`

---

## Overview of Filtergraph Types and Creation

FFmpeg supports two primary modes of filtergraphs used within the transcoding tool:

- **Simple filtergraphs:** Per output stream, created with `-vf` or `-af`, usually involving a single input and output [[doc/ffmpeg.texi:158-180]()].
- **Complex filtergraphs:** Created with `-filter_complex` or `-lavfi`, may include multiple inputs and outputs with complex linking [[doc/ffmpeg.texi:158-180]()].

### `fg_create` — Creating Complex Filtergraphs

The core function responsible for instantiating complex filtergraphs is `fg_create` [[fftools/ffmpeg_filter.c:44-67]()]. Its implementation sequence is:

1. **Allocation:** Create and zero a `FilterGraphPriv` structure, containing the public `FilterGraph` member plus private fields like threading info, a scheduler pointer, and temporary frames buffers (`frame`, `frame_enc`) [[fftools/ffmpeg_filter.c:44-67]()]. The graph description string is stored in `FilterGraph.graph_desc`.
2. **Register Graph:** Insert the new graph into the global `filtergraphs[]` list or handle as standalone if a pointer is provided [[fftools/ffmpeg.c:114-116]()].
3. **Prepare Scratch Graph:** Create a temporary `AVFilterGraph` with single-threaded parsing (`nb_threads=1`) for safely parsing filter descriptions without affecting actual runtime threading [[fftools/ffmpeg_filter.c:80-98]()].
4. **Parse Graph Description:** Use `avfilter_graph_segment_parse()` to parse the textual filtergraph description into filter instances and links [[fftools/ffmpeg_filter.c:80-98]()].
5. **Hardware Device Attachment:** For filters flagged with `AVFILTER_FLAG_HWDEVICE`, attach the global filter hardware device context (`filter_hw_device`) if specified [[fftools/ffmpeg_opt.c:52]()].
6. **Identify Inputs/Outputs:** Analyze unlinked pads to allocate and initialize `InputFilter` and `OutputFilter` structures for unconnected input/output pads, recording their types and link labels [[fftools/ffmpeg_filter.c:100-224]()].
7. **Cleanup Temporary Graph:** Destroy the temporary graph created for parsing [[fftools/ffmpeg_filter.c:80-98]()].
8. **Register with Scheduler:** Call `sch_add_filtergraph()` to register the filtergraph execution thread with the scheduler, obtaining a graph execution index [[fftools/ffmpeg_filter.c:64-67]()].

This setup enables lazy filtergraph configuration, deferring actual filter instantiation and format negotiation until all inputs are known at runtime [[fftools/ffmpeg_filter.c:44-162]()].

### `fg_create_simple` — Creating Simple Filtergraphs

The helper `fg_create_simple` wraps `fg_create` for simple filtergraphs associated with a single input stream and a single output encoder [[fftools/ffmpeg_filter.c:44-67]()]. After creation, it immediately binds the sole input and output filters to the provided `InputStream` and encoder scheduler index [[fftools/ffmpeg_filter.c:714-1025]()].

Sources: `[fftools/ffmpeg_filter.c:44-67]`, `[fftools/ffmpeg.c:114-116]`, `[fftools/ffmpeg_opt.c:52]`, `[doc/ffmpeg.texi:158-180]`

---

## Key Data Structures

### Public Structures in `fftools/ffmpeg.h`

| Structure            | Purpose                                                       |
|----------------------|---------------------------------------------------------------|
| `FilterGraph`        | Represents a filtergraph instance, with input and output filters and the graph description string [[fftools/ffmpeg_filter.c:44-67]()]. |
| `InputFilter`        | Represents a filtergraph input pad (typically a buffersrc); includes type, linklabel, and filter context pointer [[fftools/ffmpeg_filter.c:100-162]()]. |
| `OutputFilter`       | Represents a filtergraph output pad (typically a buffersink); includes type, binding state, linklabel, and filter context pointer [[fftools/ffmpeg_filter.c:196-224]()]. |
| `InputFilterOptions` | Holds input configuration parameters before binding (formats, sizes, sample rate, etc.) [[fftools/ffmpeg_filter.c:100-162]()]. |
| `OutputFilterOptions`| Holds output configuration parameters for encoders (formats, color info, FPS, etc.) [[fftools/ffmpeg_filter.c:196-224]()]. |

### Private Structures in `fftools/ffmpeg_filter.c`

The public structures above have corresponding private structs that maintain internal state and buffers:

| Private Structure      | Extends         | Key Fields                                                        |
|-----------------------|-----------------|------------------------------------------------------------------|
| `FilterGraphPriv`      | `FilterGraph`   | `is_simple`, `is_meta`, threading info, temporary `AVFrame`s, `Scheduler` pointer and index [[fftools/ffmpeg_filter.c:44-67]()]. |
| `InputFilterPriv`      | `InputFilter`   | Holds input format, dimensions, sample rate, channel layout, frame FIFO queue, hardware frames context, `sub2video` state for subtitle-to-video conversion [[fftools/ffmpeg_filter.c:100-162]()]. |
| `OutputFilterPriv`     | `OutputFilter`  | Holds output format constraints, colorspace info, FPS conversion context, swscale and swr options dictionaries, output timebase [[fftools/ffmpeg_filter.c:196-224]()]. |
| `FilterGraphThread`    | -               | Thread-local context: live `AVFilterGraph`, frame queues for output, EOF flags, input-output states during filter thread execution [[fftools/ffmpeg_filter.c:80-98]()]. |
| `FPSConvContext`       | -               | Manages video frame duplication and dropping logic to maintain requested framerates [[fftools/ffmpeg_filter.c:169-189]()]. |

### Diagram 1: Mapping System Components to Internal FilterGraph Structures

```mermaid
classDiagram
    class FilterGraph {
        +int index
        +InputFilter[] inputs
        +int nb_inputs
        +OutputFilter[] outputs
        +int nb_outputs
        +const char* graph_desc
    }
    class FilterGraphPriv {
        +FilterGraph fg
        +char log_name[32]
        +int is_simple
        +int is_meta
        +int disable_conversions
        +Scheduler* sch
        +unsigned sch_idx
        +AVFrame* frame
        +AVFrame* frame_enc
    }
    class InputFilter {
        +FilterGraph* graph
        +int index
        +AVMediaType type
        +AVFilterContext* filter
        +char* linklabel
    }
    class InputFilterPriv {
        +InputFilter ifilter
        +InputFilterOptions opts
        +int format
        +int width
        +int height
        +int sample_rate
        +AVChannelLayout ch_layout
        +AVFifo* frame_queue
        +int bound
        +int eof
    }
    class OutputFilter {
        +FilterGraph* graph
        +int index
        +AVMediaType type
        +AVFilterContext* filter
        +int bound
        +char* linklabel
    }
    class OutputFilterPriv {
        +OutputFilter ofilter
        +int format
        +AVRational tb_out
        +FPSConvContext fps
        +AVDictionary* sws_opts
        +AVDictionary* swr_opts
    }
    FilterGraphPriv --|> FilterGraph
    InputFilterPriv --|> InputFilter
    OutputFilterPriv --|> OutputFilter
    FilterGraph "1" --> "*" InputFilter
    FilterGraph "1" --> "*" OutputFilter
```

Sources: `[fftools/ffmpeg_filter.c:44-67]()`, `[fftools/ffmpeg_filter.c:100-161]()`, `[fftools/ffmpeg_filter.c:195-218]()`, `[fftools/ffmpeg.h:1-237]()`

---

## Binding Filtergraph Inputs

Before filtergraphs can process data, their inputs must be bound to upstream sources [[fftools/ffmpeg_filter.c:714-1025]()].

FFmpeg supports three input binding mechanisms to connect filters to demuxers, decoders, or other filtergraphs [[fftools/ffmpeg_filter.c:714-1025]()]:

### 1. `ifilter_bind_ist` — InputFilter bound to an InputStream

- Binds the `InputFilter` to an `InputStream`, representing the decoded output of an input demuxed stream [[fftools/ffmpeg_filter.c:714-1025]()].
- Validates matching media types; video inputs accept subtitles to enable subtitle-to-video conversion [[fftools/ffmpeg_filter.c:100-114]()].
- Calls `ist_filter_add()` to add the input filter to the scheduler and create any needed decoders [[fftools/ffmpeg_filter.c:714-1025]()].
- Connects the filtergraph input node to the source decoder/filter node via scheduler connections [[fftools/ffmpeg_filter.c:714-1025]()].
- For subtitle inputs bound to video outputs (`sub2video`), initializes the RGBA "canvas" frame to allow subsequent filtergraph processing with video frames [[fftools/ffmpeg_filter.c:153-162]()].

### 2. `ifilter_bind_dec` — InputFilter bound to a standalone Decoder

- For standalone decoders that directly push frames into the filtergraph (e.g., when the decoder is not tied to an `InputStream`) [[fftools/ffmpeg_filter.c:714-1025]()].
- Uses `dec_filter_add()` to register decoder filters with the scheduler [[fftools/ffmpeg_filter.c:714-1025]()].
- Connects the scheduler node analogously [[fftools/ffmpeg_filter.c:714-1025]()].

### 3. `ifilter_bind_fg` — InputFilter bound to another FilterGraph's output

- Allows chaining of filtergraphs by connecting one filtergraph’s output filter to another’s input filter [[fftools/ffmpeg_filter.c:714-1025]()].
- The scheduler connection links `SCH_FILTER_OUT` to `SCH_FILTER_IN` [[fftools/ffmpeg_filter.c:714-1025]()].

### Diagram 2: Filtergraph Input Binding and Scheduler Connection

```mermaid
flowchart TD
    FGCreate["FilterGraph Creation (fg_create)"]
    FGCreate --> InputFilters["Allocate InputFilters"]

    subgraph Input Bindings
        ISTBind["ifilter_bind_ist(InputFilter, InputStream)"] --> ISTAdd["ist_filter_add()"]
        ISTAdd --> SCHConnect1["sch_connect(src, SCH_FILTER_IN)"]

        DecBind["ifilter_bind_dec(InputFilterPriv, Decoder)"] --> DecAdd["dec_filter_add()"]
        DecAdd --> SCHConnect2["sch_connect(src, SCH_FILTER_IN)"]

        FGBind["ifilter_bind_fg(InputFilterPriv, fg_src, out_idx)"] --> SCHConnect3["sch_connect(SCH_FILTER_OUT, SCH_FILTER_IN)"]
    end

    FGCreate --> ISTBind
    FGCreate --> DecBind
    FGCreate --> FGBind
```

Sources: `[fftools/ffmpeg_filter.c:714-1025]()`, `[fftools/ffmpeg_filter.c:100-162]()`

---

## Binding Filtergraph Outputs

### `ofilter_bind_enc` — Binding an OutputFilter to an Encoder

For each filtergraph output connected to an output stream, `ofilter_bind_enc` performs [[fftools/ffmpeg_filter.c:1026-1150]()]:

- Marks the `OutputFilter` as needed and bound [[fftools/ffmpeg_filter.c:196-205]()].
- Copies output stream constraints from `OutputFilterOptions` including format, dimension, sample rate, channel layout, colorspace settings, and cropping [[fftools/ffmpeg_filter.c:196-224]()].
- Initializes FPS conversion context for video streams to manage frame rate duplication/dropping [[fftools/ffmpeg_filter.c:169-189]()].
- Copies swscale (`sws_opts`) and swresample (`swr_opts`) options to be applied if automatic format conversion filters are activated [[fftools/ffmpeg_filter.c:196-224]()].
- Connects the filtergraph output node scheduler index with the encoder scheduler node [[fftools/ffmpeg_filter.c:1026-1150]()].

Sources: `[fftools/ffmpeg_filter.c:1026-1150]`, `[fftools/ffmpeg_filter.c:196-224]`

---

## Runtime Filtergraph Configuration and Buffersrc/Buffersink

Filtergraph setup is deferred until runtime when all relevant formats are known, checked by `ifilter_has_all_input_formats` [[fftools/ffmpeg_filter.c:649-712]()].

The configuration steps are:
- Create and configure `buffersrc` filters for each input, passing resolved parameters such as pixel/sample format, width/height, sample rate, time base, and hardware frames context [[libavfilter/buffersrc.h]()].
- Create and configure `buffersink` filters for each output, setting allowed pixel/sample formats based on encoder constraints [[libavfilter/buffersink.h]()].
- Apply additional options from input/output filter options to each filter instance [[fftools/ffmpeg_filter.c:100-224]()].
- Build and configure the filtergraph (`avfilter_graph_config()`), negotiating formats among filters [[fftools/ffmpeg_filter.c:649-712]()].
- Store live filter context pointers in `InputFilter.filter` and `OutputFilter.filter` [[fftools/ffmpeg_filter.c:100-224]()].

The `buffersrc`/`buffersink` filters serve as the entry and exit points of the filtergraph for pushing/pulling frames [[libavfilter/buffersrc.h](), [libavfilter/buffersink.h]()].

Sources: `[fftools/ffmpeg_filter.c:649-712]`, `[libavfilter/buffersrc.h]`, `[libavfilter/buffersink.h]`

---

## The Filter Thread

Each `FilterGraph` runs inside a dedicated thread registered with the `Scheduler` [[fftools/ffmpeg_filter.c:44-67]()]. The filter thread lifecycle and main loop are [[fftools/ffmpeg_filter.c:649-712]()]:

1. **Initialization:** Allocate and initialize a `FilterGraphThread` structure holding thread-local state [[fftools/ffmpeg_filter.c:80-98]()].
2. **Wait for Formats:** Block until all filtergraph inputs have known formats (`ifilter_has_all_input_formats`) [[fftools/ffmpeg_filter.c:649-712]()].
3. **Configure Graph:** Call `configure_filtergraph()` to instantiate and configure the graph with buffersrc and buffersink [[fftools/ffmpeg_filter.c:649-712]()].
4. **Main Processing Loop:**
   - Receive frames via `sch_filter_receive()` from upstream sources [[fftools/ffmpeg_filter.c:649-712]()].
   - Push received frames into the buffersrc filter via `av_buffersrc_add_frame_flags()` [[libavfilter/buffersrc.h]()].
   - Drain all buffersink outputs by repeatedly calling `av_buffersink_get_frame_flags()` to receive filtered frames [[libavfilter/buffersink.h]()].
   - Send each filtered frame downstream through `sch_filter_send()` towards encoders or other consumers [[fftools/ffmpeg_filter.c:649-712]()].
5. **EOF and Flush Handling:** Detect EOF at inputs and propagate end-of-stream signaling to outputs [[fftools/ffmpeg_filter.c:80-98]()].
6. **Cleanup:** Free thread resources and queues [[fftools/ffmpeg_filter.c:80-98]()].

### Diagram 3: Filter Thread Processing Workflow

```mermaid
flowchart TD
    Start["filter_thread starts"]
    Alloc["allocate FilterGraphThread"]
    WaitFormat["wait for all input formats set"]
    Configure["configure_filtergraph()"]
    Loop["main processing loop"]
    Receive["sch_filter_receive() for input frames"]
    Push["av_buffersrc_add_frame_flags()"]
    Drain["drain buffersink filters\nav_buffersink_get_frame_flags()"]
    Send["sch_filter_send() to send frames to encoders"]
    MarkEOF["set EOF on filter links"]
    End["filter thread exits"]

    Start --> Alloc
    Alloc --> WaitFormat
    WaitFormat --> Configure
    Configure --> Loop
    Loop --> Receive
    Receive -- "frame available" --> Push
    Push --> Drain
    Drain --> Send
    Send --> Loop
    Receive -- "input EOF" --> MarkEOF
    MarkEOF --> Drain
    Drain -- "all outputs EOF" --> End
    Receive -- "scheduler terminate" --> End
```

Sources: `[fftools/ffmpeg_filter.c:649-712]()`, `[fftools/ffmpeg_filter.c:80-98]()`, `[libavfilter/buffersrc.h]()`, `[libavfilter/buffersink.h]()`

---

## Subtitle-to-Video Conversion (`sub2video`)

When an input filter is bound to a subtitle stream but must provide video frames (e.g., burn-in subtitles), FFmpeg uses an internal "sub2video" mechanism that converts subtitle bitmaps into RGBA video frames [[fftools/ffmpeg_filter.c:100-162]()].

- The `InputFilterPriv.sub2video` struct contains the canvas frame and timing info [[fftools/ffmpeg_filter.c:153-162]()].
- Key functions orchestrate compositing subtitle rectangles onto a blank RGBA frame:
  - `sub2video_get_blank_frame()` allocates or clears the RGBA canvas frame [[fftools/ffmpeg_filter.c:100-162]()].
  - `sub2video_copy_rect()` copies subtitle bitmap rectangles onto the canvas [[fftools/ffmpeg_filter.c:100-162]()].
  - `sub2video_update()` handles refreshing the frame based on new subtitle packets, timestamp comparison, and partial updates [[fftools/ffmpeg_filter.c:100-162]()].

Sources: `[fftools/ffmpeg_filter.c:100-162]`

---

## Lazy Encoder Opening

Encoder initialization is deferred until the first encoded frame is ready to be sent, ensuring correct format parameters and hardware contexts are available [[fftools/ffmpeg_enc.c:159-237]()].

- When `enc_open()` is called with a filtered `AVFrame`, the encoder context (`AVCodecContext`) is updated with format, size, sample rate, channel layout, and color parameters from the frame [[fftools/ffmpeg_enc.c:159-237]()].
- If hardware frames are detected, the relevant hardware device or frames context is attached via `hw_device_setup_for_encode()` [[fftools/ffmpeg_enc.c:159-208]()].
- The encoder is then opened with `avcodec_open2()` [[fftools/ffmpeg_enc.c:159-237]()].

Sources: `[fftools/ffmpeg_enc.c:159-237]`

---

## Hardware Acceleration Setup

Hardware acceleration integrates at several stages:

- The global `filter_hw_device` pointer (set in `fftools/ffmpeg_opt.c`) points to the user-selected hardware device [[fftools/ffmpeg_opt.c:52]()].
- During filtergraph parsing, filters with `AVFILTER_FLAG_HWDEVICE` have this device context attached [[fftools/ffmpeg_filter.c:44-67]()].
- Input filters receive hardware frames context from associated decoders or demuxers to enable zero-copy or accelerated pixel formats [[fftools/ffmpeg_filter.c:100-162]()].
- Encoder hardware setup is performed in `hw_device_setup_for_encode()`, attaching hardware devices or frames contexts to encoder contexts [[fftools/ffmpeg_enc.c:159-208]()].

Sources: `[fftools/ffmpeg_opt.c:52]()`, `[fftools/ffmpeg_filter.c:44-162]`, `[fftools/ffmpeg_enc.c:159-208]`

---

## Summary Diagram: Filtergraph Integration and Data Flow

```mermaid
flowchart TD
    subgraph fg_create["Complex Filtergraph Creation"]
        FGPriv["FilterGraphPriv"]
        FGPriv --> FG["FilterGraph"]
        FG -->|"parse graph_desc"| LibavfilterGraph["libavfilter AVFilterGraph"]
        LibavfilterGraph --> InFilters["InputFilter[] (buffersrc)"]
        LibavfilterGraph --> OutFilters["OutputFilter[] (buffersink)"]
        FGPriv --> Scheduler["Scheduler (sch_add_filtergraph)"]
    end

    subgraph InputBinding["Input Binding"]
        InputStream["InputStream (demuxer + decoder)"]
        StandaloneDecoder["Decoder (standalone)"]
        FilterGraph_Output["OutputFilter of another filtergraph"]

        InputStream -->|"ifilter_bind_ist"| InFilters
        StandaloneDecoder -->|"ifilter_bind_dec"| InFilters
        FilterGraph_Output -->|"ifilter_bind_fg"| InFilters
    end

    subgraph OutputBinding["Output Binding"]
        OutFilters -->|"ofilter_bind_enc"| Encoder["Encoder"]
        FGPriv --> Scheduler
        Encoder --> Scheduler
    end

    subgraph RuntimeProcessing["Runtime Processing"]
        FilterThread["Filter Thread"]
        FilterThread --> LibavfilterGraph
        FilterThread --> Scheduler
        LibavfilterGraph --> Encoder
        InputStream --> FilterThread
        FilterThread --> OutFilters
    end

    HWDevice["Global filter_hw_device"]
    HWDevice -.-> LibavfilterGraph
    HWDevice -.-> Encoder
```

Sources: `[fftools/ffmpeg_filter.c:44-1150]()`, `[fftools/ffmpeg_enc.c:159-208]()`, `[fftools/ffmpeg_opt.c:52]()`

---

