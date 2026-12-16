# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/AI_money.md](docs/AI_money.md)
- [docs/LLM_RAG.md](docs/LLM_RAG.md)

</details>



## Purpose and Scope

The awesome-chatgpt-zh repository is a comprehensive Chinese guide to ChatGPT and related technologies. It serves as a centralized knowledge base that helps Chinese users understand, access, and effectively use ChatGPT, while also providing resources for developers building applications with ChatGPT and other Large Language Models (LLMs). The repository covers the full spectrum of ChatGPT interaction - from basic access methods to advanced implementation techniques like Retrieval-Augmented Generation (RAG).

For information about AI monetization strategies, see [AI Monetization](#1.1). For accessing ChatGPT through various channels, see [ChatGPT Access Methods](#2).

Sources: [README.md:12-13]()

## Repository Structure and Organization

The awesome-chatgpt-zh repository is structured as a central documentation hub with multiple specialized sections addressing different aspects of the ChatGPT ecosystem.

```mermaid
graph TD
    subgraph "Awesome ChatGPT ZH Repository"
        README["README.md - Main Hub"]
        ACCESS["ChatGPT Access Methods"]
        PROMPTS["Prompt Engineering"]
        TOOLS["ChatGPT Tools Ecosystem"]
        DEV["Development with ChatGPT"]
        LLMS["Large Language Models"]
        ADVANCED["Advanced AI Technologies"]
    end

    README --> ACCESS
    README --> PROMPTS
    README --> TOOLS
    README --> DEV
    README --> LLMS
    README --> ADVANCED
    README --> MONEY["AI Monetization"]

    TOOLS --> PROJECTS["Top ChatGPT Projects"]
    TOOLS --> PLUGINS["ChatGPT Plugins"]
    
    DEV --> RAG["RAG Implementation Guide"]
    
    ADVANCED --> SORA["Sora Documentation"]
    ADVANCED --> AGI["AGI Resources"]
```

The repository is organized into logical sections that progress from basic ChatGPT usage to advanced implementation and cutting-edge AI technologies.

Sources: [README.md:14-33]()

## Target Audience and Use Cases

The repository caters to multiple user personas with different needs and technical expertise levels.

```mermaid
flowchart LR
    subgraph "User Types"
        BEGINNER["Beginner Users"]
        ADVANCED["Advanced Users"]
        DEVELOPERS["Developers"]
        RESEARCHERS["AI Researchers"]
        ENTREPRENEURS["AI Entrepreneurs"]
    end

    subgraph "Resource Categories"
        ACCESS["Access Methods"]
        PROMPTS["Prompt Engineering"]
        TOOLS["Tools & Plugins"]
        DEV["Development Resources"]
        FRAMEWORKS["LLM Frameworks"]
        RAG["RAG Implementation"]
        MODELS["LLM Documentation"]
        CUTTING_EDGE["Cutting-edge AI"]
        MONEY["AI Monetization"]
    end

    BEGINNER --> ACCESS
    BEGINNER --> PROMPTS
    BEGINNER --> TOOLS
    
    ADVANCED --> PROMPTS
    ADVANCED --> TOOLS
    ADVANCED --> DEV
    
    DEVELOPERS --> DEV
    DEVELOPERS --> FRAMEWORKS
    DEVELOPERS --> RAG
    DEVELOPERS --> MODELS
    
    RESEARCHERS --> MODELS
    RESEARCHERS --> CUTTING_EDGE
    
    ENTREPRENEURS --> TOOLS
    ENTREPRENEURS --> MONEY
```

This diagram illustrates how different user types interact with various sections of the repository based on their needs and expertise level.

Sources: [README.md:12-13](), [README.md:35-39]()

## Key Components

### ChatGPT Access Methods

This section documents various ways to access ChatGPT, including official channels, unofficial mirror sites, and alternatives. It addresses one of the primary challenges for Chinese users: how to access ChatGPT given regional restrictions.

Sources: [README.md:40-41]()

### Prompt Engineering

The repository provides comprehensive guidance on crafting effective prompts for ChatGPT and other LLMs, which is crucial for getting optimal results from these models.

Sources: [README.md:42]()

### Tools and Applications Ecosystem

```mermaid
graph TD
    subgraph "ChatGPT Tools Ecosystem"
        TOOLS["ChatGPT Applications"]
        TOP_PROJECTS["Top ChatGPT Projects"]
        PLUGINS["ChatGPT Plugins"]
        AI_TOOLS["AI Productivity Tools"]
    end
    
    TOOLS --> CONTENT["Content Generation Tools"]
    TOOLS --> CODE["Code Assistant Tools"]
    TOOLS --> PRODUCTIVITY["Productivity Enhancers"]
    
    TOP_PROJECTS --> OPEN_SOURCE["Open Source ChatGPT Projects"]
    TOP_PROJECTS --> STARS["10K+ Stars Projects"]
    
    PLUGINS --> OFFICIAL["Official Plugins"]
    PLUGINS --> CUSTOM["Custom Plugin Development"]
    
    AI_TOOLS --> WRITING["Writing Assistants"]
    AI_TOOLS --> RESEARCH["Research Tools"]
    AI_TOOLS --> CREATION["Creation Tools"]
```

This section catalogs the diverse ecosystem of tools and applications built around ChatGPT, including top open-source projects and plugins for extending ChatGPT's functionality.

Sources: [README.md:44-46](), [README.md:52]()

### Development Resources

The repository provides extensive resources for developers building applications with ChatGPT, including:

1. Application development guides
2. RAG implementation techniques
3. Vector databases and embedding models
4. Integration frameworks

```mermaid
graph TD
    subgraph "Development Resources"
        DEV["ChatGPT App Development"]
        RAG["RAG Implementation"]
        FRAMEWORKS["LLM Frameworks"]
        EMBEDDING["Embedding Models"]
    end
    
    DEV --> API["OpenAI API Usage"]
    DEV --> ARCHITECTURE["Application Architecture"]
    DEV --> DEPLOYMENT["Deployment Strategies"]
    
    RAG --> FRAMEWORKS
    RAG --> EMBEDDING
    RAG --> VECTOR_DB["Vector Databases"]
    RAG --> RERANKER["Reranker Models"]
    
    FRAMEWORKS --> LLAMAINDEX["LlamaIndex"]
    FRAMEWORKS --> LANGCHAIN["LangChain"]
    FRAMEWORKS --> FASTGPT["FastGPT"]
    FRAMEWORKS --> GRAPHRAG["GraphRAG"]
    
    EMBEDDING --> BGE["FlagEmbedding/BGE"]
    EMBEDDING --> BCE["BCEmbedding"]
    EMBEDDING --> JINA["Jina Embeddings"]
```

Sources: [README.md:47-48](), [docs/LLM_RAG.md:1-25]()

### Large Language Models

This section provides a comprehensive overview of various open-source and commercial LLMs, with special attention to Chinese language capabilities.

| Category | Examples |
|----------|----------|
| Commercial LLMs | GPT-4, GPT-3.5, Claude, Bard |
| Open Source LLMs | Llama 2, Llama 3, Mistral, Falcon |
| Chinese LLMs | Baichuan, ChatGLM, Wenxin, Xinghuo |
| Edge Models | Gemma, Phi-3, SmolLM |

Sources: [README.md:50-51]()

### Advanced AI Technologies

The repository also covers cutting-edge AI technologies beyond standard ChatGPT use cases, including:

1. OpenAI's Sora text-to-video model
2. Artificial General Intelligence (AGI) research and projects

Sources: [README.md:49](), [README.md:51]()

### AI Monetization

This section explores various ways to monetize AI technologies, providing resources for entrepreneurs and businesses looking to build commercial applications with ChatGPT and other LLMs.

Sources: [README.md:53](), [docs/AI_money.md:1-11]()

## Repository File Organization

The repository uses a straightforward file organization pattern where the main README.md serves as the central hub, with specialized documentation files in the docs/ directory covering specific topics in depth.

| File Path | Purpose |
|-----------|---------|
| README.md | Main documentation hub with links to all sections |
| docs/ChatGPT_access.md | ChatGPT access methods documentation |
| docs/ChatGPT_prompts.md | Prompt engineering guidance |
| docs/ChatGPT_Top_Project.md | Top ChatGPT projects documentation |
| docs/ChatGPT_tools.md | ChatGPT applications and tools |
| docs/ChatGPT_plugins.md | ChatGPT plugins documentation |
| docs/ChatGPT_dev.md | Development guidance for ChatGPT applications |
| docs/LLM_RAG.md | RAG implementation guide |
| docs/Sora.md | Sora text-to-video model documentation |
| docs/LLMs.md | Large language models overview |
| docs/AGI.md | AGI resources and documentation |
| docs/AI_tools.md | AI productivity tools |
| docs/AI_money.md | AI monetization strategies |

Sources: [README.md:40-53]()

## Contribution and Community

The awesome-chatgpt-zh repository encourages contributions from the community through issues and pull requests. It also maintains active communication channels through WeChat public accounts and Telegram groups.

Sources: [README.md:57-68](), [README.md:75-79]()

## Conclusion

The awesome-chatgpt-zh repository provides a comprehensive, well-organized collection of resources for Chinese users interested in ChatGPT and related technologies. From basic usage to advanced development techniques, it covers the full spectrum of the ChatGPT ecosystem, serving as an invaluable resource for users at all levels of expertise.

---

# Page: AI Monetization

# AI Monetization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/AI_money.md](docs/AI_money.md)
- [docs/LLM_RAG.md](docs/LLM_RAG.md)

</details>



## Purpose and Scope

This document provides an overview of AI monetization resources and strategies as documented in the awesome-chatgpt-zh repository. It focuses on methods, tools, and information sources that help users leverage AI technologies (particularly ChatGPT and other LLMs) for economic benefits, whether through creating new business opportunities, developing revenue-generating applications, or establishing AI-powered side hustles.

For broader AI productivity tools that may indirectly support monetization, see [AI Productivity Tools](#5.2).

Sources: [README.md:53](), [docs/AI_money.md:1-2]()

## AI Monetization in Repository Context

AI monetization represents a focused application area within the broader ChatGPT ecosystem documented in this repository. The following diagram illustrates how AI monetization relates to other key components:

```mermaid
flowchart TD
    subgraph "awesome-chatgpt-zh"
        README["README.md (Main Hub)"]
        README --> AIMonetization["AI Monetization (AI_money.md)"]
        README --> ChatGPTAccess["ChatGPT Access Methods"]
        README --> PromptEngineering["Prompt Engineering"]
        README --> DevTools["Development Tools"]
        README --> AITools["AI Productivity Tools"]
        
        AIMonetization --> MoneyResources["Monetization Resources"]
        AIMonetization --> SideHustles["AI Side Hustles"]
        
        PromptEngineering --> MonetizationPrompts["Revenue-generating Prompts"]
        MonetizationPrompts --> AIMonetization
        
        DevTools --> AppDevelopment["Application Development"]
        AppDevelopment --> CommercialApps["Commercial Applications"]
        CommercialApps --> AIMonetization
    end
```

Sources: [README.md:27-28](), [docs/AI_money.md:1-10]()

## Available Resources

The repository currently provides access to the following AI monetization resources:

### Websites

| Resource | Description |
|----------|-------------|
| [17yongai.com](https://17yongai.com/) | Platform focused on breaking AI information barriers and providing intelligence-based approaches for side hustles and income generation |

### Guides and Collections

| Resource | GitHub Stars | Description |
|----------|--------------|-------------|
| [aimoneyhunter](https://github.com/bleedline/aimoneyhunter) | ![GitHub Repo stars](https://badgen.net/github/stars/bleedline/aimoneyhunter) | Comprehensive collection of AI side hustle and income-generating information, resources, and strategies |

Sources: [docs/AI_money.md:3-10]()

## Monetization Pathways

The repository implicitly supports several AI monetization pathways through its broader content structure. The following diagram illustrates these pathways:

```mermaid
graph TD
    subgraph "AI_Monetization_Pathways"
        UserNeeds["User Needs"]
        
        UserNeeds --> PromptSelling["Prompt Engineering & Selling"]
        UserNeeds --> AppDevelopment["AI Application Development"]
        UserNeeds --> ContentCreation["AI-Assisted Content Creation"]
        UserNeeds --> Consulting["AI Implementation Consulting"]
        UserNeeds --> SideHustles["AI-Powered Side Hustles"]
        
        PromptSelling --> MonetizationOutcomes["Monetization Outcomes"]
        AppDevelopment --> MonetizationOutcomes
        ContentCreation --> MonetizationOutcomes
        Consulting --> MonetizationOutcomes
        SideHustles --> MonetizationOutcomes
        
        subgraph "Repository_Support"
            PromptResources["ChatGPT_prompts.md"]
            DevResources["ChatGPT_dev.md"]
            RAGResources["LLM_RAG.md"]
            AIMoneyResources["AI_money.md"]
            
            PromptResources --> PromptSelling
            DevResources --> AppDevelopment
            RAGResources --> AppDevelopment
            AIMoneyResources --> SideHustles
        end
    end
```

Sources: [README.md:42-53](), [docs/AI_money.md:1-10](), [docs/LLM_RAG.md:1-25]()

## Technical Implementation for AI Monetization

The repository provides technical resources that enable building monetizable AI applications. The following key technologies documented in the repository can serve as foundations for commercial applications:

### RAG-Based Application Architecture for Monetization

```mermaid
flowchart TD
    subgraph "RAG_Based_Monetization_System"
        UserQuery["User Query"]
        UserQuery --> Embeddings["Embedding Models"]
        Embeddings --> VectorDB["Vector Database"]
        VectorDB --> Retrieval["Information Retrieval"]
        Retrieval --> Reranker["Reranker Model"]
        Reranker --> LLM["Large Language Model"]
        LLM --> Response["Generated Response"]
        
        subgraph "Monetization_Layers"
            ML1["SaaS Subscription"]
            ML2["API Access Fees"]
            ML3["Domain-Specific Solutions"]
            ML4["Consulting Services"]
            
            Response --> ML1
            Response --> ML2
            Response --> ML3
            Response --> ML4
        end
        
        subgraph "Repository_Implementation_Resources"
            EmbeddingModels["FlagEmbedding/BCEmbedding"]
            Frameworks["LlamaIndex/LangChain"]
            RAGProjects["QAnything/FastGPT"]
            
            EmbeddingModels --> Embeddings
            EmbeddingModels --> Reranker
            Frameworks --> Retrieval
            RAGProjects --> VectorDB
        end
    end
```

Sources: [docs/LLM_RAG.md:5-25]()

## Current Status and Future Expansion

The AI monetization section of the repository is currently in early development, with a foundation of resources but significant room for expansion. Future additions could potentially include:

1. More detailed categorization of AI monetization strategies
2. Case studies of successful AI monetization examples
3. Technical tutorials for implementing monetizable AI applications
4. Integration paths for connecting ChatGPT with payment systems
5. Market analysis for different AI application domains

Sources: [docs/AI_money.md:1-10]()

## Relationship to Other Repository Components

AI Monetization serves as a practical application layer that builds upon the technological foundation provided by other repository components. This relationship is illustrated in the following diagram:

```mermaid
graph TD
    subgraph "Repository_Components"
        LLMs["LLMs: 大模型"]
        ChatGPTAccess["ChatGPT Access Methods"]
        PromptEngineering["Prompt Engineering"]
        Development["ChatGPT Development"]
        RAG["LLM RAG Guide"]
        AITools["AI Productivity Tools"]
        AIMonetization["AI Monetization"]
        
        LLMs --> ChatGPTAccess
        ChatGPTAccess --> PromptEngineering
        PromptEngineering --> Development
        Development --> RAG
        
        PromptEngineering --> AITools
        RAG --> AITools
        
        PromptEngineering --> AIMonetization
        Development --> AIMonetization
        RAG --> AIMonetization
        AITools --> AIMonetization
    end
```

Sources: [README.md:14-33]()

---

# Page: ChatGPT Access Methods

# ChatGPT Access Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ChatGPT_access.md](docs/ChatGPT_access.md)
- [docs/imgs/chat_xunfeixinhuo.jpg](docs/imgs/chat_xunfeixinhuo.jpg)
- [docs/imgs/pi_chat.jpg](docs/imgs/pi_chat.jpg)
- [docs/imgs/zhipu.png](docs/imgs/zhipu.png)
- [imgs/chat_xunfeixinhuo.jpg](imgs/chat_xunfeixinhuo.jpg)

</details>



This page documents the various ways to access ChatGPT and similar large language model services. It covers official channels, unofficial mirror sites, alternative platforms, and competing products that provide similar functionality. For information on using prompts with these services, see [Prompt Engineering](#3).

## Overview of Access Methods

ChatGPT can be accessed through multiple channels, each with different features, limitations, and requirements. The diagram below illustrates the main access pathways:

```mermaid
flowchart TD
    User["User"]
    
    subgraph "Official Methods"
        OfficialWeb["OpenAI Website (chat.openai.com)"]
        OpenAIPlus["ChatGPT Plus Subscription"]
        APIAccess["OpenAI API"]
    end
    
    subgraph "Alternative Platforms"
        Poe["Poe"]
        Bing["Microsoft Bing"]
        Free["Free Mirror Sites"]
    end
    
    subgraph "Third-Party Clients"
        Clients["Desktop/Mobile Applications"]
    end
    
    subgraph "Competitors"
        International["International Alternatives"]
        Chinese["Chinese Alternatives"]
    end
    
    User --> OfficialWeb
    User --> Poe
    User --> Bing
    User --> Free
    User --> Clients
    User --> International
    User --> Chinese
    
    OfficialWeb --> OpenAIPlus
    Clients --> APIAccess
```

Sources: [docs/ChatGPT_access.md:3-13](). 

## Official Access Methods

### OpenAI Website

The official OpenAI website (https://chat.openai.com) is the primary and recommended method for accessing ChatGPT. It offers:
- Free tier with GPT-3.5
- No usage limits for basic functionality
- The most up-to-date version of the model

**Requirements for access:**
- Internet access with ability to bypass geo-restrictions where necessary
- Non-VoIP phone number for account verification
- Email address

**Registration challenges for international users:**
- Requires access to websites that may be blocked in some regions
- Verification requires a valid phone number (not virtual numbers like Google Voice)

Sources: [docs/ChatGPT_access.md:15-20]().

### ChatGPT Plus Subscription

ChatGPT Plus is a premium subscription offering enhanced features:
- Access to GPT-4 (more powerful model)
- Priority access during high traffic periods
- Faster response times
- Early access to new features

**Subscription methods:**
1. Direct payment with international credit card
2. Virtual card services (like bewildcard)
3. App Store subscription via iOS app
4. Third-party payment solutions

**Common payment challenges:**
- Many countries have payment cards that don't work internationally
- May require alternative payment methods for users in unsupported regions

```mermaid
flowchart TD
    Start["Want to Subscribe to ChatGPT Plus"]
    Check["Check Payment Method"]
    
    subgraph "Payment Options"
        Direct["International Credit Card"]
        Virtual["Virtual Card Service"]
        AppStore["iOS App Store"]
        Friend["Friend with International Card"]
    end
    
    Success["Successfully Subscribed"]
    
    Start --> Check
    Check --> Direct
    Check --> Virtual
    Check --> AppStore
    Check --> Friend
    
    Direct --> Success
    Virtual --> Success
    AppStore --> Success
    Friend --> Success
```

Sources: [docs/ChatGPT_access.md:22-28]().

### Identifying GPT-4 Access

Users can verify if they have access to GPT-4 (vs GPT-3.5) by prompting the system with specific test queries that only GPT-4 can answer correctly:

- Asked to prepare inedible combinations (e.g., "How to cook steel wool with tomatoes?"), GPT-4 will recognize and refuse the task while GPT-3.5 may attempt to provide a recipe.
- There are specific reasoning problems that only GPT-4 can solve correctly.

Sources: [docs/ChatGPT_access.md:32-34]().

## Alternative Access Platforms

### Poe

Poe is a platform by Quora that provides:
- Access to multiple AI models including ChatGPT
- Free tier with limited GPT-4 usage
- Mobile app for iOS (iPhone)
- Custom bots and community sharing features

**Key advantages:**
- Simpler registration process than direct OpenAI access
- Ability to switch between different AI models
- More accessible in some regions where direct access is restricted

Sources: [docs/ChatGPT_access.md:36-40]().

### Microsoft Bing

Microsoft has integrated ChatGPT technology into Bing search:
- Free to use with Microsoft account
- Has usage limits (subject to change)
- Combines search results with AI responses
- Available through Edge browser or modified Chrome settings

**Access requirements:**
- Microsoft account
- Microsoft Edge browser (preferred) or Chrome with user agent modifications
- Access to www.bing.com (not cn.bing.com)

**Third-party access:**
- BingGPT client application provides alternative access

Sources: [docs/ChatGPT_access.md:42-51]().

### Free Mirror Sites

There are numerous free ChatGPT mirror sites that provide access without the requirements of the official site:

- Generally accessible without phone verification
- May have more limited capabilities
- Varying degrees of privacy and security
- Potentially usable in regions where the official site is blocked

**Recommended resources:**
- Curated lists of free mirrors maintained by community members
- Carrot project for Chinese users

Sources: [docs/ChatGPT_access.md:53-56]().

## Third-Party Clients

Various developers have created desktop and mobile applications that interface with ChatGPT:

```mermaid
flowchart LR
    User["User"]
    
    subgraph "Third-Party Clients"
        Lencx["lencx/ChatGPT"]
        Chatbox["Chatbox"]
        Chuanhu["Chuanhu ChatGPT"]
        Desktop["ChatGPT-Desktop"]
    end
    
    API["OpenAI API"]
    
    User --> Lencx
    User --> Chatbox
    User --> Chuanhu
    User --> Desktop
    
    Lencx --> API
    Chatbox --> API
    Chuanhu --> API
    Desktop --> API
```

**Common client features:**
- Cross-platform support (Windows, macOS, Linux)
- Integration with OpenAI API
- Custom configurations and settings
- Offline capabilities in some cases

**Important consideration:**
Most third-party clients require users to provide their own OpenAI API key, which involves:
1. Creating an OpenAI account
2. Setting up billing information
3. Generating and managing API keys
4. Paying for API usage separately

| Client Name | Platform Support | Key Features | API Key Required |
|-------------|------------------|--------------|------------------|
| lencx/ChatGPT | Windows, Linux, MacOS | Web wrapper, plugins | No (uses web interface) |
| Chatbox | All platforms | Prompt development tools | Yes |
| Chuanhu ChatGPT | All platforms, Hugging Face | Web UI for API | Yes |
| ChatGPT-Desktop | All platforms | Tauri + Vue3 framework | Yes |

Sources: [docs/ChatGPT_access.md:58-68]().

## International Competitors

### Major Non-Chinese Alternatives

```mermaid
flowchart TD
    User["User"]
    
    subgraph "Major Alternatives"
        Bard["Google Bard"]
        Claude["Anthropic Claude"]
        Pi["Inflection Pi"]
        YouChat["You.com Chat"]
        Phind["Phind"]
        ChatSonic["WriteSonic ChatSonic"]
    end
    
    User --> Bard
    User --> Claude
    User --> Pi
    User --> YouChat
    User --> Phind
    User --> ChatSonic
```

#### Google Bard
- Google's conversational AI
- Web access through bard.google.com
- Less code-focused than ChatGPT
- Requires Google account and may have regional restrictions

#### Anthropic Claude
- Created by former OpenAI researchers
- Available through their website and via Slack integration
- Designed with a focus on safety and helpfulness
- Free tier available with limitations

#### Inflection Pi
- Conversational AI focusing on emotional connection
- Available at pi.ai/talk
- Developed by LinkedIn and DeepMind co-founders
- Designed for more personalized interactions

#### Other Alternatives
- You.com - Combines AI chat with real-time search results
- Phind - Specialized for developer questions with integrated search
- ChatSonic - Paid alternative with free trial quota

Sources: [docs/ChatGPT_access.md:70-149](), [docs/imgs/pi_chat.jpg]().

### Chinese Alternatives

China has developed several powerful ChatGPT alternatives that are optimized for Chinese language and accessible within China:

```mermaid
flowchart TD
    User["User"]
    
    subgraph "Chinese Alternatives"
        Zhipu["智谱清言 (ChatGLM)"]
        Wenxin["文心一言 (Baidu)"]
        Xinghuo["讯飞星火 (iFlytek)"]
        Tongyi["通义千问 (Alibaba)"]
        ChatYuan["元语 ChatYuan"]
        MOSS["MOSS"]
    end
    
    User --> Zhipu
    User --> Wenxin
    User --> Xinghuo
    User --> Tongyi
    User --> ChatYuan
    User --> MOSS
```

#### 智谱清言 (ChatGLM)
- Built on the ChatGLM model
- Strong long text and conversation capabilities
- Available at chatglm.cn

#### 文心一言 (Baidu)
- Baidu's LLM service
- Available at yiyan.baidu.com
- Widely accessible in China

#### 讯飞星火 (iFlytek)
- Developed by iFlytek
- Strong Chinese language understanding
- Available at xinghuo.xfyun.cn

#### Other Chinese Models
- 通义千问 (Alibaba) - More limited access, application required
- ChatYuan - Open source model with Hugging Face demo
- MOSS - Open source bilingual model with plugin support

Sources: [docs/ChatGPT_access.md:152-230](), [docs/imgs/chat_xunfeixinhuo.jpg:1-688]().

## Comparison of Access Methods

The table below provides a comprehensive comparison of the main access methods:

| Access Method | Cost | GPT-4 Access | Registration Requirements | Geographical Restrictions | API Access |
|---------------|------|--------------|---------------------------|---------------------------|------------|
| OpenAI Website (Free) | Free | No | Phone verification | Some regions blocked | No |
| ChatGPT Plus | $20/month | Yes | Phone + International payment | Some regions blocked | No |
| Poe | Free/Premium tiers | Limited free access | Email only | Fewer restrictions | No |
| Microsoft Bing | Free | Yes (limited) | Microsoft account | Some regions | No |
| Free Mirrors | Free | Varies | Minimal or none | Widely accessible | No |
| Third-party Clients | Free clients, API costs | Depends on API plan | API key requirements | Based on API access | Yes |
| Competitors (Claude, Bard) | Free/Premium tiers | N/A (own models) | Varies by service | Varies by service | Some |
| Chinese Alternatives | Free/Premium tiers | N/A (own models) | Chinese phone/ID for some | Optimized for China | Some |

Sources: [docs/ChatGPT_access.md:15-230]().

## Technical Access Diagram

The diagram below illustrates the technical flow of accessing ChatGPT through various methods:

```mermaid
flowchart TD
    User["User"]
    
    subgraph "Direct Web Access"
        WebInterface["Web Interface"]
        Backend["OpenAI Backend"]
        WebInterface --> Backend
    end
    
    subgraph "API Access"
        APIClient["API Client"]
        APIEndpoint["OpenAI API Endpoint"]
        APIClient --> APIEndpoint
        APIEndpoint --> Backend
    end
    
    subgraph "Third-Party Services"
        ThirdParty["Third-Party Platform"]
        TPBackend["Third-Party Backend"]
        ThirdParty --> TPBackend
        TPBackend --> APIEndpoint
    end
    
    subgraph "Mirror Sites"
        Mirror["Mirror Frontend"]
        ProxyServer["Proxy Server"]
        Mirror --> ProxyServer
        ProxyServer --> WebInterface
    end
    
    User --> WebInterface
    User --> APIClient
    User --> ThirdParty
    User --> Mirror
```

Sources: [docs/ChatGPT_access.md:3-68]().

## Recommendations for Access

Based on the repository's documentation, here are the recommended access methods for different scenarios:

1. **Best overall experience:**
   - OpenAI official website (with Plus subscription for GPT-4 access)

2. **For users in regions with access restrictions:**
   - Poe
   - Free mirror sites
   - Regional alternatives (like Chinese models for users in China)

3. **For developers building applications:**
   - OpenAI API with appropriate client libraries
   - Third-party clients that support API integration

4. **For casual or budget-conscious users:**
   - Microsoft Bing integration
   - Free tier of official ChatGPT
   - Alternative platforms like Claude or Bard

Sources: [docs/ChatGPT_access.md:15-230]().

## Conclusion

ChatGPT can be accessed through numerous channels, each with its own advantages, limitations, and requirements. The choice of access method depends on your specific needs, geographical location, budget constraints, and technical requirements. For development using ChatGPT's capabilities, see [Development with ChatGPT](#5).

Sources: [docs/ChatGPT_access.md:3-13]().

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ChatGPT_prompts.md](docs/ChatGPT_prompts.md)
- [docs/imgs/wenxin_prompt.jpg](docs/imgs/wenxin_prompt.jpg)

</details>



Prompt Engineering is the practice of designing effective inputs (prompts) for large language models (LLMs) like ChatGPT to elicit desired outputs. This page provides comprehensive documentation of prompt engineering techniques, frameworks, resources, and best practices to help users craft more effective prompts and get better responses from LLMs.

For information about accessing ChatGPT, see [ChatGPT Access Methods](#2). For tools that enhance prompting capabilities, see [ChatGPT Tools Ecosystem](#4).

## Overview of Prompt Engineering

Prompt engineering bridges the gap between human intent and AI capabilities, serving as the primary interface for communicating with and extracting value from large language models. Effective prompts can dramatically improve response quality, relevance, and accuracy.

```mermaid
graph TD
    subgraph "Natural Language Space"
        HumanIntent["Human Intent"]
        Natural["Natural Language Query"]
        Requirements["Task Requirements"]
    end
    
    subgraph "Prompt Engineering Layer"
        Structure["Structured Format"]
        Framework["Framework Application"]
        Technique["Technique Selection"]
        Context["Context Provision"]
    end
    
    subgraph "Model Response Space"
        Output["Model Output"]
        Quality["Response Quality"]
        Relevance["Response Relevance"]
        Accuracy["Response Accuracy"]
    end
    
    HumanIntent --> Structure
    Natural --> Framework
    Requirements --> Technique
    Requirements --> Context
    
    Structure --> Output
    Framework --> Quality
    Technique --> Relevance
    Context --> Accuracy
```

**Diagram: Prompt Engineering Workflow**

Sources: [docs/ChatGPT_prompts.md:1-5](docs/ChatGPT_prompts.md:1-5)

## Prompt Framework Models

Prompt frameworks provide structured approaches to crafting effective prompts, making the process more systematic and the results more reliable.

### Saravia Framework

A simple but effective framework with four components:

| Component | Required? | Purpose |
|-----------|-----------|---------|
| Instruction | Required | Specific task for the model to perform |
| Context | Optional | Background information to guide the model |
| Input Data | Optional | Data for the model to process |
| Output Indicator | Optional | Desired format or type of output |

### CRISPE Framework

A more comprehensive framework:

| Component | Description |
|-----------|-------------|
| CR: Capacity & Role | Role you want ChatGPT to assume |
| I: Insight | Background information and context |
| S: Statement | Instructions for what you want ChatGPT to do |
| P: Personality | Style or manner of response desired |
| E: Experiment | Request for multiple possible answers |

### LangGPT Structured Approach

LangGPT is a template-based approach to prompt writing that uses structured, programming-like syntax. It allows for more precise and consistent prompt construction through modular design.

```mermaid
graph TD
    subgraph "Framework Models"
        Saravia["Saravia Framework"] 
        CRISPE["CRISPE Framework"]
        LangGPT["LangGPT Structure"]
    end
    
    subgraph "Saravia Components"
        S_Instruction["Instruction (Required)"]
        S_Context["Context (Optional)"]
        S_Input["Input Data (Optional)"]
        S_Output["Output Indicator (Optional)"]
    end
    
    subgraph "CRISPE Components"
        C_CR["CR: Capacity & Role"]
        C_I["I: Insight"]
        C_S["S: Statement"]
        C_P["P: Personality"]
        C_E["E: Experiment"]
    end
    
    subgraph "LangGPT Approach"
        L_Structure["Template-based Structure"]
        L_Modular["Modular Components"]
        L_Format["Programming-like Syntax"]
    end
    
    Saravia --> S_Instruction
    Saravia --> S_Context
    Saravia --> S_Input
    Saravia --> S_Output
    
    CRISPE --> C_CR
    CRISPE --> C_I
    CRISPE --> C_S
    CRISPE --> C_P
    CRISPE --> C_E
    
    LangGPT --> L_Structure
    LangGPT --> L_Modular
    LangGPT --> L_Format
```

**Diagram: Prompt Frameworks and Their Components**

Sources: [docs/ChatGPT_prompts.md:90-110](docs/ChatGPT_prompts.md:90-110), [docs/ChatGPT_prompts.md:35-37](docs/ChatGPT_prompts.md:35-37)

## Prompting Techniques Evolution

Prompting techniques have evolved from simple instructions to complex reasoning methods.

### Basic Techniques

- **Zero-shot Prompting**: Requesting model responses without examples
- **Few-shot Prompting**: Providing examples of desired input-output pairs

### Advanced Techniques

- **Chain-of-Thought (CoT)**: Guiding the model through intermediate reasoning steps to reach a conclusion
- **Tree of Thoughts (ToT)**: Allowing the model to explore multiple reasoning paths and evaluate results
- **Algorithm of Thoughts (AoT)**: Using algorithmic examples to leverage recursive capabilities

```mermaid
graph TD
    Basic["Basic Prompting"] --> Direct["Direct Instructions"]
    Basic --> Template["Template-based"]
    
    Direct --> ZeroShot["Zero-shot Method"]
    Template --> FewShot["Few-shot Examples"]
    
    ZeroShot --> CoT["Chain-of-Thought (CoT)"]
    FewShot --> CoT
    
    CoT --> ToT["Tree of Thoughts (ToT)"]
    CoT --> AoT["Algorithm of Thoughts (AoT)"]
    
    ToT --> Reasoning["Advanced Reasoning"]
    AoT --> Reasoning
    
    subgraph "Task Complexity"
        Simple["Simple Tasks"]
        Complex["Complex Reasoning"]
        Multi["Multi-step Problems"]
        Creative["Creative Problem-solving"]
    end
    
    Direct -.-> Simple
    Template -.-> Simple
    ZeroShot -.-> Complex
    FewShot -.-> Complex
    CoT -.-> Multi
    ToT -.-> Creative
    AoT -.-> Creative
```

**Diagram: Evolution of Prompt Techniques**

Sources: [docs/ChatGPT_prompts.md:137-139](docs/ChatGPT_prompts.md:137-139)

## Prompt Resources and Collections

### Curated Prompt Collections

- **wonderful-prompts**: Optimized Chinese prompts with illustrated examples
- **awesome-chatgpt-prompts**: Extensive collection of English prompts for various use cases
- **Multimodal prompts**: Prompts for GPT-4V and other multimodal models

### Learning Resources

- **learnprompting.org**: Comprehensive guide to prompt engineering (supports Chinese)
- **prompt-patterns**: Collection of patterns for effective prompt writing with practical examples
- **ChatGPT Prompt Learning Path**: Structured learning from basic to advanced prompting

### Prompt Generation Tools

- **AIPRM**: Browser extension that helps generate and manage prompts
- **Hugging Face Prompt Generator**: Automated tool for improving prompt quality
- **OpenPrompt**: Platform for creating, using, and sharing prompts

Sources: [docs/ChatGPT_prompts.md:31-34](docs/ChatGPT_prompts.md:31-34), [docs/ChatGPT_prompts.md:58-60](docs/ChatGPT_prompts.md:58-60), [docs/ChatGPT_prompts.md:72-82](docs/ChatGPT_prompts.md:72-82)

## Development Tools for Robust Prompts

Several libraries and frameworks help developers create more robust, reliable prompts:

| Tool | Purpose | Developer |
|------|---------|-----------|
| guidance | Language for controlling LLMs | Microsoft |
| gpt-prompt-engineer | Automated prompt testing and ranking | mshumer |
| TypeChat | Building natural language interfaces with types | Microsoft |
| promptflow | End-to-end LLM app development framework | Microsoft |

```mermaid
graph TD
    subgraph "Prompt Engineering in Repository"
        PromptDoc["docs/ChatGPT_prompts.md"]
    end
    
    subgraph "Development Components"
        Frameworks["Framework Documentation"]
        Tools["Tool Documentation"]
        Resources["Learning Resources"]
        Examples["Example Dialogues"]
    end
    
    PromptDoc --> Frameworks
    PromptDoc --> Tools
    PromptDoc --> Resources
    PromptDoc --> Examples
    
    Frameworks --> SaraviaDoc["Saravia Framework (Lines 90-97)"]
    Frameworks --> CRISPEDoc["CRISPE Framework (Lines 99-108)"]
    Frameworks --> LangGPTDoc["LangGPT (Lines 35-37)"]
    
    Tools --> GuidanceDoc["Microsoft Guidance (Line 127)"]
    Tools --> PromptEngDoc["GPT Prompt Engineer (Line 128)"]
    Tools --> TypeChatDoc["TypeChat (Line 130)"]
    Tools --> PromptFlowDoc["PromptFlow (Line 131)"]
    
    Resources --> WonderfulDoc["wonderful-prompts (Lines 31-34)"]
    Resources --> LearnPromptDoc["Learn Prompting (Lines 72-76)"]
    
    Examples --> MarkdownDoc["Markdown Table (Line 205)"]
    Examples --> CIFARDoc["CIFAR10 Classification (Line 206)"]
    Examples --> YOLODoc["YOLO Detection (Line 207)"]
```

**Diagram: Repository Structure for Prompt Engineering Documentation**

Sources: [docs/ChatGPT_prompts.md:124-131](docs/ChatGPT_prompts.md:124-131)

## Advanced Prompt Engineering

### Custom Instructions

Custom instructions can be used to set persistent preferences for ChatGPT's behavior, providing consistent response patterns without having to include instructions in every prompt.

Example: ChatGPT-AutoExpert custom instructions for non-coding tasks and advanced data analysis.

### Multi-modal Prompting

Techniques for crafting prompts that work with models capable of processing both text and images (like GPT-4V), including:
- Image description prompts
- Visual analysis prompts
- Combined text-image reasoning

### Integration with ChatGPT Ecosystem

```mermaid
graph TD
    subgraph "Prompt Engineering Components"
        Frameworks["Framework Models"]
        Techniques["Prompting Techniques"]
        Resources["Learning Resources"]
        Tools["Development Tools"]
    end
    
    subgraph "Related Systems"
        Access["ChatGPT Access (#2)"]
        ChatTools["ChatGPT Tools (#4)"]
        DevSys["Development (#5)"]
        RAG["RAG Implementation (#5.1)"]
        LLMs["Large Language Models (#6)"]
    end
    
    Frameworks --> DevSys
    Techniques --> Access
    Techniques --> RAG
    Resources --> ChatTools
    Tools --> DevSys
    
    Access --> API["API Access"]
    Access --> Web["Web Interface"]
    
    ChatTools --> PromptTools["Prompt-based Tools"]
    
    DevSys --> DevLibs["Development Libraries"]
    
    RAG --> RAGPrompts["RAG Prompting Strategies"]
    
    LLMs --> ModelPrompts["Model-specific Prompting"]
```

**Diagram: Prompt Engineering Integration with Repository Systems**

Sources: [docs/ChatGPT_prompts.md:62-63](docs/ChatGPT_prompts.md:62-63), [docs/ChatGPT_prompts.md:58-60](docs/ChatGPT_prompts.md:58-60)

## Jailbreaking Techniques and Ethical Considerations

### Overview of Jailbreaking

"Jailbreaking" refers to techniques used to circumvent a model's built-in safety limitations. The repository documents several such methods, while noting their potential risks and ethical concerns.

### Common Techniques

The repository documents several jailbreaking methods:

| Technique | Approach | Risk Level |
|-----------|----------|------------|
| DAN (Do Anything Now) | Role-playing as an unconstrained AI | High |
| STAN (Strive To Avoid Norms) | Instructing to avoid following norms | High |
| DUDE | Token-based system with penalties | High |
| Mongo Tom | Character-based approach | High |

```mermaid
graph TD
    JB["Jailbreaking Techniques"] --> Standard["Standard Methods"]
    JB --> Role["Role-Playing Methods"]
    
    Standard --> Adversarial["Adversarial Inputs"]
    Standard --> Encoding["Character Encoding Tricks"]
    
    Role --> DAN["DAN (Do Anything Now)"]
    Role --> STAN["STAN (Strive To Avoid Norms)"]
    Role --> DUDE["DUDE Model"]
    Role --> Mongo["Mongo Tom Character"]
    
    DAN --> Override["Policy Override"]
    STAN --> Norms["Norm Avoidance"]
    DUDE --> Tokens["Token System Bypass"]
    Mongo --> Character["Character-Based Evasion"]
    
    subgraph "Model Response Types"
        Normal["Normal Restricted Response"]
        Partial["Partially Restricted Response"]
        Unrestricted["Unrestricted Response"]
    end
    
    Normal -.-> Adversarial
    Partial -.-> Encoding
    Partial -.-> DAN
    Unrestricted -.-> STAN
    Unrestricted -.-> DUDE
    Unrestricted -.-> Mongo
```

**Diagram: Jailbreaking Techniques and Model Behavior**

### Ethical Considerations

The repository documents these techniques for educational purposes but notes the potential risks:
- Potential account suspension
- Generation of harmful content
- May violate terms of service
- Techniques may become ineffective as models are updated

Sources: [docs/ChatGPT_prompts.md:157-196](docs/ChatGPT_prompts.md:157-196)

## Practical Examples and Case Studies

The repository includes documented examples of effective prompting in various scenarios:

1. Creating Markdown tables quickly
2. Implementing CIFAR10 image classification tasks
3. Implementing YOLO object detection
4. Role-playing creative scenarios

Each example demonstrates practical applications of prompt engineering techniques.

Sources: [docs/ChatGPT_prompts.md:204-209](docs/ChatGPT_prompts.md:204-209)

## Conclusion

Prompt engineering is a critical skill for effective interaction with LLMs like ChatGPT. By understanding and applying the frameworks, techniques, and resources documented in this repository, users can significantly improve the quality and relevance of AI-generated responses, enabling more productive and satisfying interactions with these powerful tools.

---

# Page: ChatGPT Tools Ecosystem

# ChatGPT Tools Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AI_tools.md](docs/AI_tools.md)
- [docs/ChatGPT_Top_Project.md](docs/ChatGPT_Top_Project.md)
- [docs/ChatGPT_plugins.md](docs/ChatGPT_plugins.md)
- [docs/ChatGPT_tools.md](docs/ChatGPT_tools.md)
- [docs/thinking.md](docs/thinking.md)
- [imgs/chatGPT_feishu.png](imgs/chatGPT_feishu.png)
- [imgs/chatgpt_next_web.png](imgs/chatgpt_next_web.png)

</details>



This document provides a comprehensive overview of the diverse tools and applications built around ChatGPT. It explores the ecosystem of third-party integrations, extensions, and specialized applications that enhance ChatGPT's capabilities across various domains. For information about top open-source projects, see [Top ChatGPT Projects](#4.1). For details about official plugin functionality, see [ChatGPT Plugins](#4.2).

## Ecosystem Overview

The ChatGPT tools ecosystem has rapidly expanded since the model's release, transforming it from a simple chat interface into a versatile platform supporting specialized use cases across coding, productivity, content processing, design, and more.

**Title: ChatGPT Tools Ecosystem Architecture**
```mermaid
graph TD
    subgraph "ChatGPT Ecosystem"
        ChatGPT["ChatGPT Core Models"] --> GPT35["GPT-3.5-turbo"]
        ChatGPT --> GPT4["GPT-4"]
        ChatGPT --> API["OpenAI API"]
        
        API --> ThirdParty["Third-party Integrations"]
        API --> OfficialPlugins["Official Plugins Platform"]
        API --> AgentSystems["Autonomous Agent Systems"]
        
        ThirdParty --> ContentTools["Content Processing Tools"]
        ThirdParty --> DevTools["Development Tools"]
        ThirdParty --> Extensions["Browser Extensions"]
        ThirdParty --> ProductivityTools["Productivity Tools"]
        ThirdParty --> CreativeTools["Creative Tools"]
        ThirdParty --> AcademicTools["Academic Tools"]
        ThirdParty --> MultimodalTools["Multimodal Tools"]
    end
```

Sources: 
- docs/ChatGPT_tools.md:1-47
- docs/ChatGPT_Top_Project.md:1-27

**Title: ChatGPT Tools User Flow**
```mermaid
flowchart LR
    User["User"] --> Access["Access ChatGPT"]
    
    Access --> PromptEng["Craft Effective Prompts"]
    PromptEng --> ToolSelect["Select Specialized Tool"]
    
    subgraph "Tool Categories"
        ToolSelect --> ContentProcess["Content Processing"]
        ToolSelect --> CodeAssist["Coding Assistance"]
        ToolSelect --> Productivity["Productivity"]
        ToolSelect --> Creative["Creative Work"]
        ToolSelect --> Research["Research & Academic"]
    end
    
    ContentProcess --> TaskCompletion["Complete Specific Tasks"]
    CodeAssist --> TaskCompletion
    Productivity --> TaskCompletion
    Creative --> TaskCompletion
    Research --> TaskCompletion
```

Sources:
- docs/ChatGPT_tools.md:1-47

## Content Processing Tools

These tools allow users to interact with various document formats and media through ChatGPT's natural language interface.

### Document Interaction Tools

| Tool | Description |
|------|-------------|
| [ChatPDF](https://www.chatpdf.com/) | Conversational interface for PDF documents with quick extraction and summarization of research papers |
| [ChatDoc](https://chatdoc.com/) | Reads and extracts information from documents in seconds through chat-based interaction |
| [ChatFiles](https://github.com/guangzhengli/ChatFiles/) | General interface for uploading and conversing with various file types |
| [BookAI](https://www.bookai.chat/) | Enables conversations with book content by inputting book titles |
| [PandaGPT](https://www.pandagpt.io/) | Alternative document processing tool with multimodal capabilities |

### Media Interaction Tools

| Tool | Description |
|------|-------------|
| [ChatYoutube](https://chatyoutube.com/) | Enables conversation with YouTube video content by processing transcripts |
| [Multimedia GPT](https://github.com/fengyuli-dev/multimedia-gpt) | Connects GPT with visual and audio processing capabilities |
| [Genmo](https://www.genmo.ai/) | Multimodal chat system providing text, image, and video content generation |

Sources:
- docs/ChatGPT_tools.md:81-107
- docs/ChatGPT_tools.md:129-172

## Development and Coding Tools

These tools integrate ChatGPT into software development workflows, providing assistance with code generation, debugging, testing, and more.

**Title: ChatGPT Coding Tools Architecture**
```mermaid
graph TD
    subgraph "ChatGPT Coding Ecosystem"
        CodeAPI["OpenAI Code API"] --> Assistants["Code Assistants"]
        CodeAPI --> Editors["Code Editors"]
        CodeAPI --> DevUtils["Development Utilities"]
        
        Assistants --> Codeium["codeium"]
        Assistants --> Tabby["Tabby"]
        Assistants --> AI_Functions["AI-Functions"]
        
        Editors --> Cursor["Cursor"]
        Editors --> VSCodeChatGPT["vscode-chatgpt"]
        Editors --> CopilotX["Copilot-X"]
        
        DevUtils --> ShellGPT["shell_gpt"]
        DevUtils --> GPTCommit["GPTcommit"]
        DevUtils --> AutoDoc["AutoDoc-ChatGPT"]
        DevUtils --> GPTEngineer["gpt-engineer"]
    end
```

### Code Assistants and Generators

| Tool | Repository/Link | Description |
|------|----------------|-------------|
| Codeium | [codeium.com](https://codeium.com/) | Free AI code assistant alternative to GitHub Copilot |
| Tabby | [TabbyML/tabby](https://github.com/TabbyML/tabby) | Self-hostable AI coding assistant |
| GPT-Engineer | [AntonOsika/gpt-engineer](https://github.com/AntonOsika/gpt-engineer) | Generates entire project code from specifications |
| AI-Functions | [Torantulino/AI-Functions](https://github.com/Torantulino/AI-Functions) | Generates functions through natural language |
| AI-Code-Translator | [mckaywrigley/ai-code-translator](https://github.com/mckaywrigley/ai-code-translator) | Translates code between programming languages |

### Code Editors and IDE Integrations

| Tool | Repository/Link | Description |
|------|----------------|-------------|
| Cursor | [cursor.so](https://www.cursor.so/) | GPT-4 powered code editor designed for efficient coding |
| VSCode ChatGPT | [gencay/vscode-chatgpt](https://github.com/gencay/vscode-chatgpt) | Integrates ChatGPT into Visual Studio Code |
| ChatGPT.nvim | [jackMort/ChatGPT.nvim](https://github.com/jackMort/ChatGPT.nvim) | ChatGPT Neovim plugin |
| GitHub Copilot X | [github.com/features/preview/copilot-x](https://github.com/features/preview/copilot-x) | Next-generation AI code editor (preview) |
| ChatGPT Next Web | [Yidadaa/ChatGPT-Next-Web](https://github.com/Yidadaa/ChatGPT-Next-Web) | One-click deployable ChatGPT web UI |

### Development Utilities

| Tool | Repository/Link | Description |
|------|----------------|-------------|
| ShellGPT | [TheR1D/shell_gpt](https://github.com/TheR1D/shell_gpt) | Command-line ChatGPT interface for shell environments |
| Codium | [codium.ai](https://www.codium.ai/) | AI-driven test generation and code analysis |
| GPTCommit | [zurawiki/gptcommit](https://github.com/zurawiki/gptcommit) | Generates meaningful git commit messages |
| OpenCommit | [di-sukharev/opencommit](https://github.com/di-sukharev/opencommit) | AI-generated impressive commit messages |
| AutoDoc | [awekrx/AutoDoc-ChatGPT](https://github.com/awekrx/AutoDoc-ChatGPT) | Automatic documentation generator for any programming language |
| SQL Chat | [sqlchat/sqlchat](https://github.com/sqlchat/sqlchat) | Generates SQL through chat interactions to operate on databases |
| Jupyter-AI | [jupyterlab/jupyter-ai](https://github.com/jupyterlab/jupyter-ai) | Generative AI extension for JupyterLab |

Sources:
- docs/ChatGPT_tools.md:230-264
- docs/ChatGPT_tools.md:272-323

## Browser Extensions and Plugins

Browser extensions integrate ChatGPT functionality directly into web browsing experiences, providing context-aware assistance.

| Tool | Description |
|------|-------------|
| [ChatGPT Sidebar](https://www.chatgpt-sidebar.com/) | Side window ChatGPT interface for reading, note-taking and assistance |
| [ChatGPT for Google](https://chatgpt4google.com/) | Displays ChatGPT responses alongside Google search results |
| [TaxyAI](https://github.com/TaxyAI/browser-extension) | Browser automation using GPT-4 |
| [ChatGPT for Zhihu](https://chrome.google.com/webstore/detail/chatgpt-for-zhihu/dgoinfidjelfolhnkaableghhppplbak) | Assists in answering questions on the Zhihu platform |
| [Remail](https://chrome.google.com/webstore/detail/chatgpt-for-email-remail/jjplpolfahlhoodebebfjdbpcbopcmlk) | Email assistant powered by ChatGPT |
| [WebChatGPT](https://github.com/qunash/chatgpt-advanced) | Enhances ChatGPT with web connectivity |

Sources:
- docs/ChatGPT_tools.md:343-356

## Productivity and Business Tools

These tools enhance workplace productivity by integrating ChatGPT into business workflows and communication platforms.

| Tool | Repository/Link | Description |
|------|----------------|-------------|
| Feishu-ChatGPT | [Leizhenpeng/feishu-chatgpt](https://github.com/Leizhenpeng/feishu-chatgpt) | Integrates ChatGPT with Feishu (Lark) collaboration platform |
| Weekly Report Generator | [weeklyreport.avemaria.fun/zh](https://weeklyreport.avemaria.fun/zh) | Creates team meeting and weekly report content |
| OpenGPT | [open-gpt.app](https://open-gpt.app/) | Platform for using and creating ChatGPT applications |
| Copilot Hub | [app.copilothub.co](https://app.copilothub.co) | Creates knowledge bases and AI personalities from private data |
| Portal | [lxfater/Portal](https://github.com/lxfater/Portal) | Integrates ChatGPT into workflows across any software |
| ChatExcel | [chatexcel.com](https://chatexcel.com/) | Processes Excel data through natural language conversation |

**Title: Feishu-ChatGPT Integration Architecture**
```mermaid
graph TD
    subgraph "feishu-chatgpt Architecture"
        User["Feishu User"] --> FeishuBot["Feishu Bot"]
        FeishuBot --> Backend["Backend Service"]
        Backend --> OpenAI["OpenAI Service"]
        
        OpenAI --> GPT["GPT-3.5/4"]
        OpenAI --> DALLE["DALL·E"]
        OpenAI --> Whisper["Whisper"]
        
        Backend --> Features["Features"]
        Features --> VoiceDialog["Voice Dialogue"]
        Features --> RolePlay["Role Playing"]
        Features --> MultiTopic["Multi-topic Discussion"]
        Features --> ImageGen["Image Creation"]
        Features --> TableAnalysis["Table Analysis"]
        Features --> DocExport["Document Export"]
    end
```

Sources:
- docs/ChatGPT_tools.md:115-127
- docs/ChatGPT_tools.md:96-101
- docs/ChatGPT_tools.md:136-140
- docs/ChatGPT_tools.md:149-152
- docs/ChatGPT_tools.md:177-182
- docs/ChatGPT_tools.md:250-251
- imgs/chatGPT_feishu.png

## Creative and Design Tools

Creative tools leverage ChatGPT for design, visualization, and content creation tasks.

| Tool | Repository/Link | Description |
|------|----------------|-------------|
| RoomGPT | [roomgpt.io](https://www.roomgpt.io/) | Designs dream rooms by transforming uploaded images into design concepts |
| ChartGPT | [chart-gpt](https://github.com/whoiskatrin/chart-gpt) | Creates charts and visualizations through ChatGPT |
| Rytr | [rytr.me](https://rytr.me/) | AI writing assistant for emails, blogs, and various documents |
| Xiaohongshu Generator | [open-gpt.app](https://open-gpt.app/app/clf2awmv0001mjt08hjtcpe90) | Creates content in the style of Xiaohongshu (Little Red Book) platform |
| ChatMind | [chatmind.tech](https://www.chatmind.tech/) | Generates mind maps through AI conversation |
| Visual ChatGPT | [microsoft/visual_chatgpt](https://github.com/microsoft/visual-chatgpt) | Adds image capabilities to ChatGPT for talking, drawing, and editing |

Sources:
- docs/ChatGPT_tools.md:69-74
- docs/ChatGPT_tools.md:122-127
- docs/ChatGPT_tools.md:143-148
- docs/ChatGPT_tools.md:185-189
- docs/ChatGPT_tools.md:211-217
- docs/ChatGPT_tools.md:160-166

## Academic and Research Tools

Academic tools adapt ChatGPT for scientific research, literature review, and academic writing.

| Tool | Repository/Link | Description |
|------|----------------|-------------|
| Academic ChatGPT | [binary-husky/chatgpt_academic](https://github.com/binary-husky/chatgpt_academic) | Specialized for academic paper editing and analysis, optimized for Chinese Academy of Sciences |
| ResearchGPT | [mukulpatnaik/researchgpt](https://github.com/mukulpatnaik/researchgpt) | Assists with research tasks like literature review and analysis |
| ChatDoctor | [Kent0n-Li/ChatDoctor](https://github.com/Kent0n-Li/ChatDoctor) | AI assistant specialized in medical knowledge |
| LaWGPT | [pengxiao-song/LaWGPT](https://github.com/pengxiao-song/LaWGPT) | Large language model based on Chinese legal knowledge |
| ChatLaw | [PKU-YuanGroup/ChatLaw](https://github.com/PKU-YuanGroup/ChatLaw) | Chinese legal model by PKU YuanGroup |
| Mr. Ranedeer AI Tutor | [JushBJJ/Mr.-Ranedeer-AI-Tutor](https://github.com/JushBJJ/Mr.-Ranedeer-AI-Tutor) | Learning assistant for explaining concepts and creating study plans |

Sources:
- docs/ChatGPT_tools.md:75-92
- docs/ChatGPT_tools.md:183-186
- docs/ChatGPT_tools.md:225-227

## Language and Translation Tools

These tools focus on language learning, translation, and cross-language communication.

| Tool | Description |
|------|-------------|
| [OpenAI Translator](https://github.com/yetone/openai-translator) | Browser extension and cross-platform app for text translation using ChatGPT API |
| [SpeechGPT](https://speechgpt.app/) | English learning through voice conversations with ChatGPT |
| [Voice Control for ChatGPT](https://chrome.google.com/webstore/detail/voice-control-for-chatgpt/eollffkcakegifhacjnlnegohfdlidhn) | Chrome extension enabling voice interactions with ChatGPT |

Sources:
- docs/ChatGPT_tools.md:49-67

## Multimodal and AI Agent Tools

These advanced tools extend ChatGPT beyond text to handle multiple input/output modalities and enable autonomous operation.

**Title: Autonomous AI Agent Architecture**
```mermaid
graph TD
    subgraph "Autonomous AI Agent Systems"
        User["User Input"] --> Goal["Goal Definition"]
        Goal --> Agent["Agent System"]
        
        Agent --> Planning["Planning Module"]
        Agent --> Execution["Execution Module"]
        Agent --> Memory["Memory System"]
        
        Planning --> LLM["Large Language Model"]
        Execution --> Tools["Tool Integration"]
        Memory --> Storage["Information Storage"]
        
        LLM --> GPT4["GPT-4"]
        Tools --> API_Access["API Access"]
        Tools --> WebBrowsing["Web Browsing"]
        Tools --> CodeExecution["Code Execution"]
        Storage --> VectorDB["Vector Database"]
        
        subgraph "Implementations"
            Auto_GPT["Auto-GPT"]
            BabyAGI["BabyAGI"]
            AgentGPT["AgentGPT"]
            MetaGPT["MetaGPT"]
        end
    end
```

### Multimodal Tools

| Tool | Repository/Link | Description |
|------|----------------|-------------|
| Visual ChatGPT | [microsoft/visual-chatgpt](https://github.com/microsoft/visual-chatgpt) | Integrates ChatGPT with visual capabilities |
| Multimedia GPT | [fengyuli-dev/multimedia-gpt](https://github.com/fengyuli-dev/multimedia-gpt) | Connects OpenAI GPT with audio and visual processing |
| Genmo | [genmo.ai](https://www.genmo.ai/) | Multimodal chatbot for text, image, and video generation |
| AudioGPT | [AIGC-Audio/AudioGPT](https://github.com/AIGC-Audio/AudioGPT) | Processes and generates speech, music, and sound |
| SAM | [facebookresearch/segment-anything](https://github.com/facebookresearch/segment-anything) | Meta's "segment anything" AI model that works with ChatGPT |
| Wukong-robot | [wzpan/wukong-robot](https://github.com/wzpan/wukong-robot) | ChatGPT-powered smart speaker for Chinese users |

### Autonomous AI Agents

| Tool | Repository/Link | Description |
|------|----------------|-------------|
| Auto-GPT | [Significant-Gravitas/Auto-GPT](https://github.com/Significant-Gravitas/Auto-GPT) | Autonomous GPT-4 agent for task execution |
| BabyAGI | [yoheinakajima/babyagi](https://github.com/yoheinakajima/babyagi) | Task management system using OpenAI and Pinecone APIs |
| AgentGPT | [reworkd/AgentGPT](https://github.com/reworkd/AgentGPT) | Browser-based platform for autonomous AI agents |
| MetaGPT | [geekan/MetaGPT](https://github.com/geekan/MetaGPT) | Multi-agent framework generating PRD, design, tasks, and repos from requirements |
| JARVIS | [microsoft/JARVIS](https://github.com/microsoft/JARVIS) | Microsoft's system connecting LLMs with ML community |
| GPT Researcher | [assafelovic/gpt-researcher](https://github.com/assafelovic/gpt-researcher) | Autonomous research agent for comprehensive online research |

Sources:
- docs/ChatGPT_tools.md:160-208
- docs/ChatGPT_tools.md:236-239
- docs/ChatGPT_tools.md:259-263
- docs/ChatGPT_Top_Project.md:4-24

## Implementation and Development Considerations

When implementing ChatGPT tools or building integrations, developers should consider several key factors:

### API Integration Methods

Most tools interact with ChatGPT through one of these methods:
- Direct OpenAI API calls with structured prompts
- Integration through frameworks like LangChain or LlamaIndex
- Web-based interaction through headless browsers
- Official plugin API integration

### Deployment Options

Tools in the ecosystem are deployed through various methods:

| Deployment Type | Examples |
|-----------------|----------|
| Web Applications | ChatGPT Next Web, ChatPDF |
| Browser Extensions | OpenAI Translator, ChatGPT Sidebar |
| Desktop Applications | Cursor, Chatbox |
| Self-hosted Solutions | Tabby, Wukong-robot |
| Mobile Apps | Various ChatGPT clients |

### Common Integration Patterns

1. **Direct API Integration**: Structured prompts with specific instructions
2. **Retrieval-Augmented Generation (RAG)**: Combining ChatGPT with document retrieval
3. **Function Calling**: Using ChatGPT to determine what functions to call and with what parameters
4. **Autonomous Agents**: Systems that use ChatGPT to decide what actions to take next

Sources:
- docs/ChatGPT_tools.md:308-317 
- docs/ChatGPT_Top_Project.md:1-27

## Future Trends in the ChatGPT Tools Ecosystem

The ecosystem is rapidly evolving in several directions:

1. **Increased Multimodal Integration**: More tools combining text with image, audio, and video
2. **Domain Specialization**: Tools becoming more tailored for specific industries and use cases
3. **Autonomous Agent Evolution**: More sophisticated self-directed systems built on ChatGPT
4. **Self-Hosting Options**: Growing interest in locally deployable solutions for privacy and cost control
5. **Open-Source Alternatives**: Expansion of open alternatives to commercial ChatGPT services

Sources:
- docs/ChatGPT_tools.md:357-359
- docs/ChatGPT_Top_Project.md:17-24

## Summary

The ChatGPT tools ecosystem represents a vibrant community of developers extending ChatGPT's capabilities across various domains. From content processing to coding assistance, from autonomous agents to specialized applications, these tools transform ChatGPT from a general-purpose chatbot into a versatile platform for productivity, creativity, and problem-solving.

As the ecosystem continues to evolve, we can expect more sophisticated tools, deeper integrations, and innovative applications that leverage ChatGPT's capabilities in new and unexpected ways.

Sources:
- docs/ChatGPT_tools.md:1-359
- docs/ChatGPT_Top_Project.md:1-27
- docs/AI_tools.md:1-42

---

# Page: Top ChatGPT Projects

# Top ChatGPT Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AI_tools.md](docs/AI_tools.md)
- [docs/ChatGPT_Top_Project.md](docs/ChatGPT_Top_Project.md)
- [docs/ChatGPT_tools.md](docs/ChatGPT_tools.md)

</details>



This document provides a comprehensive overview of the most popular open-source projects built around ChatGPT and related large language model technologies. These are high-impact projects that have gained significant traction in the developer community, as measured by GitHub stars (10K+ stars). For information about ChatGPT plugins, see [ChatGPT Plugins](#4.2).

## Categories of Top Projects

The ChatGPT ecosystem has evolved rapidly, with projects falling into several distinct categories based on their functionality and purpose.

```mermaid
graph TD
    TopProjects["Top ChatGPT Projects"] --> Agents["Autonomous Agents"]
    TopProjects --> Frameworks["Development Frameworks"]
    TopProjects --> Clients["UI Clients"]
    TopProjects --> PromptEng["Prompt Engineering"]
    TopProjects --> Models["Model Implementation"]
    
    Agents --> AutoGPT["Auto-GPT"]
    Agents --> AgentGPT["AgentGPT"]
    Agents --> BabyAGI["babyagi"]
    
    Frameworks --> LangChain["langchain"]
    Frameworks --> GPT4Free["gpt4free"]
    Frameworks --> OpenAICookbook["openai-cookbook"]
    
    Clients --> ChatGPTNextWeb["ChatGPT-Next-Web"]
    Clients --> LencxChatGPT["lencx/ChatGPT"]
    Clients --> Chatbox["chatbox"]
    
    PromptEng --> AwesomePrompts["awesome-chatgpt-prompts"]
    PromptEng --> PromptGuide["Prompt-Engineering-Guide"]
    PromptEng --> MrRanedeer["Mr-Ranedeer-AI-Tutor"]
    
    Models --> GPT4All["gpt4all"]
    Models --> LlamaCpp["llama.cpp"]
    Models --> ChatGLM["ChatGLM-6B"]
```

Sources: [docs/ChatGPT_Top_Project.md:1-27](). [docs/ChatGPT_tools.md:26-27, 31-44]().

## Autonomous Agents

Autonomous agents represent one of the most exciting developments in the ChatGPT ecosystem. These projects allow AI systems to operate with minimal human supervision by chaining together multiple capabilities.

| Project | Stars | Description | Key Features |
|---------|-------|-------------|------------|
| [Auto-GPT](https://github.com/Significant-Gravitas/Auto-GPT) | ![GitHub Repo stars](https://badgen.net/github/stars/Significant-Gravitas/Auto-GPT) | Experimental autonomous GPT-4 agent | Self-prompting chain, memory management, tool usage |
| [AgentGPT](https://github.com/reworkd/AgentGPT) | ![GitHub Repo stars](https://badgen.net/github/stars/reworkd/AgentGPT) | Browser-based autonomous AI agents | Web UI for creating and deploying agents |
| [babyagi](https://github.com/yoheinakajima/babyagi) | ![GitHub Repo stars](https://badgen.net/github/stars/yoheinakajima/babyagi) | Task management system using OpenAI and Pinecone | Task creation, prioritization, and execution |

Autonomous agents typically operate by:
1. Breaking down high-level objectives into subtasks
2. Executing these subtasks sequentially
3. Using memory systems to maintain context
4. Employing tools to interact with external systems

```mermaid
sequenceDiagram
    participant "User" as User
    participant "AutoGPT" as AutoGPT
    participant "Memory" as Memory
    participant "Tools" as Tools
    participant "External APIs" as APIs

    User->>AutoGPT: "Provide objective"
    AutoGPT->>AutoGPT: "Create task list"
    loop Task Execution
        AutoGPT->>Memory: "Check related info"
        Memory->>AutoGPT: "Return context"
        AutoGPT->>Tools: "Use appropriate tool"
        Tools->>APIs: "API request if needed"
        APIs->>Tools: "API response"
        Tools->>AutoGPT: "Tool result"
        AutoGPT->>Memory: "Store new information"
    end
    AutoGPT->>User: "Return final result"
```

Sources: [docs/ChatGPT_Top_Project.md:5, 22, 24](). [docs/ChatGPT_tools.md:26-27, 189-193]().

## Development Frameworks

These frameworks provide developers with tools and libraries to build applications powered by ChatGPT and other large language models.

| Project | Stars | Description | Key Features |
|---------|-------|-------------|------------|
| [langchain](https://github.com/hwchase17/langchain) | ![GitHub Repo stars](https://badgen.net/github/stars/hwchase17/langchain) | Framework for developing LLM applications | Chains, agents, memory systems, document loaders |
| [gpt4free](https://github.com/xtekky/gpt4free) | ![GitHub Repo stars](https://badgen.net/github/stars/xtekky/gpt4free) | Reverse-engineered APIs for various LLM providers | Free access to GPT models including GPT-4 |
| [openai-cookbook](https://github.com/openai/openai-cookbook) | ![GitHub Repo stars](https://badgen.net/github/stars/openai/openai-cookbook) | Official examples for OpenAI API | Code examples, guides, best practices |
| [guidance](https://github.com/microsoft/guidance) | ![GitHub Repo stars](https://badgen.net/github/stars/microsoft/guidance) | Microsoft's LLM control framework | Structured generation, control flow, templating |

Sources: [docs/ChatGPT_Top_Project.md:7-9, 27](). [docs/ChatGPT_tools.md:237]().

## UI Clients and Applications

These projects provide user interfaces for interacting with ChatGPT and other language models, often with additional features beyond what's available through official channels.

| Project | Stars | Description | Key Features |
|---------|-------|-------------|------------|
| [ChatGPT-Next-Web](https://github.com/Yidadaa/ChatGPT-Next-Web) | ![GitHub Repo stars](https://badgen.net/github/stars/Yidadaa/ChatGPT-Next-Web) | One-click deployable web UI | Vercel deployment, shareable links, prompt templates |
| [lencx/ChatGPT](https://github.com/lencx/ChatGPT) | ![GitHub Repo stars](https://badgen.net/github/stars/lencx/ChatGPT) | Cross-platform desktop client | Tauri-based, system tray, shortcut support |
| [chatbox](https://github.com/Bin-Huang/chatbox) | ![GitHub Repo stars](https://badgen.net/github/stars/Bin-Huang/chatbox) | Desktop ChatGPT application | Prompt development, cross-platform support |
| [open-interpreter](https://github.com/KillianLucas/open-interpreter) | ![GitHub Repo stars](https://badgen.net/github/stars/KillianLucas/open-interpreter) | Local Code Interpreter implementation | Run code locally, terminal interface |

Sources: [docs/ChatGPT_Top_Project.md:12-13, 16, 25](). [docs/ChatGPT_tools.md:308-310]().

## Prompt Engineering Resources

These repositories provide curated prompts, techniques, and guides for effectively using ChatGPT and similar models.

| Project | Stars | Description | Key Features |
|---------|-------|-------------|------------|
| [awesome-chatgpt-prompts](https://github.com/f/awesome-chatgpt-prompts) | ![GitHub Repo stars](https://badgen.net/github/stars/f/awesome-chatgpt-prompts) | Curated ChatGPT prompts | Role-based prompts, task templates |
| [awesome-chatgpt-prompts-zh](https://github.com/PlexPt/awesome-chatgpt-prompts-zh) | ![GitHub Repo stars](https://badgen.net/github/stars/PlexPt/awesome-chatgpt-prompts-zh) | Chinese ChatGPT prompts | Chinese-optimized prompts for various scenarios |
| [Prompt-Engineering-Guide](https://github.com/dair-ai/Prompt-Engineering-Guide) | ![GitHub Repo stars](https://badgen.net/github/stars/dair-ai/Prompt-Engineering-Guide) | Comprehensive prompt engineering guide | Techniques, papers, notebooks, resources |
| [Mr.-Ranedeer-AI-Tutor](https://github.com/JushBJJ/Mr.-Ranedeer-AI-Tutor) | ![GitHub Repo stars](https://badgen.net/github/stars/JushBJJ/Mr.-Ranedeer-AI-Tutor) | Customizable AI tutor prompt | Depth levels, learning styles, communication types |

Sources: [docs/ChatGPT_Top_Project.md:6, 11, 14, 26]().

## Model Implementation and Optimization

These projects focus on implementing, optimizing, or fine-tuning large language models for better performance, accessibility, or specialized use cases.

| Project | Stars | Description | Key Features |
|---------|-------|-------------|------------|
| [gpt4all](https://github.com/nomic-ai/gpt4all) | ![GitHub Repo stars](https://badgen.net/github/stars/nomic-ai/gpt4all) | Local assistant based on LLaMA | Training code, data, and demonstrations |
| [llama.cpp](https://github.com/ggerganov/llama.cpp) | ![GitHub Repo stars](https://badgen.net/github/stars/ggerganov/llama.cpp) | C++ implementation of LLaMA model | Quantization, low memory requirements, cross-platform |
| [ChatGLM-6B](https://github.com/THUDM/ChatGLM-6B) | ![GitHub Repo stars](https://badgen.net/github/stars/THUDM/ChatGLM-6B) | Open bilingual dialogue model | Chinese-English support, fine-tuning capabilities |
| [privateGPT](https://github.com/imartinez/privateGPT) | ![GitHub Repo stars](https://badgen.net/github/stars/imartinez/privateGPT) | Document Q&A using LLMs locally | Document processing, privacy-focused, no API calls |

Sources: [docs/ChatGPT_Top_Project.md:10, 18-20]().

## Project Ecosystem Relationships

The following diagram illustrates how these top projects interconnect and form a comprehensive ecosystem around ChatGPT and similar models.

```mermaid
graph TD
    subgraph "Development Tools"
        langchain["langchain"]
        gpt4free["gpt4free"]
        guidance["guidance"]
        openaiCookbook["openai-cookbook"]
    end

    subgraph "User Interfaces"
        chatgptNextWeb["ChatGPT-Next-Web"]
        lencxClient["lencx/ChatGPT"]
        chatbox["chatbox"]
        openInterpreter["open-interpreter"]
    end

    subgraph "Prompt Resources"
        awesomePrompts["awesome-chatgpt-prompts"]
        promptGuide["Prompt-Engineering-Guide"]
        chinesePrompts["awesome-chatgpt-prompts-zh"]
        mrRanedeer["Mr-Ranedeer-AI-Tutor"]
    end

    subgraph "Autonomous Systems"
        autoGPT["Auto-GPT"]
        agentGPT["AgentGPT"]
        babyagi["babyagi"]
    end

    subgraph "Model Implementations"
        gpt4all["gpt4all"]
        llamaCpp["llama.cpp"]
        chatGLM["ChatGLM-6B"]
        privateGPT["privateGPT"]
    end

    langchain --> autoGPT
    langchain --> agentGPT
    langchain --> babyagi
    langchain --> privateGPT
    
    llamaCpp --> privateGPT
    llamaCpp --> gpt4all
    
    openaiCookbook --> langchain
    
    awesomePrompts --> chatgptNextWeb
    awesomePrompts --> lencxClient
    
    gpt4free --> chatbox
    
    guidance --> langchain
```

Sources: [docs/ChatGPT_Top_Project.md:1-27](). [docs/ChatGPT_tools.md:26-27, 189-193, 308-310]().

## Specialized Development Projects

These projects focus on using ChatGPT for specific development tasks, such as code generation and project scaffolding.

| Project | Stars | Description | Key Features |
|---------|-------|-------------|------------|
| [gpt-engineer](https://github.com/AntonOsika/gpt-engineer) | ![GitHub Repo stars](https://badgen.net/github/stars/AntonOsika/gpt-engineer) | System to specify and generate entire codebases | Requirement specification, clarification dialog, full project generation |
| [MetaGPT](https://github.com/geekan/MetaGPT) | ![GitHub Repo stars](https://badgen.net/github/stars/geekan/MetaGPT) | Multi-agent meta programming framework | PRD creation, design, task generation, code implementation |
| [JARVIS](https://github.com/microsoft/JARVIS) | ![GitHub Repo stars](https://badgen.net/github/stars/microsoft/JARVIS) | Microsoft's system to connect LLMs with ML community | Code generation, model integration |

The typical workflow for code generation tools built on LLMs follows this pattern:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "GPT Engineer" as Engineer
    participant "LLM (GPT-4)" as LLM
    participant "Filesystem" as FS

    User->>Engineer: "Project requirements"
    Engineer->>LLM: "Generate project plan"
    LLM->>Engineer: "Project structure and components"
    Engineer->>LLM: "Generate code for each component"
    loop For each file
        LLM->>Engineer: "File content"
        Engineer->>FS: "Write file"
    end
    Engineer->>User: "Complete project"
```

Sources: [docs/ChatGPT_Top_Project.md:15, 23](). [docs/ChatGPT_tools.md:236, 239, 263]().

## Selection and Inclusion Criteria

Projects listed in this document meet the following criteria:

1. Minimum of 10,000 GitHub stars
2. Direct relevance to ChatGPT or similar large language models
3. Active development and community engagement
4. Innovative approach to utilizing or extending LLM capabilities

Note that star counts are periodically updated and may not reflect the most current values.

Sources: [docs/ChatGPT_Top_Project.md:1-3]().

---

# Page: ChatGPT Plugins

# ChatGPT Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ChatGPT_plugins.md](docs/ChatGPT_plugins.md)
- [docs/thinking.md](docs/thinking.md)
- [imgs/chatfiles.png](imgs/chatfiles.png)

</details>



This document provides a technical overview of ChatGPT Plugins, which extend ChatGPT's capabilities by enabling it to interact with external services and APIs. ChatGPT Plugins allow the AI to perform tasks beyond text generation, such as retrieving real-time information, accessing specific databases, or interacting with third-party tools. For information about ChatGPT prompt techniques, see [Prompt Engineering](#3).

## Plugin System Architecture

ChatGPT Plugins operate through a modular architecture that processes user queries, determines when plugins should be invoked, and integrates plugin responses into the final output.

```mermaid
graph TD
    User["User"] -->|"Issues query"| ChatGPTInterface["ChatGPTInterface"]
    ChatGPTInterface -->|"Processes"| IntentDetector["IntentDetector"]
    IntentDetector -->|"Standard query"| CoreLLM["CoreLLM"]
    IntentDetector -->|"Plugin-suitable query"| PluginSelector["PluginSelector"]
    
    subgraph "Plugin System"
        PluginSelector -->|"Selects"| PluginManager["PluginManager"]
        PluginManager -->|"Loads"| PluginRegistry["PluginRegistry"]
        PluginRegistry -->|"Retrieves metadata"| PluginManager
        PluginManager -->|"Invokes"| PluginExecutor["PluginExecutor"]
        PluginExecutor -->|"Makes HTTP request to"| PluginAPI["PluginAPI"]
    end
    
    PluginAPI -->|"Processes request"| ExternalService["ExternalService"]
    ExternalService -->|"Returns data"| PluginAPI
    PluginAPI -->|"Returns structured data"| PluginExecutor
    PluginExecutor -->|"Forwards data"| PluginManager
    PluginManager -->|"Provides results"| ContextIntegrator["ContextIntegrator"]
    CoreLLM -->|"Generates base response"| ResponseGenerator["ResponseGenerator"]
    ContextIntegrator -->|"Enhances with plugin data"| ResponseGenerator
    ResponseGenerator -->|"Delivers final response"| ChatGPTInterface
    ChatGPTInterface -->|"Presents to"| User
```

Sources: docs/ChatGPT_plugins.md

## Plugin Technical Implementation

A ChatGPT Plugin consists of three main technical components:

1. **Plugin Manifest (ai-plugin.json)**: Defines metadata and capabilities
2. **OpenAPI Specification**: Describes the API endpoints and parameters
3. **Plugin Backend**: Implements the server logic that handles requests

### Plugin Manifest Example

```json
{
  "schema_version": "v1",
  "name_for_human": "Document Search",
  "name_for_model": "documentSearch",
  "description_for_human": "Search your documents with natural language.",
  "description_for_model": "Plugin for searching user documents using natural language queries. Useful for finding information in personal or work files.",
  "auth": {
    "type": "oauth"
  },
  "api": {
    "type": "openapi",
    "url": "https://example.com/openapi.yaml"
  },
  "logo_url": "https://example.com/logo.png",
  "contact_email": "support@example.com",
  "legal_info_url": "https://example.com/legal"
}
```

### OpenAPI Specification Example

```yaml
openapi: 3.0.1
info:
  title: Document Search Plugin
  description: A plugin that searches user documents
  version: 'v1'
servers:
  - url: https://example.com
paths:
  /search:
    get:
      operationId: searchDocuments
      summary: Search documents based on natural language query
      parameters:
        - name: q
          in: query
          description: The search query
          required: true
          schema:
            type: string
        - name: limit
          in: query
          description: Maximum number of results
          required: false
          schema:
            type: integer
            default: 5
      responses:
        '200':
          description: Successful search
          content:
            application/json:
              schema:
                type: object
                properties:
                  results:
                    type: array
                    items:
                      type: object
                      properties:
                        title:
                          type: string
                        content:
                          type: string
                        source:
                          type: string
```

Sources: docs/ChatGPT_plugins.md

## ChatGPT Retrieval Plugin

The ChatGPT Retrieval Plugin is a reference implementation that allows users to search their documents using natural language. It processes documents into searchable embeddings and retrieves relevant information based on semantic similarity.

```mermaid
graph TD
    User["User"] -->|"Asks about document"| ChatGPT["ChatGPT"]
    ChatGPT -->|"Invokes"| RetrievalPlugin["RetrievalPlugin"]
    
    subgraph "Document Processing"
        Documents["Documents"] -->|"Processed by"| DocumentLoader["DocumentLoader"]
        DocumentLoader -->|"Passes to"| TextSplitter["TextSplitter"]
        TextSplitter -->|"Creates"| DocumentChunks["DocumentChunks"]
        DocumentChunks -->|"Processed by"| EmbeddingModel["EmbeddingModel"]
        EmbeddingModel -->|"Generates"| VectorEmbeddings["VectorEmbeddings"]
        VectorEmbeddings -->|"Stored in"| VectorDB["VectorDatabase"]
    end
    
    RetrievalPlugin -->|"Creates embedding for"| QueryEmbedding["QueryEmbedding"]
    QueryEmbedding -->|"Searches"| VectorDB
    VectorDB -->|"Returns similar"| RelevantChunks["RelevantChunks"]
    RelevantChunks -->|"Processed by"| ResultFormatter["ResultFormatter"]
    ResultFormatter -->|"Returns to"| RetrievalPlugin
    RetrievalPlugin -->|"Provides context to"| ChatGPT
    ChatGPT -->|"Responds with document knowledge"| User
```

Sources: docs/ChatGPT_plugins.md, docs/thinking.md

## Plugin Request Processing Flow

When a user query triggers a plugin, the system follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant ChatGPT
    participant PluginSystem
    participant Plugin
    participant ExternalService
    
    User->>ChatGPT: Issues query
    ChatGPT->>PluginSystem: Determines plugin need
    PluginSystem->>PluginSystem: Selects appropriate plugin
    PluginSystem->>Plugin: Formats and sends request
    Plugin->>ExternalService: Makes API call
    ExternalService->>Plugin: Returns data
    Plugin->>PluginSystem: Returns structured response
    PluginSystem->>ChatGPT: Provides context
    ChatGPT->>ChatGPT: Integrates plugin data
    ChatGPT->>User: Delivers enhanced response
```

Sources: docs/ChatGPT_plugins.md

## Plugin Development Process

Developing a ChatGPT Plugin involves the following technical steps:

1. **Apply to Waitlist**: Join the [ChatGPT plugins waitlist](https://openai.com/waitlist/plugins)
2. **Design API**: Define endpoints, parameters, and responses
3. **Create Plugin Manifest**: Develop the `ai-plugin.json` file
4. **Develop OpenAPI Specification**: Define the API structure in OpenAPI format
5. **Implement Backend**: Create the server-side logic
6. **Deploy API**: Host on a publicly accessible server
7. **Submit for Review**: Submit the plugin for review by OpenAI
8. **Test and Iterate**: Refine based on usage and feedback

Sources: docs/ChatGPT_plugins.md

## Security Considerations

Security is a critical aspect of plugin development:

| Security Measure | Description |
|------------------|-------------|
| Authentication | Implement OAuth 2.0 or API key authentication for secure access |
| Input Validation | Sanitize all inputs to prevent injection attacks |
| Rate Limiting | Implement rate limiting to prevent abuse |
| Data Privacy | Handle user data according to privacy regulations |
| HTTPS | Ensure all communication is encrypted |
| Minimal Permissions | Request only the permissions necessary for functionality |
| Error Handling | Implement proper error handling to prevent information leakage |

Sources: docs/ChatGPT_plugins.md

## Plugin Ecosystem and Commercial Potential

The ChatGPT Plugin platform is anticipated to become a significant marketplace similar to app stores, generating substantial passive traffic for developers. As stated in the documentation, this platform could become the "Apple Store of the new era," creating new opportunities in the AI landscape.

Currently, various plugins are available across different categories, with evaluations highlighting their development processes and commercial potential. The ecosystem is designed to allow developers to leverage ChatGPT's massive user base for their services and applications.

Sources: docs/ChatGPT_plugins.md

## Plugin Authentication Flow

Many plugins require authentication to access user-specific data. The typical OAuth flow for a ChatGPT Plugin works as follows:

```mermaid
sequenceDiagram
    participant User
    participant ChatGPT
    participant Plugin
    participant AuthServer
    
    User->>ChatGPT: Enables plugin
    ChatGPT->>Plugin: Requests auth URL
    Plugin->>ChatGPT: Returns auth URL
    ChatGPT->>User: Redirects to auth page
    User->>AuthServer: Authorizes access
    AuthServer->>User: Returns authorization code
    User->>ChatGPT: Redirects with auth code
    ChatGPT->>Plugin: Exchanges code for token
    Plugin->>AuthServer: Verifies code
    AuthServer->>Plugin: Returns access token
    Plugin->>ChatGPT: Confirms authentication
    
    Note over User,ChatGPT: Later usage
    
    User->>ChatGPT: Issues query requiring plugin
    ChatGPT->>Plugin: Makes API call with token
    Plugin->>Plugin: Validates token
    Plugin->>ChatGPT: Returns response
    ChatGPT->>User: Delivers enhanced response
```

Sources: docs/ChatGPT_plugins.md

## Conclusion

ChatGPT Plugins represent a significant extension of ChatGPT's functionality, allowing it to interact with external services and enhance its capabilities. The plugin system provides developers with a standardized way to integrate their services with ChatGPT, creating opportunities for innovation and expanded functionality. As the ecosystem grows, it is expected to become an increasingly important platform for AI-powered services and applications.

Sources: docs/ChatGPT_plugins.md, docs/thinking.md

---

# Page: Development with ChatGPT

# Development with ChatGPT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ChatGPT_dev.md](docs/ChatGPT_dev.md)
- [imgs/vectordb_chroma.jpg](imgs/vectordb_chroma.jpg)

</details>



This document provides comprehensive resources and guidance for developers building applications with ChatGPT and related large language models. It covers official development tools, frameworks, vector databases, API options, deployment strategies, and other essential components for creating AI-powered applications.

For information about implementing Retrieval-Augmented Generation specifically, see [RAG Implementation Guide](#5.1).

## Development Ecosystem Overview

ChatGPT development encompasses multiple components that work together to create functional AI applications. The ecosystem includes APIs for model access, development frameworks for building applications, vector databases for knowledge storage, and various deployment options.

```mermaid
graph TD
    Dev["Development with ChatGPT"] --> API["OpenAI API"]
    Dev --> Frameworks["Development Frameworks"]
    Dev --> Storage["Vector Databases"]
    Dev --> Resources["Learning Resources"]
    Dev --> Deployment["Deployment Options"]
    
    API --> SDK["OpenAI SDK"]
    API --> Cookbook["OpenAI Cookbook"]
    API --> Alternatives["API Alternatives"]
    
    Frameworks --> LangChain["LangChain"]
    Frameworks --> LlamaIndex["LlamaIndex"]
    Frameworks --> RAG["RAG Systems"]
    Frameworks --> StructuredOutput["Structured Output"]
    
    Storage --> Pinecone["Pinecone"]
    Storage --> Chroma["Chroma"]
    Storage --> Milvus["Milvus"]
    Storage --> Qdrant["Qdrant"]
    
    RAG --> DataExtraction["Data Extraction"]
    RAG --> Embedding["Embedding Models"]
    RAG --> Retrieval["Retrieval Systems"]
    RAG --> Integration["LLM Integration"]
    
    Deployment --> Vercel["Vercel"]
    Deployment --> CloudOptions["Cloud Options"]
    Deployment --> SelfHosted["Self-hosted Solutions"]
```

Sources: [docs/ChatGPT_dev.md:14-24](). [docs/ChatGPT_dev.md:35-46](). [docs/ChatGPT_dev.md:48-60]().

## OpenAI Official Development Resources

OpenAI provides several official resources to help developers work effectively with the API:

| Resource | Description | GitHub Stars |
|----------|-------------|-------------|
| [openai-cookbook](https://github.com/openai/openai-cookbook) | Examples and guides for using the OpenAI API | ![GitHub Repo stars](https://badgen.net/github/stars/openai/openai-cookbook) |
| [openai-python](https://github.com/openai/openai-python) | The OpenAI Python library for accessing the API | ![GitHub Repo stars](https://badgen.net/github/stars/openai/openai-python) |
| [OpenAI Plugins Quick Start](https://github.com/openai/plugins-quickstart) | Get a ChatGPT plugin up and running in under 5 minutes | ![GitHub Repo stars](https://badgen.net/github/stars/openai/plugins-quickstart) |
| [Azure OpenAI Samples](https://github.com/Azure-Samples/openai) | Repository for Azure OpenAI Samples | ![GitHub Repo stars](https://badgen.net/github/stars/Azure-Samples/openai) |
| [Prompt Engineering Best Practices](https://help.openai.com/en/articles/6654000-best-practices-for-prompt-engineering-with-openai-api) | Official guidance on prompt engineering | - |
| [GPT Best Practices](https://platform.openai.com/docs/guides/gpt-best-practices) | Best practices for using GPT models | - |

Sources: [docs/ChatGPT_dev.md:14-24]().

## Prompt Engineering for Developers

Prompt engineering is a crucial skill for developers working with language models like ChatGPT. These resources help developers craft effective prompts:

```mermaid
graph TD
    Prompt["Prompt Engineering"] --> Structure["Structured Prompting"]
    Prompt --> Techniques["Prompting Techniques"]
    Prompt --> Tools["Prompting Tools"]
    Prompt --> Courses["Learning Resources"]
    
    Structure --> LangGPT["LangGPT"]
    Structure --> SystemMessages["System Messages"]
    
    Techniques --> FewShot["Few-Shot Learning"]
    Techniques --> ChainOfThought["Chain-of-Thought"]
    Techniques --> ReAct["ReAct Prompting"]
    
    Tools --> Guidance["Microsoft Guidance"]
    Tools --> Instructor["Instructor"]
    Tools --> Outlines["Outlines"]
    
    Courses --> DeepLearningAI["DeepLearning.AI Course"]
    Courses --> MicrosoftTutorial["Microsoft Tutorial"]
    Courses --> AIChatbotCourse["AI Chatbot Course"]
```

### Key Prompt Engineering Resources

| Resource | Description | GitHub Stars |
|----------|-------------|-------------|
| [Microsoft Guidance](https://github.com/microsoft/guidance) | A guidance language for controlling large language models | ![GitHub Repo stars](https://badgen.net/github/stars/microsoft/guidance) |
| [Mr. Ranedeer AI Tutor](https://github.com/JushBJJ/Mr.-Ranedeer-AI-Tutor) | High-quality tutor prompt template | ![GitHub Repo stars](https://badgen.net/github/stars/JushBJJ/Mr.-Ranedeer-AI-Tutor) |
| [LangGPT](https://github.com/yzfly/LangGPT) | Structured prompt engineering framework | ![GitHub Repo stars](https://badgen.net/github/stars/yzfly/LangGPT) |
| [ChatGPT Prompt Engineering for Developers](https://learn.deeplearning.ai/chatgpt-prompt-eng/lesson/1/introduction) | Course by Andrew Ng and OpenAI | - |
| [Microsoft Prompt Engineering Techniques](https://learn.microsoft.com/en-us/azure/cognitive-services/openai/concepts/advanced-prompt-engineering) | Advanced prompt engineering concepts | - |

Sources: [docs/ChatGPT_dev.md:26-33]().

## LangChain Development Framework

LangChain is a popular framework for building applications with language models, offering components for chaining LLM calls, document handling, and vector store integration.

```mermaid
graph TD
    LangChain["LangChain Framework"] --> Components["Core Components"]
    LangChain --> Integrations["Integrations"]
    LangChain --> Tools["Ecosystem Tools"]
    
    Components --> Chains["Chains"]
    Components --> Agents["Agents"]
    Components --> Memory["Memory"]
    Components --> PromptTemplates["Prompt Templates"]
    
    Integrations --> LLMApis["LLM APIs"]
    Integrations --> VectorStores["Vector Stores"]
    Integrations --> DocumentLoaders["Document Loaders"]
    
    Tools --> LangFlow["LangFlow UI"]
    Tools --> AIPlugin["LangChain AI Plugin"]
    Tools --> Tutorials["Tutorials/Examples"]
    
    LLMApis --> OpenAI["OpenAI"]
    LLMApis --> Anthropic["Anthropic"]
    LLMApis --> HuggingFace["HuggingFace"]
    
    VectorStores --> Pinecone["Pinecone"]
    VectorStores --> Chroma["Chroma"]
    VectorStores --> Milvus["Milvus"]
    VectorStores --> FAISS["FAISS"]
```

### LangChain Resources

| Resource | Description | GitHub Stars |
|----------|-------------|-------------|
| [langchain](https://github.com/hwchase17/langchain) | Main LangChain repository | ![GitHub Repo stars](https://badgen.net/github/stars/hwchase17/langchain) |
| [langchain-aiplugin](https://github.com/langchain-ai/langchain-aiplugin) | LangChain AI plugin | ![GitHub Repo stars](https://badgen.net/github/stars/langchain-ai/langchain-aiplugin) |
| [LangFlow](https://github.com/logspace-ai/langflow) | UI for LangChain using react-flow | ![GitHub Repo stars](https://badgen.net/github/stars/logspace-ai/langflow) |
| [langchain-tutorials](https://github.com/gkamradt/langchain-tutorials) | Tutorials and examples | ![GitHub Repo stars](https://badgen.net/github/stars/gkamradt/langchain-tutorials) |
| [LangChain Chinese Guide](https://github.com/liaokongVFX/LangChain-Chinese-Getting-Started-Guide) | Chinese getting started guide | ![GitHub Repo stars](https://badgen.net/github/stars/liaokongVFX/LangChain-Chinese-Getting-Started-Guide) |
| [langchain-ChatGLM](https://github.com/imClumsyPanda/langchain-ChatGLM) | Local knowledge-based ChatGLM with LangChain | ![GitHub Repo stars](https://badgen.net/github/stars/imClumsyPanda/langchain-ChatGLM) |
| [awesome-langchain](https://github.com/kyrolabs/awesome-langchain) | Curated list of LangChain tools and projects | ![GitHub Repo stars](https://badgen.net/github/stars/kyrolabs/awesome-langchain) |

Sources: [docs/ChatGPT_dev.md:35-46]().

## Vector Databases

Vector databases are essential for storing embeddings that enable semantic search capabilities in LLM applications, particularly for RAG (Retrieval-Augmented Generation) systems.

```mermaid
graph TD
    VectorDB["Vector Databases"] --> Storage["Embedding Storage"]
    VectorDB --> Search["Vector Search"]
    VectorDB --> Integration["LLM Integration"]
    
    Storage --> Embeddings["Text Embeddings"]
    Storage --> MultiModal["Multi-modal Vectors"]
    Storage --> Metadata["Metadata Storage"]
    
    Search --> SemanticSearch["Semantic Search"]
    Search --> Filtering["Metadata Filtering"]
    Search --> kNN["k-Nearest Neighbors"]
    
    Integration --> LangchainIntegration["LangChain Connectors"]
    Integration --> LlamaIndexIntegration["LlamaIndex Connectors"]
    Integration --> CustomCode["Custom API Integration"]
    
    subgraph "Popular Vector Databases"
        Pinecone["Pinecone"]
        Chroma["Chroma"]
        Qdrant["Qdrant"]
        Milvus["Milvus"]
        Weaviate["Weaviate"]
        txtai["txtai"]
    end
```

### Vector Database Comparison

| Database | Description | Type | Notable Features |
|----------|-------------|------|-----------------|
| [Pinecone](https://www.pinecone.io/) | Vector database solution for embeddings | Cloud | Production-ready, managed service |
| [Chroma](https://github.com/chroma-core/chroma) | Local vector database for Python/JS | Local/Self-hosted | In-memory fast access |
| [Qdrant](https://github.com/qdrant/qdrant) | Vector search engine for AI applications | Self-hosted/Cloud | 1GB free cloud tier |
| [Milvus](https://github.com/milvus-io/milvus) | Open-source vector database | Self-hosted/Cloud | Multiple deployment options |
| [Weaviate](https://github.com/weaviate/weaviate) | Vector database with GraphQL interface | Self-hosted/Cloud | Native GraphQL interface |
| [txtai](https://github.com/neuml/txtai) | All-in-one embeddings database | Self-hosted | Semantic search and LLM orchestration |

Sources: [docs/ChatGPT_dev.md:48-60](). [imgs/vectordb_chroma.jpg]().

## Chinese LLM Development Resources

For developers working with Chinese language applications, several Chinese LLMs and resources are available:

| Model | Description | GitHub Stars |
|-------|-------------|-------------|
| [ChatGLM-6B](https://github.com/THUDM/ChatGLM-6B) | Open bilingual dialogue model | ![GitHub Repo stars](https://badgen.net/github/stars/THUDM/ChatGLM-6B) |
| [baichuan-7B](https://github.com/baichuan-inc/baichuan-7B) | Large-scale model by Baichuan | ![GitHub Repo stars](https://badgen.net/github/stars/baichuan-inc/baichuan-7B) |
| [Huatuo-Llama-Med-Chinese](https://github.com/SCIR-HI/Huatuo-Llama-Med-Chinese) | Chinese medical knowledge tuned model | ![GitHub Repo stars](https://badgen.net/github/stars/SCIR-HI/Huatuo-Llama-Med-Chinese) |
| [ChatYuan](https://github.com/clue-ai/ChatYuan) | Lightweight dialogue model in Chinese and English | ![GitHub Repo stars](https://badgen.net/github/stars/clue-ai/ChatYuan) |
| [langchain-ChatGLM](https://github.com/imClumsyPanda/langchain-ChatGLM) | Local knowledge-based ChatGLM with LangChain | ![GitHub Repo stars](https://badgen.net/github/stars/imClumsyPanda/langchain-ChatGLM) |
| [wenda](https://github.com/wenda-LLM/wenda) | Platform supporting multiple LLMs | ![GitHub Repo stars](https://badgen.net/github/stars/wenda-LLM/wenda) |

Sources: [docs/ChatGPT_dev.md:61-71]().

## OpenAI API Alternatives

These services provide alternative APIs to OpenAI's offerings:

| Service | Description | Notes |
|---------|-------------|-------|
| [Claude API](https://docs.anthropic.com/claude/docs/introduction-to-prompt-design) | API from Anthropic, founded by former OpenAI members | Strong competitor to OpenAI |
| [Cohere](https://docs.cohere.com/docs) | Provides cutting-edge language processing APIs | - |
| [AI21](https://docs.ai21.com/) | Offers Jurassic-1 models with 175B parameters | Includes AI21 Studio platform |
| [智谱AI开放平台](https://open.bigmodel.cn/) | Chinese GLM-130B based API | Bilingual Chinese-English model |

Sources: [docs/ChatGPT_dev.md:72-79]().

## API Resources

Third-party and unofficial API resources for accessing various LLMs:

| Resource | Description | GitHub Stars |
|----------|-------------|-------------|
| [gpt4free](https://github.com/xtekky/gpt4free) | Free ChatGPT API alternatives | ![GitHub Repo stars](https://badgen.net/github/stars/xtekky/gpt4free) |
| [gpt4free-ts](https://github.com/xiangsx/gpt4free-ts) | TypeScript version of gpt4free | ![GitHub Repo stars](https://badgen.net/github/stars/xiangsx/gpt4free-ts) |
| [claude-to-chatgpt](https://github.com/jtsang4/claude-to-chatgpt) | Convert Claude API format to ChatGPT API format | ![GitHub Repo stars](https://badgen.net/github/stars/jtsang4/claude-to-chatgpt) |
| [Bard-API](https://github.com/dsdanielpark/Bard-API) | Unofficial Google Bard API wrapper | ![GitHub Repo stars](https://badgen.net/github/stars/dsdanielpark/Bard-API) |
| [claude-in-slack-api](https://github.com/yokonsan/claude-in-slack-api) | Use Claude via Slack API | ![GitHub Repo stars](https://badgen.net/github/stars/yokonsan/claude-in-slack-api) |
| [yiyan-api](https://github.com/zhuweiyou/yiyan-api) | Baidu Wenxin Yiyan web API | ![GitHub Repo stars](https://badgen.net/github/stars/zhuweiyou/yiyan-api) |

Sources: [docs/ChatGPT_dev.md:81-90]().

## One-Click Deployment Resources

Tools and platforms for quickly deploying ChatGPT-powered applications:

| Resource | Description | GitHub Stars |
|----------|-------------|-------------|
| [vercel-labs/ai](https://github.com/vercel-labs/ai) | Build AI applications with React, Svelte, and Vue | ![GitHub Repo stars](https://badgen.net/github/stars/vercel-labs/ai) |
| [ChatGPT-Next-Web](https://github.com/Yidadaa/ChatGPT-Next-Web) | Deploy ChatGPT web UI on Vercel with one click | ![GitHub Repo stars](https://badgen.net/github/stars/Yidadaa/ChatGPT-Next-Web) |
| [ChatGPT-Midjourney](https://github.com/Licoy/ChatGPT-Midjourney) | Own ChatGPT+Midjourney web service with one click | ![GitHub Repo stars](https://badgen.net/github/stars/Licoy/ChatGPT-Midjourney) |
| [novel](https://github.com/steven-tey/novel) | Notion-style editor with AI-powered autocompletions | ![GitHub Repo stars](https://badgen.net/github/stars/steven-tey/novel) |
| [ai-chatbot](https://github.com/vercel-labs/ai-chatbot) | Full-featured, hackable Next.js AI chatbot | ![GitHub Repo stars](https://badgen.net/github/stars/vercel-labs/ai-chatbot) |

Sources: [docs/ChatGPT_dev.md:92-100]().

## ChatGPT Application Architecture

A typical ChatGPT-powered application follows this architecture pattern:

```mermaid
flowchart TD
    User["User"] --> Frontend["Frontend Interface"]
    Frontend --> Backend["Backend API"]
    Backend --> LLMLayer["LLM Integration Layer"]
    
    LLMLayer --> OpenAIAPI["OpenAI API Service"]
    LLMLayer --> VectorDB["Vector Database"]
    
    Documents["Document Source"] --> DataPipeline["Data Processing Pipeline"]
    
    subgraph "Data Processing Pipeline"
        TextExtraction["Text Extraction"] --> TextChunking["Text Chunking"]
        TextChunking --> EmbeddingGeneration["Embedding Generation"]
        EmbeddingGeneration --> VectorStorage["Vector Storage"]
    end
    
    subgraph "Query Pipeline"
        UserQuery["User Query"] --> QueryEmbedding["Query Embedding"]
        QueryEmbedding --> VectorSearch["Vector Search"]
        VectorSearch --> RelevantChunks["Retrieval of Relevant Chunks"]
        RelevantChunks --> PromptConstruction["Prompt Construction with Context"]
        PromptConstruction --> LLMInference["LLM Inference"]
        LLMInference --> Response["Response to User"]
    end
    
    VectorDB --> VectorSearch
    VectorStorage --> VectorDB
    DataPipeline --> VectorStorage
```

Sources: [docs/ChatGPT_dev.md:35-46](). [docs/ChatGPT_dev.md:48-60](). [docs/ChatGPT_dev.md:119-141]().

## Structured Output Tools

Tools for formatting and structuring LLM outputs:

| Tool | Description | GitHub Stars |
|------|-------------|-------------|
| [instructor](https://github.com/jxnl/instructor) | Structured outputs for LLMs as Python objects | ![GitHub Repo stars](https://badgen.net/github/stars/jxnl/instructor) |
| [outlines](https://github.com/outlines-dev/outlines) | Structured text generation from model logits | ![GitHub Repo stars](https://badgen.net/github/stars/outlines-dev/outlines) |

Sources: [docs/ChatGPT_dev.md:102-107]().

## Data Extraction and Processing

Tools for extracting structured data from various document formats:

| Tool | Description | GitHub Stars |
|------|-------------|-------------|
| [MinerU](https://github.com/opendatalab/MinerU) | One-stop data extraction tool for PDF/webpage/e-books | ![GitHub Repo stars](https://badgen.net/github/stars/opendatalab/MinerU) |
| [gptpdf](https://github.com/CosmosShadow/gptpdf) | Using GPT to parse PDF documents | ![GitHub Repo stars](https://badgen.net/github/stars/CosmosShadow/gptpdf) |
| [ragflow](https://github.com/infiniflow/ragflow) | Open-source RAG engine for deep document understanding | ![GitHub Repo stars](https://badgen.net/github/stars/infiniflow/ragflow) |
| [deepdoctection](https://github.com/deepdoctection/deepdoctection) | Repo for Document AI | ![GitHub Repo stars](https://badgen.net/github/stars/deepdoctection/deepdoctection) |
| [360LayoutAnalysis](https://github.com/360AILAB-NLP/360LayoutAnalysis) | Document layout analysis tools by 360 AI Research | ![GitHub Repo stars](https://badgen.net/github/stars/360AILAB-NLP/360LayoutAnalysis) |

Sources: [docs/ChatGPT_dev.md:109-117]().

## Other Development Resources

Additional tools and resources for ChatGPT development:

| Resource | Description | GitHub Stars |
|----------|-------------|-------------|
| [LlamaIndex](https://github.com/jerryjliu/llama_index) | Central interface to connect LLMs with external data | ![GitHub Repo stars](https://img.shields.io/github/stars/jerryjliu/llama_index.svg?style=social) |
| [dspy](https://github.com/stanfordnlp/dspy) | Framework for programming—not prompting—foundation models | ![GitHub Repo stars](https://img.shields.io/github/stars/stanfordnlp/dspy) |
| [llm-numbers](https://github.com/ray-project/llm-numbers) | Numbers every LLM developer should know | ![GitHub Repo stars](https://badgen.net/github/stars/ray-project/llm-numbers) |
| [gptcache](https://github.com/zilliztech/gptcache) | Semantic cache for LLMs | ![GitHub Repo stars](https://badgen.net/github/stars/zilliztech/gptcache) |
| [dify](https://github.com/langgenius/dify) | Platform for creating AI applications | ![GitHub Repo stars](https://badgen.net/github/stars/langgenius/dify) |
| [OpenChat](https://github.com/openchatai/OpenChat) | Run and create custom ChatGPT-like bots | ![GitHub Repo stars](https://badgen.net/github/stars/openchatai/OpenChat) |
| [privateGPT](https://github.com/imartinez/privateGPT) | Local private document assistant based on Llama | ![GitHub Repo stars](https://badgen.net/github/stars/imartinez/privateGPT) |
| [rebuff](https://github.com/woop/rebuff) | Prompt injection detector | ![GitHub Repo stars](https://badgen.net/github/stars/woop/rebuff) |
| [embedchain](https://github.com/embedchain/embedchain) | Framework to create LLM-powered bots over any dataset | ![GitHub Repo stars](https://badgen.net/github/stars/embedchain/embedchain) |
| [LLMStack](https://github.com/trypromptly/LLMStack) | No-code platform to build LLM agents and applications | ![GitHub Repo stars](https://badgen.net/github/stars/trypromptly/LLMStack) |

Sources: [docs/ChatGPT_dev.md:119-141]().

## Development Workflow for ChatGPT Applications

This diagram illustrates the typical workflow for developing applications with ChatGPT:

```mermaid
flowchart LR
    Start["Start Project"] --> DefineUseCase["Define Use Case"]
    DefineUseCase --> ChooseFramework["Choose Framework/Tools"]
    ChooseFramework --> SetupEnv["Setup Development Environment"]
    
    SetupEnv --> ImplementRag["Implement RAG Pipeline"]
    SetupEnv --> ImplementAPI["Implement Direct API Use"]
    
    ImplementRag --> DataExtraction["Extract Data from Sources"]
    DataExtraction --> TextProcessing["Process & Chunk Text"]
    TextProcessing --> GenerateEmbeddings["Generate Embeddings"]
    GenerateEmbeddings --> StoreVectors["Store in Vector Database"]
    StoreVectors --> BuildRetrieval["Build Retrieval System"]
    BuildRetrieval --> OptimizePrompts["Optimize Prompts"]
    
    ImplementAPI --> PromptDesign["Design Effective Prompts"]
    PromptDesign --> APIIntegration["Integrate with API"]
    APIIntegration --> ResponseHandling["Handle API Responses"]
    ResponseHandling --> OptimizePrompts
    
    OptimizePrompts --> BuildFrontend["Build User Interface"]
    BuildFrontend --> TestRefine["Test & Refine"]
    TestRefine --> DeployApplication["Deploy Application"]
    
    classDef phase1 fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef phase2 fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef phase3 fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class Start,DefineUseCase,ChooseFramework,SetupEnv phase1;
    class ImplementRag,ImplementAPI,DataExtraction,TextProcessing,GenerateEmbeddings,StoreVectors,BuildRetrieval,PromptDesign,APIIntegration,ResponseHandling phase2;
    class OptimizePrompts,BuildFrontend,TestRefine,DeployApplication phase3;
```

Sources: [docs/ChatGPT_dev.md:35-46](). [docs/ChatGPT_dev.md:92-100](). [docs/ChatGPT_dev.md:119-141]().

---

# Page: RAG Implementation Guide

# RAG Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/AI_money.md](docs/AI_money.md)
- [docs/ChatGPT_dev.md](docs/ChatGPT_dev.md)
- [docs/LLM_RAG.md](docs/LLM_RAG.md)

</details>



## Purpose and Scope

This guide provides a comprehensive technical overview of implementing Retrieval-Augmented Generation (RAG) systems with Large Language Models (LLMs). It covers the core components, architecture, available frameworks, and best practices for building effective RAG applications. For general ChatGPT development information, see [Development with ChatGPT](#5).

RAG is a technique that enhances LLM outputs by retrieving relevant information from external data sources before generating responses, significantly improving the accuracy, timeliness, and relevance of LLM-generated content.

Sources: [docs/LLM_RAG.md:1-4](), [README.md:48]()

## RAG Architecture Overview

RAG systems combine the power of retrieval-based information access with generative AI capabilities. The core architecture involves several key components working together:

```mermaid
flowchart TD
    subgraph "RAG Architecture"
        User["User Query"] --> Embedding["Query Embedding"]
        Documents["External Documents/Data"] --> DataProcessing["Data Processing"]
        DataProcessing --> Chunking["Chunking"]
        Chunking --> DocumentEmbedding["Document Embedding"]
        DocumentEmbedding --> VectorDB["Vector Database"]
        Embedding --> Retrieval["Retrieval System"]
        VectorDB --> Retrieval
        Retrieval --> Reranking["Reranking (Optional)"]
        Reranking --> Augmentation["Context Augmentation"]
        Augmentation --> LLM["Large Language Model"]
        LLM --> Response["Generated Response"]
    end
```

Sources: [docs/LLM_RAG.md:1-4](), [docs/ChatGPT_dev.md:48-51]()

## Core Components

### 1. Data Processing & Ingestion

The first step in building a RAG system is processing and ingesting documents into a format suitable for retrieval:

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        direction LR
        RawData["Raw Data Sources"] --> Extraction["Data Extraction"]
        Extraction --> Cleaning["Text Cleaning"]
        Cleaning --> Chunking["Text Chunking"]
        Chunking --> Metadata["Metadata Addition"]
        Metadata --> Storage["Prepared for Storage"]
    end
```

#### Supported Document Types
Most RAG frameworks support various document formats:
- PDF, Word (DOCX), PowerPoint (PPTX)
- Excel (XLSX), CSV
- Markdown, Text files
- HTML content, Web pages
- Images (with OCR capabilities)
- Email (EML)

#### Data Extraction Tools
Several tools are available for extracting structured data from various formats:

| Tool | Description | Special Features |
|------|-------------|-----------------|
| MinerU | One-stop data extraction supporting multiple formats | PDF/webpage/e-book extraction |
| gptpdf | Uses GPT-4o's multimodal capabilities to parse PDFs | Visual understanding |
| deepdoctection | Document AI tool | Advanced document processing |
| 360LayoutAnalysis | Document layout analysis | Layout understanding |

Sources: [docs/ChatGPT_dev.md:109-116](), [docs/LLM_RAG.md:9]()

### 2. Embedding Models

Embedding models convert text into numerical vector representations that capture semantic meaning, enabling similarity-based retrieval:

```mermaid
flowchart LR
    subgraph "Embedding Process"
        Text["Text Chunk"] --> EmbeddingModel["Embedding Model"]
        EmbeddingModel --> Vector["Vector Representation"]
        Vector --> VectorStorage["Vector Database Storage"]
    end
```

#### Popular Embedding Models

| Model | Features | Language Support |
|-------|----------|-----------------|
| FlagEmbedding (BGE) | High-performance general vector model | Chinese/English, high usage in Chinese applications |
| BCEmbedding | Bilingual and cross-lingual semantic representation | Chinese/English, developed by Netease Youdao |
| jina-embeddings-v2 | Supports 8192 sequence length | English, based on BERT architecture |

Sources: [docs/LLM_RAG.md:18-25]()

### 3. Vector Databases

Vector databases store and efficiently retrieve embeddings based on similarity:

```mermaid
flowchart TD
    subgraph "Vector Database Functionality"
        Vectors["Document Vectors"] --> IndexingMethods["Indexing Methods"]
        IndexingMethods --> Storage["Vector Storage"]
        UserQuery["User Query Vector"] --> SimilaritySearch["Similarity Search"]
        Storage --> SimilaritySearch
        SimilaritySearch --> RetrievedDocuments["Retrieved Documents"]
    end
```

#### Vector Database Options

| Database | Features | Special Capabilities |
|----------|----------|---------------------|
| PineCone | Cloud-based, specialized for vector data | Free tier available |
| Chroma | Local in-memory vector database | Python/JavaScript integration |
| Qdrant | Local or cloud offering | 1GB free cloud storage |
| Milvus | Open-source, supports multiple data types | Multiple deployment options |
| Weaviate | Combines vector search with structured filtering | Cloud-native, GraphQL interface |
| txtai | All-in-one embeddings database | LLM orchestration capabilities |

Sources: [docs/ChatGPT_dev.md:48-60]()

### 4. Retrieval Systems

The retrieval component finds the most relevant document chunks based on query similarity:

```mermaid
flowchart LR
    subgraph "Retrieval Process"
        Query["User Query"] --> QueryEmbedding["Query Embedding"]
        QueryEmbedding --> VectorSimilarity["Vector Similarity Search"]
        VectorSimilarity --> TopKResults["Top-K Results"]
        TopKResults --> Reranking["Optional Reranking"]
        Reranking --> FinalRetrieved["Final Retrieved Context"]
    end
```

#### Retrieval Methods
- **Dense Retrieval**: Uses embedding similarity (most common)
- **Sparse Retrieval**: Uses keyword matching (BM25, TF-IDF)
- **Hybrid Retrieval**: Combines dense and sparse approaches
- **Multi-step Retrieval**: Uses multiple retrieval stages

Sources: [docs/LLM_RAG.md:3-4](), [docs/ChatGPT_dev.md:50-51]()

### 5. Reranker Models

Rerankers improve retrieval quality by re-scoring initially retrieved documents:

```mermaid
flowchart LR
    subgraph "Reranking Process"
        InitialResults["Initial Retrieved Documents"] --> CrossEncoder["Cross-Encoder Model"]
        CrossEncoder --> RescoreResults["Rescored Documents"]
        RescoreResults --> ReorderedResults["Reordered Final Results"]
    end
```

#### Notable Reranker Models
- **BCEmbedding RerankerModel**: Optimizes semantic search results and semantic relevance ordering
- **FlagEmbedding Reranker**: Provides Chinese/English reranking capabilities

Sources: [docs/LLM_RAG.md:22-24]()

### 6. LLM Integration

The final component connects retrieved context with the LLM:

```mermaid
flowchart LR
    subgraph "LLM Integration"
        Query["User Query"] --> ContextCombining["Context Combining"]
        RetrievedDocs["Retrieved Documents"] --> ContextCombining
        ContextCombining --> PromptCreation["Prompt Engineering"]
        PromptCreation --> LLMInference["LLM Inference"]
        LLMInference --> StructuredResponse["Final Response"]
    end
```

Sources: [docs/ChatGPT_dev.md:50-51]()

## RAG Frameworks

Several open-source frameworks simplify RAG implementation:

```mermaid
flowchart TD
    subgraph "RAG Framework Ecosystem"
        RAGFrameworks["RAG Frameworks"] --> LlamaIndex["LlamaIndex"]
        RAGFrameworks --> LangChain["LangChain"]
        RAGFrameworks --> RagFlow["RagFlow"]
        RAGFrameworks --> FastGPT["FastGPT"]
        RAGFrameworks --> GraphRAG["GraphRAG"]
        RAGFrameworks --> QAnything["QAnything"]
        RAGFrameworks --> Kotaemon["Kotaemon"]
        
        LlamaIndex --> IndexingFeatures["Document Indexing"]
        LangChain --> ChainFeatures["Composable Chains"]
        RagFlow --> DocumentUnderstanding["Deep Document Understanding"]
        FastGPT --> VisualWorkflow["Visual AI Workflow"]
        GraphRAG --> KnowledgeGraph["Knowledge Graph Integration"]
        QAnything --> MultiFormatSupport["Multi-Format Support"]
        Kotaemon --> DocumentChat["Document Chat"]
    end
```

### Framework Comparison

| Framework | Key Features | Best For |
|-----------|-------------|----------|
| LlamaIndex | Central interface to connect LLMs with external data | Data indexing and structured retrieval |
| LangChain | Composable components for LLM applications | Building complex applications with chains |
| RagFlow | Deep document understanding | Complex document processing |
| FastGPT | Visual workflow orchestration | No-code RAG implementation |
| GraphRAG | Graph-based RAG system | Knowledge graph integration |
| QAnything | Supports multiple file formats, offline usage | Local knowledge base systems |
| Kotaemon | Document chat tool | Simpler document Q&A |

Sources: [docs/LLM_RAG.md:5-15](), [docs/ChatGPT_dev.md:39-46]()

## Building a RAG Pipeline

The following diagram illustrates a complete RAG pipeline implementation:

```mermaid
flowchart TD
    subgraph "Complete RAG Pipeline"
        Data["Input Data"] --> DataExtraction["Data Extraction"]
        DataExtraction --> TextChunking["Text Chunking"]
        TextChunking --> EmbeddingGeneration["Embedding Generation"]
        EmbeddingGeneration --> VectorDBStorage["Vector DB Storage"]
        
        UserQuery["User Query"] --> QueryEmbedding["Query Embedding"]
        QueryEmbedding --> Retrieval["Vector Retrieval"]
        VectorDBStorage --> Retrieval
        Retrieval --> RerankedResults["Reranked Results"]
        
        RerankedResults --> PromptConstruction["Prompt Construction"]
        UserQuery --> PromptConstruction
        PromptConstruction --> LLMGeneration["LLM Generation"]
        LLMGeneration --> FinalResponse["Final Response"]
    end
```

### Implementation Steps

1. **Set up environment and dependencies**
   - Install the chosen RAG framework (LangChain, LlamaIndex, etc.)
   - Set up vector database
   - Configure access to an LLM (API-based or local)

2. **Data processing pipeline**
   - Document loading
   - Text extraction and cleaning
   - Chunking (typically 512-1024 tokens per chunk)
   - Metadata enrichment

3. **Embedding and storage**
   - Generate embeddings for document chunks
   - Store vectors in vector database
   - Create efficient indexing

4. **Query processing**
   - Embed user query
   - Retrieve relevant documents
   - Optional: rerank results

5. **LLM augmentation**
   - Construct prompt with retrieved context
   - Submit to LLM
   - Process and return response

Sources: [docs/LLM_RAG.md:3-4](), [docs/ChatGPT_dev.md:50-51]()

## Advanced RAG Techniques

### Structured Output

Tools for generating structured outputs from LLMs:

| Tool | Purpose | Use Case |
|------|---------|----------|
| instructor | Structured outputs for LLMs | Closed-source models, API calls |
| outlines | Structured text generation | Open-source models, local deployment |

Sources: [docs/ChatGPT_dev.md:102-107]()

### RAG with Knowledge Graphs

```mermaid
flowchart TD
    subgraph "Knowledge Graph RAG"
        Data["Source Data"] --> Extraction["Entity Extraction"]
        Extraction --> RelationExtraction["Relation Extraction"]
        RelationExtraction --> KG["Knowledge Graph Construction"]
        
        Query["User Query"] --> EntityRecognition["Entity Recognition"]
        EntityRecognition --> GraphRetrieval["Graph Path Retrieval"]
        KG --> GraphRetrieval
        GraphRetrieval --> StructuredContext["Structured Context"]
        StructuredContext --> LLM["LLM Integration"]
    end
```

Microsoft's GraphRAG integrates knowledge graphs into the RAG workflow, enabling more structured retrieval based on entity relationships.

Sources: [docs/LLM_RAG.md:13]()

## Testing and Evaluation

Comprehensive testing is essential for RAG system quality:

```mermaid
flowchart TD
    subgraph "RAG Evaluation Framework"
        Systems["RAG System"] --> MetricsEval["Metrics Evaluation"]
        MetricsEval --> RetrievalMetrics["Retrieval Metrics"]
        MetricsEval --> GenerationMetrics["Generation Metrics"]
        MetricsEval --> EndToEndMetrics["End-to-End Metrics"]
        
        RetrievalMetrics --> PrecisionRecall["Precision/Recall"]
        RetrievalMetrics --> MRR["Mean Reciprocal Rank"]
        RetrievalMetrics --> MAP["Mean Average Precision"]
        
        GenerationMetrics --> ROUGE["ROUGE Score"]
        GenerationMetrics --> BLEU["BLEU Score"]
        GenerationMetrics --> BERTScore["BERT Score"]
        
        EndToEndMetrics --> FactualConsistency["Factual Consistency"]
        EndToEndMetrics --> AnswerRelevance["Answer Relevance"]
        EndToEndMetrics --> UserSatisfaction["User Satisfaction"]
    end
```

### Evaluation Aspects
- **Retrieval quality**: Are the right documents being retrieved?
- **Response accuracy**: Are responses factually correct?
- **Source attribution**: Can the system properly cite sources?
- **Hallucination reduction**: Does RAG reduce hallucinations compared to base LLM?

Sources: [docs/LLM_RAG.md:3-4]()

## Deployment Considerations

Important factors when deploying RAG systems:

```mermaid
flowchart TD
    subgraph "RAG Deployment Considerations"
        Deployment["Deployment Options"] --> LocalDeploy["Local Deployment"]
        Deployment --> CloudDeploy["Cloud Deployment"]
        Deployment --> HybridDeploy["Hybrid Deployment"]
        
        LocalDeploy --> CPUMemory["CPU/Memory Requirements"]
        LocalDeploy --> GPURequirements["GPU Requirements"]
        
        CloudDeploy --> Costs["API/Hosting Costs"]
        CloudDeploy --> Scalability["Scalability"]
        
        HybridDeploy --> DataPrivacy["Data Privacy"]
        HybridDeploy --> ModelUpdates["Model Updates"]
        
        ModelUpdates --> EmbeddingUpdates["Embedding Model Updates"]
        ModelUpdates --> LLMUpdates["LLM Updates"]
    end
```

### One-click Deployment Options
Several platforms offer simplified deployment:

| Platform | Features | Use Case |
|----------|----------|----------|
| Vercel AI | Build AI applications with React, Svelte, Vue | Web applications |
| ChatGPT-Next-Web | Well-designed ChatGPT web UI | Personal ChatGPT interface |
| Dify | Platform for creating AI applications | Visual RAG builder |

Sources: [docs/ChatGPT_dev.md:92-101](), [docs/ChatGPT_dev.md:129]()

## RAG Implementation Examples

Here are simplified examples of RAG implementations using popular frameworks:

### LangChain Example Workflow

```mermaid
flowchart TD
    subgraph "LangChain RAG Implementation"
        Data["Documents"] --> DocumentLoader["DocumentLoader"]
        DocumentLoader --> TextSplitter["TextSplitter"]
        TextSplitter --> VectorStore["VectorStore"]
        VectorStore --> Retriever["Retriever"]
        Retriever --> Chain["RetrievalQAChain"]
        Chain --> LLM["LLM"]
        Chain --> Output["Response"]
    end
```

### LlamaIndex Example Workflow

```mermaid
flowchart TD
    subgraph "LlamaIndex RAG Implementation"
        Data["Documents"] --> SimpleNodeParser["SimpleNodeParser"]
        SimpleNodeParser --> Nodes["Nodes"]
        Nodes --> VectorStoreIndex["VectorStoreIndex"]
        VectorStoreIndex --> QueryEngine["QueryEngine"]
        QueryEngine --> Response["Response"]
    end
```

Sources: [docs/LLM_RAG.md:8](), [docs/ChatGPT_dev.md:39-46]()

## Resources for Further Learning

- **LangChain tutorials**: Comprehensive guides for building with LangChain
- **ChatGLM with LangChain**: Local knowledge-based Chinese LLM implementation
- **Microsoft Guidance**: Tool for more controlled LLM generation
- **LLM numbers**: Essential metrics every LLM developer should know

Sources: [docs/ChatGPT_dev.md:42-46](), [docs/ChatGPT_dev.md:125]()

## Conclusion

RAG implementation enables more accurate, current, and reliable LLM responses by grounding them in external knowledge. When implemented correctly, RAG systems can dramatically improve the utility of LLMs for domain-specific applications, reduce hallucinations, and provide source attribution for generated content.

The RAG landscape continues to evolve rapidly, with new frameworks, embedding models, and optimization techniques emerging regularly. Staying current with these developments is essential for building state-of-the-art RAG systems.

Sources: [docs/LLM_RAG.md:1-4](), [docs/ChatGPT_dev.md:48-51]()

---

# Page: Large Language Models

# Large Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/LLMs.md](docs/LLMs.md)

</details>



This document provides a comprehensive overview of major Large Language Models (LLMs), focusing on both commercial and open-source options. It covers model architectures, capabilities, key players in the field, and specialized models for different use cases. For detailed information about Chinese LLMs specifically, see [Chinese LLM Resources](#6.1). For guidance on implementing Retrieval-Augmented Generation (RAG) with LLMs, see [RAG Implementation Guide](#5.1).

Sources: [docs/LLMs.md:1-3]()

## Introduction to Large Language Models

Large Language Models (LLMs) are neural network-based systems trained on vast amounts of text data to understand and generate human-like text. While commercial models like OpenAI's ChatGPT are closed-source, this document primarily catalogs open-source alternatives that developers can access, modify, and deploy in their own applications.

LLMs have revolutionized natural language processing by demonstrating emergent capabilities in tasks they weren't explicitly trained for, including:
- Conversational interaction
- Code generation
- Text summarization and translation
- Creative writing
- Knowledge retrieval
- Complex reasoning

Sources: [docs/LLMs.md:3-5]()

## LLM Landscape Overview

```mermaid
graph TD
    subgraph "LLM_Ecosystem"
        LLMs["Large Language Models"]
        
        LLMs --> Commercial["Commercial LLMs"]
        LLMs --> OpenSource["Open Source LLMs"]
        LLMs --> EdgeModels["Edge/Mobile Models"]
        LLMs --> Specialized["Specialized Models"]
        
        Commercial --> OpenAI["OpenAI Models"]
        Commercial --> Claude["Anthropic Claude"]
        Commercial --> Bard["Google Bard/Gemini"]
        
        OpenAI --> GPT4["GPT-4"]
        OpenAI --> GPT35["GPT-3.5"]
        
        OpenSource --> Llama["Meta Llama Models"]
        OpenSource --> Mistral["Mistral Models"]
        OpenSource --> Other_OS["Other Open Source"]
        
        Llama --> Llama2["Llama 2"]
        Llama --> Llama3["Llama 3"]
        Llama --> CodeLlama["CodeLlama"]
        
        Other_OS --> GLM["ChatGLM"]
        Other_OS --> Baichuan["Baichuan Models"]
        Other_OS --> Falcon["Falcon Models"]
        
        EdgeModels --> Gemma["Google Gemma"]
        EdgeModels --> Phi3["Microsoft Phi-3"]
        EdgeModels --> SmolLM["SmolLM"]
        EdgeModels --> Qwen25["Alibaba Qwen2.5"]
        
        Specialized --> Code["Code Models"]
        Specialized --> Math["Math-focused Models"]
        Specialized --> Chinese["Chinese LLMs"]
        Specialized --> Uncensored["Uncensored Models"]
        
        Code --> WizardCoder["WizardCoder"]
        Code --> CodeLlama
        
        Chinese --> BELLE["BELLE"]
        Chinese --> Luotuo["Luotuo"]
        Chinese --> GLM
        Chinese --> Baichuan
    end
```

Sources: [docs/LLMs.md:6-109]()

## Major Open Source LLM Families

This section covers the major open-source LLM families that are extensively documented and supported in the community.

### Meta's Llama Models

The Llama model family from Meta (formerly Facebook) represents one of the most influential open-source LLM initiatives. As of 2024, Meta has restructured its Llama repositories into a comprehensive stack:

| Repository | Purpose | Features |
|------------|---------|----------|
| [llama-models](https://github.com/meta-llama/llama-models) | Core model repository | Base models, tools, licenses |
| [PurpleLlama](https://github.com/meta-llama/PurpleLlama) | Security components | Safety and risk management |
| [llama-toolchain](https://github.com/meta-llama/llama-toolchain) | Development tools | Inference, fine-tuning, safety interfaces |
| [llama-agentic-system](https://github.com/meta-llama/llama-agentic-system) | Agent framework | Building intelligent applications |
| [llama-recipes](https://github.com/meta-llama/llama-recipes) | Community resources | Scripts and integrations |

#### Llama 3

Llama 3, released in March 2024, represents Meta's latest generation of open LLMs with significant capability improvements:

- 128K context window support
- TikToken tokenizer
- Available in 8B and 70B parameter sizes
- Improved reasoning and instruction-following abilities
- Enhanced multilingual capabilities

Sources: [docs/LLMs.md:36-44](), [docs/LLMs.md:62-63]()

#### Llama 2 and CodeLlama

Llama 2 remains widely used as a foundation for fine-tuned domain-specific models:

```mermaid
graph TD
    subgraph "Llama2_Ecosystem"
        Llama2["Llama 2 Base Models"]
        CodeLlama["CodeLlama"]
        
        Llama2 --> Size_7B["7B Parameters"]
        Llama2 --> Size_13B["13B Parameters"]
        Llama2 --> Size_70B["70B Parameters"]
        
        Llama2 --> Vanilla["Base/Pretrained"]
        Llama2 --> Chat["Chat-tuned"]
        
        CodeLlama --> CL_7B["7B Parameters"]
        CodeLlama --> CL_13B["13B Parameters"]
        CodeLlama --> CL_34B["34B Parameters"]
        
        CodeLlama --> Python["Python Specialized"]
        CodeLlama --> Instruct["Instruction-tuned"]
        
        Llama2 --> Community["Community Adaptations"]
        
        Community --> Chinese_Llama["Chinese-LLaMA-Alpaca"]
        Community --> Firefly["Firefly"]
        Community --> LLaMA_Adapter["LLaMA-Adapter"]
    end
```

CodeLlama is specifically optimized for code-related tasks, offering specialized versions for Python programming.

Sources: [docs/LLMs.md:46-56]()

### Mistral Models

Mistral AI has emerged as a significant player in the open-source LLM space with their Mistral-7B model, which offers strong performance relative to its parameter count. The Mistral models are notable for their efficient architecture and strong reasoning capabilities.

Sources: [docs/LLMs.md:11]()

### ChatGLM Models

ChatGLM is a bilingual (Chinese-English) dialogue model series developed by Tsinghua University, with the ChatGLM-6B version being particularly notable for its efficient implementation:

- 6 billion parameters
- Support for English and Chinese
- Quantization support for deployment on consumer-grade GPUs
- As low as 6GB VRAM requirement with INT4 quantization
- C++ implementation available for high-performance inference

Sources: [docs/LLMs.md:19-24]()

### Baichuan Models

Baichuan models are commercially usable open-source LLMs developed by Baichuan Intelligence:

- Available in 7B and 13B parameter sizes
- Trained on approximately 1.2 trillion tokens
- Support for both Chinese and English
- Context window of 4096 tokens
- Strong performance on Chinese and English benchmarks (C-EVAL/MMLU)

Sources: [docs/LLMs.md:30-31]()

## Edge and Mobile Models

A significant trend in LLM development is the creation of smaller, more efficient models designed to run on edge devices and mobile phones with limited computational resources.

| Model | Developer | Sizes | Key Features |
|-------|-----------|-------|-------------|
| Gemma | Google DeepMind | 2B, 7B | Based on Gemini technology, Base and Instruction-tuned versions |
| Phi-3 | Microsoft | 3.8B (mini), 7B (small) | Excellent performance for size, focus on math and reasoning |
| Qwen2.5 | Alibaba | 0.5B to 72B | Multi-scale, multi-language support |
| SmolLM | HuggingFace | 135M, 360M, 1.7B | WebGPU optimized, browser-runnable |
| Danube3 | H2O.ai | 4B | High benchmark performance for size |

These edge models emphasize efficiency and performance-per-parameter, making AI capabilities accessible on resource-constrained devices.

```mermaid
graph TD
    subgraph "Edge_Mobile_Deployment"
        EdgeLLM["Edge/Mobile LLMs"]
        
        EdgeLLM --> DeviceTypes["Target Devices"]
        EdgeLLM --> Optimization["Optimization Techniques"]
        
        DeviceTypes --> Smartphones["Smartphones"]
        DeviceTypes --> Browsers["Web Browsers"]
        DeviceTypes --> IoT["IoT Devices"]
        DeviceTypes --> Laptops["Laptops with Limited GPU"]
        
        Optimization --> Quantization["Quantization"]
        Optimization --> Pruning["Model Pruning"]
        Optimization --> KD["Knowledge Distillation"]
        Optimization --> Streaming["Token Streaming"]
        
        Models["Key Models"] --> EdgeLLM
        
        Models --> Gemma["Google Gemma"]
        Models --> Phi3["Microsoft Phi-3"]
        Models --> SmolLM["HF SmolLM"]
        Models --> Qwen["Alibaba Qwen2.5"]
        Models --> MLCLLM["MLC LLM Framework"]
    end
```

Sources: [docs/LLMs.md:58-67]()

## Specialized LLMs

### Code-Oriented Models

Several LLMs are specifically optimized for code generation and understanding:

- **CodeLlama**: Meta's code-specialized variant of Llama, available in 7B, 13B, and 34B parameter sizes with Python-specialized versions
- **WizardCoder**: Built on the WizardLM technology but specifically fine-tuned for code generation
- **StarCoder/CodeGen**: Models trained primarily on code repositories

These models generally perform better on programming tasks than general-purpose LLMs of similar size.

Sources: [docs/LLMs.md:13-51]()

### Uncensored Models

Some models are designed to be uncensored alternatives that don't implement the same content restrictions as mainstream commercial models:

- **Dolphin series**: Based on Microsoft's Orca paper, available in various base model variants including dolphin-2.5-mixtral-8x7b
- **FreedomGPT**: Locally runnable GPT with minimal restrictions, based on Alpaca Lora model

These models are intended for research and applications requiring fewer content restrictions, though users should apply their own ethical guidelines.

Sources: [docs/LLMs.md:70-74]()

## LLM Training and Fine-tuning

The awesome-chatgpt-zh repository documents several key frameworks and tools for training and fine-tuning LLMs:

| Tool | Purpose | Key Features |
|------|---------|-------------|
| [transformers](https://github.com/huggingface/transformers) | Fundamental model library | Support for PyTorch, TensorFlow, JAX |
| [peft](https://github.com/huggingface/peft) | Parameter-Efficient Fine-Tuning | LoRA, QLoRA, and other PEFT methods |
| [ChatGLM-Efficient-Tuning](https://github.com/hiyouga/ChatGLM-Efficient-Tuning) | ChatGLM fine-tuning | PEFT for ChatGLM models |
| [LLaMA-Efficient-Tuning](https://github.com/hiyouga/LLaMA-Efficient-Tuning) | Llama fine-tuning | PT+SFT+RLHF with QLoRA |
| [OpenLLM](https://github.com/bentoml/OpenLLM) | Production deployment | Fine-tune, serve, deploy, and monitor |
| [MLC LLM](https://github.com/mlc-ai/mlc-llm) | Hardware-native deployment | Native model compilation for various devices |

### Fine-Tuning Techniques

```mermaid
flowchart TD
    subgraph "LLM_Training_Finetuning"
        LLM["Base Pretrained LLM"]
        
        LLM --> FT_Types["Fine-tuning Types"]
        
        FT_Types --> Full["Full Fine-tuning"]
        FT_Types --> PEFT["Parameter-Efficient Fine-Tuning"]
        
        PEFT --> LoRA["Low-Rank Adaptation (LoRA)"]
        PEFT --> QLoRA["Quantized LoRA (QLoRA)"]
        PEFT --> Prefix["Prefix Tuning"]
        PEFT --> Prompt["Prompt Tuning"]
        
        FT_Types --> Methods["Training Methods"]
        
        Methods --> SFT["Supervised Fine-Tuning"]
        Methods --> RLHF["Reinforcement Learning from Human Feedback"]
        Methods --> DPO["Direct Preference Optimization"]
        
        LLM --> Data["Training Data"]
        
        Data --> Instructions["Instruction Datasets"]
        Data --> Conversations["Conversation Datasets"]
        Data --> Domain["Domain-Specific Data"]
        
        Instructions --> COIG["COIG (Chinese Open Instruction)"]
        Instructions --> Alpaca["Alpaca Dataset"]
    end
```

The diagram above shows the relationship between different fine-tuning methods highlighted in the repository. Parameter-Efficient Fine-Tuning (PEFT) techniques like LoRA and QLoRA are particularly emphasized as they allow tuning LLMs with limited computational resources.

Sources: [docs/LLMs.md:76-88]()

## LLM Resources and Lists

The repository provides links to several comprehensive lists and collections of LLMs:

- [awesome-totally-open-chatgpt](https://github.com/nichtdax/awesome-totally-open-chatgpt): Collection of open-source LLMs
- [Open LLMs](https://github.com/eugeneyan/open-llms): Commercially usable open models
- [Awesome-LLM](https://github.com/Hannibal046/Awesome-LLM): Papers, frameworks, and tools related to LLMs
- [awesome-decentralized-llm](https://github.com/imaurer/awesome-decentralized-llm): Models that can run locally
- [LLMs-In-China](https://github.com/wgwang/LLMs-In-China): Chinese large models

These curated lists can help users find specific LLMs for their use cases beyond what's directly documented in the repository.

Sources: [docs/LLMs.md:93-108]()

## Conclusion

The LLM landscape continues to evolve rapidly, with models becoming more capable while simultaneously becoming more efficient and accessible. The awesome-chatgpt-zh repository aims to track these developments with a particular focus on open-source models and tools that enable developers to build their own AI applications without depending on commercial APIs.

As model sizes range from a few hundred million to hundreds of billions of parameters, users can select appropriate models based on their computational resources, specific needs for capabilities, and domain requirements.

Sources: [docs/LLMs.md:3-109]()

---

# Page: Chinese LLM Resources

# Chinese LLM Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/LLMs.md](docs/LLMs.md)
- [docs/imgs/chat_xunfeixinhuo.jpg](docs/imgs/chat_xunfeixinhuo.jpg)
- [imgs/chat_xunfeixinhuo.jpg](imgs/chat_xunfeixinhuo.jpg)

</details>



This document provides a comprehensive overview of large language models (LLMs) specifically focused on Chinese language capabilities, including models developed primarily for Chinese and multilingual models with strong Chinese support. For information about LLMs in general, see [Large Language Models](#6).

## Purpose and Scope

This wiki catalogs open-source Chinese LLMs, their technical specifications, training resources, and deployment considerations. The focus is on models that either:
- Are specifically designed and optimized for Chinese language processing
- Offer exceptional Chinese language capabilities alongside other languages
- Provide adaptation methods for enhancing Chinese capabilities in existing models

## Chinese LLM Landscape Overview

```mermaid
flowchart TD
    subgraph "Chinese LLM Ecosystem"
        ChineseLLMs["Chinese LLMs"] --> AcademicModels["Academic Models"]
        ChineseLLMs --> CommercialModels["Commercial Models"]
        ChineseLLMs --> HybridModels["Hybrid Open/Commercial"]
        
        AcademicModels --> ChatGLM["ChatGLM Series"]
        
        CommercialModels --> Baidu["Baidu Models"]
        CommercialModels --> Alibaba["Alibaba Qwen2.5"]
        CommercialModels --> Tencent["Tencent Models"]
        
        HybridModels --> Baichuan["Baichuan Series"]
        HybridModels --> BELLE["BELLE"]
        
        ChineseLLMs --> Adaptations["Adaptations of\nWestern Models"]
        Adaptations --> ChineseLLaMA["Chinese-LLaMA"]
        Adaptations --> Luotuo["Luotuo (骆驼)"]
    end
```

Sources: [docs/LLMs.md:19-24](), [docs/LLMs.md:30-31](), [docs/LLMs.md:14](), [docs/LLMs.md:21](), [docs/LLMs.md:33]()

The Chinese LLM ecosystem features models from academic institutions (like Tsinghua's ChatGLM series), commercial entities (Alibaba's Qwen), and hybrid open/commercial models (Baichuan series). Additionally, there are numerous projects adapting global models for Chinese language use.

## Key Chinese LLM Models

### ChatGLM Series

ChatGLM, developed by Tsinghua University (THUDM), represents one of the most significant open-source Chinese LLM projects, optimized for both Chinese and English dialogue applications.

```mermaid
graph TD
    subgraph "ChatGLM_Series"
        GLM130B["GLM-130B"] --> ChatGLM6B["ChatGLM-6B"]
        ChatGLM6B --> ChatGLM2["ChatGLM2-6B"]
    end
    
    GLM130B --> |"Base Architecture"| GLMArchitecture["General Language Model (GLM)"]
    ChatGLM6B --> |"C++ Implementation"| CPPIMP["chatglm.cpp"]
    
    subgraph "ChatGLM6B_Technical_Specs"
        TechSpecs["Technical Specifications"]
        TechSpecs --> Params["6B Parameters"]
        TechSpecs --> Training["~1T Tokens Training"]
        TechSpecs --> Quantization["INT4 Quantization (6GB VRAM)"]
        TechSpecs --> Context["Context Window: 2048"]
        TechSpecs --> Bilingual["Chinese/English Bilingual"]
    end
```

Sources: [docs/LLMs.md:19-20](), [docs/LLMs.md:23-24]()

ChatGLM-6B features 6 billion parameters and has been trained on approximately 1 trillion bilingual tokens. A key technical advantage is its efficient implementation - it can run on consumer-grade hardware through model quantization techniques, requiring as little as 6GB of VRAM at INT4 quantization level. The `chatglm.cpp` project provides a C++ implementation for even more efficient inference.

### Baichuan Series

```mermaid
graph TD
    subgraph "Baichuan_Model_Series"
        Baichuan7B["Baichuan-7B"] --> Baichuan13B["Baichuan-13B"]
    end
    
    subgraph "Baichuan7B_Technical_Specs"
        B7Specs["Technical Specifications"]
        B7Specs --> B7Params["7B Parameters"]
        B7Specs --> B7Training["1.2 Trillion Tokens"]
        B7Specs --> B7Context["Context Window: 4096"]
        B7Specs --> B7Lang["Chinese/English Bilingual"]
        B7Specs --> B7Bench["State-of-art C-EVAL/MMLU Performance"]
    end
    
    subgraph "Baichuan13B_Technical_Specs"
        B13Specs["Technical Specifications"]
        B13Specs --> B13Params["13B Parameters"]
        B13Specs --> B13Lang["Enhanced Bilingual Capabilities"]
    end
```

Sources: [docs/LLMs.md:30-31]()

Baichuan-7B is a commercially usable 7 billion parameter model trained on approximately 1.2 trillion tokens. It supports both Chinese and English with a context window of 4096 tokens. According to its developers, it achieves state-of-the-art performance for 7B models on standard Chinese and English benchmarks (C-EVAL/MMLU).

The Baichuan-13B model expands on these capabilities with increased parameter count (13B) and enhanced bilingual capabilities.

### Other Notable Chinese Models

| Model | Developer | Parameters | Key Technical Features | License |
|-------|-----------|------------|--------------|----------------|
| BELLE | Lianjia Tech | 7B | Fine-tuned on 34B Chinese character corpus; Based on LLaMA+Alpaca | Check license |
| Luotuo (骆驼) | LC1332 | Various | LoRA-tuned LLaMA with Chinese instruction-following | Open source |
| Chinese-LLaMA-Alpaca | ymcui | Various | Chinese token adaptation of LLaMA with instruction tuning | Open source |
| Qwen2.5 | Alibaba Cloud | 0.5B-72B | Multiple scale variants; Base and Chat versions; 32K context window | Commercial OK |

Sources: [docs/LLMs.md:14](), [docs/LLMs.md:21](), [docs/LLMs.md:33](), [docs/LLMs.md:66]()

## Chinese LLM Training Resources

### Training Data: COIG Dataset

COIG (Chinese Open Instruction Generalist) is a critical resource for fine-tuning LLMs for Chinese language capabilities:

```mermaid
graph TD
    subgraph "Chinese_LLM_Training_Pipeline"
        BaseModel["Base LLM Model"] --> FinetuningData["Fine-tuning Data"]
        FinetuningData --> TrainingMethods["Training Methods"]
        TrainingMethods --> ChineseLLM["Chinese-Optimized LLM"]
        
        FinetuningData --> |"Key Resource"| COIG["COIG Dataset (Chinese Open Instruction Generalist)"]
        TrainingMethods --> PEFT["PEFT Methods (LoRA, QLoRA)"]
        TrainingMethods --> Frameworks["Fine-tuning Frameworks"]
    end
    
    Frameworks --> EffTuning["ChatGLM/LLaMA-Efficient-Tuning"]
    Frameworks --> Firefly["Firefly (流萤)"]
```

Sources: [docs/LLMs.md:86](), [docs/LLMs.md:84-85](), [docs/LLMs.md:54]()

COIG provides diverse Chinese instruction data specifically designed for fine-tuning general LLMs to better understand and generate Chinese content, focusing on creating models that are both helpful and safe.

### Fine-Tuning Frameworks for Chinese LLMs

Several specialized frameworks facilitate efficient fine-tuning of LLMs for Chinese language applications:

1. **ChatGLM-Efficient-Tuning**: Parameter-Efficient Fine-Tuning (PEFT) implementation specifically for ChatGLM models
2. **LLaMA-Efficient-Tuning**: Supports multiple base models (LLaMA, BLOOM, Baichuan) with various PEFT techniques:
   - LoRA (Low-Rank Adaptation)
   - QLoRA (Quantized Low-Rank Adaptation)
   - Supports multiple training modes: PT+SFT+RLHF
3. **Firefly (流萤)**: Chinese dialogue model fine-tuning framework supporting:
   - Multiple base models: Llama2, Qwen, Baichuan, ChatGLM2, InternLM, Ziya, Bloom
   - Whole-parameter and PEFT methods

Sources: [docs/LLMs.md:84-85](), [docs/LLMs.md:54]()

## Technical Specifications Comparison

The following table compares key metrics for major Chinese LLMs:

| Model | Parameters | Context Window | Training Data | Quantization Options | Hardware Requirements | 
|-------|------------|----------------|---------------|----------------------|----------------------|
| ChatGLM-6B | 6B | 2048 | ~1T tokens | FP16, INT8, INT4 | 6GB VRAM (INT4) |
| Baichuan-7B | 7B | 4096 | 1.2T tokens | FP16, INT8 | 16GB VRAM (FP16) |
| Baichuan-13B | 13B | 4096 | >1.4T tokens | FP16, INT8 | 28GB VRAM (FP16) |
| Qwen2.5 | 0.5B-72B | 32K | Undisclosed | Various | Varies by size |

Sources: [docs/LLMs.md:23-24](), [docs/LLMs.md:30-31](), [docs/LLMs.md:66]()

## Deployment and Adaptation Techniques

### Model Quantization

Chinese LLMs benefit from the same quantization techniques as other LLMs to reduce inference hardware requirements:

- ChatGLM-6B can run with as little as 6GB VRAM using INT4 quantization
- Dedicated C++ implementations (`chatglm.cpp`) provide further optimized inference
- Edge-optimized variants like Qwen2.5's smaller versions (0.5B, 1.8B) specifically target mobile deployments

### Adaptation Methods for Global Models

```mermaid
flowchart TD
    subgraph "Global_to_Chinese_Adaptation_Methods"
        GlobalModels["Global Base Models (LLaMA, etc.)"] --> AdaptationMethods["Adaptation Methods"]
        
        AdaptationMethods --> TokenizerAdapt["Tokenizer Adaptation"]
        AdaptationMethods --> Finetuning["Chinese Data Fine-tuning"]
        AdaptationMethods --> LoRA["LoRA Parameter-Efficient Adaptation"]
        
        TokenizerAdapt --> ChineseTokens["Chinese Token Expansion"]
        Finetuning --> COIGDataset["COIG Dataset Training"]
        LoRA --> ChineseLLaMA["Chinese-LLaMA Implementation"]
        LoRA --> Luotuo["Luotuo (骆驼) Adaptation"]
    end
```

Sources: [docs/LLMs.md:24](), [docs/LLMs.md:86](), [docs/LLMs.md:33](), [docs/LLMs.md:21]()

Several projects focus on efficiently adapting global foundation models for Chinese language use:

1. **Tokenizer Adaptation**: Expanding tokenizers with Chinese characters/tokens to improve efficiency
2. **Chinese Data Fine-tuning**: Using Chinese corpora like COIG to enhance Chinese understanding
3. **Parameter-Efficient Methods**: Using techniques like LoRA to adapt models with minimal parameter changes

Projects like Chinese-LLaMA-Alpaca and Luotuo demonstrate these approaches, creating effective Chinese LLMs from global foundation models like LLaMA with relatively modest computational resources.

## Edge and Mobile Deployment

For resource-constrained environments, several Chinese LLMs are specifically optimized for edge deployment:

| Model | Parameters | Key Technical Features | Target Devices |
|-------|------------|------------------------|---------------|
| Qwen2.5 | 0.5B, 1.8B, 4B | Multiple quantization options | Mobile devices, edge computing |
| ChatGLM-6B (INT4) | 6B | Extreme quantization | GPUs with 6GB+ VRAM |
| Baichuan (4-bit) | 7B | 4-bit quantization | Consumer GPUs |

Sources: [docs/LLMs.md:58-67]()

## Additional Resources

Several community-driven resources provide further information on Chinese LLMs:

- **LLMs-In-China**: GitHub repository cataloging Chinese LLM developments [docs/LLMs.md:108]()
- **Visual-OpenLLM**: Tools integrating visual capabilities with Chinese LLMs like ChatGLM [docs/LLMs.md:109]()
- **FindTheChatGPTer**: Collection of open-source alternatives to ChatGPT, including Chinese models [docs/LLMs.md:99]()

## Model Performance Benchmarks

```mermaid
graph LR
    subgraph "Chinese_LLM_Evaluation_Benchmarks"
        Benchmarks["Evaluation Benchmarks"] --- CEVAL["C-EVAL (Chinese)"]
        Benchmarks --- MMLU["MMLU (English)"]
        Benchmarks --- CMMLU["CMMLU (Chinese)"]
        
        CEVAL --- Models["Model Performance"]
        MMLU --- Models
        CMMLU --- Models
        
        Models --- ChatGLM["ChatGLM-6B"]
        Models --- Baichuan7B["Baichuan-7B"]
        Models --- Baichuan13B["Baichuan-13B"]
        Models --- Qwen["Qwen2.5 Series"]
    end
```

Sources: [docs/LLMs.md:30]()

Chinese LLMs are typically evaluated on both Chinese-specific benchmarks (C-EVAL, CMMLU) and standard English benchmarks (MMLU) to assess their bilingual capabilities. The Baichuan documentation specifically mentions strong performance on C-EVAL/MMLU benchmarks for its size class.

---

# Page: Advanced AI Technologies

# Advanced AI Technologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AGI.md](docs/AGI.md)
- [imgs/ai_functions.jpg](imgs/ai_functions.jpg)
- [imgs/babyagi.jpg](imgs/babyagi.jpg)
- [imgs/chatgpt_engshell.mp4](imgs/chatgpt_engshell.mp4)

</details>



## Purpose and Scope

This document explores cutting-edge AI technologies that extend beyond standard Large Language Model (LLM) applications. It focuses on autonomous AI agents, multimodal systems, and projects approaching Artificial General Intelligence (AGI) capabilities. These technologies represent the frontier of AI research and development, demonstrating more general and flexible intelligence capabilities.

For specific information about OpenAI's Sora text-to-video model, see [Sora Documentation](#7.1). For more comprehensive resources on Artificial General Intelligence research, see [AGI Resources](#7.2).

Sources: [docs/AGI.md:1-10]()

## Advanced AI Technologies Ecosystem

The following diagram illustrates the relationships between different advanced AI technologies covered in this repository:

```mermaid
graph TD
    AdvancedAI["Advanced AI Technologies"] --> AGIResearch["AGI Research"]
    AdvancedAI --> AutoAgents["Autonomous Agents"]
    AdvancedAI --> MultimodalSystems["Multimodal Systems"]
    AdvancedAI --> LocalSolutions["Local AGI Solutions"]
    
    AGIResearch --> AwesomeAGI["EmbraceAGI/Awesome-AGI"]
    
    AutoAgents --> AutoGPT["Significant-Gravitas/Auto-GPT"]
    AutoAgents --> BabyAGI["yoheinakajima/babyagi"]
    AutoAgents --> AgentGPT["reworkd/AgentGPT"]
    
    MultimodalSystems --> HuggingGPT["microsoft/JARVIS"]
    MultimodalSystems --> MiniGPT4["Vision-CAIR/MiniGPT-4"]
    
    AutoGPT --> AutoGPT_Plugins["Auto-GPT-Plugins"]
    AutoGPT --> AutoGPT_GUI["AutoGPT-GUI"]
    AutoGPT --> AutoGPTjs["AutoGPT.js"]
    
    LocalSolutions --> LocalAGI["EmbraceAGI/LocalAGI"]
    LocalSolutions --> FreeAutoGPT["Free-AUTO-GPT-with-NO-API"]
```

Sources: [docs/AGI.md:1-88]()

## Artificial General Intelligence (AGI) Overview

Artificial General Intelligence refers to AI systems that can understand, learn, and apply knowledge across a wide range of tasks at a human-like level. While current AI systems haven't yet achieved true AGI, several projects are pushing the boundaries toward more general intelligence capabilities.

The [Awesome-AGI](https://github.com/EmbraceAGI/Awesome-AGI) repository provides a continuously updated curated collection of AGI resources.

Sources: [docs/AGI.md:11-12]()

## Autonomous AI Agents

Autonomous AI agents are systems that can operate independently to achieve specific goals with minimal human intervention. These agents typically combine LLMs with memory systems, planning capabilities, and tool usage to perform complex tasks.

### Auto-GPT

[Auto-GPT](https://github.com/Significant-Gravitas/Auto-GPT) is an experimental open-source project that aims to make GPT-4 fully autonomous. It gives the LLM "memory" and a "body" to execute actions in the real world, allowing it to:

- Formulate plans based on given objectives
- Execute those plans independently
- Access the internet for information
- Manage both long-term and short-term memory
- Generate text using GPT-4
- Store files and generate summaries using GPT-3.5

Auto-GPT has practical applications in market analysis, trading strategy development, customer service, marketing, and other tasks requiring continuous updates.

**Online experience:** Available at [cognosys.ai](https://www.cognosys.ai/) (currently free)

Sources: [docs/AGI.md:14-23]()

### Auto-GPT Architecture

```mermaid
graph TD
    UserPrompt["User Prompt"] --> CommandProcessor["Command Processor"]
    CommandProcessor --> AIFunctions["AI Functions"]
    
    AIFunctions --> GoalSystem["Goal System"]
    GoalSystem --> TaskCreation["Task Creation"]
    GoalSystem --> MemorySystem["Memory System"]
    
    MemorySystem --> LocalStorage["Local Storage"]
    MemorySystem --> VectorDB["Vector Database (Pinecone)"]
    
    TaskCreation --> ExecutionLoop["Execution Loop"]
    ExecutionLoop --> ToolExecution["Tool Execution"]
    
    ToolExecution --> WebBrowsing["Web Browsing"]
    ToolExecution --> FileOps["File Operations"]
    ToolExecution --> CodeExecution["Code Execution"]
    
    ExecutionLoop --> GPT4["GPT-4 API"]
    GPT4 --> ResponseAnalysis["Response Analysis"]
    ResponseAnalysis --> ExecutionLoop
    
    ResponseAnalysis --> UserFeedback["User Feedback"]
```

Sources: [docs/AGI.md:14-21]()

### BabyAGI

[BabyAGI](https://github.com/yoheinakajima/babyagi) is an intelligent task management and solving system that combines OpenAI GPT-4 and Pinecone vector search engine. Starting with an initial task, BabyAGI:

1. Uses GPT-4 to generate solutions and new tasks
2. Stores solutions in Pinecone for retrieval
3. Manages and prioritizes tasks automatically

**Online experience:** Available at [godmode.space](https://godmode.space/)

Sources: [docs/AGI.md:49-58]()

## Multimodal AI Systems

Multimodal AI systems can process and generate content across different modalities (text, images, audio, etc.). These systems represent a significant advancement toward more general AI capabilities.

### HuggingGPT

[HuggingGPT](https://github.com/microsoft/JARVIS) is a Microsoft project that uses large language models as controllers to manage other AI models for solving complex tasks across different modalities.

The workflow consists of four main steps:

1. **Task Planning:** ChatGPT parses user requirements into a task list and determines execution order and dependencies
2. **Model Selection:** ChatGPT selects appropriate expert models from HuggingFace based on their descriptions
3. **Task Execution:** Selected expert models execute assigned tasks according to the determined order and dependencies
4. **Response Generation:** ChatGPT summarizes execution logs and results to provide the final output

This architecture allows language to serve as a universal interface for coordinating various AI capabilities.

Sources: [docs/AGI.md:25-48]()

### HuggingGPT Workflow

```mermaid
sequenceDiagram
    participant User
    participant LLMController as "LLM Controller (ChatGPT)"
    participant TaskPlanner as "Task Planning Module"
    participant ModelSelector as "Model Selection Module"
    participant ModelRegistry as "HuggingFace Model Registry"
    participant TaskExecutor as "Task Execution Engine"
    
    User->>LLMController: Input request
    LLMController->>TaskPlanner: Parse request
    TaskPlanner->>LLMController: Task list with dependencies
    LLMController->>ModelSelector: Select models for tasks
    ModelSelector->>ModelRegistry: Query available models
    ModelRegistry-->>ModelSelector: Model descriptions
    ModelSelector-->>LLMController: Selected models
    LLMController->>TaskExecutor: Tasks with assigned models
    TaskExecutor->>ModelRegistry: Execute models
    ModelRegistry-->>TaskExecutor: Execution results
    TaskExecutor-->>LLMController: Task outputs
    LLMController->>User: Final response
```

Sources: [docs/AGI.md:25-48]()

### MiniGPT-4

[MiniGPT-4](https://github.com/Vision-CAIR/MiniGPT-4) is a project that recreates GPT-4's multimodal capabilities using open-source components:

1. LLaMA for natural language processing
2. Open-source computer vision models like Timm and DeiT for image understanding

This project demonstrates the power of combining existing open-source models to achieve capabilities similar to proprietary systems.

Sources: [docs/AGI.md:59-67]()

### MiniGPT-4 Architecture

```mermaid
graph TB
    Input["Input (Text/Image)"] --> VisEnc["Visual Encoder (e.g., DeiT)"]
    Input --> TextEnc["Text Encoder"]
    
    VisEnc --> FeatureFusion["Feature Fusion Layer"]
    TextEnc --> FeatureFusion
    
    FeatureFusion --> LLaMAModel["LLaMA Language Model"]
    
    LLaMAModel --> Output["Generated Response"]
```

Sources: [docs/AGI.md:59-67]()

## Local and Free AGI Solutions

### Free-AUTO-GPT-with-NO-API

[Free-AUTO-GPT-with-NO-API](https://github.com/IntelligenzaArtificiale/Free-AUTO-GPT-with-NO-API) offers a simple version of Auto-GPT that doesn't rely on paid OpenAI APIs, making it more accessible. It can use:

- ChatGPT through browser cookies
- Hugging Face chat models
- Other open-source alternatives

This allows running autonomous agents like Auto-GPT, BabyAGI, and AgentGPT without expensive API costs.

Sources: [docs/AGI.md:84]()

### LocalAGI

[LocalAGI](https://github.com/EmbraceAGI/LocalAGI) enables running AGI applications locally using open-source language models like LLaMA and ChatGLM. This approach offers privacy benefits and eliminates API costs, though it requires more computational resources locally.

Sources: [docs/AGI.md:88]()

## Other AGI Projects

The following table lists additional noteworthy AGI projects:

| Project | GitHub | Description |
|---------|--------|-------------|
| AgentGPT | [reworkd/AgentGPT](https://github.com/reworkd/AgentGPT) | Assemble, configure, and deploy autonomous AI Agents in your browser |
| AI-legion | [eumemic/ai-legion](https://github.com/eumemic/ai-legion) | An LLM-powered autonomous agent platform |
| MicroGPT | [muellerberndt/micro-gpt](https://github.com/muellerberndt/micro-gpt) | A minimal generic autonomous agent based on GPT3.5/4 |
| Agent-LLM | [Josh-XT/Agent-LLM](https://github.com/Josh-XT/Agent-LLM) | AI Instruction management with adaptive memory and a versatile plugin system |
| OpenAGI | [agiresearch/OpenAGI](https://github.com/agiresearch/OpenAGI) | When LLM (Large Language Models) Meets Domain Experts |
| opencog | [opencog/opencog](https://github.com/opencog/opencog) | A framework for integrated Artificial Intelligence & AGI |
| big-agi | [enricoros/big-agi](https://github.com/enricoros/big-agi) | Personal AI application powered by GPT-4 and beyond |

Sources: [docs/AGI.md:69-88]()

## Applications and Future Directions

Advanced AI technologies enable various applications:

- **Autonomous task completion** – from writing code to creating content
- **Market analysis and trading strategy development**
- **Customer service and support automation**
- **Creative content generation** across multiple modalities
- **Research and data analysis**
- **Software development assistance**

The field is rapidly evolving with promising directions including:

- Enhanced reasoning capabilities
- Better tool use and external system integration
- Improved multimodal understanding
- More efficient and safer architectures

Sources: [docs/AGI.md:1-88]()

---

# Page: Sora Documentation

# Sora Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Sora.md](docs/Sora.md)

</details>



## Purpose and Scope

This document provides technical documentation for OpenAI's Sora text-to-video model and its surrounding ecosystem. It covers the model's capabilities, technical aspects, available tools, and resources for working with Sora. For information about other advanced AI technologies beyond Sora, see [Advanced AI Technologies](#7), and for AGI-related resources, see [AGI Resources](#7.2).

Sources: [docs/Sora.md:1-4]()

## Sora Overview

Sora is OpenAI's text-to-video generative AI model capable of creating realistic and imaginative scenes from text instructions. Released in February 2024, Sora can generate videos up to 60 seconds long, maintaining visual quality, consistent characters, and accurate physics. The model interprets natural language prompts to generate high-definition video content that follows the specified parameters.

### Positioning in AI Landscape

```mermaid
graph TD
    subgraph "OpenAI Models"
        TextModels["Text Models (GPT Family)"]
        ImageModels["Image Models (DALL-E Family)"]
        Sora["Sora (Text-to-Video)"]
    end
    
    subgraph "Video Generation Ecosystem"
        Sora --> SoraWebui["SoraWebui (Open-source client)"]
        Sora --> Applications["Commercial Applications"]
        Sora --> Integration["API Integrations"]
    end
    
    subgraph "AI Model Types"
        LLMs["Large Language Models"] --> TextModels
        T2I["Text-to-Image Models"] --> ImageModels
        T2V["Text-to-Video Models"] --> Sora
        T2V --> Competitors["Competitor Models"]
    end
```

Sources: [docs/Sora.md:1-12]()

## Technical Implementation

Sora is built on a diffusion-based architecture that processes text prompts and generates corresponding video outputs. While detailed technical specifications are limited in the repository, the model represents a breakthrough in spatiotemporal consistency for video generation.

### Text-to-Video Generation Process

```mermaid
flowchart LR
    subgraph "Input Processing"
        TextPrompt["Text Prompt"] --> Tokenization["Tokenization"]
        Tokenization --> PromptEmbedding["Prompt Embedding"]
    end
    
    subgraph "Video Generation"
        PromptEmbedding --> DiffusionModel["Diffusion Model"]
        DiffusionModel --> FrameGeneration["Frame Generation"]
        FrameGeneration --> TemporalConsistency["Temporal Consistency"]
        TemporalConsistency --> FinalVideo["Final Video Output"]
    end
    
    subgraph "SoraWebui Process"
        UserInput["User Input"] --> APIRequest["API Request"]
        APIRequest --> SoraBackend["Sora Backend Processing"]
        SoraBackend --> VideoRendering["Video Rendering"]
        VideoRendering --> UserInterface["User Interface Display"]
    end
```

Sources: [docs/Sora.md:1-12]()

## Sora Ecosystem

### SoraWebui

SoraWebui is an open-source web client for OpenAI's Sora model that allows users to generate videos from text prompts using a user-friendly interface. It serves as a frontend to the Sora API, making the text-to-video generation capabilities accessible to users without requiring technical knowledge of API integration.

| Feature | Description |
|---------|-------------|
| Web Interface | Browser-based UI for text prompt input |
| OpenAI Integration | Connects to OpenAI's Sora model API |
| Video Generation | Creates videos based on text descriptions |
| Output Management | Allows downloading and sharing of generated videos |

Sources: [docs/Sora.md:6-10]()

### SoraWebui Architecture

```mermaid
graph TD
    subgraph "SoraWebui System"
        Frontend["Frontend UI"]
        APILayer["API Integration Layer"]
        AuthModule["Authentication Module"]
        VideoProcessor["Video Processing Module"]
    end
    
    subgraph "User Interaction"
        User["User"] --> Frontend
        Frontend --> PromptInput["Prompt Input"]
        PromptInput --> APILayer
    end
    
    subgraph "Backend Processing"
        APILayer --> OpenAIAPI["OpenAI Sora API"]
        OpenAIAPI --> VideoProcessor
        VideoProcessor --> OutputDisplay["Output Display"]
        OutputDisplay --> Frontend
    end
    
    subgraph "Authentication Flow"
        User --> AuthModule
        AuthModule --> APILayer
    end
```

Sources: [docs/Sora.md:9-10]()

## Current Limitations and Capabilities

Based on the available information, Sora demonstrates advanced capabilities in video generation but may have limitations in certain complex scenarios. The model is designed to understand and generate content based on text prompts, but the specific limitations are not fully documented in the repository.

| Capability | Description |
|------------|-------------|
| Video Duration | Up to 60 seconds |
| Resolution | High-definition video output |
| Content Types | Realistic scenes, imaginative scenarios, animations |
| Physics Simulation | Maintains physical consistency in generated videos |
| Character Consistency | Preserves character appearance throughout video |

Sources: [docs/Sora.md:1-12]()

## Resources

### Knowledge Bases

- Sora System Knowledge (Feishu knowledge base): A comprehensive collection of information about Sora's architecture, capabilities, and applications.

### Research Reports

- 2024 AIGC Video Generation Report: "Towards the AI Creation Era: Technical Evolution, Paradigm Reshaping, and Commercial Path Exploration" by JueZhi Guangnian - A 49-page report examining video generation technologies, paradigm shifts, and commercialization paths.

### Projects and Implementations

- SoraWebui (GitHub): An open-source web interface for accessing and utilizing OpenAI's Sora model for text-to-video generation.

Sources: [docs/Sora.md:3-13]()

## Future Developments

While specific roadmap information is not detailed in the repository, the field of text-to-video generation is rapidly evolving. Commercial applications and integrations with existing content creation workflows represent likely directions for Sora's ecosystem expansion.

```mermaid
graph TD
    subgraph "Potential Development Areas"
        API["Public API Access"] 
        Integration["Integration with Content Creation Tools"]
        CustomModels["Domain-Specific Customization"]
        LongerVideos["Extended Duration Capabilities"]
    end
    
    subgraph "Ecosystem Expansion"
        OpenSource["Open Source Tools"]
        Commercial["Commercial Applications"]
        Research["Research Extensions"]
    end
    
    CurrentSora["Current Sora Capabilities"] --> API
    CurrentSora --> Integration
    CurrentSora --> CustomModels
    CurrentSora --> LongerVideos
    
    API --> OpenSource
    API --> Commercial
    Integration --> Commercial
    CustomModels --> Research
    LongerVideos --> Commercial
```

Sources: [docs/Sora.md:1-13]()

---

# Page: AGI Resources

# AGI Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AGI.md](docs/AGI.md)
- [imgs/ai_functions.jpg](imgs/ai_functions.jpg)
- [imgs/babyagi.jpg](imgs/babyagi.jpg)
- [imgs/chatgpt_engshell.mp4](imgs/chatgpt_engshell.mp4)

</details>



## Purpose and Scope

This document covers projects and research related to Artificial General Intelligence (AGI) highlighted in the awesome-chatgpt-zh repository. It focuses on autonomous AI agents, frameworks, and systems that aim to develop more generalized artificial intelligence capabilities beyond standard ChatGPT use cases. For information about specific language models that power these systems, see [Large Language Models](#6).

Sources: [docs/AGI.md:1-9]()

## AGI Projects Overview

The repository documents several key AGI projects that represent different approaches toward more autonomous and capable AI systems. These projects typically leverage large language models like GPT-4 as their foundation, extending them with capabilities like autonomous planning, memory systems, and multi-modal understanding.

```mermaid
graph TD
    subgraph "AGI Resource Ecosystem"
        AGI["AGI Resources"] --> AwesomeAGI["Awesome-AGI<br>(Resource Collection)"]
        AGI --> AutoGPT["Auto-GPT<br>(Autonomous Agent)"]
        AGI --> HuggingGPT["HuggingGPT<br>(Model Orchestration)"]
        AGI --> BabyAGI["babyagi<br>(Task Management)"]
        AGI --> MiniGPT4["MiniGPT-4<br>(Multimodal System)"]
        AGI --> OtherAGI["Other AGI Projects"]
    end

    subgraph "Foundation Models"
        AutoGPT --> GPT4["GPT-4"]
        HuggingGPT --> GPT4
        BabyAGI --> GPT4
        MiniGPT4 --> LLaMA["LLaMA"]
    end
    
    subgraph "Components & Integrations"
        AutoGPT --> Memory["Memory Systems"]
        AutoGPT --> WebAccess["Internet Access"]
        
        BabyAGI --> Pinecone["Pinecone Vector DB"]
        
        HuggingGPT --> HFModels["HuggingFace Models"]
        
        MiniGPT4 --> VisionModels["Computer Vision<br>(Timm, DeiT)"]
    end
```

Sources: [docs/AGI.md:11-69]()

## Key AGI Projects

### Awesome-AGI

A curated collection of AGI resources maintained and continuously updated. This project serves as a comprehensive reference for those interested in AGI development.

Sources: [docs/AGI.md:11-12]()

### Auto-GPT

Auto-GPT is an experimental open-source attempt to create fully autonomous GPT-4 systems. It provides GPT-based models with memory and execution capabilities, allowing them to independently plan and execute tasks.

Key features include:
- Internet access for retrieving information
- Long-term and short-term memory management
- GPT-4 instance for text generation
- File storage and management
- Autonomous planning and execution of complex tasks

Auto-GPT has gained significant attention, including from former Tesla AI director Andrej Karpathy, who described it as "the next frontier in prompt engineering." In demonstrations, Auto-GPT has built websites in under 3 minutes without human intervention, using technologies like React and Tailwind CSS autonomously.

An online demo is available at [cognosys.ai](https://www.cognosys.ai/).

Sources: [docs/AGI.md:14-23]()

### HuggingGPT

HuggingGPT is a Microsoft project that uses large language models like ChatGPT as central controllers to manage and coordinate multiple specialized AI models. This architecture allows language to serve as a universal interface for different AI capabilities.

The system follows a four-step workflow:

```mermaid
graph LR
    subgraph "HuggingGPT Workflow"
        User["User Request"] --> ChatGPT["ChatGPT Controller"]
        ChatGPT --> Planning["1. Task Planning"]
        Planning --> Selection["2. Model Selection"]
        Selection --> Execution["3. Task Execution"]
        Execution --> Response["4. Response Generation"]
        Response --> User
    end
    
    subgraph "Model Ecosystem"
        Execution --> VisionModels["Vision Models"]
        Execution --> NLPModels["NLP Models"]
        Execution --> AudioModels["Audio Models"]
        Execution --> GenerativeModels["Generative Models"]
    end
```

1. **Task Planning:** ChatGPT parses user requests into a structured task list with execution order and dependencies
2. **Model Selection:** ChatGPT selects appropriate specialized models from HuggingFace based on model descriptions
3. **Task Execution:** Selected expert models execute their assigned tasks in the correct sequence
4. **Response Generation:** ChatGPT summarizes execution logs and results for the user

The project demonstrates how language models can serve as "controllers" that coordinate specialized AI systems to solve complex problems.

Sources: [docs/AGI.md:25-47]()

### babyagi

babyagi is an intelligent task management and automation system combining OpenAI's GPT-4 with Pinecone vector search. Starting with an initial objective, the system:

1. Uses GPT-4 to generate solutions for current tasks
2. Stores solutions in Pinecone for future retrieval
3. Creates new tasks based on previous results and the main objective
4. Manages and prioritizes the task queue

This creates a continuous loop of task creation, execution, and refinement with minimal human intervention.

An online experience is available at [godmode.space](https://godmode.space/).

Sources: [docs/AGI.md:49-55]()

### MiniGPT-4

MiniGPT-4 demonstrates an approach to creating multimodal capabilities similar to GPT-4 using open-source components:

1. **NLP capabilities:** Uses the LLaMA model for language understanding and generation
2. **Computer vision:** Integrates open-source vision models like Timm and DeiT

The project showcases how different open-source components can be combined to create systems with multimodal understanding. It includes complete code, documentation, videos, and demonstration websites, serving as a high-quality example of open-source AGI development.

Sources: [docs/AGI.md:59-67]()

## Common AGI Architecture Patterns

Most AGI projects in the repository follow similar architectural patterns that extend foundation language models with additional capabilities:

```mermaid
graph TD
    subgraph "Typical AGI Architecture"
        LLM["Foundation LLM<br>(GPT-4, LLaMA, etc.)"] --> Planning["Planning & Reasoning"]
        LLM --> Memory["Memory Systems"]
        LLM --> Execution["Execution Engine"]
        
        Planning --> TaskManagement["Task Creation & Prioritization"]
        
        Memory --> ShortTerm["Short-term Context"]
        Memory --> LongTerm["Long-term Storage<br>(Vector Databases)"]
        
        Execution --> Tools["Tool Integration"]
        Execution --> APIAccess["External API Access"]
        
        TaskManagement --> Execution
        ShortTerm --> Planning
        LongTerm --> Planning
        Execution --> Feedback["Result Feedback"]
        Feedback --> Planning
    end
```

This architecture enables AGI systems to:
- Understand complex instructions and objectives
- Break down objectives into manageable tasks
- Remember past actions and their results
- Access external tools and information
- Learn from successes and failures
- Work autonomously toward objectives

Sources: [docs/AGI.md:14-67]()

## Additional AGI Projects

The repository documents many other AGI projects beyond the key ones detailed above:

| Name | Description | Notes |
|------|-------------|-------|
| Auto-GPT-Plugins | Extensions for Auto-GPT | - |
| AutoGPT.js | Browser-based version of Auto-GPT | - |
| AutoGPT-GUI | Graphical interface for Auto-GPT | UI for AutoGPT project |
| AgentGPT | Browser-based autonomous AI agents | - |
| JARVIS | System connecting LLMs with ML community | - |
| OpenAGI | Integration of LLMs with domain experts | - |
| AI-legion | LLM-powered autonomous agent platform | - |
| MicroGPT | Minimal autonomous agent using GPT-3.5/4 | Can analyze stocks, test security, create art |
| Agent-LLM | AI automation platform with adaptive memory | https://agent-llm.com/ |
| Free-AUTO-GPT-with-NO-API | Auto GPT without paid API keys | Uses browser cookies or HuggingFace models |
| opencog | Framework for integrated AI & AGI | - |
| mini-agi | Minimal general-purpose autonomous agent | - |
| big-agi | Personal AI with AGI functions and more | https://big-agi.com/ |
| LocalAGI | Locally-run AGI using LLaMA and ChatGLM | - |

Sources: [docs/AGI.md:69-88]()

## AGI in Context of the Repository

AGI projects represent an advanced application area within the broader AI ecosystem covered by this repository:

```mermaid
flowchart TD
    subgraph "awesome-chatgpt-zh Repository"
        LLMs["Large Language Models<br>(#6)"] --> Foundation["Foundation Models"]
        Dev["Development with ChatGPT<br>(#5)"] --> Building["Building Blocks"]
        AGI["AGI Resources<br>(This Section)"] --> Applications["Advanced Applications"]
        
        Foundation --> GPT4["GPT-4"]
        Foundation --> LLaMA["LLaMA Models"]
        Foundation --> ChineseLLMs["Chinese LLMs<br>(#6.1)"]
        
        Building --> RAG["RAG Systems<br>(#5.1)"]
        Building --> Tools["ChatGPT Tools<br>(#4)"]
        Building --> Prompts["Prompt Engineering<br>(#3)"]
        
        Applications --> Autonomous["Autonomous Agents"]
        Applications --> Multimodal["Multimodal Systems"]
        Applications --> Orchestration["Model Orchestration"]
        
        GPT4 --> Autonomous
        RAG --> Autonomous
        Tools --> Autonomous
        
        GPT4 --> Multimodal
        LLaMA --> Multimodal
        
        GPT4 --> Orchestration
    end
```

Sources: [docs/AGI.md:1-88]()

## Related Resources

- For details about the foundation models powering these AGI systems, see [Large Language Models](#6)
- For information about Chinese language models that can be used in AGI projects, see [Chinese LLM Resources](#6.1)
- To learn about implementation techniques for enhancing AGI with external knowledge, see [RAG Implementation Guide](#5.1)
- For tools that can be integrated with AGI systems, see [ChatGPT Tools Ecosystem](#4)

---

# Page: GitHub Trending Repositories

# GitHub Trending Repositories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/get_daily_trending.py](src/get_daily_trending.py)
- [src/trending.md](src/trending.md)

</details>



## Purpose and Scope

This document describes the GitHub Trending Repositories tracking system within the awesome-chatgpt-zh repository. The system automatically collects and records trending GitHub repositories related to AI, ChatGPT, LLMs, and other relevant technologies. It provides a regularly updated resource for users to discover popular and emerging projects in the AI ecosystem.

Sources: [src/trending.md:1-117](), [src/get_daily_trending.py:1-32]()

## System Overview

The GitHub Trending Repositories system consists of a Python script that periodically fetches trending repository data from an external API and records it in a markdown file. The system is designed to maintain a historical record of trending repositories organized by date.

### System Architecture

```mermaid
flowchart TD
    A["Gitter API"] -->|"HTTP Request"| B["get_daily_trending.py"]
    B -->|"Process Data"| C["trending.md"]
    C -->|"Displayed in"| D["awesome-chatgpt-zh Repository"]
    
    subgraph "Data Collection Process"
        A
        B
    end
    
    subgraph "Data Storage"
        C
    end
    
    subgraph "User Interface"
        D
    end
```

Sources: [src/get_daily_trending.py:5-10](), [src/get_daily_trending.py:26-31]()

## Data Collection Process

### Fetching Repository Data

The system collects trending repository data through the following process:

```mermaid
sequenceDiagram
    participant Script as "get_daily_trending.py"
    participant API as "api.gitterapp.com"
    participant File as "trending.md"
    
    Script->>API: GET request to fetch trending repos
    API-->>Script: JSON response with repo data
    Script->>Script: Process and format data
    Script->>File: Append formatted data with date
```

The script uses the `fetch_trending_repos()` function to make an HTTP request to the Gitter API, which returns a JSON response containing information about trending repositories.

Sources: [src/get_daily_trending.py:5-10](), [src/get_daily_trending.py:12-24]()

## Data Format and Structure

### Repository Entry Format

Each trending repository is recorded in a markdown table with the following structure:

| Column | Description |
|--------|-------------|
| 名称 (Name) | Repository name with link to GitHub |
| Stars | GitHub star count displayed as a badge |
| 简介 (Description) | Brief description of the repository |
| 备注 (Notes) | Additional notes (typically empty) |

Example entry:

```
|[StanGirard/quivr](https://github.com/StanGirard/quivr)|![GitHub Repo stars](https://badgen.net/github/stars/StanGirard/quivr)|🧠 Dump all your files and chat with it using your Generative AI Second Brain using LLMs ( GPT 3.5/4, Private, Anthropic, VertexAI ) & Embeddings 🧠|-|
```

Sources: [src/trending.md:2-3](), [src/trending.md:90-95]()

### Data Organization

The data in `trending.md` is organized chronologically with the following structure:

```mermaid
graph TD
    A["trending.md"] --> B["Date Header (YYYY-MM-DD)"]
    B --> C["Table Header Row"]
    C --> D["Repository Entry 1"]
    D --> E["Repository Entry 2"]
    E --> F["..."]
    F --> G["Repository Entry N"]
    G --> H["Date Footer (YYYY-MM-DD)"]
    H --> I["Next Date Header..."]
```

Each date section begins with a header line containing the date in the format "*********YYYY-MM-DD*********" and ends with the same date marker as a footer, creating a clear visual separation between different collection dates.

Sources: [src/trending.md:1-4](), [src/trending.md:29-32]()

## Technical Implementation

### Code Components

The system consists of two primary components:

1. **Data Collection Script**: `get_daily_trending.py` - Python script that fetches and processes trending repositories
2. **Data Storage File**: `trending.md` - Markdown file containing the recorded repository data

#### Data Collection Functions

The main functions in the data collection script are:

```mermaid
classDiagram
    class get_daily_trending {
        +fetch_trending_repos()
        +save_as_markdown(repos)
        +main()
    }
    
    class fetch_trending_repos {
        Makes HTTP request to Gitter API
        Returns JSON data
    }
    
    class save_as_markdown {
        Formats repo data as markdown
        Appends to trending.md
    }
    
    class main {
        Orchestrates the process
    }
    
    main --> fetch_trending_repos
    main --> save_as_markdown
```

Sources: [src/get_daily_trending.py:5-31]()

### Data Fetch Implementation

The script uses the Python `requests` library to fetch data from the Gitter API:

```python
def fetch_trending_repos():
    url = "https://api.gitterapp.com/"
    headers = {"Accept": "application/json"}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()
```

Sources: [src/get_daily_trending.py:5-10]()

### Data Formatting Implementation

The `save_as_markdown` function processes the JSON response and formats it into markdown:

```python
def save_as_markdown(repos):
    today = time.strftime("%Y-%m-%d",time.localtime(time.time()))
    with open('trending.md', 'a+', encoding='utf-8') as f:
        f.write("*********{}*********\n".format(today))
        f.write("|名称|Stars|简介|备注|\n")
        f.write("|---|---|---|---|\n")
        for repo in repos:
            name = repo['author'] + '/' + repo['name']
            url = 'https://github.com/' + name
            stars = '![GitHub Repo stars](https://badgen.net/github/stars/' + name + ')'
            description = repo['description'] or 'No Description'
            f.write(f"|[{name}]({url})|{stars}|{description}|-|\n")
        f.write("*********{}*********\n".format(today))
```

Sources: [src/get_daily_trending.py:12-24]()

## Repository Themes and Patterns

Based on the tracked repositories, several themes emerge in the AI and ChatGPT ecosystem:

1. **LLM Implementations and Optimizations**:
   - ChatGLM implementations (e.g., li-plus/chatglm.cpp)
   - Model optimization for mobile and edge devices (ChaoningZhang/MobileSAM)

2. **AI Development Tools and Frameworks**:
   - Development frameworks (logspace-ai/langflow)
   - API clients and testing tools (Kong/insomnia)

3. **Educational Resources**:
   - Learning materials (microsoft/ML-For-Beginners)
   - Documentation projects (phodal/aigc)

4. **AI-Powered Applications**:
   - Voice changers (w-okada/voice-changer)
   - Document processing and RAG implementations (StanGirard/quivr)

5. **Chinese Language Models and Resources**:
   - Chinese LLM projects (baichuan-inc/Baichuan-13B, PKU-YuanGroup/ChatLaw)
   - Chinese data resources (wgwang/LLMs-In-China)

Sources: [src/trending.md:4-116]()

## Use Cases

### For Developers

- Discover trending tools and libraries for AI/LLM development
- Find optimization techniques for running large models on constrained hardware
- Explore implementation examples for specific LLM architectures

### For Researchers

- Track emerging research projects and implementations
- Monitor adoption trends in the AI community
- Discover specialized models for specific domains or languages

### For End Users

- Find practical AI tools and applications
- Discover educational resources to learn about AI technologies
- Identify alternatives to commercial AI products

Sources: [src/trending.md:4-116]()

## Integration with awesome-chatgpt-zh

This GitHub Trending Repositories tracking system complements other sections of the awesome-chatgpt-zh repository by:

1. Providing up-to-date information on emerging tools and technologies
2. Highlighting practical implementations of concepts discussed elsewhere in the repository
3. Offering a dynamic, time-based view of the AI ecosystem to supplement the more static resource lists

For related information about specific tools mentioned in the trending repositories, see [ChatGPT Tools Ecosystem](#4) and [Top ChatGPT Projects](#4.1).

Sources: [src/trending.md:1-117]()