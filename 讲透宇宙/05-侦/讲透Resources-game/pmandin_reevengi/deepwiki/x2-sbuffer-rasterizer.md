<!-- source: DeepWiki mcp.deepwiki.com · repo pmandin/reevengi · extra page SBuffer Rasterizer · fetched 2026-11-16 -->

# SBuffer Rasterizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/r_soft/draw.c](src/r_soft/draw.c)
- [src/r_soft/draw.h](src/r_soft/draw.h)
- [src/r_soft/draw_sbuffer.c](src/r_soft/draw_sbuffer.c)
- [src/r_soft/draw_sbuffer.h](src/r_soft/draw_sbuffer.h)
- [src/r_soft/draw_sbuffer16.h](src/r_soft/draw_sbuffer16.h)
- [src/r_soft/draw_sbuffer24.h](src/r_soft/draw_sbuffer24.h)
- [src/r_soft/draw_sbuffer32.h](src/r_soft/draw_sbuffer32.h)
- [src/r_soft/draw_sbuffer8.h](src/r_soft/draw_sbuffer8.h)

</details>



## Purpose and Scope

The SBuffer (Segment/Span Buffer) rasterizer is the core software rendering subsystem in `reevengi` (`src/r_soft/`), responsible for scanline-based polygon rasterization, depth testing (`z-testing`), and fragment sorting for Resident Evil background and character geometry. It manages screen rows using discrete segment and span structures to handle occlusions and render primitives across 8-bit, 16-bit, 24-bit, and 32-bit color depths.

Sources: `[src/r_soft/draw_sbuffer.c:1-128]`, `[src/r_soft/draw_sbuffer.h:1-56]()`

---

## Data Structures and Memory Layout

The SBuffer architecture organizes screen rasterization per scanline row using static/dynamic arrays bounded by `MAX_SEGMENTS` and `MAX_SPANS`.

* `sbuffer_point_t`: Defines vertex attributes at segment endpoints, including screen coordinate `x`, RGB color floats (`r`, `g`, `b`), texture coordinates (`u`, `v`), and inverse depth `w` (`1/z`) `[src/r_soft/draw_sbuffer.h:34-40]()`.
* `sbuffer_segment_t`: Represents a rasterized line segment on a scanline, storing rendering parameters (`render_mode`, `tex_num_pal`, `masking`), a pointer to `render_texture_t`, and `start`/`end` `sbuffer_point_t` structures `[src/r_soft/draw_sbuffer.h:43-50]()`.
* `sbuffer_span_t`: Represents a contiguous span interval (`x1` to `x2`) on a row, referencing a segment `id` and chaining to the `next` span `[src/r_soft/draw_sbuffer.c:72-76]()`.
* `sbuffer_row_t`: Manages the collection of segments (`segment[]`) and spans (`span[]`) for a single vertical scanline row, keeping track of `num_segs`, `num_spans`, and `first_span` `[src/r_soft/draw_sbuffer.c:78-86]()`.

```mermaid
graph TD
  sbuffer_row_t["sbuffer_row_t"] -->|contains arrays| sbuffer_segment_t["sbuffer_segment_t[]"]
  sbuffer_row_t -->|contains arrays| sbuffer_span_t["sbuffer_span_t[]"]
  sbuffer_segment_t -->|stores endpoints| sbuffer_point_t["sbuffer_point_t (start/end)"]
  sbuffer_span_t -->|references| sbuffer_segment_t
  sbuffer_segment_t -->|points to| render_texture_t["render_texture_t"]
```

Sources: `[src/r_soft/draw_sbuffer.c:56-86]`, `[src/r_soft/draw_sbuffer.h:30-50]()`

---

## Span/Segment Buffer Algorithm and Z-Testing

When geometry primitives (triangles, quads, or polygons) are submitted via `polyFill`, `polyGouraud`, or `polyTexture`, the rasterizer breaks them down into horizontal line intervals. Each scanline row processes incoming segments against existing spans using a depth test (`z-testing`).

The function pointer `gen_seg_spans` is configured at initialization to point to either `gen_seg_spans_ztest` or `gen_seg_spans_noztest` `[src/r_soft/draw_sbuffer.c:119-149]()`. 

```mermaid
graph TD
  subgraph CodeEntitySpace ["SBuffer Control Flow"]
    A[draw_init_sbuffer] -->|sets callback| B["gen_seg_spans = gen_seg_spans_ztest"]
    C[draw_poly_sbuffer] -->|generates hlines| D[gen_seg_spans]
    D --> E{Z-Test Enabled?}
    E -->|Yes| F[gen_seg_spans_ztest]
    E -->|No| G[gen_seg_spans_noztest]
    F --> H[flush_sbuffer]
    G --> H
    H --> I[draw_render_fill / draw_render_gouraud / draw_render_textured]
  end
```

Sources: `[src/r_soft/draw_sbuffer.c:119-152]`, `[src/r_soft/draw_sbuffer.c:192-233]()`

---

## Span Generation and Clipping Cases

When inserting a new segment into a row's span list, the algorithm compares the depth (`w` value) of the incoming segment against existing spans. This yields specific geometric overlap cases, defined by segment relationship constants:

* `SEG1_FRONT`: The new segment is entirely in front of the existing span (occludes it).
* `SEG1_BEHIND`: The new segment is entirely behind the existing span (discarded or clipped).
* `SEG1_CLIP_LEFT`: Partial overlap where the new segment extends past the left edge of the existing span.
* `SEG1_CLIP_RIGHT`: Partial overlap where the new segment extends past the right edge of the existing span.

Constants such as `MAX_SEGMENTS` (128), `MAX_SPANS` (256), and `SPAN_INVALID` (-1) govern buffer limits and state tracking during these clipping evaluations `[src/r_soft/draw_sbuffer.c:56-64]()`.

Sources: `[src/r_soft/draw_sbuffer.c:56-87]`, `[src/r_soft/draw_sbuffer.c:119-120]()`

---

## Flush to Surface and Rendering Backends

Once all primitives for a frame have been decomposed into spans across all rows, `flush_sbuffer` iterates through `sbuffer_rows` and draws the final pixels to the target `SDL_Surface` `[src/r_soft/draw_sbuffer.c:112]()`. 

The drawing operation dispatches to specific rendering functions based on color depth (8, 16, 24, or 32 bits) and perspective correction mode (`PERSCORR_LINE`, `PERSCORR_P16`, `PERSCORR_PIX`, or `NO_PERSCORR`) `[src/r_soft/draw_sbuffer.c:192-233]()`.

| Color Depth | Fill Routine | Gouraud Routine | Textured Routine (Sample) |
| :--- | :--- | :--- | :--- |
| **8-bit** | `draw_render_fill8` `[src/r_soft/draw_sbuffer8.h:31]()` | `draw_render_gouraud8_pc0` `[src/r_soft/draw_sbuffer8.h:33]()` | `draw_render_textured8_pc0trans` `[src/r_soft/draw_sbuffer8.h:42]()` |
| **16-bit** | `draw_render_fill16` `[src/r_soft/draw_sbuffer16.h:31]()` | `draw_render_gouraud16_pc1` `[src/r_soft/draw_sbuffer16.h:34]()` | `draw_render_textured16_pc1trans` `[src/r_soft/draw_sbuffer16.h:43]()` |
| **24-bit** | `draw_render_fill24` `[src/r_soft/draw_sbuffer24.h:31]()` | `draw_render_gouraud24_pc1` `[src/r_soft/draw_sbuffer24.h:34]()` | `draw_render_textured24_pc2trans` `[src/r_soft/draw_sbuffer24.h:44]()` |
| **32-bit** | `draw_render_fill32` `[src/r_soft/draw_sbuffer32.h:31]()` | `draw_render_gouraud32_pc1` `[src/r_soft/draw_sbuffer32.h:34]()` | `draw_render_textured32_pc3trans` `[src/r_soft/draw_sbuffer32.h:45]()` |

For 68k-based targets, optimized assembly routines (e.g., `draw_render_textured16_pc1opaquem68k`) are conditionally compiled into the pipeline `[src/r_soft/draw_sbuffer.c:201-204]`, `[src/r_soft/draw_sbuffer8.h:47-52]()`.

Sources: `[src/r_soft/draw_sbuffer.c:192-244]`, `[src/r_soft/draw_sbuffer8.h:31-52]`, `[src/r_soft/draw_sbuffer16.h:31-52]`, `[src/r_soft/draw_sbuffer24.h:31-47]`, `[src/r_soft/draw_sbuffer32.h:31-47]`

---

