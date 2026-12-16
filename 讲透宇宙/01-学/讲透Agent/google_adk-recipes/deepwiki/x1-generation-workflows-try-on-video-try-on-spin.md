<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · extra page Generation Workflows (Try-On, Video Try-On, Spin) · fetched 2026-11-13 -->

# Generation Workflows (Try-On, Video Try-On, Spin)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/genmedia-for-commerce/genmedia4commerce/eval/prompts/outfit_wearer.md](core/python/genmedia-for-commerce/genmedia4commerce/eval/prompts/outfit_wearer.md)
- [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/classify.py](core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/classify.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py](core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py](core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py)
- [core/python/genmedia-for-commerce/tests/workflows/tryon/test_pipeline.py](core/python/genmedia-for-commerce/tests/workflows/tryon/test_pipeline.py)

</details>



This page provides full technical documentation for the generation workflows inside the `genmedia-for-commerce` recipe (`core/python/genmedia-for-commerce/genmedia4commerce/workflows/`) [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:1-25](), specifically focusing on the virtual try-on (`workflows/tryon`) and video try-on (`workflows/video_tryon`) pipelines. It covers classification, reference extraction, skin/wearer preprocessing, styling plans, prompt building, caching, and evaluation harnesses.

---

## 1. Try-On Pipeline Architecture & Classification

The virtual try-on workflow coordinates product classification, wearer body preparation, prompt formulation, and iterative generation. The main entry point is `run_tryon` in `core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py` [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:15-25]().

### Input Validation and Preparation
Before execution, user requests are validated via `_validate(req)` to ensure valid image counts and non-empty inputs [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:90-100](). Up to `MAX_PRODUCT_IMAGES` (20) are permitted [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:87-95](). 

The wearer preparation function `_prepare` handles body cropping, face extraction, and outfit styling plans in parallel using `asyncio.gather()` [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:135-143]() and caches results via `TryOnCache` [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:111-127]().

### Classification Logic
Product photos are analyzed using `classify_products` in `core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/classify.py` [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/classify.py:15-40](). Rather than using ultra-fast low-latency models which can misidentify context, the classifier model maps out individual photo rows containing categories, descriptions, sides, presentation modes (`worn` vs `flat`), and garment spans (`_spans`, `_set_span`) [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/classify.py:88-113]().

```mermaid
graph TD
    A["TryOnRequest"] -->|Calls| B["_validate"]
    B -->|Invokes| C["classify_products"]
    C -->|Extracts Rows & Spans| D["_spans & _set_span"]
    D -->|Builds Product Entities| E["Product & ProductRef"]
    E -->|Prepared via| F["_prepare"]
    F -->|Constructs Prompt| G["PromptSpec"]
    
    subclass["Code Entities in Try-On Pipeline"]
    style A stroke:#000,fill:#none
    style C stroke:#000,fill:#none
    style F stroke:#000,fill:#none
    style G stroke:#000,fill:#none
```
*Sources: [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:90-158](), [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/classify.py:15-113]()*

---

## 2. Video Try-On Pipeline

The video try-on pipeline (`core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py`) extends image try-on by dressing a person and subsequently animating the resulting composite [core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py:15-16]().

### Workflow Execution and Framing
Requests are validated through `_validate` to enforce proper aspect ratios (`gen.VIDEO_ASPECT_RATIOS`), motion types, and source images [core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py:99-116](). 

The helper function `stage_one_image` calculates matching aspect ratios for the initial try-on image stage (e.g., forcing 9:16 aspect ratio when requested by the target video parameters) [core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py:118-126](). The method `_tryon_request` constructs the stage-one try-on specification, setting up front views and individual back views so the video generation can dynamically pivot or turn [core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py:129-150]().

```mermaid
graph TD
    A["VideoTryOnRequest"] -->|Validated by| B["_validate"]
    B -->|Determines Aspect Ratio| C["stage_one_image"]
    C -->|Generates TryOnRequest| D["_tryon_request"]
    D -->|Executes Stage 1 Image Try-On| E["run_tryon"]
    E -->|Animates Result via| F["branch.animate"]
    
    subclass["Video Try-On Code Flow"]
    style A stroke:#000,fill:#none
    style B stroke:#000,fill:#none
    style C stroke:#000,fill:#none
    style D stroke:#000,fill:#none
    style E stroke:#000,fill:#none
    style F stroke:#000,fill:#none
```
*Sources: [core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py:99-150]()*

---

## 3. Evaluation Prompts, Caching, and Golden Tests

Pipelines rely heavily on strict quality rubrics and mocked verification test suites to guarantee deterministic generation outputs.

### Evaluation Prompts (`outfit_wearer.md`)
The evaluation criteria for judge models are specified in markdown prompt templates such as `core/python/genmedia-for-commerce/genmedia4commerce/eval/prompts/outfit_wearer.md` [core/python/genmedia-for-commerce/genmedia4commerce/eval/prompts/outfit_wearer.md:1](). This prompt defines constraints regarding preservation of wearer body shape, skin tones, facial identity, garment hanging behavior under different poses, and prohibition of mannequin artifacts or unauthorized alterations [core/python/genmedia-for-commerce/genmedia4commerce/eval/prompts/outfit_wearer.md:1]().

### Golden Prompt Tests & Fakes (`test_pipeline.py`)
To test pipeline resilience without invoking live multimodal billing-heavy models during standard CI runs, unit tests utilize a comprehensive `Fakes` fixture class in `core/python/genmedia-for-commerce/tests/workflows/tryon/test_pipeline.py` [core/python/genmedia-for-commerce/tests/workflows/tryon/test_pipeline.py:63-83](). This test harness intercepts media cropping (`media.crop_box`), outfit judgment (`outfit.evaluate_outfit`), box scaling, and detail search operations (`details.find`) [core/python/genmedia-for-commerce/tests/workflows/tryon/test_pipeline.py:84-154]().

*Sources: [core/python/genmedia-for-commerce/genmedia4commerce/eval/prompts/outfit_wearer.md:1](), [core/python/genmedia-for-commerce/tests/workflows/tryon/test_pipeline.py:63-154]()*

---

