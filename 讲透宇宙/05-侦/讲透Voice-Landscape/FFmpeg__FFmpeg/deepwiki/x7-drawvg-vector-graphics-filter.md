<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page DrawVG Vector Graphics Filter · fetched 2026-12-09 -->

# DrawVG Vector Graphics Filter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavfilter/qrencode.c](libavfilter/qrencode.c)
- [libavfilter/src_avsynctest.c](libavfilter/src_avsynctest.c)
- [libavfilter/vf_datascope.c](libavfilter/vf_datascope.c)
- [libavfilter/vf_drawtext.c](libavfilter/vf_drawtext.c)
- [libavfilter/vf_pad.c](libavfilter/vf_pad.c)
- [libavfilter/vf_shear.c](libavfilter/vf_shear.c)
- [libavfilter/vf_stack.c](libavfilter/vf_stack.c)
- [libavfilter/vf_tile.c](libavfilter/vf_tile.c)
- [libavfilter/vf_tinterlace.c](libavfilter/vf_tinterlace.c)
- [libavfilter/vf_tpad.c](libavfilter/vf_tpad.c)
- [libavfilter/vsrc_testsrc.c](libavfilter/vsrc_testsrc.c)

</details>



## Purpose and Scope
The DrawVG filter (`vf_drawvg`) is a video filter in `libavfilter` designed to render 2D vector graphics onto video frames utilizing a domain-specific vector graphics scripting (VGS) language and Cairo integration. It provides a structured, declarative syntax to construct complex shapes, paths, gradients, and runtime-evaluated animations driven by video frame properties.

Sources: `libavfilter/vsrc_testsrc.c:54-102`, `libavfilter/vf_pad.c:89-106`

## High-Level Architecture
The filter initializes a parsing engine for VGS scripts, maintains frame-dependent evaluation states (`VGSEvalState`), and executes rendering passes targeting Cairo surfaces (`cairo_surface_t`) mapped directly onto FFmpeg `AVFrame` data planes.

**DrawVG System Data Flow**
```mermaid
graph TB
    subgraph "libavfilter::vf_drawvg.c"
        [DrawVGContext] --> [VGSProgram]
        [VGSProgram] --> [VGSStatement]
        [AVFilterContext] --> [DrawVGContext]
    end
    
    subgraph "Rendering Pipeline"
        [AVFrame] --> [FFDrawContext]
        [FFDrawContext] --> [cairo_surface_t]
        [cairo_surface_t] --> [cairo_t]
    end
```

Sources: `libavfilter/vf_pad.c:102-106`, `libavfilter/vsrc_testsrc.c:54-66`

## Script Language (VGS)
The Vector Graphics Scripting (VGS) language handles path plotting, transformation matrices, state persistence (`save`/`restore`), and color assignments. It supports arithmetic expressions parsed via FFmpeg's expression engine (`av_expr_parse_and_eval`).

**VGS Syntax Parsing Model**
```mermaid
graph LR
    subgraph "VGS Syntax Parsers"
        [av_expr_parse_and_eval] --> [VGSArgument]
        [VGSStatement] --> [VGSCommandEnum]
    end
```

Sources: `libavfilter/vf_pad.c:136-145`, `libavfilter/vsrc_testsrc.c:108-127`

## Parser Architecture
The parser processes script buffers into executable AST nodes or instruction arrays (`VGSProgram`), validating syntax structures and binding variables.

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `VGSParser` | Script parsing state | `source`, `cursor`, `depth` |
| `VGSProgram` | Compiled instruction list | `statements[]`, `statements_count` |
| `VGSStatement` | Individual command representation | `cmd`, `args[]`, `args_count` |

Sources: `libavfilter/vf_pad.c:89-106`, `libavfilter/vsrc_testsrc.c:54-65`

## Interpreter (Evaluation Engine)
The evaluation engine runs per frame (`activate`), calculating variable bindings such as timestamp `t`, frame index `n`, and dimensions (`w`, `h`), and executing the compiled VGS program against the current Cairo context.

**Evaluation Control Flow**
```mermaid
graph TB
    subgraph "Evaluation Control Flow"
        [activate] --> [ff_inlink_consume_frame]
        [ff_inlink_consume_frame] --> [vgs_eval]
        [vgs_eval] --> [ff_filter_frame]
    end
```

Sources: `libavfilter/vsrc_testsrc.c:174-203`, `libavfilter/vf_tpad.c:92-129`

## FFmpeg Filter Integration
DrawVG hooks into `libavfilter` via standard `query_formats`, `init`, `uninit`, and `activate` callbacks, utilizing `FFDrawContext` for pixel format negotiation and buffer mapping.

**AVFilter Lifecycle Integration**
```mermaid
graph TB
    subgraph "AVFilter Registration"
        [ff_vf_drawvg] --> [init]
        [init] --> [query_formats]
        [query_formats] --> [ff_set_common_formats2]
    end
```

Sources: `libavfilter/vf_pad.c:75-81`, `libavfilter/vsrc_testsrc.c:129-142`

## Performance Considerations
- **Initialization Cost**: VGS script parsing and expression compilation occur once during `init` to prevent per-frame overhead `[libavfilter/vsrc_testsrc.c:129-142]()`.
- **Expression Evaluation**: Dynamic parameters are evaluated per frame using `av_expr_parse_and_eval()` `[libavfilter/vf_pad.c:136-145]()`.
- **Memory Management**: Frame buffers and rendering contexts are managed via reference counting and cached structures `[libavfilter/vsrc_testsrc.c:144-150]()`.

Sources: `libavfilter/vsrc_testsrc.c:129-150`, `libavfilter/vf_pad.c:136-145`

---

