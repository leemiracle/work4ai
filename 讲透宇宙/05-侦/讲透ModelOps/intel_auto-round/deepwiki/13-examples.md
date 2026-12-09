<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 13 Examples · fetched 2026-11-28 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/alg_202508.md](docs/alg_202508.md)
- [docs/mxnv_acc.md](docs/mxnv_acc.md)
- [examples/Cloudflare-clef/clef-flash_W4A16.ipynb](examples/Cloudflare-clef/clef-flash_W4A16.ipynb)
- [examples/Cloudflare-clef/clef_W4A16.ipynb](examples/Cloudflare-clef/clef_W4A16.ipynb)
- [examples/DotsOCR/DotsmOCR_W4A16.ipynb](examples/DotsOCR/DotsmOCR_W4A16.ipynb)
- [examples/LightOnOCR/LightOnOCR-3-0.8B_W4A16.ipynb](examples/LightOnOCR/LightOnOCR-3-0.8B_W4A16.ipynb)
- [examples/LightOnOCR/LightOnOCR-3-4B_W4A16.ipynb](examples/LightOnOCR/LightOnOCR-3-4B_W4A16.ipynb)
- [examples/LiquidAI/LiquidAId3B_W4A16.ipynb](examples/LiquidAI/LiquidAId3B_W4A16.ipynb)
- [examples/Muse-Glimmer/Muse-Glimmer_W2A16.ipynb](examples/Muse-Glimmer/Muse-Glimmer_W2A16.ipynb)
- [examples/Muse-Glimmer/Muse-Glimmer_W4A16.ipynb](examples/Muse-Glimmer/Muse-Glimmer_W4A16.ipynb)
- [examples/NuExtract3/NuExtract3_W4A16.ipynb](examples/NuExtract3/NuExtract3_W4A16.ipynb)
- [examples/Qwen3.5/Qwen3.5-0.8B_NVFP4.ipynb](examples/Qwen3.5/Qwen3.5-0.8B_NVFP4.ipynb)
- [examples/Qwen3.5/Qwen3.5-2B_NVFP4.ipynb](examples/Qwen3.5/Qwen3.5-2B_NVFP4.ipynb)
- [examples/Qwen3.5/Qwen3.5-4B_NVFP4.ipynb](examples/Qwen3.5/Qwen3.5-4B_NVFP4.ipynb)
- [examples/Qwen3.5/Qwen3.5-9B_NVFP4.ipynb](examples/Qwen3.5/Qwen3.5-9B_NVFP4.ipynb)
- [examples/Qwen3.5/Qwen3_5_0.8B_W4A16.ipynb](examples/Qwen3.5/Qwen3_5_0.8B_W4A16.ipynb)
- [examples/Qwen3.5/Qwen3_5_4B_W2A16.ipynb](examples/Qwen3.5/Qwen3_5_4B_W2A16.ipynb)
- [examples/Qwen3.5/Qwen3_5_4B_W4A16.ipynb](examples/Qwen3.5/Qwen3_5_4B_W4A16.ipynb)
- [examples/Qwen3.5/Qwen3_5_9B_W4A16.ipynb](examples/Qwen3.5/Qwen3_5_9B_W4A16.ipynb)
- [examples/Qwen3.8/Qwen3_8_27B_W4A16.ipynb](examples/Qwen3.8/Qwen3_8_27B_W4A16.ipynb)
- [examples/vLLM-sr/d3-mini_W4A16.ipynb](examples/vLLM-sr/d3-mini_W4A16.ipynb)

</details>



This page provides practical, end-to-end examples and recipes illustrating how to quantize various model types with AutoRound. The examples cover text models, multimodal models, multiple quantization schemes (e.g., Qwen3.5 NVFP4/W4A16), different export formats, and deployment on diverse hardware backends. These notebooks demonstrate best practices and key configurations, supporting beginners and advanced users alike.

For detailed API descriptions, refer to [Python API Reference](#6). For an overview of quantization schemes, consult [Quantization Schemes](#4.1).

---

## 13.1 Practical Notebook Examples Overview

The `examples/` directory contains notebooks focusing on different scenarios and model families:

| Example Name                  | Model / Focus                 | Quantization Scheme   | Key Features and Usage                          |
|------------------------------|------------------------------|----------------------|------------------------------------------------|
| Qwen3.5 NVFP4/W4A16           | Qwen3.5 2B, 4B, 9B etc.      | NVFP4 / W4A16         | NVIDIA FP4, weight/activation quantization, recommended configs, exporting in `llm_compressor` format, HuggingFace Hub integration |
| LightOnOCR                   | LightOn OCR 3B-4B and 0.8B    | W4A16                 | Multimodal image-text-to-text model quantization, handling processor, large seq length calibration, multi-format export |
| DotsOCR                      | Dots.mOCR model               | W4A16                 | Causal LM with OCR focus, tokenizer and remote code handling, compatible with HuggingFace Hub |
| Muse-Glimmer                 | Muse-Glimmer family           | W2A16/W4A16           | Includes recipes for 2-bit weights as well, uses sign-round config tuning |
| vLLM-sr                      | Small vLLM model (d3-mini)    | W4A16                 | Small scale example highlighting vLLM compatibility and SignRound tuning |

Each notebook follows a common workflow pattern:

1. Environment setup and dependency installation.
2. Model download and loading (using HuggingFace APIs).
3. Tokenizer and processor initialization.
4. Algorithm configuration and AutoRound pipeline instantiation.
5. Calibration quantization.
6. Multi-format export and optionally pushing to HuggingFace Hub.

Sources: Multiple notebooks in `examples/` directory, eg. [examples/Qwen3.5/Qwen3.5-9B_NVFP4.ipynb:1-191](), [examples/LightOnOCR/LightOnOCR-3-4B_W4A16.ipynb:1-201]().

---

## 13.2 Example: Qwen3.5 NVFP4 Quantization (Multi-Model: 2B, 4B, 9B)

### Summary

This collection demonstrates quantizing Qwen3.5 models using the NVIDIA FP4 (NVFP4) scheme, which supports reduced memory usage and accelerated inference on compatible NVIDIA hardware. The notebooks cover different model sizes including Qwen3.5 2B, 4B, and 9B.

### Implementation Highlights

- Dependencies include `transformers`, `auto-round`, `compressed-tensors`, and GitHub repos for linear attention and convolution.
- Models are loaded with `AutoModelForImageTextToText` and the corresponding `AutoProcessor` and tokenizer.
- Quantization algorithm configuration is done via `SignRoundConfig` specifying:
  - Iterations (e.g., 1000)
  - Group size of 16 (required for NVFP4)
  - Symmetric quantization enabled
- AutoRound initialization specifies:
  - `scheme="NVFP4"`
  - Exclusion of layers like `linear_attn`, `mtp`, and `visual` from quantization
  - Layer-specific config overriding MTP layers to BF16 precision
  - Disabling `torch.compile` to avoid NVFP4 warnings
  - Calibration on 512 samples, batch sizes of 4, sequence length of 2048
- Quantize and export uses compressed-tensors format (`llm_compressor`) tailored for NVFP4 inference with vLLM or Neural Magic.
- Example includes HuggingFace Hub login and repo upload for model sharing.

### Dataflow Diagram

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    ModelName["Qwen3.5-9B/4B/2B"]
    UserConfig["User configs: group_size=16, iters=1000, sym=True"]
    Download["Download model & tokenizer"]
  end

  subgraph "Code Entity Space"
    LoadModel["transformers.AutoModelForImageTextToText.from_pretrained"]
    LoadProcessor["transformers.AutoProcessor.from_pretrained"]
    SignCfg["auto_round.ExtraConfig.SignRoundConfig"]
    AR["auto_round.main.AutoRound"]
    Quantize["AutoRound.quantize_and_save"]
    Export["Multi-format Export (llm_compressor)"]
  end

  ModelName --> Download
  Download --> LoadModel & LoadProcessor
  UserConfig --> SignCfg
  LoadModel & LoadProcessor --> AR
  SignCfg --> AR
  AR --> Quantize --> Export
```

Sources: [examples/Qwen3.5/Qwen3.5-9B_NVFP4.ipynb:50-191](), [examples/Qwen3.5/Qwen3.5-4B_NVFP4.ipynb:50-191](), [examples/Qwen3.5/Qwen3.5-2B_NVFP4.ipynb:50-191]()

---

## 13.3 Example: LightOnOCR 3-4B W4A16 Quantization

### Summary

This notebook demonstrates quantizing the LightOnOCR 3-4B (also 0.8B variant) multimodal image-to-text model using the W4A16 scheme (4-bit weights, 16-bit activations).

### Implementation Highlights

- Dependency management includes installing transformers, auto-round, and experimental repos for linear attention and convolution support.
- HuggingFace Hub login and local model download for the LightOnOCR model.
- Model loading as `AutoModelForImageTextToText`, with associated image-text processor.
- Tokenizer extraction from processor.
- SignRound optimization configured with:
  - 1200 iterations (longer for higher accuracy)
  - Group size=32 (must be ≥ 32 for vLLM compatibility)
  - Symmetric quantization enabled
- AutoRound instantiated with:
  - `scheme="W4A16"`
  - Calibration set to 512 samples, batch_size=4, sequence length 4096 (long context for OCR processing)
  - Torch compilation enabled for acceleration
  - Non-text modules left unquantized
- Post-quantization saves in three formats:
  - AutoRound native (`auto_round`)
  - AutoGPTQ (`auto_gptq`)
  - Compressed-tensors (`llm_compressor`)
- Upload helper handles pushing the quantized model and auxiliary remote code files (necessary for processor and inference) to HuggingFace Hub.

### Dataflow Diagram

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    ModelName["lightonai/LightOnOCR-3-4B"]
    Download["Download and Local Cache"]
    UserConfig["SignRoundConfig(iters=1200, group_size=32, sym=True)"]
  end

  subgraph "Code Entity Space"
    LoadModel["AutoModelForImageTextToText.from_pretrained"]
    LoadProc["AutoProcessor.from_pretrained"]
    AR["AutoRound(model, tokenizer, processor, scheme='W4A16', alg_configs)"]
    Quantize["AutoRound.quantize_and_save(formats='auto_round,auto_gptq,llm_compressor')"]
    PushHub["push_to_hub() helper"]
  end

  ModelName --> Download --> LoadModel & LoadProc
  UserConfig --> AR
  LoadModel & LoadProc --> AR
  AR --> Quantize --> PushHub
```

Sources: [examples/LightOnOCR/LightOnOCR-3-4B_W4A16.ipynb:60-201](), [examples/LightOnOCR/LightOnOCR-3-0.8B_W4A16.ipynb:60-192]()

---

## 13.4 Example: DotsOCR W4A16 Quantization

### Summary

This example concentrates on quantizing a specific OCR-focused causal LM, `dots-studio/dots.mocr`, with emphasis on tokenizer compatibility and remote code execution trust for model loading.

### Implementation Highlights

- Initial dependency installs and environment setup reducing tokenizer parallelism.
- Model load with `AutoModelForCausalLM.from_pretrained` enabling trusted remote code for custom model architectures.
- Processor and tokenizer loaded accordingly.
- The sign-round algorithm configured with:
  - 1000 iterations
  - Group size=32 for symmetric quantization compatible with vLLM GPTQ kernels.
- AutoRound configured for W4A16 scheme with calibration of 512 samples and batch size 4.
- Multi-format export includes `auto_round` and `auto_gptq` formats for broad compatibility.
- HuggingFace Hub integration for model sharing.
  
### Implementation Detail Table

| Step                     | Code Entity / Method                               | Role                                                |
|--------------------------|---------------------------------------------------|-----------------------------------------------------|
| Model Loading            | `transformers.AutoModelForCausalLM.from_pretrained` | Custom causal LM loading with remote code trusted   |
| Processor Loading        | `transformers.AutoProcessor.from_pretrained`      | Preprocessing and tokenization                       |
| Algorithm Config         | `auto_round.SignRoundConfig`                       | Gradient-based rounding optimization settings       |
| AutoRound Initialization | `auto_round.AutoRound`                             | Quantization pipeline instantiation                  |
| Quantization & Export    | `AutoRound.quantize_and_save`                      | Calibration + export to multiple formats             |

Sources: [examples/DotsOCR/DotsmOCR_W4A16.ipynb:40-192]()

---

## 13.5 Other Noteworthy Recipes

### Muse-Glimmer W2A16 / W4A16

- Demonstrates 2-bit weight quantization, which is more delicate and requires more iterations and careful tuning.
- Uses `SignRoundConfig` with adjusted iteration counts for balanced calibration time and accuracy.

### vLLM-sr Small Model Example

- Focuses on a smaller vLLM model (`d3-mini`), showcasing usage in resource-constrained environments.
- Uses W4A16 scheme, illustrating the standard flow of quantization for light models.

### Cloudflare Models: Clef & Clef-Flash

- Quantization recipes for Cloudflare Clef models demonstrate typical W4A16 precision workflows.
- Utilizes `AutoModelForImageTextToText` transformer interface.
- Includes layer ignoring strategies and layer config overrides to preserve specific non-text modules in BF16.

### LiquidAI d1-3B W4A16

- Quantization of LiquidAI's 3 billion parameter model using W4A16 settings.
- Export optimized for Transformers native loader.

Sources: Various notebooks in `examples/` folders, e.g. [examples/LiquidAI/LiquidAId3B_W4A16.ipynb:40-170](), [examples/Cloudflare-clef/clef_W4A16.ipynb:40-190](), [examples/Cloudflare-clef/clef-flash_W4A16.ipynb:40-191]()

---

## 13.6 Cross-Reference Diagram: Natural Language Use Cases to Code Entities

```mermaid
flowchart LR
    subgraph "Natural Language Model Examples"
      Qwen35["Qwen3.5 NVFP4 W4A16"]
      LightOn["LightOnOCR W4A16"]
      DotsOCR["DotsOCR W4A16"]
      MuseGlimmer["Muse-Glimmer W2A16/W4A16"]
      vLLMSR["vLLM-sr Small W4A16"]
    end

    subgraph "Primary Code Entities"
      AR_Class["auto_round.AutoRound"]
      SignCfg["auto_round.SignRoundConfig"]
      ModelLoad["transformers.AutoModel*"]
      ProcessorLoad["transformers.AutoProcessor"]
      QuantizeSave["AutoRound.quantize_and_save()"]
      PushHub["HuggingFace Hub push_to_hub()"]
    end

    Qwen35 --> ModelLoad
    Qwen35 --> ProcessorLoad
    Qwen35 --> SignCfg
    Qwen35 --> AR_Class
    Qwen35 --> QuantizeSave

    LightOn --> ModelLoad
    LightOn --> ProcessorLoad
    LightOn --> SignCfg
    LightOn --> AR_Class
    LightOn --> QuantizeSave
    LightOn --> PushHub

    DotsOCR --> ModelLoad
    DotsOCR --> ProcessorLoad
    DotsOCR --> SignCfg
    DotsOCR --> AR_Class
    DotsOCR --> QuantizeSave
    DotsOCR --> PushHub

    MuseGlimmer --> SignCfg
    MuseGlimmer --> AR_Class
    MuseGlimmer --> QuantizeSave

    vLLMSR --> SignCfg
    vLLMSR --> AR_Class
    vLLMSR --> QuantizeSave
```

Sources: [examples/Qwen3.5/Qwen3.5-9B_NVFP4.ipynb:50-191](), [examples/LightOnOCR/LightOnOCR-3-4B_W4A16.ipynb:60-201](), [examples/DotsOCR/DotsmOCR_W4A16.ipynb:40-192](), [examples/Muse-Glimmer/Muse-Glimmer_W2A16.ipynb](), [examples/vLLM-sr/d3-mini_W4A16.ipynb]()

---

## 13.7 Summary: Common Pattern of Examples

| Phase                 | Description                                                                                  | Key Classes/Functions                      |
|-----------------------|----------------------------------------------------------------------------------------------|------------------------------------------|
| Initialization        | Set environment variables, import necessary libraries and extensions                         | `torch`, `auto_round.AutoRound`, `transformers` |
| Model & Tokenizer Load | Load model and processor/tokenizer for the calibration dataset                               | `AutoModelForImageTextToText`, `AutoProcessor` |
| Algorithm Setup       | Configure quantization parameters with `SignRoundConfig` or other algorithm configs        | `SignRoundConfig`                        |
| AutoRound Pipeline    | Instantiate AutoRound with model, tokenizer, processor, scheme, and config                  | `AutoRound.__init__`                     |
| Quantization          | Run calibration and tuning using `quantize_and_save()` with desired output formats          | `AutoRound.quantize_and_save`            |
| Export & Upload       | Optionally push quantized model with auxiliary code files to HuggingFace Hub                 | `HfApi`, `create_repo`, `upload_folder` |

Sources: Various example notebooks as above.

---

# Conclusion

The extensive set of practical notebooks in the `examples/` directory illustrates the flexibility and configurability of AutoRound for quantizing multiple model architectures (text, multimodal, OCR-specialized), using various quantization formats (NVFP4, W4A16, W2A16) and export schemas. The shared best practices around algorithm tuning, calibration dataset sizes, and selective layer quantization provide a strong foundation for adapting AutoRound to new models and use cases.

---

### References

- [examples/Qwen3.5/Qwen3.5-9B_NVFP4.ipynb]  
- [examples/Qwen3.5/Qwen3.5-4B_NVFP4.ipynb]  
- [examples/Qwen3.5/Qwen3.5-2B_NVFP4.ipynb]  
- [examples/LightOnOCR/LightOnOCR-3-4B_W4A16.ipynb]  
- [examples/DotsOCR/DotsmOCR_W4A16.ipynb]  
- [examples/Cloudflare-clef/clef_W4A16.ipynb]  
- [examples/Cloudflare-clef/clef-flash_W4A16.ipynb]  
- [examples/LiquidAI/LiquidAId3B_W4A16.ipynb]  
- [examples/Muse-Glimmer/Muse-Glimmer_W2A16.ipynb]  
- [examples/vLLM-sr/d3-mini_W4A16.ipynb]()

---

