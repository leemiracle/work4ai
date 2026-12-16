<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM · page 5 Ecosystem and Integration · fetched 2026-11-19 -->

# Ecosystem and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ecosystem/README.md](ecosystem/README.md)
- [ecosystem/README_zh-CN.md](ecosystem/README_zh-CN.md)

</details>



This page provides a comprehensive overview of the broader ecosystem around InternLM models and how to integrate them with various tools and frameworks. It covers the three main areas of the ecosystem: training tools, inference engines, and application frameworks that work with InternLM models.

For specific details on fine-tuning with XTuner, refer to [Fine-tuning with XTuner](#4.1). For information about using specific interfaces like Transformers, see [Usage and Interfaces](#3).

## Ecosystem Overview

The InternLM ecosystem consists of a rich set of tools and frameworks that enable users to train, deploy, and build applications with InternLM models. These components are designed to work together seamlessly, providing a comprehensive solution for working with large language models.

```mermaid
flowchart TB
    InternLM["InternLM Models"]
    
    subgraph "Training Tools"
        InternEvo["InternEvo - Pretraining"]
        XTuner["XTuner - Finetuning"]
        LLaMAFactory["LLaMA-Factory - Training"]
        Swift["Swift - MLLMs Training"]
    end
    
    subgraph "Inference Engines"
        LMDeploy["LMDeploy - Efficient Deployment"]
        vLLM["vLLM - High Throughput Inference"]
        SGLang["SGLang - Fast Serving"]
        Ollama["Ollama - Local Deployment"]
        llamacpp["llama.cpp - C/C++ Inference"]
        Llamafile["llamafile - Executable Models"]
        TGI["TGI - Hugging Face Inference"]
        mlx["mlx - Apple Silicon Inference"]
    end
    
    subgraph "Application Frameworks"
        Langchain["Langchain - LLM Applications"]
        LlamaIndex["LlamaIndex - Context-augmented Apps"]
        OpenWebUI["open-webui - Self-hosted Platform"]
        LazyLLM["LazyLLM - Multi-agent Applications"]
    end
    
    InternLM --- InternEvo
    InternLM --- XTuner
    InternLM --- LLaMAFactory
    InternLM --- Swift
    
    InternLM --- LMDeploy
    InternLM --- vLLM
    InternLM --- SGLang
    InternLM --- Ollama
    InternLM --- llamacpp
    InternLM --- Llamafile
    InternLM --- TGI
    InternLM --- mlx
    
    LMDeploy --> Langchain
    vLLM --> Langchain
    Ollama --> Langchain
    
    Ollama --> LlamaIndex
    
    LMDeploy --> OpenWebUI
    Ollama --> OpenWebUI
    
    LMDeploy --> LazyLLM
    Ollama --> LazyLLM
```

Sources: [ecosystem/README.md:1-8](). [ecosystem/README_zh-CN.md:1-8]()

## Training Ecosystem

The training ecosystem provides tools for pre-training and fine-tuning InternLM models.

### InternEvo

InternEvo is an open-source lightweight training framework that supports model pre-training without extensive dependencies. It enables pre-training on large-scale clusters with thousands of GPUs, including full support for training all InternLM models.

Key features:
- Single codebase for large-scale pre-training
- Support for all InternLM model variants
- Efficient training on distributed systems

Sources: [ecosystem/README.md:11-15](). [ecosystem/README_zh-CN.md:11-15]()

### XTuner

XTuner is an efficient, flexible, and full-featured toolkit for fine-tuning large models, specifically optimized for InternLM models.

Key features:
- Efficient parameter-efficient fine-tuning (PEFT)
- Support for various fine-tuning methods
- Optimized for InternLM model architecture

Sources: [ecosystem/README.md:17-21](). [ecosystem/README_zh-CN.md:17-21]()

### LLaMA-Factory

LLaMA-Factory is an open-source, easy-to-use fine-tuning and training framework for LLMs that fully supports InternLM models.

Example usage:
```bash
llamafactory-cli train \
    --model_name_or_path internlm/internlm2-chat-1_8b \
    --quantization_bit 4 --stage sft  --lora_target all \
    --dataset 'identity,alpaca_en_demo' --template intern2 \
    --output_dir output --do_train
```

Sources: [ecosystem/README.md:23-33](). [ecosystem/README_zh-CN.md:23-33]()

### Swift

Swift is a framework that supports training, inference, evaluation, and deployment of both LLMs and multimodal large models (MLLMs).

Example usage:
```bash
swift sft --model_type internlm2-1_8b-chat \
    --model_id_or_path Shanghai_AI_Laboratory/internlm2-chat-1_8b \
    --dataset AI-ModelScope/blossom-math-v2 --output_dir output
```

Sources: [ecosystem/README.md:35-43](). [ecosystem/README_zh-CN.md:35-43]()

## Inference Ecosystem

The inference ecosystem provides a variety of tools for deploying and serving InternLM models.

```mermaid
flowchart LR
    subgraph "Model Formats"
        HFFormat["Hugging Face Format"]
        GGUF["GGUF Format"]
        TensorRT["TensorRT Format"]
    end
    
    subgraph "Inference Engines"
        LMDeploy["LMDeploy"]
        vLLM["vLLM"]
        SGLang["SGLang"]
        TGI["Text Generation Inference"]
        llamacpp["llama.cpp"]
        Ollama["Ollama"]
        Llamafile["llamafile"]
        mlx["mlx"]
    end
    
    subgraph "Deployment Targets"
        Server["Server Deployment"]
        API["API Endpoint"]
        LocalApp["Local Application"]
        Mobile["Mobile Device"]
        Edge["Edge Device"]
        AppleSilicon["Apple Silicon"]
    end
    
    HFFormat --> LMDeploy
    HFFormat --> vLLM
    HFFormat --> SGLang
    HFFormat --> TGI
    HFFormat --> Ollama
    
    HFFormat --> GGUF
    GGUF --> llamacpp
    GGUF --> Llamafile
    
    HFFormat --> mlx
    HFFormat --> TensorRT
    
    LMDeploy --> Server
    LMDeploy --> API
    vLLM --> Server
    vLLM --> API
    SGLang --> Server
    SGLang --> API
    TGI --> Server
    TGI --> API
    
    llamacpp --> LocalApp
    llamacpp --> Edge
    llamacpp --> Mobile
    
    Ollama --> LocalApp
    Llamafile --> LocalApp
    
    mlx --> AppleSilicon
```

Sources: [ecosystem/README.md:45-237](). [ecosystem/README_zh-CN.md:45-237]()

### LMDeploy

LMDeploy is an efficient toolkit for compressing, deploying, and serving large language models. It is optimized for InternLM models and provides high-performance inference.

Example usage:
```python
from lmdeploy import pipeline
pipe = pipeline("internlm/internlm3-8b-instruct")
response = pipe(["Hi, pls intro yourself", "Shanghai is"])
print(response)
```

Sources: [ecosystem/README.md:47-58](). [ecosystem/README_zh-CN.md:47-58]()

### vLLM

vLLM is a high-throughput and memory-efficient inference and serving engine for LLMs, with full support for InternLM models.

Example usage:
```python
from vllm import LLM, SamplingParams

# Sample prompts
prompts = [
    "Hello, my name is",
    "The future of AI is",
]
# Create sampling parameters
sampling_params = SamplingParams(temperature=0.8, top_p=0.95)

# Create an LLM
llm = LLM(model="internlm/internlm3-8b-instruct", trust_remote_code=True)
# Generate text from prompts
outputs = llm.generate(prompts, sampling_params)
```

Sources: [ecosystem/README.md:60-93](). [ecosystem/README_zh-CN.md:60-93]()

### SGLang

SGLang is a fast serving framework for large language models and vision language models. It provides optimized serving capabilities for InternLM models.

Example server launch:
```shell
python3 -m sglang.launch_server --model internlm/internlm3-8b-instruct --trust-remote-code --chat-template internlm2-chat
```

Example API call:
```shell
curl http://127.0.0.1:30000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer EMPTY" \
  -d '{
    "model": "internlm/internlm3-8b-instruct",
    "messages": [{"role": "user", "content": "Introduce Shanghai"}],
    "stream": false
  }' \
  --no-buffer
```

Sources: [ecosystem/README.md:95-115](). [ecosystem/README_zh-CN.md:95-115]()

### Text Generation Inference (TGI)

TGI is a toolkit developed by Hugging Face for deploying and serving LLMs. It provides a simple way to deploy InternLM models using Docker.

Example deployment:
```shell
model="internlm/internlm2_5-chat-7b"
volume=$PWD/data # Share volume with Docker to avoid redownloading weights

docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
  ghcr.io/huggingface/text-generation-inference:2.0 --model-id $model
```

Sources: [ecosystem/README.md:117-135](). [ecosystem/README_zh-CN.md:117-135]()

### llama.cpp

llama.cpp is a C/C++ inference framework for running LLMs with minimal setup and state-of-the-art performance on various hardware platforms. It supports running converted InternLM models.

Usage workflow:
1. Build llama.cpp from source
2. Convert InternLM models to GGUF format
3. Run inference with the converted model

Sources: [ecosystem/README.md:137-145](). [ecosystem/README_zh-CN.md:137-145]()

### Ollama

Ollama bundles model weights, configuration, and data into a single package defined by a Modelfile. It simplifies the setup and execution of LLMs locally in both CPU and GPU modes.

Example Modelfile for InternLM3:
```shell
FROM ./internlm3-8b-instruct.gguf
TEMPLATE """{{ if .System }}<|im_start|>system
{{ .System }}<|im_end|>
{{ end }}{{ if .Prompt }}<|im_start|>user
{{ .Prompt }}<|im_end|>
{{ end }}<|im_start|>assistant
{{ .Response }}<|im_end|>"""

PARAMETER stop "<|action_end|>"
PARAMETER stop "<|im_end|>"

SYSTEM """You are an AI assistant whose name is InternLM (书生·浦语).
- InternLM (书生·浦语) is a conversational language model that is developed by Shanghai AI Laboratory (上海人工智能实验室). It is designed to be helpful, honest, and harmless.
- InternLM (书生·浦语) can understand and communicate fluently in the language chosen by the user such as English and 中文.
"""
```

Creating and using the model:
```shell
ollama create internlm3:8b-instruct -f ./Modelfile
ollama run internlm3:8b-instruct
```

Sources: [ecosystem/README.md:147-177](). [ecosystem/README_zh-CN.md:147-177]()

### llamafile

llamafile allows you to convert LLM weights into executable files by combining llama.cpp and Cosmopolitan Libc. This enables easy deployment and distribution of InternLM models as standalone executables.

Deployment workflow:
1. Convert InternLM model to GGUF format using llama.cpp
2. Create a llamafile executable with the model weights
3. Run the executable to start a local server with web interface

Sources: [ecosystem/README.md:179-216](). [ecosystem/README_zh-CN.md:179-216]()

### MLX

MLX is an array framework developed by Apple for machine learning research on Apple silicon. It enables efficient inference of InternLM models on Apple devices.

Example usage:
```python
from mlx_lm import load, generate
tokenizer_config = {"trust_remote_code": True}
model, tokenizer = load("internlm/internlm2-chat-1_8b", tokenizer_config=tokenizer_config)
response = generate(model, tokenizer, prompt="write a story", verbose=True)
```

Sources: [ecosystem/README.md:218-237](). [ecosystem/README_zh-CN.md:218-237]()

## Application Frameworks

Application frameworks provide higher-level abstractions for building applications with InternLM models.

```mermaid
flowchart TB
    InternLM["InternLM Models"]
    
    subgraph "Inference Engines"
        LMDeploy["LMDeploy - API Server"]
        vLLM["vLLM - API Server"]
        Ollama["Ollama - Local API"]
    end
    
    subgraph "Application Frameworks"
        Langchain["Langchain"]
        subgraph "Langchain Components"
            LCChains["Chains"]
            LCAgents["Agents"]
            LCRetrieval["Retrieval"]
            LCMemory["Memory"]
        end
        
        LlamaIndex["LlamaIndex"]
        subgraph "LlamaIndex Components"
            LIIndexes["Indexes"]
            LIRetrieval["Retrieval"]
            LIQuery["Query Engine"]
            LIAgent["Agent"]
        end
        
        OpenWebUI["open-webui"]
        subgraph "OpenWebUI Features"
            UIChat["Chat Interface"]
            UIRAG["RAG System"]
            UIFiles["Document Management"]
        end
        
        LazyLLM["LazyLLM"]
        subgraph "LazyLLM Components"
            LLTrainable["TrainableModule"]
            LLWeb["WebModule"]
            LLPipeline["Pipeline"]
            LLRetriever["Retriever"]
        end
    end
    
    subgraph "End Applications"
        ChatApp["Chat Applications"]
        RAGApp["Retrieval-Augmented Generation"]
        AgentApp["Agent Applications"]
        CustomApp["Custom Applications"]
    end
    
    InternLM --> LMDeploy
    InternLM --> vLLM
    InternLM --> Ollama
    
    LMDeploy --> Langchain
    vLLM --> Langchain
    Ollama --> Langchain
    
    Langchain --> LCChains
    Langchain --> LCAgents
    Langchain --> LCRetrieval
    Langchain --> LCMemory
    
    Ollama --> LlamaIndex
    
    LlamaIndex --> LIIndexes
    LlamaIndex --> LIRetrieval
    LlamaIndex --> LIQuery
    LlamaIndex --> LIAgent
    
    LMDeploy --> OpenWebUI
    Ollama --> OpenWebUI
    
    OpenWebUI --> UIChat
    OpenWebUI --> UIRAG
    OpenWebUI --> UIFiles
    
    LMDeploy --> LazyLLM
    Ollama --> LazyLLM
    
    LazyLLM --> LLTrainable
    LazyLLM --> LLWeb
    LazyLLM --> LLPipeline
    LazyLLM --> LLRetriever
    
    Langchain --> ChatApp
    Langchain --> RAGApp
    Langchain --> AgentApp
    
    LlamaIndex --> RAGApp
    LlamaIndex --> AgentApp
    
    OpenWebUI --> ChatApp
    OpenWebUI --> RAGApp
    
    LazyLLM --> ChatApp
    LazyLLM --> RAGApp
    LazyLLM --> AgentApp
    LazyLLM --> CustomApp
```

Sources: [ecosystem/README.md:239-337](). [ecosystem/README_zh-CN.md:239-337]()

### Langchain

Langchain is a framework for developing applications powered by large language models. It provides a variety of components for building complex LLM-powered applications.

Example integration with InternLM via OpenAI API compatible service:
```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

llm = ChatOpenAI(
    model_name="a-model",
    openai_api_key="a dummy key",
    openai_api_base='https://0.0.0.0:23333/v1')
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a world class technical documentation writer."),
    ("user", "{input}")
])

chain = prompt | llm

chain.invoke({"input": "how can langsmith help with testing?"})
```

Best practices:
1. Deploy InternLM with LMDeploy, vLLM, or other OpenAI-compatible API servers
2. Configure Langchain to connect to the API endpoint
3. Build your application using Langchain's components

Sources: [ecosystem/README.md:241-267](). [ecosystem/README_zh-CN.md:241-267]()

### LlamaIndex

LlamaIndex is a framework for building context-augmented LLM applications. It provides tools for indexing and retrieving data to enhance LLM responses with external information.

Integration approach:
- Deploy InternLM using Ollama
- Configure LlamaIndex to use the Ollama endpoint
- Build RAG (Retrieval-Augmented Generation) applications with LlamaIndex components

Sources: [ecosystem/README.md:269-276](). [ecosystem/README_zh-CN.md:269-276]()

### open-webui

Open WebUI is an extensible, feature-rich, and user-friendly self-hosted AI platform designed to run completely offline. It supports Ollama services and other OpenAI API compatible services.

Integration workflow:
1. Start an API service with LMDeploy or Ollama
2. Install and start Open WebUI
3. Configure the OpenAI-like services or Ollama services
4. Begin using InternLM models through the web interface

Sources: [ecosystem/README.md:278-284](). [ecosystem/README_zh-CN.md:278-284]()

### LazyLLM

LazyLLM is a framework for building multi-agent LLM applications with high flexibility and ease of use compared to Langchain and LlamaIndex.

Basic usage:
```python
from lazyllm import TrainableModule, WebModule
# Model will be downloaded automatically if you have an internet connection
m = TrainableModule('internlm2_5-7b-chat')
# Launch a chatbot server
WebModule(m).start().wait()
```

Fine-tuning example:
```python
from lazyllm import TrainableModule, WebModule
m = TrainableModule('internlm2-chat-7b').trainset('/path/to/your_data.json').mode('finetune')
WebModule(m).update().wait()
```

RAG application example:
```python
documents = Document(dataset_path='/file/to/yourpath', embed=lazyllm.TrainableModule('bge-large-zh-v1.5'), create_ui=False)
documents.create_node_group(name="sentences", transform=SentenceSplitter, chunk_size=1024, chunk_overlap=100)
with pipeline() as ppl:
    with parallel().sum as ppl.prl:
        prl.retriever1 = Retriever(documents, group_name="sentences", similarity="cosine", topk=3)
        prl.retriever2 = Retriever(documents, "CoarseChunk", "bm25_chinese", 0.003, topk=3)
    ppl.reranker = Reranker("ModuleReranker", model="bge-reranker-large", topk=1) | bind(query=ppl.input)
    ppl.formatter = (lambda nodes, query: dict(context_str="".join([node.get_content() for node in nodes]), query=query)) | bind(query=ppl.input)
    ppl.llm = lazyllm.TrainableModule("internlm2_5-7b-chat").prompt(lazyllm.ChatPrompter(prompt, extro_keys=["context_str"]))
lazyllm.WebModule(ppl, port=23456).start().wait()
```

Sources: [ecosystem/README.md:286-337](). [ecosystem/README_zh-CN.md:286-337]()

## Integration Patterns and Best Practices

When integrating InternLM models into your applications, there are several common patterns and best practices to consider.

### Common Integration Workflows

```mermaid
flowchart LR
    subgraph "Model Selection"
        Select["Select InternLM Model"]
        Download["Download Model"]
    end
    
    subgraph "Deployment Strategy"
        direction TB
        Local["Local Deployment"]
        Server["Server Deployment"]
        Cloud["Cloud Deployment"]
    end
    
    subgraph "Integration Layer"
        API["API Interface"]
        DirectInference["Direct Integration"]
        Framework["Framework Integration"]
    end
    
    subgraph "Application Type"
        ChatBot["Chatbot"]
        RAG["Retrieval-Augmented Generation"]
        Agent["AI Agent"]
        Custom["Custom Application"]
    end
    
    Select --> Download
    Download --> Local
    Download --> Server
    Download --> Cloud
    
    Local --> API
    Local --> DirectInference
    Server --> API
    Cloud --> API
    
    API --> Framework
    DirectInference --> Framework
    
    Framework --> ChatBot
    Framework --> RAG
    Framework --> Agent
    Framework --> Custom
```

Sources: [ecosystem/README.md](). [ecosystem/README_zh-CN.md]()

### Integration Decision Table

This table provides guidance on which tools to choose based on your specific requirements:

| Requirement | Training Tool | Inference Engine | Application Framework |
|-------------|---------------|------------------|------------------------|
| Pre-training | InternEvo | - | - |
| Fine-tuning | XTuner, LLaMA-Factory, Swift | - | - |
| High-throughput server | - | vLLM, LMDeploy | - |
| Low-latency inference | - | LMDeploy, SGLang | - |
| Local deployment | - | Ollama, llama.cpp, llamafile | - |
| Apple hardware | - | mlx | - |
| Simple chatbot | - | Any | Langchain, LazyLLM |
| RAG applications | - | Any | LlamaIndex, Langchain, LazyLLM |
| Multi-agent systems | - | Any | LazyLLM, Langchain |
| Web interface | - | Any | open-webui |

Sources: [ecosystem/README.md](). [ecosystem/README_zh-CN.md]()

### Best Practices

1. **Model Selection**: Choose the appropriate InternLM model size based on your hardware capabilities and performance requirements.

2. **Deployment Strategy**:
   - For high-performance server deployments, use LMDeploy or vLLM
   - For local deployment, use Ollama or llamafile
   - For Apple hardware, use mlx

3. **Application Development**:
   - For rapid prototyping, use LazyLLM
   - For complex RAG applications, consider LlamaIndex or Langchain
   - For web interfaces, use open-webui

4. **Format Conversion**:
   - For maximum compatibility, use the Hugging Face format
   - For efficiency on consumer hardware, convert to GGUF format

Sources: [ecosystem/README.md](). [ecosystem/README_zh-CN.md]()

---

