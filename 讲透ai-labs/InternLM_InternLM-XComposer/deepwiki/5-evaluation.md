<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM-XComposer · page 5 Evaluation · fetched 2026-11-19 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/4k.png](assets/4k.png)
- [assets/Benchmark_radar.png](assets/Benchmark_radar.png)
- [docs/install.md](docs/install.md)
- [docs/install_CN.md](docs/install_CN.md)
- [evaluation/README.md](evaluation/README.md)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [projects/ShareGPT4Video/README.md](projects/ShareGPT4Video/README.md)

</details>



This page documents the comprehensive evaluation methodology for InternLM-XComposer-2.5, covering the benchmarks used to assess the model's multimodal capabilities, performance results, and procedures for running evaluations. For information about specific model capabilities, see [Model Architecture](#2).

## Evaluation Overview

InternLM-XComposer-2.5 is evaluated on 28 diverse multimodal benchmarks spanning image understanding, video comprehension, document analysis, and structured data interpretation. The evaluation framework is designed to thoroughly assess the model's performance across various types of visual and multimodal content.

```mermaid
flowchart TD
    A["InternLM-XComposer-2.5 Evaluation Framework"] --> B["Image Understanding"]
    A --> C["Video Understanding"]
    A --> D["Document/Structural Understanding"]
    A --> E["General Visual QA"]
    
    B --> B1["General Perception"]
    B --> B2["Multi-Image Dialog"]
    B --> B3["Visual Reasoning"]
    
    B1 --> B1a["MMBench/MMBench-CN"]
    B1 --> B1b["SEED-Bench"]
    B1 --> B1c["MME"]
    
    B2 --> B2a["MMDU"]
    B2 --> B2b["MMStar"]
    
    B3 --> B3a["MM-Vet"]
    B3 --> B3b["MathVista/MMMU"]
    B3 --> B3c["HallusionBench"]
    
    C --> C1["Action Recognition (MVBench)"]
    C --> C2["Temporal Reasoning (TempCompass)"]
    C --> C3["Video QA (MLVU/Video-MME)"]
    
    D --> D1["Document QA (DocVQA/InfoVQA)"]
    D --> D2["Chart Understanding (ChartQA)"]
    D --> D3["Table Understanding (WTQ/TabFact)"]
    D --> D4["OCR Tasks (TextVQA/OCRBench)"]
    
    E --> E1["VLMEvalKit Integration"]
    E --> E2["Custom Evaluation Scripts"]
```

Sources: [README.md:141-145]()

## Benchmark Categories

### Image Understanding Benchmarks

These benchmarks evaluate the model's ability to comprehend static images, including multi-image dialog and reasoning capabilities:

| Benchmark | Description | Type |
|-----------|-------------|------|
| MMDU | Multi-turn Multi-Image Dialog Understanding | Multi-image Dialog |
| MMStar | Multi-modal benchmark for conversational AI | Multi-image Dialog |
| MMBench/MMBench-CN | Foundational vision-language benchmark | General Perception |
| SEED-Bench | Structured evaluation for visual understanding | General Perception |
| MME | Multimodal evaluation suite | General Perception |
| MM-Vet | Visual expert thinking | Reasoning |
| MathVista | Mathematical reasoning with visual inputs | Reasoning |
| MMMU | Massive Multi-discipline Multimodal Understanding | Reasoning |
| AI2D | Diagram understanding | Reasoning |
| HallusionBench | Evaluates visual hallucination | Reasoning |
| RealWorldQA | Real-world question-answering | General |
| Design2Code | Converting visual designs to code | Application |

Sources: [README.md:143]()

### Video Understanding Benchmarks

These benchmarks assess the model's ability to comprehend dynamic video content, including temporal relationships and action recognition:

```mermaid
graph TD
    A["Video Understanding Benchmarks"] --> B["MVBench"]
    A --> C["MLVU"]
    A --> D["Video-MME"]
    A --> E["MMBench-Video"]
    A --> F["TempCompass"]
    
    B["MVBench"] --> B1["Action Recognition"]
    B --> B2["Video-based QA"]
    
    C["MLVU"] --> C1["Multi-domain Video Understanding"]
    
    D["Video-MME"] --> D1["Video Extension of MME Benchmark"]
    
    E["MMBench-Video"] --> E1["Video Extension of MMBench"]
    
    F["TempCompass"] --> F1["Temporal Reasoning"]
```

Sources: [README.md:144](), [projects/ShareGPT4Video/README.md:16-17]()

### Document and Structural Understanding Benchmarks

These benchmarks evaluate the model's ability to extract and reason about information from structured documents, charts, and tables:

| Benchmark | Description | Key Capability Tested |
|-----------|-------------|----------------------|
| DocVQA | Document Visual Question Answering | Document text understanding |
| Infographics VQA | Question answering on infographics | Visual+textual information extraction |
| TextVQA | Question answering requiring text recognition | OCR integration |
| ChartQA | Question answering on charts | Chart interpretation |
| OCRBench | Optical Character Recognition evaluation | Text recognition in images |
| DeepForm | Understanding structured documents | Form comprehension |
| WTQ | WikiTableQuestions | Table reasoning |
| VisualMRC | Visual Machine Reading Comprehension | Document comprehension |
| TabFact | Table fact verification | Tabular fact checking |

Sources: [README.md:143]()

## Performance Results

InternLM-XComposer-2.5 demonstrates strong performance across various benchmarks, often outperforming previous state-of-the-art open-source models and competing with closed-source alternatives like GPT-4V and Gemini Pro.

### Performance on Video and Structural Understanding Tasks

| Model | MVBench | MLVU | MME-Video | MMBench-Video | TempCompass | DocVQA | ChartVQA | InfoVQA | TextVQA | OCRBench | DeepForm | WTQ | VisualMRC | TabFact |
|-------|---------|------|-----------|---------------|-------------|--------|----------|---------|----------|----------|----------|-----|-----------|---------|
| Previous SOTA | 60.4 | 50.4 | 59.0 | 42.0 | 52.9 | 90.9 | 83.8 | 72.5 | 80.6 | 77.6 | 68.8 | 40.6 | 246.4 | 80.2 |
| GPT-4V | 43.5 | 49.2 | 59.9 | 56.0 | --- | 88.4 | 78.5 | 75.1 | 78.0 | 51.6 | --- | --- | --- | --- |
| Gemini-Pro | --- | --- | 75.0 | 49.3 | 67.1 | 88.1 | 74.1 | 75.2 | 74.6 | 68.0 | --- | --- | --- | --- |
| InternLM-XComposer-2.5 | 69.1 | 58.8 | 55.8 | 46.9 | 67.1 | 90.9 | 82.2 | 69.9 | 78.2 | 69.0 | 71.2 | 53.6 | 307.5 | 85.2 |

Key performance highlights include:
- Superior video understanding on MVBench (69.1 vs 60.4 previous SOTA)
- State-of-the-art document understanding on DocVQA (90.9) and TabFact (85.2)
- Significant improvement on table-based tasks like WTQ (53.6 vs 40.6 previous SOTA)
- Exceptional performance on VisualMRC (307.5 vs 246.4 previous SOTA)

For a complete visual comparison of performance across all benchmarks, refer to the benchmark radar chart in the repository assets.

Sources: [README.md:148-157](), [assets/Benchmark_radar.png]()

## Evaluation Tools and Methods

### VLMEvalKit Integration

The evaluation of InternLM-XComposer-2.5 on general visual QA tasks utilizes [VLMEvalKit](https://github.com/open-compass/VLMEvalKit), a standardized framework that ensures consistent evaluation across different benchmarks.

```mermaid
sequenceDiagram
    participant User as "Evaluator"
    participant VLMEvalKit as "VLMEvalKit"
    participant Model as "InternLM-XComposer-2.5"
    participant Dataset as "Benchmark Dataset"
    participant Results as "Evaluation Results"
    
    User ->> VLMEvalKit: Configure evaluation parameters
    VLMEvalKit ->> Dataset: Load benchmark samples
    Dataset -->> VLMEvalKit: Provide test images & questions
    
    loop For each sample
        VLMEvalKit ->> Model: Send image & question
        Model -->> VLMEvalKit: Return prediction
        VLMEvalKit ->> VLMEvalKit: Compare with ground truth
    end
    
    VLMEvalKit ->> Results: Compile metrics
    Results -->> User: Present performance statistics
```

Sources: [evaluation/README.md:9-11]()

### Specialized Evaluation Pipelines

For specific benchmark categories, InternLM-XComposer-2.5 employs specialized evaluation pipelines:

1. **Video Evaluation**: A dedicated pipeline for evaluating video understanding capabilities across benchmarks like MVBench, MLVU, and TempCompass (coming soon)

2. **High-Resolution Evaluation**: Specialized evaluation methods for testing the model's ability to process high-resolution images, particularly for document and chart understanding benchmarks (coming soon)

3. **Multi-Image Dialog Evaluation**: Custom evaluation procedures for assessing performance on multi-turn, multi-image dialog benchmarks like MMDU

Sources: [evaluation/README.md:3-7]()

## Running Evaluations

To evaluate InternLM-XComposer-2.5 on the supported benchmarks, follow these general steps:

### Using VLMEvalKit for General Visual QA

For general visual QA benchmarks (MMBench, SEED-Bench, etc.), follow these steps:

1. Set up VLMEvalKit according to its documentation
2. Configure the model connection settings for InternLM-XComposer-2.5
3. Select the target benchmark and run the evaluation

Example configuration (conceptual):
```python
# VLMEvalKit configuration for InternLM-XComposer-2.5 (example)
config = {
    "model_name": "internlm-xcomposer2d5-7b",
    "benchmark": "MMBench",
    "batch_size": 1,
    "output_dir": "./eval_results"
}
```

### Running Specific Benchmark Evaluations

For specific benchmark evaluations, consult the evaluation directory:

```
evaluation/
  ├── README.md
  └── (Additional scripts and configurations)
```

Detailed instructions for running benchmark-specific evaluations are expected in future updates to the evaluation documentation.

Sources: [evaluation/README.md:9-11]()

## Evaluation Infrastructure Requirements

The evaluation of InternLM-XComposer-2.5 has different hardware requirements depending on the benchmark:

- **Basic Visual QA**: Requires at least one GPU with 24GB VRAM
- **Video Evaluation**: May require multiple GPUs or higher VRAM for processing video frames
- **High-Resolution Document Evaluation**: Benefits from GPUs with larger VRAM (32GB+) for processing high-resolution images

For running with limited GPU resources, consider using the 4-bit quantized model version which reduces memory requirements while maintaining reasonable performance.

```mermaid
graph TD
    A["Evaluation Hardware Setup"] --> B["Single GPU (24GB+)"]
    A --> C["Multi-GPU Configuration"]
    A --> D["4-bit Quantization"]
    
    B --> B1["For basic image benchmarks"]
    C --> C1["For video & high-resolution evaluations"]
    D --> D1["For resource-constrained setups"]
    
    B1 --> B1a["MMBench, MME, etc."]
    C1 --> C1a["MVBench, DocVQA, ChartQA"]
    D1 --> D1a["23.21GB vs 31.81GB memory usage"]
```

Sources: [README.md:175-176](), [docs/install.md:25-30]()

---

