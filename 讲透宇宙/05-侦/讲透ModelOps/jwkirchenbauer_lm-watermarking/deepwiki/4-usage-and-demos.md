<!-- source: DeepWiki mcp.deepwiki.com · repo jwkirchenbauer/lm-watermarking · page 4 Usage and Demos · fetched 2026-11-28 -->

# Usage and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)
- [demo_watermark.py](demo_watermark.py)

</details>



This page provides instructions for using the LM Watermarking system in different contexts, including running the demo interface and integrating the watermarking functionality into your own projects. For more detailed information about the core watermarking components, see [Core Components](#2) and for technical details about the watermarking algorithm, see [Technical Concepts](#3).

## Command-Line Usage

The system includes both a demonstration script and a configurable command-line interface. The main script for interacting with the watermarking system is `demo_watermark.py`, which can be run directly with Python.

### Basic Example

```bash
python demo_watermark.py --model_name_or_path facebook/opt-6.7b
```

This will load the specified model, generate both watermarked and unwatermarked text from a default prompt, and display the detection results for both outputs.

### Key Command-Line Arguments

The script supports numerous configuration options, including:

| Argument | Description | Default |
|----------|-------------|---------|
| `--model_name_or_path` | Model identifier from HuggingFace | facebook/opt-6.7b |
| `--use_sampling` | Whether to use multinomial sampling | True |
| `--sampling_temp` | Temperature for sampling | 0.7 |
| `--max_new_tokens` | Maximum number of new tokens to generate | 200 |
| `--gamma` | Fraction of vocabulary for greenlist | 0.25 |
| `--delta` | Bias amount for greenlist tokens | 2.0 |
| `--seeding_scheme` | Seeding scheme for watermarking | simple_1 |
| `--detection_z_threshold` | Z-score threshold for detection | 4.0 |
| `--normalizers` | Text normalizers to apply during detection | "" |
| `--ignore_repeated_bigrams` | Whether to ignore repeated bigrams | False |

For a full list of available options, you can run:

```bash
python demo_watermark.py --help
```

Sources: [demo_watermark.py:45-170]()

## Gradio Demo Interface

The repository includes a user-friendly web interface built with Gradio, making it easy to experiment with the watermarking system without using the command line.

### Launching the Demo

The demo can be launched using either of these commands:

```bash
python app.py
# or for hot reloading during development
gradio app.py
```

By default, the demo uses the OPT-6.7B model, but this can be configured in `app.py` by modifying the `arg_dict`.

Sources: [app.py:17-52](), [README.md:39-48]()

### Demo Interface Structure

The Gradio interface is organized into tabs and panels that provide access to the system's functionality:

```mermaid
flowchart TD
    subgraph "Gradio Demo Interface"
        A["Main Interface"]
        B["Generate and Detect Tab"]
        C["Detector Only Tab"]
        D["Advanced Settings Accordion"]
        
        A --> B
        A --> C
        A --> D
        
        subgraph "Generate and Detect Tab"
            B1["Prompt Input"]
            B2["Generate Button"]
            B3["Output Without Watermark"]
            B4["Detection Result Without Watermark"]
            B5["Output With Watermark"]
            B6["Detection Result With Watermark"]
            
            B1 --> B2
            B2 --> B3
            B2 --> B5
            B3 --> B4
            B5 --> B6
        end
        
        subgraph "Detector Only Tab"
            C1["Text Input for Analysis"]
            C2["Detect Button"]
            C3["Detection Result"]
            
            C1 --> C2
            C2 --> C3
        end
        
        subgraph "Advanced Settings"
            D1["Generation Parameters"]
            D2["Watermark Parameters"]
            D3["Detection Parameters"]
            
            D1 --> D1a["Decoding Method"]
            D1 --> D1b["Sampling Temperature"]
            D1 --> D1c["Generation Seed"]
            D1 --> D1d["Number of Beams"]
            D1 --> D1e["Max Generated Tokens"]
            
            D2 --> D2a["gamma"]
            D2 --> D2b["delta"]
            
            D3 --> D3a["z-score threshold"]
            D3 --> D3b["Ignore Bigram Repeats"]
            D3 --> D3c["Normalizations"]
        end
    end
```

Sources: [demo_watermark.py:326-615]()

### Using the Generate and Detect Tab

This tab allows you to enter a prompt, generate text with and without a watermark, and see the detection results for both outputs:

1. Enter your prompt in the text area
2. Click the "Generate" button
3. View the unwatermarked output in the left column and its detection results in the right column
4. View the watermarked output in the left column and its detection results in the right column

The detection results include metrics such as:
- Z-score threshold
- Tokens Counted (T)
- Number of Tokens in Greenlist
- Fraction of T in Greenlist
- Z-score
- P-value
- Prediction (Watermarked or Human/Unwatermarked)
- Confidence

Sources: [demo_watermark.py:388-414]()

### Using the Detector Only Tab

This tab allows you to analyze any text to check for the presence of a watermark:

1. Enter or paste the text you want to analyze in the text area
2. Click the "Detect" button
3. View the detection results in the right column

This is useful for testing text from external sources or experimenting with modified versions of watermarked text.

Sources: [demo_watermark.py:415-424]()

### Configuring Advanced Settings

The "Advanced Settings" accordion allows you to customize various parameters that control the behavior of the watermarking system:

1. **Generation Parameters**:
   - Decoding Method (multinomial sampling or greedy)
   - Sampling Temperature (when using multinomial sampling)
   - Generation Seed (for reproducibility)
   - Number of Beams (for beam search with greedy decoding)
   - Max Generated Tokens

2. **Watermark Parameters**:
   - gamma (fraction of vocabulary for greenlist)
   - delta (bias amount for greenlist tokens)

3. **Detection Parameters**:
   - z-score threshold (sensitivity of detection)
   - Ignore Bigram Repeats (detection algorithm variant)
   - Normalizations (text preprocessing options)

Changes to these parameters take effect immediately and will be applied to subsequent generations and detections.

Sources: [demo_watermark.py:426-466]()

## Integration with HuggingFace Models

The watermarking system is designed to be easily integrated into projects that use HuggingFace's Transformers library.

### Watermarking Generation Process

```mermaid
sequenceDiagram
    participant User
    participant Model as "HuggingFace Model"
    participant WLP as "WatermarkLogitsProcessor"
    participant Tokenizer
    
    User->>Model: Input Prompt
    Model->>Tokenizer: Tokenize Prompt
    
    Note over Model,WLP: Generation Loop
    
    loop For each token position
        Model->>Model: Compute logits
        Model->>WLP: Pass logits & previous tokens
        WLP->>WLP: Generate hash from context
        WLP->>WLP: Partition vocab into green/red lists
        WLP->>WLP: Add delta bias to green tokens
        WLP->>Model: Return modified logits
        Model->>Model: Sample next token
    end
    
    Model->>Tokenizer: Decode tokens
    Model->>User: Return watermarked text
```

### Basic Integration Example

To integrate the watermarking system into your own code, you need to import the `WatermarkLogitsProcessor` class from `extended_watermark_processor.py` and add it to the `LogitsProcessorList` when calling the model's `generate` method.

Here's a basic example:

```python
from extended_watermark_processor import WatermarkLogitsProcessor
from transformers import LogitsProcessorList

# Initialize the watermark processor
watermark_processor = WatermarkLogitsProcessor(
    vocab=list(tokenizer.get_vocab().values()),
    gamma=0.25,
    delta=2.0,
    seeding_scheme="selfhash"  # equivalent to ff-anchored_minhash_prf-4-True-15485863
)

# Tokenize the input
tokenized_input = tokenizer(input_text, return_tensors='pt').to(model.device)

# Generate text with the watermark
output_tokens = model.generate(
    **tokenized_input,
    logits_processor=LogitsProcessorList([watermark_processor])
)

# For decoder-only models, extract only the newly generated tokens
if is_decoder_only_model:
    output_tokens = output_tokens[:,tokenized_input["input_ids"].shape[-1]:]

# Decode the tokens to get the watermarked text
output_text = tokenizer.batch_decode(output_tokens, skip_special_tokens=True)[0]
```

For detecting watermarks in text, you can use the `WatermarkDetector` class:

```python
from extended_watermark_processor import WatermarkDetector

# Initialize the watermark detector
watermark_detector = WatermarkDetector(
    vocab=list(tokenizer.get_vocab().values()),
    gamma=0.25,  # should match the generation setting
    seeding_scheme="selfhash",  # should match the generation setting
    device=model.device,
    tokenizer=tokenizer,
    z_threshold=4.0,
    normalizers=[],
    ignore_repeated_ngrams=True
)

# Detect watermark in text
score_dict = watermark_detector.detect(output_text)
```

Sources: [README.md:71-119]()

### Parameter Recommendations

When integrating the watermarking system, consider these recommended parameter values:

| Parameter | Recommended Value | Notes |
|-----------|------------------|-------|
| gamma | 0.25 | Fraction of vocabulary for greenlist |
| delta | 2.0 | Bias value (reduce if text quality is affected) |
| seeding_scheme | "selfhash" | Equivalent to ff-anchored_minhash_prf-4-True-15485863 |
| context width (h) | 4 | Moderate value for balance of robustness and quality |
| ignore_repeated_ngrams | True | For more accurate detection statistics |

For private watermarks, a longer context width (h) makes the watermark harder to discover but less robust against paraphrasing. For more robustness against edits, reduce the context width.

Sources: [README.md:51-70]()

## Complete Watermarking Flow

The following diagram illustrates the complete flow of generating and detecting watermarked text:

```mermaid
flowchart TB
    subgraph "Generation Process"
        A["Input Prompt"] --> B["Tokenize Input"]
        B --> C["Initialize WatermarkLogitsProcessor"]
        C --> D["Generate with Model"]
        D --> E["Extract Generated Tokens"]
        E --> F["Decode to Text"]
    end
    
    subgraph "Detection Process"
        G["Input Text"] --> H["Initialize WatermarkDetector"]
        H --> I["Normalize Text"]
        I --> J["Tokenize Text"]
        J --> K["Process Token Sequence"]
        K --> L["Calculate Z-score"]
        L --> M{"Z-score > Threshold?"}
        M -->|Yes| N["Watermark Detected"]
        M -->|No| O["No Watermark Detected"]
    end
    
    F -.-> G
```

This diagram shows how text is processed through the generation and detection stages of the watermarking system. The generation process embeds the watermark during text generation by biasing the selection of tokens, while the detection process analyzes the statistical patterns in the text to determine if a watermark is present.

Sources: [demo_watermark.py:203-270](), [demo_watermark.py:304-324]()

---

