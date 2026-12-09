<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 8 VLM Benchmark Catalog · fetched 2026-11-28 -->

# VLM Benchmark Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/supported_dataset/llm.md](docs/en/get_started/supported_dataset/llm.md)
- [docs/en/get_started/supported_dataset/vlm.md](docs/en/get_started/supported_dataset/vlm.md)
- [docs/zh/get_started/supported_dataset/llm.md](docs/zh/get_started/supported_dataset/llm.md)
- [docs/zh/get_started/supported_dataset/vlm.md](docs/zh/get_started/supported_dataset/vlm.md)
- [evalscope/api/benchmark/adapters/multi_choice_adapter.py](evalscope/api/benchmark/adapters/multi_choice_adapter.py)
- [evalscope/api/benchmark/adapters/vision_language_adapter.py](evalscope/api/benchmark/adapters/vision_language_adapter.py)
- [evalscope/api/benchmark/meta.py](evalscope/api/benchmark/meta.py)
- [evalscope/api/evaluator/cache.py](evalscope/api/evaluator/cache.py)
- [evalscope/api/messages/chat_message.py](evalscope/api/messages/chat_message.py)
- [evalscope/benchmarks/mm_bench/__init__.py](evalscope/benchmarks/mm_bench/__init__.py)
- [evalscope/benchmarks/mm_bench/mm_bench_adapter.py](evalscope/benchmarks/mm_bench/mm_bench_adapter.py)
- [evalscope/benchmarks/mm_star/__init__.py](evalscope/benchmarks/mm_star/__init__.py)
- [evalscope/benchmarks/mm_star/mm_star_adapter.py](evalscope/benchmarks/mm_star/mm_star_adapter.py)
- [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py](evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py)
- [evalscope/benchmarks/omni_bench/omni_bench_adapter.py](evalscope/benchmarks/omni_bench/omni_bench_adapter.py)
- [evalscope/utils/io_utils.py](evalscope/utils/io_utils.py)
- [tests/benchmark/test_eval.py](tests/benchmark/test_eval.py)
- [tests/benchmark/test_vlm.py](tests/benchmark/test_vlm.py)

</details>



## Purpose and Scope

This page documents the **Vision-Language Model (VLM) evaluation benchmarks** supported by EvalScope. VLM benchmarks evaluate multimodal models that process visual inputs (images, video) and audio alongside text to perform tasks such as visual question answering, mathematical reasoning with diagrams, document understanding (OCR), hallucination detection, and multimodal knowledge assessment.

EvalScope currently supports a vast array of VLM benchmarks. This page provides a high-level overview of the architecture, adapter systems, and categories, linking to detailed child pages for specific benchmark groups.

**Related pages:**
- For text-only LLM benchmarks, see [LLM Benchmark Catalog](#7)
- For multimodal knowledge/QA benchmarks, see [Multimodal Knowledge Benchmarks](#8.1)
- For visual reasoning and math benchmarks, see [Visual Reasoning Benchmarks](#8.2)
- For document and OCR benchmarks, see [OCR and Document Benchmarks](#8.3)
- For hallucination benchmarks, see [Hallucination and Perception Benchmarks](#8.4)
- For video and audio benchmarks, see [Video and Audio Benchmarks](#8.5)
- For AIGC (Text-to-Image/Video) metrics, see [AIGC Benchmarks](#8.6)

---

## VLM Benchmark Categories

VLM benchmarks in EvalScope are categorized by the primary capability they measure. The following table highlights prominent supported benchmarks:

| Benchmark Name | Task Categories | Key Metrics | Code Reference |
|----------------|----------------|-------------|----------------|
| **Knowledge** ||||
| `mmmu` / `mmmu_pro` | Knowledge, MultiModal, QA | `acc` | [tests/benchmark/test_vlm.py:46-54]() |
| `mm_bench` | Knowledge, MultiModal, QA | `acc` | [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:83-122]() |
| `cmmmu` | Chinese Knowledge, MultiModal | `acc` | [tests/benchmark/test_vlm.py:56-63]() |
| **Reasoning** ||||
| `math_vista` | Math, Reasoning, MCQ | `acc` | [tests/benchmark/test_vlm.py:66-70]() |
| `mm_star` | Vision-Dependent Reasoning | `acc` | [evalscope/benchmarks/mm_star/mm_star_adapter.py:30-69]() |
| `olympiad_bench` | Math, Physics Reasoning | `acc` | [tests/benchmark/test_vlm.py:132-148]() |
| **OCR & Doc** ||||
| `ocr_bench` | OCR, Document QA | `acc` | [tests/benchmark/test_vlm.py:189-194]() |
| `docvqa` | Document Understanding | `anls` | [tests/benchmark/test_vlm.py:177-182]() |
| `maritime_ocr_bench`| Domain-specific OCR | `acc` | [tests/benchmark/test_vlm.py:195-199]() |
| **Video & Audio** ||||
| `mvbench` | Video Understanding | `acc` | [docs/en/get_started/supported_dataset/vlm.md:43-43]() |
| `air_bench_chat` | Audio, Instruction Following | `acc` | [docs/en/get_started/supported_dataset/vlm.md:9-9]() |
| `videomme_v2` | Video Multi-choice | `acc` | [docs/en/get_started/supported_dataset/vlm.md:57-57]() |

Sources: [docs/en/get_started/supported_dataset/vlm.md:5-63](), [tests/benchmark/test_vlm.py:46-217]()

---

## VLM Evaluation Architecture

### Multimodal Data Flow
The architecture bridges raw multimodal datasets to model-agnostic `Sample` objects. The `VisionLanguageAdapter` handles the interleaving of text, images, and video content.

Title: VLM Evaluation Logic and Entities
```mermaid
graph TB
    subgraph "Data Sources"
        Raw["Dataset Record<br/>(Dict[str, Any])"]
        Meta["BenchmarkMeta<br/>(max_image_bytes, subset_list)"]
    end
    
    subgraph "Adapter Logic (evalscope.api.benchmark.adapters)"
        VLA["VisionLanguageAdapter<br/>(Image/Video handling)"]
        MCA["MultiChoiceAdapter<br/>(MCQ Logic)"]
        RTS["record_to_sample()"]
    end
    
    subgraph "Core Entities (evalscope.api)"
        Sample["Sample<br/>(input, target, choices)"]
        CMU["ChatMessageUser"]
        CImg["ContentImage"]
        CTxt["ContentText"]
        CVid["ContentVideo"]
    end
    
    subgraph "Output & Scoring"
        MO["ModelOutput"]
        MS["match_score()"]
        Result["SampleScore"]
    end
    
    Raw --> RTS
    Meta --> VLA
    VLA --> RTS
    MCA --> RTS
    RTS --> Sample
    Sample --> CMU
    CMU --> CImg
    CMU --> CTxt
    CMU --> CVid
    MO --> MS
    Sample --> MS
    MS --> Result
```
Sources: [evalscope/api/benchmark/adapters/vision_language_adapter.py:10-43](), [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:57-80](), [evalscope/api/benchmark/meta.py:14-123]()

---

## VisionLanguageAdapter System

The `VisionLanguageAdapter` is the specialized base class for all multimodal benchmarks. It provides critical utilities for handling non-textual data.

### Key Capabilities
*   **Image Compression**: Automatically handles `max_image_bytes` configuration to prevent payload errors (e.g., 413 errors) by downscaling or re-encoding images before Base64 conversion [evalscope/api/benchmark/adapters/vision_language_adapter.py:15-43]().
*   **Media Parsing**: Uses `_parse_text_with_media` to interleave text segments with `<image x>` or `<video x>` placeholders into `Content` lists [evalscope/api/benchmark/adapters/vision_language_adapter.py:58-96]().
*   **Base64 Encoding**: Provides `_image_bytes_to_base64` for standardizing image representation across different model backends [evalscope/api/benchmark/adapters/vision_language_adapter.py:20-43]().

### Adapter Inheritance Structure

Title: Multimodal Adapter Hierarchy
```mermaid
graph TD
    subgraph "Abstract Layer"
        DA["DefaultDataAdapter"]
        VLA["VisionLanguageAdapter"]
        MCA["MultiChoiceAdapter"]
    end

    subgraph "Benchmark Implementations"
        MMB["MMBenchAdapter"]
        MMS["MMStarAdapter"]
        CCB["CCBenchAdapter"]
        OBB["OmniBenchAdapter"]
    end

    DA --> VLA
    DA --> MCA
    VLA --> MMB
    MCA --> MMB
    VLA --> MMS
    MCA --> MMS
    VLA --> CCB
    MCA --> CCB
    VLA --> OBB
```
Sources: [evalscope/api/benchmark/adapters/vision_language_adapter.py:10-10](), [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:123-123](), [evalscope/benchmarks/mm_star/mm_star_adapter.py:70-70]()

---

## Configuration and Execution

VLM evaluations are configured via `TaskConfig`. Users can specify image size limits and multimodal parameters in `dataset_args`.

### Example: Basic VLM Task
```python
from evalscope import run_task, TaskConfig

task_cfg = TaskConfig(
    model='qwen-vl-plus',
    datasets=['mmmu', 'math_vista'],
    dataset_args={
        'mmmu': {
            'subset_list': ['Math', 'Physics'],
            'max_image_bytes': '5mb'  # Limit image size
        }
    },
    limit=10
)
run_task(task_cfg)
```
Sources: [tests/benchmark/test_vlm.py:19-54](), [evalscope/api/benchmark/meta.py:117-123]()

### Specialized Parameters
Certain benchmarks like `omni_bench` allow toggling specific modalities:
*   `use_image`: Whether to include visual input [tests/benchmark/test_vlm.py:126-126]().
*   `use_audio`: Whether to include audio input [tests/benchmark/test_vlm.py:127-127]().

---

## Child Pages

For detailed lists of subsets, metric definitions, and benchmark-specific configuration examples, refer to the following sub-sections:

*   **[Multimodal Knowledge Benchmarks](#8.1)**: In-depth coverage of `MMMU`, `MMBench`, `CMMMU`, and `ScienceQA`.
*   **[Visual Reasoning Benchmarks](#8.2)**: Details on `MathVista`, `MathVision`, `CharXiv`, and `OlympiadBench`.
*   **[OCR and Document Benchmarks](#8.3)**: Focus on `OCRBench`, `DocVQA`, `ChartQA`, and `OmniDocBench`.
*   **[Hallucination and Perception Benchmarks](#8.4)**: Coverage for `POPE`, `HallusionBench`, and `BLINK`.
*   **[Video and Audio Benchmarks](#8.5)**: Evaluation of temporal and acoustic models using `MVBench`, `VideoMME`, `AIR-Bench`, and `LibriSpeech`.
*   **[AIGC Benchmarks](#8.6)**: Metrics for image/video generation and editing quality.

---

