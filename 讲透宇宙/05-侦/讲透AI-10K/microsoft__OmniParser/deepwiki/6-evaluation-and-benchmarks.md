<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/OmniParser · page 6 Evaluation and Benchmarks · fetched 2026-11-19 -->

# Evaluation and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Evaluation.md](docs/Evaluation.md)

</details>



This document covers the evaluation infrastructure, benchmark datasets, and performance metrics for OmniParser. It explains how OmniParser is evaluated on GUI grounding tasks, particularly the ScreenSpot Pro benchmark, and documents the evaluation scripts, prompt engineering strategies, and result formats used to measure performance.

For information about using OmniParser in production, see [Usage Guides](#5). For details about the core vision models being evaluated, see [Icon Detection and Captioning Models](#2.2).

---

## Purpose and Scope

OmniParser's effectiveness at parsing GUI elements is measured through standardized benchmarks that test its ability to ground natural language instructions to specific UI elements in screenshots. The primary evaluation framework uses the **ScreenSpot Pro** benchmark, which tests whether the system can accurately identify the bounding box or click point corresponding to a given instruction.

The evaluation process involves:
1. Parsing screenshots with OmniParser to extract labeled UI elements
2. Using a Vision-Language Model (VLM) to match instructions to element IDs
3. Comparing predicted locations against ground truth annotations
4. Computing accuracy metrics across different UI types and platforms

This page provides a high-level overview of the evaluation setup. For detailed information on the evaluation script, prompts, and scoring, see [ScreenSpot Pro Evaluation Script](#6.1). For an explanation of the benchmark results and log format, see [Benchmark Results and Logs](#6.2).

---

## ScreenSpot Pro Benchmark

**ScreenSpot Pro** is a GUI grounding benchmark that evaluates whether a system can locate the correct UI element given a natural language instruction. The benchmark contains screenshots from various platforms (macOS, Windows, mobile, web) and applications (creative tools, productivity apps, system interfaces).

The evaluation code for OmniParser is adapted from the official ScreenSpot Pro repository [docs/Evaluation.md:2]().

### Benchmark Structure

Each test case in ScreenSpot Pro consists of:

| Field | Description |
|-------|-------------|
| `img_path` | Path to the screenshot image |
| `platform` | Operating system (macos, windows, android, etc.) |
| `application` | Specific application name (davinci, chrome, etc.) |
| `instruction` | Natural language task description |
| `gt_type` | Ground truth type (positive/negative) |
| `ui_type` | Element type (icon, text, button, etc.) |
| `bbox` | Ground truth bounding box [x0, y0, x1, y1] |

### Performance Results

OmniParser V2 achieves **39.5% accuracy** on ScreenSpot Pro, representing state-of-the-art performance on this benchmark as of January 2025. This is documented in [README.md:20]().

For a detailed explanation of the benchmark results and the format of the log files, see [Benchmark Results and Logs](#6.2).

**Sources:** [README.md:20](), [docs/Evaluation.md:1-4]()

---

## Evaluation Architecture

The evaluation system follows a three-stage pipeline that combines OmniParser's vision capabilities with VLM reasoning:

```mermaid
graph TD
    subgraph "Input"
        Screenshot["Screenshot Image"]
        Instruction["Natural Language Instruction"]
    end
    
    subgraph "Stage 1: OmniParser Parsing"
        IconDetect["icon_detect Model<br/>YOLO-based Detection"]
        OCR["OCR System<br/>EasyOCR/PaddleOCR"]
        IconCaption["icon_caption_florence<br/>Florence2 Captioning"]
        
        Screenshot --> IconDetect
        Screenshot --> OCR
        IconDetect --> Merge["Merge & Filter Boxes"]
        OCR --> Merge
        Merge --> IconCaption
    end
    
    subgraph "Stage 2: VLM Grounding"
        LabeledImg["Set-of-Mark Image<br/>Numbered Bboxes"]
        ElementDesc["Element Descriptions<br/>JSON with IDs"]
        PromptTemplate["Prompt Template<br/>PROMPT_TEMPLATE_SEECLICK_PARSED_CONTENT_v1"]
        
        IconCaption --> LabeledImg
        IconCaption --> ElementDesc
        
        LabeledImg --> PromptTemplate
        ElementDesc --> PromptTemplate
        Instruction --> PromptTemplate
        
        PromptTemplate --> GPT4["GPT-4o API<br/>Model: gpt-4o-2024-05-13"]
    end
    
    subgraph "Stage 3: Result Processing"
        Response["LLM Response<br/>JSON with Click BBox ID"]
        ExtractID["Extract BBox ID<br/>Parse JSON/Regex"]
        Coords["Label Coordinates<br/>Map ID to Bbox"]
        
        GPT4 --> Response
        Response --> ExtractID
        ExtractID --> Coords
    end
    
    subgraph "Output"
        Prediction["Predicted Click Point<br/>[x, y]"]
        ResultDict["Result Dictionary<br/>bbox, point, raw_response"]
    end
    
    Coords --> Prediction
    Prediction --> ResultDict
    
    style IconDetect fill:#f9f9f9
    style IconCaption fill:#f9f9f9
    style GPT4 fill:#f9f9f9
```

**Evaluation Pipeline Architecture** - The three-stage process for evaluating OmniParser on ScreenSpot Pro: (1) OmniParser parses the screenshot into labeled elements, (2) a VLM grounds the instruction to an element ID, (3) the ID is mapped back to coordinates.

For a detailed breakdown of the evaluation script, including the specific prompts and how OmniParser output is scored, see [ScreenSpot Pro Evaluation Script](#6.1).

**Sources:** [eval/ss_pro_gpt4o_omniv2.py:1-411]()

---

## Evaluation Scripts

The core evaluation logic is implemented in `eval/ss_pro_gpt4o_omniv2.py` [eval/ss_pro_gpt4o_omniv2.py:1-411](). This script is designed to be a drop-in replacement for the original ScreenSpot Pro evaluation file [docs/Evaluation.md:3]().

### GPT4XModel Class

The main evaluation logic is implemented in the `GPT4XModel` class, which wraps OpenAI's GPT-4o API for grounding tasks.

```mermaid
classDiagram
    class GPT4XModel {
        +client: OpenAI
        +model_name: str
        +override_generation_config: dict
        +load_model()
        +ground_only_positive(instruction, image)
        +ground_allow_negative(instruction, image)
        +ground_with_uncertainty(instruction, image)
    }
    
    class OmniParserPipeline {
        +som_model: YOLO
        +caption_model_processor
        +omniparser_parse(image, image_path)
    }
    
    class PromptFormatter {
        +reformat_messages(parsed_content_list)
        +PROMPT_TEMPLATE_SEECLICK_PARSED_CONTENT
        +PROMPT_TEMPLATE_SEECLICK_PARSED_CONTENT_v1
        +FEWSHOT_EXAMPLE
    }
    
    class ResultParser {
        +extract_dict_from_text(text)
        +extract_first_bounding_box(text)
        +extract_first_point(text)
    }
    
    GPT4XModel --> OmniParserPipeline : uses
    GPT4XModel --> PromptFormatter : uses
    GPT4XModel --> ResultParser : uses
```

**Evaluation Class Structure** - The `GPT4XModel` class orchestrates OmniParser parsing, prompt formatting, and result extraction.

The `ground_only_positive` method at [eval/ss_pro_gpt4o_omniv2.py:126-218]() implements the main evaluation logic:

1.  **Parse Screenshot**: Calls `omniparser_parse` to extract labeled UI elements
2.  **Format Prompt**: Converts parsed elements into HTML-like descriptions
3.  **Query VLM**: Sends both original screenshot and labeled image to GPT-4o
4.  **Extract Result**: Parses the response to get bounding box ID and coordinates

For a detailed walkthrough of the `GPT4XModel` class, its methods, and the specific prompts used, see [ScreenSpot Pro Evaluation Script](#6.1).

**Sources:** [eval/ss_pro_gpt4o_omniv2.py:84-218]()

---

## Result Format

The evaluation produces a JSON log file containing the inference results. This file, `eval/logs_sspro_omniv2.json`, stores the output for each test case [docs/Evaluation.md:4]().

### Inference Results

The structure of the JSON log file is as follows [eval/logs_sspro_omniv2.json:1-16]():

```json
{
  "img_path": "./ScreenSpot-Pro/images/davinci_mac/screenshot_2024-12-01_19-58-24.png",
  "group": "Creative",
  "platform": "macos",
  "application": "davinci",
  "lang": "en",
  "instruction_style": "instruction",
  "prompt_to_evaluate": "linked selection",
  "gt_type": "positive",
  "ui_type": "icon",
  "task_filename": "davinci_macos",
  "pred": [1396, 1215],
  "raw_response": {
    "Analysis": "The screenshot shows a video editing software...",
    "Click BBox ID": "16"
  },
  "bbox": [2042, 1153, 2067, 1182],
  "correctness": "wrong",
  "idx": 0
}
```

### Key Result Fields

| Field | Type | Description |
|-------|------|-------------|
| `pred` | [int, int] | Predicted click point [x, y] |
| `raw_response` | dict | Full VLM response with analysis and bbox ID |
| `bbox` | [int, int, int, int] | Ground truth bounding box [x0, y0, x1, y1] |
| `correctness` | str | Evaluation result: "correct" or "wrong" |
| `idx` | int | Test case index |

The `correctness` field is computed by the ScreenSpot Pro evaluation harness, which checks if the predicted point falls within the ground truth bounding box.

For a detailed explanation of the `eval/logs_sspro_omniv2.json` format and the metrics reported across benchmarks, see [Benchmark Results and Logs](#6.2).

**Sources:** [eval/logs_sspro_omniv2.json:1-16]()

---

## Running Evaluations

To run the evaluation on ScreenSpot Pro:

1.  **Setup Models**: Ensure OmniParser V2 weights are downloaded as described in [Model Weight Management](#4.4)
2.  **Configure Paths**: Set `SOM_MODEL_PATH` and `CAPTION_MODEL_PATH` in the evaluation script [eval/ss_pro_gpt4o_omniv2.py:26-28]()
3.  **Set API Key**: Export `OPENAI_API_KEY` environment variable
4.  **Run Evaluation**: Drop the `ss_pro_gpt4o_omniv2.py` script into the ScreenSpot Pro repository structure [docs/Evaluation.md:3]()
5.  **Analyze Results**: Parse the output JSON log file to compute accuracy metrics

**Sources:** [docs/Evaluation.md:1-4](), [eval/ss_pro_gpt4o_omniv2.py:1-5](), [eval/ss_pro_gpt4o_omniv2.py:26-28]()

---

