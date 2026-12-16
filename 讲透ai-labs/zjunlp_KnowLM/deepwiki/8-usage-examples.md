<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/KnowLM · page 8 Usage Examples · fetched 2026-11-19 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/generate_finetune.py](examples/generate_finetune.py)
- [examples/generate_finetune_web.py](examples/generate_finetune_web.py)
- [examples/generate_lora.py](examples/generate_lora.py)

</details>



This page provides practical examples and usage patterns for the KnowLM framework, demonstrating how to use different models in the KnowLM ecosystem for various tasks. For a general overview of the framework and its components, see [KnowLM Overview](#1) and [Architecture and Components](#2).

## Model Inference Methods

KnowLM offers multiple ways to interact with its models, from command-line interfaces to web-based UIs and API endpoints.

```mermaid
flowchart TD
    User["User"] --> CLI["Command Line Interface"]
    User --> WebUI["Web Interface"]
    User --> API["vLLM API Server"]
    
    CLI --> GenFine["generate_finetune.py"]
    CLI --> GenLora["generate_lora.py"]
    
    WebUI --> GenFineWeb["generate_finetune_web.py"]
    WebUI --> GenLoraWeb["generate_lora_web.py"]
    
    API --> LaunchVLLM["launch_vllm.py"]
    
    GenFine --> Models["KnowLM Models"]
    GenLora --> Models
    GenFineWeb --> Models
    GenLoraWeb --> Models
    LaunchVLLM --> Models
    
    Models --> Base["KnowLM-13B-Base"]
    Models --> ZhiXi["KnowLM-13B-ZhiXi"]
    Models --> IE["KnowLM-13B-IE"]
    Models --> OceanGPT["OceanGPT"]
    Models --> OneKE["OneKE"]
```

Sources: [README.md:81-102](), [README.md:159-258]()

## Command-Line Interface Examples

### Using Base Model

The base model can be accessed directly through the command-line using the `generate_finetune.py` script.

```bash
# Interactive mode
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive

# For multi-GPU setups
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive --multi_gpu
```

The example below shows how to run a batch of predefined test cases against the base model:

```bash
# Run predefined test cases
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0
```

Sources: [README.md:166-178](), [examples/generate_finetune.py:25-44]()

### Using Instruction-Tuned Models

For instruction-tuned models like KnowLM-13B-ZhiXi or KnowLM-13B-IE, you can use the `generate_lora.py` script:

```bash
# Test general capabilities
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-zhixi --run_general_cases

# Test information extraction capabilities
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-ie --run_ie_cases
```

Sources: [README.md:145-154](), [examples/generate_lora.py:66-87]()

## Web Interface Examples

### Base Model Web Interface

For a more user-friendly interface with adjustable parameters, use the web interface:

```bash
python examples/generate_finetune_web.py --base_model zjunlp/knowlm-13b-base-v1.0

# For multi-GPU setups
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune_web.py --base_model zjunlp/knowlm-13b-base-v1.0 --multi_gpu
```

The web interface provides sliders to adjust generation parameters:

```mermaid
flowchart LR
    WebUI["Web Interface"] --> Params["Generation Parameters"]
    
    Params --> Temperature["Temperature: 0.0-1.0"]
    Params --> TopP["Top-p: 0.0-1.0"]
    Params --> TopK["Top-k: 0-100"]
    Params --> Beams["Beam count: 1-4"]
    Params --> MaxTokens["Max tokens: 1-2000"]
    Params --> RepPenalty["Repetition Penalty: 1.0-2.0"]
    
    Temperature --> Model["KnowLM Model"]
    TopP --> Model
    TopK --> Model
    Beams --> Model
    MaxTokens --> Model
    RepPenalty --> Model
    
    Model --> Output["Generated Text"]
```

Sources: [README.md:183-216](), [examples/generate_finetune_web.py:121-157]()

### Instruction-Tuned Model Web Interface

Similar to the base model, you can access the instruction-tuned models through a web interface:

```bash
python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi

# For multi-GPU setups
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi --multi_gpu
```

The instruction-tuned model interface accepts both an instruction and optional input text, particularly useful for information extraction tasks.

Sources: [README.md:198-205]()

## vLLM API Server Examples

For production environments or programmatic access, KnowLM supports deployment as an API server using vLLM:

```bash
# Launch vLLM API server
CUDA_VISIBLE_DEVICES=1,2 python inference/launch_vllm.py \
    --port 8090 \
    --model data/zhixi-13B \
    --use-np-weights \
    --max-num-batched-tokens 8000 \
    --dtype half \
    --tensor-parallel-size 2
```

Query the API using HTTP requests:

```bash
curl -X POST "http://127.0.0.1:8090/generate" \
  -H 'Content-Type: application/json' \
  -d '{"instruction": "你好", "input": "", "parameters": {"top_p": 0.7, "max_tokens": 256}}'
```

Sources: [README.md:227-257]()

## Task-Specific Examples

### General Text Generation Examples

The table below shows examples of general text generation tasks with recommended parameters:

| Task Type | Example Prompt | Recommended Parameters |
|-----------|---------------|------------------------|
| Creative Writing | "请写一首以赞美夏天为主题的现代诗。" | `temperature=0.5`, `num_beams=4`, `repetition_penalty=1.1` |
| Knowledge Q&A | "请你背诵《静夜思》" | `temperature=0.1`, `num_beams=3`, `repetition_penalty=1.3` |
| Translation | "请将以下诗句翻译成英文：会当凌绝顶、一览众山小" | `temperature=0.2`, `num_beams=4`, `repetition_penalty=1.3` |
| Code Generation | "使用python写一个二分查找的代码" | `temperature=0.2`, `num_beams=4`, `repetition_penalty=1.3` |
| Math Reasoning | "如果3x+1=10，那么x等于多少？" | `temperature=0.2`, `num_beams=4`, `repetition_penalty=1.3` |

Sources: [examples/generate_lora.py:67-75]()

### Information Extraction Examples

KnowLM excels at information extraction tasks. Here's how to perform different types of information extraction:

```mermaid
flowchart TD
    Input["Input Text"] --> Prompting["Information Extraction Prompting"]
    
    Prompting --> NER["Named Entity Recognition"]
    Prompting --> RE["Relation Extraction"]
    Prompting --> EE["Event Extraction"]
    
    NER --> EntityOutput["Entity + Type Pairs"]
    RE --> RelationOutput["Relation Triples"]
    EE --> EventOutput["Event + Arguments"]
    
    EntityOutput --> JSON["JSON/Structured Format"]
    RelationOutput --> JSON
    EventOutput --> JSON
```

#### Named Entity Recognition Example

To extract entities and their types:

```
Instruction: 从给定的文本中提取出可能的实体和实体类型，可选的实体类型为['地点', '人名']，以（实体，实体类型）的格式回答。

Input: John昨天在纽约的咖啡馆见到了他的朋友Merry。他们一起喝咖啡聊天，计划着下周去加利福尼亚（California）旅行。他们决定一起租车并预订酒店。他们先计划在下周一去圣弗朗西斯科参观旧金山大桥，下周三去洛杉矶拜访Merry的父亲威廉。
```

Recommended parameters: `num_beams=2`, `temperature=0.4`, `repetition_penalty=1.3`

Sources: [examples/generate_lora.py:79-84]()

#### Relation Extraction Example

To extract relation triples:

```
Instruction: 我希望你根据关系列表从给定的输入中抽取所有可能的关系三元组，并以JSON字符串[{'head':'', 'relation':'', 'tail':''}, ]的格式回答，relation可从列表['位于', '别名', '朋友', '父亲', '女儿']中选取。

Input: John昨天在纽约的咖啡馆见到了他的朋友Merry。他们一起喝咖啡聊天，计划着下周去加利福尼亚（California）旅行。他们决定一起租车并预订酒店。他们先计划在下周一去圣弗朗西斯科参观旧金山大桥，下周三去洛杉矶拜访Merry的父亲威廉。
```

Recommended parameters: `num_beams=4`, `temperature=0.2`, `repetition_penalty=1.3`

Sources: [examples/generate_lora.py:79-84]()

#### Event Extraction Example

To extract events and their arguments:

```
Instruction: 我将给你个输入，请根据事件类型列表：['旅游行程']，论元角色列表：['旅游地点', '旅游时间', '旅游人员']，从输入中抽取出可能包含的事件，并以(事件触发词,事件类型,[(事件论元,论元角色)])的形式回答。

Input: John昨天在纽约的咖啡馆见到了他的朋友Merry。他们一起喝咖啡聊天，计划着下周去加利福尼亚（California）旅行。他们决定一起租车并预订酒店。他们先计划在下周一去圣弗朗西斯科参观旧金山大桥，下周三去洛杉矶拜访Merry的父亲威廉。
```

Recommended parameters: `num_beams=4`, `temperature=0.2`, `repetition_penalty=1.3`

Sources: [examples/generate_lora.py:79-84](), [README.md:260-262]()

### Knowledge Enhancement Examples

#### Knowledge Editing with EasyEdit

KnowLM supports knowledge editing through the EasyEdit module. Here's a basic example of how to use it:

```python
from easyeditor import MENDHyperParams
from easyeditor import BaseEditor

# Define the editor
hparams = MENDHyperParams.from_hparams('./hparams/MEND/gpt2-xl')
editor = BaseEditor.from_hparams(hparams)

# Edit the model
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    ground_truth=ground_truth,
    target_new=target_new,
    locality_inputs=locality_inputs,
    keep_original_weight=True
)
```

Use cases for knowledge editing include:

1. Correcting factual inaccuracies
2. Updating outdated information
3. Addressing biased knowledge in the model

Sources: [README.md:275-323]()

## Decoding Strategies for Different Tasks

Different tasks benefit from different decoding strategies. Here are recommendations based on the specific task requirements:

| Task Category | Decoding Strategy | Parameters | Use Case |
|---------------|-------------------|------------|----------|
| Creative Generation | Sampling | Higher `temperature` (0.5-0.7), Higher `top_p` (0.9), Lower `repetition_penalty` (1.1) | Creative writing, poetry, storytelling |
| Factual Generation | Beam Search | Lower `temperature` (0.1-0.3), Higher `num_beams` (3-4), Higher `repetition_penalty` (1.3-1.5) | Knowledge questions, summarization, translation |
| Information Extraction | Beam Search | Lower `temperature` (0.1-0.3), Moderate `num_beams` (2-4), Moderate `repetition_penalty` (1.3) | Entity/relation/event extraction, structured output |
| Code Generation | Constrained Search | Lower `temperature` (0.1-0.3), Higher `num_beams` (3-4), Higher `repetition_penalty` (1.3-1.6) | Programming tasks, generating valid code |

Sources: [README.md:220-225](), [examples/generate_lora.py:67-87]()

## Parameter Tuning Recommendations

When using KnowLM models, it's important to understand how different parameters affect generation:

```mermaid
flowchart LR
    subgraph "Input Parameters"
        Temperature["Temperature"]
        TopP["Top-p (nucleus sampling)"]
        TopK["Top-k"]
        Beams["Number of beams"]
        RepPenalty["Repetition penalty"]
        MaxTokens["Maximum new tokens"]
    end
    
    subgraph "Generation Characteristics"
        Creativity["Creativity"]
        Accuracy["Factual accuracy"]
        Structure["Structured output"]
        Coherence["Coherence"]
        Length["Response length"]
    end
    
    Temperature -- "Higher increases" --> Creativity
    Temperature -- "Lower increases" --> Accuracy
    Temperature -- "Lower increases" --> Structure
    
    TopP -- "Higher increases" --> Creativity
    TopP -- "Lower increases" --> Structure
    
    TopK -- "Lower increases" --> Creativity
    TopK -- "Higher increases" --> Accuracy
    
    Beams -- "Higher increases" --> Accuracy
    Beams -- "Higher increases" --> Structure
    Beams -- "Higher increases" --> Coherence
    
    RepPenalty -- "Higher increases" --> Coherence
    RepPenalty -- "Higher reduces" --> Length
    
    MaxTokens -- "Controls" --> Length
```

Recommendations for parameter tuning:

1. **Start with defaults**: Begin with the recommended parameters for your task category
2. **Iterative refinement**: Adjust one parameter at a time and observe results
3. **Task-specific tuning**: Consider what aspects of generation quality are most important for your specific task

Sources: [README.md:220-225](), [examples/generate_finetune_web.py:122-156]()

## Model Selection Guide

Choosing the right model for your task is crucial:

| Model | Best For | Input Format | Example Use Cases |
|-------|----------|--------------|-------------------|
| KnowLM-13B-Base | General knowledge, code generation, translation | Direct prompting | Research, exploratory use, foundation for fine-tuning |
| KnowLM-13B-ZhiXi | General instructions, dialogue, knowledge tasks | Instruction + optional input | Chatbots, virtual assistants, general task automation |
| KnowLM-13B-IE | Information extraction | Structured instructions + text input | NER, relation extraction, event extraction, knowledge graph construction |
| OceanGPT | Ocean knowledge | Instruction + optional input | Marine science applications, ocean-related queries |
| OneKE | Knowledge extraction | Structured instructions + text input | Multi-agent knowledge extraction, complex information extraction |

Sources: [README.md:32-39](), [README.md:70-77]()

---

