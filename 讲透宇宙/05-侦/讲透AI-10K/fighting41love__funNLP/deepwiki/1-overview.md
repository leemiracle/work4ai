<!-- source: DeepWiki mcp.deepwiki.com · repo fighting41love/funNLP · page 1 Overview · fetched 2026-11-19 -->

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

