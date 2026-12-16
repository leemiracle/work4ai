<!-- source: DeepWiki mcp.deepwiki.com · repo fighting41love/funNLP · page 2 Large Language Models (LLMs) · fetched 2026-11-19 -->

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

