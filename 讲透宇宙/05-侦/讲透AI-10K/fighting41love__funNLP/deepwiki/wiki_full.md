# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

funNLP is a comprehensive open-source collection of Natural Language Processing (NLP) resources with a primary focus on Chinese NLP and Large Language Models (LLMs). Rather than being a traditional code repository, funNLP serves as a curated index or arsenal of tools, datasets, papers, and frameworks relevant to NLP practitioners. It provides a central hub for discovering and accessing various NLP resources, making it particularly valuable for researchers, developers, and enthusiasts working with Chinese language data.

The repository is organized into two major categories:
1. Large Language Model (LLM) related resources - including models, evaluation tools, frameworks, and applications
2. Traditional NLP resources - covering foundational NLP tools, corpora, and techniques

For more specific information about Large Language Models, see [Large Language Models (LLMs)](#2), or for traditional NLP tools, see [Traditional NLP Resources](#8).

Sources: [README.md:22-30]()

## Repository Structure

funNLP organizes NLP resources into a comprehensive structure that allows users to easily find what they need. The following diagram illustrates the high-level organization of resources in the repository:

```mermaid
graph TD
    funNLP["funNLP Resource Repository"]
    
    funNLP --> LLMResources["LLM Related Resources"]
    funNLP --> BaseNLP["Traditional NLP Resources"]
    
    LLMResources --> ModelEval["Model Evaluation & Comparison"]
    LLMResources --> Resources["LLM Documentation & Papers"]
    LLMResources --> Frameworks["Open Source Frameworks"]
    LLMResources --> Training["Training & Inference"]
    LLMResources --> PromptEng["Prompt Engineering"]
    LLMResources --> DocQA["Document Q&A"]
    LLMResources --> Industry["Industry Applications"]
    LLMResources --> Courses["Course Materials"]
    LLMResources --> Security["LLM Security"]
    LLMResources --> Multimodal["Multimodal LLMs"]
    LLMResources --> Datasets["LLM Datasets"]
    
    BaseNLP --> Corpus["Corpus & Text Data"]
    BaseNLP --> Lexicons["Lexicons & Tokenization"]
    BaseNLP --> PretrainedModels["Pretrained Models"]
    BaseNLP --> Extraction["Information Extraction"]
    BaseNLP --> KnowledgeGraph["Knowledge Graphs"]
    BaseNLP --> TextGen["Text Generation"]
    BaseNLP --> Summarization["Text Summarization"]
    BaseNLP --> QA["Question Answering"]
    BaseNLP --> TextCorrection["Text Correction"]
    BaseNLP --> DocProcessing["Document Processing"]
    BaseNLP --> TextMatching["Text Matching"]
    BaseNLP --> SpeechProcessing["Speech Processing"]
```

*Figure 1: funNLP Repository Structure*

Sources: [README.md:31-39]()

## Key Areas and Components

### LLM Resources

A significant portion of the repository is dedicated to Large Language Models (LLMs), reflecting their growing importance in NLP. The repository includes resources for various aspects of LLMs, from model evaluation and comparison to training techniques and applications.

```mermaid
graph TD
    LLMEco["LLM Ecosystem in funNLP"]
    
    LLMEco --> Models["LLM Models"]
    LLMEco --> Training["Training & Fine-tuning"]
    LLMEco --> Evaluation["Evaluation & Benchmarking"]
    LLMEco --> Applications["Applications"]
    LLMEco --> Tools["Development Tools"]
    
    Models --> OpenLLMs["Open LLMs"]
    Models --> ChatGLM["ChatGLM"]
    Models --> LLaMA["LLaMA-based"]
    Models --> MOSS["MOSS"]
    
    LLaMA --> ChineseLLaMA["Chinese-LLaMA"]
    LLaMA --> Alpaca["Alpaca"]
    LLaMA --> Vicuna["Vicuna"]
    LLaMA --> LLaMAAdapter["LLaMA-Adapter"]
    
    Training --> DeepSpeed["DeepSpeed Chat"]
    Training --> QLoRA["QLoRA"]
    Training --> LLMTune["LLMTune"]
    Training --> PEFT["PEFT Methods"]
    
    Evaluation --> CEval["C-Eval"]
    Evaluation --> OpenCompass["OpenCompass"]
    
    Applications --> DocQA["Document Q&A"]
    Applications --> MedicalLLMs["Medical LLMs"]
    Applications --> LegalLLMs["Legal LLMs"]
    
    Tools --> Langchain["Langchain"]
    Tools --> LlamaIndex["LlamaIndex"]
    Tools --> PromptEng["Prompt Engineering"]
```

*Figure 2: LLM Ecosystem in funNLP*

Sources: [README.md:128-139](), [README.md:140-152](), [README.md:176-206](), [README.md:207-237]()

### Document Q&A Systems

The repository includes resources for document question-answering systems, which leverage LLMs to answer questions based on document content. These systems typically involve document processing, embedding generation, vector storage, and LLM-based question answering.

```mermaid
graph LR
    User["User"] --> |"Query"| Interface["Interface/UI"]
    Interface --> |"Process Query"| LLM["Large Language Model"]
    
    Document[(Documents)] --> |"Extract Text"| Processor["Document Processor"]
    Processor --> |"Generate Embeddings"| VectorDB[(Vector Database)]
    
    LLM <--> |"Retrieve Context"| VectorDB
    LLM --> |"Generate Answer"| Interface
    Interface --> |"Present Answer"| User
    
    subgraph "Popular Document Q&A Systems"
        privateGPT["privateGPT"]
        DocsGPT["DocsGPT"]
        documentAI["document.ai"]
        chatWeb["chatWeb"]
        docChatbot["doc-chatbot"]
    end
```

*Figure 3: Document Q&A Architecture*

Sources: [README.md:254-267]()

### Multimodal LLMs

funNLP also covers multimodal LLMs that can process multiple types of data beyond text, such as images, audio, and speech.

```mermaid
graph TD
    MultimodalLLM["Multimodal LLM Resources"]
    
    MultimodalLLM --> TextToImage["Text-to-Image"]
    MultimodalLLM --> TextToSpeech["Text-to-Speech"]
    MultimodalLLM --> SpeechToText["Speech-to-Text"]
    MultimodalLLM --> VisualQA["Visual Question Answering"]
    
    TextToImage --> DeepFloydIF["DeepFloyd IF"]
    TextToImage --> StableDiffusion["Stable Diffusion"]
    TextToImage --> PromptGen["text2image-prompt-generator"]
    
    TextToSpeech --> BARK["BARK"]
    
    SpeechToText --> Whisper["whisper"]
    SpeechToText --> AudioGPT["AudioGPT"]
    
    VisualQA --> VisualGLM["VisualGLM-6B"]
    VisualQA --> MultiModalGPT["Multi-modal GPT"]
```

*Figure 4: Multimodal LLM Resources*

Sources: [README.md:309-324]()

### Traditional NLP Resources

In addition to LLM-related resources, funNLP maintains an extensive collection of traditional NLP resources. These include:

| Category | Description | Examples |
|----------|-------------|----------|
| Corpus & Text Data | Text corpora and datasets for NLP | Chinese conversational data, rumor datasets, QA datasets |
| Lexicons & Tokenization | Word segmentation and lexical analysis | Chinese word vectors, sentiment lexicons, name entity libraries |
| Information Extraction | Tools for extracting structured information | Named entity recognition, relation extraction, event extraction |
| Knowledge Graphs | Resources for building and using knowledge graphs | Medical knowledge graphs, person relationship graphs, AmpliGraph |
| Text Generation | Tools for generating text content | Texar, automatic couplet generation, template-based generation |
| Text Summarization | Automatic summarization tools | TextRank, BERT-based extractive summarization |
| Speech Processing | Tools for speech recognition and synthesis | ASR datasets, speech emotion analysis, text-to-speech |

Sources: [README.md:340-394](), [README.md:396-444](), [README.md:484-511](), [README.md:515-553](), [README.md:554-577](), [README.md:579-589](), [README.md:646-676]()

## Repository Usage

The funNLP repository is primarily a collection of links and resources rather than a standalone software package. Users typically:

1. Browse the repository to find resources relevant to their NLP tasks
2. Follow links to access specific tools, datasets, or frameworks
3. Use the resources according to their individual documentation

The organization of the repository makes it easy to discover resources for specific NLP tasks or domains. For detailed information about specific areas, refer to the corresponding wiki pages listed in the table of contents.

## Current Focus and Development

The repository has a strong current focus on LLM-related resources, particularly those relevant to Chinese language processing. This reflects the rapid development and growing importance of LLM technologies in the NLP field. The repository is actively maintained and regularly updated with new resources.

Key areas of ongoing development include:

- LLM model evaluation and comparison
- Open-source LLM frameworks and implementations
- Chinese-specific LLM resources
- Domain-specific LLM applications (medical, legal, etc.)
- Multimodal language models
- Training and fine-tuning techniques for LLMs

Sources: [README.md:128-173](), [README.md:176-206](), [README.md:207-237](), [README.md:268-286](), [README.md:309-324]()

## Conclusion

funNLP serves as a comprehensive index of NLP resources with a special focus on Chinese NLP and Large Language Models. It provides a valuable starting point for researchers, developers, and enthusiasts looking for tools, datasets, papers, and frameworks in the NLP field. The repository's organization makes it easy to navigate and discover resources for specific NLP tasks or domains.

---

# Page: Large Language Models (LLMs)

# Large Language Models (LLMs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This document provides an overview of Large Language Models (LLMs) resources contained within the funNLP repository. It covers the ecosystem of LLM models, frameworks, training methodologies, evaluation tools, and applications. This page serves as a gateway to more specific LLM topics that are covered in detail in child pages, including LLM Models and Frameworks [2.1], Training and Fine-tuning [2.2], Prompt Engineering [2.3], and Evaluation and Benchmarking [2.4]. For information about specific applications like Document Q&A systems or Multimodal capabilities, see their dedicated pages [3] and [4] respectively.

Sources: [README.md:127-139]()

## The LLM Landscape in funNLP

The funNLP repository contains an extensive collection of resources related to Large Language Models, organized into several categories. These resources include model comparisons, documentation, frameworks, training approaches, and applications focused on both general and Chinese-specific use cases.

```mermaid
graph TD
    LLM["Large Language Models (LLMs)"]
    
    LLM --> Evaluation["Model Evaluation & Comparison"]
    LLM --> Resources["Documentation & Papers"]
    LLM --> Frameworks["Open Source Frameworks"]
    LLM --> Training["Training & Inference"]
    LLM --> PromptEng["Prompt Engineering"]
    LLM --> Applications["Applications"]
    LLM --> Courses["Course Materials"]
    LLM --> Security["LLM Security"]
    
    Applications --> DocQA["Document Q&A"]
    Applications --> Industry["Industry Applications"]
    Applications --> Multimodal["Multimodal Capabilities"]
    
    Training --> Techniques["Efficient Training Techniques"]
    Training --> LowResource["Low-resource Approaches"]
    Training --> Inference["Inference Optimization"]
    
    Frameworks --> OpenLLMs["Open LLMs"]
    Frameworks --> ChineseModels["Chinese LLM Models"]
    Frameworks --> Adapter["Adapter Approaches"]
    
    Resources --> Datasets["Training Datasets"]
    Resources --> Benchmarks["Benchmarking Tools"]
    Resources --> Papers["Research Papers"]
```

**Figure 1: LLM Resources Organization in funNLP Repository**

Sources: [README.md:127-139](), [README.md:139-175]()

## Key LLM Models and Frameworks

The repository contains resources for numerous open-source LLM models and frameworks, with particular focus on models that support Chinese language capabilities. The ecosystem is primarily built around several foundational models with various fine-tuned derivatives.

```mermaid
graph LR
    BaseModels["Base Models"] --> LLaMA["LLaMA Models"]
    BaseModels --> ChatGLM["ChatGLM Models"]
    BaseModels --> MOSS["MOSS"]
    BaseModels --> Others["Other Base Models"]
    
    LLaMA --> ChineseLLaMA["Chinese-LLaMA"]
    LLaMA --> Alpaca["Alpaca"]
    LLaMA --> Vicuna["Vicuna"]
    LLaMA --> LLaMAAdapter["LLaMA-Adapter"]
    LLaMA --> ChineseAlpaca["Chinese-Alpaca"]
    
    ChatGLM --> ChatGLM6B["ChatGLM-6B"]
    ChatGLM --> ChatGLM6BSlim["ChatGLM-6B-Slim"]
    ChatGLM --> VisualGLM["VisualGLM-6B"]
    
    Others --> Baize["Baize"]
    Others --> Panda["Panda LM"]
    Others --> Cerebras["Cerebras-GPT"]
    Others --> OpenBuddy["OpenBuddy"]
    Others --> Dromedary["Dromedary"]
    
    FrameWorks["Frameworks"] --> LangChain["LangChain"]
    FrameWorks --> LlamaIndex["LlamaIndex"]
    FrameWorks --> Guidance["Guidance"]
    FrameWorks --> DeepSpeed["DeepSpeed"]
```

**Figure 2: LLM Models and Frameworks Hierarchy**

The repository includes resources for several significant model families:

1. **LLaMA-based Models**: Meta's LLaMA serves as a foundation for numerous derivative models, including:
   - Chinese-LLaMA/Alpaca: Chinese language adaptations 
   - Alpaca: Instruction-tuned derivatives
   - Vicuna: Fine-tuned conversational models
   - LLaMA-Adapter: Parameter-efficient adaptation approaches

2. **ChatGLM Family**: Developed by Tsinghua University, offering Chinese-oriented models:
   - ChatGLM-6B: Base model with 6B parameters
   - ChatGLM-6B-Slim: Optimized version with reduced token vocabulary
   - VisualGLM-6B: Multimodal extension with visual capabilities

3. **MOSS**: Open-source conversational language model developed by Fudan University

4. **Other Significant Models**:
   - Baize: Self-chat data tuned conversational model
   - Panda LM: Chinese domain continuous pre-training model
   - OpenBuddy: Multilingual assistant model
   - Dromedary: Self-aligned language model

Sources: [README.md:177-206]()

## Training and Fine-tuning Approaches

The repository documents numerous approaches for training and fine-tuning LLMs, with particular focus on efficient methods suitable for resource-constrained environments.

```mermaid
flowchart TD
    Training["LLM Training & Fine-tuning"]
    
    Training --> Efficient["Efficient Fine-tuning"]
    Training --> Data["Data Preparation"]
    Training --> Frameworks["Training Frameworks"]
    
    Efficient --> LoRA["Low-Rank Adaptation (LoRA)"]
    Efficient --> QLoRA["Quantized LoRA"]
    Efficient --> PEFT["Parameter-Efficient Fine-Tuning"]
    
    LoRA --> ChineseVicuna["Chinese-Vicuna"]
    QLoRA --> ChineseGuanaco["Chinese-Guanaco"]
    
    Data --> InstructData["Instruction Data"]
    Data --> Datasets["Large-scale Datasets"]
    
    Frameworks --> DeepSpeedChat["DeepSpeed Chat"]
    Frameworks --> LLMTune["LLMTune"]
    Frameworks --> LMFlow["LMFlow"]
    
    DeepSpeedChat --> RLHF["RLHF Training"]
```

**Figure 3: LLM Training and Fine-tuning Approaches**

Key training and fine-tuning approaches include:

1. **Efficient Fine-tuning Methods**:
   - **LoRA (Low-Rank Adaptation)**: Parameter-efficient fine-tuning technique that significantly reduces memory requirements
   - **QLoRA**: Quantized version of LoRA enabling fine-tuning of large models on consumer hardware
   - **PEFT**: Collection of parameter-efficient fine-tuning methods

2. **Training Frameworks**:
   - **DeepSpeed Chat**: One-click RLHF (Reinforcement Learning from Human Feedback) training system
   - **LLMTune**: Framework for fine-tuning 65B+ models on consumer-grade GPUs
   - **LMFlow**: Extensible toolkit for fine-tuning language models

3. **Chinese-specific Training Resources**:
   - **Chinese-Guanaco**: Low-resource quantization training approach
   - **Chinese-Vicuna**: Chinese adaptation using LoRA approaches
   - **InstructGLM**: Fine-tuning approach for ChatGLM-6B with instruction datasets

Sources: [README.md:207-238]()

## Evaluation and Benchmarking

The repository includes several tools and benchmarks for evaluating LLM performance, with particular focus on Chinese language capabilities.

```mermaid
graph TD
    Eval["LLM Evaluation & Benchmarking"]
    
    Eval --> Frameworks["Evaluation Frameworks"]
    Eval --> Methods["Evaluation Methods"]
    Eval --> Metrics["Evaluation Metrics"]
    
    Frameworks --> OpenCompass["OpenCompass"]
    Frameworks --> CEval["C-Eval"]
    Frameworks --> ChatbotArena["Chatbot Arena"]
    Frameworks --> ChatALL["ChatALL"]
    
    Methods --> ZeroShot["Zero-shot Evaluation"]
    Methods --> FewShot["Few-shot Evaluation"]
    Methods --> CoT["Chain-of-Thought Evaluation"]
    
    Metrics --> BLEU["BLEU"]
    Metrics --> Perplexity["Perplexity"]
    Metrics --> ELO["ELO Rating"]
    Metrics --> ROUGE["ROUGE"]
```

**Figure 4: LLM Evaluation and Benchmarking Framework**

Key evaluation and benchmarking tools include:

1. **Evaluation Frameworks**:
   - **OpenCompass**: Comprehensive evaluation framework from Shanghai AI Lab that supports LLM and multimodal model testing
   - **C-Eval**: Chinese evaluation suite with 13,948 multiple-choice questions spanning 52 subjects
   - **Chatbot Arena**: Benchmark platform using Elo rating system for head-to-head model comparisons
   - **ChatALL**: Tool for simultaneous interaction with multiple chatbots for comparison

2. **Chinese-specific Evaluation Resources**:
   - **GAOKAO-Bench**: Framework for evaluating language understanding using Chinese college entrance examination questions

3. **Evaluation Methods**:
   - Zero-shot, few-shot, and chain-of-thought evaluation approaches
   - Cross-lingual evaluation techniques
   - Domain-specific evaluation methodologies

Sources: [README.md:132-139]()

## Prompt Engineering

The repository contains extensive resources on prompt engineering techniques to effectively guide LLM behavior. For a comprehensive treatment of this topic, see the dedicated Prompt Engineering page [2.3].

Key prompt engineering resources include:

1. **Learning Resources**:
   - Prompt engineering guides and tutorials
   - Strategies for effective prompt design

2. **Prompt Collections**:
   - Curated collections of effective prompts for different tasks
   - OpenPrompt: Open platform for sharing prompts

3. **Prompt Tools**:
   - Tools for automating prompt generation and optimization

Sources: [README.md:238-251]()

## LLM Applications

The repository documents various applications of LLMs across different domains. These applications showcase the versatility and potential impact of LLMs in real-world scenarios.

```mermaid
graph TD
    Apps["LLM Applications"]
    
    Apps --> DocQA["Document Q&A"]
    Apps --> Domain["Domain-specific LLMs"]
    Apps --> Tools["Development Tools"]
    Apps --> Code["Code Generation"]
    
    DocQA --> PrivateGPT["privateGPT"]
    DocQA --> DocsGPT["DocsGPT"]
    DocQA --> DocumentAI["document.ai"]
    DocQA --> ChatWeb["chatWeb"]
    
    Domain --> Medical["Medical LLMs"]
    Domain --> Legal["Legal LLMs"]
    Domain --> Financial["Financial LLMs"]
    
    Medical --> MedicalGPT["MedicalGPT-zh"]
    Medical --> HuaTuo["HuaTuo (华驼)"]
    Medical --> ChatDoctor["ChatDoctor"]
    
    Legal --> LaWGPT["LaWGPT"]
    
    Tools --> DB_GPT["DB-GPT"]
    Tools --> Wenda["闻达"]
    
    Code --> CodeGPT["CodeGPT"]
    Code --> StarCoder["StarCoder"]
```

**Figure 5: LLM Applications in Different Domains**

Major application categories include:

1. **Document Q&A Systems**: See dedicated page [3] for details
   - **privateGPT**: Privacy-focused document Q&A system for offline use
   - **DocsGPT**: Document retrieval and question answering tool
   - **document.ai**: General local knowledge base solution using vector databases

2. **Domain-specific LLMs**:
   - **Medical**: MedicalGPT-zh, HuaTuo (华驼), ChatDoctor
   - **Legal**: LaWGPT
   - **Financial**: Financial sentiment analysis tools

3. **Development Tools**:
   - **DB-GPT**: Database interaction through natural language
   - **闻达 (Wenda)**: Large language model calling platform

4. **Code Generation**:
   - **CodeGPT**: Code generation and explanation tools
   - **StarCoder**: Programming language generation model

Sources: [README.md:253-285](), [README.md:288-298]()

## LLM Resources

The repository provides a wealth of resources for those interested in learning about, developing with, or researching LLMs.

Key resource categories include:

1. **Research Papers and Surveys**:
   - Comprehensive LLM surveys in both English and Chinese
   - Research papers on specific aspects of LLMs

2. **Educational Materials**:
   - Course materials on LLMs and their applications
   - Tutorials on LLM development and fine-tuning

3. **Tools and Libraries**:
   - Libraries for working with LLMs (LangChain, Hugging Face Transformers, etc.)
   - Tools for optimizing and deploying LLMs

4. **Datasets**:
   - Pre-training datasets (RedPajama, MMC4, etc.)
   - Fine-tuning datasets (instruction datasets, conversation datasets)

5. **Security Resources**:
   - Research on LLM security and vulnerabilities
   - Tools for testing and improving LLM safety

Sources: [README.md:142-174](), [README.md:300-307](), [README.md:326-336]()

## Conclusion

Large Language Models represent a significant portion of the funNLP repository's resources, reflecting their growing importance in the NLP field. The repository provides comprehensive coverage of LLM models, frameworks, training approaches, evaluation methodologies, and applications, with particular emphasis on Chinese language capabilities.

For more detailed information on specific aspects of LLMs, please refer to the dedicated pages on LLM Models and Frameworks [2.1], Training and Fine-tuning [2.2], Prompt Engineering [2.3], and Evaluation and Benchmarking [2.4].

---

# Page: LLM Models and Frameworks

# LLM Models and Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Large Language Model (LLM) resources available in the funNLP repository, including open-source models and frameworks that enable developers to build applications with LLM capabilities. This page focuses on the models themselves and the frameworks used to work with them. For information about training and fine-tuning these models, see [LLM Training and Fine-tuning](#2.2). For prompt engineering techniques, see [Prompt Engineering](#2.3). For evaluation methodologies, see [LLM Evaluation and Benchmarking](#2.4).

## LLM Ecosystem Overview

The LLM landscape has evolved rapidly, with both closed-source commercial models (like OpenAI's GPT series) and an increasingly robust ecosystem of open-source alternatives. The funNLP repository tracks various open-source LLM implementations with a particular focus on Chinese language capabilities.

```mermaid
graph TD
    subgraph "LLM Ecosystem"
        LLMModels["Open Source LLM Models"]
        Frameworks["LLM Frameworks"]
        Tools["Integration Tools"]
    end

    LLMModels --> BaseLLMs["Base LLMs"]
    LLMModels --> InstructLLMs["Instruction-tuned LLMs"]
    LLMModels --> DomainLLMs["Domain-specific LLMs"]
    
    BaseLLMs --> LLaMA["LLaMA Family"]
    BaseLLMs --> GLM["GLM Family"]
    BaseLLMs --> MOSS["MOSS"]
    BaseLLMs --> Others["Other Base Models"]
    
    InstructLLMs --> Alpaca["Alpaca"]
    InstructLLMs --> Vicuna["Vicuna"]
    InstructLLMs --> ChatGLM["ChatGLM"]
    InstructLLMs --> ChineseAlpaca["Chinese-Alpaca"]
    
    Frameworks --> Transformers["Transformers"]
    Frameworks --> DeepSpeed["DeepSpeed"]
    Frameworks --> PEFT["PEFT Methods"]
    
    Tools --> LangChain["LangChain"]
    Tools --> LlamaIndex["LlamaIndex"]
    Tools --> Guidance["Guidance"]
```

Sources: [README.md:177-205]()

## Open Source LLM Models

Open source LLMs have democratized access to powerful language models, enabling researchers and developers to build applications without relying on proprietary APIs. The table below summarizes key open source LLM models tracked in the funNLP repository:

| Model | Parameters | Languages | Description |
|-------|------------|-----------|-------------|
| LLaMA | 7B, 13B, 33B, 65B | Primarily English | Meta's foundation model, basis for many derivatives |
| ChatGLM | 6B | Chinese, English | Bilingual chat model developed by THUDM |
| MOSS | 16B | Chinese, English | Conversational language model with plugin support |
| Chinese-LLaMA | 7B, 13B | Chinese, English | LLaMA adapted for Chinese language |
| Alpaca | 7B, 13B | English | Stanford's instruction-tuned version of LLaMA |
| Chinese-Alpaca | 7B, 13B | Chinese | Chinese adaptation of Alpaca |
| Vicuna | 7B, 13B | English | Fine-tuned LLaMA with better instruction following |
| Baize | Various | Chinese, English | Chat model trained on self-dialogue data |
| Bloom | 176B | Multilingual | Large multilingual language model |
| Cerebras-GPT | 13B | English | Apache 2.0 licensed language model |
| MPT | 7B | English | MosaicML's permissively licensed models |
| Panda | Various | Chinese | Chinese domain continuous pre-training on LLaMA |
| WizardLM | 7B | English | Instruction-following model with complex instruction tuning |

Sources: [README.md:177-202](), [README.md:142-152]()

### LLaMA Model Family

The LLaMA model family represents one of the most important developments in open-source LLMs, serving as the foundation for numerous derivative models.

```mermaid
graph TD
    LLaMA["LLaMA Base Models"]
    LLaMA --> LLaMA7B["LLaMA-7B"]
    LLaMA --> LLaMA13B["LLaMA-13B"]
    LLaMA --> LLaMA33B["LLaMA-33B"]
    LLaMA --> LLaMA65B["LLaMA-65B"]
    
    subgraph "Instruction-tuned Variants"
        Alpaca["Alpaca"]
        Vicuna["Vicuna"]
        LLaMA_Adapter["LLaMA-Adapter"]
    end
    
    subgraph "Chinese Adaptations"
        Chinese_LLaMA["Chinese-LLaMA"]
        Chinese_Alpaca["Chinese-Alpaca"]
        Chinese_Vicuna["Chinese-Vicuna"]
        ChineseGuanaco["Chinese-Guanaco"]
        Chinese_ChatLLaMA["Chinese-ChatLLaMA"]
    end
    
    LLaMA --> Alpaca
    LLaMA --> Vicuna
    LLaMA --> LLaMA_Adapter
    
    LLaMA --> Chinese_LLaMA
    Chinese_LLaMA --> Chinese_Alpaca
    LLaMA --> Chinese_Vicuna
    LLaMA --> ChineseGuanaco
    LLaMA --> Chinese_ChatLLaMA
```

Sources: [README.md:227-231](), [README.md:200-202]()

### Chinese-Focused LLMs

Several models in the funNLP repository are specifically designed or adapted for Chinese language capabilities:

| Model | Base | Characteristics |
|-------|------|-----------------|
| ChatGLM-6B | GLM | Bilingual dialogue model with 6B parameters |
| MOSS | Original | Open-source dialogue model supporting Chinese, English and multiple plugins |
| Chinese-LLaMA | LLaMA | Chinese adaptation of LLaMA with extended vocabulary |
| Chinese-Alpaca | LLaMA+Alpaca | Instruction-tuned Chinese model |
| Panda | LLaMA | Continuous pre-training on Chinese domain |
| Chinese-ChatLLaMA | LLaMA | Multi-language support including simplified/traditional Chinese |
| LaWGPT | Various | Domain-specific model for Chinese legal knowledge |
| MedicalGPT-zh | Various | Domain-specific for Chinese medical knowledge |

Sources: [README.md:181-191](), [README.md:284-285]()

## LLM Frameworks and Tools

The LLM ecosystem includes not just models but also frameworks and tools that facilitate working with these models.

```mermaid
flowchart TD
    subgraph "LLM Development Framework Stack"
        Models["LLM Base Models"]
        Adaptations["Adaptation Methods"]
        Frameworks["High-level Frameworks"]
        Applications["Application Integration"]
    end
    
    Models --> Adaptations
    Adaptations --> Frameworks
    Frameworks --> Applications
    
    Models --> Transformers["Transformers Library"]
    
    Adaptations --> LORA["LoRA/QLoRA"]
    Adaptations --> PEFT["PEFT Methods"]
    Adaptations --> Quantization["Quantization"]
    
    Frameworks --> LangChain["LangChain"]
    Frameworks --> LlamaIndex["LlamaIndex"]
    Frameworks --> DeepSpeed["DeepSpeed Chat"]
    Frameworks --> Guidance["Guidance"]
    
    Applications --> DocQA["Document QA"]
    Applications --> ChatWeb["Web Chatbots"]
    Applications --> AgentSystems["Agent Systems"]
```

Sources: [README.md:203-206](), [README.md:257-266]()

### Core Frameworks

Several key frameworks form the foundation of working with LLMs:

1. **Transformers** - Hugging Face's library providing access to state-of-the-art pre-trained models
2. **DeepSpeed Chat** - Microsoft's framework for efficient RLHF training of chat models
3. **LLMTune** - Framework for fine-tuning large 65B+ models on consumer-grade GPUs
4. **PEFT (Parameter-Efficient Fine-Tuning)** - Methods for efficiently adapting large models

### Integration Frameworks

Higher-level frameworks that simplify building applications with LLMs:

| Framework | Description | Key Features |
|-----------|-------------|--------------|
| LangChain | Framework for creating applications with LLMs | Context-aware chains, tool integration, agents |
| LlamaIndex | Data framework for LLM applications | Document indexing, knowledge retrieval |
| Guidance | Control system for modern language models | Interleaving generation, prompting, and control |
| FastChat | Training and serving system for chat models | Multi-model serving, evaluation tools |

Sources: [README.md:202-204]()

## Model Selection Considerations

When selecting an LLM model for a specific application, several factors should be considered:

1. **Language Support** - Whether the model supports the target languages (especially for Chinese)
2. **Model Size** - Available computing resources vs. model quality
3. **License** - Commercial use permissions vary by model
4. **Domain Adaptation** - Some models are fine-tuned for specific domains (medical, legal, etc.)
5. **Instruction Following** - Some models are better at following specific instructions

### Parameter Size Comparison

```mermaid
graph LR
    subgraph "Common Model Sizes"
        direction TB
        A["7B"] --> B["13B"] --> C["33B"] --> D["65B"]
        style A fill:#f9f9f9,stroke:#333
        style B fill:#f9f9f9,stroke:#333
        style C fill:#f9f9f9,stroke:#333
        style D fill:#f9f9f9,stroke:#333
    end
    
    subgraph "Hardware Requirements"
        direction TB
        E["Consumer GPU (8-16GB)"] --- A
        F["High-end GPU (24-40GB)"] --- B
        G["Multi-GPU Setup"] --- C
        H["Specialized Hardware"] --- D
        style E fill:#f9f9f9,stroke:#333
        style F fill:#f9f9f9,stroke:#333
        style G fill:#f9f9f9,stroke:#333
        style H fill:#f9f9f9,stroke:#333
    end
```

Sources: [README.md:212-217]()

## Efficient Inference Techniques

To deploy large language models on limited hardware, several techniques have been developed:

1. **Quantization** - Reducing the precision of model weights (e.g., INT8, INT4)
2. **LoRA (Low-Rank Adaptation)** - Efficient fine-tuning by adding low-rank matrices
3. **QLoRA** - Quantized LoRA, allowing fine-tuning of 65B parameter models on consumer GPUs
4. **Efficient Serving** - Techniques like vLLM or FlexGen for optimized inference

These techniques make it possible to run relatively large models on consumer hardware with reasonable performance.

Sources: [README.md:210-225]()

## Common Deployment Architectures

The deployment of LLMs typically follows certain architectural patterns depending on the use case.

```mermaid
graph TD
    User["User"] --> Interface["Interface Layer"]
    Interface --> ModelAccess["Model Access Layer"]
    Interface --> Tools["Tool Integration"]
    ModelAccess --> LocalModels["Local Models"]
    ModelAccess --> RemoteAPIs["Remote APIs"]
    
    subgraph "Local Models"
        FullModels["Full-size Models"]
        QuantizedModels["Quantized Models"]
        AdapterModels["Adapter-based Models"]
    end
    
    subgraph "Tools"
        VectorDB["Vector Databases"]
        ContextRetrieval["Context Retrieval"]
        ExternalAPIs["External APIs"]
    end
    
    LocalModels -.-> MemoryReq["Memory Requirements"]
    MemoryReq --> HighMem["High Memory (65B full)"]
    MemoryReq --> MediumMem["Medium Memory (Quantized)"]
    MemoryReq --> LowMem["Low Memory (LoRA/QLoRA)"]
    
    Tools --> ExtendedCapabilities["Extended Capabilities"]
```

Sources: [README.md:256-267]()

## Specialized Frameworks for Chinese LLMs

Several frameworks in the repository are specifically tailored for working with Chinese language models:

1. **Chinese-LLaMA-Alpaca** - Framework for deploying Chinese LLaMA and Alpaca models
2. **ChatGLM-Efficient-Tuning** - Tools for efficient fine-tuning of ChatGLM models
3. **Chinese-Vicuna** - Low-resource Chinese adaptation of LLaMA using LoRA
4. **InstructGLM** - Framework for instruction fine-tuning of ChatGLM models
5. **LangChain-ChatGLM-Webui** - Web interface for ChatGLM integration with knowledge bases

Sources: [README.md:227-231](), [README.md:284-285]()

## Resources and Ecosystem Support

The funNLP repository provides additional resources to support working with LLMs:

1. **Model evaluations and benchmarks** - Comparisons of model performance (Chatbot Arena, C-Eval)
2. **Paper collections** - Research papers related to LLMs and their capabilities
3. **Technical reports** - Detailed technical information about model architecture and performance
4. **Training datasets** - Data resources for further fine-tuning models
5. **Community tools** - Utilities for model deployment and application development

Sources: [README.md:132-139](), [README.md:327-336]()

## Conclusion

The landscape of LLM models and frameworks is diverse and rapidly evolving. The funNLP repository tracks many open-source alternatives to commercial models, with special attention to models with Chinese language capabilities. By leveraging these models and frameworks, developers can build sophisticated natural language applications across various domains.

---

# Page: LLM Training and Fine-tuning

# LLM Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



This document provides an overview of the resources available for training, fine-tuning, and optimizing Large Language Models (LLMs) in the funNLP repository. It focuses on efficient training methods, approaches for resource-constrained environments, and techniques to adapt pre-trained models for specific tasks. For information about LLM models and frameworks, see [LLM Models and Frameworks](#2.1), and for evaluation techniques, see [LLM Evaluation and Benchmarking](#2.4).

## Overview of LLM Training and Fine-tuning

Large Language Models (LLMs) have revolutionized natural language processing with their impressive capabilities, but training and fine-tuning these models presents significant challenges due to their size and computational requirements. This section covers various approaches to training and optimizing LLMs, with a particular focus on parameter-efficient methods that make it possible to fine-tune models even with limited computational resources.

```mermaid
flowchart TD
    subgraph "LLM Training & Fine-tuning Approaches"
        direction LR
        A["Base Model Selection"] --> B["Fine-tuning Method Selection"]
        B --> C1["Full Fine-tuning"]
        B --> C2["Parameter-Efficient Fine-tuning"]
        C1 --> D1["DeepSpeed Chat/RLHF"]
        C2 --> D2["LoRA/QLoRA"]
        C2 --> D3["LLMTune"]
        A --> E["Training Data Preparation"]
        E --> F["Instruction-tuning Data"]
        E --> G["Domain-specific Data"]
        F --> C1
        F --> C2
        G --> C1
        G --> C2
    end
```

Sources: [README.md:207-236]()

## Parameter-Efficient Fine-tuning Methods

Parameter-efficient fine-tuning methods allow adaptation of large models with significantly reduced computational resources by updating only a small subset of parameters while keeping most of the pre-trained model frozen.

### LoRA and QLoRA

Low-Rank Adaptation (LoRA) and its quantized variant QLoRA are among the most popular parameter-efficient fine-tuning techniques. QLoRA is particularly notable for its ability to fine-tune models with up to 65B parameters on a single consumer-grade GPU with 48GB of memory.

```mermaid
flowchart LR
    subgraph "QLoRA Fine-tuning Process"
        A["Base LLM Model"] --> B["4-bit Quantization"]
        B --> C["Freeze Quantized Model"]
        C --> D["Add Low-Rank Adapters (LoRA)"]
        D --> E["Backpropagate Through LoRA Only"]
        E --> F["Fine-tuned Model"]
    end
```

Notable implementations include:

- **QLoRA (Guanaco)**: Enables fine-tuning of 65B parameter models on a single 48GB GPU while maintaining full 16-bit performance.
- **Chinese-Guanaco**: A Chinese-specific low-resource quantized training and deployment solution.
- **Alpaca-LoRA**: Reproduction of Stanford's Alpaca results using LoRA on consumer hardware.

Sources: [README.md:210-211](), [README.md:227-231]()

## Full Fine-tuning Approaches

For organizations with access to substantial computational resources, full fine-tuning approaches offer maximum flexibility and performance.

### DeepSpeed Chat and RLHF Training

DeepSpeed Chat provides a one-click RLHF (Reinforcement Learning from Human Feedback) training experience, simplifying the complex process of training LLMs with human preference data.

```mermaid
flowchart TD
    subgraph "RLHF Training Pipeline with DeepSpeed"
        A["Base LLM Model"] --> B["Supervised Fine-tuning (SFT)"]
        B --> C["Train Reward Model"]
        C --> D["RLHF Training"]
        D --> E["Final Model"]
        F["Human Preference Dataset"] --> C
        G["Instruction Dataset"] --> B
    end
```

RLHF has become an essential technique in training modern LLMs to align with human values and produce more helpful, harmless, and honest responses.

Sources: [README.md:212](), [README.md:216]()

## Low-Resource Training Solutions

A significant focus in the repository is on enabling LLM fine-tuning in resource-constrained environments, making this technology more accessible to researchers and developers without access to enterprise-grade computing infrastructure.

### Tools and Approaches

- **LLMTune**: Enables 4-bit fine-tuning of large models (65B+) on consumer-grade GPUs, implementing LoRA and GPTQ algorithms for compression and quantization.
- **ChatGLM-Efficient-Tuning**: PEFT-based efficient fine-tuning for ChatGLM models.
- **InstructGLM**: Based on ChatGLM-6B+LoRA, with multi-card fine-tuning support via DeepSpeed, offering 8-9x speedup compared to single-card training.
- **LlamaChat**: Mac-based chatbot utilizing LLaMa models.

```mermaid
flowchart LR
    subgraph "Resource Requirements Comparison"
        direction TB
        A["Full Fine-tuning"] -->|"High GPU Memory (80GB+)"| D["High Cost"]
        B["LoRA Fine-tuning"] -->|"Medium GPU Memory (24GB+)"| E["Medium Cost"]
        C["QLoRA Fine-tuning"] -->|"Low GPU Memory (8GB+)"| F["Low Cost"]
    end
```

Sources: [README.md:213-217](), [README.md:221-225]()

## Chinese-Specific Solutions

The repository includes several solutions specifically focused on Chinese language model adaptation:

- **Chinese-LLaMA-Alpaca**: Chinese LLaMA & Alpaca models pre-trained on Chinese text data, with support for local deployment on personal computers.
- **Chinese-Vicuna**: A Chinese low-resource LLaMa+LoRA solution.
- **Chinese-Guanaco**: Chinese low-resource quantized training/deployment approach.

These resources make it possible to create high-quality Chinese language models without the massive computational resources typically required for training LLMs from scratch.

Sources: [README.md:210-211](), [README.md:227-230]()

## Training Workflows and Pipelines

Effective training of LLMs requires well-structured workflows and pipelines to manage the complex process of data preparation, training, and evaluation.

```mermaid
flowchart TD
    subgraph "LLM Training Workflow"
        A["Data Collection & Preparation"] --> B["Data Cleaning & Processing"]
        B --> C["Base Model Selection"]
        C --> D["Training Configuration"]
        D --> E1["Parameter-Efficient Fine-tuning"] 
        D --> E2["Full Fine-tuning"]
        E1 --> F["Evaluation"]
        E2 --> F
        F -->|"Iterate if needed"| B
        F --> G["Deployment"]
    end
```

Notable tools and frameworks supporting these workflows include:

- **xturing**: Python package for efficient, fast, simple fine-tuning of LLM models, supporting LLaMA, GPT-J, GPT-2, etc.
- **LMFlow**: Scalable, effective toolkit for fine-tuning large machine learning models.
- **Instruction Tuning with GPT-4**: Techniques to improve instruction following capabilities.
- **PyLLMs**: Concise Python library for connecting to various LLMs with built-in model performance benchmarks.

Sources: [README.md:217-223](), [README.md:234-235]()

## Optimization Techniques

Various optimization techniques are available to improve the efficiency and performance of LLM training and inference:

- **Mixed Precision Training**: Can accelerate training and inference up to 3x without affecting model accuracy.
- **LLM Accelerator**: Microsoft Asia Research's method for lossless acceleration of LLM inference using reference text, achieving 2-3x speedup in typical application scenarios.
- **Federated GPT**: A federated training method that distributes traditionally centralized training to different edge devices, later merging sub-models at a central location.

Sources: [README.md:232-236]()

## Available Resources and Practical Guides

The repository contains numerous practical guides and resources for those interested in LLM training and fine-tuning:

- **Li Hongyi's guide**: "How can poor people replicate ChatGPT with low resources?"
- **Training ChatGPT essential resources**: Comprehensive guide to corpora, models, and code repositories.
- **Practical advice for training large machine learning models**: Tips to avoid instability and save failed experiments.
- **Large model training numbers**: Essential metrics that every LLM developer should know.

These resources provide valuable insights into the practical aspects of LLM training and fine-tuning, helping developers navigate the complex landscape of modern language models.

Sources: [README.md:162-166](), [README.md:218-219]()

## Conclusion

LLM training and fine-tuning is a rapidly evolving field with new techniques and approaches being developed to make these powerful models more accessible and efficient. The funNLP repository provides a comprehensive collection of resources, tools, and guides to help researchers and developers navigate this complex landscape, with a particular focus on resource-efficient methods and solutions for Chinese language models.

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This document provides a comprehensive overview of prompt engineering resources available in the funNLP repository. Prompt engineering is the practice of designing and optimizing inputs to Large Language Models (LLMs) to elicit desired outputs. This page covers prompt engineering techniques, resources, guides, and tools specifically relevant to Chinese NLP and general LLM applications.

For information about LLM models and frameworks, see [LLM Models and Frameworks](#2.1), and for LLM training and fine-tuning, see [LLM Training and Fine-tuning](#2.2).

Sources: [README.md:238-251]()

## What is Prompt Engineering?

Prompt engineering is the systematic design of inputs to language models to generate more accurate, relevant, and useful outputs. As LLMs have evolved, the way we communicate with them has developed into a specialized discipline. A well-crafted prompt can dramatically improve model performance without changing the underlying model parameters.

The basic workflow of prompt engineering involves:

1. Defining the desired outcome
2. Crafting an initial prompt
3. Testing the prompt with the language model
4. Analyzing the response
5. Iteratively refining the prompt

```mermaid
flowchart TD
    subgraph "Prompt Engineering Process"
        A["Define Desired Outcome"] --> B["Craft Initial Prompt"]
        B --> C["Test with LLM"]
        C --> D["Analyze Response"]
        D --> E["Meets Requirements?"]
        E -->|"No"| F["Refine Prompt"]
        F --> C
        E -->|"Yes"| G["Deploy Solution"]
    end
```

Sources: [README.md:240-242]()

## Core Prompt Engineering Techniques

The funNLP repository references several key prompt engineering techniques available through its collected resources:

### 1. Zero-shot Prompting
Instructing the model to perform a task without providing examples.

### 2. Few-shot Prompting
Including examples of desired input-output pairs within the prompt.

### 3. Chain-of-Thought Prompting
Guiding the model to break down complex reasoning into step-by-step thinking.

### 4. Role-based Prompting
Assigning the AI a specific role or persona to frame its responses.

### 5. Format Specification
Explicitly defining the structure and format of desired outputs.

```mermaid
graph TD
    subgraph "Prompt Engineering Techniques"
        A["Input Context"] --> B["Language Model"]
        
        C["Zero-shot<br>Prompting"] --> A
        D["Few-shot<br>Prompting"] --> A
        E["Chain-of-Thought<br>Prompting"] --> A
        F["Role-based<br>Prompting"] --> A
        G["Format<br>Specification"] --> A
        
        B --> H["Generated Output"]
    end
```

Sources: [README.md:241-244]()

## Prompt Architecture

Effective prompts typically contain several key components that work together to guide the model's response:

| Component | Purpose | Example |
|-----------|---------|---------|
| Instruction | Tells the model what to do | "Summarize the following text" |
| Context | Provides background information | "This is from a research paper on climate change" |
| Input Data | The specific content to process | [The text to summarize] |
| Output Indicator | Signals the desired response format | "The summary should be in bullet points" |
| Constraints | Sets limitations or requirements | "Use no more than 100 words" |

```mermaid
graph TD
    subgraph "Prompt Architecture"
        A["Instruction"] --> F["Complete Prompt"]
        B["Context"] --> F
        C["Input Data"] --> F
        D["Output Indicator"] --> F
        E["Constraints"] --> F
        
        F --> G["LLM"]
        G --> H["Generated Response"]
    end
```

Sources: [README.md:240-251]()

## Key Resources in funNLP Repository

The funNLP repository includes multiple resources for prompt engineering:

### Learning Resources and Guides

1. **OpenBuprompt-engineering-note**: Course notes on prompt engineering specifically focused on ChatGPT, covering both theory and practical applications. Includes topics like summarization, inference, transformation, expansion, and building chatbots.

2. **提示工程指南 (Prompt Engineering Guide)**: Comprehensive Chinese-language guide to prompt engineering techniques.

3. **AIGC提示工程学习站 Learn Prompt**: Learning platform for prompt engineering across multiple AI systems including ChatGPT, Midjourney, and Runway.

4. **ChatGPT提问技巧**: Guide on how to ask ChatGPT questions to obtain high-quality answers, featuring comprehensive prompt engineering techniques.

### Tools and Platforms

1. **Prompts 精选 - ChatGPT 使用指南**: Curated collection of effective ChatGPT prompts designed to enhance usability and playability.

2. **Snack Prompt**: Community platform for sharing and discovering effective ChatGPT prompts.

3. **OpenPrompt**: Open-source community dedicated to recommending and sharing effective prompts.

4. **GPT-Prompts**: Educational resources teaching how to use GPT to generate effective prompts.

Sources: [README.md:240-251]()

## Application Domains and Use Cases

The funNLP repository includes resources for applying prompt engineering across multiple domains:

```mermaid
mindmap
    root(("Prompt Engineering<br>Applications"))
        Text Generation
            Creative Writing
            Content Creation
            Translation
        Information Extraction
            Summarization
            Entity Recognition
            Relationship Extraction
        Specialized Domains
            Code Generation
            Medical Text Analysis
            Legal Document Processing
        Multimodal Applications
            Text-to-Image
            Text-to-Speech
            Content Analysis
```

Sources: [README.md:243-251](), [README.md:271-285]()

## Prompt Engineering for Chinese Language

Several resources in the funNLP repository specifically address prompt engineering for Chinese language models:

1. **Chinese-specific prompt templates**: Adapted for the grammatical and cultural nuances of Chinese language.

2. **Prompt-Engineering-Guide-Chinese**: A guide to prompt engineering that includes AIGC's prompt component specifically for Chinese language models.

3. **Bilingual prompt strategies**: Techniques for leveraging both Chinese and English to improve model performance.

The repository also includes references to frameworks that support Chinese-optimized prompt engineering, such as:

- Resources for Chinese LLaMA & Alpaca models
- ChatGLM-related prompt techniques
- MOSS prompt optimization strategies

Sources: [README.md:240-251](), [README.md:177-204]()

## Best Practices for Prompt Engineering

Based on the resources in the funNLP repository, here are key best practices for effective prompt engineering:

| Category | Best Practice | Benefit |
|----------|---------------|---------|
| Clarity | Use precise, unambiguous language | Reduces misinterpretations |
| Structure | Organize prompts into clear sections | Helps model process information |
| Examples | Provide high-quality examples when using few-shot | Demonstrates desired output patterns |
| Iteration | Systematically refine prompts based on results | Continuously improves performance |
| Constraints | Explicitly state limitations and requirements | Guides model to stay within bounds |
| Documentation | Maintain a library of effective prompts | Builds organizational knowledge |

Sources: [README.md:240-251]()

## Integration with Other NLP Techniques

Prompt engineering works alongside other NLP techniques in the funNLP repository:

```mermaid
graph TD
    subgraph "NLP Ecosystem"
        A["Prompt Engineering"] <--> B["LLM Training & Fine-tuning"]
        A <--> C["Document Q&A Systems"]
        A <--> D["Traditional NLP Resources"]
        A <--> E["Multimodal Applications"]
        
        B -->|"Optimizes"| F["Model Performance"]
        C -->|"Enhances"| G["Information Retrieval"]
        D -->|"Supports"| H["Specialized Tasks"]
        E -->|"Enables"| I["Cross-modal Integration"]
    end
```

Sources: [README.md:127-232]()

## Future Directions in Prompt Engineering

The funNLP repository indicates several emerging trends in prompt engineering:

1. **Automated prompt optimization**: Tools that can automatically generate and test different prompt variations.

2. **Domain-specific prompt libraries**: Collections of prompts optimized for particular industries or use cases.

3. **Multimodal prompt engineering**: Techniques for prompting models that can process multiple types of inputs (text, images, audio).

4. **Prompt security and robustness**: Methods to protect against prompt injection attacks and ensure consistent performance.

5. **Collaborative prompt development**: Platforms for teams to collaboratively develop and refine prompts.

Sources: [README.md:240-251](), [README.md:309-324]()

## Conclusion

Prompt engineering is a critical skill for effectively working with large language models. The funNLP repository provides a comprehensive collection of resources for learning and applying prompt engineering techniques, with particular strengths in Chinese language applications. By leveraging these resources, practitioners can significantly improve the performance and utility of LLM-based applications without requiring changes to the underlying models.

The field continues to evolve rapidly, with new techniques and applications emerging regularly. The funNLP repository serves as a valuable hub for staying updated on the latest developments in prompt engineering.

---

# Page: LLM Evaluation and Benchmarking

# LLM Evaluation and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This document provides an overview of the tools, frameworks, and methodologies used for evaluating and comparing Large Language Models (LLMs). As LLMs continue to evolve rapidly, robust evaluation frameworks become crucial for understanding model capabilities, limitations, and progress. This page covers popular benchmarking platforms, evaluation methodologies, and resources available for assessing LLM performance across various dimensions and tasks.

For information about specific LLM models and architectures, see [LLM Models and Frameworks](#2.1), and for training methodologies, see [LLM Training and Fine-tuning](#2.2).

## Overview of LLM Evaluation Ecosystem

```mermaid
graph TD
    LLMEval["LLM Evaluation Ecosystem"]
    
    LLMEval --> Approaches["Evaluation Approaches"]
    LLMEval --> Tools["Evaluation Tools"]
    LLMEval --> Datasets["Benchmarking Datasets"]
    LLMEval --> Metrics["Evaluation Metrics"]
    
    Approaches --> Human["Human Evaluation"]
    Approaches --> Automated["Automated Metrics"]
    Approaches --> Adversarial["Adversarial Testing"]
    Approaches --> Domain["Domain-specific Testing"]
    
    Tools --> ChatALL["ChatALL Comparison Tool"]
    Tools --> ChatbotArena["Chatbot Arena"]
    Tools --> CEval["C-Eval"]
    Tools --> OpenCompass["OpenCompass"]
    
    Datasets --> General["General Knowledge"]
    Datasets --> Reasoning["Reasoning & Logic"]
    Datasets --> Multilingual["Multilingual"]
    Datasets --> Domain["Domain Expertise"]
    
    Metrics --> Accuracy["Task Accuracy"]
    Metrics --> Elo["Elo Rating System"]
    Metrics --> Human["Human Preference"]
    Metrics --> Safety["Safety & Alignment"]
```

Sources: [README.md:128-140]()

## Major Evaluation Platforms

### ChatALL

ChatALL is a tool that enables simultaneous interaction with multiple AI chatbots, including ChatGPT, Bing Chat, Bard, Alpaca, Vincuna, Claude, ChatGLM, MOSS, iFlytek Spark, ERNIE, among others. It can send prompts in parallel to different AI systems, allowing for direct comparison of responses. This helps researchers and users identify the strengths and weaknesses of different models and find the most optimal answers for specific query types.

Sources: [README.md:132-133]()

### Chatbot Arena

Chatbot Arena provides a benchmarking platform for LLMs based on the Elo rating system (widely used in chess and other competitive games). The platform conducts anonymous, randomized adversarial evaluation of models, where user preferences determine rankings. As of May 2023, the platform had published Elo ratings for 9 popular open-source LLM models and released a leaderboard. The platform uses the FastChat multi-model service system, provides interactive interfaces in multiple languages, and sources data from user votes.

Key advantages of Chatbot Arena include:
- Real-world usage scenarios
- Anonymous, blind testing to reduce bias
- Wide language support
- Comprehensive model comparison

```mermaid
flowchart LR
    User["User"] --> Question["Question/Prompt"]
    Question --> Arena["Chatbot Arena"]
    
    Arena --> ModelA["Model A (Anonymous)"]
    Arena --> ModelB["Model B (Anonymous)"]
    
    ModelA --> ResponseA["Response A"]
    ModelB --> ResponseB["Response B"]
    
    ResponseA --> Comparison["User Comparison"]
    ResponseB --> Comparison
    
    Comparison --> Vote["Vote for Better Response"]
    Vote --> EloCalc["Elo Rating Calculation"]
    
    EloCalc --> Leaderboard["Leaderboard"]
    
    subgraph "Supported Models"
        GPT4["GPT-4"]
        ChatGPT["ChatGPT"]
        Claude["Claude"]
        LLaMA["LLaMA-based Models"]
        MOSS["MOSS"]
        ChatGLM["ChatGLM"]
        Others["Other LLMs"]
    end
```

Sources: [README.md:134-135]()

### C-Eval

C-Eval is a comprehensive Chinese evaluation framework specifically designed for foundation models. It contains 13,948 multiple-choice questions spanning 52 different subjects across four difficulty levels. The benchmark provides standardized testing for Chinese language models and maintains a regularly updated leaderboard. C-Eval is particularly valuable for assessing Chinese language capabilities of models, which might not be fully captured in primarily English-focused benchmarks.

Sources: [README.md:139]()

### OpenCompass

OpenCompass is an open-source, comprehensive evaluation framework developed by the Shanghai Artificial Intelligence Laboratory. It provides:

1. A complete, reproducible evaluation infrastructure supporting one-stop assessment of various models (LLMs and multimodal models)
2. Distributed technology enabling evaluation of hundred-billion-parameter models within hours
3. Diverse evaluation methods based on recognized datasets across multiple dimensions:
   - Zero-shot evaluation
   - Few-shot evaluation
   - Chain-of-thought evaluation
4. Comprehensive assessment of model capabilities across different dimensions

```mermaid
graph TD
    OpenCompass["OpenCompass Evaluation Framework"]
    
    OpenCompass --> Components["Core Components"]
    OpenCompass --> ModelSupport["Supported Models"]
    OpenCompass --> EvalMethods["Evaluation Methods"]
    OpenCompass --> Capabilities["Capability Dimensions"]
    
    Components --> Dataset["Dataset Management"]
    Components --> Evaluator["Model Evaluator"]
    Components --> Distributed["Distributed Evaluation"]
    Components --> Reporting["Result Reporting"]
    
    ModelSupport --> LLMs["Large Language Models"]
    ModelSupport --> Multimodal["Multimodal Models"]
    
    EvalMethods --> ZeroShot["Zero-shot Evaluation"]
    EvalMethods --> FewShot["Few-shot Evaluation"]
    EvalMethods --> CoT["Chain-of-Thought Evaluation"]
    
    Capabilities --> Knowledge["Knowledge Evaluation"]
    Capabilities --> Reasoning["Reasoning Ability"]
    Capabilities --> Language["Language Understanding"]
    Capabilities --> Safety["Safety & Alignment"]
```

Sources: [README.md:140]()

## Evaluation Methodologies and Metrics

LLM evaluation generally falls into several methodological categories:

1. **Human Evaluation**: Direct assessment by human judges who score model outputs based on quality, relevance, helpfulness, etc.

2. **Automated Metrics**:
   - Task-specific accuracy (e.g., for classification, translation)
   - Perplexity scores
   - BLEU, ROUGE (for text generation quality)
   - Custom metrics for specific capabilities

3. **Comparative Evaluation**:
   - Elo rating systems (as used in Chatbot Arena)
   - Direct A/B comparisons
   - Blind testing protocols

4. **Benchmarking Suites**:
   - Standardized test sets spanning multiple capabilities
   - Domain-specific evaluation sets

Sources: [README.md:134-140]()

## Key Research and Resources

Multiple resources are available to help understand the state of LLM evaluation:

1. **LLM Model Evaluation Summaries**: Comparative analyses of models like GPT-3, GPT-4, Flan-t5, and Lit-LLaMA, noting that GPT-3 and GPT-4 typically perform best in most evaluations.

2. **Latest Research on Model Evaluation**: Studies on long-context modeling capabilities, including detailed evaluation of models' ability to handle document-length content.

3. **Large-scale LLM Catalogs**: Comprehensive lists and comparisons of available large language models across the ecosystem.

Sources: [README.md:136-138]()

## LLM Evaluation Workflow

```mermaid
flowchart LR
    Model["Large Language Model"] --> Tasks["Evaluation Tasks"]
    Tasks --> Prompts["Standardized Prompts"]
    Prompts --> Response["Model Responses"]
    Response --> Analysis["Response Analysis"]
    
    Analysis --> Automated["Automated Evaluation"]
    Analysis --> Human["Human Evaluation"]
    
    Automated --> Metrics["Performance Metrics"]
    Human --> Preference["Human Preferences"]
    
    Metrics --> Results["Evaluation Results"]
    Preference --> Results
    
    Results --> Leaderboard["Benchmarking Leaderboard"]
    Results --> Insights["Model Insights"]
    
    subgraph "Benchmark Examples"
        CEval["C-Eval (Chinese)"]
        Arena["Chatbot Arena"]
        OpenCompass["OpenCompass Suite"]
    end
    
    subgraph "Evaluation Dimensions"
        Knowledge["Knowledge Accuracy"]
        Reasoning["Reasoning Ability"]
        Generation["Text Generation Quality"]
        Safety["Safety & Alignment"]
        Domain["Domain Expertise"]
    end
```

Sources: [README.md:128-140]()

## Conclusion

Effective LLM evaluation and benchmarking is a rapidly evolving field. The funNLP repository offers various tools and resources to help practitioners assess model performance across different dimensions. As models continue to advance, evaluation frameworks will need to evolve to capture increasingly subtle aspects of model capabilities and limitations.

For those looking to evaluate domain-specific applications of LLMs, consider consulting the sections on [Industry Applications](#5) and [Document Q&A Systems](#3).

---

# Page: Document Q&A Systems

# Document Q&A Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This document provides an overview of Document Question & Answering (Q&A) systems, which enable users to query and retrieve information from their documents using natural language. These systems combine document processing, vector embeddings, retrieval mechanisms, and large language models (LLMs) to provide accurate, contextual answers based on document content. For information about general question answering not specifically focused on documents, see [Intelligent Question Answering](#8).

Sources: [README.md:253-268]()

## Introduction to Document Q&A Systems

Document Q&A systems are specialized applications that allow users to interact with their document collections through natural language queries. Unlike traditional search engines that return entire documents, these systems extract specific answers from the content. The systems in the funNLP repository emphasize privacy, local deployment options, and integration with various document types (PDF, DOCX, TXT, etc.).

A key advantage of document Q&A systems is their ability to understand document context and semantics rather than just performing keyword matching, making them particularly valuable for knowledge management, research, legal documentation, technical support, and information retrieval.

Sources: [README.md:253-268]()

## Architecture of Document Q&A Systems

The typical Document Q&A system follows a pipeline architecture that processes documents and user queries to generate relevant answers.

```mermaid
flowchart LR
    subgraph "Document Processing Pipeline"
        D["Documents"] --> P["Document Processor"]
        P --> EG["Embedding Generator"]
        EG --> VDB[("Vector Database")]
    end

    subgraph "Query Processing Pipeline"
        U["User"] --> Q["Query"]
        Q --> I["Interface"]
        I --> LM["Large Language Model"]
        LM <--> VDB
        LM --> A["Answer"]
        A --> I
        I --> U
    end

    style D fill:white,stroke:black
    style P fill:white,stroke:black
    style EG fill:white,stroke:black
    style VDB fill:white,stroke:black
    style U fill:white,stroke:black
    style Q fill:white,stroke:black
    style I fill:white,stroke:black
    style LM fill:white,stroke:black
    style A fill:white,stroke:black
```

The architecture consists of two main pipelines:

1. **Document Processing Pipeline**: Handles the ingestion, analysis, and embedding of document content
2. **Query Processing Pipeline**: Processes user queries, retrieves relevant context, and generates answers

Sources: [README.md:257-264]()

## Key Components

### Document Processor

The document processor is responsible for:

1. Extracting text from various document formats (PDF, DOCX, TXT, HTML, etc.)
2. Cleaning and normalizing text content
3. Segmenting documents into meaningful chunks for embedding generation

This component bridges the gap between raw documents and processable text content.

### Embedding Generator

The embedding generator converts document text chunks into vector representations (embeddings) that capture semantic meaning. These embeddings allow the system to understand the content beyond simple keyword matching.

Common embedding models include:
- Sentence transformers
- BERT-based models
- Domain-specific embedding models (e.g., text2vec-large-chinese, ernie-3.0-base-zh)

### Vector Database

Vector databases store and index the document embeddings for efficient similarity search. When a user query is processed, the system searches for content chunks with embeddings most similar to the query embedding.

Popular vector databases used in the funNLP repository implementations include:
- Pinecone
- Faiss
- Chroma
- Redis Vector Search

### Large Language Model

The LLM serves as the intelligence layer of the system, performing several critical functions:
- Generating embeddings for user queries
- Interpreting retrieved document contexts
- Synthesizing coherent answers based on relevant document content
- Maintaining conversational context in multi-turn interactions

Models featured in the repository implementations include GPT variants, ChatGLM, LLaMA, and open-source alternatives like GPT4All.

Sources: [README.md:257-268]()

## Document Q&A System Implementations

The funNLP repository highlights several document Q&A implementations, each with distinct features and approaches.

```mermaid
graph TD
    subgraph "Document Q&A Implementations"
        privateGPT["privateGPT"]
        DocsGPT["DocsGPT"]
        documentAI["document.ai"]
        chatWeb["chatWeb"]
        docChatbot["doc-chatbot"]
    end

    subgraph "Key Features"
        privacy["Privacy-Focused"] --- privateGPT
        local["Local Deployment"] --- privateGPT
        local --- documentAI
        web["Web Content Support"] --- chatWeb
        enterprise["Enterprise Support"] --- DocsGPT
        collaboration["Collaboration Features"] --- docChatbot
        summarization["Summary Generation"] --- chatWeb
        summarization --- documentAI
    end

    subgraph "Technology Stack"
        LLMs["Large Language Models"] --- privateGPT
        LLMs --- DocsGPT
        LLMs --- documentAI
        LLMs --- chatWeb
        LLMs --- docChatbot
        
        langchain["LangChain"] --- privateGPT
        langchain --- docChatbot
        
        llamaindex["LlamaIndex"] --- DocsGPT
        mongodb["MongoDB"] --- docChatbot
        pinecone["Pinecone"] --- docChatbot
        embeddings["Vector Embeddings"] --- privateGPT
        embeddings --- DocsGPT
        embeddings --- documentAI
        embeddings --- chatWeb
        embeddings --- docChatbot
    end

    style privacy fill:white,stroke:black
    style local fill:white,stroke:black
    style web fill:white,stroke:black
    style enterprise fill:white,stroke:black
    style collaboration fill:white,stroke:black
    style summarization fill:white,stroke:black
    style LLMs fill:white,stroke:black
    style langchain fill:white,stroke:black
    style llamaindex fill:white,stroke:black
    style mongodb fill:white,stroke:black
    style pinecone fill:white,stroke:black
    style embeddings fill:white,stroke:black
    style privateGPT fill:white,stroke:black
    style DocsGPT fill:white,stroke:black
    style documentAI fill:white,stroke:black
    style chatWeb fill:white,stroke:black
    style docChatbot fill:white,stroke:black
```

### privateGPT

privateGPT is a document Q&A system designed for complete privacy and offline use. It uses GPT4All-J as its underlying language model and operates entirely locally without requiring internet access.

Key features:
- Complete privacy protection (no data leaves the user's device)
- Local document processing and embedding
- Support for various document formats
- No dependency on external API services

Sources: [README.md:257]()

### DocsGPT

DocsGPT is an open-source solution designed to simplify finding information in project documentation. It integrates powerful language models with document processing capabilities.

Key features:
- Project documentation search and Q&A
- Natural language queries about documentation
- Integration with development workflows
- Easy deployment options

Sources: [README.md:264]()

### document.ai

document.ai is a universal local knowledge base solution that leverages vector database technology and GPT-3.5. It focuses on creating private, localized document intelligence.

Key features:
- Local knowledge base creation
- Vector database for semantic search
- Multilingual document support
- Both local and cloud deployment options

Sources: [README.md:262]()

### chatWeb

chatWeb is a tool that extends document Q&A to web content. It can crawl any webpage or process PDF, DOCX, and TXT files to extract core content.

Key features:
- Web content crawling and extraction
- Embedded summary generation
- Context-aware answering based on extracted content
- Built on GPT-3.5 chat API and embedding API with vector database support

Sources: [README.md:266]()

### doc-chatbot

doc-chatbot combines GPT-4, Pinecone, LangChain, and MongoDB to create a feature-rich document conversational system.

Key features:
- Multi-file support
- Multi-topic conversations
- Chat window management
- History persistence with MongoDB

Sources: [README.md:261]()

## Typical Workflow and Technical Integration

The following diagram illustrates the typical workflow of a document Q&A system, highlighting the data flow and integration points between components:

```mermaid
sequenceDiagram
    participant User
    participant UI as "User Interface"
    participant DocProcessor as "Document Processor"
    participant EmbeddingModel as "Embedding Model"
    participant VectorDB as "Vector Database"
    participant LLM as "Large Language Model"
    
    Note over User, LLM: Document Ingestion Workflow
    User->>UI: Upload document
    UI->>DocProcessor: Process document
    DocProcessor->>DocProcessor: Extract text
    DocProcessor->>DocProcessor: Clean & normalize
    DocProcessor->>DocProcessor: Chunk text
    DocProcessor->>EmbeddingModel: Generate embeddings for chunks
    EmbeddingModel->>VectorDB: Store embeddings with text references
    VectorDB-->>UI: Confirm document processed
    UI-->>User: Document ready for querying
    
    Note over User, LLM: Query Workflow
    User->>UI: Ask question
    UI->>EmbeddingModel: Generate query embedding
    EmbeddingModel->>VectorDB: Semantic search
    VectorDB->>VectorDB: Find similar document chunks
    VectorDB-->>LLM: Return relevant context chunks
    UI->>LLM: Send query + context
    LLM->>LLM: Generate answer
    LLM-->>UI: Return answer
    UI-->>User: Display answer
```

This workflow demonstrates how document content is processed, embedded, stored, and later retrieved when a user submits a query. The integration between components ensures that the LLM has the necessary context to generate accurate answers.

Sources: [README.md:257-268]()

## Technologies and Frameworks

The document Q&A implementations in funNLP leverage several key technologies:

| Technology | Description | Used In |
|------------|-------------|---------|
| LangChain | Framework for developing applications powered by language models, with tools for context-aware reasoning | privateGPT, doc-chatbot |
| LlamaIndex | Data framework for LLM applications, helping connect custom data sources to LLMs | DocsGPT |
| Pinecone | Vector database for similarity search and AI applications | doc-chatbot |
| MongoDB | NoSQL database used for storing chat history and metadata | doc-chatbot |
| Redis | In-memory data structure store, used for vector similarity search | Various implementations |
| GPT4All | Open-source ecosystem of locally running LLMs | privateGPT |
| text2vec-large-chinese | Chinese text embedding model | Various Chinese language implementations |
| ernie-3.0-base-zh | ERNIE-based Chinese language model | Various Chinese language implementations |

These technologies work together to enable efficient document processing, semantic understanding, and natural language interactions.

Sources: [README.md:257-268]()

## Considerations for Implementation

When implementing a document Q&A system, consider the following factors:

1. **Privacy and Data Security**: Determine whether documents contain sensitive information that should remain local or if cloud processing is acceptable.

2. **Document Types and Formats**: Ensure the system can handle all required document formats (PDF, DOCX, TXT, HTML, etc.).

3. **Language Support**: Consider whether multilingual support is needed, particularly for Chinese-language documents mentioned in the funNLP repository.

4. **Scalability**: Evaluate how the system will perform with growing document collections.

5. **Integration Requirements**: Determine how the system will connect with existing knowledge management tools or workflows.

6. **Local vs. Cloud Deployment**: Weigh the trade-offs between local processing (privacy, latency) and cloud services (computational resources, maintenance).

7. **Model Selection**: Choose appropriate embedding models and LLMs based on accuracy requirements, computational constraints, and language support.

Sources: [README.md:253-268]()

## Related Resources

The funNLP repository contains additional resources related to document Q&A systems:

- Large Language Models (LLMs) (#2)
- LLM Models and Frameworks (#2.1)
- LLM Training and Fine-tuning (#2.2)
- Prompt Engineering (#2.3)
- Traditional NLP Resources (#8)

These resources can provide broader context and supplementary tools for implementing document Q&A systems.

Sources: [README.md:22-41]()

---

# Page: Document Q&A Architecture

# Document Q&A Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



This page explains the typical architecture of document question-answering systems that leverage Large Language Models (LLMs). It covers the core components, data flow, and interactions between different parts of the system. For specific implementations of document Q&A systems, see [Document Q&A Implementations](#3.2).

## Overview

Document Q&A systems allow users to ask questions about specific documents and receive accurate answers based on the document content. Unlike general-purpose LLMs that rely on their pre-trained knowledge, Document Q&A systems focus on retrieving and answering questions based on the specific content of provided documents.

### Document Q&A General Architecture

```mermaid
graph LR
    User(("User")) --> |"Query"| Interface["UI/Interface"]
    Interface --> |"Process Query"| LLM["Large Language Model"]
    
    Document[("Documents")] --> |"Extract Text"| Processor["Document Processor"]
    Processor --> |"Generate Embeddings"| VectorDB[("Vector Database")]
    
    LLM <--> |"Retrieve Context"| VectorDB
    LLM --> |"Generate Answer"| Interface
    Interface --> |"Present Answer"| User
```

Sources: README.md:257-267

## Core Components

A document Q&A system consists of four main components:

1. **Document Processing Pipeline** - Handles document ingestion and preparation
2. **Vector Database** - Stores document embeddings for semantic retrieval
3. **Language Model** - Generates answers based on retrieved context
4. **User Interface** - Facilitates interaction between users and the system

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Interface"
    participant Processor as "Document Processor"
    participant VectorDB as "Vector Database"
    participant LLM as "Language Model"
    
    Note over User, LLM: Document Ingestion Phase
    User->>UI: Upload document
    UI->>Processor: Process document
    Processor->>Processor: Extract text
    Processor->>Processor: Chunk text
    Processor->>Processor: Generate embeddings
    Processor->>VectorDB: Store embeddings
    
    Note over User, LLM: Query Phase
    User->>UI: Ask question
    UI->>VectorDB: Convert query to embedding
    VectorDB->>VectorDB: Find similar text chunks
    VectorDB->>LLM: Retrieve relevant context
    UI->>LLM: Send user query
    LLM->>LLM: Generate answer based on context
    LLM->>UI: Return answer
    UI->>User: Display answer
```

Sources: README.md:257-267

## Document Processing

The document processing pipeline is responsible for:

1. **Text Extraction** - Converting different document formats to plain text
2. **Text Chunking** - Breaking text into manageable segments
3. **Embedding Generation** - Converting text chunks to vector representations

### Technology Options for Document Processing

| Processing Stage | Common Libraries/Tools | Notes |
|------------------|------------------------|-------|
| Text Extraction | PyPDF2, PDFMiner, Textract | For PDF documents |
| Text Extraction | python-docx, docx2txt | For Word documents |
| Text Extraction | BeautifulSoup, html2text | For HTML content |
| Text Chunking | Custom algorithms, LangChain text splitters | Based on token count, sentences, or paragraphs |
| Embedding | OpenAI Embeddings, Sentence Transformers | Commercial embedding services |
| Embedding | text2vec-large-chinese, ernie-3.0-base-zh | Open-source embedding models |

Sources: README.md:257, README.md:680-699

## Vector Storage and Retrieval

Vector databases store document chunks as numerical vectors (embeddings) that capture the semantic meaning of the text, enabling:

1. **Semantic Search** - Finding document chunks that are semantically similar to a query
2. **Efficient Retrieval** - Quickly accessing the most relevant document chunks

### Common Vector Database Technologies

```mermaid
graph TB
    subgraph "Vector Storage Technologies"
        Pinecone["Pinecone"]
        FAISS["FAISS (Facebook AI\nSimilarity Search)"]
        Chroma["ChromaDB"]
        Redis["Redis Vector Search"]
        MongoDB["MongoDB Atlas\nVector Search"]
    end
    
    subgraph "Used In Implementations"
        privateGPT["privateGPT"] --- Pinecone
        doc_chatbot["doc-chatbot"] --- Pinecone & MongoDB
        document_ai["document.ai"] --- FAISS
        DocsGPT["DocsGPT"] --- Chroma
        chatWeb["chatWeb"] --- Redis
    end
```

Sources: README.md:260-266

## LLM Integration

The LLM component is responsible for:

1. Understanding user queries in natural language
2. Processing retrieved document contexts
3. Generating coherent, contextually relevant answers

### LLM Integration Architecture

```mermaid
graph TD
    Query["User Query"] --> QueryEmbed["Query Embedding"]
    QueryEmbed --> VectorSearch["Vector Search"]
    VectorSearch <--> VectorDB[("Vector Database")]
    VectorSearch --> RetrieveChunks["Retrieve Top K Chunks"]
    RetrieveChunks --> AssembleContext["Assemble Context"]
    
    subgraph "Prompt Construction"
        AssembleContext --> Prompt["Format Prompt"]
        Query --> Prompt
        Prompt --> PromptTemplate["Template: 
        Based on the following context:
        {context}
        
        Answer this question:
        {query}"]
    end
    
    Prompt --> LLM["LLM (GPT-4, ChatGLM, GPT4All, etc.)"]
    LLM --> Answer["Generated Answer"]
    
    subgraph "Integration Frameworks"
        LangChain["LangChain"]
        LlamaIndex["LlamaIndex"]
    end
    
    LangChain -.-> VectorSearch
    LangChain -.-> Prompt
    LlamaIndex -.-> VectorSearch
    LlamaIndex -.-> Prompt
```

Sources: README.md:257-267

## Integration Frameworks

Two major frameworks have emerged to simplify the development of Document Q&A systems:

### LangChain

LangChain provides components for working with LLMs, including document loaders, text splitters, embeddings, vector stores, and retrieval methods. It's used in implementations like privateGPT and doc-chatbot.

### LlamaIndex

LlamaIndex (formerly GPT Index) offers a data framework for LLM applications, with tools for indexing, querying, and retrieving information from various data sources. It's used in DocsGPT and other implementations.

Sources: README.md:264-266

## Document Q&A System Implementations

Several open-source implementations exist, each with different approaches:

| Implementation | Description | Key Technologies | Privacy Level |
|----------------|-------------|------------------|---------------|
| privateGPT | Offline document Q&A ensuring complete privacy | GPT4All-J, LangChain | High (100% local) |
| DocsGPT | Simplifies finding information in project documentation | LlamaIndex | Medium (depends on config) |
| document.ai | Universal local knowledge base solution | Vector database, GPT-3.5 | Medium |
| chatWeb | Web crawler and document processor for Q&A | GPT-3.5, Vector DB | Low (uses APIs) |
| doc-chatbot | Multi-file, multi-topic document chat | GPT-4, Pinecone, MongoDB | Low (uses APIs) |

Sources: README.md:257-267

## Privacy and Security Considerations

Document Q&A systems have varying levels of privacy protection:

1. **Fully Local Systems** (e.g., privateGPT)
   - All processing happens on local hardware
   - Documents never leave your system
   - Uses open-source LLMs and embedding models

2. **Hybrid Systems**
   - May use local document processing but remote LLMs
   - Sends context and queries to external API services
   - Balances performance with privacy

3. **API-Based Systems**
   - Rely on external services for embeddings and LLM inference
   - Offer better performance but lower privacy guarantees
   - May cache documents or embeddings in external services

Sources: README.md:257-260

## Typical Data Flow in Document Q&A Systems

```mermaid
flowchart TD
    Start([Start]) --> Upload["Upload Document"]
    Upload --> Extract["Extract Text"]
    Extract --> Chunk["Chunk Text"]
    Chunk --> Embed["Generate Embeddings"]
    Embed --> Store["Store in Vector DB"]
    Store --> Ready[("System Ready")]
    
    Ready --> UserQuery["User Submits Query"]
    UserQuery --> EmbedQuery["Embed Query"]
    EmbedQuery --> Search["Search Vector DB"]
    Search --> Retrieve["Retrieve Relevant Chunks"]
    Retrieve --> Assemble["Assemble Context"]
    Assemble --> SendToLLM["Send Query+Context to LLM"]
    SendToLLM --> GenerateAnswer["Generate Answer"]
    GenerateAnswer --> ReturnAnswer["Return Answer to User"]
    ReturnAnswer --> NewQuery{"New Query?"}
    NewQuery -- Yes --> UserQuery
    NewQuery -- No --> End([End])
```

Sources: README.md:257-267

## Advantages and Limitations

### Advantages
- Access to information not in LLM training data
- More accurate answers for domain-specific questions
- Cites sources from specific documents
- Can be fully private, with no data leaving your system

### Limitations
- Quality depends on document and embedding quality
- Context window limitations restrict document length
- High computational requirements for local LLM deployment
- May require API keys for commercial embedding/LLM services

Sources: README.md:257-267

## Conclusion

Document Q&A architecture represents a powerful approach to making document content more accessible through natural language interaction. By combining vector databases for semantic search with LLM capabilities, these systems enable efficient retrieval and natural language understanding of document content. The field continues to evolve with improvements in efficiency, accuracy, and support for various document types.

Sources: README.md:257-267

---

# Page: Document Q&A Implementations

# Document Q&A Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This document reviews specific Document Q&A implementations available in the funNLP repository. These implementations leverage Large Language Models (LLMs) to create systems that answer questions based on document contents. For information about the general architecture of Document Q&A systems, see [Document Q&A Architecture](#3.1).

## Overview of Document Q&A Systems

Document Q&A systems enable users to query and extract information from documents through natural language interactions. These systems typically process documents, convert them into vector embeddings, store them in a vector database, and use LLMs to generate responses based on retrieved context.

```mermaid
flowchart TD
    subgraph "Document Q&A System Components"
        direction LR
        A["Document Processor"] --> B["Embedding Generator"]
        B --> C["Vector Database"]
        C --> D["Context Retriever"]
        D --> E["LLM-based Answer Generator"]
        E --> F["Response Handler"]
    end
```

Sources: [README.md:257-267]()

## Available Implementations

The funNLP repository contains references to several Document Q&A implementations, each with different features, capabilities, and technology stacks.

```mermaid
graph TD
    User(("User")) -->|"Query"| Interface["User Interface"]
    
    subgraph "Document Processing"
        Processor["Document Processor"]
        Embedder["Text Embedder"]
    end
    
    subgraph "Storage"
        VectorDB["Vector Database"]
    end
    
    subgraph "Reasoning"
        LLM["Large Language Model"]
        Retriever["Retrieval Module"]
    end
    
    Document[("Documents")] --> Processor
    Processor --> Embedder
    Embedder --> VectorDB
    
    Interface --> Retriever
    Retriever --> VectorDB
    VectorDB -->|"Relevant Chunks"| LLM
    Retriever --> LLM
    LLM -->|"Generated Answer"| Interface
    Interface --> User
    
    subgraph "Implementations"
        direction LR
        privateGPT["privateGPT"]
        docChatbot["doc-chatbot"]
        documentAI["document.ai"]
        docsGPT["DocsGPT"]
        chatWeb["chatWeb"]
        pdfGP["PDF GP"]
        redisLLM["Redis-LLM-Document-Chat"]
    end
```

Sources: [README.md:255-267]()

### Implementation Comparison

| Implementation | Key Features | Technologies | Privacy Focus | Offline Capability |
|----------------|--------------|--------------|---------------|-------------------|
| privateGPT | 100% private, no data leakage | GPT4All-J, Local embeddings | High | Yes |
| doc-chatbot | Multi-file, multi-topic, multi-window chats | GPT-4, Pinecone, LangChain, MongoDB | Medium | No |
| document.ai | Universal local knowledge base | Vector database, GPT-3.5 | Medium | Partial |
| DocsGPT | Project documentation focus | GPT models | Medium | No |
| chatWeb | Web page/PDF/DOCX/TXT crawling and extraction | GPT-3.5, Vector database | Low | No |
| PDF GP | PDF-specific, semantic search | DAN encoder, Custom logic | Medium | Partial |
| Redis-LLM-Document-Chat | Demonstration of Redis as vector DB | LlamaIndex, Redis, OpenAI | Low | No |

Sources: [README.md:257-267]()

## Detailed Implementation Reviews

### privateGPT

privateGPT is a privacy-focused document Q&A platform based on GPT4All-J that operates completely offline, guaranteeing user privacy protection. It provides an API for interactive question answering and text generation using user-provided documents.

Key features:
- 100% private deployment without network requirements
- Based on GPT4All-J language model
- API for document interaction
- Support for custom training data and model parameters

```mermaid
flowchart TD
    subgraph "privateGPT Architecture"
        Doc["Document"] --> Proc["Document Processor"]
        Proc --> Emb["Local Embedding Generator"]
        Emb --> VDB["Local Vector Database"]
        Query["User Query"] --> Ret["Retriever"]
        Ret <--> VDB
        Ret --> Ctx["Context Builder"]
        Ctx --> LLM["GPT4All-J Model"]
        LLM --> Ans["Answer Generator"]
    end
```

Sources: [README.md:257]()

### Auto-evaluator

Auto-evaluator is a tool focused on automatically evaluating document Q&A systems. It provides metrics and methods to assess the performance of question answering on documents.

Sources: [README.md:258]()

### PDF GP

PDF GP is an open-source PDF document chat solution based on GPT that implements direct conversations with PDF documents. It processes PDF content efficiently and generates precise responses.

Key features:
- One-to-one conversations with PDF documents
- Automatic content segmentation
- Uses powerful Deep Average Network encoders for embeddings
- Semantic search on PDF content
- Custom logic for more accurate response generation
- Faster response times compared to OpenAI

Sources: [README.md:259]()

### Redis-LLM-Document-Chat

This implementation demonstrates using Redis as a vector database for document interaction, combined with LlamaIndex and OpenAI. It includes a Jupyter notebook showing how to use Redis for storing and retrieving document vectors, performing semantic search with LlamaIndex, and providing a chatbot-like experience with OpenAI.

```mermaid
flowchart TD
    subgraph "Redis-LLM-Document-Chat"
        PDF["PDF Document"] --> Parser["PDF Parser"]
        Parser --> Chunks["Text Chunks"]
        Chunks --> Embedder["OpenAI Embeddings"]
        Embedder --> VStore["Redis Vector Store"]
        Query["User Query"] --> QEmbed["Query Embedding"]
        QEmbed --> Search["Semantic Search"]
        Search <--> VStore
        Search --> Context["Retrieved Context"]
        Context --> LLM["OpenAI LLM"]
        LLM --> Response["Generated Response"]
    end
```

Sources: [README.md:260]()

### doc-chatbot

doc-chatbot is a comprehensive document chatbot implemented with GPT-4, Pinecone, LangChain, and MongoDB. It supports multi-file, multi-topic, and multi-window chat capabilities with chat history saved by MongoDB.

Key features:
- Multi-file support for handling multiple documents
- Multi-topic organization for different conversation threads
- Multi-window chat interface
- Integration with Pinecone for vector storage
- LangChain for processing pipeline
- MongoDB for chat history persistence

```mermaid
flowchart TD
    subgraph "doc-chatbot Architecture"
        Docs["Documents"] --> Proc["Document Processor"]
        Proc --> Emb["Embedding Generator"]
        Emb --> Pin["Pinecone Vector DB"]
        User["User"] --> UI["Chat Interface"]
        UI --> Chain["LangChain"]
        Chain <--> Pin
        Chain --> GPT["GPT-4"]
        GPT --> Resp["Response"]
        Resp --> UI
        UI <--> Hist["MongoDB History Storage"]
    end
```

Sources: [README.md:261]()

### document.ai

document.ai is positioned as a universal local knowledge base solution based on vector databases and GPT-3.5. It provides a framework for building document-based question answering systems with a focus on local processing.

Sources: [README.md:262]()

### DocsGPT

DocsGPT is a cutting-edge open-source solution designed to simplify finding information in project documentation. By integrating powerful GPT models, it allows developers to ask questions about their project in natural language and receive accurate answers.

```mermaid
flowchart TD
    subgraph "DocsGPT System"
        Doc["Documentation"] --> Parser["Document Parser"] 
        Parser --> Indexer["Indexing Engine"]
        Indexer --> DB["Vector Database"]
        Query["User Query"] --> NLP["Natural Language Processor"]
        NLP --> Retriever["Context Retriever"]
        Retriever <--> DB
        Retriever --> GPT["GPT Model"]
        GPT --> Response["Response Generator"]
    end
```

Sources: [README.md:263]()

### ChatGPT Retrieval Plugin

The ChatGPT Retrieval Plugin repository provides a flexible solution for semantic search and retrieval of personal or organizational documents using natural language queries. It enables ChatGPT to access and search through document content.

Sources: [README.md:264]()

### LlamaIndex

LlamaIndex (formerly GPT Index) is a data framework for LLM applications. It serves as a central interface between LLM applications and various data sources, providing tools for data ingestion, structuring, retrieval, and integration with application frameworks.

```mermaid
flowchart TD
    subgraph "LlamaIndex Framework"
        Data["Data Sources"] --> Connectors["Data Connectors"]
        Connectors --> Parsers["Document Parsers"]
        Parsers --> Indexer["Index Construction"]
        Indexer --> Indices["Index Structures"]
        Query["User Query"] --> QueryEngine["Query Engine"]
        QueryEngine <--> Indices
        QueryEngine --> LLM["Large Language Model"]
        LLM --> Response["Generated Response"]
    end
```

Sources: [README.md:265]()

### chatWeb

chatWeb is a versatile tool that can crawl web pages, PDF, DOCX, and TXT files to extract main text content. It generates embedded summaries and can answer questions based on the extracted content using GPT-3.5's chat API and embedding API, along with a vector database implementation.

Key features:
- Web crawling capabilities
- Support for PDF, DOCX, and TXT files
- Main text extraction
- Embedded summary generation
- Question answering based on content
- Vector database integration

Sources: [README.md:266]()

## Integration Patterns

Document Q&A implementations can integrate with other systems through various patterns:

```mermaid
flowchart TD
    subgraph "Integration Patterns"
        API["REST API Integration"] 
        Embed["Embedded Integration"]
        Plugin["Plugin Architecture"]
        Pipeline["Data Pipeline Integration"]
    end
    
    API --> |"Third-party Apps"| External["External Applications"]
    Embed --> |"Direct Code Integration"| Host["Host Application"]
    Plugin --> |"Extensible Systems"| Platform["Platforms with Plugin Support"]
    Pipeline --> |"ETL Processes"| DataSystems["Data Systems"]
    
    subgraph "Document Q&A Systems"
        privateGPT --> API
        privateGPT --> Embed
        DocsGPT --> API
        DocsGPT --> Plugin
        ChatGPT_Plugin["ChatGPT Retrieval Plugin"] --> Plugin
        LlamaIndex --> Embed
        LlamaIndex --> Pipeline
    end
```

Sources: [README.md:257-266]()

## Technology Stack Relationships

The various Document Q&A implementations rely on different technology stacks and components:

```mermaid
graph TD
    subgraph "Large Language Models"
        GPT4All["GPT4All-J"]
        GPT35["GPT-3.5"]
        GPT4["GPT-4"]
    end
    
    subgraph "Vector Databases"
        Pinecone["Pinecone"]
        Redis["Redis"]
        LocalVS["Local Vector Store"]
        MongoDB["MongoDB Vector Store"]
    end
    
    subgraph "Frameworks & Tools"
        LangChain["LangChain"]
        LlamaIdx["LlamaIndex"]
        Embedding["Embedding Models"]
    end
    
    subgraph "Implementations"
        privateGPT --- GPT4All
        privateGPT --- LocalVS
        
        docChatbot --- GPT4
        docChatbot --- Pinecone
        docChatbot --- LangChain
        docChatbot --- MongoDB
        
        documentAI --- GPT35
        
        DocsGPT --- GPT35
        
        chatWeb --- GPT35
        
        Redis_LLM["Redis-LLM-Document-Chat"] --- Redis
        Redis_LLM --- LlamaIdx
        Redis_LLM --- GPT35
    end
    
    Embedding --- Pinecone
    Embedding --- Redis
    Embedding --- LocalVS
    Embedding --- MongoDB
```

Sources: [README.md:257-266]()

## Conclusion

The funNLP repository provides access to a diverse range of Document Q&A implementations, each with unique strengths and technology choices. These systems demonstrate different approaches to the Document Q&A problem:

1. **Privacy-focused systems** like privateGPT that operate entirely offline
2. **Cloud-based systems** that leverage powerful models like GPT-4
3. **Specialized systems** that focus on specific document types (like PDF GP)
4. **Full-stack solutions** that handle document processing, storage, and retrieval in integrated ways

When selecting a Document Q&A implementation, consider factors such as:
- Privacy requirements
- Document types to be processed
- Integration needs
- Performance requirements
- Budget constraints

The rapid development in this space means that capabilities and features will continue to evolve, with improvements in document understanding, retrieval performance, and response quality.

---

# Page: Multimodal LLMs

# Multimodal LLMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This document covers multimodal Large Language Models (LLMs) that can process and generate content across multiple types of data beyond text, including images, speech, and audio. While traditional LLMs operate solely in the text domain, multimodal LLMs extend these capabilities by bridging different modalities of information. This page documents key multimodal LLM systems, their architectures, capabilities, and relationships within the funNLP repository.

Sources: [README.md:308-323]()

## Overview of Multimodal LLMs

Multimodal LLMs represent an evolution of traditional language models by incorporating the ability to understand and generate different types of media. These systems can process input from various modalities (text, images, audio) and generate output in different forms. This integration enables more natural human-computer interaction and opens up applications impossible with text-only models.

The core strength of multimodal LLMs is their ability to form connections between different types of data representation, enabling tasks like image generation from text descriptions, audio transcription, voiced responses to text prompts, and answering questions about visual content.

```mermaid
graph TD
    subgraph "Multimodal LLM Architecture"
        Input["Input Processing"]
        Encoder["Multimodal Encoder"]
        Fusion["Cross-Modal Fusion"]
        Decoder["Output Generation"]
        
        Input --> Encoder
        Encoder --> Fusion
        Fusion --> Decoder
    end
    
    subgraph "Input Modalities"
        Text["Text Input"]
        Image["Image Input"]
        Audio["Audio Input"]
    end
    
    subgraph "Output Modalities"
        GenText["Generated Text"]
        GenImage["Generated Image"]
        GenAudio["Generated Audio"]
    end
    
    Text --> Input
    Image --> Input
    Audio --> Input
    
    Decoder --> GenText
    Decoder --> GenImage
    Decoder --> GenAudio
```

Sources: [README.md:308-323](), [README.md:639-643]()

## Key Modality Categories

In the funNLP repository, multimodal LLMs are categorized into three main types based on the modalities they handle:

1. **Text-to-Image Models**: Generate visual content from textual descriptions
2. **Speech and Audio Processing**: Convert between text and audio/speech 
3. **Visual Question Answering**: Answer questions about visual content

```mermaid
graph TD
    MultimodalLLM["Multimodal LLM Systems"]
    
    MultimodalLLM --> TextToImage["Text-to-Image Conversion"]
    MultimodalLLM --> AudioText["Audio-Text Conversion"]
    MultimodalLLM --> VisualQA["Visual Question Answering"]
    
    TextToImage --> ModelT2I["Models: DeepFloyd IF, Stable Diffusion, DALL-E"]
    TextToImage --> ToolsT2I["Tools: text2image-prompt-generator"]
    
    AudioText --> TTS["Text-to-Speech (BARK)"]
    AudioText --> STT["Speech-to-Text (Whisper)"]
    AudioText --> AAP["Audio Analysis & Processing (AudioGPT)"]
    
    VisualQA --> ModelsVQA["Models: VisualGLM-6B, Multi-modal GPT"]
    VisualQA --> DataVQA["Dataset: MMC4"]
    
    subgraph "Integration Points"
        DocumentQA["Document Q&A Systems (#3)"]
        TraditionalNLP["Traditional NLP Resources (#8)"]
    end
    
    VisualQA -.-> DocumentQA
    AudioText -.-> TraditionalNLP
```

Sources: [README.md:308-323](), [README.md:639-643]()

## Text-to-Image Models

Text-to-image models generate visual content based on textual descriptions. These models have gained significant popularity with advances in deep learning architectures and training methods.

### Key Text-to-Image Systems

| Model | Description | Characteristics |
|-------|-------------|-----------------|
| DeepFloyd IF | High-fidelity text-to-image model with advanced language understanding | Consists of a frozen text encoder and three consecutive pixel diffusion modules; achieves state-of-the-art FID score of 6.66 on COCO dataset |
| Stable Diffusion | Open-source latent diffusion model | Widely used for image generation with various fine-tuned versions |
| DALL-E | OpenAI's text-to-image model | Known for creative image generation capabilities |
| text2image-prompt-generator | Specialized for generating high-quality Midjourney prompts | Based on GPT-2 trained on 250,000 Midjourney prompts |

The repository also lists several free text-to-image services besides Midjourney, including Bing Image Creator, Playground AI, DreamStudio, Pixlr, Leonardo AI, and Craiyon.

```mermaid
flowchart LR
    subgraph "Text-to-Image Generation Process"
        TextInput["Text Prompt Input"] --> TextEncoder["Text Encoding"]
        TextEncoder --> LatentSpace["Latent Space Representation"]
        LatentSpace --> DiffusionModel["Diffusion Model"]
        DiffusionModel --> ImageOutput["Generated Image Output"]
    end
    
    subgraph "Supporting Tools"
        PromptGen["text2image-prompt-generator"]
        ComparisonTool["Model Comparison Tools"]
        EvaluationMetric["LLMScore Evaluation"]
    end
    
    PromptGen -.-> TextInput
    ImageOutput -.-> ComparisonTool
    ImageOutput -.-> EvaluationMetric
```

Sources: [README.md:313-317](), [README.md:321-322]()

## Speech and Audio Processing

Speech and audio processing models handle the conversion between text and audio modalities, enabling applications like text-to-speech synthesis, speech recognition, and audio analysis.

### Key Speech and Audio Systems

| System | Type | Description |
|--------|------|-------------|
| BARK | Text-to-Speech | Powerful TTS project that can incorporate emotional prompts like "laughing" into speech generation; supports mixing of male and female voices |
| Whisper | Speech-to-Text | Fast and effective speech transcription library with potential for 70x optimization space |
| AudioGPT | Multimodal Audio | System for understanding and generating speech, music, sound, and talking head |

These audio processing systems enable rich interactive experiences and accessibility features for applications built on language models.

```mermaid
graph TD
    subgraph "Speech & Audio Processing Systems"
        TextToSpeech["Text-to-Speech (TTS)"]
        SpeechToText["Speech-to-Text (STT)"]
        AudioAnalysis["Audio Analysis"]
    end
    
    subgraph "Available Models"
        BARK["BARK: Emotional TTS"]
        Whisper["Whisper: Multilingual STT"]
        AudioGPT["AudioGPT: Comprehensive Audio Processing"]
    end
    
    TextToSpeech --> BARK
    SpeechToText --> Whisper
    AudioAnalysis --> AudioGPT
    
    subgraph "Applications"
        VoiceAssistants["Voice Assistants"]
        Accessibility["Accessibility Tools"]
        ContentCreation["Audio Content Creation"]
        Transcription["Transcription Services"]
    end
    
    BARK --> VoiceAssistants
    BARK --> ContentCreation
    Whisper --> Transcription
    Whisper --> Accessibility
    AudioGPT --> ContentCreation
```

Sources: [README.md:318-320]()

## Visual Question Answering

Visual Question Answering (VQA) systems interpret visual content and answer natural language questions about it. These models bridge the gap between visual understanding and language processing.

### Key Visual Question Answering Systems

| System | Description | Features |
|--------|-------------|----------|
| VisualGLM-6B | Open-source multimodal dialogue language model | Supports images, Chinese and English input; based on ChatGLM-6B language model with 62 billion parameters; uses BLIP2-Qformer to bridge visual and language models |
| Multi-modal GPT | Chatbot capable of receiving both visual and language instructions | Based on OpenFlamingo multimodal model; uses various open datasets for visual instruction data; jointly trains visual and language guidance |

Visual QA models enable applications like content description for accessibility, image-based information retrieval, and interactive visual exploration.

```mermaid
graph TD
    subgraph "Visual QA Architecture"
        ImageInput["Image Input"] --> VisualEncoder["Visual Encoder"]
        TextQuery["Text Query"] --> TextEncoder["Text Encoder"]
        
        VisualEncoder --> CrossAttention["Cross-Modal Attention"]
        TextEncoder --> CrossAttention
        
        CrossAttention --> ReasoningModule["Reasoning Module"]
        ReasoningModule --> AnswerGeneration["Answer Generation"]
    end
    
    subgraph "Implemented Models"
        VisualGLM["VisualGLM-6B: ChatGLM-6B + BLIP2-Qformer"]
        MultimodalGPT["Multi-modal GPT: OpenFlamingo-based"]
    end
    
    VisualEncoder -.-> VisualGLM
    CrossAttention -.-> VisualGLM
    CrossAttention -.-> MultimodalGPT
```

Sources: [README.md:321-323]()

## Integration with Other Components

Multimodal LLMs in the funNLP repository interact with other system components, enhancing their functionality and extending their applications.

```mermaid
graph TD
    subgraph "Multimodal LLM (#4)"
        TextToImage["Text-to-Image Models (#4.1)"]
        AudioProcessing["Speech & Audio Processing (#4.2)"]
        VisualQA["Visual Question Answering (#4.3)"]
    end
    
    subgraph "Related Components"
        DocQA["Document Q&A Systems (#3)"]
        LLMTraining["LLM Training & Fine-tuning (#2.2)"]
        PromptEngineering["Prompt Engineering (#2.3)"]
        Industry["Industry Applications (#5)"]
        LLMEval["LLM Evaluation (#2.4)"]
    end
    
    TextToImage --> Industry
    TextToImage --> PromptEngineering
    
    AudioProcessing --> Industry
    
    VisualQA --> DocQA
    VisualQA --> LLMTraining
    
    LLMEval --> TextToImage
```

Multimodal LLMs particularly enhance the capabilities of document Q&A systems by enabling them to process not just text but also images and diagrams within documents. Additionally, they augment industry applications by providing more natural interfaces through speech recognition and generation.

Sources: [README.md:252-267](), [README.md:308-323]()

## Datasets and Training Resources

The repository includes key datasets and training resources for multimodal LLMs:

| Resource | Description | Usage |
|----------|-------------|-------|
| MMC4 | Multimodal dataset with 5.8 billion images, 100 million documents, and 40 billion tokens | Training multimodal models at scale |
| OFA-Chinese | Chinese multimodal unified pre-training model with transformers structure | Foundation for Chinese multimodal applications |
| LLMScore | Framework for evaluating text-to-image generation models using LLMs | Evaluation of generated images at multiple granularity levels |

These resources are crucial for training, evaluating, and comparing the performance of multimodal LLM systems.

Sources: [README.md:321-323](), [README.md:328-336]()

## Future Directions

The field of multimodal LLMs is rapidly evolving, with several emerging trends:

1. **Increased modality integration**: Models that seamlessly handle more types of data beyond the current text, image, and audio capabilities
2. **Improved cross-modal reasoning**: Enhanced ability to reason across different modalities
3. **Reduced computational requirements**: More efficient architectures that can run on consumer hardware
4. **Domain-specific multimodal models**: Specialized models for fields like healthcare, education, and creative industries

As these systems continue to develop, they will likely play an increasingly important role in natural language processing applications, creating more intuitive and powerful human-computer interactions.

Sources: [README.md:308-323]()

---

# Page: Text-to-Image Models

# Text-to-Image Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Introduction

This page provides an overview of text-to-image models referenced in the funNLP repository. Text-to-image models are AI systems that generate visual content from textual descriptions, serving as a key component in multimodal large language models (LLMs). These models enable applications to bridge natural language understanding with visual content generation.

For information about other multimodal capabilities such as speech processing and visual question answering, see the related pages [Speech and Audio Processing](#4.2) and [Visual Question Answering](#4.3).

## Models in the Repository

The funNLP repository references several prominent text-to-image models:

### DeepFloyd IF

DeepFloyd IF is an open-source text-to-image model with strong language understanding capabilities. Its technical architecture consists of:

- A frozen text encoder
- Three consecutive pixel diffusion modules working at different resolutions
- Superior performance metrics with a zero-shot FID score of 6.66 on the COCO dataset

### Stable Diffusion

Stable Diffusion is a widely-used open-source text-to-image model that uses latent diffusion techniques. It has gained popularity due to its balance of quality and computational efficiency, allowing it to run on consumer hardware.

### DALL-E

DALL-E is one of the pioneering text-to-image models developed by OpenAI. It demonstrated the ability to generate diverse and creative visual content from detailed textual descriptions, helping establish the field of text-to-image generation.

### Dalle-mini

Dalle-mini (now known as Craiyon) is a smaller, more accessible version of DALL-E that generates images from text prompts with reduced computational requirements, making it more accessible for wider usage.

Sources: [README.md:313-314](), [README.md:1012]()

## Prompt Generation Tools

### text2image-prompt-generator

The repository includes a specialized tool for generating high-quality prompts for text-to-image models:

```
text2image-prompt-generator: A small model based on GPT-2 trained on 250,000 Midjourney prompts that can generate high-quality prompts for Midjourney
```

This tool helps users create more effective input descriptions that lead to better-quality generated images.

Sources: [README.md:316-317]()

## Free Text-to-Image Services

The repository lists several accessible text-to-image services beyond Midjourney:

| Service Name | Description |
|--------------|-------------|
| Bing Image Creator | Microsoft's AI image generation tool |
| Playground AI | User-friendly AI image creation platform |
| DreamStudio | Official interface for Stable Diffusion |
| Pixlr | Image editor with AI generation capabilities |
| Leonardo AI | AI tool for generating art and illustrations |
| Craiyon | Formerly Dalle-mini, accessible image generation |

These services provide user-friendly interfaces for text-to-image generation without requiring local computational resources or technical expertise.

Sources: [README.md:317-318]()

## Technical Architecture

### General Text-to-Image Diffusion Model Architecture

```mermaid
graph TD
    prompt["Text Prompt"] --> textenc["Text Encoder"]
    textenc --> embed["Text Embeddings"]
    noise["Random Noise"] --> diffmodel["Diffusion Model"]
    embed --> diffmodel
    diffmodel -->|"Iterative Denoising"| latent["Latent Representation"]
    latent --> decoder["Decoder"]
    decoder --> finalimg["Generated Image"]
    
    subgraph pipeline["Text-to-Image Diffusion Pipeline"]
        textenc
        diffmodel
        decoder
    end
```

This diagram illustrates the typical architecture of modern text-to-image diffusion models like Stable Diffusion. The process begins with encoding the text prompt, which conditions a diffusion model that iteratively denoises a random noise input into a latent representation of the desired image, which is then decoded into the final visual output.

Sources: [README.md:313-314]()

## Integration with Multimodal LLMs

Text-to-image models form a critical component of the multimodal LLM ecosystem referenced in the repository:

```mermaid
graph TD
    user["User Input"] --> mllm["Multimodal LLM"]
    
    mllm --> t2i["Text-to-Image"]
    mllm --> t2s["Text-to-Speech"]
    mllm --> vqa["Visual QA"]
    mllm --> s2t["Speech-to-Text"]
    
    t2i --> deepfloyd["DeepFloyd IF"]
    t2i --> stablediff["Stable Diffusion"]
    t2i --> dalle["DALL-E"]
    t2i --> promptgen["text2image-prompt-generator"]
    
    subgraph t2isystem["Text-to-Image Subsystem"]
        deepfloyd
        stablediff
        dalle
        promptgen
    end
    
    deepfloyd --> genimage["Generated Images"]
    stablediff --> genimage
    dalle --> genimage
```

This diagram shows how text-to-image models fit within the broader multimodal AI ecosystem. They represent one capability of multimodal LLMs alongside other modalities such as speech processing and visual question answering.

Sources: [README.md:310-324]()

## Prompt Engineering Process

```mermaid
graph LR
    enduser["User"] -->|"Basic Prompt"| prompttool["text2image-prompt-generator"]
    prompttool -->|"Enhanced Prompt"| model["Text-to-Image Model"]
    model --> output["Generated Image"]
    
    subgraph promptprocess["Prompt Enhancement Process"]
        prompttool
    end
    
    subgraph genmodels["Image Generation Models"]
        model
    end
```

This diagram illustrates the prompt engineering process using specialized tools like `text2image-prompt-generator`. These tools help transform basic user prompts into enhanced, more effective prompts that produce better results from text-to-image models.

Sources: [README.md:316-317]()

## Applications and Use Cases

In the context of NLP applications, text-to-image models enable:

1. **Visual content generation** from natural language descriptions
2. **Multimodal dialogue systems** that can respond with both text and generated images
3. **Enhanced content creation** tools for designers, marketers, and artists
4. **Educational visualization** for complex concepts
5. **Data augmentation** for training other AI models

## Future Directions

As part of the evolving multimodal LLM landscape, text-to-image models continue to advance in several directions:

- Improved resolution and visual quality
- Better adherence to textual instructions
- More efficient architectures requiring less computational resources
- Integration with other modalities for comprehensive AI systems
- Enhanced control over specific aspects of generated images

Sources: [README.md:310-324]()

---

# Page: Speech and Audio Processing

# Speech and Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Introduction

This page documents the speech and audio processing resources indexed in the funNLP repository. These resources include tools for automatic speech recognition (ASR), text-to-speech synthesis (TTS), speech analysis, and audio processing utilities. This guide categorizes and explains these resources to help developers find appropriate tools for their speech and audio processing needs, with a particular focus on Chinese language support.

For information about multimodal language models that incorporate speech and audio capabilities, see [Multimodal LLMs](#4).

## Speech and Audio Processing Ecosystem

The following diagram provides an overview of the speech and audio processing tools and resources referenced in the funNLP repository:

```mermaid
graph TD
    SpeechAudio["Speech and Audio Processing"] --> ASR["Speech Recognition (ASR)"]
    SpeechAudio --> TTS["Text-to-Speech (TTS)"]
    SpeechAudio --> Datasets["Speech Datasets"]
    SpeechAudio --> Analysis["Speech Analysis"]
    SpeechAudio --> AudioUtils["Audio Utilities"]
    SpeechAudio --> Voice["Voice Transformation"]
    
    ASR --> ASRT["ASRT_SpeechRecognition"]
    ASR --> Whisper["Whisper & Whisper-JAX"]
    ASR --> Masr["Masr"]
    ASR --> SpeechAligner["Speech-Aligner"]
    
    TTS --> BARK["BARK"]
    TTS --> Parakeet["Parakeet"]
    TTS --> TransformerTTS["TransformerTTS"]
    TTS --> zhrtvc_tts["zhrtvc (TTS)"]
    
    Datasets --> THCHS30["THCHS30"]
    Datasets --> AIShell["AIShell-1"]
    Datasets --> CommonVoice["Common Voice"]
    Datasets --> CoVoST["CoVoST"]
    Datasets --> Zhvoice["Zhvoice"]
    
    Analysis --> EmotionAnalyzer["Speech Emotion Analyzer"]
    Analysis --> QualityMetrics["Speech Quality Metrics"]
    Analysis --> VisQOL["VisQOL"]
    
    AudioUtils --> Aukit["Aukit"]
    AudioUtils --> Surfboard["Surfboard"]
    AudioUtils --> Audiomentations["Audiomentations"]
    AudioUtils --> AudiosetAugmentor["Audioset Augmentor"]
    
    Voice --> BecomeuYukarin["become-yukarin"]
    Voice --> zhrtvc_vc["zhrtvc (Voice Clone)"]
    
    Phkit["Phkit"] --> TTS
    Phkit --> ASR
```

Sources: [README.md:647-677]()

## Speech Recognition (ASR) Tools

Speech recognition systems convert spoken language into written text. The funNLP repository references several important ASR tools:

| Tool | Description | Language Support |
|------|-------------|------------------|
| ASRT_SpeechRecognition | A deep learning-based system with accompanying datasets | Chinese |
| Whisper | Fast and accurate model with JAX optimization (70x performance improvement) | Multilingual, with auto-language detection |
| Masr | Pre-trained models with high recognition accuracy | Chinese |
| Speech-Aligner | Generates phoneme-level time alignment annotations | Primarily Chinese |

Sources: [README.md:650-652](), [README.md:657-658](), [README.md:659-662]()

## Speech Processing Workflow

A typical workflow for speech processing applications using tools referenced in the funNLP repository:

```mermaid
flowchart LR
    AudioInput["Audio Input"] --> FeatureExtraction["Feature Extraction"]
    FeatureExtraction --> ASR["Speech Recognition"]
    ASR --> TextProcessing["Text Processing"]
    TextProcessing --> TTS["Text-to-Speech"]
    TTS --> AudioOutput["Audio Output"]
    
    subgraph "Feature Extraction Tools"
        Surfboard["Surfboard"]
        Aukit["Aukit"]
    end
    
    subgraph "ASR Tools"
        Whisper["Whisper"]
        ASRT["ASRT_SpeechRecognition"]
        Masr["Masr"]
    end
    
    subgraph "Text Processing"
        Phkit["Phkit"]
        TextNorm["Chinese Text Normalization"]
    end
    
    subgraph "TTS Tools"
        BARK["BARK"]
        Parakeet["Parakeet"]
        zhrtvc["zhrtvc"]
    end
    
    FeatureExtraction --> Surfboard
    FeatureExtraction --> Aukit
    
    ASR --> Whisper
    ASR --> ASRT
    ASR --> Masr
    
    TextProcessing --> Phkit
    TextProcessing --> TextNorm
    
    TTS --> BARK
    TTS --> Parakeet
    TTS --> zhrtvc
    
    subgraph "Speech Analysis"
        EmotionAnalysis["Emotion Analysis"]
        QualityEvaluation["Quality Evaluation"]
    end
    
    AudioInput --> EmotionAnalysis
    AudioInput --> QualityEvaluation
    EmotionAnalysis --> EmotionAnalyzer["Speech Emotion Analyzer"]
    QualityEvaluation --> Metrics["MOSNet, PESQ, STOI"]
    QualityEvaluation --> VisQOL["VisQOL"]
```

Sources: [README.md:647-677](), [README.md:316-319]()

## Text-to-Speech (TTS) Tools

Text-to-speech synthesis systems generate spoken language from written text. The funNLP repository references these TTS tools:

| Tool | Description | Special Features |
|------|-------------|-----------------|
| BARK | Powerful TTS that incorporates emotional cues | Can include prompts like "laughter" that become sounds in the output |
| Parakeet | TTS framework based on PaddlePaddle | Focuses on Chinese speech synthesis |
| TransformerTTS | TensorFlow 2 implementation | Modern architecture for high-quality speech |
| zhrtvc | Chinese voice cloning and speech synthesis | Can clone voices with small amounts of training data |

Sources: [README.md:318-319](), [README.md:663-664](), [README.md:665-666](), [README.md:668-669]()

## Speech and Audio Datasets

The repository references several important speech datasets, particularly for Chinese language:

| Dataset | Description | Size/Coverage |
|---------|-------------|---------------|
| THCHS30 | Tsinghua University Chinese speech dataset | 30 hours of clean speech |
| AIShell-1 | Open source Chinese speech dataset | 170+ hours, 400+ speakers |
| Common Voice | Mozilla's multilingual dataset | 1,400+ hours from 42,000+ contributors |
| CoVoST | Facebook's multilingual speech-to-text translation corpus | Covers 11 languages including Chinese |
| Zhvoice | Comprehensive Chinese speech corpus | 900 hours, 3,200 speakers, 13M words |

Sources: [README.md:651-652](), [README.md:653-654](), [README.md:661-662](), [README.md:671-672]()

## Speech Analysis and Audio Processing Utilities

Tools for analyzing speech characteristics and processing audio files:

| Tool | Purpose | Key Features |
|------|---------|-------------|
| Speech Emotion Analyzer | Detect emotions in speech | ML-based emotion classification |
| Speech Quality Metrics | Evaluate speech quality | Includes MOSNet, BSSEval, STOI, PESQ, SRMR |
| VisQOL | Audio quality perception | Objective, full-reference metric |
| Aukit | Speech processing toolkit | Denoising, format conversion, feature extraction |
| Surfboard | Audio feature extraction | Python package for comprehensive analysis |
| Audiomentations | Audio data augmentation | Enhances training datasets |
| Audioset Augmentor | Audio enhancement | Based on the large-scale Audioset dataset |

Sources: [README.md:656-657](), [README.md:659-660](), [README.md:667-668](), [README.md:669-670](), [README.md:666-667](), [README.md:674-675](), [README.md:675-676]()

## Voice Transformation and Phoneme Processing

Tools for voice conversion, cloning, and phoneme processing:

| Tool | Purpose | Key Features |
|------|---------|-------------|
| become-yukarin | Voice transformation | Converts voice characteristics between speakers |
| zhrtvc | Voice cloning | Chinese voice cloning with small training data |
| Phkit | Phoneme processing toolkit | Chinese phonemes, English phonemes, text-to-pinyin conversion |

Sources: [README.md:676-677](), [README.md:668-669](), [README.md:670-671]()

## Integration with Multimodal LLMs

Recent developments in large language models have led to multimodal capabilities that incorporate speech and audio. The funNLP repository references several important tools in this space:

| Tool | Description | Capabilities |
|------|-------------|-------------|
| AudioGPT | Understanding and generating speech, music, sound, and talking head | Comprehensive audio content generation |
| Whisper-JAX | Optimized version of Whisper | 70x performance improvement over original |
| BARK | Text-to-speech with emotion support | Can be integrated with LLM outputs |

For more information on multimodal LLMs, see the [Multimodal LLMs](#4) page.

Sources: [README.md:315-316](), [README.md:319-320](), [README.md:318-319]()

## Laugh Detection

Among the specialized audio processing tools, the funNLP repository includes a laugh detection system that can identify laughter in audio recordings. This can be useful for sentiment analysis, audience response measurement, and creating more natural human-computer interactions.

Sources: [README.md:652-653]()

## Text Normalization for Speech Recognition

For effective speech recognition and synthesis, text normalization is essential. The funNLP repository references tools specifically designed for Chinese text normalization focused on speech recognition applications.

Sources: [README.md:658-659]()

## Pronunciation Dictionaries

The repository includes resources for pronunciation dictionaries that support ASR and TTS systems:

| Resource | Description | Coverage |
|----------|-------------|----------|
| ASR Speech Dictionary | Large vocabulary for speech recognition | Chinese |
| Multilingual Pronunciation | Pronunciation dictionaries for speech recognition | Chinese/English |
| Phrase-pinyin-data | Data for multi-syllable word pronunciation | Chinese |

Sources: [README.md:655-656](), [README.md:660-661](), [README.md:424-425]()

---

# Page: Visual Question Answering

# Visual Question Answering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This document covers the Visual Question Answering (VQA) technology within the funNLP repository. Visual Question Answering systems are designed to answer natural language questions about visual content (images). Unlike traditional text-only question answering (covered in [Document Q&A Systems](#3)), VQA models must understand both visual and textual inputs, bridging the gap between computer vision and natural language processing. This page focuses on key VQA models, their architectures, implementations, and applications.

For text-to-image generation technologies, see [Text-to-Image Models](#4.1). For speech and audio processing capabilities, see [Speech and Audio Processing](#4.2).

## What is Visual Question Answering?

Visual Question Answering is a complex AI task requiring a system to:
1. Process and understand the content of an image
2. Comprehend a natural language question about that image 
3. Generate a relevant, accurate textual answer based on both inputs

VQA systems represent a significant advancement in multimodal understanding, as they must effectively bridge vision and language domains.

```mermaid
flowchart LR
    subgraph "Visual Question Answering"
        Image["Image Input"]
        Question["Question Input"]
        Model["VQA Model"]
        Answer["Text Answer"]

        Image --> Model
        Question --> Model
        Model --> Answer
    end
```

Sources: [README.md:309-324]()

## VQA System Architecture

Most modern Visual Question Answering systems follow a multimodal architecture that processes visual and textual inputs separately before fusing them together. The general architecture of these systems typically includes the following components:

```mermaid
flowchart TB
    subgraph "VQA System Architecture"
        Image["Image Input"]
        Question["Question Input"]
        
        subgraph "Visual Encoder"
            VisEmbed["Vision Encoder (CNN/ViT)"]
            VisFeatures["Visual Features"]
        end
        
        subgraph "Text Encoder"
            TextEmbed["Text Encoder (BERT/LLM)"]
            TextFeatures["Text Features"]
        end
        
        subgraph "Multimodal Fusion"
            Fusion["Cross-Modal Attention"]
            Joint["Joint Representation"]
        end
        
        subgraph "Answer Generation"
            Decoder["Decoder/LLM"]
            Answer["Generated Answer"]
        end
        
        Image --> VisEmbed
        VisEmbed --> VisFeatures
        Question --> TextEmbed
        TextEmbed --> TextFeatures
        
        VisFeatures --> Fusion
        TextFeatures --> Fusion
        Fusion --> Joint
        Joint --> Decoder
        Decoder --> Answer
    end
```

Sources: [README.md:309-324]()

The key components include:

1. **Visual Encoder**: Processes the input image to extract visual features using computer vision models like Convolutional Neural Networks (CNNs) or Vision Transformers (ViT)

2. **Text Encoder**: Processes the input question to extract textual features using language models like BERT or another LLM

3. **Multimodal Fusion**: Combines the visual and textual features to create a joint representation, often using cross-modal attention mechanisms

4. **Answer Generation**: Processes the joint representation to generate a natural language answer to the question

## Key Models and Implementations

The funNLP repository highlights several notable Visual Question Answering models:

### VisualGLM-6B

VisualGLM-6B is an open-source multimodal dialogue language model that supports image understanding with Chinese and English text interaction. It's based on the ChatGLM-6B language model with 6.2 billion parameters and uses BLIP2-Qformer to bridge the visual model with the language model, totaling 7.8 billion parameters overall.

```mermaid
flowchart TB
    subgraph "VisualGLM-6B Architecture"
        Image["Input Image"]
        Question["Input Question"]
        
        subgraph "Visual Processing"
            VisEnc["Vision Encoder"]
            Qformer["BLIP2-Qformer"]
            VisFeats["Visual Features"]
        end
        
        subgraph "Language Processing"
            ChatGLM["ChatGLM-6B (6.2B params)"]
            Answer["Generated Answer"]
        end
        
        Image --> VisEnc
        VisEnc --> Qformer
        Qformer --> VisFeats
        VisFeats --> ChatGLM
        Question --> ChatGLM
        ChatGLM --> Answer
    end
```

Sources: [README.md:323-324]()

Key features of VisualGLM-6B:
- Open-source, multimodal dialogue model
- Supports both image understanding and text generation
- Bilingual capabilities (Chinese and English)
- Based on ChatGLM-6B with 6.2 billion parameters
- Uses BLIP2-Qformer as a bridge between vision and language models
- Total model size of 7.8 billion parameters

### Multi-modal GPT

Multi-modal GPT is another VQA implementation mentioned in the funNLP repository. It's designed to simultaneously receive and process both visual and language instructions. Based on the OpenFlamingo multimodal model, it uses various open datasets for training on visual guidance tasks and combines training for visual and language guidance to improve model performance.

```mermaid
flowchart TB
    subgraph "Multi-modal GPT"
        Image["Input Image"]
        Instruction["Visual/Language Instruction"]
        
        subgraph "OpenFlamingo Base"
            VisEnc["Vision Encoder"]
            LangEnc["Language Encoder"]
            CrossAttn["Cross-Attention Layers"]
        end
        
        subgraph "Training Components"
            VisualData["Visual Guidance Data"]
            JointTrain["Joint Training"]
        end
        
        subgraph "Output"
            Response["Generated Response"]
        end
        
        Image --> VisEnc
        Instruction --> LangEnc
        VisEnc --> CrossAttn
        LangEnc --> CrossAttn
        VisualData --> JointTrain
        CrossAttn --> JointTrain
        JointTrain --> Response
    end
```

Sources: [README.md:314-315]()

Key features of Multi-modal GPT:
- Based on OpenFlamingo multimodal model
- Trained on various open datasets for visual guidance
- Jointly trained for visual and language instructions
- Designed to improve model performance through integrated training

## Integration with Other Multimodal Systems

Visual Question Answering is part of a broader ecosystem of multimodal LLM technologies in the funNLP repository. The following diagram illustrates how VQA relates to other multimodal components:

```mermaid
graph TD
    subgraph "Multimodal LLM Integration"
        MultimodalLLM["Multimodal LLM"]
        
        TextToImage["Text-to-Image"]
        TextToSpeech["Text-to-Speech"]
        SpeechToText["Speech-to-Text"]
        VisualQA["Visual Question Answering"]
        
        MultimodalLLM --> TextToImage
        MultimodalLLM --> TextToSpeech
        MultimodalLLM --> SpeechToText
        MultimodalLLM --> VisualQA
        
        TextToImage --> DeepFloyd["DeepFloyd IF"]
        TextToImage --> StableDiffusion["Stable Diffusion"]
        TextToImage --> DALLE["DALL-E"]
        
        TextToSpeech --> BARK["BARK"]
        
        SpeechToText --> Whisper["Whisper"]
        SpeechToText --> AudioGPT["AudioGPT"]
        
        VisualQA --> VisualGLM["VisualGLM-6B"]
        VisualQA --> MultiModalGPT["Multi-modal GPT"]
        
        MMC4["MMC4 Dataset"] --> MultimodalLLM
    end
```

Sources: [README.md:309-324]()

This integration allows for comprehensive multimodal applications where different modalities can work together to process and generate various types of content.

## Applications and Use Cases

Visual Question Answering systems have numerous practical applications:

| Application | Description | Example Use Case |
|-------------|-------------|-----------------|
| Educational Tools | Help students understand visual content through interactive Q&A | Explaining diagrams in textbooks |
| Accessibility | Aid visually impaired users by describing images | Converting visual information to spoken descriptions |
| E-commerce | Answer product-related questions based on product images | "Does this shirt come in blue?" |
| Medical Analysis | Assist healthcare professionals with medical image interpretation | "Is there evidence of pneumonia in this chest X-ray?" |
| Data Analysis | Extract insights from charts and graphs through natural language | "What's the trend shown in this graph?" |
| Content Moderation | Identify and analyze problematic visual content | "Does this image contain inappropriate content?" |

Sources: [README.md:309-324]()

## Challenges and Future Directions

Despite significant progress, Visual Question Answering systems face several challenges:

1. **Reasoning Complexity**: Many questions require complex reasoning about spatial relationships, causal connections, or abstract concepts that are difficult for current models to handle

2. **Domain Knowledge**: Specialized domains (medical, legal, technical) require extensive domain knowledge beyond general visual understanding

3. **Bias and Fairness**: Models may reflect or amplify biases present in training data, leading to unfair or inaccurate answers for underrepresented groups

4. **Multimodal Alignment**: Aligning visual and textual representations remains challenging, especially for nuanced understanding

Future directions in VQA research include:
- Improved reasoning capabilities through specialized architectures
- Better integration with external knowledge sources
- More efficient and smaller models for edge deployment
- Enhanced evaluation metrics that better capture human judgment
- Integration with other modalities beyond vision and text

Sources: [README.md:309-324]()

## Conclusion

Visual Question Answering represents a significant advancement in multimodal AI capabilities, bridging computer vision and natural language processing to enable systems that can answer questions about visual content. The funNLP repository includes notable implementations like VisualGLM-6B and Multi-modal GPT, which demonstrate how modern VQA systems can integrate large language models with visual processing capabilities. As multimodal understanding continues to advance, VQA systems will likely play an increasingly important role in creating more intuitive and capable AI interfaces.

---

# Page: Industry Applications

# Industry Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This document provides an overview of how Large Language Models (LLMs) are being applied across different industry verticals. It focuses on domain-specific LLM implementations that have been adapted or fine-tuned for particular industry use cases, including healthcare, legal, financial services, sales, content creation, and software development. 

For general information about LLM models and frameworks, see [LLM Models and Frameworks](#2.1). For document question-answering systems that can be applied across industries, see [Document Q&A Systems](#3).

## Domain Adaptation of LLMs

Industry applications typically require LLMs to be adapted to domain-specific knowledge and terminology. This is commonly achieved through fine-tuning techniques on specialized data.

### Domain Adaptation Approaches

```mermaid
flowchart TB
    BaseLLM["Base LLM Model"]
    DomainData["Domain-Specific Data"]
    FinetuningTechniques["Fine-tuning Techniques"]
    DomainExpertise["Domain Expertise"]
    
    DomainLLM["Domain-Specific LLM"]
    
    BaseLLM --> |"Select Base Model"| FinetuningProcess
    DomainData --> |"Curate & Prepare"| FinetuningProcess
    FinetuningTechniques --> |"Apply"| FinetuningProcess
    DomainExpertise --> |"Guide & Validate"| FinetuningProcess
    
    subgraph FinetuningProcess["Domain Adaptation Process"]
        direction TB
        DataPrepare["Data Preparation"]
        ModelConfig["Model Configuration"]
        Training["Training/Fine-tuning"]
        Evaluation["Domain-Specific Evaluation"]
        Deployment["Deployment & Monitoring"]
        
        DataPrepare --> ModelConfig
        ModelConfig --> Training
        Training --> Evaluation
        Evaluation --> Deployment
    end
    
    FinetuningProcess --> DomainLLM
```

Sources: [README.md:202-285]()

### Key Benefits of Domain-Specific LLMs

| Benefit | Description |
|---------|-------------|
| Domain Terminology | Better understanding and generation of industry-specific vocabulary |
| Specialized Knowledge | Incorporation of domain knowledge not present in general models |
| Task Optimization | Performance optimized for industry-specific tasks |
| Reduced Hallucination | Lower rate of factual errors in domain-specific content |
| Regulatory Compliance | Ability to adhere to industry regulations and guidelines |

Sources: [README.md:268-285]()

## Healthcare and Medical Applications

The medical domain has seen significant adoption of LLMs for specialized applications, from clinical decision support to medical knowledge access.

### Medical LLM Ecosystem

```mermaid
graph TD
    subgraph "Medical LLM Applications"
        MedicalQA["Medical Q&A Systems"]
        ClinicalSupport["Clinical Decision Support"]
        MedicalKG["Medical Knowledge Graphs"]
        MedicalChat["Medical Chatbots"]
        ResearchAssistant["Medical Research Assistant"]
    end
    
    subgraph "Medical LLM Models"
        MedicalGPT["MedicalGPT-zh"]
        HuaTuo["HuaTuo (Llama-Med-Chinese)"]
        ChatDoctor["ChatDoctor"]
    end
    
    subgraph "Medical Data Resources"
        MedicalDialogue["Chinese Medical Dialogue Data"]
        MedicalKGData["Medical Knowledge Graphs"]
        COVID["COVID-19 Datasets"]
    end
    
    MedicalGPT --> MedicalQA
    MedicalGPT --> ClinicalSupport
    HuaTuo --> MedicalQA
    HuaTuo --> MedicalKG
    ChatDoctor --> MedicalChat
    
    MedicalDialogue --> MedicalGPT
    MedicalDialogue --> ChatDoctor
    MedicalKGData --> HuaTuo
    MedicalKGData --> MedicalKG
    COVID --> ClinicalSupport
    COVID --> ResearchAssistant
```

Sources: [README.md:274-278](), [README.md:282-283](), [README.md:989-996]()

### Notable Medical LLMs

1. **MedicalGPT-zh**: A Chinese medical general language model based on consensus texts and clinical guidelines from 28 departments, enhancing the model's medical domain knowledge and dialogue capabilities.

2. **HuaTuo (Llama-Med-Chinese)**: A fine-tuned variant of LLaMA based on Chinese medical knowledge, targeted at improving medical question answering and diagnosis assistance.

3. **ChatDoctor**: A medical chatbot model fine-tuned on LLaMA using medical domain knowledge including data on approximately 700 diseases and 5,000 doctor-patient conversation records.

Sources: [README.md:274-278](), [README.md:282-283]()

### Medical Data Resources

1. **Chinese Medical Dialogue Data**: A collection of Chinese medical dialogue datasets for training medical conversational AI.

2. **Medical QA Dataset**: A comprehensive medical dialogue dataset containing 1.1 million medical consultations and 4 million doctor-patient dialogues.

3. **COVID-19 Related Data**: Datasets related to COVID-19 and other types of pneumonia, including dialogue data and open data sources from institutions like Tsinghua University.

Sources: [README.md:994-996]()

## Legal Applications

Legal domain LLMs help with legal research, document analysis, and regulatory compliance by understanding legal terminology and reasoning.

### Legal LLM Applications

```mermaid
flowchart LR
    subgraph "Legal LLM Models"
        LaWGPT["LaWGPT"]
        CrimeLegal["CrimeKgAssitant"]
        FinanceLegal["Financial-Legal Chatbot"]
    end
    
    subgraph "Legal Data Resources"
        LegalCorp["Legal Document Corpus"]
        CrimeKG["Crime Knowledge Graph"]
        LawPapers["Legal Intelligent Literature"]
    end
    
    subgraph "Legal Applications"
        DocAnalysis["Legal Document Analysis"]
        QASystem["Legal Q&A"]
        Compliance["Regulatory Compliance"]
        ContractAnalysis["Contract Analysis"]
        RiskAssessment["Risk Assessment"]
    end
    
    LaWGPT --> DocAnalysis
    LaWGPT --> QASystem
    LaWGPT --> Compliance
    
    CrimeLegal --> QASystem
    CrimeLegal --> RiskAssessment
    
    FinanceLegal --> QASystem
    FinanceLegal --> ContractAnalysis
    
    LegalCorp --> LaWGPT
    CrimeKG --> CrimeLegal
    LawPapers --> LaWGPT
```

Sources: [README.md:284](), [README.md:1002-1006]()

### Notable Legal LLMs

1. **LaWGPT**: A series of open-source large language models based on Chinese legal knowledge.

2. **CrimeKgAssitant**: A legal knowledge graph project containing 856 crime-related concepts and prediction models trained on 2.8 million crime-related records. Supports 13 types of legal Q&A.

3. **Financial-Legal Chatbot**: A chatbot based on the financial and judicial domains (with casual conversation capabilities).

Sources: [README.md:284](), [README.md:1003-1005]()

## Financial Applications

Finance industry applications leverage LLMs for sentiment analysis, investment research, and financial document processing.

### Financial Sentiment Analysis

One notable application utilizes ChatGPT to analyze sentiment in news reports about listed companies. When applied to stock market trading (options) over a 15-month period, this approach generated a 500% return in historical data tests. The study found that ChatGPT's sentiment analysis capabilities surpassed traditional methods and showed positive correlation with stock market returns.

Sources: [README.md:271-273]()

### Financial Data Extraction and Analysis Tools

1. **Open financial data extraction tools**: Tools for extracting investment data from financial documents and reports.

2. **Financial NLP Research Resources**: Comprehensive lists of resources for natural language processing research in the financial domain.

Sources: [README.md:979-983]()

### Financial Knowledge Graphs

Small-scale financial knowledge graph construction demonstration workflows that provide structured financial information and relationships for analysis and query.

Sources: [README.md:983]()

## Content Creation and Creative Industries

LLMs are dramatically changing content creation workflows across various creative industries.

### AI-Assisted Content Creation

```mermaid
graph TD
    subgraph "Content Creation Applications"
        direction LR
        PPT["MagicSlides (AI PowerPoint)"]
        TitleGen["ChatGenTitle (Paper Title Generator)"]
        ContentSum["Text Summarization"]
        ImgGen["Text-to-Image Generation"]
    end
    
    subgraph "Input and Workflow"
        direction LR
        TextInput["Text Input"]
        Prompting["Prompt Engineering"]
        Models["Domain-Specific Models"]
        Output["Generated Content"]
    end
    
    TextInput --> Prompting
    Prompting --> Models
    Models --> Output
    
    Models --> PPT
    Models --> TitleGen
    Models --> ContentSum
    Models --> ImgGen
```

Sources: [README.md:276-277](), [README.md:280-281]()

### Notable Creative Applications

1. **MagicSlides**: AI-powered PowerPoint presentation generation tool that can create presentations from text input, supporting up to 2,500 characters. The free version allows creating 3 presentations per month.

2. **ChatGenTitle**: A paper title generation model fine-tuned on the LLaMA model using information from millions of arXiv papers.

3. **Regex.ai**: A WYSIWYG AI-based regular expression generator that automatically creates regular expressions by simply selecting the data, providing multiple ways to extract data.

Sources: [README.md:276-277](), [README.md:280-282]()

## Programming and Software Development

LLMs have proven particularly effective in coding assistance, code generation, and translation between programming languages.

### Programming LLM Applications

```mermaid
flowchart TD
    CodeLLM["Programming Language Models"]
    
    subgraph "Base Models"
        direction LR
        StarCoder["StarCoder"]
        CodeGen2["CodeGen2"]
        CodeGPT["CodeGPT"]
    end
    
    subgraph "Use Cases"
        direction LR
        CodeGen["Code Generation"]
        CodeTrans["Code Translation"]
        CodeComplete["Code Completion"]
        CodeUnderstand["Code Understanding"]
    end
    
    CodeLLM --> StarCoder
    CodeLLM --> CodeGen2
    CodeLLM --> CodeGPT
    
    StarCoder --> CodeGen
    StarCoder --> CodeComplete
    StarCoder --> CodeUnderstand
    
    CodeGen2 --> CodeGen
    CodeGen2 --> CodeUnderstand
    
    CodeGPT --> CodeGen
    CodeGPT --> CodeTrans
    
    CodeTrans -.-> |"Implemented by"| AICodTrans["AI Code Translator"]
```

Sources: [README.md:273-275](), [README.md:279-280](), [README.md:284]()

### Notable Programming LLMs and Tools

1. **StarCoder**: A programming language generation model by BigCode (a collaboration between ServiceNow Inc. and Hugging Face Inc.). The core version, StarCoderBase, has 15.5 billion parameters, supports over 80 programming languages, and has an 8192-token context window.

2. **CodeGen2**: A code generation model focused on programming and natural languages.

3. **AI Code Translator**: A tool that helps translate code from one programming language to another, leveraging ChatGPT's capabilities (especially GPT-4) for high-quality translations.

4. **CodeGPT**: A model designed to improve programming capabilities, trained on 32,000 Chinese programming dialogues generated by GPT.

Sources: [README.md:273-275](), [README.md:279-280](), [README.md:284]()

## Sales and Business Applications

Business-focused LLM applications help automate and enhance various business functions from sales to customer service.

### SalesGPT

SalesGPT is a context-aware sales assistant that leverages LLMs to automate sales development representative activities such as outbound sales calls. It provides a pipeline for dealing with tasks like outreach and qualification.

Sources: [README.md:277-278]()

## Cross-Industry Application Frameworks

Several frameworks and approaches can be applied across multiple industries to implement domain-specific LLM applications.

### LangChain-ChatGLM-Webui

```mermaid
graph TD
    subgraph "System Components"
        LangChain["LangChain"]
        ChatGLM["ChatGLM-6B Series Models"]
        WebUI["Web Interface"]
        DocumentProcessor["Document Processor"]
        Embedding["Embedding Models"]
    end
    
    subgraph "Document Types"
        direction LR
        TXT["TXT Files"]
        DOCX["DOCX Files"]
        MD["MD Files"]
        PDF["PDF Files"]
    end
    
    subgraph "Embedding Models"
        direction LR
        TextVec["text2vec-large-chinese"]
        Ernie["ernie-3.0-base-zh"]
        ErnieNano["ernie-3.0-nano-zh"]
    end
    
    TXT --> DocumentProcessor
    DOCX --> DocumentProcessor
    MD --> DocumentProcessor
    PDF --> DocumentProcessor
    
    DocumentProcessor --> Embedding
    
    TextVec --> Embedding
    Ernie --> Embedding
    ErnieNano --> Embedding
    
    LangChain --> ApplicationSystem
    ChatGLM --> ApplicationSystem
    Embedding --> ApplicationSystem
    
    ApplicationSystem --> WebUI
    
    subgraph ApplicationSystem["Application System"]
        direction TB
        KnowledgeBase["Private Knowledge Base"]
        QASystem["Question Answering"]
    end
```

Sources: [README.md:284-286]()

LangChain-ChatGLM-Webui is a web interface inspired by langchain-ChatGLM that utilizes LangChain and ChatGLM-6B series models to create a web UI providing large model applications based on local knowledge. It supports uploading text formats including txt, docx, md, and pdf, and offers various model files including ChatGLM-6B series, Belle series, and embedding models like GanymedeNil/text2vec-large-chinese, nghuyong/ernie-3.0-base-zh, and nghuyong/ernie-3.0-nano-zh.

Sources: [README.md:285-286]()

## Future Trends in Industry Applications

The future of industry-specific LLM applications will likely see:

1. **Deeper domain specialization**: More fine-tuned models for niche industry segments
2. **Multimodal capabilities**: Integration of text with images, audio, and other data types
3. **Enhanced factual grounding**: Better connection to industry-specific knowledge bases and real-time data
4. **Improved alignment**: Models that better adhere to industry-specific ethical and regulatory requirements
5. **Greater customization**: Tools that allow non-technical domain experts to adapt models to their needs

Sources: [README.md:268-286](), [README.md:979-1006]()

## Conclusion

Industry-specific applications of LLMs are rapidly evolving across multiple sectors, with specialized models being developed for healthcare, legal, financial, programming, and other domains. These applications leverage domain-specific data and expertise to enhance the capabilities of base LLMs for particular industry use cases. The continued development of these applications is expected to significantly impact productivity and knowledge work across industries.

---

# Page: Medical Applications

# Medical Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This document covers the medical applications of natural language processing (NLP) within the funNLP repository. It explores language models, datasets, tools, and resources specifically designed for healthcare and medical domains. The focus is on Chinese medical NLP resources, medical dialogue systems, entity recognition, knowledge graphs, and specialized language models for medical applications.

## Overview of Medical NLP Resources

The funNLP repository contains a diverse collection of medical NLP resources, ranging from specialized language models to comprehensive datasets and knowledge graph tools. These resources facilitate various medical text processing tasks including medical entity recognition, healthcare chatbots, medical knowledge management, and clinical text mining.

### Medical NLP Resource Ecosystem

```mermaid
graph TD
    subgraph "Medical NLP Ecosystem"
        MedNLP["Medical NLP Resources"]
        
        MedNLP --> Models["Medical Language Models"]
        MedNLP --> KG["Knowledge Graphs"]
        MedNLP --> Dialogue["Medical Dialogue Systems"]
        MedNLP --> NER["Medical Entity Recognition"]
        MedNLP --> COVID["COVID-19 Resources"]
        
        Models --> MedicalGPT["MedicalGPT-zh"]
        Models --> HuaTuo["HuaTuo-Llama"]
        Models --> ChatDoctor["ChatDoctor"]
        
        KG --> MedKG["Medical Knowledge Graph QA"]
        
        NER --> MedicalNER["Medical Entity Recognition Models"]
        
        Dialogue --> ChineseMedDialogue["Chinese Medical Dialogue Dataset"]
        Dialogue --> LargeScaleMedDialogue["Large-scale Medical Dialogue Dataset (1.1M+ consultations)"]
    end
```

Sources: [README.md:274-285]()(Medical language models), [README.md:989-996]()(Medical NLP resources)

## Medical Language Models

The repository includes several specialized language models fine-tuned for medical applications, with particular emphasis on Chinese medical knowledge.

### Key Medical Language Models

| Model Name | Description | Link Reference |
|------------|-------------|----------------|
| MedicalGPT-zh | Chinese medical general language model based on consensus texts from 28 medical departments to enhance medical domain knowledge and dialogue capabilities | [README.md:275]()(Line reference) |
| HuaTuo (华驼) | Fine-tuned LLaMA model based on Chinese medical knowledge | [README.md:278]()(Line reference) |
| ChatDoctor | A medical chat model fine-tuned on LLaMA with medical domain knowledge, incorporating data from ~700 diseases and ~5000 doctor-patient dialogue records | [README.md:283]()(Line reference) |

### Medical LLM Architecture and Training Flow

```mermaid
flowchart TD
    subgraph "Medical LLM Development Process"
        BaseModel["Base Language Model (LLaMA, BERT, etc.)"]
        MedicalCorpus["Medical Corpus"]
        DepartmentalData["Departmental Medical Consensus"]
        ClinicalDialogues["Doctor-Patient Dialogues"]
        DiseaseData["Disease Information"]
        
        BaseModel --> FineTuning["Domain-Specific Fine-tuning"]
        MedicalCorpus --> FineTuning
        DepartmentalData --> MedicalCorpus
        ClinicalDialogues --> MedicalCorpus
        DiseaseData --> MedicalCorpus
        
        FineTuning --> MedicalLLM["Medical Language Model"]
        
        MedicalLLM --> Applications["Medical Applications"]
        
        Applications --> Diagnosis["Clinical Decision Support"]
        Applications --> QA["Medical Q&A"]
        Applications --> Information["Medical Information Extraction"]
        Applications --> Summary["Medical Text Summarization"]
    end
```

Sources: [README.md:275-283]()(Medical language models)

## Medical Knowledge Graphs and Entity Recognition

The repository contains tools for constructing medical knowledge graphs and performing medical entity recognition, which serve as the foundation for advanced medical information systems.

### Medical Knowledge Graph and QA System Architecture

```mermaid
flowchart LR
    subgraph "Medical Knowledge Graph and QA System"
        User["User"] -- "Medical Query" --> Interface["QA Interface"]
        Interface -- "Process Query" --> KnowledgeGraph["Medical Knowledge Graph"]
        KnowledgeGraph -- "Retrieve Answer" --> Interface
        Interface -- "Medical Response" --> User
        
        MedicalCorpus[(Medical Text Corpus)] --> EntityExtraction["Entity Extraction (MedicalNER)"]
        EntityExtraction --> KnowledgeGraph
        
        RelationshipData[(Medical Relationship Data)] --> RelationshipExtraction["Relationship Extraction"]
        RelationshipExtraction --> KnowledgeGraph
        
        KnowledgeGraph --- QASystemOnMedicalKG["QASystemOnMedicalKG"]
        KnowledgeGraph --- QASystemOnMedicalGraph["QASystemOnMedicalGraph"]
    end
```

Sources: [README.md:521-522]()(Medical knowledge graph QA systems), [README.md:993]()(Medical entity recognition models)

### Medical Entity Recognition Resources

The repository provides resources for identifying and extracting medical entities from text, which is crucial for building medical knowledge bases and information retrieval systems.

| Resource | Description | Link Reference |
|----------|-------------|----------------|
| Medical Entity Recognition Models | Models for extracting medical entities from text, including dictionaries and annotated corpus | [README.md:495]()(Line reference) |
| Medical NER for Knowledge Graphs | Named entity recognition tools specialized for Chinese medical knowledge graphs | [README.md:538]()(Line reference) |
| LSTM-CRF Medical | Models for medical entity recognition based on Python | [README.md:993]()(Line reference) |

Sources: [README.md:495]()(Medical entity recognition), [README.md:538]()(Medical NER for knowledge graphs), [README.md:993]()(LSTM-CRF Medical)

## Medical Dialogue Systems

The repository includes several medical dialogue datasets and systems, which can be used to build healthcare chatbots and virtual assistants.

### Medical Dialogue Resources

| Resource | Description | Size | Link Reference |
|----------|-------------|------|----------------|
| Chinese Medical Dialogue Data | Chinese medical dialogue dataset for training healthcare chatbots | Not specified | [README.md:608]()(Line reference) |
| Large-scale Medical Dialogue Dataset | Comprehensive medical consultation dataset | 1.1M+ consultations, 4M+ dialogues | [README.md:994]()(Line reference) |
| COVID-19 Dialogue Dataset | Dialogue dataset focused on COVID-19 and other types of pneumonia | Not specified | [README.md:995]()(Line reference) |

### Medical Dialogue System Workflow

```mermaid
sequenceDiagram
    participant Patient as "Patient"
    participant ChatSystem as "Medical Dialogue System"
    participant KnowledgeBase as "Medical Knowledge Base"
    participant Model as "Medical Language Model"
    
    Patient->>ChatSystem: Ask medical question
    ChatSystem->>Model: Process query
    Model->>KnowledgeBase: Retrieve relevant information
    KnowledgeBase-->>Model: Return medical knowledge
    Model->>ChatSystem: Generate response
    ChatSystem->>Patient: Provide medical advice
    Note right of ChatSystem: Systems like ChatDoctor utilize<br/>doctor-patient dialogue records<br/>to improve response quality
```

Sources: [README.md:608-609]()(Chinese medical dialogue data), [README.md:994-995]()(Medical dialogue datasets)

## COVID-19 Related Resources

The repository contains specific resources related to COVID-19 research, including dialogue datasets and knowledge sources.

| Resource | Description | Link Reference |
|----------|-------------|----------------|
| COVID-19 Chinese Medical Dialogue Dataset | Dialogue dataset focused on COVID-19 and other types of pneumonia | [README.md:995]()(Line reference) |
| Open Data Sources for COVID-19 | Collection of data sources from Tsinghua University and other institutions | [README.md:995]()(Line reference) |

Sources: [README.md:995]()(COVID-19 related data)

## Comprehensive Chinese Medical NLP Resources

The repository includes a curated list of Chinese medical NLP resources, which provides a centralized reference for researchers and practitioners in the field.

| Resource | Description | Link Reference |
|----------|-------------|----------------|
| Awesome Chinese Medical NLP | Compilation of public resources for Chinese medical NLP | [README.md:989]()(Line reference) |

This resource serves as an excellent starting point for anyone interested in Chinese medical NLP, as it aggregates various datasets, models, and tools in one place.

Sources: [README.md:989]()(Chinese medical NLP resources)

## Integration with Other NLP Components

Medical NLP applications in the funNLP repository can be integrated with other components to create comprehensive healthcare information systems.

```mermaid
graph TD
    subgraph "Medical NLP Integration"
        MedicalNLP["Medical NLP Components"]
        
        MedicalNLP --> KG["Knowledge Graphs"]
        MedicalNLP --> NER["Named Entity Recognition"]
        MedicalNLP --> QA["Question Answering"]
        MedicalNLP --> LLM["Language Models"]
        
        KG --> MedicalKG["Medical Knowledge Graph"]
        NER --> MedicalNER["Medical Entity Recognition"]
        QA --> MedicalQA["Medical QA System"]
        LLM --> MedicalLLM["Medical Language Models"]
        
        MedicalNER --> MedicalKG
        MedicalKG --> MedicalQA
        MedicalLLM --> MedicalQA
        
        Datasets["Medical Datasets"] --> MedicalNER
        Datasets --> MedicalLLM
        
        MedicalQA --> Applications["Healthcare Applications"]
        Applications --> Diagnosis["Clinical Decision Support"]
        Applications --> PatientService["Patient Service Chatbots"]
        Applications --> MedicalResearch["Medical Research Assistance"]
        Applications --> MedicalSummarization["Medical Text Summarization"]
    end
```

Sources: [README.md:989-996]()(Medical NLP resources and applications)

## Conclusion

The funNLP repository provides a rich collection of resources for medical NLP applications, with a particular focus on Chinese medical language processing. These resources enable researchers and developers to build sophisticated healthcare information systems, medical chatbots, clinical decision support tools, and other applications that leverage natural language processing in the medical domain.

The combination of specialized language models, comprehensive dialogue datasets, knowledge graph tools, and entity recognition capabilities offers a solid foundation for developing advanced medical NLP applications that can benefit healthcare providers and patients alike.

---

# Page: Legal Applications

# Legal Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This page documents the legal applications of natural language processing (NLP) in the funNLP repository. It covers tools, models, and resources for legal text processing, legal knowledge graphs, question answering systems, and other NLP applications in the legal domain. The focus is primarily on Chinese legal NLP resources, although some cross-language tools are also included. For industry applications in other domains, see [Medical Applications](#5.1) and [Other Domain-Specific Applications](#5.3).

## Overview of Legal NLP Applications

Legal natural language processing applies NLP techniques to legal documents, case law, regulations, and other legal texts. These applications help legal professionals, researchers, and ordinary citizens navigate complex legal information, extract insights, and automate routine legal tasks.

```mermaid
flowchart TD
    subgraph "Legal NLP Applications"
        A["Legal Text Processing"] --> B["Legal Information Extraction"]
        B --> C["Legal Knowledge Graph Construction"]
        C --> D["Legal Question Answering Systems"]
        B --> E["Named Entity Recognition"]
        A --> F["Legal Document Analysis"]
        F --> G["Text Classification"]
        F --> H["Summarization"]
        C --> I["Legal Reasoning"]
        I --> D
    end
```

Sources: [README.md:999-1006]()

## Legal Large Language Models

Large language models specifically tailored for legal applications have emerged to address the specialized needs of the legal domain. These models are trained or fine-tuned on legal corpora to better understand legal terminology, reasoning, and domain-specific knowledge.

### LaWGPT

LaWGPT is a series of open-source large language models based on Chinese legal knowledge. These models are designed to understand and process Chinese legal texts, answer legal questions, and assist with legal research and analysis.

```mermaid
graph TD
    subgraph "LaWGPT Models"
        LawGPT["LaWGPT"] --> Base["Base Model\n(Pre-trained LLM)"]
        LawGPT --> LegalCorpus["Chinese Legal Corpus"]
        LawGPT --> FineTuning["Fine-tuning Process"]
        
        Base --> General["General Language\nUnderstanding"]
        LegalCorpus --> Domain["Domain Knowledge\nAcquisition"]
        FineTuning --> Specialized["Specialized Legal\nCapabilities"]
        
        General --> Applications
        Domain --> Applications
        Specialized --> Applications
        
        subgraph "Applications"
            LegalQA["Legal Q&A"]
            DocAnalysis["Document Analysis"]
            CasePredict["Case Outcome Prediction"]
            Summarization["Legal Summarization"]
        end
    end
```

Sources: [README.md:284]()

## Legal Text Processing Tools

Several tools have been developed specifically for processing legal texts, which often contain specialized terminology and complex sentence structures.

### Blackstone

Blackstone is a spaCy pipeline and NLP model designed for unstructured legal texts. It can process legal documents to extract entities, relationships, and other structured information from unstructured legal text.

```mermaid
graph LR
    subgraph "Blackstone Processing Pipeline"
        RawText["Raw Legal Text"] --> TextProcessing["Text Processing"]
        TextProcessing --> NER["Named Entity Recognition"]
        NER --> RelExtr["Relationship Extraction"]
        RelExtr --> StructuredInfo["Structured Legal Information"]
        
        subgraph "Entity Types"
            Provision["Legal Provisions"]
            Case["Case Citations"]
            Judge["Judges"]
            Court["Courts"]
        end
        
        NER --> Entity["Entity Classification"]
        Entity --> Provision
        Entity --> Case
        Entity --> Judge
        Entity --> Court
    end
```

Sources: [README.md:1002]()

## Legal Knowledge Graphs

Knowledge graphs in the legal domain represent legal concepts, relationships, cases, and regulations in a structured format that enables efficient querying and reasoning.

### Crime Knowledge Graph Assistant

This system includes a knowledge graph of 856 crime names, crime prediction based on a training set of 2.8 million crime records, and a question-answering system for legal information covering 13 types of questions based on 200,000 legal Q&A pairs.

```mermaid
graph TD
    subgraph "Crime Knowledge Graph System"
        KG["Crime Knowledge Graph\n(856 crime types)"] --> QA["Legal Q&A System"]
        TrainingData["Training Data\n(2.8M crime records)"] --> Prediction["Crime Prediction Model"]
        QAData["Q&A Pairs\n(200K)"] --> QA
        
        QA --> Questions["13 Question Types"]
        
        subgraph "Components"
            EntityExtraction["Entity Extraction"]
            RelationExtraction["Relation Extraction"]
            TextClassification["Text Classification"]
            InformationRetrieval["Information Retrieval"]
        end
        
        KG --> EntityExtraction
        KG --> RelationExtraction
        Prediction --> TextClassification
        QA --> InformationRetrieval
    end
```

Sources: [README.md:1003-1004]()

## Legal Question Answering Systems

Legal QA systems leverage NLP and knowledge bases to provide answers to legal questions. These systems typically combine information retrieval, entity recognition, and text generation capabilities.

```mermaid
graph TD
    subgraph "Legal Question Answering Architecture"
        User["User"] -->|"Legal Question"| Interface["User Interface"]
        Interface --> Processing["Question Processing"]
        Processing --> NER["Legal Entity Recognition"]
        Processing --> Intent["Intent Classification"]
        
        NER --> Retrieval["Information Retrieval"]
        Intent --> Retrieval
        
        Retrieval -->|"Query"| Sources["Knowledge Sources"]
        
        subgraph "Knowledge Sources"
            KG["Legal Knowledge Graph"]
            Cases["Case Database"]
            Laws["Laws and Regulations"]
            QAPairs["Previous Q&A Pairs"]
        end
        
        Sources -->|"Relevant Information"| Generation["Answer Generation"]
        Generation --> Ranking["Answer Ranking/Verification"]
        Ranking --> Response["Response Formulation"]
        Response --> Interface
        Interface -->|"Legal Answer"| User
    end
```

Sources: [README.md:1003-1004]()

## Legal NER and Information Extraction

Named Entity Recognition (NER) and information extraction in legal texts focus on identifying entities such as legal provisions, case citations, judges, courts, and other domain-specific entities.

### Legal NER Resources

The repository includes references to resources for Chinese legal named entity recognition, which are essential for building more complex legal NLP applications.

```mermaid
graph LR
    subgraph "Legal Named Entity Recognition Process"
        Text["Legal Text"] --> Tokenization["Tokenization"]
        Tokenization --> POS["Part-of-Speech Tagging"]
        POS --> NER["Named Entity Recognition"]
        
        subgraph "Legal Entity Types"
            Person["Person Names"]
            Organization["Organizations"]
            Location["Locations"]
            Law["Legal Provisions"]
            Case["Case References"]
            Time["Temporal Expressions"]
            Money["Monetary Values"]
        end
        
        NER --> Extraction["Entity Extraction"]
        Extraction --> Person
        Extraction --> Organization
        Extraction --> Location
        Extraction --> Law
        Extraction --> Case
        Extraction --> Time
        Extraction --> Money
    end
```

Sources: [README.md:1002-1004]()

## Legal Document Analysis

Legal document analysis involves processing legal documents to extract structured information, classify documents, segment them into sections, and understand their contents.

```mermaid
graph TD
    subgraph "Legal Document Analysis Pipeline"
        Document["Legal Document"] --> Preprocessing["Document Preprocessing"]
        Preprocessing --> Structure["Structure Analysis"]
        Structure --> Section["Section Segmentation"]
        Section --> Classification["Document Classification"]
        Section --> Extraction["Information Extraction"]
        
        Extraction --> Entities["Legal Entities"]
        Extraction --> Arguments["Legal Arguments"]
        Extraction --> Citations["Case Citations"]
        Extraction --> Dates["Dates and Deadlines"]
        
        Classification --> DocumentType["Document Type\nIdentification"]
        Classification --> CaseCategory["Case Category\nClassification"]
        Classification --> LegalDomain["Legal Domain\nClassification"]
    end
```

Sources: [README.md:1002]()

## Legal Resources Collection

The funNLP repository contains a collection of resources related to legal NLP applications, including literature, datasets, tools, and models.

| Resource Type | Description | Noted in Repository |
|---------------|-------------|---------------------|
| Literature Resources | Collection of papers and research on legal intelligence | Legal Papers Collection |
| Legal Knowledge Graph | Crime Knowledge Graph with 856 criminal names and related information | Crime Knowledge Graph Assistant |
| Legal QA System | Question answering based on legal knowledge, supporting 13 types of questions | Legal Information QA Functionality |
| Language Models | Series of LLMs based on Chinese legal knowledge | LaWGPT |
| NLP Tools | Tools for legal text processing, including named entity recognition and information extraction | Blackstone and others |
| Comprehensive Resources | List of NLP-related resources for legal applications | Awesome Legal NLP |

Sources: [README.md:284](), [README.md:999-1006]()

## Integration with Large Language Models

Modern legal NLP applications increasingly integrate with large language models to improve performance on complex legal tasks.

```mermaid
graph TD
    subgraph "Legal NLP with Large Language Models"
        LLM["Large Language Model"] --> FineTune["Domain-Specific\nFine-tuning"]
        FineTune --> LegalLLM["Legal-Specialized LLM"]
        
        LegalLLM --> Applications
        
        subgraph "Applications"
            LegalQA["Legal Q&A"]
            DocumentDrafting["Document Drafting"]
            CaseSummarization["Case Summarization"]
            LegalResearch["Legal Research"]
            ComplianceCheck["Compliance Checking"]
        end
        
        subgraph "Training Data"
            LegalCorpus["Legal Corpus"]
            CaseLaw["Case Law"]
            Regulations["Regulations"]
            Contracts["Contracts"]
            QAPairs["Legal Q&A Pairs"]
        end
        
        TrainingData --> FineTune
        LegalCorpus --> TrainingData
        CaseLaw --> TrainingData
        Regulations --> TrainingData
        Contracts --> TrainingData
        QAPairs --> TrainingData
    end
```

Sources: [README.md:284]()

## Challenges and Future Directions

Legal NLP faces unique challenges due to the specialized nature of legal language, the complexity of legal reasoning, and the critical importance of accuracy in legal applications.

1. **Domain Specificity**: Legal language is highly specialized and varies across jurisdictions and legal systems.
2. **Interpretability**: Legal applications often require explanations for their outputs, not just the results.
3. **Ethical Considerations**: Legal advice has significant consequences, raising questions about liability and responsibility.
4. **Multilingual Support**: Legal systems operate in different languages, requiring robust multilingual capabilities.
5. **Privacy and Security**: Legal documents often contain sensitive information requiring special handling.

Future directions include more sophisticated legal reasoning capabilities, better integration with legal knowledge graphs, and improved multilingual support for global legal applications.

Sources: [README.md:999-1006]()

## Conclusion

Legal applications of NLP represent a specialized and growing field within natural language processing. The funNLP repository provides a valuable collection of resources for researchers and practitioners working in this domain, with a particular focus on Chinese legal NLP tools and datasets.

The integration of large language models with domain-specific legal knowledge promises to further advance capabilities in legal text processing, information extraction, and question answering systems, ultimately making legal information more accessible and legal processes more efficient.

---

# Page: Other Domain-Specific Applications

# Other Domain-Specific Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This page documents domain-specific applications of Natural Language Processing (NLP) and Large Language Models (LLMs) beyond medical and legal domains (for those specific applications, see [Medical Applications](#5.1) and [Legal Applications](#5.2)). We focus on specialized implementations across financial, educational, programming, creative, and business domains, demonstrating how NLP technologies are adapted to specific industry needs.

## Overview of Domain-Specific NLP Applications

Domain-specific applications customize general-purpose NLP techniques for specialized vocabulary, document structures, and analytical needs unique to particular industries. These applications often require specialized training data, custom embeddings, and domain knowledge integration.

```mermaid
flowchart TD
    LLM["Large Language Models"]
    NLP["Traditional NLP"]
    
    LLM --> |"Applied to"| DomainApps["Domain-Specific Applications"]
    NLP --> |"Applied to"| DomainApps
    
    DomainApps --> Financial["Financial Applications"]
    DomainApps --> Code["Programming/Code Applications"]
    DomainApps --> Creative["Creative/Artistic Applications"]
    DomainApps --> Business["Business/Enterprise Applications"]
    DomainApps --> Educational["Educational Applications"]
    
    Financial --> SentimentAnalysis["Financial Sentiment Analysis"]
    Financial --> FinKG["Financial Knowledge Graphs"]
    
    Code --> CodeGen["Code Generation"]
    Code --> CodeTrans["Code Translation"]
    
    Creative --> Poetry["Poetry Generation"]
    Creative --> Lyrics["Lyrics-Based Applications"]
    
    Business --> ResumeParser["Resume Analysis"]
    Business --> SalesTech["Sales Applications"]
    
    Educational --> CourseGen["Course Material Generation"]
    Educational --> KnowledgeAssessment["Knowledge Assessment"]
```

Sources: [README.md:270-283](). [README.md:975-983]()

## Financial Applications

Financial NLP applications leverage specialized language patterns in financial documents, news, and reports to provide insights for investment decisions, risk assessment, and market analysis.

### Financial Sentiment Analysis

Financial sentiment analysis systems can detect positive, negative, or neutral sentiments in financial news, earnings calls, and social media to predict market movements.

```mermaid
flowchart LR
    FinText["Financial Text"] --> Preprocessing["Preprocessing"]
    Preprocessing --> NamedEntityRecognition["Financial Entity Recognition"]
    Preprocessing --> FeatureExtraction["Feature Extraction"]
    FeatureExtraction --> SentimentClassifier["Sentiment Classifier"]
    SentimentClassifier --> MarketSignals["Market Signals"]
    
    subgraph "Example Implementation"
        NewsReport["News Report"] --> BDCIModel["BDCI2019 Negative Finance Info Judge"]
        BDCIModel --> MarketPrediction["Market Prediction"]
    end
```

Sources: [README.md:272-272](). [README.md:979-979]()

A key example in the repository is the sentiment analysis model that achieved 500% returns by analyzing news headlines for sentiment signals:

| Resource | Description | Link in Repository |
|----------|-------------|-------------------|
| News Report Sentiment Analysis | Uses ChatGPT to analyze sentiment in company news reports for stock market prediction | BDCI2019金融负面信息判定 |
| Financial Open Data | Open-source financial investment data extraction tools | 开源的金融投资数据提取工具 |
| Financial NLP Research | Comprehensive list of financial NLP research resources | 金融领域自然语言处理研究资源大列表 |

Sources: [README.md:272-272](). [README.md:979-982]()

### Financial Knowledge Graphs

Financial knowledge graphs organize financial entities (companies, people, products) and their relationships, enabling complex queries and insights about financial ecosystems.

```mermaid
graph TD
    subgraph "Financial Knowledge Graph"
        Companies["Companies"] --- Products["Products"]
        Companies --- Executives["Executives"]
        Companies --- StockPrices["Stock Prices"]
        Companies --- Investments["Investments"]
        Companies --- RegulatoryFilings["Regulatory Filings"]
        Investments --- Companies
    end
    
    subgraph "Applications"
        KG["Financial Knowledge Graph"] --> RiskAnalysis["Risk Analysis"]
        KG --> InvestmentStrategy["Investment Strategy"]
        KG --> FraudDetection["Fraud Detection"]
        KG --> ComplianceChecking["Compliance Checking"]
    end
```

Sources: [README.md:983-983]()

## Programming and Code Applications

NLP applications for programming focus on code generation, translation between languages, and understanding code semantics.

### Code Generation and Translation Models

```mermaid
flowchart TD
    subgraph "Code Generation Pipeline"
        NLDescription["Natural Language Description"] --> CodeGen["Code Generation Model"]
        CodeGen --> GeneratedCode["Generated Code"]
        CodeGen --> UnitTests["Unit Tests"]
    end
    
    subgraph "Models"
        StarCoder["StarCoder"] 
        CodeGPT["CodeGPT"]
        CodeGen2["CodeGen2"]
        ReplicodeV1["replit-code-v1-3b"]
    end
    
    subgraph "Translation Tools"
        SourceCode["Source Code"] --> AICodeTranslator["AI Code Translator"]
        AICodeTranslator --> TargetLanguage["Translated Code"]
    end
```

Sources: [README.md:273-279]()

The repository contains significant resources for code generation and translation:

| Resource | Description | Features |
|----------|-------------|----------|
| StarCoder | Programming language generation model developed by ServiceNow and Hugging Face | Supports 80+ programming languages with 15.5B parameters and 8192 token context |
| CodeGPT | Model and dataset for improving GPT's programming abilities | 32K Chinese samples for improved coding capabilities |
| AI Code Translator | Tool to translate code between programming languages | High-quality translation, especially effective with GPT-4 |
| replit-code-v1-3b | Commercial-use permitted code model | Licensed under BY-SA 4.0 |

Sources: [README.md:273-279](). [README.md:283-283]()

### Code-Related Tools and Libraries

The repository contains various tools that support code-related NLP tasks:

```mermaid
graph TD
    subgraph "Code-Related NLP Tools"
        RegexAI["Regex.ai"] --> RegexGeneration["Regex Generation"]
        VSCodePlugins["VSCode Plugins"] --> CodeCompletion["Code Completion"]
        CodeSearchTools["Code Search Tools"] --> CodeRetrieval["Code Retrieval"]
    end
    
    subgraph "Applications"
        DocumentationQA["Documentation Q&A"] --> CodeExplanation["Code Explanation"]
        DocumentationQA --> APIdocs["API Documentation"]
        DocumentationQA --> TutorialGen["Tutorial Generation"]
    end
```

Sources: [README.md:274-282]()

## Creative and Artistic Applications

NLP technologies enable various creative applications, from poetry generation to music lyrics analysis.

### Poetry and Couplet Generation

```mermaid
flowchart LR
    subgraph "Poetry Generation"
        PoeticInput["Input Prompt"] --> PoemModel["Poetry Generation Model"]
        PoemModel --> GeneratedPoem["Generated Poem"]
        PoemModel --> StyleTransfer["Style Transfer"]
        PoemModel --> CoupletGeneration["Couplet Generation"]
    end
    
    subgraph "Models and Tools"
        CoupletAI["CoupletAI"] --> CNN["CNN"]
        CoupletAI --> BiLSTM["Bi-LSTM"]
        CoupletAI --> Attention["Attention"]
        COPE["COPE"] --> RuleBasedGenerator["Rule-Based Generator"]
    end
```

Sources: [README.md:565-566](). [README.md:928-932]()

Notable creative applications in the repository include:

| Application | Description | Technical Approach |
|-------------|-------------|-------------------|
| CoupletAI | Automatic couplet generation system | CNN + Bi-LSTM + Attention mechanisms |
| COPE | Regulated poetry editing program | Rule-based approach for meter and rhythm |
| Poetry Quality Evaluation | Corpus for fine-grained sentiment poetry | Annotated dataset with quality metrics |
| Wangfeng RNN | Specialized lyrics generator based on Wang Feng's style | RNN-based generation model |

Sources: [README.md:371-371](). [README.md:925-932]()

### Music-Related Applications

The repository includes applications leveraging music lyrics for various NLP tasks:

```mermaid
graph TD
    subgraph "Lyrics-Based Applications"
        Lyrics["Song Lyrics"] --> LyricsToChatbot["Lyrics Chatbot"]
        Lyrics --> RelationshipExtraction["Relationship Extraction"]
        Lyrics --> SongRecommendation["Song Recommendation"]
    end
    
    subgraph "Knowledge Base"
        LyricsKB["14W Song Knowledge Base"] --> LyricsGame["Lyrics Game"]
        LyricsKB --> SongIdentification["Song Identification"]
        LyricsKB --> TriangularQA["Triangular Q&A"]
    end
```

Sources: [README.md:618-623](). [README.md:931-931]()

A notable example is the lyrics-based chatbot built on a knowledge base of 140,000 songs, supporting:
- Lyrics chain games (continuing lyrics from given lines)
- Song identification from lyrics
- Triangle relationship Q&A between songs, singers, and lyrics

Sources: [README.md:622-622](). [README.md:931-931]()

## Business and Enterprise Applications

NLP technologies power various business applications across sales, customer service, and human resources domains.

### Resume Analysis and HR Applications

```mermaid
flowchart TD
    subgraph "Resume Processing Pipeline"
        ResumeInput["Resume Document"] --> TextExtraction["Text Extraction"]
        TextExtraction --> EntityRecognition["Entity Recognition"]
        EntityRecognition --> SkillExtraction["Skill Extraction"]
        EntityRecognition --> ExperienceExtraction["Experience Extraction"]
        EntityRecognition --> EducationExtraction["Education Extraction"]
        
        SkillExtraction --> SkillsDB["Skills Database"]
        ExperienceExtraction --> CareerDB["Career Path Database"]
        EducationExtraction --> EducationDB["Education Database"]
        
        SkillsDB --> Matching["Job Matching"]
        CareerDB --> Matching
        EducationDB --> Matching
    end
```

Sources: [README.md:509-509](). [README.md:1025-1025]()

The repository includes tools for HR applications, including:
- Simple resume parser for extracting key information
- Automated resume screening system
- Name gender inference tools
- Company name corpus

Sources: [README.md:411-411](). [README.md:509-509](). [README.md:1025-1025]()

### Sales and Marketing Applications

The repository contains tools for enhancing sales and marketing efforts through NLP:

```mermaid
graph TD
    subgraph "Sales Applications"
        SalesGPT["SalesGPT"] --> ContextAware["Context-Aware Sales Assistant"]
        SalesGPT --> OutboundCalls["Outbound Sales Calls"]
        SalesGPT --> LeadGeneration["Lead Generation"]
    end
    
    subgraph "Marketing Tools"
        TextSlides["MagicSlides"] --> AutomaticPPT["Automatic PPT Generation"]
        CHAMELEON["CHAMELEON"] --> NewsRecommendation["Personalized News Recommendation"]
    end
```

Sources: [README.md:274-278](). [README.md:1024-1024]()

Key business applications include:

| Application | Description | Capabilities |
|-------------|-------------|--------------|
| SalesGPT | Context-aware sales assistant | Automates sales development representative activities, including outbound sales calls |
| MagicSlides | AI-powered presentation creator | Generates PPT presentations from text inputs (up to 2500 characters) |
| CHAMELEON | Deep learning news recommendation system | Meta-architecture for personalized content recommendations |

Sources: [README.md:277-277](). [README.md:276-276](). [README.md:1024-1024]()

## Educational Applications

NLP applications in education focus on content generation, knowledge assessment, and learning support.

```mermaid
flowchart LR
    subgraph "Educational NLP Applications"
        InputText["Educational Content"] --> ContentAnalysis["Content Analysis"]
        ContentAnalysis --> QuestionGeneration["Question Generation"]
        ContentAnalysis --> TopicModeling["Topic Modeling"]
        ContentAnalysis --> ReadabilityAssessment["Readability Assessment"]
        
        QuestionGeneration --> AssessmentTools["Assessment Tools"]
        TopicModeling --> CurriculumMapping["Curriculum Mapping"]
        ReadabilityAssessment --> ContentAdaptation["Content Adaptation"]
    end
```

Sources: [README.md:287-298](). [README.md:575-576]()

Notable educational applications in the repository include:

| Resource | Description | Features |
|----------|-------------|----------|
| GAOKAO-bench | Chinese college entrance exam dataset | 1,781 multiple-choice questions, 218 fill-in-the-blank questions, 812 open-ended questions |
| Automatic question generation | Tool for generating multiple-choice questions from text | Uses T5 for paraphrasing questions |
| Readability metrics | Python tools for text readability evaluation | Multiple readability assessment metrics |
| Course materials | NLP and LLM course materials | Includes Harvard CS50, Andrew Ng's courses, and specialized LLM training materials |

Sources: [README.md:287-298](). [README.md:393-393](). [README.md:575-576](). [README.md:1026-1026]()

## Summary

Domain-specific NLP applications leverage the strengths of general NLP and LLM technologies while adapting them to the unique requirements of particular industries. This customization typically involves:

1. Domain-specific training data
2. Specialized vocabularies and entity types
3. Custom evaluation metrics relevant to the domain
4. Integration with domain knowledge bases
5. Tailored pre-processing and post-processing for domain-specific document formats

The repository provides a wealth of resources for implementing domain-specific NLP applications across financial, programming, creative, business, and educational domains, enabling developers to build solutions that address specialized industry needs.

Sources: [README.md:270-298](). [README.md:565-576](). [README.md:925-932](). [README.md:975-983](). [README.md:1024-1026]()

---

# Page: LLM Security

# LLM Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This page provides an overview of resources and research related to security concerns in Large Language Models (LLMs). It covers common security vulnerabilities, attack vectors, defensive strategies, and tools for evaluating LLM security. As LLMs become increasingly integrated into critical applications, understanding and mitigating security risks is essential for responsible development and deployment.

For information about evaluating LLM performance on specific tasks, see [LLM Evaluation and Benchmarking](#2.4). For application-specific implementation details, see [Document Q&A Systems](#3).

## LLM Security Resources

The funNLP repository references several key resources for LLM security:

| Resource | Description |
|----------|-------------|
| LLM Model Security Research | Comprehensive documentation of LLM vulnerabilities and red teaming methodologies |
| Chatbot Injections & Exploits | Collection of examples demonstrating various attack vectors, including command injections, character encoding exploits, social engineering techniques, and vulnerabilities related to emojis and Unicode |
| GPTSecurity | Community repository integrating academic research and practical experience in GPT/AIGC/LLM security; includes research papers, blog posts, tools, and security prompts |

Sources: [README.md:300-307]()

## LLM Threat Landscape

```mermaid
flowchart TD
    LLMSecurity["LLM Security Threats"]
    
    LLMSecurity --> InputThreats["Input-Based Threats"]
    LLMSecurity --> ModelThreats["Model-Based Threats"]
    LLMSecurity --> OutputThreats["Output-Based Threats"]
    LLMSecurity --> SystemThreats["System Integration Threats"]
    
    InputThreats --> PromptInjection["Prompt Injection"]
    InputThreats --> Jailbreaking["Jailbreaking"]
    InputThreats --> IndirectInjection["Indirect Prompt Injection"]
    
    ModelThreats --> TrainingPoisoning["Training Data Poisoning"]
    ModelThreats --> ModelExtraction["Model Extraction/Stealing"]
    ModelThreats --> WeightManipulation["Weight Manipulation"]
    
    OutputThreats --> DataLeakage["Data Leakage"]
    OutputThreats --> PrivacyViolation["Privacy Violation"]
    OutputThreats --> Misinformation["Misinformation Generation"]
    
    SystemThreats --> APIVulnerabilities["API Vulnerabilities"]
    SystemThreats --> SupplyChain["Supply Chain Attacks"]
    SystemThreats --> IntegrationIssues["Integration Weaknesses"]
```

Sources: [README.md:300-307]()

## Common Attack Vectors

### Prompt Injection

Prompt injection attacks occur when malicious input manipulates the model to bypass built-in restrictions or perform unintended actions. These attacks target the boundary between system instructions and user inputs.

#### Types of Prompt Injection:

1. **Direct Prompt Injection**: Explicitly attempting to override system instructions
2. **Indirect Prompt Injection**: Manipulating content that will later be processed by an LLM
3. **Context Manipulation**: Exploiting the limited context window to confuse the model

### Jailbreaking

Jailbreaking refers to techniques that circumvent content filters and safety mechanisms in LLMs. Unlike prompt injection which targets instruction boundaries, jailbreaking focuses on bypassing content moderation.

#### Common Jailbreaking Methods:

- Role-playing scenarios that make harmful content seem hypothetical
- Character encoding tricks to disguise prohibited content
- Using ambiguous language that evades detection
- Crafting scenarios that create ethical dilemmas for the model

### Data Extraction Attacks

These attacks aim to extract sensitive information from the model's parameters or responses:

- **Training Data Extraction**: Extracting data that was used to train the model
- **Membership Inference**: Determining if specific data was in the training dataset
- **Model Inversion**: Reconstructing private training data through careful querying

Sources: [README.md:300-307]()

## LLM Security Defense Architecture

```mermaid
flowchart TD
    subgraph "LLM System Architecture with Security Controls"
        User(["User"]) --> |"Raw Input"| InputSecurity["Input Security Layer"]
        InputSecurity --> |"Sanitized Input"| LLMCore["LLM Core Processing"]
        LLMCore --> |"Raw Output"| OutputSecurity["Output Security Layer"]
        OutputSecurity --> |"Filtered Response"| User
        
        MonitoringSystem["Security Monitoring System"] -.-> InputSecurity
        MonitoringSystem -.-> LLMCore
        MonitoringSystem -.-> OutputSecurity
    end
    
    subgraph "Input Security Controls"
        InputValidation["Input Validation"]
        PromptInjectionDetection["Prompt Injection Detection"]
        ContentFiltering["Content Filtering"]
        RateLimiting["Rate Limiting"]
    end
    
    subgraph "Output Security Controls"
        OutputSanitization["Output Sanitization"]
        SensitiveInfoRedaction["Sensitive Info Redaction"]
        ToxicityFiltering["Toxicity Filtering"]
        AuditLogging["Audit Logging"]
    end
    
    subgraph "Monitoring Components"
        AnomalyDetection["Anomaly Detection"]
        UsageAnalytics["Usage Pattern Analysis"]
        SecurityAlerts["Security Alerts"]
        ComplianceChecking["Compliance Checking"]
    end
    
    InputSecurity --- InputValidation
    InputSecurity --- PromptInjectionDetection
    InputSecurity --- ContentFiltering
    InputSecurity --- RateLimiting
    
    OutputSecurity --- OutputSanitization
    OutputSecurity --- SensitiveInfoRedaction
    OutputSecurity --- ToxicityFiltering
    OutputSecurity --- AuditLogging
    
    MonitoringSystem --- AnomalyDetection
    MonitoringSystem --- UsageAnalytics
    MonitoringSystem --- SecurityAlerts
    MonitoringSystem --- ComplianceChecking
```

Sources: [README.md:300-307]()

## Defense Strategies

### Defensive Prompt Engineering

Defensive prompt engineering involves crafting system prompts that are resilient against manipulation:

- **Clear Boundary Enforcement**: Establishing strong separation between system instructions and user inputs
- **Instruction Reinforcement**: Periodically restating critical safety instructions
- **Guard Rails**: Including explicit handling for potentially problematic inputs

### Pre-Deployment Security Measures

| Measure | Description |
|---------|-------------|
| Red Team Testing | Simulating adversarial attacks to identify vulnerabilities before deployment |
| Adversarial Training | Training models with adversarial examples to improve robustness |
| Safety Fine-tuning | Additional training focused specifically on rejecting harmful requests |
| Model Evaluation | Comprehensive testing against known attack vectors and security benchmarks |

### Runtime Protections

- **Input Validation**: Filtering potentially malicious inputs before they reach the model
- **Output Filtering**: Scanning model outputs for harmful, incorrect, or sensitive content
- **Rate Limiting**: Preventing abuse through query volume restrictions
- **Contextual Analysis**: Analyzing patterns of interaction to detect attack attempts

### Continuous Security Monitoring

- **Usage Analytics**: Monitoring patterns of usage to detect potential abuse
- **Feedback Collection**: Gathering user reports of problematic outputs
- **Model Behavior Tracking**: Identifying unexpected changes in model behavior
- **Vulnerability Scanning**: Regular testing against known and emerging attack vectors

Sources: [README.md:300-307]()

## Security Evaluation Frameworks

### Red Teaming

Red teaming involves security experts systematically attempting to bypass model safeguards to identify vulnerabilities. The process typically includes:

1. **Threat Modeling**: Identifying potential attack vectors and security concerns
2. **Attack Simulation**: Executing various attack strategies against the model
3. **Vulnerability Documentation**: Recording successful attacks and their methods
4. **Mitigation Development**: Creating countermeasures for identified vulnerabilities

### Benchmark Testing

Several benchmarks have been developed to evaluate LLM security:

- **Jailbreak Resistance Testing**: Evaluating model resistance to known jailbreaking techniques
- **Prompt Injection Benchmarks**: Testing susceptibility to various injection attacks
- **Privacy Leakage Assessment**: Evaluating the model's tendency to reveal sensitive information
- **Hallucination Detection**: Measuring the model's propensity to generate false information

## Special Considerations for Multimodal LLMs

Multimodal LLMs that process images, audio, or other data types present additional security challenges:

- **Cross-modal Attacks**: Using one modality to trigger vulnerabilities in another
- **Hidden Information**: Embedding invisible prompts in images or audio
- **Modality Confusion**: Exploiting inconsistencies in how different modalities are processed

For more information on multimodal LLMs, see [Multimodal LLMs](#4).

## Conclusion

LLM security is a rapidly evolving field with new vulnerabilities and defenses emerging regularly. As these models become more capable and widely deployed, robust security practices become increasingly critical. The resources provided in the funNLP repository offer starting points for understanding and addressing LLM security concerns, but staying current with the latest research and best practices is essential for maintaining secure LLM applications.

For implementing specific LLM applications while considering security implications, see [Document Q&A Systems](#3) and [Industry Applications](#5).

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Introduction

This page provides an overview of the datasets available in the funNLP repository, which serves as a comprehensive collection of Natural Language Processing (NLP) resources. The datasets are categorized into LLM-specific datasets and traditional NLP datasets, covering various domains and applications. For information about pre-trained models that use these datasets, see [Pre-trained Language Models](#3).

Sources: [README.md:22-40]()

## Dataset Categories and Organization

The datasets in the funNLP repository are organized into different categories based on their purpose and application areas. The main categories include LLM datasets, traditional NLP corpus collections, and domain-specific datasets.

### Dataset Categorization

```mermaid
graph TD
    Datasets["Datasets in funNLP"]
    Datasets --> LLMDatasets["LLM Datasets"]
    Datasets --> TraditionalNLPDatasets["Traditional NLP Datasets"]
    Datasets --> DomainSpecificDatasets["Domain-Specific Datasets"]
    
    LLMDatasets --> InstructionData["Instruction Tuning Data"]
    LLMDatasets --> MultimodalData["Multimodal Data"]
    LLMDatasets --> DialogueData["Dialogue Data"]
    LLMDatasets --> CodeData["Code Data"]

    TraditionalNLPDatasets --> CorpusData["Text Corpus"]
    TraditionalNLPDatasets --> NamedEntityData["Named Entity Data"]
    TraditionalNLPDatasets --> QAData["Question-Answering Data"]
    TraditionalNLPDatasets --> SentimentData["Sentiment Analysis Data"]
    TraditionalNLPDatasets --> ParallelData["Parallel Text Data"]
    
    DomainSpecificDatasets --> MedicalData["Medical Data"]
    DomainSpecificDatasets --> LegalData["Legal Data"]
    DomainSpecificDatasets --> FinancialData["Financial Data"]
    DomainSpecificDatasets --> EducationData["Education Data"]
```

Sources: [README.md:326-337](), [README.md:342-395]()

## LLM Datasets

Large Language Models (LLMs) require extensive and diverse datasets for training, fine-tuning, and evaluation. The funNLP repository includes various datasets specifically designed for LLM development and research.

### Key LLM Datasets

| Dataset Name | Description | Size | Purpose |
|--------------|-------------|------|---------|
| UltraChat | Large-scale, informative, and diverse multi-round dialogue data | 150+ million entries | Instruction tuning |
| MMC4 | Multi-modal dataset with images, documents, and tokens | 5.8B images, 10M documents, 40B tokens | Multimodal training |
| EleutherAI Data | Text corpus for training LLMs | 800GB | Pre-training |
| Alpaca Chinese Dataset | Manually fine-tuned Chinese dialogue dataset | - | Instruction tuning |
| CodeGPT-data | Code dialogue dataset in Chinese | 32K entries | Programming ability improvement |
| The Botbots Dataset | Dialogue content from ChatGPT instances | - | Dialogue model training |
| Ambiguity Dataset | Dataset for evaluating ambiguity resolution in LLMs | 1,645 entries | Model evaluation |
| ConvFinQA | Financial data question-answering dataset | - | Domain-specific fine-tuning |

Sources: [README.md:327-336]()

### LLM Dataset Processing Flow

The following diagram illustrates how raw data is processed into datasets suitable for different stages of LLM development:

```mermaid
graph TD
    RawData["Raw Text Sources"] --> Collection["Data Collection"]
    Collection --> Cleaning["Data Cleaning"]
    Cleaning --> Processing["Data Processing"]
    Processing --> Formatting["Dataset Formatting"]
    Formatting --> FinalDataset["Final Dataset"]
    
    FinalDataset --> Pretraining["Pre-training"]
    FinalDataset --> InstructionTuning["Instruction Tuning"]
    FinalDataset --> RLHF["Reinforcement Learning from Human Feedback"]
    
    Pretraining --> BaseModel["Base LLM Model"]
    InstructionTuning --> InstructModel["Instruction-following Model"]
    RLHF --> AlignedModel["Aligned Model"]
```

Sources: [README.md:202-236]()

## Traditional NLP Datasets

The repository contains a rich collection of traditional NLP datasets that support various NLP tasks such as text classification, named entity recognition, sentiment analysis, and more.

### Corpus Collections

| Corpus Name | Description | Size/Features |
|-------------|-------------|---------------|
| Chinese Names Corpus | Collection of Chinese person names | - |
| Chinese-Word-Vectors | Various Chinese word vectors | - |
| Chinese Chat Corpus | Chat data from Douban, PTT, TV show dialogues, forums, Weibo, etc. | - |
| Chinese Rumor Dataset | JSON-formatted rumor data | - |
| WeChat Public Account Corpus | Articles from WeChat public accounts | 3GB, JSON format |
| Classical-Modern Chinese Parallel Corpus | Parallel corpus of classical Chinese and modern Chinese | Includes Analects, Mencius, Zuo Zhuan, etc. |
| Ancient Poetry Library | Collection of Chinese ancient poetry | 700,000+ poems |
| Couplet Dataset | Chinese couplets data | 700,000 pairs |

Sources: [README.md:343-366](), [README.md:390-391]()

### Specialized Datasets

| Dataset Name | Description | Purpose |
|--------------|-------------|---------|
| GAOKAO-bench | Based on Chinese college entrance examination questions | Evaluating language understanding and logical reasoning |
| COLDDataset | Chinese offensive language detection dataset | Detecting offensive content |
| Dependency Syntax Analysis Corpus | High-quality labeled syntax data | Dependency parsing |
| Multi-document Summarization Dataset | Data for summarizing multiple documents | Text summarization |
| Chinese Reading Comprehension Datasets | DRCD and CMRC 2018 datasets | Reading comprehension tasks |
| Chinese Question Answering Dataset | Q&A pairs | Question answering systems |

Sources: [README.md:371-394]()

## Domain-Specific Datasets

The repository includes datasets tailored for specific domains, enabling the development of specialized NLP applications.

### Medical Datasets

| Dataset Name | Description | Size/Features |
|--------------|-------------|---------------|
| Chinese Medical Dialogue Data | Doctor-patient dialogue data | - |
| Medical Dialogue System Dataset | Medical consultations and doctor-patient dialogues | 1.1M consultations, 4M dialogues |
| COVID-19 Related Data | COVID and other pneumonia Chinese medical dialogue datasets | - |
| Medical NER Dataset | Data for medical entity recognition | Includes dictionaries and annotated corpus |

Sources: [README.md:989-996]()

### Legal Datasets

| Dataset Name | Description | Purpose |
|--------------|-------------|---------|
| Legal Papers List | Legal intelligence literature resources | Research reference |
| Crime Knowledge Graph Assistant | 856 crime knowledge graph items, 2.8M crime training corpus | Crime prediction, legal Q&A |
| Legal NLP Resource List | Comprehensive collection of legal NLP resources | Research and development |

Sources: [README.md:1000-1006]()

### Financial Datasets

| Dataset Name | Description | Purpose |
|--------------|-------------|---------|
| BDCI2019 Negative Finance Info Judge | Financial negative information judgment dataset | Sentiment analysis |
| Financial Investment Data Extraction Tool | Tool for extracting financial investment data | Data collection |
| Financial Knowledge Graph | Small-scale securities knowledge graph | Knowledge representation |

Sources: [README.md:976-983]()

## Dataset Role in NLP Pipeline

Datasets play a crucial role throughout the NLP development pipeline, from training to evaluation and application. The following diagram illustrates how datasets fit into the broader NLP ecosystem:

```mermaid
graph LR
    RawData["Raw Text Data"] --> DataProcessing["Data Processing"]
    DataProcessing --> NLPDatasets["NLP Datasets"]
    NLPDatasets --> Training["Model Training"]
    NLPDatasets --> Evaluation["Model Evaluation"]
    NLPDatasets --> FineTuning["Fine-tuning"]
    
    Training --> PretrainedModels["Pre-trained Models"]
    Evaluation --> Benchmarks["Benchmarks & Leaderboards"]
    FineTuning --> TaskSpecificModels["Task-Specific Models"]
    
    PretrainedModels --> Applications["NLP Applications"]
    TaskSpecificModels --> Applications
    Benchmarks --> ModelImprovement["Model Improvement"]
    ModelImprovement --> PretrainedModels
```

Sources: [README.md:31-39](), [README.md:128-233]()

## Benchmark and Evaluation Datasets

Several datasets in the repository are specifically designed for benchmarking and evaluating NLP models:

| Benchmark Name | Description | Tasks |
|----------------|-------------|-------|
| C-Eval | Comprehensive Chinese evaluation suite | 13,948 multiple-choice questions, 52 subjects, 4 difficulty levels |
| OpenCompass | Open evaluation platform | Supports LLM and multimodal model evaluation |
| CLUE | Chinese Language Understanding Evaluation | Representative datasets, baselines, corpus, leaderboard |
| Chinese NLP Open Tasks | Tasks with datasets and current SOTA results | Various NLP tasks |

Sources: [README.md:138-139](), [README.md:372-387]()

## Accessing and Using Datasets

Most datasets in the funNLP repository are available through links to their respective GitHub repositories or other hosting platforms. Users can access these datasets by following the provided links and adhering to the specific licensing requirements of each dataset.

### Common Dataset Formats

- Text files (.txt)
- JSON/JSONL files
- CSV/TSV files
- Specialized formats (e.g., CONLL for sequence labeling)
- Hugging Face datasets

### Dataset Processing Tools

Several tools are available for processing and preparing datasets:

| Tool Name | Description | Purpose |
|-----------|-------------|---------|
| CLUEDatasetSearch | Search tool for Chinese and English NLP datasets | Dataset discovery |
| Speech Recognition Corpus Generation Tool | Creates ASR corpus from online videos with audio/subtitles | Speech dataset creation |
| TextCluster | Short text clustering preprocessing module | Data preparation |
| OpenData | Financial investment data extraction tool | Domain-specific data collection |
| JD-NLPPDF | PDF information extraction for NLP datasets | Document processing |

Sources: [README.md:374](), [README.md:352](), [README.md:829](), [README.md:980]()

## Conclusion

The datasets available in the funNLP repository provide a comprehensive foundation for various NLP tasks, especially for Chinese language processing and large language model development. By leveraging these diverse datasets, researchers and practitioners can train, fine-tune, and evaluate models for a wide range of applications across different domains.

For working with these datasets in practical applications, refer to the [Document Q&A Systems](#3) and [Traditional NLP Resources](#8) sections.

---

# Page: Traditional NLP Resources

# Traditional NLP Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the traditional Natural Language Processing (NLP) resources available in the funNLP repository. These include fundamental tools, datasets, algorithms, and libraries that form the backbone of NLP applications, particularly for Chinese language processing. While Large Language Models (LLMs) have transformed the NLP landscape recently, these traditional resources remain vital for specialized tasks, efficiency considerations, and building domain-specific applications.

For resources related to Large Language Models, please see [Large Language Models (LLMs)](#2).

Sources: [README.md:35-38](https://github.com/fighting41love/funNLP)

## Overview of Traditional NLP Resources

The funNLP repository organizes traditional NLP resources into numerous categories covering the entire pipeline of text processing - from raw data collection to sophisticated analytical tools. These resources support a wide range of NLP tasks including tokenization, entity extraction, sentiment analysis, text generation, and more.

```mermaid
flowchart TD
    Root["Traditional NLP Resources"] --> Corpus["Corpus & Text Data"]
    Root --> Lexical["Lexicons & Tokenization"]
    Root --> Pretrained["Pretrained Models"]
    Root --> Extraction["Information Extraction"]
    Root --> KnowledgeGraph["Knowledge Graphs"]
    Root --> Generation["Text Generation"]
    Root --> Summarization["Text Summarization"]
    Root --> QA["Question Answering"]
    Root --> Correction["Text Correction"]
    Root --> DocProcessing["Document Processing"]
    Root --> TableProcessing["Table Processing"]
    Root --> TextMatching["Text Matching"]
    Root --> DataAug["Text Data Augmentation"]
    Root --> Retrieval["Text Retrieval"]
    Root --> Comprehension["Reading Comprehension"]
    Root --> Sentiment["Sentiment Analysis"]
    Root --> RegExp["Regular Expressions"]
    Root --> Speech["Speech Processing"]
    Root --> Translation["Machine Translation"]
    Root --> Numeric["Numerical Conversion"]
    Root --> Coreference["Coreference Resolution"]
    Root --> Clustering["Text Clustering"]
    Root --> Classification["Text Classification"]
    Root --> Reasoning["Knowledge Reasoning"]
    Root --> Explainable["Explainable NLP"]
    Root --> Adversarial["Text Adversarial Attacks"]
    Root --> Visualization["Text Visualization"]
    Root --> Annotation["Text Annotation Tools"]
```

Sources: [README.md:37-38](https://github.com/fighting41love/funNLP)

## Core Resource Categories

The traditional NLP resources can be conceptualized as a processing pipeline, where each stage builds upon previous ones to provide increasingly sophisticated functionality.

```mermaid
flowchart LR
    subgraph "Foundation Layer"
        Corpus["Corpus & Text Data"]
        Lexical["Lexicons & Tokenization"]
        Pretrained["Pretrained Models"]
    end

    subgraph "Processing Layer"
        Extraction["Information Extraction"]
        Correction["Text Correction"]
        DocProcessing["Document Processing"]
        TableProcessing["Table Processing"]
    end

    subgraph "Analytics Layer"
        KnowledgeGraph["Knowledge Graphs"]
        Sentiment["Sentiment Analysis"]
        Clustering["Text Clustering"]
        Classification["Text Classification"]
    end

    subgraph "Application Layer"
        Generation["Text Generation"]
        Summarization["Text Summarization"]
        QA["Question Answering"]
        TextMatching["Text Matching"]
    end

    Corpus --> Extraction
    Lexical --> Extraction
    Pretrained --> Extraction
    Extraction --> KnowledgeGraph
    KnowledgeGraph --> QA
    Correction --> DocProcessing
    DocProcessing --> Summarization
    TableProcessing --> KnowledgeGraph
    Sentiment --> Generation
    Classification --> QA
    KnowledgeGraph --> Generation
```

Sources: [README.md:37-38](https://github.com/fighting41love/funNLP)

## Corpus and Text Data Resources

The repository contains a rich collection of text corpora, which serve as the foundation for NLP research and applications.

| Corpus Type | Description | Examples |
|-------------|-------------|----------|
| Named Entity | Person names, place names, organization names | Chinese-Names-Corpus, location datasets |
| Linguistic | Multi-language corpora, word vectors | Chinese-Word-Vectors |
| Conversational | Chat data, Q&A pairs | Chinese chatbot corpus, 580M Baidu Zhidao Q&A pairs |
| Domain-specific | Medical, financial, legal, poetry text | Chinese rumor dataset, ancient poetry dataset |
| Multilingual | Cross-lingual parallel corpora | WikiMatrix (85 languages, 1620 language pairs) |
| Emotion/Sentiment | Emotion-labeled text data | Sentiment word values |

Notable corpus resources include:

- Chinese chat corpus with multi-source data from Douban, PTT gossip, TV drama dialogues, and forum replies
- Chinese rumor dataset with JSON-formatted rumor data
- WeChat public account corpus with 3GB of text from web-crawled articles
- 14 million pairs of couplets (parallel poetic sentences)
- Domain-specific corpora for medicine, finance, and law
- THCHS30 Chinese speech dataset from Tsinghua University

Sources: [README.md:340-394](https://github.com/fighting41love/funNLP)

## Lexicons and Tokenization Tools

These resources provide the essential building blocks for text analysis, including word segmentation, part-of-speech tagging, and lexicon-based analysis.

```mermaid
graph TD
    subgraph "Lexical Resources"
        Dictionaries["Chinese Dictionaries"] --> SensitiveWords["Sensitive Words Filter"]
        Dictionaries --> Abbreviations["Chinese Abbreviation Dataset"]
        Dictionaries --> Characters["Character Dictionary"]
        Dictionaries --> Emotion["Emotion Value Lexicon"]
        Dictionaries --> StopWords["Stopwords Lists"]
        Dictionaries --> Domain["Domain Dictionaries"]
    end

    subgraph "Tokenization Tools"
        Segmentation["Word Segmentation"] --> Jieba["jieba"]
        Segmentation --> HanLP["HanLP"]
        Segmentation --> BiLSTM["Bi-LSTM + CRF"]
        Segmentation --> Transformer["Universal Transformer + CRF"]
        Segmentation --> NeroParser["NeroParser (Java)"]
    end

    subgraph "Character Processing"
        CharProcess["Character Processing"] --> Pinyin["Chinese-Pinyin Conversion"]
        CharProcess --> TSConvert["Traditional-Simplified Conversion"]
        CharProcess --> FontFeature["Character Feature Extraction"]
    end

    Dictionaries ---> Segmentation
    Segmentation ---> CharProcess
```

Key resources in this category include:

- **Chinese-English sensitive word filters**: Tools for detecting and filtering sensitive content
- **Name extraction tools**: For extracting Chinese (modern, ancient), Japanese names, titles, and English-to-Chinese name translations
- **Chinese abbreviation datasets**: For processing abbreviated forms (e.g., "全国人大" for "全国人民代表大会")
- **Chinese character decomposition dictionaries**: Breaking down Chinese characters into component parts
- **Word emotional value dictionaries**: Assigning sentiment scores to words
- **Pinyin conversion tools**: Converting Chinese characters to phonetic representation
- **Traditional-Simplified Chinese conversion tools**: For cross-script text processing
- **Specialized dictionaries**: Including IT terms, financial terms, idioms, place names, historical figures, medical terms, food terms, legal terms, automotive terms, and animal terms

Sources: [README.md:396-444](https://github.com/fighting41love/funNLP)

## Pretrained Language Models

The repository includes various traditional pretrained language models that precede the current generation of large language models.

| Model Type | Description | Examples |
|------------|-------------|----------|
| BERT variants | Chinese BERT implementations | BERT Chinese classification, Chinese BERT-BiLSTM-CRF-NER |
| Word embeddings | Vector representations of words | Chinese-Word-Vectors |
| Domain-specific models | Models trained on specific domains | OpenCLaP (civil documents, criminal documents, Baidu Baike) |
| Task-specific models | Models optimized for specific tasks | Chinese reading comprehension models |

Sources: [README.md:447-483](https://github.com/fighting41love/funNLP)

## Information Extraction Tools

These tools enable extraction of structured information from unstructured text, including entities, relationships, and events.

```mermaid
graph TD
    subgraph "Information Extraction Components"
        NER["Named Entity Recognition"] --> TimeTool["Time Extraction"]
        NER --> LocationTool["Location Extraction"]
        NER --> PersonTool["Person Name Extraction"]
        NER --> OrganizationTool["Organization Extraction"]
        NER --> EmailTool["Email/Phone Extraction"]
        
        RE["Relation Extraction"] --> OpenRE["Open Domain Relation"]
        RE --> DistantRE["Distant Supervised Relation"]
        RE --> BertRE["BERT-based Relation Extraction"]
        
        KP["Keyphrase Extraction"] --> PKE["PKE Package"]
        KP --> CKPE["Chinese Keyphrase Extractor"]
        KP --> SIFRank["SIFRank"]
    end

    subgraph "Domain-Specific Extraction"
        MedicalNER["Medical Entity Recognition"]
        ResumeParser["Resume Information Extraction"]
        AddressSegment["Chinese Address Segmentation"]
    end

    NER --> MedicalNER
    NER --> ResumeParser
    NER --> AddressSegment
```

Notable information extraction tools include:

- **Time extraction tools**: Identify and normalize temporal expressions in Chinese text
- **Neural relation extraction**: PyTorch implementations for relationship extraction
- **BERT-based NER**: Entity recognition using BERT or BERT-BiLSTM-CRF architecture
- **Keyphrase extraction packages**: For extracting important phrases from text
- **Medical entity recognition models**: Domain-specific entity extraction for healthcare
- **Address parsers**: For extracting and structuring Chinese address components
- **Resume parsers**: Extract key information from resumes and CVs
- **Triple extraction**: Extract entity-relation-entity triples for knowledge graph construction

Sources: [README.md:484-511](https://github.com/fighting41love/funNLP)

## Knowledge Graph Resources

The repository contains numerous tools and datasets for building, querying, and utilizing knowledge graphs for various domains.

| Knowledge Graph Type | Description | Examples |
|---------------------|-------------|----------|
| Open-domain | General knowledge graphs | XLORE Chinese-English cross-lingual encyclopedia KG |
| Domain-specific | Field-focused knowledge graphs | Medical QA system KG, Legal KG, Military KG |
| Character relationship | Social network graphs | Chinese character relationship KG |
| Media-based | Entertainment knowledge graphs | "One Piece" anime/manga KG |
| Commercial | Product and service KGs | JD product knowledge graph |
| Event-based | Events and causality graphs | Event triple extraction |
| Abstract | Conceptual knowledge graphs | Abstract knowledge graph (500K entities) |

Key knowledge graph resources include:

- **XLORE Chinese-English cross-lingual encyclopedia KG**: Integrates Baidu, Chinese Wikipedia, and English Wikipedia
- **Document graph generation tools**: Automatic generation of document knowledge graphs
- **Medical domain QA systems**: Based on medical knowledge graphs
- **Chinese character relationship KG**: Relationships between Chinese historical/fictional characters
- **AmpliGraph**: Python library for knowledge graph representation learning
- **Domain-specific knowledge graphs**: For military equipment, securities/stocks, medicine, and e-commerce
- **Causality relation graphs**: For causal event extraction and reasoning
- **Large-scale Chinese knowledge graph data**: With 1.4 billion entities

Sources: [README.md:515-552](https://github.com/fighting41love/funNLP)

## Other Traditional NLP Components

### Text Generation

The repository includes various text generation tools, from template-based to neural approaches:

- **Texar**: Toolkit for text generation and beyond
- **Text generation control models**: For controlled text generation
- **Automatic couplet generation**: Models that generate traditional Chinese poetic couplets
- **Comment generation systems**: Generate comments from article titles
- **SQL generation from natural language**: English-to-SQL generation tools
- **SimBERT**: BERT model integrating retrieval and generation
- **GPT-2 based text augmentation**: For specific topic text generation

Sources: [README.md:554-577](https://github.com/fighting41love/funNLP)

### Text Summarization

Tools for automatically generating concise summaries of longer texts:

- **Chinese text summarization**: Extractive summarization and keyword extraction
- **Resume automatic summarization**: Based on named entity recognition
- **TextTeaser**: Text auto-summarization library (English only)
- **BERT-based extractive summarization**: Using latest language models
- **Comprehensive text summarization guide**: Using deep learning for text summarization

Sources: [README.md:579-589](https://github.com/fighting41love/funNLP)

### Question Answering Systems

Resources for building systems that can answer questions based on knowledge bases or text:

- **Chinese chatbots**: Trainable on custom datasets for smart customer service, Q&A, etc.
- **Task-oriented dialogue systems**: For specific task completion
- **ConvLab**: Open-source multi-domain end-to-end dialogue system platform
- **Financial-legal domain chatbots**: Domain-specific conversational agents
- **Medical dialogue systems**: With 1.1M medical consultations and 4M doctor-patient conversations
- **Song-based QA chatbot**: Based on knowledge base of 140,000 songs

Sources: [README.md:591-623](https://github.com/fighting41love/funNLP)

### Text Correction

Tools for detecting and correcting errors in text:

- **Chinese text error detection**: Code modules for Chinese text correction
- **English spelling check libraries**: PySpellChecker
- **GitHub Typo Corpus**: Large-scale multi-language spelling/grammar error dataset
- **BertPunc**: BERT-based punctuation restoration model
- **Chinese writing proofreading tools**: For automated text review and correction

Sources: [README.md:625-637](https://github.com/fighting41love/funNLP)

### Document and Table Processing

Tools for handling documents and extracting structured information from them:

- **PyLaia**: Deep learning toolkit for handwritten document analysis
- **Document search engines**: Free document search tools
- **PDF information extraction**: Tools for automatically extracting PDF content
- **Table detection and rebuilding**: Using unet for document table detection
- **PDF table parsing tools**: Convert PDF tables to pandas dataframes
- **Table question answering**: Finding answers within tabular data

Sources: [README.md:679-718](https://github.com/fighting41love/funNLP)

## Integration of Traditional NLP Components

Traditional NLP resources can be integrated to create comprehensive text processing pipelines. The diagram below illustrates how different components work together to process Chinese text data:

```mermaid
flowchart LR
    subgraph "Text Input"
        RawText["Raw Text"]
    end

    subgraph "Preprocessing"
        Tokenization["Word Segmentation
        (jieba, HanLP)"]
        POS["Part-of-Speech Tagging"]
        NER["Named Entity Recognition"]
    end

    subgraph "Feature Extraction"
        WordVectors["Word Embeddings"]
        SyntaxParsing["Dependency Parsing"]
        SemanticsExtraction["Semantic Role Labeling"]
    end

    subgraph "Applications"
        Classification["Text Classification"]
        KG["Knowledge Graph Construction"]
        Generation["Text Generation"]
        QA["Question Answering"]
        Summarization["Text Summarization"]
    end

    RawText --> Tokenization
    Tokenization --> POS
    POS --> NER
    Tokenization --> WordVectors
    POS --> SyntaxParsing
    NER --> SemanticsExtraction
    WordVectors --> Classification
    SyntaxParsing --> KG
    SemanticsExtraction --> KG
    WordVectors --> Generation
    KG --> QA
    NER --> Summarization
    SyntaxParsing --> Summarization
```

Sources: [README.md:396-637](https://github.com/fighting41love/funNLP)

## Comprehensive Tools and Libraries

The repository includes several comprehensive NLP toolkits that integrate multiple functionalities:

| Tool | Description | Main Features |
|------|-------------|--------------|
| jieba | Chinese word segmentation tool | Segmentation, keyword extraction, part-of-speech tagging |
| HanLP | Java-based Chinese NLP toolkit | Segmentation, NER, parsing, classification |
| nlp4han | Chinese NLP toolkit | Sentence breaking, segmentation, POS tagging, chunking, parsing, NER |
| StanfordNLP | Pure Python NLP package | Multi-language support, complete NLP pipeline |
| Texthero | Efficient text processing package | Preprocessing, keyword extraction, NER, vector space analysis, visualization |
| JioNLP | Comprehensive Chinese NLP toolkit | Multiple text processing functionalities |
| Macadam | TensorFlow/Keras-based NLP toolkit | Text classification, sequence labeling, relation extraction |

Sources: [README.md:891-917](https://github.com/fighting41love/funNLP)

## Industry-Specific Applications

Traditional NLP resources in the repository are also organized by industry applications:

### Financial NLP

- **Financial negative information detection**: BDCI2019 competition solutions
- **Financial investment data extraction tools**: Open-source data extraction for investments
- **Financial domain chatbots**: Based on financial text processing
- **Small-scale financial knowledge graph**: Demonstration of financial KG construction flow

Sources: [README.md:975-983](https://github.com/fighting41love/funNLP)

### Medical NLP

- **Chinese medical NLP public resources**: Comprehensive collection
- **Medical text mining with spaCy**: Information extraction from medical texts
- **Medical entity recognition models**: Including dictionaries and corpus annotations
- **Medical knowledge graph QA systems**: Question answering based on medical knowledge graphs
- **Chinese medical dialogue datasets**: For training medical conversational systems
- **COVID-19 related data**: Chinese medical dialogues about COVID-19 and other pneumonia types

Sources: [README.md:985-996](https://github.com/fighting41love/funNLP)

### Legal NLP

- **Blackstone**: spaCy pipeline and NLP models for unstructured legal texts
- **Legal intelligence literature resources**: Comprehensive list
- **Legal domain chatbots**: Conversational agents for legal consultation
- **Crime knowledge graph assistant**: Including crime knowledge graph with 856 items, crime prediction based on 2.8M crime records, legal Q&A based on 200K legal Q&A pairs

Sources: [README.md:998-1006](https://github.com/fighting41love/funNLP)

## Conclusion

The traditional NLP resources in the funNLP repository provide a comprehensive toolkit for processing, analyzing, and generating Chinese text. While large language models have transformed many NLP applications, these traditional resources remain valuable for specific tasks, efficiency considerations, and building specialized systems. The modular nature of these resources allows developers to combine them in flexible ways to create custom NLP pipelines tailored to specific requirements.

---

# Page: Corpus and Text Data

# Corpus and Text Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Introduction

This document provides a comprehensive overview of the corpus and text data resources available in the funNLP repository. These resources form the foundation for various natural language processing tasks, serving as the raw materials for training, fine-tuning, and evaluating NLP models.

The focus is primarily on Chinese language resources, though multilingual and English corpora are also included. The collection spans general-purpose text collections to specialized domain-specific corpora, dialogue datasets, and benchmark evaluation datasets.

For information about lexicons and tokenization tools, see [Lexicons and Tokenization](#8.2).

## Corpus Categorization

The following diagram illustrates the main categories of corpus and text data resources available in the funNLP repository:

```mermaid
graph TD
    A["Corpus and Text Data"] --> B["General Chinese Corpora"]
    A --> C["Specialized Domain Corpora"]
    A --> D["Multilingual Corpora"]
    A --> E["Dialogue and Conversation Corpora"]
    A --> F["Benchmark and Evaluation Datasets"]
    A --> G["Ancient and Classical Text Corpora"]
    A --> H["Task-specific Datasets"]
    
    B --> B1["Chinese Word Vectors"]
    B --> B2["Chinese NLP Corpus"]
    B --> B3["Chinese Names Corpus"]
    B --> B4["WeChat Public Account Corpus"]
    
    C --> C1["Educational News Corpus"]
    C --> C2["Financial Knowledge Corpus"]
    C --> C3["Medical Dialogue Data"]
    C --> C4["JD Customer Service Data"]
    C --> C5["Legal NLP Resources"]
    
    D --> D1["WikiMatrix (85 languages)"]
    D --> D2["OPUS-100 (100 languages)"]
    D --> D3["Dakshina Dataset (South Asian)"]
    
    E --> E1["Chinese Chat Corpus"]
    E --> E2["Task-Oriented Dialogue Dataset"]
    E --> E3["CrossWOZ"]
    E --> E4["Cantonese-English Bilingual Corpus"]
    
    F --> F1["Chinese NLP Open Tasks"]
    F --> F2["CLUE Benchmark"]
    F --> F3["Chinese GLUE"]
    F --> F4["C-Eval"]
    F --> F5["GAOKAO-bench"]
    
    G --> G1["Ancient Poetry Database"]
    G --> G2["Classical-Modern Chinese Parallel Corpus"]
    
    H --> H1["Chinese Rumor Dataset"]
    H --> H2["Chinese QA Dataset"]
    H --> H3["Reading Comprehension Datasets"]
    H --> H4["Abbreviation Dataset"]
    H --> H5["Offensive Language Dataset"]
    H --> H6["Couplet Dataset"]
```

Sources: [README.md:340-394]()

## Corpus Processing Flow

The following diagram illustrates the typical data flow from raw corpora to NLP applications:

```mermaid
graph LR
    A["Raw Text Corpora"] --> B["Data Preprocessing"]
    B --> C["Tokenization/Word Segmentation"]
    C --> D["Feature Extraction"]
    D --> E["Training Data Preparation"]
    E --> F["Model Training"]
    F --> G["NLP Applications"]
    
    subgraph "Corpus Sources"
        A1["Web Data"] --> A
        A2["Literature"] --> A
        A3["Social Media"] --> A
        A4["Specialized Domains"] --> A
        A5["Government Data"] --> A
    end
    
    subgraph "NLP Tasks"
        G --> G1["Text Classification"]
        G --> G2["Named Entity Recognition"]
        G --> G3["Sentiment Analysis"]
        G --> G4["Machine Translation"]
        G --> G5["Question Answering"]
        G --> G6["Text Generation"]
    end
```

Sources: [README.md:397-411](), [README.md:487-497]()

## General Chinese Corpora

### Chinese Word Vectors

A comprehensive collection of Chinese word vectors trained on various corpora using different embedding techniques. These pre-trained word vectors can be directly used for downstream NLP tasks.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| Chinese-Word-Vectors | Various Chinese word vectors | github repo link in README.md |

Sources: [README.md:345]()

### Chinese Names Corpus

A corpus of Chinese person names, useful for named entity recognition tasks and systems requiring accurate identification of Chinese names.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| Chinese-Names-Corpus | Chinese person names dataset | wainshine/Chinese-Names-Corpus |

Sources: [README.md:344]()

### WeChat Public Account Corpus

A 3GB corpus containing texts from WeChat public accounts, with HTML removed for pure text content. Each line contains one article in JSON format, including the name of the WeChat public account, its ID, the article title, and content.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| weixin_public_corpus | 3GB WeChat public account articles in JSON format | github link in README.md |

Sources: [README.md:349]()

### Chinese NLP Corpus Collections

Several comprehensive collections of Chinese natural language processing corpora for various NLP tasks.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| ChineseNlpCorpus | Chinese NLP corpus collection | SophonPlus/ChineseNlpCorpus |
| Chinese-NLP-Corpus | Chinese natural language processing datasets | InsaneLife/ChineseNLPCorpus |

Sources: [README.md:350](), [README.md:357]()

## Specialized Domain Corpora

### Medical Dialogue Data

Large-scale Chinese medical dialogue datasets containing millions of medical consultations and doctor-patient dialogues, essential for building healthcare conversational AI.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| Chinese-medical-dialogue-data | Chinese medical dialogue dataset | Toyhom/Chinese-medical-dialogue-data |
| Medical-Dialogue-System | 1.1M medical consultations, 4M patient-doctor dialogues | UCSD-AI4H/Medical-Dialogue-System |
| COVID-Dialogue | COVID-19 and other types of pneumonia dialogue data | UCSD-AI4H/COVID-Dialogue |

Sources: [README.md:608](), [README.md:609](), [README.md:995]()

### Financial and Legal Corpora

Collections of financial and legal text resources for domain-specific NLP tasks.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| Financial-Knowledge-Graphs | Small-scale financial knowledge graph construction | jm199504/Financial-Knowledge-Graphs |
| awesome-financial-nlp | Financial NLP research resources | icoxfog417/awesome-financial-nlp |
| awesome-legal-nlp | Legal NLP resources list | maastrichtlawtech/awesome-legal-nlp |

Sources: [README.md:983](), [README.md:980](), [README.md:1006]()

### JD Customer Service Dialogue Data

A 42GB dataset of customer service dialogues from JD (a major Chinese e-commerce platform), useful for building customer service chatbots.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| JD Customer Service Data | 42GB customer service dialogue data | jd-aig/nlp_baai |

Sources: [README.md:363]()

## Multilingual Corpora

### Parallel Text Corpora

Collections of parallel text corpora for machine translation and cross-lingual NLP research.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| WikiMatrix | 85 languages, 1,620 language pairs, 135M parallel sentences | facebook/LASER |
| OPUS-100 | English-centric multilingual corpus (100 languages) | EdinburghNLP/opus-100-corpus |
| Dakshina Dataset | Parallel data for 12 South Asian languages | google-research-datasets/dakshina |

Sources: [README.md:358](), [README.md:384](), [README.md:383]()

## Dialogue and Conversation Corpora

### Chinese Chat Corpus

A collection of Chinese chat data from various sources including social media platforms, forums, and TV drama dialogues.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| chaotbot_corpus_Chinese | Multi-source Chinese chat data | codemayq/chaotbot_corpus_Chinese |
| qingyun | Interesting Chinese dialogue corpus | Doragd/Chinese-Chatbot-PyTorch-Implementation |

Sources: [README.md:346](), [README.md:596]()

### Task-Oriented Dialogue Datasets

Datasets designed for task-oriented dialogue systems.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| Task-Oriented-Dialogue-Dataset-Survey | Survey of task-oriented dialogue datasets | AtmaHou/Task-Oriented-Dialogue-Dataset-Survey |
| CrossWOZ | Large-scale cross-domain Chinese task-oriented dialogue dataset | github link in README.md |

Sources: [README.md:351](), [README.md:610]()

## Benchmark and Evaluation Datasets

### Chinese Language Understanding Benchmarks

Comprehensive benchmarks for evaluating Chinese language understanding capabilities.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| CLUE | Chinese Language Understanding Evaluation benchmark | CLUEbenchmark/CLUE |
| ChineseGLUE | Chinese General Language Understanding Evaluation | brightmart/ChineseGLUE |
| C-Eval | 13,948 multiple-choice questions across 52 subjects | SJTU-LIT/ceval |
| GAOKAO-Bench | Chinese college entrance exam benchmark | OpenLMLab/GAOKAO-Bench |

Sources: [README.md:372](), [README.md:380](), [README.md:138](), [README.md:393]()

## Ancient and Classical Text Corpora

### Chinese Poetry and Classical Text Collections

Collections of ancient Chinese poetry and classical texts.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| AncientPoetry | Ancient Chinese poetry database | panhaiqi/AncientPoetry |
| chinese-poetry | More comprehensive ancient poetry collection | chinese-poetry/chinese-poetry |
| Classical-Modern | Classical Chinese-Modern Chinese parallel corpus | NiuTrans/Classical-Modern |

Sources: [README.md:359](), [README.md:360](), [README.md:391]()

## Task-specific Datasets

### Chinese Rumor Dataset

A dataset for rumor detection and fact-checking systems.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| Chinese_Rumor_Dataset | Chinese rumors in JSON format | thunlp/Chinese_Rumor_Dataset |

Sources: [README.md:347](), [README.md:373]()

### Question Answering and Reading Comprehension

Datasets for developing and evaluating QA and reading comprehension models.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| Chinese QA Dataset | Chinese question-answer pairs | Baidu link in README.md |
| Chinese-RC-Datasets | Chinese reading comprehension datasets | ymcui/Chinese-RC-Datasets |
| DRCD & CMRC 2018 | Chinese extractive reading comprehension datasets | ymcui/Chinese-BERT-wwm |

Sources: [README.md:348](), [README.md:385](), [README.md:382]()

### Couplet and Creative Text Datasets

Datasets for creative text generation tasks.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| couplet-dataset | 700,000+ Chinese couplet pairs | wb14123/couplet-dataset |

Sources: [README.md:361](), [README.md:365](), [README.md:390]()

## Applications of Corpus Data

The following diagram illustrates how corpus data is utilized in various Chinese NLP applications:

```mermaid
flowchart TD
    A["Chinese NLP Corpus"] --> B["Model Training"]
    A --> C["Evaluation"]
    A --> D["Research"]
    
    B --> B1["Word Vectors"]
    B --> B2["Language Models"]
    B --> B3["Task-specific Models"]
    
    C --> C1["Benchmark Testing"]
    C --> C2["Model Comparison"]
    
    D --> D1["Linguistic Analysis"]
    D --> D2["Domain Knowledge Extraction"]
    
    B1 --> E["Applications"]
    B2 --> E
    B3 --> E
    C1 --> F["Improvements"]
    C2 --> F
    D1 --> G["New Insights"]
    D2 --> G
    
    E --> H1["Chatbots"]
    E --> H2["Search Engines"]
    E --> H3["Machine Translation"]
    E --> H4["Content Generation"]
    
    F --> I1["Model Optimization"]
    F --> I2["Architecture Design"]
    
    G --> J1["Linguistic Theories"]
    G --> J2["Domain Knowledge"]
```

Sources: [README.md:554-578](), [README.md:580-591](), [README.md:592-623]()

## Recently Added Resources

### Large Language Model Datasets

Several datasets specifically designed for training and evaluating large language models.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| UltraChat | Large-scale, information-rich, multi-turn dialogue data | thunlp/UltraChat |
| MMC4 | Multimodal dataset: 5.8B images, 100M documents, 40B tokens | allenai/mmc4 |
| LLM's Datasets | Various datasets for LLM training and evaluation | RUCAIBox/LLMSurvey |

Sources: [README.md:329-336]()

### Specialized Evaluation Corpora

Datasets designed to evaluate specific capabilities of language models.

| Resource Name | Description | Link in Repository |
|--------------|-------------|-------------------|
| Ambiguity Dataset | 1,645 examples with different types of ambiguity | alisawuffles/ambient |
| ConvFinQA | Financial data question answering corpus | robustfin.github.io |
| CodeGPT-data | 32K Chinese code dialogue dataset | zxx000728/CodeGPT |

Sources: [README.md:328](), [README.md:333](), [README.md:336]()

## Summary

The funNLP repository provides a rich collection of corpus and text data resources covering various aspects of Chinese NLP and multilingual processing. These resources form the foundation for developing, training, and evaluating NLP models across a wide range of applications.

The corpora are organized into different categories based on their domain, language, and intended use case, making it easier to locate appropriate resources for specific NLP tasks. From general Chinese text collections to specialized domain-specific datasets, from dialogue corpora to benchmark evaluation sets, these resources provide comprehensive coverage for Chinese NLP research and development needs.

---

# Page: Lexicons and Tokenization

# Lexicons and Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This page documents the lexicon resources and tokenization tools available in the funNLP repository. These components provide the foundational building blocks for text processing and serve as essential elements in many NLP tasks. While modern deep learning approaches like Large Language Models (as covered in [Large Language Models (LLMs)](#2)) often handle tokenization internally, traditional NLP tasks still rely heavily on explicit lexical analysis and specialized tokenization strategies, especially for languages with complex writing systems like Chinese.

## Introduction to Lexicons and Tokenization

Lexicons and tokenization represent core components in natural language processing pipelines, particularly for languages like Chinese where word boundaries are not explicitly marked by spaces.

```mermaid
flowchart TD
    A["Raw Text Input"] --> B["Tokenization"]
    B --> C["Lexical Analysis"]
    C --> D["Downstream NLP Tasks"]
    
    B --> B1["Word Segmentation"]
    B --> B2["Character Splitting"]
    B --> B3["Subword Tokenization"]
    
    C --> C1["Part-of-Speech Tagging"]
    C --> C2["Named Entity Recognition"]
    C --> C3["Word Sense Disambiguation"]
    
    D --> D1["Sentiment Analysis"]
    D --> D2["Text Classification"]
    D --> D3["Machine Translation"]
    D --> D4["Knowledge Graph Construction"]
```

Sources: [README.md:397-446](). This shows the position of lexicons and tokenization in the traditional NLP pipeline.

## Types of Lexicons in the Repository

The funNLP repository contains a diverse collection of lexicons for various purposes, ranging from general language resources to domain-specific vocabularies.

### General Language Lexicons

These lexicons provide broad coverage of Chinese language components:

- Chinese character decomposition dictionary (汉语拆字词典)
- Chinese-Xinhua dictionary with idioms, common phrases, and characters
- Chinese name database and extraction tools
- Polyphone character dictionary for handling characters with multiple pronunciations
- Traditional-Simplified Chinese conversion resources

### Domain-Specific Lexicons

The repository includes specialized lexicons for various domains:

```mermaid
graph TD
    subgraph "Domain-Specific Lexicons"
        IT["IT Vocabulary"]
        Finance["Financial Terms"]
        Legal["Legal Terminology"]
        Medical["Medical Dictionary"]
        Automotive["Automotive Terms"]
        Poetry["Poetry Lexicon"]
        Geography["Geographic Names"]
        History["Historical Figures"]
        Food["Food & Cuisine"]
        Animals["Animal Names"]
    end
    
    Lexicons["Lexical Resources"] --> General["General Purpose"]
    Lexicons --> Domain["Domain-Specific"]
    Lexicons --> Sentiment["Sentiment Analysis"]
    Lexicons --> Entity["Entity Libraries"]
    
    Domain --> IT
    Domain --> Finance
    Domain --> Legal
    Domain --> Medical
    Domain --> Automotive
    Domain --> Poetry
    Domain --> Geography
    Domain --> History
    Domain --> Food
    Domain --> Animals
    
    Entity --> Companies["Company Names"]
    Entity --> PersonNames["Person Names"]
    Entity --> BrandNames["Brand Names"]
```

Sources: [README.md:412-414](). This represents the diverse lexical resources available in the repository, particularly highlighting the domain-specific lexicons organized by Tsinghua University.

### Special Purpose Lexicons

- Sensitivity/profanity word filters (both Chinese and English)
- Chinese stop words
- Sentiment value lexicons assigning emotional polarity scores to words
- Synonym and antonym libraries for Chinese
- Car brands and parts vocabulary
- Criminal legal terms and classification models

## Tokenization Tools and Approaches

Chinese tokenization is particularly challenging due to the lack of explicit word boundaries. The repository provides multiple approaches to address this:

### Chinese Word Segmentation

Several specialized tools are available for Chinese word segmentation:

- Jieba: The most popular Chinese word segmentation library
- HanLP: A comprehensive Chinese NLP toolkit with advanced segmentation capabilities
- FastJieba: An accelerated version of Jieba for high-performance applications
- Bidirectional LSTM + CRF models for word segmentation and POS tagging
- Universal Transformer + CRF implementations for Chinese word segmentation

### Multilingual Tokenization Support

```mermaid
flowchart LR
    A["Input Text"] --> B{"Language Detection"}
    B -->|"Chinese"| C["Chinese Segmentation"]
    B -->|"Japanese/Korean"| D["MeCab Tokenization"]
    B -->|"English/Latin"| E["Space-based Tokenization"]
    
    C --> C1["jieba"]
    C --> C2["HanLP"]
    C --> C3["BERT-based Tokenizers"]
    
    D --> D1["Python-MeCab Interface"]
    
    E --> E1["wordninja"]
    E --> E2["Huggingface Tokenizers"]
    
    C1 --> F["Tokens Output"]
    C2 --> F
    C3 --> F
    D1 --> F
    E1 --> F
    E2 --> F
```

Sources: [README.md:402-409](), [README.md:415-418](), [README.md:433-435](). This diagram shows how the repository handles tokenization across different languages.

## Key Tokenization Resources

### Chinese Tokenization Tools

The repository includes several state-of-the-art Chinese segmentation tools:

1. **Jieba (结巴分词)**: A popular Chinese word segmentation module with several modes:
   - Precise Mode: Accurate but slower segmentation
   - Full Mode: Returns all possible word combinations
   - Search Engine Mode: Optimized for search queries

2. **HanLP**: Comprehensive natural language processing toolkit for Chinese:
   - Word segmentation
   - Part-of-speech tagging
   - Named entity recognition
   - Dependency parsing

3. **Neural Network-based Segmentation**:
   - Bi-LSTM + CRF implementations
   - Transformer-based models

### Character and Word Conversion Tools

Tools for handling character-level operations:

1. **Python-Pinyin**: Chinese character to pinyin (phonetic notation) conversion tool
2. **ZHTools**: Chinese traditional-simplified character conversion utility
3. **Chinese With English**: Tool for simulating Chinese pronunciation using English 

## Specialized Lexical Analysis Tools

### Named Entity Recognition

The repository offers several approaches to Chinese named entity recognition:

- Rule-based name extraction (人名抽取功能) for modern and ancient Chinese names, Japanese names, etc.
- Character feature extractors for deep learning-based NER
- BERT and other pre-trained model-based NER systems

### Word Similarity and Relationships

Resources for determining semantic relationships between words:

- Chinese synonym library (同义词库)
- Chinese antonym library (反义词库)
- Negation word library (否定词库)
- Sound Shape Code (SSC) for calculating Chinese character string similarity

## Integration with Modern NLP Approaches

While traditional lexicons and tokenization remain important, the repository also includes bridges to modern approaches:

```mermaid
flowchart TD
    subgraph "Traditional NLP"
        A1["Dictionaries & Lexicons"]
        A2["Rule-based Tokenization"]
        A3["Statistical Models"]
    end
    
    subgraph "Modern NLP"
        B1["Neural Word Embeddings"]
        B2["Contextual Representations"]
        B3["Language Models"]
    end
    
    A1 -->|"Enhance"| B1
    A1 -->|"Provide Features"| B2
    A2 -->|"Preprocessing"| B3
    
    B1 -->|"Improve"| A3
    B2 -->|"Supplement"| A1
    B3 -->|"Generate"| C["Synthetic Lexical Data"]
    
    C -->|"Expand"| A1
```

Sources: [README.md:435-443](), [README.md:422-427](). This diagram illustrates how traditional lexical resources integrate with and enhance modern deep learning approaches.

## Common Use Cases

### Text Preprocessing

Lexicons and tokenization tools form the foundation of text preprocessing:

1. **Document Cleaning**:
   - Filtering sensitive or inappropriate content using sensitivity word filters
   - Removing stop words for more efficient processing

2. **Text Normalization**:
   - Traditional to simplified Chinese conversion
   - Chinese character decomposition for handling rare characters

3. **Segmentation for Analysis**:
   - Breaking text into meaningful units for further processing
   - Specialized segmentation for particular domains (medical, legal, etc.)

### Enhanced Information Extraction

Lexicons support more accurate extraction of key information:

- Identifying named entities using specialized lexicons
- Extracting domain-specific terminology using field-specific dictionaries
- Recognizing relationships between entities based on semantic lexicons

## Available Resources Table

Below is a summary of major lexical and tokenization resources in the repository:

| Resource Type | Examples | Description |
|---------------|----------|-------------|
| General Lexicons | Chinese-Xinhua, Character Decomposition Dictionary | Basic language resources for Chinese characters and words |
| Specialized Dictionaries | Medical, Legal, Financial, IT | Domain-specific terminology collections |
| Name Databases | Chinese Names Corpus, World Name Database | Person name collections across languages |
| Tokenization Tools | Jieba, HanLP, FastJieba | Word segmentation tools for Chinese |
| Character Conversion | Python-Pinyin, ZHTools | Tools for character conversion and transliteration |
| Text Filters | Sensitivity Word Filters, Stop Words | Resources for filtering and cleaning text |
| Semantic Lexicons | Synonym Library, Sentiment Value Lexicon | Resources capturing word meanings and relationships |

Sources: [README.md:397-444]()

## Conclusion

Lexicons and tokenization tools provide essential foundation for text processing in Chinese and other languages. While deep learning approaches have advanced the field significantly, these fundamental resources remain crucial, especially for languages with complex writing systems. The funNLP repository offers a comprehensive collection of lexical resources and tokenization tools that support both traditional NLP approaches and enhance modern deep learning techniques.

The resources in this section can be effectively combined with other components in the repository, such as Information Extraction ([Information Extraction](#8.3)) and Knowledge Graphs ([Knowledge Graphs](#8.4)), to build comprehensive NLP systems.

---

# Page: Information Extraction

# Information Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



Information Extraction (IE) refers to the automatic extraction of structured information from unstructured text data. This page documents the information extraction tools and resources available in the funNLP repository, focusing on technologies and implementations for extracting entities, relationships, events, and other structured data from text. For knowledge graph construction and usage based on extracted information, see [Knowledge Graphs](#8.4).

## Overview of Information Extraction

Information extraction serves as a crucial bridge between raw text and structured data. By identifying and organizing entities, relationships, and attributes from unstructured content, IE enables downstream applications like question answering, knowledge graph construction, and semantic search.

### Information Extraction Pipeline

```mermaid
graph TD
    A["Unstructured Text"] --> B["Text Preprocessing"]
    B --> C["Entity Recognition"]
    B --> D["Keyphrase Extraction"]
    C --> E["Relation Extraction"]
    C --> F["Event Extraction"]
    D --> E
    E --> G["Knowledge Graph Construction"]
    F --> G
    G --> H["Structured Knowledge"]
```

Sources: [README.md:484-513]()

## Named Entity Recognition (NER)

Named Entity Recognition involves identifying and classifying named entities in text into predefined categories such as person names, organizations, locations, medical codes, time expressions, quantities, and monetary values.

### NER Architectures in funNLP

```mermaid
graph LR
    Text["Input Text"] --> Preprocessing["Preprocessing"]
    Preprocessing --> Models["NER Models"]
    
    Models --> Traditional["Traditional Methods"]
    Models --> Neural["Neural Network Methods"]
    
    Traditional --> Rules["Rule-based Extraction"]
    Traditional --> CRF["Conditional Random Fields"]
    
    Neural --> LSTM["LSTM-CRF"]
    Neural --> BERT["BERT-based Models"]
    Neural --> Lattice["Lattice LSTM"]
    
    Rules --> Output["Named Entities"]
    CRF --> Output
    LSTM --> Output
    BERT --> Output
    Lattice --> Output
```

Sources: [README.md:488-511]()

### Key NER Tools and Resources

| Tool/Resource | Description | Application Domain |
|---------------|-------------|-------------------|
| BERT-NER-Pytorch | Three different modes of BERT Chinese NER experiments | General NER |
| BERT-BiLSTM-CRF-NER | BERT with BiLSTM-CRF for Chinese NER (TensorFlow) | General NER |
| LSTM-CRF-medical | Medical entity recognition with dictionary support | Healthcare |
| Batch_Parallel_LatticeLSTM | Batch parallel implementation of Lattice LSTM for Chinese NER | General NER |
| bert-Kashgari | Keras-based wrapper for classification and sequence labeling | General NLP |
| cocoNLP | Extraction of person names, addresses, emails, phone numbers | Information Extraction |

Sources: [README.md:488-511]()

### BERT-Based NER Architecture

```mermaid
graph TD
    Input["Input Text"] --> Tokenizer["BERT Tokenizer"]
    Tokenizer --> BERT["BERT Encoder"]
    BERT --> Features["Contextual Representations"]
    Features --> FC["Fully Connected Layer"]
    FC --> CRF["Conditional Random Field"]
    CRF --> Output["Entity Tags: B-PER, I-PER, B-ORG, etc."]
```

Sources: [README.md:497-501]()

## Relation Extraction

Relation extraction identifies semantic relationships between entities mentioned in text, enabling the creation of structured knowledge bases from unstructured content.

### Relation Extraction Process

```mermaid
graph TD
    Text["Text Document"] --> NER["Named Entity Recognition"]
    NER --> EntityPairs["Entity Pairs Generation"]
    EntityPairs --> Features["Feature Extraction"]
    Features --> Classification["Relation Classification"]
    Classification --> Method1["Neural Network Models"]
    Classification --> Method2["Pipeline Approaches"]
    Classification --> Method3["Distant Supervision"]
    Method1 --> Results["Extracted Relations"]
    Method2 --> Results
    Method3 --> Results
```

Sources: [README.md:489-490](), [README.md:496]()

### Relation Extraction Resources

| Resource | Description | Technology |
|----------|-------------|------------|
| OpenNRE-PyTorch | Neural network relation extraction (English) | PyTorch |
| Entity-Relation-Extraction | Pipeline entity and relation extraction | TensorFlow, BERT |
| open-entity-relation-extraction | Knowledge triple extraction | Dependency Parsing |
| Distant-Supervised-Chinese-Relation-Extraction | Distant supervised relation extraction | Chinese NLP |
| baidu/information-extraction | Baidu's benchmark information extraction system | Enterprise-grade |

Sources: [README.md:489-490](), [README.md:504-505]()

## Keyphrase Extraction

Keyphrase extraction identifies the most important phrases or terms in a document, useful for document indexing, summarization, and content recommendation.

### Keyphrase Extraction Methods

```mermaid
graph TD
    Document["Document"] --> Preprocessing["Preprocessing"]
    Preprocessing --> Candidates["Candidate Generation"]
    Candidates --> Scoring["Phrase Scoring"]
    Scoring --> Methods["Scoring Methods"]
    Methods --> Statistical["Statistical Features"]
    Methods --> Graph["Graph-based Algorithms"]
    Methods --> Embedding["Embedding-based"]
    Methods --> Supervised["Supervised Learning"]
    Statistical --> Selection["Selection of Top Keyphrases"]
    Graph --> Selection
    Embedding --> Selection
    Supervised --> Selection
```

Sources: [README.md:491-493]()

### Keyphrase Extraction Tools

| Tool | Description | Features |
|------|-------------|----------|
| pke | Keyphrase extraction package | Python library |
| chinese_keyphrase_extractor (CKPE) | Tool for Chinese keyphrase extraction | Fast extraction |
| SIFRank_zh | Chinese keyword extraction based on pre-trained models | Semantic embeddings |
| TextRank4ZH | Chinese text summarization and keyphrase extraction | Graph-based |

Sources: [README.md:491-493](), [README.md:498](), [README.md:507-509]()

## Specific Information Extraction

Specialized extraction tools target particular information types like times, dates, addresses, contact details, and document-specific data.

### Types of Specific Information Extraction

```mermaid
graph TD
    Text["Text Data"] --> Types["Specific Information Types"]
    Types --> Time["Temporal Information"]
    Types --> Contact["Contact Information"]
    Types --> Address["Address Data"]
    Types --> Numbers["Numeric Data"]
    Types --> Document["Document-specific Data"]
    
    Time --> TimeNLP["Time-NLP Extractor"]
    Contact --> cocoNLP["cocoNLP"]
    Address --> AddressSegment["Chinese Address Segmentation"]
    Numbers --> MicrosoftRecognizers["Microsoft Recognizers"]
    Document --> ResumeParser["Resume Parser"]
```

Sources: [README.md:488](), [README.md:502-503](), [README.md:505-506](), [README.md:509-510]()

### Key Tools for Specific Information Extraction

| Tool | Extracted Information | Features |
|------|----------------------|----------|
| Time-NLP | Temporal expressions | Java/Python versions |
| cocoNLP | People, addresses, emails, phone numbers | Multi-type extractor |
| Microsoft Recognizers-Text | Numbers, units, date/time | Multilingual support |
| chinese-address-segment | Chinese addresses | Sequence labeling |
| pyresparser | Resume information | Document parsing |

Sources: [README.md:488](), [README.md:502-503](), [README.md:505-510]()

## Entity Linking

Entity linking bridges the gap between extracted entities and knowledge bases by disambiguating and connecting entity mentions to their corresponding entries in knowledge bases.

### Entity Linking Workflow

```mermaid
graph TD
    Text["Input Text"] --> NER["Named Entity Recognition"]
    NER --> Mentions["Entity Mentions"]
    Mentions --> Candidates["Candidate Generation"]
    Candidates --> Ranking["Candidate Ranking"]
    Ranking --> Linking["Entity Disambiguation"]
    Linking --> KB["Knowledge Base Entries"]
```

Sources: [README.md:492]()

### Entity Linking Tools

| Tool | Description | Features |
|------|-------------|----------|
| BLINK | State-of-the-art entity linking library | Disambiguates entities |

Sources: [README.md:492]()

## Information Extraction Applications

Information extraction serves as a foundation for various NLP applications across different domains.

### Domain-Specific Applications

```mermaid
graph TD
    IE["Information Extraction"] --> Domains["Application Domains"]
    
    Domains --> Medical["Medical Domain"]
    Domains --> Financial["Financial Domain"]
    Domains --> Legal["Legal Domain"]
    Domains --> General["General Domain"]
    
    Medical --> MedicalNER["Medical Entity Recognition"]
    Medical --> EHR["Electronic Health Records"]
    
    Financial --> FinIE["Financial IE"]
    Financial --> MarketAnalysis["Market Analysis"]
    
    Legal --> LegalDoc["Legal Document Analysis"]
    Legal --> CaseLaw["Case Law Mining"]
    
    General --> KG["Knowledge Graph Construction"]
    General --> QA["Question Answering"]
```

Sources: [README.md:495](), [README.md:921-982]()

## Integration with Knowledge Graphs

The extracted information serves as the building blocks for knowledge graph construction, allowing for complex reasoning and question answering.

### Information Extraction to Knowledge Graph Pipeline

```mermaid
graph LR
    Texts["Text Corpus"] --> IE["Information Extraction"]
    IE --> Entities["Entity Repository"]
    IE --> Relations["Relation Repository"]
    IE --> Events["Event Repository"]
    
    Entities --> KGC["Knowledge Graph Construction"]
    Relations --> KGC
    Events --> KGC
    
    KGC --> KG["Knowledge Graph"]
    KG --> Applications["Applications"]
    
    Applications --> QA["Question Answering"]
    Applications --> Recommendation["Recommendation Systems"]
    Applications --> Reasoning["Knowledge Reasoning"]
```

Sources: [README.md:514-552]()

## Resources by Language Support

| Task | Chinese Support | English Support | Multilingual |
|------|----------------|-----------------|-------------|
| Named Entity Recognition | Strong | Moderate | Limited |
| Relation Extraction | Strong | Strong | Limited |
| Keyphrase Extraction | Strong | Moderate | Limited |
| Entity Linking | Moderate | Strong | Limited |
| Specific Information Extraction | Strong | Moderate | Moderate |

Sources: [README.md:486-510]()

## Future Directions

The field of information extraction continues to evolve rapidly with the advancement of large language models and multimodal approaches. Key future directions include:

1. Zero/few-shot information extraction with large language models
2. Cross-lingual and multilingual information extraction
3. Multimodal information extraction from text, images, and audio
4. Domain adaptation for specialized fields like medicine, finance, and law
5. Self-supervised approaches requiring less labeled data

Sources: [README.md:12-175]()

Information extraction remains a foundational technology for converting unstructured text into structured knowledge, enabling numerous downstream applications in natural language processing and knowledge management.

---

# Page: Knowledge Graphs

# Knowledge Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This page covers knowledge graph resources in the funNLP repository, including tools for knowledge graph construction, representation learning, and domain-specific applications. Knowledge graphs represent structured information about entities and their relationships, serving as foundations for semantic search, question answering, and intelligent information systems. This document focuses on traditional knowledge graph technologies; for information about Large Language Model applications in question answering, see [Document Q&A Systems](#3).

## Overview of Knowledge Graphs in funNLP

The funNLP repository contains a diverse collection of knowledge graph resources, ranging from general-purpose knowledge bases to specialized domain knowledge graphs, along with tools for construction, querying, and application development.

```mermaid
flowchart TD
    KG["Knowledge Graphs in funNLP"]
    
    KG --> Construction["Construction Tools"]
    KG --> Datasets["Datasets & Resources"]
    KG --> Learning["Representation Learning"]
    KG --> Domain["Domain-Specific KGs"]
    KG --> Applications["Applications"]
    
    Construction --> Extraction["Entity & Relation Extraction"]
    Construction --> Generation["Graph Generation"]
    Construction --> Integration["Data Integration"]
    
    Datasets --> XLORE["XLORE Cross-lingual KG"]
    Datasets --> OpenKG["OpenKG.CN Collections"]
    Datasets --> KnowledgeGraphData["Large-scale Chinese KG"]
    
    Learning --> AmpliGraph["AmpliGraph Library"]
    Learning --> LibKGE["LibKGE Embedding Library"]
    Learning --> DGLKE["DGL-KE Graph Embedding"]
    
    Domain --> Medical["Medical Knowledge Graphs"]
    Domain --> Person["Person Relationship Graphs"]
    Domain --> Financial["Financial Knowledge Graphs"]
    Domain --> Military["Military Domain KG"]
    Domain --> Causality["Causality Relationship Graphs"]
    
    Applications --> QA["Question Answering Systems"]
    Applications --> TextGrapher["Document Graph Generation"]
    Applications --> EntityLinking["Entity Linking (BLINK)"]
```

*Knowledge Graph Ecosystem in funNLP Repository*

Sources: [README.md:514-549]()

## Knowledge Graph Construction

The repository contains various tools and frameworks for constructing knowledge graphs from unstructured text and structured data sources. These tools support the entire knowledge graph pipeline from text processing to entity extraction and relationship identification.

### Entity and Relation Extraction

Entity and relation extraction form the foundation of knowledge graph construction. Several tools in the repository focus on extracting structured information from text:

```mermaid
flowchart LR
    Text["Text Data"] --> Preprocessing["Text Preprocessing"]
    Preprocessing --> NER["Named Entity Recognition"]
    Preprocessing --> RE["Relation Extraction"]
    
    NER --> KG_NER["KnowledgeGraph_NER\n(Medical Entity Recognition)"]
    NER --> BERT["BERT-AttributeExtraction\n(Person Attributes)"]
    
    RE --> EventTriples["EventTriplesExtraction\n(Dependency Syntax)"]
    RE --> DistantRE["Distant-Supervised-Chinese\n-Relation-Extraction"]
    
    KG_NER --> KG["Knowledge Graph Construction"]
    BERT --> KG
    EventTriples --> KG
    DistantRE --> KG
    
    KG --> Storage["Graph Storage\n(MongoDB, Neo4j, etc.)"]
    KG --> Embedding["Graph Embedding\n(AmpliGraph, LibKGE, DGL-KE)"]
    
    Storage --> Applications["KG Applications"]
    Embedding --> Applications
```

*Knowledge Graph Construction Pipeline*

Sources: [README.md:514-549]()

Key tools for entity and relation extraction:
- **EventTriplesExtraction**: Extracts event triples based on dependency syntax and semantic role labeling
- **KnowledgeGraph_NER**: Focuses on named entity recognition for Chinese medical knowledge graphs
- **BERT-AttributeExtraction**: Uses BERT-based methods to extract attributes from Baidu Baike person entries
- **Jiagu**: A comprehensive NLP tool that includes knowledge graph relation extraction capabilities

### Knowledge Graph Frameworks

The repository includes several frameworks for building and managing knowledge graphs:

| Framework | Description | Key Features |
|-----------|-------------|--------------|
| Zincbase | Knowledge graph construction toolkit | Building and querying knowledge graphs |
| TextGrapher | Document graph generation | Automatic conversion of documents to graph format |
| dstlr | Platform for KG construction from unstructured text | Scalable architecture for large text processing |
| AbstractKnowledgeGraph | Abstract knowledge graph framework | Support for noun entities, state descriptions, and event actions |

Sources: [README.md:520-536]()

## Domain-Specific Knowledge Graphs

The repository contains knowledge graphs and related tools for various specialized domains:

### Medical Knowledge Graphs

Medical domain knowledge graphs serve as the foundation for clinical decision support systems, medical question answering, and healthcare information retrieval.

```mermaid
flowchart TB
    MedicalKG["Medical Knowledge Graphs"]
    
    MedicalKG --> MedicalData["Medical Data Sources"]
    MedicalKG --> MedicalNER["Medical Entity Recognition"]
    MedicalKG --> MedicalQA["Medical QA Systems"]
    
    MedicalData --> COVID["COVID-19 Dataset\n(COKG-19)"]
    MedicalData --> EMR["Electronic Medical Records"]
    MedicalData --> MedicalTexts["Medical Literature"]
    
    MedicalNER --> KG_NER["KnowledgeGraph_NER"]
    
    MedicalQA --> QASystemOnMedicalGraph["QASystemOnMedicalGraph"]
    MedicalQA --> KGQA_Medicine["KGQA-Based-On-medicine"]
    
    MedicalNER --> MedicalKGConstruction["Medical KG Construction"]
    MedicalData --> MedicalKGConstruction
    
    MedicalKGConstruction --> Applications["Medical Applications"]
    MedicalQA --> Applications
```

*Medical Knowledge Graph Ecosystem*

Sources: [README.md:521-547]()

Notable medical knowledge graph resources:
- **QASystemOnMedicalGraph**: Question answering system based on medical domain knowledge graphs
- **KGQA-Based-On-medicine**: Intelligent QA system leveraging medical knowledge graphs
- **COKG-19**: Large-scale, structured, bilingual knowledge graph about COVID-19

### Other Domain-Specific Knowledge Graphs

The repository contains knowledge graphs for various other domains:

| Domain | Resource | Description |
|--------|----------|-------------|
| Person Relations | PersonRelationKnowledgeGraph | Chinese person relationship knowledge graph |
| E-commerce | ProductKnowledgeGraph | JD product knowledge graph |
| Military | QAonMilitaryKG | Military domain knowledge graph with question answering |
| Finance | Stock-Knowledge-Graph | Stock knowledge graph/knowledge base |
| Entertainment | ONEPIECE-KG | Knowledge graph for the anime "One Piece" |
| Causality | CausalityEventExtraction | Tools for causality relationship graph extraction |

Sources: [README.md:522-548]()

## Knowledge Graph Representation Learning

Knowledge graph representation learning involves transforming entities and relationships into continuous vector spaces while preserving the structural information of the graph.

### Embedding Libraries

The repository includes several libraries for knowledge graph representation learning:

```mermaid
flowchart LR
    KG["Knowledge Graph"] --> Embedding["Knowledge Graph Embedding"]
    
    Embedding --> AmpliGraph["AmpliGraph\n(Python Library)"]
    Embedding --> LibKGE["LibKGE\n(Reproducible Research)"]
    Embedding --> DGLKE["DGL-KE\n(Graph Embedding)"]
    
    AmpliGraph --> Models["Embedding Models"]
    LibKGE --> Models
    DGLKE --> Models
    
    Models --> TransE["TransE"]
    Models --> DistMult["DistMult"]
    Models --> ComplEx["ComplEx"]
    Models --> ConvE["ConvE"]
    
    Models --> Applications["Applications"]
    
    Applications --> LinkPrediction["Link Prediction"]
    Applications --> EntityClassification["Entity Classification"]
    Applications --> RelationPrediction["Relation Prediction"]
    Applications --> KGCompletion["KG Completion"]
```

*Knowledge Graph Representation Learning Framework*

Sources: [README.md:523-550]()

Key libraries:
- **AmpliGraph**: Python library for knowledge graph representation learning and concept link prediction
- **LibKGE**: Library for knowledge graph embeddings, focused on reproducible research 
- **DGL-KE**: Graph embedding representation learning algorithm

## Knowledge Graph Applications

### Question Answering Systems

Knowledge graph-based question answering systems use structured knowledge to answer natural language questions.

```mermaid
flowchart TB
    subgraph "Input & Preparation"
        Query["User Question"] --> Preprocessing["Question Preprocessing"]
        Preprocessing --> QueryRepresentation["Query Representation"]
    end
    
    subgraph "Knowledge Graph Processing"
        KG["Knowledge Graph"] --> EntityExtraction["Entity Extraction"]
        KG --> KGEmbedding["KG Embedding"]
        
        EntityExtraction --> EntityLinking["Entity Linking\n(BLINK)"]
        EntityLinking --> Subgraph["Retrieve Relevant Subgraph"]
    end
    
    subgraph "QA System"
        QueryRepresentation --> Match["Query-Graph Matching"]
        Subgraph --> Match
        KGEmbedding --> Match
        
        Match --> AnswerGeneration["Answer Generation"]
        AnswerGeneration --> Answer["Final Answer"]
    end
    
    subgraph "KG-QA Systems in funNLP"
        KBQA["KBQA-BERT"] 
        MedicalQA["QASystemOnMedicalGraph"]
        MilitaryQA["QAonMilitaryKG"]
    end
```

*Knowledge Graph Question Answering Architecture*

Sources: [README.md:527-541]()

Key question answering systems:
- **KBQA-BERT**: Question answering system based on knowledge graphs, using BERT
- **QASystemOnMedicalGraph**: Medical domain QA system
- **QAonMilitaryKG**: Military domain question answering system

### Other Applications

Knowledge graphs power various other applications in the repository:

| Application | Description | Tool/Resource |
|-------------|-------------|---------------|
| Document Analysis | Automatic generation of document graphs | TextGrapher |
| Entity Linking | Connecting text mentions to entities in knowledge bases | BLINK |
| Information Extraction | Extracting structured information from text | EventTriplesExtraction |
| Semantic Search | Concept-based information retrieval | Various KG applications |

Sources: [README.md:520-530]()

## Knowledge Graph Resources

### Datasets and Collections

The repository contains numerous knowledge graph datasets:

- **XLORE**: Cross-lingual knowledge graph from Tsinghua University that integrates data from Baidu, Chinese Wikipedia, and English Wikipedia
- **OpenKG.CN**: 132 knowledge graph datasets covering various domains
- **KnowledgeGraphData**: Large-scale Chinese knowledge graph with 1.4 billion entities
- **CausalDataset**: Datasets for causality relationship extraction

### Learning Resources

Resources for learning about knowledge graphs:

- **KnowledgeGraphCourse**: Graduate course on knowledge graphs from Southeast University
- **Knowledge-Graph**: Collection of resources on deep learning for knowledge graphs
- **Awesome-Knowledge-Graph**: Comprehensive list of learning materials and resources

Sources: [README.md:524-540]()

## Conclusion

Knowledge graphs in the funNLP repository span a wide range of domains, tools, and applications. They provide structured representations of knowledge that power various NLP tasks, from entity extraction to complex question answering systems. The resources include both general-purpose knowledge bases and specialized domain knowledge graphs, along with tools for their construction, representation, and application.