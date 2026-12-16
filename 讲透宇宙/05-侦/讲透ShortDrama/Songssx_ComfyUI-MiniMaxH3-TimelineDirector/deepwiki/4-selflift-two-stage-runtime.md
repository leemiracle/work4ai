<!-- source: DeepWiki mcp.deepwiki.com · repo Songssx/ComfyUI-MiniMaxH3-TimelineDirector · page 4 SelfLift Two-Stage Runtime · fetched 2026-11-12 -->

# SelfLift Two-Stage Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- selflift_runtime/NOTICE.md
- selflift_runtime/__init__.py
- selflift_runtime/nodes.py

</details>



The SelfLift Two-Stage Runtime is a bundled progressive-resolution sampling runtime integrated into MiniMax H3 Timeline Director. Derived from `facok/comfyui-SelfLift` and adapted for MiniMax H3 latent-upscaler architectures, it accelerates long-video segment generation by executing initial sampling steps on a spatially downscaled latent, lifting the clean endpoint to target resolution using an upscaler or consistency lift, re-noising at a transition sigma, and completing the schedule at full resolution [selflift_runtime/NOTICE.md:1-7](), [selflift_runtime/nodes.py:1-13]().

Sources:
- `selflift_runtime/NOTICE.md:1-8`
- `selflift_runtime/nodes.py:1-13`

## Architecture and Segment Integration

The runtime plugs directly into the segment sampling pipeline to handle nested audio-video latents and high-resolution video continuations. It exposes nodes such as `SelfLiftH3Sampler` for audio-video models and manages low-resolution temporal carries across chunked timeline segments [selflift_runtime/__init__.py:1-5](), [selflift_runtime/nodes.py:81-118]().

```mermaid
flowchart TD
    subcode ["Natural Language to Code Entity Mapping"]
        Node["SelfLiftH3Sampler\n(selflift_runtime/nodes.py)"]
        Engine["progressive_sample\n(selflift_runtime/selflift.py)"]
        Upscale["h3_upscaler\n(selflift_runtime/h3_upscaler.py)"]
        Tiling["h3_tiling\n(selflift_runtime/h3_tiling.py)"]
        TST["h3_tst\n(selflift_runtime/h3_tst.py)"]

        Node -->|Calls| Engine
        Engine -->|Invokes| Upscale
        Upscale -->|Passes To| Tiling
        Engine -->|Uses| TST
    end
```
Sources:
- `selflift_runtime/__init__.py:1-6`
- `selflift_runtime/nodes.py:81-118`

## Progressive Sampling Flow

```mermaid
sequenceDiagram
    participant S as "SelfLiftH3Sampler"
    participant E as "progressive_sample"
    participant U as "h3_upscaler"
    participant F as "EulerSampler"

    Note over S,F: "Stage 1: Low-Resolution Sampling"
    S->>E: "Run initial steps on downscaled latent"
    E->>F: "Sample up to transition_step"
    Note over S,F: "Stage 2: Resolution Lift & Re-noising"
    E->>U: "Upscale latent via h3_upscaler"
    Note over S,F: "Stage 3: Full-Resolution Finish"
    E->>F: "Complete schedule at target resolution"
```
Sources:
- `selflift_runtime/nodes.py:1-158`

## Child Page Index

For detailed technical breakdowns of the components making up the SelfLift Two-Stage Runtime, refer to the following child pages:

- **Progressive Sampling Nodes**: Covers `SelfLiftH3Sampler`, `SelfLiftImageSampler`, `SelfLiftH3TST`, and the `progressive_sample` engine parameters including `transition_step`, `lowres_scale`, `rho`, `w_min`/`w_max`, and low-res carry mechanisms. For details, see [Progressive Sampling Nodes](#4.1).
- **Latent Upscaling, Tiling and Diagnostics**: Covers `h3_upscaler` model loading and compatibility checks, `h3_tiling` for high-resolution passes, `h3_tst` temporal state transport, and diagnostics and wall-time instrumentation via `_StageTimer`. For details, see [Latent Upscaling, Tiling and Diagnostics](#4.2).

Sources:
- `selflift_runtime/nodes.py:1-72`

---

