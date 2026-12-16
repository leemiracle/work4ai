<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · page 3 Models and Templates · fetched 2026-11-19 -->

# Models and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Supported-models-and-datasets.md](docs/source/Instruction/Supported-models-and-datasets.md)
- [docs/source_en/Instruction/Supported-models-and-datasets.md](docs/source_en/Instruction/Supported-models-and-datasets.md)
- [swift/agent_template/mapping.py](swift/agent_template/mapping.py)
- [swift/agent_template/nemotron.py](swift/agent_template/nemotron.py)
- [swift/model/constant.py](swift/model/constant.py)
- [swift/model/model_arch.py](swift/model/model_arch.py)
- [swift/model/models/__init__.py](swift/model/models/__init__.py)
- [swift/model/models/flint.py](swift/model/models/flint.py)
- [swift/model/models/llm.py](swift/model/models/llm.py)
- [swift/model/register.py](swift/model/register.py)
- [swift/template/constant.py](swift/template/constant.py)
- [swift/template/templates/__init__.py](swift/template/templates/__init__.py)
- [swift/template/templates/flint.py](swift/template/templates/flint.py)
- [swift/template/templates/llm.py](swift/template/templates/llm.py)
- [tests/general/test_nemotron_agent_template.py](tests/general/test_nemotron_agent_template.py)
- [tests/test_align/test_template/test_agent.py](tests/test_align/test_template/test_agent.py)
- [tests/test_align/test_template/test_llm.py](tests/test_align/test_template/test_llm.py)
- [tests/test_align/test_template/test_video.py](tests/test_align/test_template/test_video.py)
- [tests/test_align/test_template/test_vision.py](tests/test_align/test_template/test_vision.py)

</details>



This page serves as the parent overview for the model loading, registration, and template subsystems in `ms-swift`. These subsystems form the foundational layer that bridges raw neural network weights and multi-turn conversational data into unified training, inference, and evaluation pipelines.

For detailed technical implementations, see the child pages:
- [Model Loading and Registration](#3.1) — Explains `ModelMeta`, `ModelLoader`, `get_model_processor`, architecture mappings, patchers, and device map/quantization handling.
- [Template System](#3.2) — Documents the `Template` base class, `TemplateMeta`, message encoding, truncation, padding-free/packing options, and loss scaling.
- [Supported Models and Datasets](#3.3) — Catalogs supported model families, `model_type` identifiers, default chat templates, and Megatron support flags.
- [Multimodal Models](#3.4) — Details image, video, and audio handling, vision utilities, environment variables (`MAX_PIXELS`, `FPS_MAX_FRAMES`), and multimodal templates.
- [Agent and Tool-Calling Templates](#3.5) — Covers agent templates in `agent_template_map`, tool prompt formatting, and function-call parsing.

---

## Purpose and Big Picture

Every operation in `ms-swift`—whether supervised fine-tuning (`swift sft`), reinforcement learning (`swift rlhf`), or deployment (`swift deploy`)—relies on two core objects:
1. **Model & Processor**: Loaded via `get_model_processor` using records stored in `MODEL_MAPPING` (`[swift/model/register.py:31-43]()`, `[swift/model/model_meta.py:20-20]()`).
2. **Template**: Instantiated via `get_template` using records stored in `TEMPLATE_MAPPING` (`[swift/template/register.py:16-40]()`).

The subsystems are coupled so that each `ModelMeta` references a default template type, ensuring automatic harmonization between model tokenizers and conversational formatting.

### System Architecture and Code Entity Mapping

The diagram below bridges the high-level operational spaces to the concrete code entities responsible for model resolution and formatting.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["User CLI / Python Script"] -->|"--model_type qwen2"| API["get_model_processor()"]
    end

    subgraph "CodeEntitySpace"
        API --> MODEL_LOADER["ModelLoader\n(swift/model/register.py)"]
        MODEL_LOADER --> MODEL_META["ModelMeta\n(swift/model/model_meta.py)"]
        MODEL_META --> MODEL_MAP["MODEL_MAPPING\n(swift/model/constant.py)"]
        
        API --> TEMPLATE_LOADER["get_template()\n(swift/template/register.py)"]
        TEMPLATE_LOADER --> TEMPLATE_META["TemplateMeta\n(swift/template/templates/llm.py)"]
        TEMPLATE_META --> TEMPLATE_MAP["TEMPLATE_MAPPING\n(swift/template/constant.py)"]
    end

    Sources: ["swift/model/register.py:31-43", "swift/model/model_meta.py:20-20", "swift/template/register.py:16-40"]
```

---

## 3.1. Model Loading and Registration

The model subsystem provides a unified abstraction layer over Hugging Face `transformers` and custom model repositories via `ModelMeta` and `ModelLoader`. 

- **Model Registration**: Models are registered using `register_model` in `swift/model/register.py` `[swift/model/register.py:31-43]()`, associating a unique `model_type` string (defined in `LLMModelType`, `MLLMModelType`, or `RMModelType` in `[swift/model/constant.py:6-145]()`) with metadata groups and loader classes.
- **Architectural Mappings**: Module hierarchies (such as attention layers, multi-layer perceptrons, embeddings, and language model heads) are declared via `ModelKeys` and registered using `register_model_arch` in `[swift/model/model_arch.py:165-175]()`.
- **Patching and Quantization**: `ModelLoader` handles automatic attention implementation routing (`AttnImpl`), quantization configuration (AWQ, GPTQ, BitsAndBytes), and device mapping `[swift/model/register.py:160-171]()`.

For full implementation details, see [Model Loading and Registration](#3.1).

```mermaid
flowchart LR
    A["ModelMeta"] -->|registers via| B["register_model()\n(swift/model/register.py)"]
    B --> C["MODEL_MAPPING"]
    C --> D["ModelLoader.load()\n(swift/model/register.py)"]
    D --> E["Transformers Model & Processor"]

    Sources: ["swift/model/register.py:31-43", "swift/model/register.py:160-171"]
```

---

## 3.2. Template System

The template subsystem converts structured chat messages, system prompts, images, and tool definitions into tokenized training tensors (`input_ids` and `labels`) and inference prompts.

- **Base Class & Meta**: The `Template` base class in `swift/template/base.py` manages formatting, while `TemplateMeta` (declared in `[swift/template/register.py:16-40]()`) defines structural boundaries such as `prefix`, `prompt`, `chat_sep`, and `suffix`.
- **Encoding & Loss Scaling**: Messages are encoded into token IDs with configurable truncation, padding-free sequence lengths, sequence packing, and selective loss scaling (e.g., masking user tokens out of supervision labels).
- **Backends**: Supports both the native `'swift'` encoding backend and the standard Hugging Face/jinja template backend `[swift/template/base.py:101-101]()`.

For detailed documentation, see [Template System](#3.2).

---

## 3.3. Supported Models and Datasets

`ms-swift` maintains broad coverage of mainstream and emerging open-source model families across text, multimodal, embedding, and reward tasks.

- **Model Families**: Integrated models include Qwen (`LLMModelType.qwen2` in `[swift/model/constant.py:8]()`), LLaMA, ChatGLM, DeepSeek, InternLM, Baichuan, and Phi series.
- **Identifiers & Defaults**: Each entry specifies its `model_type`, default chat template, Megatron training compatibility flags (`Support Megatron` in `[docs/source_en/Instruction/Supported-models-and-datasets.md:12]`), and required dependency versions.
- **Datasets Registry**: Built-in dataset mappings connect standard datasets to text and multimodal ingestion pipelines.

For the comprehensive catalog, see [Supported Models and Datasets](#3.3).

---

## 3.4. Multimodal Models

Multimodal models integrate vision and audio encoders with large language model backbones.

- **Modality Handling**: Processes images, videos, and audio streams through specialized utilities (`vision_utils` and format processors) as seen in video/vision alignment tests (`[tests/test_align/test_template/test_vision.py:40-101]()`, `[tests/test_align/test_template/test_video.py:32-40]()`).
- **Environment Controls**: Behavior is governed by runtime environment variables such as `MAX_PIXELS`, `VIDEO_MAX_PIXELS`, and `FPS_MAX_FRAMES` (`[tests/test_align/test_template/test_video.py:33-35]()`).
- **Model-Specific Templates**: Special template variants handle multimodal cross-attention tokens for families like InternVL, MiniCPM-V/O, Qwen2-VL, Qwen2.5-VL, and GLM-4V (`[swift/model/constant.py:147-244]`, `[swift/template/constant.py:149-247]()`).

For deeper coverage, see [Multimodal Models](#3.4).

---

## 3.5. Agent and Tool-Calling Templates

Agent workflows require precise formatting of tool declarations, execution steps, tool calls, and observations.

- **Agent Registry**: Agent templates are registered in `agent_template_map` (`[swift/agent_template/mapping.py:30-79]()`), including variants for ReAct (`'react_en'`, `'react_zh'`), Qwen function calling (`'qwen_en'`, `'qwen3_coder'`), Hermes, ChatGLM4, and DeepSeek-V3.1/V4.
- **Prompt Formatting & Parsing**: Formats system prompts to include tool schemas, serializes assistant function calls into structured roles (`tool_call`), and parses incoming text back into executable tool requests tested in `[tests/test_align/test_template/test_agent.py:63-117]()`.

For details on agent construction and tool parsing, see [Agent and Tool-Calling Templates](#3.5).

---

