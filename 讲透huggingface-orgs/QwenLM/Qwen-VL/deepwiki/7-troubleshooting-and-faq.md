<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-VL · page 7 Troubleshooting and FAQ · fetched 2026-11-18 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/logo.jpg](assets/logo.jpg)
- [assets/wechat.png](assets/wechat.png)

</details>



This document provides solutions to common issues encountered when working with the Qwen-VL models and answers frequently asked questions. It covers installation problems, model loading errors, inference issues, fine-tuning challenges, and deployment concerns.

For basic usage information, refer to [Getting Started](#3) and its subsections. For detailed information about model architecture, see [Model Architecture](#2).

## Common Installation Issues

### Environment Setup Problems

| Issue | Solution |
|-------|----------|
| **Python version incompatibility** | Ensure you're using Python 3.8 or above as specified in the requirements. |
| **PyTorch installation errors** | Install PyTorch 1.12+ (PyTorch 2.0+ recommended) with the CUDA version matching your environment. |
| **CUDA compatibility issues** | Use CUDA 11.4 or higher for optimal performance. Run `nvidia-smi` to check your installed version. |
| **Missing dependencies** | Run `pip install -r requirements.txt` to install all dependencies at once. |

```bash
# Recommended installation steps
pip install -r requirements.txt
```

If you're experiencing issues with the AutoGPTQ package for quantization:

```bash
# Alternative installation for quantized models
pip install optimum
git clone https://github.com/JustinLin610/AutoGPTQ.git & cd AutoGPTQ
pip install -v .
```

Sources: [README.md:651-665](), [README.md:850-855]()

## Model Loading Problems

### Troubleshooting Model Loading Workflow

```mermaid
flowchart TD
    start["Start Loading Model"] --> attempt["Attempt to Load Model"]
    
    attempt --> hf_attempt["Try Hugging Face"]
    attempt --> ms_attempt["Try ModelScope"]
    
    hf_attempt --> hf_error{"Error?"}
    ms_attempt --> ms_error{"Error?"}
    
    hf_error -->|Yes| hf_issue["Possible Issues:<br>1. Network issues<br>2. Trust remote code<br>3. Device mapping<br>4. Memory insufficient"]
    ms_error -->|Yes| ms_issue["Possible Issues:<br>1. Network issues<br>2. Version mismatch<br>3. Device mapping<br>4. Memory insufficient"]
    
    hf_issue --> network_fix["Network Issue:<br>Use ModelScope as alternative"]
    hf_issue --> trust_fix["Trust remote code Issue:<br>Set trust_remote_code=True"]
    hf_issue --> device_fix["Device mapping Issue:<br>Specify correct device_map"]
    hf_issue --> memory_fix["Memory Issue:<br>Use Int4 quantized model<br>or reduce precision"]
    
    ms_issue --> ms_network_fix["Network Issue:<br>Try offline download"]
    ms_issue --> ms_version_fix["Version Issue:<br>Specify correct revision"]
    ms_issue --> ms_device_fix["Device mapping Issue:<br>Use device_map='auto'"]
    ms_issue --> ms_memory_fix["Memory Issue:<br>Use Int4 model or fp16/bf16"]
    
    hf_error -->|No| success["Successfully loaded model"]
    ms_error -->|No| success
    
    network_fix --> retry["Retry loading"]
    trust_fix --> retry
    device_fix --> retry
    memory_fix --> retry
    
    ms_network_fix --> ms_retry["Retry loading"]
    ms_version_fix --> ms_retry
    ms_device_fix --> ms_retry
    ms_memory_fix --> ms_retry
    
    retry --> attempt
    ms_retry --> attempt
```

Sources: [README.md:673-711](), [README.md:763-780](), [README.md:787-827]()

### Common Model Loading Errors

| Error | Solution |
|-------|----------|
| **Network errors when downloading from HuggingFace** | Use ModelScope as an alternative: `model_dir = snapshot_download('qwen/Qwen-VL-Chat')` |
| **"module 'transformers' has no attribute 'AutoModelForCausalLM'"** | Ensure you've specified `trust_remote_code=True` when loading the model |
| **CUDA out of memory** | Try using the Int4 quantized model, enable fp16/bf16, or use `device_map="auto"` |
| **Model not found** | Verify the model name is correct: 'Qwen/Qwen-VL', 'Qwen/Qwen-VL-Chat', or 'Qwen/Qwen-VL-Chat-Int4' |

```python
# Reliable model loading pattern - from local directory after downloading
from modelscope import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

# Download model checkpoint to a local directory
model_dir = snapshot_download('qwen/Qwen-VL-Chat')

# Loading from local checkpoint
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map="cuda",  # Try "auto" if this fails
    trust_remote_code=True
).eval()
```

Sources: [README.md:763-780]()

## Input and Output Formatting Issues

### Image Input Problems

```mermaid
flowchart TD
    start["Image Input"] --> format_check{"Correct Format?"}
    
    format_check -->|No| format_issue["Format Issues:<br>1. Incorrect path format<br>2. Unsupported image type<br>3. Image not found<br>4. URL access denied"]
    format_check -->|Yes| size_check{"Image Size Issues?"}
    
    format_issue --> path_fix["Fix path:<br>Use correct local path<br>or valid URL"]
    format_issue --> type_fix["Convert to supported<br>image format"]
    format_issue --> access_fix["Check file permissions<br>or URL accessibility"]
    
    size_check -->|Yes| size_issue["Size Issues:<br>1. Image too large<br>2. Abnormal aspect ratio"]
    size_check -->|No| tokenize["Tokenize with<br>from_list_format"]
    
    size_issue --> resize_fix["Resize image to<br>appropriate dimensions"]
    size_issue --> crop_fix["Crop image to<br>reasonable proportions"]
    
    path_fix --> retry["Retry with corrected input"]
    type_fix --> retry
    access_fix --> retry
    resize_fix --> retry
    crop_fix --> retry
    
    retry --> format_check
    
    tokenize --> model_input["Input to model"]
    model_input --> success["Successful processing"]
```

Sources: [README.md:693-706](), [README.md:739-753]()

### Bounding Box Interpretation Issues

| Issue | Solution |
|-------|----------|
| **Bounding boxes not displaying** | Ensure you call `tokenizer.draw_bbox_on_latest_picture(response, history)` after model response |
| **Incorrect bounding box coordinates** | Remember coordinates are normalized in range [0, 1000), not pixels |
| **No bounding boxes in output** | The model may not have detected any object to bound, or the prompt may need to be more specific |
| **Cannot save output image** | Check if the image variable returned from `draw_bbox_on_latest_picture` is None; if so, there are no bounding boxes |

```python
# Correct pattern for bounding box visualization
response, history = model.chat(tokenizer, '框出图中击掌的位置', history=history)
print(response)  # Should contain <ref>击掌</ref><box>(536,509),(588,602)</box>
image = tokenizer.draw_bbox_on_latest_picture(response, history)
if image:
    image.save('output.jpg')
else:
    print("No bounding boxes detected")
```

Sources: [README.md:706-711](), [README.md:821-828]()

## Runtime and Inference Issues

### Memory Management and Device Configuration

```mermaid
flowchart TD
    start["Memory Issues"] --> issue_type{"Error Type"}
    
    issue_type -->|"CUDA Out of Memory"| cuda_solutions["Possible Solutions"]
    issue_type -->|"CPU Memory Error"| cpu_solutions["Possible Solutions"]
    issue_type -->|"Slow Inference"| perf_solutions["Performance Solutions"]
    
    cuda_solutions --> quantize["Use Int4 quantized model:<br>Qwen-VL-Chat-Int4"]
    cuda_solutions --> precision["Enable mixed precision:<br>fp16=True or bf16=True"]
    cuda_solutions --> device_map["Use device_map='auto'<br>for multi-GPU systems"]
    
    cpu_solutions --> reduce_batch["Reduce batch size"]
    cpu_solutions --> cpu_only["Specify device_map='cpu'"]
    
    perf_solutions --> quant_speed["Use Int4 model<br>(30-40% faster)"]
    perf_solutions --> fp16_speed["Use fp16 for V100, P100, T4 GPUs"]
    perf_solutions --> bf16_speed["Use bf16 for A100, H100,<br>RTX3060, RTX3070 GPUs"]
    
    quantize --> memory_impact["Reduces memory by ~47%<br>22.6GB → 11.8GB (2048 tokens)<br>28.0GB → 17.2GB (8192 tokens)"]
    precision --> prec_impact["Reduces memory by ~15-20%"]
    
    quant_speed --> speed_impact["Improves speed by ~31%<br>28.9 → 37.8 tokens/s (2048 tokens)<br>24.3 → 34.3 tokens/s (8192 tokens)"]
```

Sources: [README.md:882-898](), [README.md:871-879]()

### Common Runtime Errors

| Error | Solution |
|-------|----------|
| **RuntimeError: CUDA out of memory** | Use the Int4 quantized model, enable mixed precision with fp16/bf16, or reduce context length |
| **RuntimeError: expected scalar type Half but found Float** | Ensure you're not mixing precision types; if using fp16, ensure the inputs are also converted |
| **AttributeError: module has no attribute 'generation_config'** | Update transformers to 4.32.0+ or manually set generation_config |
| **Multi-image input issues** | Format as `Picture 1: <img>path1</img>\nPicture 2: <img>path2</img>\nYour prompt` |
| **Empty or unexpected responses** | Check if your prompt is clear; the model's responses can vary based on the instruction clarity |

```python
# Example for setting generation_config manually (for older transformers)
from transformers.generation import GenerationConfig
model.generation_config = GenerationConfig.from_pretrained("Qwen/Qwen-VL-Chat", trust_remote_code=True)
```

Sources: [README.md:681-692](), [README.md:809-810]()

## Fine-tuning Problems

### Fine-tuning Method Selection

```mermaid
flowchart TD
    start["Fine-tuning Need"] --> gpu_check{"GPU Memory Available?"}
    
    gpu_check -->|"80GB+ A100"| full["Full Parameter Fine-tuning<br>finetune_ds.sh"]
    gpu_check -->|"24-40GB GPU"| lora["LoRA Fine-tuning<br>finetune_lora_ds.sh<br>finetune_lora_single_gpu.sh"]
    gpu_check -->|"<24GB GPU"| qlora["Q-LoRA Fine-tuning<br>finetune_qlora_ds.sh<br>finetune_qlora_single_gpu.sh"]
    
    full --> mem_req1["Memory Requirements:<br>~40+ GB minimum<br>Best for production quality"]
    lora --> mem_req2["Memory Requirements:<br>~23GB for LoRA (Chat)<br>~37GB for LoRA (Base)<br>Good compromise solution"]
    qlora --> mem_req3["Memory Requirements:<br>~17-19GB<br>Most memory efficient"]
    
    mem_req1 --> speed1["Speed:<br>Slower training<br>Fastest inference"]
    mem_req2 --> speed2["Speed:<br>~2.2-6.1s/it depending on<br>sequence length (384-2048)"]
    mem_req3 --> speed3["Speed:<br>~4.2-7.9s/it depending on<br>sequence length (384-2048)"]
    
    speed1 --> output1["Output:<br>Complete model checkpoint"]
    speed2 --> output2["Output:<br>Small adapter weights<br>Requires base model for inference"]
    speed3 --> output3["Output:<br>Small quantized adapter weights<br>Requires Int4 base model"]
```

Sources: [README.md:965-971](), [README.md:978-982](), [README.md:990-996](), [README.md:1032-1049]()

### Data Preparation for Fine-tuning

| Issue | Solution |
|-------|----------|
| **Data format errors** | Ensure data is in the correct JSON format with `id` and `conversations` fields as shown in the examples |
| **Image path problems** | Use format `Picture id: <img>img_path</img>\n{your prompt}` where `id` is the position number starting from 1 |
| **Bounding box format issues** | Use `<box>(x1,y1),(x2,y2)</box>` with coordinates normalized to [0, 1000) range |
| **Text reference format issues** | Use `<ref>text_caption</ref>` for text descriptions corresponding to bounding boxes |

```json
[
  {
    "id": "identity_0",
    "conversations": [
      {
        "from": "user",
        "value": "Picture 1: <img>path/to/image.jpg</img>\nWhat's in this picture?"
      },
      {
        "from": "assistant",
        "value": "The picture shows a dog playing on the beach."
      },
      {
        "from": "user",
        "value": "Draw a box around the dog"
      },
      {
        "from": "assistant",
        "value": "<ref>dog</ref><box>(219,424),(576,896)</box>"
      }
    ]
  }
]
```

Sources: [README.md:912-948](), [README.md:952-954]()

### Common Fine-tuning Errors

| Error | Solution |
|-------|----------|
| **CUDA out of memory during fine-tuning** | Try LoRA or Q-LoRA instead of full parameter fine-tuning |
| **DeepSpeed errors** | Ensure DeepSpeed is installed with `pip install deepspeed` |
| **Special tokens not learned** | When fine-tuning base model with LoRA, embedding and output layers are trainable by default |
| **Distributed training errors** | Check that distributed training parameters match your hardware setup |
| **Empty dataset errors** | Verify data path is correct and JSON format is valid |

```bash
# Q-LoRA is usually the safest option for limited GPU memory
sh finetune/finetune_qlora_single_gpu.sh
```

Sources: [README.md:990-998](), [README.md:1029-1030]()

## Deployment Problems

### Deployment Method Comparison

```mermaid
flowchart TD
    start["Deployment Need"] --> use_case{"Use Case"}
    
    use_case -->|"Interactive Demo"| web_ui["Web UI Demo<br>web_demo_mm.py"]
    use_case -->|"API Service"| api["OpenAI API Compatible<br>Dockerfile.qwenopenai"]
    use_case -->|"Low-Resource API"| int4_api["Int4 API Service<br>Dockerfile.qwenint4openai"]
    
    web_ui --> web_req["Requirements:<br>- Gradio<br>- ~24GB GPU memory<br>- Internet access for CDN"]
    api --> api_req["Requirements:<br>- Docker<br>- ~24GB GPU memory<br>- Port accessibility"]
    int4_api --> int4_req["Requirements:<br>- Docker<br>- ~12GB GPU memory<br>- Port accessibility"]
    
    web_ui --> web_issues["Common Issues:<br>1. Port conflicts<br>2. Memory errors<br>3. UI resource loading"]
    api --> api_issues["Common Issues:<br>1. Docker build failures<br>2. Container crashes<br>3. API format mismatches"]
    int4_api --> int4_issues["Common Issues:<br>1. AutoGPTQ dependency<br>2. Docker build failures<br>3. Inference accuracy"]
    
    web_issues --> web_fix["Solutions:<br>1. Change port in code<br>2. Use Int4 model<br>3. Check internet connection"]
    api_issues --> api_fix["Solutions:<br>1. Check Docker logs<br>2. Monitor memory usage<br>3. Follow OpenAI API format"]
    int4_issues --> int4_fix["Solutions:<br>1. Install AutoGPTQ<br>2. Check Docker logs<br>3. Fine-tune if needed"]
```

Sources: [README.md:1054-1068](), [README.md:843-898]()

### Docker Deployment Issues

| Issue | Solution |
|-------|----------|
| **Docker build failures** | Check if all dependencies are correctly specified in the Dockerfile |
| **Container crashes on startup** | Ensure sufficient GPU memory is available; try the Int4 model for lower memory requirements |
| **API endpoint unreachable** | Verify port forwarding is correctly set up and firewall isn't blocking access |
| **Web demo not loading** | Ensure all requirements in `requirements_web_demo.txt` are installed |
| **Model loading timeout** | Increase timeout settings or pre-download the model using ModelScope |

```bash
# For web demo
pip install -r requirements_web_demo.txt
python web_demo_mm.py

# For Docker deployment
# First ensure Docker and NVIDIA Container Toolkit are installed
```

Sources: [README.md:1054-1068]()

## Performance Optimization Questions

### Memory Usage Comparison

| Model | Precision | Peak Memory (2048 tokens) | Peak Memory (8192 tokens) |
|-------|-----------|----------------------------|----------------------------|
| Qwen-VL-Chat | BF16 | 22.60 GB | 28.01 GB |
| Qwen-VL-Chat-Int4 | Int4 | 11.82 GB | 17.23 GB |

### Inference Speed Comparison

| Model | Precision | Speed (2048 tokens) | Speed (8192 tokens) |
|-------|-----------|---------------------|---------------------|
| Qwen-VL-Chat | BF16 | 28.87 tokens/s | 24.32 tokens/s |
| Qwen-VL-Chat-Int4 | Int4 | 37.79 tokens/s | 34.34 tokens/s |

### Performance vs Accuracy Trade-offs

| Model | TouchStone ZH Score | TouchStone EN Score | Memory Benefit | Speed Benefit |
|-------|---------------------|---------------------|----------------|---------------|
| Qwen-VL-Chat (BF16) | 401.2 | 645.2 | Baseline | Baseline |
| Qwen-VL-Chat-Int4 | 386.6 | 651.4 | ~47% reduction | ~31% faster |

Sources: [README.md:874-879](), [README.md:882-898]()

## General FAQs

### Model Capabilities

**Q: What types of images can Qwen-VL process?**  
A: Qwen-VL can process various image types including photographs, documents, charts, and diagrams. The standard models operate at 448×448 resolution, while Qwen-VL-Plus and Qwen-VL-Max support higher resolutions.

**Q: Can Qwen-VL handle multiple images at once?**  
A: Yes, you can input multiple images using the format: `Picture 1: <img>path1</img>\nPicture 2: <img>path2</img>\nYour prompt`.

**Q: What languages does Qwen-VL support?**  
A: Qwen-VL naturally supports English, Chinese, and multi-lingual conversation, including end-to-end recognition of Chinese and English text in images.

**Q: Can the model process very large images?**  
A: The base Qwen-VL and Qwen-VL-Chat models use 448×448 resolution. If you need higher resolution support, consider Qwen-VL-Plus and Qwen-VL-Max which support resolutions above one million pixels.

Sources: [README.md:153-159](), [README.md:40-55]()

### Model Selection

**Q: Which model variant should I use?**  
A: 
- For general use: `Qwen-VL-Chat`
- For memory-constrained environments: `Qwen-VL-Chat-Int4`
- For high-resolution image processing: `Qwen-VL-Plus` or `Qwen-VL-Max`
- For fine-tuning: Start with `Qwen-VL` base model

**Q: What are the differences between Qwen-VL and Qwen-VL-Chat?**  
A: Qwen-VL is the pre-trained base model, while Qwen-VL-Chat is fine-tuned for conversation with alignment techniques. For most user-facing applications, Qwen-VL-Chat is recommended.

**Q: When should I use the quantized Int4 model?**  
A: Use the Int4 model when you have limited GPU memory or need faster inference. It offers ~47% memory reduction with minimal impact on performance.

Sources: [README.md:169-171](), [README.md:843-879]()

### Practical Use Questions

**Q: How do I improve response quality for specific tasks?**  
A: Try providing more detailed prompts or example instructions. For specialized use cases, consider fine-tuning on domain-specific data.

**Q: Is it possible to commercial use Qwen-VL?**  
A: Yes, commercial use is allowed under the license terms. Fill out the questionnaire linked in the README for commercial use applications.

**Q: How can I contribute to the Qwen-VL project?**  
A: You can contribute by reporting issues, submitting pull requests, or contacting the development team via email at qianwen_opensource@alibabacloud.com.

**Q: Where can I find more examples of using Qwen-VL?**  
A: Check the TUTORIAL.md file for more detailed usage examples and advanced features.

Sources: [README.md:1078-1079](), [README.md:1095-1097](), [README.md:34]()