<!-- source: DeepWiki mcp.deepwiki.com · repo Songssx/ComfyUI-MiniMaxH3-TimelineDirector · page 5 Testing and Experiments · fetched 2026-11-12 -->

# Testing and Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/browser_prompt_interaction.py
- tests/smoke_finite_segments.py
- tests/smoke_media_pipeline.py

</details>



The `tests/` directory contains validation scripts, integration smoke tests, browser-based user interface automation, and algorithmic A/B experiment runners for the `ComfyUI-MiniMaxH3-TimelineDirector` codebase. These tools ensure that the media processing pipeline, finite segment expansion, timeline UI behaviors, and progressive sampling runtimes maintain correctness across modifications.

For details on individual test suites, see the child pages:
- [Smoke and Unit Tests](#5.1)
- [Browser and API Experiments](#5.2)

```mermaid
graph TD
    A["Testing Suite Overview"] --> B["Smoke & Unit Tests"]
    A --> C["Browser & API Experiments"]
    B --> D["Media Pipeline Smoke\ntests/smoke_media_pipeline.py"]
    B --> E["Finite Segments Smoke\ntests/smoke_finite_segments.py"]
    C --> F["Prompt Interaction Automation\ntests/browser_prompt_interaction.py"]
    C --> G["A/B Latent Guide Experiments"]
```
Sources: `tests/smoke_media_pipeline.py:1-433`, `tests/smoke_finite_segments.py:1-337`, `tests/browser_prompt_interaction.py:1-102`

---

## 5.1 Smoke and Unit Tests

The smoke test suite verifies backend schema definitions, media pipeline transformations, reference sizing, and finite segment expansions without requiring a full ComfyUI server startup. Scripts like `tests/smoke_media_pipeline.py` and `tests/smoke_finite_segments.py` mock or initialize minimal `PromptServer` instances to exercise route registration and tensor outputs.

```mermaid
graph TD
    sub-title["Natural Language Space to Code Entity Space: Smoke Testing"]
    NS["Media Pipeline Validation"] -->|Invokes| CP["tests/smoke_media_pipeline.py"]
    CP -->|Validates Schema| RS["backend.MiniMaxH3TimelinePlanner.define_schema()\nbackend.MiniMaxH3TimelineEncoder.define_schema()"]
    CP -->|Builds References| BR["backend._build_references()"]
    CP -->|Creates Plan| TP["backend._create_timeline_plan()"]
    
    FS["Finite Segments Validation"] -->|Invokes| FP["tests/smoke_finite_segments.py"]
    FP -->|Expands Plan| FSE["finite.MiniMaxH3FiniteSegmentExpansion.execute()"]
    FP -->|Executes Sampler| FSS["finite.MiniMaxH3FiniteSegmentSampler.execute()"]
```
Sources: `tests/smoke_media_pipeline.py:40-147`, `tests/smoke_finite_segments.py:59-157`

For detailed breakdowns of the standalone smoke scripts and JavaScript segment window test routines, see [Smoke and Unit Tests](#5.1).

---

## 5.2 Browser and API Experiments

UI regression and interaction behaviors are verified through browser automation scripts utilizing Playwright. These tests check node resizing rules, prompt text area behaviors, wheel event isolation, and LiteGraph node compatibility under both standard and Vue-based node rendering modes. Additionally, research experiments investigate A/B comparisons for latent guide strategies.

```mermaid
graph TD
    sub-title["Natural Language Space to Code Entity Space: Browser Automation"]
    UI["UI Regression Testing"] -->|Launches Playwright| PA["tests/browser_prompt_interaction.py"]
    PA -->|Validates Element| GE["page.locator('[data-global-prompt]')"]
    PA -->|Tests Resize| RE["page.mouse.move() & page.mouse.down()"]
    PA -->|Tests Wheel Isolation| WH["page.mouse.wheel()"]
    
    AB["A/B Latent Guide Experiments"] -->|Evaluates| EXP["tests/experiments A/B runner"]
```
Sources: `tests/browser_prompt_interaction.py:1-102`

For details on Playwright automation scripts and A/B API evaluation runners, see [Browser and API Experiments](#5.2).

---

