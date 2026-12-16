<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · extra page InternLM Introduction · fetched 2026-11-19 -->

# InternLM Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L1/InternIntro/README.md](docs/L1/InternIntro/README.md)
- [docs/L1/InternIntro/tasks.md](docs/L1/InternIntro/tasks.md)

</details>



This document provides a technical overview of InternLM and the 书生 (Shusheng) product family, including their core models, capabilities, and integration within the InternLM Tutorial framework. For information about implementing advanced applications using these technologies, see [L2: Advanced Applications](#2.3).

## 1. 书生 (Shusheng) Product Ecosystem

The 书生 product ecosystem consists of several interconnected AI models and applications that form the foundation of the InternLM Tutorial repository.

### InternLM Product Architecture
```mermaid
graph TD
    InternLM["InternLM Ecosystem"]
    InternLM2_5["InternLM2.5-20B"]
    InternVL["InternVL"]
    Puyu["书生·浦语"]
    Wanxiang["书生·万象"]
    MindSearch["MindSearch"]
    
    InternLM --> InternLM2_5
    InternLM --> InternVL
    InternLM2_5 --> Puyu
    InternLM2_5 --> MindSearch
    InternVL --> Wanxiang
```

The ecosystem includes:

| Product | Base Model | Description | URL Endpoint |
|---------|------------|-------------|--------------|
| 书生·浦语 (Shusheng Puyu) | InternLM2.5-20B | Chat application | internlm-chat.intern-ai.org.cn |
| MindSearch | InternLM2.5-20B | AI search engine | internlm-chat.intern-ai.org.cn/suggestion |
| 书生·万象 (Shusheng Wanxiang) | InternVL | Multimodal dialogue | internvl.opengvlab.com |

All products are freely available to community users with no subscription fees or advertisements.

Sources: [docs/L1/InternIntro/README.md:8-20]()

## 2. 书生·浦语 (Shusheng Puyu)

书生·浦语 is a chat application powered by the InternLM2.5-20B model, supporting a wide range of conversation capabilities.

### 2.1 Dialogue Capabilities

The application supports interaction across multiple domains:
- Code programming
- Creative writing
- Brainstorming
- Role-playing
- Language translation
- Logical reasoning

Users can engage in multi-turn dialogues and employ prompt engineering techniques to guide the model's responses.

Sources: [docs/L1/InternIntro/README.md:20-26]()

### 2.2 API Integration

### 书生·浦语 API Architecture
```mermaid
graph LR
    UserApp["User Application"]
    TokenAuth["Bearer Token Auth"]
    APIEndpoint["/puyu/api/v1/chat/completions"]
    ModelInference["internlm2.5-latest"]
    JSONResponse["JSON Response"]
    
    UserApp-- "HTTP Request" -->TokenAuth
    TokenAuth-- "Valid Token" -->APIEndpoint
    APIEndpoint-- "Model Request" -->ModelInference
    ModelInference-- "Completion" -->JSONResponse
    JSONResponse-- "Return" -->UserApp
```

Key API features:
- OpenAI-compatible interface
- Tool Call (Beta) functionality
- Bearer token authentication
- Both streaming and non-streaming responses

Available model configurations:

| Model ID | Description | Context Window | Max Output |
|----------|-------------|----------------|------------|
| internlm2.5-latest | Points to internlm2.5-20b-0719 | 32K tokens | 4,096 tokens |

Example API call:

```bash
curl --location 'https://internlm-chat.intern-ai.org.cn/puyu/api/v1/chat/completions' \
--header 'Authorization: Bearer xxxxxxx' \
--header 'Content-Type: application/json' \
--data '{
        "model": "internlm2.5-latest",  
        "messages": [{
                "role": "user",
                "content": "你知道刘慈欣吗？"
        }],
        "temperature": 0.8,
        "top_p": 0.9
}'
```

Sources: [docs/L1/InternIntro/README.md:29-73]()

### 2.3 Resource Allocation and Limits

Default allocations for community users:

| Resource | Allocation |
|----------|------------|
| Input Tokens | 1 million per month |
| Output Tokens | 3 million per month |
| Requests per Minute (RPM) | 10 |
| Tokens per Minute (TPM) | 5,000 |

Usage monitoring is available through:
- API Usage module for token consumption tracking
- API Rate Limits module for viewing current limit settings

Sources: [docs/L1/InternIntro/README.md:98-111]()

## 3. MindSearch

MindSearch is an open-source AI search engine that processes complex questions through decomposition, web searching, and synthesis of comprehensive answers with citations.

### MindSearch Architecture
```mermaid
flowchart TD
    UserQuestion["User Question"]
    MainNode["Main Node (InternLM2.5-20B)"]
    SubQuestion1["Sub-Question 1"]
    SubQuestion2["Sub-Question 2"]
    SubNode1["Sub Node 1"]
    SubNode2["Sub Node 2"]
    WebSearch["Web Search"]
    WebPage1["Web Page 1"]
    WebPage2["Web Page 2"]
    WebPage3["Web Page 3"]
    SubAnswer1["Sub-Answer 1"]
    SubAnswer2["Sub-Answer 2"]
    FinalAnswer["Final Answer"]
    
    UserQuestion --> MainNode
    MainNode -- "Decomposition" --> SubQuestion1
    MainNode -- "Decomposition" --> SubQuestion2
    SubQuestion1 --> SubNode1
    SubQuestion2 --> SubNode2
    
    SubNode1 -- "Keywords" --> WebSearch
    SubNode2 -- "Keywords" --> WebSearch
    WebSearch -- "Results" --> WebPage1
    WebSearch -- "Results" --> WebPage2
    WebSearch -- "Results" --> WebPage3
    
    WebPage1 -- "Analysis" --> SubNode1
    WebPage2 -- "Analysis" --> SubNode1
    WebPage2 -- "Analysis" --> SubNode2
    WebPage3 -- "Analysis" --> SubNode2
    
    SubNode1 -- "Synthesis" --> SubAnswer1
    SubNode2 -- "Synthesis" --> SubAnswer2
    SubAnswer1 --> MainNode
    SubAnswer2 --> MainNode
    MainNode -- "Synthesis" --> FinalAnswer
    FinalAnswer --> UserQuestion
```

The MindSearch workflow consists of three main steps:

1. **Problem Decomposition**: 
   - The main node analyzes and breaks down complex questions into sub-questions
   - Example: "2024年诺贝尔物理学奖为何会颁发给Geoffrey E. Hinton？"

2. **Sub-problem Resolution**:
   - Generate search keywords
   - Search the internet for relevant information
   - Select and read pertinent web pages
   - Synthesize an answer with sources

3. **Final Synthesis**:
   - Combine all sub-answers
   - Create a cohesive, comprehensive response
   - Include citations for factual statements

Sources: [docs/L1/InternIntro/README.md:124-156]()

## 4. 书生·万象 (Shusheng Wanxiang)

书生·万象 is a multimodal dialogue product powered by the InternVL visual language model. It supports image-based conversations with capabilities including:
- OCR (Optical Character Recognition)
- Image content understanding and analysis
- Visual reasoning

The system allows users to upload images and ask questions about their content, enabling sophisticated visual AI interactions.

Sources: [docs/L1/InternIntro/README.md:18-19](), [docs/L1/InternIntro/tasks.md:9]()

## 5. Integration with InternLM Camp

### InternLM Products in Educational Framework
```mermaid
graph TD
    L1["L1: Basic Applications"]
    InternLMIntro["InternLM Introduction"]
    RAGImpl["LlamaIndex RAG"]
    XTunerFT["XTuner Fine-tuning"]
    PromptEng["Prompt Engineering"]
    ModelEval["Model Evaluation"]
    
    L1 --> InternLMIntro
    L1 --> RAGImpl
    L1 --> XTunerFT
    L1 --> PromptEng
    L1 --> ModelEval
    
    InternLMIntro -- "Models for" --> RAGImpl
    InternLMIntro -- "Models to tune" --> XTunerFT
    InternLMIntro -- "Models to prompt" --> PromptEng
    InternLMIntro -- "Models to evaluate" --> ModelEval
```

The InternLM products serve as foundational technologies within the L1 (Basic Applications) segment of the InternLM Camp Educational Framework. Practical tasks for learning these technologies include:

1. **MindSearch Exploration**:
   - Researching AI advancements
   - Investigating the 2024 Nobel Prize in Physics awarded to Geoffrey E. Hinton
   - Exploring storylines in Chinese video games

2. **书生·浦语 Interaction**:
   - Engaging in multi-turn conversations
   - Testing capabilities across various domains
   - Experimenting with prompt engineering techniques

3. **书生·万象 Visual Understanding**:
   - Utilizing OCR functionality
   - Testing image content understanding
   - Conducting multimodal dialogues

These practical experiences form the foundation for advanced applications covered in later sections of the InternLM Camp curriculum.

Sources: [docs/L1/InternIntro/tasks.md:1-9]()

---

