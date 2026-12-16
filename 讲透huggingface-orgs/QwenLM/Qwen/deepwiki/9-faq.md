<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen · page 9 FAQ · fetched 2026-11-18 -->

# FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [FAQ_ja.md](FAQ_ja.md)
- [FAQ_zh.md](FAQ_zh.md)

</details>



This document addresses frequently asked questions about using the Qwen model family, including installation, inference, fine-tuning, tokenization, and deployment. For detailed guides on specific topics, please refer to the corresponding wiki pages.

## Installation & Environment

### Which version of transformers should I use?
Version 4.32.0 is recommended for optimal compatibility with Qwen models.

Sources: [FAQ.md:9-11]()

### What should I do if flash attention installation fails?
Flash attention is an optional component for accelerating model training and inference. It is only supported on NVIDIA GPUs with Turing, Ampere, Ada, or Hopper architecture (such as H100, A100, RTX 3090, T4, RTX 2080). You can use Qwen models without installing flash attention.

Sources: [FAQ.md:5-7]()

### What should I do if I can't load the model locally after downloading?
First, verify that you've updated to the latest code version. Then check if you've correctly downloaded all the sharded checkpoint files.

Sources: [FAQ.md:13-15]()

### What should I do if `qwen.tiktoken` is not found?
This is the merge file for the tokenizer, which you must download. If you cloned the repository without using git-lfs, this file won't be downloaded. Visit [git-lfs.com](https://git-lfs.com) to learn about Git Large File Storage.

Sources: [FAQ.md:17-19]()

### How do I resolve missing dependencies like transformers_stream_generator/tiktoken/accelerate?
Run `pip install -r requirements.txt` to install all necessary dependencies.

Sources: [FAQ.md:21-23]()

## Demo & Inference

### Are there any demos available?
Yes, Qwen provides both a web-based UI demo and a command-line interface (CLI) demo:
- For web demo: Use `web_demo.py`
- For CLI demo: Use `cli_demo.py`

Sources: [FAQ.md:29-32]()

### Can I run Qwen models on CPU only?
Yes, you can run the CLI demo using only CPU by executing: `python cli_demo.py --cpu-only`

Sources: [FAQ.md:35-37]()

### Does Qwen support streaming?
Yes, Qwen supports streaming generation. You can use the `chat_stream` function in `modeling_qwen.py`.

Sources: [FAQ.md:39-41]()

### Why do I see gibberish or garbled text when using `chat_stream()`?
This occurs because individual tokens represent byte sequences that may not produce meaningful strings when decoded independently. The latest version of the tokenizer has updated default settings to prevent such decoding artifacts. Please update to the latest code version.

Sources: [FAQ.md:43-45]()

### Why does the model output seem unrelated to my instructions?
Check whether you're using the Qwen-Chat model rather than the base Qwen model. The base Qwen model is pre-trained without alignment and isn't expected to follow instructions like the chat-optimized models.

Sources: [FAQ.md:47-49]()

### Does Qwen support quantization?
Yes, Qwen supports 4-bit quantization using AutoGPTQ.

Sources: [FAQ.md:51-53]()

### Why does generation slow down when processing long sequences?
This issue has been addressed in recent updates. Please update to the latest code version.

Sources: [FAQ.md:55-57]()

### Why does the model perform poorly with long sequences?
Ensure that NTK (Neural Tangent Kernel) optimization is enabled. In `config.json`, both `use_dynamc_ntk` and `use_logn_attn` should be set to `true` (which is the default in the latest code).

Sources: [FAQ.md:59-62]()

## Qwen Code Architecture

### Qwen Interface Components

The following diagram illustrates how different user interfaces connect to Qwen's core components:

```mermaid
graph TD
    User["User"] --> CLIDemo["cli_demo.py"]
    User --> WebDemo["web_demo.py"]
    User --> OpenAIAPI["openai_api.py"]
    
    CLIDemo --> QwenTokenizerCLI["QwenTokenizer\n(tokenization_qwen.py)"]
    WebDemo --> QwenTokenizerWeb["QwenTokenizer\n(tokenization_qwen.py)"]
    OpenAIAPI --> QwenTokenizerAPI["QwenTokenizer\n(tokenization_qwen.py)"]
    
    QwenTokenizerCLI --> QwenModelCLI["QwenLMHeadModel\n(modeling_qwen.py)"]
    QwenTokenizerWeb --> QwenModelWeb["QwenLMHeadModel\n(modeling_qwen.py)"]
    QwenTokenizerAPI --> QwenModelAPI["QwenLMHeadModel\n(modeling_qwen.py)"]
    
    QwenModelCLI --> ModelGenerateCLI["model.generate()\nFor base models"]
    QwenModelCLI --> ModelChatCLI["model.chat()\nFor chat models"]
    QwenModelWeb --> ModelGenerateWeb["model.generate()\nFor base models"]
    QwenModelWeb --> ModelChatWeb["model.chat()\nFor chat models"]
    QwenModelAPI --> ModelGenerateAPI["model.generate()\nFor base models"]
    QwenModelAPI --> ModelChatAPI["model.chat()\nFor chat models"]
    
    ModelChatCLI --> ChatStreamCLI["chat_stream()\n(modeling_qwen.py)"]
    ModelChatWeb --> ChatStreamWeb["chat_stream()\n(modeling_qwen.py)"]
    ModelChatAPI --> ChatStreamAPI["chat_stream()\n(modeling_qwen.py)"]
```

Sources: [web_demo.py](), [cli_demo.py](), [openai_api.py](), [modeling_qwen.py](), [tokenization_qwen.py]()

### Common Troubleshooting Paths

This diagram outlines typical troubleshooting paths for common issues:

```mermaid
flowchart TD
    Issue["Issue Detected"] --> EnvIssue["Installation/Environment Issue"]
    Issue --> InferenceIssue["Inference Issue"]
    Issue --> OtherIssue["Other Issue"]
    
    EnvIssue --> MissingDependencies["Missing Dependencies\n(ModuleNotFoundError)"]
    EnvIssue --> FlashAttnError["Flash Attention Error\n(ModuleNotFoundError)"]
    EnvIssue --> TiktokenMissing["qwen.tiktoken Missing\n(FileNotFoundError)"]
    
    MissingDependencies --> InstallRequirements["pip install -r requirements.txt"]
    FlashAttnError --> DisableFlashAttn["modeling_qwen.py:\nuse_flash_attn=False"]
    TiktokenMissing --> UseGitLFS["git lfs install\ngit clone https://github.com/QwenLM/Qwen"]
    
    InferenceIssue --> SlowGeneration["Slow Generation with\nLong Sequences"]
    InferenceIssue --> PoorLongContext["Poor Performance on\nLong Contexts"]
    InferenceIssue --> NotFollowingInstructions["Model Not Following\nInstructions"]
    InferenceIssue --> StreamingGibberish["Gibberish in\nStreaming Output"]
    
    SlowGeneration --> UpdateModelingCode["Update modeling_qwen.py"]
    PoorLongContext --> EnableNTK["config.json:\nuse_dynamc_ntk: true\nuse_logn_attn: true"]
    NotFollowingInstructions --> UseChatModel["Load Qwen-Chat Model\ninstead of Qwen Base Model"]
    StreamingGibberish --> UpdateTokenization["tokenization_qwen.py:\nlegacy=False in decode()"]
```

Sources: [FAQ.md](), [modeling_qwen.py](), [tokenization_qwen.py](), [requirements.txt]()

## Fine-tuning

### Does Qwen support SFT (Supervised Fine-Tuning) or RLHF (Reinforcement Learning from Human Feedback)?
Qwen supports several SFT approaches, including full-parameter fine-tuning, LoRA (Low-Rank Adaptation), and Q-LoRA (Quantized LoRA). The repository provides scripts for these methods.

Additionally, external projects like FastChat, Firefly, and LLaMA Efficient Tuning support fine-tuning Qwen models.

RLHF support is planned for future releases.

Sources: [FAQ.md:69-73]()

### Fine-tuning Implementation Paths

The following diagram shows the available fine-tuning options and their implementation paths:

```mermaid
graph TD
    FineTuningOptions["Fine-tuning Options"] --> FullParameterFT["Full Parameter Fine-tuning\n(finetune_ds.sh)"]
    FineTuningOptions --> LoRAFT["LoRA Fine-tuning\n(finetune_lora_single.sh\nfinetune_lora_ds.sh)"]
    FineTuningOptions --> QLoRAFT["Q-LoRA Fine-tuning\n(finetune_qlora_single.sh\nfinetune_qlora_ds.sh)"]
    
    FullParameterFT --> DeepSpeedFT["finetune/finetune.py\n(DeepSpeed ZeRO-3)"]
    LoRAFT --> LoRASingleGPU["finetune/finetune_lora.py\n(Single GPU)"]
    LoRAFT --> LoRAMultiGPU["finetune/finetune_lora_ds.py\n(Multi-GPU with DeepSpeed)"]
    QLoRAFT --> QLoRASingleGPU["finetune/finetune_qlora.py\n(Single GPU)"]
    QLoRAFT --> QLoRAMultiGPU["finetune/finetune_qlora_ds.py\n(Multi-GPU with DeepSpeed)"]
    
    DeepSpeedFT --> HFTrainer["transformers.Trainer"]
    LoRASingleGPU --> PEFTLibrary["PEFT Library\n(Parameter-Efficient Fine-Tuning)"]
    LoRAMultiGPU --> PEFTLibrary
    QLoRASingleGPU --> BitsAndBytesLib["bitsandbytes Library\n(4-bit Quantization)"]
    QLoRAMultiGPU --> BitsAndBytesLib
    
    PEFTLibrary --> SaveLoRAAdapter["Save LoRA Adapter"]
    BitsAndBytesLib --> SaveLoRAAdapter
    HFTrainer --> SaveFullModel["Save Full Model"]
    
    SaveLoRAAdapter --> MergeAdapter["Optional: Merge Adapter\nwith Base Model"]
    SaveFullModel --> Deploy["Deployment"]
    SaveLoRAAdapter --> Deploy
    MergeAdapter --> Deploy
```

Sources: [finetune/finetune.py](), [finetune/finetune_lora.py](), [finetune/finetune_lora_ds.py](), [finetune/finetune_qlora.py](), [finetune/finetune_qlora_ds.py](), [finetune_ds.sh](), [finetune_lora_single.sh](), [finetune_lora_ds.sh](), [finetune_qlora_single.sh](), [finetune_qlora_ds.sh]()

## Tokenizer

### Why can't I find bos_id/eos_id/pad_id?
During training, Qwen only uses the `<|endoftext|>` token as a separator between samples/documents and as a padding token. You can set `bos_id`, `eos_id`, and `pad_id` to `tokenizer.eod_id`. For more details, refer to the tokenizer documentation.

Sources: [FAQ.md:80-82]()

## Docker

### How can I speed up downloading the official Docker image?
If you're experiencing slow download speeds for the official Docker image due to network issues, you can use the Alibaba Cloud Container Image Service to accelerate the download.

Sources: [FAQ.md:87-90]()

---

