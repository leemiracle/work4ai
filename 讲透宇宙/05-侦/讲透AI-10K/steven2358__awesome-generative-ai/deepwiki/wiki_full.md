# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DISCOVERIES.md](DISCOVERIES.md)
- [README.md](README.md)

</details>



This document provides an introduction to the [awesome-generative-ai](https://github.com/steven2358/awesome-generative-ai) repository, a comprehensive curated collection of modern Generative Artificial Intelligence (AI) projects and services. It explains the repository's purpose, organization, and key components.

For specific details about the main list of generative AI resources, see [Main Generative AI Resources](#2). For information about the contribution process, see [Contributing to the Repository](#4).

## Purpose and Scope

The awesome-generative-ai repository serves as a centralized, well-organized collection of generative AI resources for researchers, developers, and enthusiasts. It catalogues technologies that create original content such as images, sounds, and texts using machine learning algorithms trained on large amounts of data. The repository is structured to help users navigate the rapidly evolving generative AI landscape through careful curation and categorization.

The repository defines generative AI as:

> Technology that creates original content such as images, sounds, and texts by using machine learning algorithms that are trained on large amounts of data. Unlike other forms of AI, it is capable of creating unique and previously unseen outputs such as photorealistic images, digital art, music, and writing.

Sources: [README.md:3-5]()

## Repository Structure

The repository comprises four main documents that serve distinct yet interconnected purposes:

1. **README.md** - The primary entry point containing the main list of established and popular generative AI resources
2. **DISCOVERIES.md** - A secondary list showcasing up-and-coming generative AI projects
3. **CONTRIBUTING.md** - Guidelines for contributing to either list
4. **ARCHIVE.md** - Storage for historically significant but discontinued projects

### Repository Architecture

```mermaid
graph TD
    subgraph "Repository Components"
        README["README.md\nMain List of Resources"]
        DISCOVERIES["DISCOVERIES.md\nUp-and-coming Projects"]
        CONTRIBUTING["CONTRIBUTING.md\nContribution Guidelines"]
        ARCHIVE["ARCHIVE.md\nDiscontinued Projects"]
    end
    
    README -- "references" --> DISCOVERIES
    README -- "governed by" --> CONTRIBUTING
    DISCOVERIES -- "governed by" --> CONTRIBUTING
    README -- "archives obsolete entries to" --> ARCHIVE
    
    User(["Repository User"]) -- "primarily accesses" --> README
    Contributor(["Contributor"]) -- "follows" --> CONTRIBUTING
    Contributor -- "submits PRs to" --> README
    Contributor -- "submits PRs to" --> DISCOVERIES
```

Sources: [README.md:7](), [DISCOVERIES.md:3-5]()

## Resource Classification System

The repository organizes generative AI resources into a hierarchical taxonomy based primarily on the modality of content generation (text, image, video, audio) and functionality (models, applications, tools). This taxonomy guides users to quickly locate resources relevant to their interests.

### Generative AI Taxonomy

```mermaid
graph TD
    subgraph "Awesome Generative AI Structure"
        GenAI["Generative AI Resources"]
        ReadingSection["Recommended Reading"]
        TextSection["Text Generation"]
        CodeSection["Coding"]
        AgentsSection["Agents"]
        ImageSection["Image Generation"]
        VideoSection["Video"]
        AudioSection["Audio"]
        OtherSection["Other"]
        LearningSection["Learning Resources"]
        MoreListsSection["More Lists"]
    end
    
    GenAI --> ReadingSection
    GenAI --> TextSection
    GenAI --> CodeSection
    GenAI --> AgentsSection
    GenAI --> ImageSection
    GenAI --> VideoSection
    GenAI --> AudioSection
    GenAI --> OtherSection
    GenAI --> LearningSection
    GenAI --> MoreListsSection
    
    subgraph "Text Generation Categories"
        TextSection --> TextModels["Models"]
        TextSection --> Chatbots["Chatbots"]
        TextSection --> CustomInterfaces["Custom Interfaces"]
        TextSection --> SearchEngines["Search Engines"]
        TextSection --> LocalSearch["Local Search Engines"]
        TextSection --> WritingAssistants["Writing Assistants"]
        TextSection --> ChatGPTExtensions["ChatGPT Extensions"]
        TextSection --> Productivity["Productivity"]
        TextSection --> MeetingAssistants["Meeting Assistants"]
        TextSection --> Academia["Academia"]
        TextSection --> Leaderboards["Leaderboards"]
        TextSection --> OtherTextGenerators["Other Text Generators"]
    end
```

Sources: [README.md:9-20](), [README.md:42-162]()

## Two-List System

The repository employs a two-list system to balance quality and inclusivity:

1. **Main List (README.md)** - Contains established, widely-used, and high-quality generative AI resources
2. **Discoveries List (DISCOVERIES.md)** - Showcases newer, emerging, or niche projects

This approach ensures that users can access both proven resources and innovative up-and-coming projects.

### Content Distribution System

```mermaid
flowchart TD
    Submission["New Resource Submission"]
    Evaluation{"Quality Evaluation"}
    PopularityCheck{"Popularity Check"}
    MaintenanceCheck{"Active Maintenance?"}
    MainList["Main List\n(README.md)"]
    DiscoveriesList["Discoveries List\n(DISCOVERIES.md)"]
    Rejection["Reject Submission"]
    
    Submission --> Evaluation
    Evaluation -->|"Meets quality standards"| PopularityCheck
    Evaluation -->|"Does not meet standards"| Rejection
    PopularityCheck -->|"Widely used\n(>1000 followers)"| MaintenanceCheck
    PopularityCheck -->|"New or niche"| DiscoveriesList
    MaintenanceCheck -->|"Yes"| MainList
    MaintenanceCheck -->|"No"| DiscoveriesList
```

Sources: [README.md:7](), [DISCOVERIES.md:3-5]()

## Key Categories of Resources

The repository covers a wide range of generative AI technologies, with particular focus on the following key areas:

### Text Generation

Text generation resources include large language models (LLMs), chatbots, writing assistants, and productivity tools. Notable examples include OpenAI's GPT models, Claude, Llama, and various specialized text generation applications.

### Coding Assistance

Coding resources encompass AI-powered coding assistants, developer tools, and code generation platforms. Examples include GitHub Copilot, Amazon Q, and open-source alternatives.

### Image Generation

Image generation covers text-to-image models, services, and design tools. Major models like DALL-E, Stable Diffusion, and Midjourney are included alongside specialized image generation services.

### Video and Audio Generation

Resources for video and audio generation include text-to-speech tools, music generation platforms, and video creation services.

### Resource Distribution Table

| Category | Main List Count | Representative Examples |
|----------|----------------|------------------------|
| Text Generation | 100+ | OpenAI API, Claude, Llama, ChatGPT |
| Coding | 30+ | GitHub Copilot, Amazon Q, MetaGPT |
| Agents | 15+ | Auto-GPT, babyagi, AgentGPT |
| Image | 50+ | DALL-E 2, Stable Diffusion, Midjourney |
| Video | 15+ | Runway, Synthesia, Pika |
| Audio | 20+ | Eleven Labs, AudioCraft, Suno AI |
| Learning Resources | 10+ | Learn Prompting, OpenAI Cookbook |

Sources: [README.md:42-389]()

## Historical Context

The repository also documents significant milestones in generative AI development, providing historical context for the evolution of the technologies it catalogs.

### Key Milestones Timeline

```mermaid
timeline
    title Key Milestones in Generative AI Evolution
    
    section 2020-2021
        June 2020 : "OpenAI API Release"
        June 2021 : "GitHub Copilot Launch"
    
    section 2022
        April 2022 : "DALL-E 2 Release"
        August 2022 : "Stable Diffusion Public Release"
        November 2022 : "ChatGPT Launch"
    
    section 2023
        February 2023 : "Bing AI Search & LLaMA"
        March 2023 : "GPT-4 Release"
        September 2023 : "DALL-E 3 Release"
    
    section 2024
        February 2024 : "Sora Video Generation"
```

Sources: [README.md:30-41]()

## Contribution Process

The repository maintains clear contribution guidelines to ensure quality and relevance of all entries. Contributors can suggest new resources through pull requests, which are evaluated based on criteria like usefulness, active maintenance, and documentation quality.

For detailed information about the contribution process, see [Contributing to the Repository](#4) and [Quality Standards and Inclusion Criteria](#4.1).

Sources: [README.md:7]()

---

# Page: Main Generative AI Resources

# Main Generative AI Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level overview of the main list structure and key categories of generative AI resources in the awesome-generative-ai repository. It outlines the organization of resources in the README.md file, which serves as the primary entry point for users seeking established and popular generative AI tools.

For detailed information about specific resource categories, please refer to their dedicated pages:
- [Text Generation Resources](#2.1)
- [Coding and Development Resources](#2.2)
- [Image Generation Resources](#2.3)
- [Video and Audio Generation](#2.4)
- [Learning Resources and Communities](#2.5)

For information about newer or niche projects, see [Discoveries List](#3). For contribution guidelines, see [Contributing to the Repository](#4).

## Repository Structure

The awesome-generative-ai repository follows a carefully curated approach to resource inclusion, with established and widely-used tools appearing in the main list (README.md) and newer or more specialized tools appearing in the secondary list (DISCOVERIES.md).

```mermaid
graph TD
    Repo["awesome-generative-ai repository"] --> README["README.md (Main List)"]
    Repo --> DISCOVERIES["DISCOVERIES.md (Secondary List)"]
    Repo --> CONTRIBUTING["CONTRIBUTING.md (Guidelines)"]
    Repo --> ARCHIVE["ARCHIVE.md (Discontinued Projects)"]
    
    README --> ReadingSection["Recommended Reading"]
    README --> MilestonesSection["Milestones"]
    README --> CategorySections["Resource Categories"]
    
    CategorySections --> TextSection["Text"]
    CategorySections --> CodingSection["Coding"]
    CategorySections --> AgentsSection["Agents"]
    CategorySections --> ImageSection["Image"]
    CategorySections --> VideoSection["Video"]
    CategorySections --> AudioSection["Audio"]
    CategorySections --> OtherSection["Other"]
    CategorySections --> LearningSection["Learning Resources"]
    CategorySections --> ListsSection["More Lists"]
```

Sources: [README.md:1-7](), [README.md:9-20]()

## Resource Categories Taxonomy

The main list in README.md organizes generative AI resources into several major categories, each containing subcategories that group related tools and services. This hierarchical organization helps users navigate the extensive collection of resources efficiently.

```mermaid
graph TD
    GenAI["Generative AI Resources"] --> Text["Text Generation"]
    GenAI --> Code["Coding Assistance"]
    GenAI --> Agents["Autonomous Agents"]
    GenAI --> Image["Image Generation"]
    GenAI --> Video["Video Generation"]
    GenAI --> Audio["Audio Generation"]
    GenAI --> Other["Other Resources"]
    GenAI --> Learning["Learning Resources"]
    
    Text --> T_Models["Models/LLMs"]
    Text --> T_Chatbots["Chatbots"]
    Text --> T_Custom["Custom Interfaces"]
    Text --> T_Search["Search Engines"]
    Text --> T_Local["Local Search"]
    Text --> T_Writing["Writing Assistants"]
    Text --> T_ChatGPT["ChatGPT Extensions"]
    Text --> T_Productivity["Productivity"]
    Text --> T_Meeting["Meeting Assistants"]
    Text --> T_Academia["Academic Tools"]
    Text --> T_Leaderboards["Leaderboards"]
    Text --> T_Other["Other Text Generators"]
    
    Code --> C_Assistants["Coding Assistants"]
    Code --> C_DevTools["Developer Tools"]
    Code --> C_Playgrounds["Playgrounds"]
    Code --> C_Local["Local LLM Deployment"]
    
    Agents --> A_Autonomous["Autonomous Agents"]
    Agents --> A_Custom["Custom Assistants"]
    
    Image --> I_Models["Models"]
    Image --> I_Services["Services"]
    Image --> I_Design["Graphic Design"]
    Image --> I_Libraries["Image Libraries"]
    Image --> I_ModelLibs["Model Libraries"]
    Image --> I_SD["Stable Diffusion Resources"]
    
    Video --> V_Generators["Video Generators"]
    Video --> V_Avatars["Avatars"]
    Video --> V_Animation["Animation"]
    
    Audio --> A_TTS["Text-to-Speech"]
    Audio --> A_STT["Speech-to-Text"]
    Audio --> A_Music["Music Generation"]
```

Sources: [README.md:11-19](), [README.md:43-162](), [README.md:163-218](), [README.md:220-241](), [README.md:242-306](), [README.md:307-332](), [README.md:333-363]()

## Text Generation Resources

Text generation represents the largest and most diverse category in the main list, encompassing a wide range of language models, chatbots, and text-based applications. It includes established models from major companies as well as open-source alternatives.

The following table summarizes the key subcategories in the Text Generation section:

| Subcategory | Description | Notable Examples |
|-------------|-------------|-----------------|
| Models/LLMs | Foundation language models | OpenAI API, Llama, Claude, Mistral |
| Chatbots | Conversational interfaces | ChatGPT, Copilot, Gemini, Character.AI |
| Search Engines | AI-powered search | Perplexity AI, Metaphor, Phind |
| Writing Assistants | Content creation tools | Jasper, Compose AI, Rytr |
| Productivity | Document/task management | ChatPDF, Notion AI, Rewind |
| Academic Tools | Research assistance | Elicit, Consensus, SciSpace |

Sources: [README.md:43-162]()

## Coding Resources

The coding category includes tools and services that assist with software development tasks, from code completion to local model deployment. This category has grown significantly with the development of large language models specifically trained for code generation.

```mermaid
graph TD
    Coding["README.md Coding Section"] --> Assistants["Coding Assistants"]
    Coding --> DevTools["Developer Tools"]
    Coding --> Playgrounds["Playgrounds"]
    Coding --> LocalLLM["Local LLM Deployment"]
    
    Assistants --> A1["GitHub_Copilot"]
    Assistants --> A2["OpenAI_Codex"]
    Assistants --> A3["Ghostwriter"]
    Assistants --> A4["Amazon_Q"]
    Assistants --> A5["tabnine"]
    
    DevTools --> D1["LangChain"]
    DevTools --> D2["LlamaIndex"]
    DevTools --> D3["gpt4all"]
    DevTools --> D4["llama.cpp"]
    DevTools --> D5["OpenRouter"]
    
    Playgrounds --> P1["OpenAI_Playground"]
    Playgrounds --> P2["Google_AI_Studio"]
    Playgrounds --> P3["GitHub_Models"]
    
    LocalLLM --> L1["Ollama"]
    LocalLLM --> L2["Open_WebUI"]
    LocalLLM --> L3["Jan"]
    LocalLLM --> L4["Msty"]
    LocalLLM --> L5["PyGPT"]
```

Sources: [README.md:163-218]()

## Agents

Autonomous agents represent an emerging category of generative AI applications that can perform complex tasks with minimal human intervention. These range from task automation tools to advanced systems that can develop software autonomously.

| Agent Type | Description | Notable Examples |
|------------|-------------|-----------------|
| Autonomous Agents | Self-directed AI systems that can complete complex tasks | Auto-GPT, babyagi, AgentGPT, GPT Engineer |
| Custom Assistants | Platforms for creating specialized AI assistants | Poe, GPT Builder, GPTStore |

Sources: [README.md:220-241]()

## Image Generation

Image generation tools use AI to create and modify visual content based on text prompts or other inputs. This category includes both foundation models and services built on top of them.

```mermaid
graph TD
    Image["README.md Image Section"] --> Models["Models"]
    Image --> Services["Services"]
    Image --> Design["Graphic Design"]
    Image --> ImgLibraries["Image Libraries"]
    Image --> ModelLibraries["Model Libraries"]
    Image --> StableDiffusion["Stable Diffusion Resources"]
    
    Models --> M1["DALL-E_2"]
    Models --> M2["Stable_Diffusion"]
    Models --> M3["Midjourney"]
    Models --> M4["Imagen"]
    Models --> M5["DragGAN"]
    
    Services --> S1["Craiyon"]
    Services --> S2["DreamStudio"]
    Services --> S3["Playground"]
    Services --> S4["Leonardo_AI"]
    Services --> S5["Reve_Image"]
    
    Design --> D1["Brandmark"]
    Design --> D2["Gamma"]
    Design --> D3["Microsoft_Designer"]
    
    ImgLibraries --> IL1["Lexica"]
    ImgLibraries --> IL2["OpenArt"]
    ImgLibraries --> IL3["PromptHero"]
    
    ModelLibraries --> ML1["Civitai"]
    ModelLibraries --> ML2["Stable_Diffusion_Models"]
    
    StableDiffusion --> SD1["Stable_Horde"]
    StableDiffusion --> SD2["DiffusionDB"]
    StableDiffusion --> SD3["PublicPrompts"]
```

Sources: [README.md:242-306]()

## Video and Audio Generation

Video and audio generation represent rapidly evolving categories in the generative AI landscape. These tools enable the creation of video content, avatars, speech synthesis, and music using AI models.

| Media Type | Subcategory | Notable Examples |
|------------|-------------|-----------------|
| Video | General Video Generation | Runway, Synthesia, Pika, Sora |
| Video | Avatars | D-ID, HeyGen, RenderNet |
| Video | Animation | Wonder Dynamics |
| Audio | Text-to-Speech | Eleven Labs, Resemble AI, Bark |
| Audio | Speech-to-Text | Whisper, Wispr Flow, Vibe Transcribe |
| Audio | Music Generation | Harmonai, MusicLM, AudioCraft, Suno AI |

Sources: [README.md:307-363]()

## Learning Resources and Communities

The repository includes carefully selected learning resources to help users understand and effectively use generative AI tools, along with references to other specialized collections.

```mermaid
graph TD
    ResourceSection["README.md Resources Sections"] --> Learning["Learning Resources"]
    ResourceSection --> Lists["More Lists"]
    
    Learning --> L1["Learn_Prompting"]
    Learning --> L2["Prompt_Engineering_Guide"]
    Learning --> L3["ChatGPT_prompt_engineering_course"]
    Learning --> L4["OpenAI_Cookbook"]
    Learning --> L5["OpenAI_Prompt_Engineering_Guide"]
    Learning --> L6["Anthropic_courses"]
    
    Lists --> GeneralLists["General Resource Lists"]
    Lists --> ChatGPTLists["ChatGPT-Specific Lists"]
    
    GeneralLists --> GL1["Tools_and_Resources_for_AI_Art"]
    GeneralLists --> GL2["The_Generative_AI_Application_Landscape"]
    GeneralLists --> GL3["Open_LLMs"]
    
    ChatGPTLists --> CL1["Awesome_ChatGPT"]
    ChatGPTLists --> CL2["Awesome_ChatGPT_Prompts"]
    ChatGPTLists --> CL3["FlowGPT"]
```

Sources: [README.md:379-409]()

## Milestones in Generative AI Evolution

The repository tracks important milestones in the development of generative AI, providing historical context for the current state of the field.

```mermaid
timeline
    title "Key Milestones in Generative AI Evolution"
    
    section Foundation Era
      "OpenAI API release" : "June 2020"
      "GitHub Copilot announcement" : "June 2021"
    
    section Image Generation Era
      "DALL·E 2 release" : "April 2022"
      "Stable Diffusion public release" : "August 2022"
    
    section LLM Revolution
      "ChatGPT launch" : "November 2022"
      "Bing Search with AI" : "February 2023"
      "LLaMA release" : "February 2023"
      "GPT-4 announcement" : "March 2023"
    
    section Multimodal Evolution
      "DALL·E 3 release" : "September 2023"
      "Sora video generation" : "February 2024"
```

Sources: [README.md:30-41]()

## Resource Selection Criteria

Resources included in the main list meet specific quality standards as defined in the Contributing Guidelines. These criteria ensure that users can rely on the recommended tools and services.

| Criterion | Description |
|-----------|-------------|
| Widely used | Resources with significant adoption in the community |
| Actively maintained | Tools that receive regular updates and support |
| Well-documented | Resources with clear documentation and examples |
| Useful | Provides genuine value to users |

For a detailed explanation of inclusion criteria, see [Quality Standards and Inclusion Criteria](#4.1).

Sources: [README.md:7]()

## Summary

The main list of generative AI resources in the awesome-generative-ai repository provides a comprehensive overview of the current state of the field, organized in logical categories to help users find appropriate tools and services. The repository's structure balances the need for comprehensive coverage with careful curation to maintain quality standards.

---

# Page: Text Generation Resources

# Text Generation Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the text generation ecosystem within the awesome-generative-ai repository, covering Large Language Models (LLMs), applications built on these models, and specialized tools that enhance text generation capabilities. For information about code-specific AI tools, see [Coding and Development Resources](#2.2).

## Text Generation Ecosystem Overview

Text generation forms a core component of generative AI, with multiple layers from foundation models to end-user applications. The ecosystem consists of three primary components:

1. **Foundation Models**: Large Language Models that provide the underlying text generation capabilities
2. **Applications**: Purpose-built tools that leverage these models for specific use cases
3. **Extensions & Utilities**: Add-ons that enhance functionality or provide specialized interfaces

### Text Generation Architecture

```mermaid
graph TD
    subgraph "User Interaction Layer"
        User["User Input/Prompts"]
        Output["Generated Text"]
    end
    
    subgraph "Application Layer"
        Chatbots["Chatbots"]
        Search["Search Engines"]
        Writing["Writing Assistants"]
        Productivity["Productivity Tools"]
        Meeting["Meeting Assistants"]
        Academic["Academic Tools"]
    end
    
    subgraph "Model Layer"
        LLMs["Large Language Models"]
        LLMs --> OpenSource["Open Source Models\n- Llama\n- Mistral\n- Bloom"]
        LLMs --> Commercial["Commercial Models\n- GPT-4\n- Claude\n- Gemini"]
    end
    
    subgraph "Extension Layer"
        Extensions["Extensions & Tools"]
        Extensions --> CustomInterfaces["Custom Interfaces"]
        Extensions --> ChatGPTExt["ChatGPT Extensions"]
        Extensions --> LocalSearch["Local Search Tools"]
    end
    
    User --> Application Layer
    Application Layer --> LLMs
    Extensions --> Application Layer
    LLMs --> Output
```

Sources: [README.md:43-162]()

## Large Language Models

Large Language Models serve as the foundation of text generation capabilities. These models process natural language prompts and generate human-like text responses.

### Commercial and Open Source Model Landscape

```mermaid
graph TD
    subgraph "Model Types"
        LLMs["Large Language Models"]
    end
    
    subgraph "Commercial Models"
        OpenAI["OpenAI API\n- gpt-3.5-turbo\n- gpt-4"]
        Anthropic["Claude\n- claude-2\n- claude-instant"]
        Google["Google Models\n- Gemini"]
    end
    
    subgraph "Open Source Models"
        Meta["Meta's Llama\n- llama-2-7b\n- llama-2-13b\n- llama-2-70b"]
        MistralAI["Mistral AI\n- mistral-7b\n- mixtral-8x7b"]
        HF["Hugging Face Models\n- BLOOM\n- OPT"]
        Others["Other OSS Models\n- Vicuna-13B\n- Grok\n- Qwen"]
    end
    
    LLMs --> Commercial["Commercial Models"]
    LLMs --> OpenSource["Open Source Models"]
    
    Commercial --> OpenAI
    Commercial --> Anthropic
    Commercial --> Google
    
    OpenSource --> Meta
    OpenSource --> MistralAI
    OpenSource --> HF
    OpenSource --> Others
```

Sources: [README.md:46-56]()

### Commercial Models

Commercial LLMs are developed by companies and typically accessible through APIs:

- **OpenAI API**: Provides access to GPT-3.5-turbo and GPT-4 models for various natural language tasks and code generation
- **Claude**: Anthropic's AI assistant focused on helpfulness, harmlessness, and honesty
- **Gemini**: Google DeepMind's multimodal language model family

### Open Source Models

Open source LLMs can be freely downloaded, modified, and deployed by users:

- **Llama**: Meta's open source large language model series, available in various sizes (7B, 13B, 70B parameters)
- **Mistral AI Models**: Efficient, high-performance open-weight models including mistral-7b and mixtral-8x7b
- **Hugging Face Models**: Includes Bloom (176B parameters) and OPT (multiple sizes), available through the Hugging Face platform
- **Additional Open Source Models**: Vicuna-13B, Grok, and Qwen

## Text Generation Applications

Text generation models power diverse applications across multiple domains:

### Application Categories

```mermaid
graph TD
    subgraph "User Needs"
        Conversation["Conversation"]
        Information["Information Search"]
        Content["Content Creation"] 
        Productivity["Productivity Enhancement"]
        Research["Research & Academia"]
    end
    
    subgraph "Application Implementation"
        Chatbots["Chatbots\n- ChatGPT\n- Copilot\n- Claude"]
        
        SearchEngines["AI Search Engines\n- Perplexity.ai\n- Metaphor\n- Phind"]
        
        WritingTools["Writing Assistants\n- Jasper\n- Compose AI\n- Rytr"]
        
        ProductivityTools["Productivity Tools\n- ChatPDF\n- Notion AI\n- Mem"]
        
        MeetingTools["Meeting Assistants\n- Otter.ai\n- Cogram\n- Fireflies.ai"]
        
        AcademicTools["Academic Tools\n- Elicit\n- Consensus\n- Explainpaper"]
    end
    
    Conversation --> Chatbots
    Information --> SearchEngines
    Content --> WritingTools
    Productivity --> ProductivityTools
    Productivity --> MeetingTools
    Research --> AcademicTools
```

Sources: [README.md:58-152]()

### Chatbots

Conversational interfaces that enable natural dialogue with LLMs:

- **ChatGPT**: OpenAI's conversational interface to GPT models
- **Microsoft Copilot**: Microsoft's AI assistant for everyday tasks
- **Gemini**: Google's multimodal conversational AI
- **Meta AI**: Conversational assistant built on the Llama model
- **Character.AI**: Platform for creating and interacting with AI characters
- **Pi**: Personalized AI assistant with a focus on personal connection

### Search Engines

AI-powered search tools that provide direct answers rather than just links:

- **Perplexity AI**: Combines web search with LLM-based summarization and answers
- **Metaphor**: Search engine using language models for improved relevance
- **Phind**: Search tool optimized for technical and programming information
- **You.com**: Privacy-focused search with AI-powered summaries

### Writing Assistants

Tools that help create and refine written content:

- **Jasper**: AI platform for marketing content creation
- **Compose AI**: Chrome extension for AI-powered text autocompletion
- **Rytr**: Content generation tool for various writing formats
- **Wordtune**: Writing assistant for refining and improving text
- **HyperWrite**: Full-spectrum writing assistant from ideation to final draft

### Productivity Tools

Applications that enhance workflow efficiency through AI:

- **ChatPDF**: Interface for asking questions about PDF documents
- **Mem**: AI-powered workspace for notes organization and idea generation
- **Notion AI**: Writing and organization assistant integrated with Notion
- **Taskade**: Tool for generating structured lists, tasks, and mind maps

### Meeting Assistants

Tools for capturing and extracting value from conversations:

- **Otter.ai**: Meeting transcription and summarization platform
- **Cogram**: Automatic note-taking and action item identification
- **Fireflies.ai**: Meeting transcription with search and analysis features

### Academic Tools

Resources specifically designed for research and scholarly work:

- **Elicit**: Research assistant for literature review and research tasks
- **genei**: Tool for summarizing academic articles
- **Explainpaper**: Platform for understanding and annotating academic papers
- **Consensus**: Search engine for finding answers in scientific research
- **STORM**: LLM-powered system that generates full research reports with citations

## Tools and Extensions

Various tools enhance the functionality of text generation applications or provide alternative interfaces.

### Custom Interfaces and Extensions

```mermaid
graph TD
    subgraph "Extension Types"
        Extensions["Tools & Extensions"]
        Extensions --> CustomInterfaces["Custom LLM Interfaces"]
        Extensions --> ChatGPTExtensions["ChatGPT Extensions"]
        Extensions --> LocalTools["Local Search Tools"]
    end
    
    subgraph "Implementation Details"
        CustomInterfaces --> LibreChat["LibreChat\n- Open source chat UI\n- Multiple LLM support"]
        CustomInterfaces --> ChatbotUI["Chatbot UI\n- React-based interface\n- Customizable UI"]
        
        ChatGPTExtensions --> WebChatGPT["WebChatGPT\n- Web search integration"]
        ChatGPTExtensions --> GPTSheets["GPT for Sheets & Docs\n- Google Workspace integration"]
        ChatGPTExtensions --> YouTubeSummary["YouTube Summary\n- Video content analysis"]
        
        LocalTools --> PrivateGPT["privateGPT\n- Local document QA\n- No internet requirement"]
        LocalTools --> Quivr["quivr\n- Personal knowledge base\n- LLM & embeddings-based"]
    end
```

Sources: [README.md:71-87](), [README.md:109-121]()

### Custom Interfaces

Alternative user interfaces for interacting with LLMs:

- **LibreChat**: Free, open-source chat interface supporting multiple AI models
- **Chatbot UI**: Customizable open-source ChatGPT-like interface

### ChatGPT Extensions

Tools that extend the functionality of ChatGPT:

- **WebChatGPT**: Augments ChatGPT with relevant web search results
- **GPT for Sheets and Docs**: Integrates ChatGPT capabilities into Google Workspace
- **YouTube Summary**: Creates text summaries of YouTube video content
- **Prompt Genius**: Tool for discovering, sharing, and managing effective prompts

### Local Search Tools

Solutions for private, local document interaction:

- **privateGPT**: Enables document questions and answers without internet connection
- **quivr**: Second brain application for files and chat using local LLMs and embeddings

## Evaluation and Benchmarking

The text generation ecosystem includes platforms for comparing and evaluating models.

### Leaderboards and Evaluation Platforms

- **Chatbot Arena**: UC Berkeley's crowdsourced platform for comparing LLM performance
- **Artificial Analysis**: Provides objective benchmarks for selecting AI models and providers
- **imgsys**: Platform for ranking and comparing generative image models

Sources: [README.md:154-157]()

## Learning Resources

Resources for developing skills with text generation models and applications:

- **Learn Prompting**: Free, open-source course on effective AI communication
- **Prompt Engineering Guide**: Comprehensive resource for prompt engineering techniques
- **ChatGPT Prompt Engineering for Developers**: Course by OpenAI and DeepLearning.AI
- **OpenAI Cookbook**: Examples and guides for the OpenAI API
- **OpenAI Prompt Engineering Guide**: Official strategies for effective prompting

Sources: [README.md:380-387]()

---

# Page: Coding and Development Resources

# Coding and Development Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the AI-powered coding assistants, developer tools, and code-related resources available in the awesome-generative-ai repository. These resources leverage generative AI to assist in software development processes, from code completion and generation to deployment of local language models for development purposes. For image generation resources, see [Image Generation Resources](#2.3), and for general text generation not specific to code, see [Text Generation Resources](#2.1).

Sources: [README.md:163-219]()

## Overview of Coding Resources

```mermaid
flowchart TD
    subgraph "Coding Resources Ecosystem"
        CA["Coding Assistants"] --> |"Generate code from\nnatural language"| CODE
        DT["Developer Tools"] --> |"Support development\nworkflows"| CODE
        PG["Playgrounds"] --> |"Interactive\nexperimentation"| CODE
        LD["Local LLM Deployment"] --> |"Private AI development\nenvironment"| CODE
        CODE["Code Generation\nand Management"]
    end
```

Sources: [README.md:163-219]()

The coding resources in the repository can be categorized into four main areas:

1. **Coding Assistants**: AI tools that generate, complete, or suggest code based on natural language prompts or existing code context
2. **Developer Tools**: Frameworks, libraries, and platforms that support AI-powered development workflows
3. **Playgrounds**: Interactive environments for experimenting with AI code generation capabilities
4. **Local LLM Deployment**: Tools for running large language models locally for development purposes

## Coding Assistants

Coding assistants use AI to help developers write code more efficiently. They can generate entire functions, suggest completions, document code, and translate natural language descriptions into executable code.

```mermaid
graph TD
    subgraph "Coding Assistant Workflow"
        NL["Natural Language Input"] --> |"Translates to"| CA["Coding Assistant"]
        EC["Existing Code Context"] --> |"Enhances"| CA
        CA --> |"Generates"| GC["Generated Code"]
        CA --> |"Suggests"| CS["Code Completions"]
        CA --> |"Creates"| CD["Code Documentation"]
        CA --> |"Produces"| CT["Code Tests"]
    end
```

Sources: [README.md:166-184]()

### Key Coding Assistants

| Tool | Description | Notable Features |
|------|-------------|------------------|
| GitHub Copilot | AI pair programmer that suggests code and functions | Real-time code suggestions directly in editor |
| OpenAI Codex | AI system for translating natural language to code | Powers GitHub Copilot and other code generation tools |
| Ghostwriter | AI-powered pair programmer by Replit | Integrated in Replit development environment |
| Amazon Q | AWS generative AI assistant for code tasks | Specialized for AWS development workflows |
| Tabnine | AI code completion tool | Whole-line & full-function code completions |
| CodiumAI | Test suggestion tool | Non-trivial test generation in IDE |
| PR-Agent | Automated PR analysis tool | Pull request feedback and suggestions |
| MetaGPT | Multi-agent framework | Converts requirements into PRD, design, tasks, and code repositories |
| Open Interpreter | Local code interpreter | Runs code locally from natural language instructions |
| Continue | Open-source AI code assistant | Custom autocomplete and chat inside IDE |

Sources: [README.md:166-184]()

### Code Generation Process

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant C as "Coding Assistant"
    participant IDE as "IDE/Editor"
    
    D->>C: "Create a function to sort an array"
    Note over C: Processes natural language
    C->>IDE: Generates code snippet
    D->>C: "Add error handling"
    C->>IDE: Updates code with error handling
    D->>IDE: Makes manual adjustments
    D->>C: "Explain this code"
    C->>D: Provides explanation
```

Sources: [README.md:166-184]()

## Developer Tools

Developer tools provide frameworks, libraries, and platforms that help integrate AI capabilities into development workflows. These range from LLM access tools to specialized frameworks for building AI-enabled applications.

```mermaid
graph TD
    subgraph "Developer Tools Ecosystem"
        LF["LLM Frameworks"] --> |"Enable building"| AIA["AI Applications"]
        OBS["Observability Tools"] --> |"Monitor"| AIA
        IDEs["AI-Enhanced IDEs"] --> |"Streamline"| DEV["Development Process"]
        PLAT["AI Development Platforms"] --> |"Facilitate"| DEV
        FR["Framework Repositories"] --> |"Provide infrastructure for"| AIA
    end
```

Sources: [README.md:186-206]()

### Key Developer Tools

| Tool | Type | Description |
|------|------|-------------|
| co:here | LLM API | Access to advanced Large Language Models and NLP tools |
| Haystack | Framework | Building NLP applications with language models |
| LangChain | Framework | Developing applications powered by language models |
| gpt4all | Chat Framework | Chatbot trained on assistant data including code |
| LLM App | Pipeline Library | Building real-time LLM-enabled data pipelines |
| LMQL | Query Language | Language for querying large language models |
| LlamaIndex | Data Framework | Building LLM applications over external data |
| Phoenix | Observability | ML monitoring and fine-tuning in notebook environment |
| Cursor | IDE | AI-enhanced IDE built for pair-programming |
| Symboli AI | Framework | Neuro-symbolic framework for LLM applications |
| Vanna.ai | RAG Framework | Python framework for SQL generation |
| Portkey | Platform | LLMOps platform for monitoring, caching, and management |
| agenta | Platform | End-to-end LLMOps for prompt engineering and deployment |
| llama.cpp | Inference | C/C++ inference of Meta's LLaMA model and others |
| OpenRouter | Unified API | A unified interface for accessing multiple LLMs |

Sources: [README.md:186-206]()

### LLM Development Workflow

```mermaid
flowchart LR
    subgraph "LLM Application Development"
        DEV["Developer"] --> |"Uses"| FRAM["Frameworks\n(LangChain, LlamaIndex)"]
        DEV --> |"Monitors with"| OBS["Observability Tools\n(Phoenix)"]
        DEV --> |"Codes in"| IDE["AI IDEs\n(Cursor)"]
        FRAM --> |"Builds"| APP["AI Application"]
        APP --> |"Deployed via"| DEPLOY["Deployment Tools\n(agenta, Portkey)"]
        APP --> |"Accesses"| LLM["LLM Providers\n(OpenRouter, co:here)"]
    end
```

Sources: [README.md:186-206]()

## Playgrounds

Playgrounds are interactive environments where developers can experiment with AI models for code generation without building full applications. They provide a safe space to test prompts and understand model capabilities.

```mermaid
graph TD
    subgraph "AI Code Playground Ecosystem"
        D["Developer"] --> |"Interacts with"| P["Playgrounds"]
        P --> |"Experiment with"| OAI["OpenAI Playground"]
        P --> |"Test on"| GAS["Google AI Studio"]
        P --> |"Try"| GHM["GitHub Models"]
        OAI --> |"Generates"| CODE["Code Output"]
        GAS --> |"Produces"| CODE
        GHM --> |"Creates"| CODE
        CODE --> |"Refines"| D
    end
```

Sources: [README.md:208-211]()

### Available Playgrounds

| Playground | Provider | Focus |
|------------|----------|-------|
| OpenAI Playground | OpenAI | Experimentation with GPT models for code generation |
| Google AI Studio | Google | Prototyping with Gemini and experimental models |
| GitHub Models | GitHub | Finding and experimenting with AI models for generative AI applications |

Sources: [README.md:208-211]()

## Local LLM Deployment

Local LLM deployment tools allow developers to run large language models on their own hardware, providing privacy, customization, and offline capabilities for development workflows.

```mermaid
flowchart TD
    subgraph "Local LLM Deployment Architecture"
        DEV["Developer"] --> |"Installs"| DEPLOY["Deployment Tools"]
        DEPLOY --> |"Sets up"| OLLAMA["Ollama"]
        DEPLOY --> |"Configures"| OWU["Open WebUI"]
        DEPLOY --> |"Uses"| JAN["Jan"]
        DEPLOY --> |"Employs"| MSTY["Msty"]
        DEPLOY --> |"Runs"| PYGPT["PyGPT"]
        DEPLOY --> |"Utilizes"| LLMCLI["LLM CLI"]
        
        OLLAMA --> |"Runs models"| LOCAL["Local LLM Instance"]
        OWU --> |"Provides interface for"| LOCAL
        JAN --> |"Manages"| LOCAL
        MSTY --> |"Controls"| LOCAL
        PYGPT --> |"Interacts with"| LOCAL
        LLMCLI --> |"Commands"| LOCAL
        
        LOCAL --> |"Generates"| CODE["Code & Responses"]
        CODE --> |"Used by"| DEV
    end
```

Sources: [README.md:213-219]()

### Local LLM Tools

| Tool | Type | Key Capabilities |
|------|------|------------------|
| Ollama | Model runner | Running large language models locally with minimal setup |
| Open WebUI | Interface | Extensible, feature-rich self-hosted AI platform for offline use |
| Jan | Management tool | Run LLMs locally or connect to remote AI APIs |
| Msty | Interface | Straightforward interface for local and online AI models |
| PyGPT | Desktop assistant | Personal AI assistant with chat, vision, and voice control |
| LLM | CLI utility | Command-line interface for interacting with local and remote LLMs |

Sources: [README.md:213-219]()

## Integration with Development Workflow

The following diagram illustrates how various coding resources integrate into a typical development workflow:

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant CA as "Coding Assistant"
    participant DT as "Developer Tools"
    participant LLM as "Local LLM"
    participant PG as "Playground"
    participant REPO as "Code Repository"
    
    DEV->>PG: Experiment with prompts
    PG->>DEV: Learn optimal patterns
    
    DEV->>CA: Request code generation
    CA->>DEV: Generate code snippets
    
    DEV->>LLM: Set up local environment
    LLM->>DEV: Provide private AI capabilities
    
    DEV->>DT: Integrate with dev workflow
    DT->>DEV: Enhance productivity
    
    DEV->>REPO: Commit AI-assisted code
    
    Note over DEV,REPO: Continuous feedback loop
```

Sources: [README.md:163-219]()

## Use Cases and Applications

Different coding resources are suited for different development scenarios:

| Scenario | Recommended Resources | Benefits |
|----------|----------------------|----------|
| Code generation | GitHub Copilot, OpenAI Codex, Ghostwriter | Rapid translation of requirements to code |
| Application development | LangChain, LlamaIndex, gpt4all | Building LLM-powered applications |
| Learning & experimentation | Playgrounds, LMQL | Understanding model capabilities |
| Private/offline development | Ollama, Jan, PyGPT | Data privacy and offline capabilities |
| Code documentation | Stenography, Mintlify | Automating documentation generation |
| Code review | PR-Agent, CodiumAI | Automated code analysis and testing |
| SQL generation | AI2sql, Vanna.ai | Simplified database interactions |
| Full application generation | MetaGPT, GPT Engineer | End-to-end application creation |

Sources: [README.md:166-219]()

## Relationships Between Coding Resources

```mermaid
graph TD
    subgraph "Coding Resource Relationships"
        CA["Coding Assistants"] --- DT["Developer Tools"]
        CA --- LD["Local LLM Deployment"]
        PG["Playgrounds"] --- CA
        DT --- LD
        
        CA -->|"Uses"| LLM["Large Language Models"]
        DT -->|"Builds with"| LLM
        PG -->|"Experiments with"| LLM
        LD -->|"Runs"| LLM
        
        APPS["Applications"] --- |"Built using"| DT
        APPS --- |"Generated by"| CA
        WORKFLOW["Developer Workflow"] --- |"Enhanced by"| CA
        WORKFLOW --- |"Supported by"| DT
        WORKFLOW --- |"Experimentation in"| PG
        WORKFLOW --- |"Privacy via"| LD
    end
```

Sources: [README.md:163-219]()

By leveraging these coding and development resources, developers can significantly enhance their productivity, automate repetitive tasks, and build AI-powered applications more efficiently.

---

# Page: Image Generation Resources

# Image Generation Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of image generation resources cataloged in the awesome-generative-ai repository. It covers AI models that generate images from text prompts, services built on these models, libraries of prompts and images, and specialized tools for graphic design powered by generative AI.

For information about video and audio generation technologies, see [Video and Audio Generation](#2.4).

## Image Generation Models

The foundation of generative AI for images are models that translate text descriptions or other inputs into visual outputs. The repository tracks several key models:

### Overview of Major Models

| Model | Developer | Access | Key Features |
|-------|-----------|--------|-------------|
| DALL·E 2 | OpenAI | Commercial API | High photorealism, editing capabilities |
| Stable Diffusion | Stability AI | Open Source | Community support, customizable, free local use |
| Midjourney | Midjourney Inc. | Discord/Subscription | Artistic style, intuitive interface |
| Imagen | Google | Research (limited) | Advanced text understanding |
| Make-A-Scene | Meta | Research | Combines text and sketches for control |
| DragGAN | NVIDIA/Max Planck Institute | Research/GitHub | Interactive point-based manipulation |

Stable Diffusion stands out as the only fully open-source option among the major models, enabling developers to run it locally or build custom applications.

Sources: [README.md:244-251]()

## Repository Structure: Image Generation Categories

```mermaid
graph TD
    README["README.md/Image_Section"] --> ModelSection["Models_Section"]
    README --> ServicesSection["Services_Section"]
    README --> GraphicDesignSection["GraphicDesign_Section"]
    README --> ImageLibrariesSection["ImageLibraries_Section"]
    README --> ModelLibrariesSection["ModelLibraries_Section"]
    README --> SDResourcesSection["StableDiffusion_Resources_Section"]
    
    ModelSection --> DALLE["DALL·E_2"]
    ModelSection --> SD["Stable_Diffusion"]
    ModelSection --> Midjourney["Midjourney"]
    ModelSection --> Imagen["Imagen"]
    ModelSection --> MakeAScene["Make-A-Scene"]
    ModelSection --> DragGAN["DragGAN"]
    
    ServicesSection --> CraiyonService["Craiyon"]
    ServicesSection --> DreamStudioService["DreamStudio"]
    ServicesSection --> ArtbreederService["Artbreeder"]
    ServicesSection --> GauGAN2Service["GauGAN2"]
    ServicesSection --> MagicEraserService["Magic_Eraser"]
    
    GraphicDesignSection --> BrandmarkTool["Brandmark"]
    GraphicDesignSection --> GammaTool["Gamma"]
    GraphicDesignSection --> MSDesignerTool["Microsoft_Designer"]
    
    ImageLibrariesSection --> LexicaLib["Lexica"]
    ImageLibrariesSection --> OpenArtLib["OpenArt"]
    ImageLibrariesSection --> PromptHeroLib["PromptHero"]
    ImageLibrariesSection --> PromptBaseLib["PromptBase"]
    
    ModelLibrariesSection --> CivitaiLib["Civitai"]
    ModelLibrariesSection --> SDModelsLib["Stable_Diffusion_Models"]
    
    SDResourcesSection --> StableHordeRes["Stable_Horde"]
    SDResourcesSection --> DiffusionDBRes["DiffusionDB"]
    SDResourcesSection --> PublicPromptsRes["PublicPrompts"]
    SDResourcesSection --> StableboostRes["Stableboost"]
    SDResourcesSection --> HFCourseRes["HuggingFace_Course"]
```

Sources: [README.md:242-306]()

## Image Generation Services

Various services provide user-friendly interfaces to these image generation models:

### Popular Web-Based Services

* **Craiyon** (formerly DALL-E mini): Accessible text-to-image generation
* **DreamStudio**: Interface for Stable Diffusion
* **Playground**: Free-to-use online AI image creator
* **Leonardo AI**: Production-quality visual assets generator
* **Ideogram**: Text-to-image platform focused on creative expression
* **Bing Image Creator**: Microsoft's DALLE-3 based generator

### Specialized Services

* **Magic Eraser**: Removes unwanted elements from images
* **PhotoRoom**: Product and portrait picture creation
* **Ponzu**: AI logo generator
* **Avatar AI** and **Lensa**: Custom avatar generation
* **RunDiffusion**: Cloud-based workspace for AI art
* **KREA**: Generates visuals matching your styles or concepts
* **Recraft**: Generation of vector art, illustrations, and icons

Sources: [README.md:255-280]()

## Technical Architecture: Image Generation Pipeline

```mermaid
flowchart TD
    UserInput["User_Input"] --> TextPrompt["Text_Prompt"]
    UserInput --> ImageInput["Image_Input"]
    
    TextPrompt --> TextEncoder["Text_Encoder_Module"]
    ImageInput --> ImageEncoder["Image_Encoder_Module"]
    
    TextEncoder --> LatentSpace["Latent_Space_Representation"]
    ImageEncoder --> LatentSpace
    
    LatentSpace --> DiffusionModel["Diffusion_Model_Process"]
    DiffusionModel --> NoisePrediction["Noise_Prediction_Step"]
    NoisePrediction --> DenoisingProcess["Denoising_Loop"]
    DenoisingProcess --> LatentImage["Latent_Image_Output"]
    LatentImage --> Decoder["VAE_Decoder"]
    Decoder --> FinalImage["Generated_Image_Result"]
    
    subgraph "Model_Implementations"
        DALLE_Implementation["DALLE_Implementation"]
        SD_Implementation["StableDiffusion_Implementation"]
        Midjourney_Implementation["Midjourney_Implementation"]
    end
    
    DiffusionModel --> DALLE_Implementation
    DiffusionModel --> SD_Implementation
    DiffusionModel --> Midjourney_Implementation
    
    subgraph "Service_APIs"
        OpenAI_API["OpenAI_API"]
        StabilityAI_API["StabilityAI_API"]
        Midjourney_Discord["Midjourney_Discord"]
    end
    
    DALLE_Implementation --> OpenAI_API
    SD_Implementation --> StabilityAI_API
    Midjourney_Implementation --> Midjourney_Discord
    
    subgraph "End_User_Services"
        DALLE_Website["DALLE_Website"]
        DreamStudio["DreamStudio"]
        MJ_Bot["MJ_Discord_Bot"]
        SD_WebUIs["SD_WebUIs"]
    end
    
    OpenAI_API --> DALLE_Website
    StabilityAI_API --> DreamStudio
    Midjourney_Discord --> MJ_Bot
    SD_Implementation --> SD_WebUIs
```

Sources: [README.md:244-280]()

## Graphic Design Tools

Several tools focus specifically on applying generative AI to graphic design tasks:

* **Brandmark**: AI-based logo design tool
* **Gamma**: Creates presentations and webpages with automated formatting and design
* **Microsoft Designer**: Quick design tool from Microsoft

These tools integrate image generation capabilities with specific design contexts and templates to produce usable marketing materials, presentations, and brand assets.

Sources: [README.md:282-285]()

## Image and Prompt Libraries

As the community has grown around AI image generation, several libraries have emerged to catalog prompts and generated images:

### Image Search Engines

* **Lexica**: Search engine specifically for Stable Diffusion images and prompts
* **OpenArt**: Search 10M+ prompts for Stable Diffusion and DALL·E 2
* **PromptHero**: Search prompts across multiple models
* **PromptBase**: Marketplace for buying and selling quality prompts

These libraries serve as inspiration for prompt engineering and help users understand how different text inputs affect generated outputs.

Sources: [README.md:289-293]()

## Model Libraries

For those working directly with models, especially customized variants of Stable Diffusion:

* **Civitai**: Community-driven AI model sharing platform with thousands of custom models
* **Stable Diffusion Models**: A comprehensive list of Stable Diffusion checkpoints

These resources enable technical users to find and use specialized models trained for particular styles, subjects, or quality improvements.

Sources: [README.md:296-298]()

## Stable Diffusion Resources

As the most accessible open-source image generation model, Stable Diffusion has developed a rich ecosystem of supporting tools:

* **Stable Horde**: A crowdsourced distributed cluster of Stable Diffusion workers
* **DiffusionDB**: A list of public apps, developer tools, guides and plugins
* **PublicPrompts**: A collection of free prompts for Stable Diffusion
* **Stableboost**: A web UI for batch image generation
* **Hugging Face Diffusion Models Course**: Educational materials for learning about diffusion models

Sources: [README.md:300-306]()

## Image Generation Workflows

```mermaid
graph TD
    Start["Start_Image_Generation_Process"] --> SelectModel["Select_Model"]
    SelectModel --> FormulatePrompt["Formulate_Prompt"]
    FormulatePrompt --> SetParameters["Set_Generation_Parameters"]
    SetParameters --> GenerateImage["Generate_Image"]
    GenerateImage --> EvaluateResult["Evaluate_Result"]
    EvaluateResult --> Decision{"Satisfactory?"}
    Decision -->|"No"| RefinePrompt["Refine_Prompt"]
    Decision -->|"Yes"| FinalProcessing["Final_Processing"]
    RefinePrompt --> FormulatePrompt
    
    subgraph "Prompt_Engineering"
        FormulatePrompt
        RefinePrompt
        PromptLibrary["Reference_Prompt_Library"]
    end
    
    subgraph "Parameter_Tuning"
        SetParameters
        SamplerSelection["Sampler_Selection"]
        StepCount["Step_Count_Setting"]
        GuidanceScale["Guidance_Scale_Setting"]
        SeedValue["Seed_Value_Setting"]
    end
    
    subgraph "Output_Refinement"
        FinalProcessing
        Upscaling["Image_Upscaling"]
        FaceRestoration["Face_Restoration"]
        ColorAdjustment["Color_Adjustment"]
    end
    
    PromptLibrary --> FormulatePrompt
    
    SetParameters --> SamplerSelection
    SetParameters --> StepCount
    SetParameters --> GuidanceScale
    SetParameters --> SeedValue
    
    FinalProcessing --> Upscaling
    FinalProcessing --> FaceRestoration
    FinalProcessing --> ColorAdjustment
```

Sources: [README.md:244-306]()

## Best Practices for Image Generation

Based on the tools and models listed in the repository, several best practices emerge for effective image generation:

1. **Prompt Engineering**: Learn to write effective prompts that clearly communicate your visual intent
2. **Iterative Approach**: Use generated images as inspiration for refining prompts
3. **Model Selection**: Choose the appropriate model based on your specific needs:
   - DALL·E for photorealism and accuracy
   - Midjourney for artistic style
   - Stable Diffusion for customization and control
4. **Local vs. Cloud**: Decide between running models locally (more control, potentially slower) or using cloud services (faster, less control)
5. **Community Resources**: Leverage prompt libraries and model repositories to build on others' work

The ecosystem of image generation tools continues to evolve rapidly, with new models and services emerging regularly. This document provides a snapshot of the current landscape as tracked by the awesome-generative-ai repository.

Sources: [README.md:242-306]()

---

# Page: Video and Audio Generation

# Video and Audio Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of video and audio generation resources within the Awesome Generative AI repository. These technologies enable the creation of realistic video content, virtual avatars, animations, synthesized speech, transcription services, and AI-generated music. For information about image generation resources, see [Image Generation Resources](#2.3).

## Overview of Video and Audio Generation

Video and audio generation represents a significant branch of generative AI, enabling the transformation of text prompts, images, or other inputs into dynamic audiovisual content. These technologies have rapidly evolved from simple text-to-speech systems to sophisticated tools capable of creating lifelike videos, photorealistic avatars, and high-quality music compositions.

```mermaid
graph TD
    subgraph "Video and Audio Generation Domain"
        A["Generative AI for Media"] --> B["Video Generation"]
        A --> C["Audio Generation"]
        
        B --> B1["General Video Tools"]
        B --> B2["Avatar Generation"]
        B --> B3["Animation Tools"]
        
        C --> C1["Text-to-Speech"]
        C --> C2["Speech-to-Text"]
        C --> C3["Music Generation"]
    end
```

Sources: [README.md:307-363]()

## Video Generation Technologies

Video generation tools use AI to transform text prompts, static images, or other inputs into dynamic video content. These range from simple text-to-video generators to sophisticated systems capable of creating photorealistic animations and scenes.

### Core Video Generation Tools

The repository includes various video generation platforms with different capabilities and specializations:

| Tool | Primary Function | Key Features |
|------|-----------------|--------------|
| Runway | Content creation suite | Real-time collaboration, precision editing |
| Synthesia | Text-to-video conversion | AI-driven video creation from text |
| Pika | Idea-to-video platform | Motion generation from creative concepts |
| Sora | Text-to-video model | Creates realistic scenes from text instructions |
| Luma Dream Machine | AI video generator | High-quality video creation from text and images |
| Infinity AI | Video foundation model | Character creation and animation |

These tools represent a spectrum of approaches to video generation, from enterprise-focused platforms like Synthesia to cutting-edge research models like OpenAI's Sora.

```mermaid
flowchart TD
    subgraph "Video Generation Pipeline"
        Input["Input Sources"] --> Processing["AI Processing"]
        Processing --> Output["Output Media"]
        
        Input --> I1["Text Prompts"]
        Input --> I2["Image References"]
        Input --> I3["Style Guides"]
        
        Processing --> P1["Runway"]
        Processing --> P2["Synthesia"]
        Processing --> P3["Pika"]
        Processing --> P4["Sora"]
        Processing --> P5["Luma Dream Machine"]
        
        Output --> O1["Short Films"]
        Output --> O2["Marketing Videos"]
        Output --> O3["Educational Content"]
        Output --> O4["Visual Effects"]
    end
```

Sources: [README.md:309-322]()

### Virtual Avatars

Avatar generation represents a specialized subset of video generation, focused on creating digital humans that can speak, emote, and interact with users:

| Tool | Primary Function |
|------|-----------------|
| D-ID | Interactive talking avatars |
| HeyGen | Script-to-video with AI avatars |
| RenderNet | Character generation with composition control |

These tools are particularly useful for creating presentation videos, virtual spokespeople, and interactive customer service agents.

Sources: [README.md:324-327]()

### Animation Technologies

Animation tools leverage AI to simplify the traditionally labor-intensive process of animating characters and scenes:

- **Wonder Dynamics**: Specializes in effortless animation, lighting, and composition of CG characters into live scenes

This category represents the intersection of traditional visual effects techniques with modern AI approaches to streamline workflows.

Sources: [README.md:329-331]()

## Audio Generation Technologies

Audio generation encompasses several distinct subcategories, each addressing different aspects of sound creation and processing.

### Text-to-Speech Systems

Text-to-speech (TTS) technology converts written text into natural-sounding spoken words. Modern TTS systems have dramatically improved in realism and emotional range:

| Tool | Key Features |
|------|-------------|
| Eleven Labs | AI voice generation with emotional range |
| Resemble AI | Voice cloning and generation |
| WellSaid | Real-time text-to-voice conversion |
| Play.ht | AI voice generation for content creators |
| VALL-E X | Cross-lingual speech synthesis |
| TorToiSe | Multi-voice quality-focused system (open source) |
| Bark | Transformer-based text-to-audio model (open source) |

```mermaid
flowchart LR
    subgraph "Text-to-Speech Pipeline"
        Input["Text Input"] --> Processing["TTS Processing"]
        Processing --> Output["Audio Output"]
        
        Processing --> P1["Commercial Solutions"]
        Processing --> P2["Open Source Solutions"]
        
        P1 --> C1["ElevenLabs"]
        P1 --> C2["ResembleAI"]
        P1 --> C3["WellSaid"]
        
        P2 --> O1["TorToiSe"]
        P2 --> O2["Bark"]
    end
```

Sources: [README.md:336-345]()

### Speech-to-Text Systems

Speech-to-text (STT) or speech recognition technologies convert spoken language into written text, enabling transcription, accessibility features, and voice command processing:

| Tool | Key Features |
|------|-------------|
| Whisper | Robust speech recognition via large-scale weak supervision (open source) |
| Wispr Flow | Voice dictation for any application |
| Vibe Transcribe | Audio and video transcription solution (open source) |
| whisper.cpp | C/C++ port of OpenAI's Whisper model (open source) |

These tools vary in their deployment methods and performance characteristics, with some optimized for local processing and others for cloud-based applications.

Sources: [README.md:347-351]()

### Music Generation

Music generation systems create original musical compositions based on text prompts, style references, or other parameters:

| Tool | Primary Function |
|------|-----------------|
| Harmonai | Open-source generative audio tools |
| Mubert | Royalty-free music ecosystem |
| MusicLM | Text-to-music generation (Google Research) |
| AudioCraft | Comprehensive audio generation framework (Meta) |
| Stable Audio | Music and sound effect generation (Stability AI) |
| AIVA | Music generation with 250+ styles |
| Suno AI | No-instrument music creation platform |
| Udio | Music creation and sharing platform |

```mermaid
flowchart TD
    subgraph "Music Generation Ecosystem"
        Input["Input Parameters"] --> Models["Generation Models"]
        Models --> Output["Output Formats"]
        
        Input --> I1["Text Descriptions"]
        Input --> I2["Style References"]
        Input --> I3["Mood Indicators"]
        
        Models --> M1["AudioCraft/MusicGen"]
        Models --> M2["Stable Audio"]
        Models --> M3["MusicLM"]
        Models --> M4["Suno AI"]
        
        Output --> O1["Complete Compositions"]
        Output --> O2["Instrumental Tracks"]
        Output --> O3["Sound Effects"]
        Output --> O4["Ambient Soundscapes"]
    end
```

Sources: [README.md:354-363]()

## Integration with Other Generative AI Technologies

Video and audio generation technologies frequently work in conjunction with other generative AI systems to create more comprehensive media solutions.

```mermaid
graph TD
    subgraph "Cross-Modal Generative AI Integration"
        VidAudio["Video & Audio Generation"] --- Text["Text Generation"]
        VidAudio --- Image["Image Generation"]
        VidAudio --- Code["Coding Assistance"]
        
        VidAudio --> VA1["Video Tools"]
        VidAudio --> VA2["Avatar Systems"]
        VidAudio --> VA3["TTS Systems"]
        VidAudio --> VA4["Music Generation"]
        
        Text --> T1["LLMs"]
        Text --> T2["Chatbots"]
        
        Image --> I1["Diffusion Models"]
        Image --> I2["GAN-based Systems"]
        
        VA1 --- T1
        VA1 --- I1
        VA2 --- I1
        VA3 --- T1
        VA4 --- T2
    end
```

Sources: [README.md:11-20](), [README.md:307-363]()

## Key Technological Advances

The development of video and audio generation has been marked by several milestone achievements:

1. **Text-to-speech evolution** - From robotic speech to emotionally nuanced voice synthesis
2. **Avatar generation** - Increasing photorealism and natural movement in digital humans
3. **Video synthesis** - Progression from stitching techniques to coherent scene generation
4. **Cross-modal integration** - Combining text, image, and audio generation into unified systems

OpenAI's Sora (announced February 2024) represents a significant advance in text-to-video generation, demonstrating the ability to create coherent, extended video sequences from text prompts.

Sources: [README.md:30-41](), [README.md:307-363]()

## Open Source vs. Commercial Solutions

The video and audio generation landscape includes both proprietary commercial platforms and open-source alternatives:

| Category | Commercial Examples | Open Source Examples |
|----------|---------------------|---------------------|
| Text-to-Speech | Eleven Labs, Resemble AI | TorToiSe, Bark |
| Speech-to-Text | Wispr Flow | Whisper, whisper.cpp |
| Music Generation | AIVA, Suno AI | AudioCraft, Harmonai |
| Video Generation | Runway, Synthesia | Limited options |

Open source solutions are more prevalent in audio generation than in video generation, reflecting the relative computational complexity and maturity of these technologies.

Sources: [README.md:307-363]()

---

# Page: Learning Resources and Communities

# Learning Resources and Communities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page catalogs the educational resources, courses, guides, and community hubs available for learning about generative AI within the awesome-generative-ai repository. These resources provide structured knowledge and practical guidance for practitioners at all levels, from beginners to advanced users, who want to effectively utilize generative AI technologies.

## Overview of Learning Resources Ecosystem

The generative AI learning ecosystem consists of various types of educational materials, from structured courses to practical guides and community-driven knowledge bases. This section provides a comprehensive collection of resources to help users understand and effectively leverage generative AI technologies.

```mermaid
flowchart LR
    subgraph "Learning Resources Ecosystem"
        A["Prompt Engineering\nResources"] --> B["General Learning\nResources"]
        C["Specialized Guides"] --> B
        D["Community Lists"] --> B
        E["Tools for Learning"] --> B
        F["ChatGPT-specific\nResources"] --> B
    end
    
    B --> G["Practical\nApplication"]
    B --> H["Skill\nDevelopment"]
    B --> I["Knowledge\nBuilding"]
```

Sources: [README.md:379-387]()

## Core Educational Resources

The repository includes several foundational educational resources that provide structured learning pathways for understanding generative AI concepts and techniques.

| Resource | Provider | Focus Area | Type |
|----------|----------|------------|------|
| [Learn Prompting](https://learnprompting.org/) | Community-driven | AI Communication | Open course |
| [Prompt Engineering Guide](https://github.com/dair-ai/Prompt-Engineering-Guide) | DAIR.AI | Prompt Engineering | Guide & resources |
| [ChatGPT Prompt Engineering for Developers](https://www.deeplearning.ai/short-courses/chatgpt-prompt-engineering-for-developers/) | DeepLearning.AI & OpenAI | Developer-focused prompt engineering | Short course |
| [OpenAI Cookbook](https://github.com/openai/openai-cookbook) | OpenAI | OpenAI API usage | Examples & guides |
| [OpenAI Prompt Engineering Guide](https://platform.openai.com/docs/guides/prompt-engineering) | OpenAI | LLM optimization | Strategies & tactics |
| [Anthropic Courses](https://github.com/anthropics/courses) | Anthropic | AI usage & capabilities | Educational courses |

Sources: [README.md:381-387]()

## Prompt Engineering Resources

Prompt engineering has emerged as a critical skill for effectively using generative AI models. The repository contains several dedicated resources for mastering this discipline.

```mermaid
graph TD
    subgraph "Prompt Engineering Learning Path"
        A["Basic Concepts"] --> B["Intermediate Techniques"]
        B --> C["Advanced Strategies"]
    end
    
    subgraph "Key Resources"
        D["LearnPrompting.org"] --> A
        E["OpenAI Prompt Engineering Guide"] --> B
        F["DeepLearning.AI Course"] --> B
        G["DAIR.AI Prompt Engineering Guide"] --> C
        H["PromptPerfect Tool"] --> C
    end
    
    subgraph "Application Areas"
        I["Text Generation"]
        J["Image Generation"]
        K["Code Assistance"]
        L["Agent Prompting"]
    end
    
    C --> I
    C --> J
    C --> K
    C --> L
```

Prompt engineering has become increasingly important as it allows users to effectively communicate with AI systems to achieve desired outputs. The resources in this repository provide comprehensive guidance on developing this skill, from basic concepts to advanced techniques for specific applications.

Sources: [README.md:381-386]()

## Curated Lists and Collections

The repository includes links to several other curated lists and collections of generative AI resources, providing additional pathways for learning and discovery.

| List Name | Focus | Maintainer/Creator |
|-----------|-------|-------------------|
| [Tools and Resources for AI Art](https://pharmapsychotic.com/tools.html) | AI Art Generation | @pharmapsychotic |
| [The Generative AI Application Landscape](https://twitter.com/sonyatweetybird/status/1584580362339962880) | Generative AI Ecosystem | Sonya Huang (Sequoia Capital) |
| [Startups - @builtwithgenai](https://airtable.com/shr6nfE9FOHp17IjG/tblL3ekHZfkm3p6YT) | Generative AI Startups | @builtwithgenai |
| [The Generative AI Index](https://airtable.com/shrH4REIgddv8SzUo/tbl5dsXdD1P859QLO) | Comprehensive Resource Index | Scale Venture Partners |
| [Generative AI for Games](https://twitter.com/gwertz/status/1593268767269670912) | Gaming Applications | a16z |
| [Generative Deep Art](https://github.com/filipecalegario/awesome-generative-deep-art) | Artistic Applications | @filipecalegario |
| [Open LLMs](https://github.com/eugeneyan/open-llms) | Open Source LLMs | @eugeneyan |

These curated lists serve as specialized entry points into different aspects of the generative AI landscape, complementing the main repository structure.

Sources: [README.md:389-401]()

## ChatGPT-Specific Resources

Given the significance of ChatGPT in popularizing generative AI, the repository includes a dedicated section for ChatGPT-specific learning resources.

```mermaid
graph TD
    subgraph "ChatGPT Learning Resources"
        A["Awesome ChatGPT\n(humanloop/awesome-chatgpt)"] --> B["General ChatGPT\nResources"]
        C["Awesome ChatGPT Prompts\n(f/awesome-chatgpt-prompts)"] --> D["Prompt Collections"]
        E["FlowGPT"] --> D
        F["ChatGPT Prompts for Data Science"] --> G["Domain-Specific\nResources"]
        H["Awesome ChatGPT\n(sindresorhus/awesome-chatgpt)"] --> B
    end
    
    B --> I["Practical Applications"]
    D --> I
    G --> I
```

These resources provide specialized guidance for effectively using ChatGPT, from general usage to domain-specific applications and prompt collections that can serve as templates or inspiration.

Sources: [README.md:403-409]()

## Integration with Main Repository Structure

The Learning Resources section serves as a crucial component within the broader framework of the awesome-generative-ai repository, providing educational foundations that support the practical application of tools in other sections.

```mermaid
graph TD
    subgraph "Awesome Generative AI Repository"
        A["Main Generative AI Resources"] --> B["Text Generation\nResources"]
        A --> C["Coding and Development\nResources"]
        A --> D["Image Generation\nResources"]
        A --> E["Video and Audio\nGeneration"]
        A --> F["Learning Resources\nand Communities"]
        
        G["Recommended Reading"] --> A
        H["Discoveries List"] --- A
        I["Contributing Guidelines"] --- A
    end
    
    subgraph "Learning Resources Components"
        F --> J["Prompt Engineering\nGuides"]
        F --> K["Courses and\nTutorials"]
        F --> L["Community Lists"]
        F --> M["Tools for Learning"]
        F --> N["ChatGPT-specific\nResources"]
    end
    
    J --> B
    J --> C
    J --> D
    J --> E
    K --> B
    K --> C
    K --> D
    K --> E
```

The Learning Resources section provides the foundational knowledge needed to effectively utilize the tools and technologies listed in other sections of the repository. By understanding the principles and techniques covered in these educational resources, users can more effectively leverage the specific generative AI applications cataloged throughout the repository.

Sources: [README.md:9-20](), [README.md:379-409]()

## Relationship to External Communities

The learning resources in this repository connect users to broader generative AI communities and ecosystems, facilitating ongoing learning and collaboration.

| Community Type | Examples | Value Provided |
|----------------|----------|----------------|
| GitHub Communities | Awesome lists, Open source projects | Code examples, Implementation guidance |
| Education Platforms | DeepLearning.AI, OpenAI guides | Structured learning paths |
| Forums & Discussion | FlowGPT | Peer learning, Prompt sharing |
| Industry Resources | Sequoia Capital landscape, a16z resources | Market insights, Application ideas |
| Developer Tools | PromptPerfect | Practical skill development |

By connecting to these external communities through the curated resources, users can extend their learning beyond the repository itself and stay current with the rapidly evolving generative AI landscape.

Sources: [README.md:389-409]()

## Practical Application Path

The learning resources in this repository can be used to construct a practical learning path for generative AI practitioners:

1. Start with foundational resources like Learn Prompting and OpenAI's guides
2. Practice prompt engineering techniques using the specialized guides
3. Explore domain-specific applications through the curated lists
4. Join communities like FlowGPT to learn from peers
5. Apply knowledge to specific generative AI tools cataloged in other sections of the repository

This progressive learning approach enables users to build skills systematically while connecting theory to practical applications.

Sources: [README.md:381-387](), [README.md:403-409]()

---

# Page: Discoveries List

# Discoveries List

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DISCOVERIES.md](DISCOVERIES.md)

</details>



## Overview and Purpose

The Discoveries List is a specialized showcase within the awesome-generative-ai repository that highlights emerging and innovative Generative AI projects. It serves as a secondary collection that complements the [Main Generative AI Resources](#2) list, providing space for projects that may not yet meet the criteria for main list inclusion but still demonstrate value, uniqueness, or innovation in the field.

This page explains the purpose, structure, and content of the Discoveries List, as well as how it integrates with the overall repository ecosystem. For information about contributing to the repository, including submission guidelines, see [Contributing to the Repository](#4).

Sources: [DISCOVERIES.md:1-5](), [CONTRIBUTING.md:31-35]()

## Relationship to Main Repository Structure

The Discoveries List plays a crucial role in maintaining an inclusive yet quality-focused resource collection. While the main list focuses on established, widely-recognized projects, the Discoveries List enables the repository to showcase a broader diversity of generative AI innovations.

```mermaid
flowchart TD
    subgraph "awesome-generative-ai Repository"
        README["README.md (Main List)"]
        DISCOVERIES["DISCOVERIES.md (Discoveries List)"]
        CONTRIBUTING["CONTRIBUTING.md (Contribution Guidelines)"]
        ARCHIVE["ARCHIVE.md (Archived Projects)"]
    end
    
    NewProject["New Project Submission"] --> CONTRIBUTING
    CONTRIBUTING --> DecisionProcess["Inclusion Decision Process"]
    DecisionProcess --> |"Meets main list criteria"| README
    DecisionProcess --> |"Meets quality standards\nbut not main list criteria"| DISCOVERIES
    README --> |"References"| DISCOVERIES
    DISCOVERIES --> |"Governed by"| CONTRIBUTING
```

The Discoveries List serves as an entry point for new projects, with some potentially graduating to the main list as they gain popularity or maintainer interest.

Sources: [CONTRIBUTING.md:19-29](), [DISCOVERIES.md:3-5]()

## Inclusion Criteria and Decision Process

Projects are included in the Discoveries List when they meet the general quality standards but don't yet fulfill the specific criteria for main list inclusion.

```mermaid
flowchart TD
    NewSubmission["New Project Submission"] --> QualityCheck{"Meets Quality\nStandards?"}
    
    subgraph "Quality Standards"
        Q1["Widely used and useful"]
        Q2["Actively maintained"]
        Q3["Well-documented"]
    end
    
    QualityCheck --> |"No"| Rejected["PR Rejected"]
    QualityCheck --> |"Yes"| MainListCheck{"Meets Main List\nCriteria?"}
    
    subgraph "Main List Criteria"
        C1["High interest (>1000 followers)"]
        C2["OR"]
        C3["Personally interesting to maintainer"]
    end
    
    MainListCheck --> |"Yes"| MainList["Added to Main List\n(README.md)"]
    MainListCheck --> |"No"| DiscoveriesList["Added to Discoveries List\n(DISCOVERIES.md)"]
```

This approach ensures that the repository remains inclusive while maintaining quality standards and prioritizing the most significant projects in the main list.

Sources: [CONTRIBUTING.md:11-29](), [CONTRIBUTING.md:31-35]()

## Structure and Organization

The Discoveries List follows a category-based organization similar to the main list, covering the full spectrum of generative AI technologies and applications.

```mermaid
graph TD
    Discovery["Discoveries List\n(DISCOVERIES.md)"]
    
    Discovery --> Text["Text Generation"]
    Discovery --> Code["Coding"]
    Discovery --> Agents["Agents"]
    Discovery --> Image["Image Generation"]
    Discovery --> Video["Video Generation"]
    Discovery --> Audio["Audio Generation"]
    Discovery --> Other["Other Resources"]
    Discovery --> Learning["Learning Resources"]
    Discovery --> Lists["More Lists"]
    
    Text --> T1["Models"]
    Text --> T2["Chatbots"]
    Text --> T3["Custom Interfaces"]
    Text --> T4["Search Engines"]
    Text --> T5["Writing Assistants"]
    Text --> T6["ChatGPT Extensions"]
    Text --> T7["Productivity Tools"]
    Text --> T8["Meeting Assistants"]
    Text --> T9["Academia"]
    
    Code --> C1["Coding Assistants"]
    Code --> C2["Developer Tools"]
    Code --> C3["Playgrounds"]
    Code --> C4["Local LLM Deployment"]
```

Each category contains entries following a consistent format: `[ProjectName](Link) - Description.`

Sources: [DISCOVERIES.md:7-19](), [DISCOVERIES.md:25-186]()

## Content Highlights

The Discoveries List includes a diverse range of generative AI projects across various domains. Here's a sampling of notable projects within key categories:

### Text Generation

The text generation section is the most extensive, covering various subcategories:

| Category | Example Projects |
|----------|-----------------|
| Models | SambaNova |
| Chatbots | PageLines, GPT for iPhone, AskVideo, Broken Bear |
| Writing Assistants | Yarnit, AI Story Generator, Regie.ai, Capitol AI |
| Productivity | Ready to Send, Kadoa, MagicSlides.app, MindMac |
| ChatGPT Extensions | AI Character for GPT, AI Summary Helper |

Sources: [DISCOVERIES.md:25-88]()

### Coding Tools

The Discoveries List features emerging AI-powered developer tools:

| Category | Example Projects |
|----------|-----------------|
| Coding Assistants | Safurai, AI Code Converter |
| Developer Tools | Makelog, Wilco Sierra, Vectara, GitPoet, Framer AI |
| Local LLM Deployment | Tools for running models locally |

Sources: [DISCOVERIES.md:89-112]()

### Media Generation

The Discoveries List includes numerous tools for generating various media types:

| Media Type | Example Projects |
|------------|-----------------|
| Image | AI Art Generator iOS App, ArtSmart, joliGEN, Human Generator |
| Video | Twelve Labs, invideo AI |
| Audio | Boomy, Soundraw |

Sources: [DISCOVERIES.md:119-159]()

### Learning Resources

The list also includes educational materials specific to generative AI:

- The AI-Powered Developer (book)
- Scrimba JavaScript courses on AI
- Learn AI-Assisted Python Programming (book)
- The Complete Obsolete Guide to Generative AI (book)

Sources: [DISCOVERIES.md:172-177]()

## Contributing to the Discoveries List

Anyone can contribute to the Discoveries List by submitting projects that meet the quality standards through pull requests. The process follows these steps:

```mermaid
sequenceDiagram
    participant Contributor
    participant Repository
    participant Maintainer
    
    Contributor->>Repository: Submit PR with new project
    Note over Contributor,Repository: Follow format: [ProjectName](Link) - Description.
    Repository->>Maintainer: PR review request
    Maintainer->>Maintainer: Evaluate quality standards
    Note over Maintainer: Check if widely used, actively maintained, well-documented
    
    alt Doesn't meet quality standards
        Maintainer->>Contributor: Reject PR
    else Meets quality standards
        Maintainer->>Maintainer: Evaluate main list criteria
        alt Meets main list criteria
            Maintainer->>Repository: Add to README.md
        else Doesn't meet main list criteria
            Maintainer->>Repository: Add to DISCOVERIES.md
        end
    end
    
    Repository->>Contributor: PR resolution feedback
```

Projects should be submitted to the appropriate category within the Discoveries List and follow the established format and quality guidelines.

Sources: [CONTRIBUTING.md:1-9](), [CONTRIBUTING.md:31-36]()

## Integration with Repository Workflow

The Discoveries List plays a specific role in the repository's overall workflow and content management system:

```mermaid
graph TD
    subgraph "Repository Content Flow"
        NewSubmission["New Project\nSubmission"]
        QualityFilter["Quality Standards\nFilter"]
        MainListCriteria["Main List\nCriteria Filter"]
        MainList["Main List\n(README.md)"]
        DiscoveriesList["Discoveries List\n(DISCOVERIES.md)"]
        Archive["Archive\n(ARCHIVE.md)"]
    end
    
    NewSubmission --> QualityFilter
    QualityFilter --> |"Passes"| MainListCriteria
    QualityFilter --> |"Fails"| Rejected["Rejected"]
    
    MainListCriteria --> |"Passes"| MainList
    MainListCriteria --> |"Fails"| DiscoveriesList
    
    MainList --> |"Project discontinued"| Archive
    DiscoveriesList --> |"Gains popularity"| MainList
    DiscoveriesList --> |"Project discontinued"| Archive
```

This workflow ensures that content moves appropriately between the various lists as project status and popularity evolve over time.

Sources: [CONTRIBUTING.md:19-29](), [DISCOVERIES.md:3-5]()

## Summary

The Discoveries List serves as a vital component of the awesome-generative-ai repository ecosystem, providing:

1. An inclusive platform for emerging and niche generative AI projects
2. A pathway for new projects to gain visibility before potentially becoming established enough for the main list
3. A comprehensive resource that complements the main list with a wider range of projects
4. A structured collection organized by technology type and application domain

This secondary list ensures that the repository can maintain high quality standards for the main list while still showcasing the diversity and innovation occurring across the generative AI field.

Sources: [DISCOVERIES.md:1-5](), [CONTRIBUTING.md:31-35]()

---

# Page: Contributing to the Repository

# Contributing to the Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document outlines the process for contributing to the awesome-generative-ai repository, including formatting requirements, quality standards, and the criteria for inclusion in either the main list or the discoveries list. For information about the specific resources included in the repository, see [Main Generative AI Resources](#2) and [Discoveries List](#3).

## Contribution Process Overview

The awesome-generative-ai repository maintains a curated collection of generative AI resources. Contributions are managed through GitHub pull requests and are evaluated based on specific criteria that determine whether they are included in the main list or the discoveries list.

### Contribution Workflow

```mermaid
flowchart TD
    A["Identify Project to Submit"] --> B["Format Entry According to Guidelines"]
    B --> C["Create Pull Request"]
    C --> D{"Review Against Quality Standards"}
    D -->|"Meets Standards"| E{"Evaluate for Main List Inclusion"}
    D -->|"Does Not Meet Standards"| F["PR Rejected"]
    E -->|"Meets Main List Criteria"| G["Added to Main List"]
    E -->|"Does Not Meet Main List Criteria"| H["Added to Discoveries List"]
```

Sources: [CONTRIBUTING.md:11-36]()

## Formatting Requirements

When submitting a new entry, all contributions must follow these specific formatting guidelines:

- Use the format: `[ProjectName](Link) - Description.`
- Add new entries to the bottom of their respective category
- Keep descriptions concise, clear, and straightforward
- End descriptions with a period
- Ensure your text editor removes trailing whitespace

Sources: [CONTRIBUTING.md:3-9]()

## Quality Standards

All projects submitted to the repository, regardless of which list they appear on, must meet these fundamental quality standards:

| Quality Standard | Description |
|------------------|-------------|
| Widely used | The project should be useful to the community |
| Actively maintained | The project should be regularly updated (at minimum, addressing open issues) |
| Well-documented | The project should have clear documentation |

Projects that fail to meet these quality standards will have their pull requests rejected.

Sources: [CONTRIBUTING.md:11-17]()

## Inclusion Decision Process

```mermaid
flowchart TD
    A["New Project Submission"] --> B{"Meets Quality Standards?"}
    B -->|No| C["Reject PR"]
    B -->|Yes| D{"Meets Main List Criteria?"}
    D -->|Yes| E["Include in Main List"]
    D -->|No| F["Include in Discoveries List"]
    
    subgraph "Main List Criteria"
        G["High general interest (>1000 followers)"]
        H["Personally interesting to maintainer"]
    end
    
    G -.-> D
    H -.-> D
```

Sources: [CONTRIBUTING.md:19-29]()

## Main List Inclusion Criteria

For a project to be included in the main list ([README.md]), it must meet at least one of these criteria:

1. **High general interest and significant followers**: The project should have at least 1,000 followers, demonstrating popularity and potential value to a large audience.

2. **Personally interesting to the maintainer**: The project should capture the interest of the repository maintainer, which may include innovative approaches, niche applications, or unique capabilities.

If a project meets quality standards but does not fulfill either of these criteria, it will be added to the Discoveries list instead.

Sources: [CONTRIBUTING.md:19-29]()

## Discoveries List Purpose

The Discoveries list serves as an inclusive showcase for the community, featuring a wide range of fascinating Generative AI projects that may not meet the inclusion criteria for the main list but are still valuable, unique, or innovative contributions to the field.

```mermaid
graph TD
    subgraph "Repository Structure"
        ML["Main List (README.md)"]
        DL["Discoveries List (DISCOVERIES.md)"]
    end
    
    QS["Quality Standards\n- Widely used\n- Actively maintained\n- Well-documented"] --> ML
    QS --> DL
    
    MLC["Main List Criteria\n- High interest (>1000 followers)\n- Interesting to maintainer"] --> ML
    
    subgraph "Project Types"
        PT1["Popular, established projects"]
        PT2["Innovative but newer projects"]
        PT3["Niche applications"]
        PT4["Emerging technologies"]
    end
    
    PT1 --> ML
    PT2 --> DL
    PT3 --> DL
    PT4 --> DL
```

The Discoveries list is designed to be a vibrant collection that demonstrates the diversity and creativity within the Generative AI community.

Sources: [CONTRIBUTING.md:31-35]()

## Submission Process

To contribute a project to the repository:

1. Fork the repository
2. Add your entry following the formatting guidelines
3. Submit a pull request
4. The maintainer will review your submission against quality standards
5. If accepted, the project will be added to either the main list or the discoveries list based on the inclusion criteria

All submissions are processed through GitHub pull requests to the [awesome-generative-ai repository](https://github.com/steven2358/awesome-generative-ai).

Sources: [CONTRIBUTING.md:35-36]()

## Categories and Organization

You can suggest new categories or improvements to existing ones. When adding a new entry, place it at the bottom of the appropriate category.

```mermaid
graph TD
    subgraph "Generative AI Categories"
        C1["Text Generation"]
        C2["Coding Assistance"]
        C3["Image Generation"]
        C4["Video Generation"]
        C5["Audio Generation"]
        C6["Learning Resources"]
        C7["Other Categories"]
    end
    
    NE["New Entry"] --> |"Format: [ProjectName](Link) - Description."| C1
    NE --> C2
    NE --> C3
    NE --> C4
    NE --> C5
    NE --> C6
    NE --> C7
```

When suggesting a new category, ensure it aligns with the overall organization of the repository and represents a distinct type of generative AI resource.

Sources: [CONTRIBUTING.md:3-9]()

---

# Page: Quality Standards and Inclusion Criteria

# Quality Standards and Inclusion Criteria

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This page documents the quality standards and inclusion criteria used to evaluate projects for inclusion in the awesome-generative-ai repository. These standards ensure that the repository maintains high-quality resources while remaining comprehensive and valuable to the community. For information about the contribution process itself, see [Contributing to the Repository](#4).

## Overview

The awesome-generative-ai repository uses a two-tier system for including projects:
1. The Main List (README.md) - Contains established, popular, or particularly noteworthy generative AI resources
2. The Discoveries List (DISCOVERIES.md) - Showcases newer, niche, or emerging projects that don't meet the criteria for the main list but still offer value

All submissions must first meet basic quality standards before being considered for either list. The inclusion decision depends on specific criteria that determine whether a project belongs in the main list or the discoveries list.

Sources: [CONTRIBUTING.md:11-17](), [CONTRIBUTING.md:32-35]()

## Quality Standards

Before any project can be included in either the Main List or the Discoveries List, it must meet all of the following quality standards:

| Standard | Description |
|----------|-------------|
| **Widely used and useful** | The project should demonstrate usefulness to the generative AI community and have an active user base |
| **Actively maintained** | The project should be regularly updated or at minimum, have maintainers who address open issues |
| **Well-documented** | The project should include adequate documentation for users to understand its purpose and how to use it |

These quality standards form the first evaluation gate for all submissions. Projects failing to meet these standards will not be included in either list.

Sources: [CONTRIBUTING.md:11-17]()

### Quality Standards Evaluation Process

```mermaid
flowchart TD
    A["New Project Submission"] --> B{"Meets All Quality Standards?"}
    B -->|"Yes"| C["Proceed to Inclusion Criteria Evaluation"]
    B -->|"No"| D["Pull Request Rejected"]
    
    subgraph "Quality Standards Checklist"
        E["1. Widely used and useful"]
        F["2. Actively maintained"]
        G["3. Well-documented"]
    end
    
    E -.-> B
    F -.-> B
    G -.-> B
```

Sources: [CONTRIBUTING.md:11-17](), [CONTRIBUTING.md:29]()

## Inclusion Criteria for the Main List

Once a project passes the quality standards evaluation, it's assessed against the inclusion criteria for the Main List. A project qualifies for the Main List if it meets at least one of the following criteria:

1. **High general interest and significant followers**: The project has generated considerable interest in the community and has a substantial following (at least 1,000 followers), demonstrating its popularity and potential value to a large audience.

2. **Personally interesting to the maintainer**: The project is of particular interest to the repository maintainer, possibly due to innovative approaches, unique capabilities, or other distinguishing features.

If a project doesn't meet either of these criteria but passes the quality standards, it will be added to the Discoveries List instead.

Sources: [CONTRIBUTING.md:19-29]()

## Inclusion in the Discoveries List

The Discoveries List serves as a showcase for projects that:
- Meet the basic quality standards
- Don't qualify for the Main List based on the inclusion criteria
- Are still valuable, unique, or innovative contributions to the generative AI field

This list provides visibility to emerging or niche generative AI projects and helps maintain a diverse, comprehensive collection of resources.

Sources: [CONTRIBUTING.md:32-35]()

## Decision Process Flowchart

The following diagram illustrates the complete decision process for project inclusion in the awesome-generative-ai repository:

```mermaid
flowchart TD
    Start["New Project Submission"] --> QualityCheck{"Meets Quality Standards?"}
    QualityCheck -->|"No"| Reject["Reject PR"]
    QualityCheck -->|"Yes"| CriteriaCheck{"Meets Main List Criteria?"}
    
    CriteriaCheck --> FollowersCheck{"Has 1000+ followers?"}
    FollowersCheck -->|"Yes"| MainList["Include in Main List\n(README.md)"]
    FollowersCheck -->|"No"| MaintainerCheck
    
    CriteriaCheck --> MaintainerCheck{"Interesting to maintainer?"}
    MaintainerCheck -->|"Yes"| MainList
    MaintainerCheck -->|"No"| DiscoveriesList["Include in Discoveries List\n(DISCOVERIES.md)"]
    
    subgraph "Quality Standards"
        QS1["Widely used and useful"]
        QS2["Actively maintained"]
        QS3["Well-documented"]
    end
    
    QS1 -.-> QualityCheck
    QS2 -.-> QualityCheck
    QS3 -.-> QualityCheck
```

Sources: [CONTRIBUTING.md:11-35](), [README.md:7]()

## Repository Structure and List Relationship

This diagram shows how the quality standards and inclusion criteria fit into the overall repository structure:

```mermaid
graph TD
    subgraph "awesome-generative-ai Repository"
        README["README.md\n(Main List)"]
        DISCOVERIES["DISCOVERIES.md\n(Discoveries List)"]
        CONTRIBUTING["CONTRIBUTING.md\n(Contribution Guidelines)"]
        
        subgraph "Quality Standards"
            QS1["1. Widely used and useful"]
            QS2["2. Actively maintained"]
            QS3["3. Well-documented"]
        end
        
        subgraph "Main List Criteria"
            ML1["1. High interest (1000+ followers)"]
            ML2["2. Interesting to maintainer"]
        end
    end
    
    PR["Pull Request\nNew Project Submission"] --> CONTRIBUTING
    CONTRIBUTING --> QS1
    CONTRIBUTING --> QS2
    CONTRIBUTING --> QS3
    CONTRIBUTING --> ML1
    CONTRIBUTING --> ML2
    
    QS1 --> Filter["Filtering Process"]
    QS2 --> Filter
    QS3 --> Filter
    ML1 --> Filter
    ML2 --> Filter
    
    Filter -->|"Meets quality standards\nand main list criteria"| README
    Filter -->|"Meets quality standards only"| DISCOVERIES
    Filter -->|"Fails quality standards"| Reject["Rejected"]
```

Sources: [README.md:7](), [CONTRIBUTING.md:11-35]()

## Examples of List Categorization

The following table provides examples of how different types of projects might be categorized based on the quality standards and inclusion criteria:

| Project Type | Quality Standards Met? | Main List Criteria Met? | Destination |
|--------------|------------------------|-------------------------|------------|
| Popular LLM with 5000+ GitHub stars | Yes | Yes (high interest) | Main List |
| New image generation tool with good documentation | Yes | No | Discoveries List |
| Innovative approach that interests maintainer | Yes | Yes (maintainer interest) | Main List |
| Poorly documented project | No | N/A (not evaluated) | Rejected |
| Abandoned project with no maintenance | No | N/A (not evaluated) | Rejected |
| Niche tool with 500 followers | Yes | No | Discoveries List |

Sources: [CONTRIBUTING.md:11-29]()

## Submission Recommendations

To increase the chances of your project being accepted into the Main List:

1. Ensure comprehensive documentation that clearly explains your project's purpose, features, and usage
2. Demonstrate active maintenance through recent commits or responsive issue management
3. Build community interest and following before submission
4. Highlight any unique or innovative aspects that might interest the maintainer

If your project is new or serves a specialized niche, consider aiming for inclusion in the Discoveries List initially, which can provide visibility while you build a larger following.

Sources: [CONTRIBUTING.md:19-29](), [README.md:7]()

---

# Page: Archived Projects

# Archived Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHIVE.md](ARCHIVE.md)

</details>



This document provides information about historically significant generative AI projects that are no longer actively maintained or have been discontinued. The archive serves as a historical preservation mechanism within the awesome-generative-ai repository, ensuring that knowledge about pioneering projects is retained even as the field rapidly evolves.

## Purpose and Scope

The Archived Projects section tracks and documents generative AI tools and services that once contributed to the ecosystem but have since ceased operations. This archive:

- Preserves historical context about influential projects
- Prevents dead links in the main resources list
- Maintains reference information for researchers and developers
- Documents the lifecycle and evolution of generative AI technologies

For information about currently active projects, see [Main Generative AI Resources](#2) and [Discoveries List](#3).

## Archiving Process

Projects move from the main list (README.md) to the archive when they become inactive or are officially discontinued. The repository maintains basic information about these projects including their original purpose, farewell announcements, and code repositories when available.

```mermaid
flowchart TD
    A["Active Project in<br/>README.md"] -->|"Project Becomes Inactive"| B["Archiving Evaluation"]
    B -->|"Historically Significant"| C["Move to ARCHIVE.md"]
    B -->|"Not Significant"| D["Remove from Repository"]
    
    subgraph "Archiving Criteria"
        E["No Longer Maintained"]
        F["Service Discontinued"]
        G["Historical Significance"]
        H["Technical Innovation"]
    end
    
    E -.-> B
    F -.-> B
    G -.-> B
    H -.-> B
```

Sources: [ARCHIVE.md:1-3]()

## Archived Projects Catalog

The repository currently maintains information about these discontinued generative AI projects:

### Kite

AI-powered code completion tool that integrated with popular code editors, providing developers with contextual code suggestions.

**Status**: Discontinued  
**Farewell Message**: Available at the Kite blog  
**Code Repository**: Preserved on GitHub under "kiteco"

### Pygma

Tool for automatically converting Figma design files into high-quality code, bridging the gap between design and development.

**Status**: Discontinued  
**Announcement**: Via Twitter (@pygma_app)

### Coqui

Open speech technology platform that served as a hub for speech researchers, developers, and practitioners working on speech synthesis and recognition.

**Status**: Discontinued  
**Focus**: Speech synthesis and text-to-speech research

### Contenda

Content transformation platform that allowed users to repurpose existing content into new formats tailored to specific audience needs.

**Status**: Discontinued  
**Function**: Automated content repurposing

```mermaid
graph TD
    Archive["ARCHIVE.md<br/>Discontinued Projects"] --> Kite["Kite<br/>AI Code Completions"]
    Archive --> Pygma["Pygma<br/>Figma-to-Code Conversion"]
    Archive --> Coqui["Coqui<br/>Open Speech Technology"]
    Archive --> Contenda["Contenda<br/>Content Repurposing"]
    
    Kite --> K_Desc["Integrated code suggestions<br/>in development environments"]
    Pygma --> P_Desc["Automated conversion of<br/>design assets to code"]
    Coqui --> C_Desc["Speech synthesis and<br/>recognition research"]
    Contenda --> CT_Desc["Content transformation<br/>across formats"]
```

Sources: [ARCHIVE.md:5-8]()

## Technological Categories

The currently archived projects span multiple generative AI domains, demonstrating the breadth of innovation and evolution in the field.

| Project | Domain | Key Technology | Contribution |
|---------|--------|---------------|--------------|
| Kite    | Code Generation | AI-assisted programming | Context-aware code completions |
| Pygma   | Design-to-Code | Automated frontend development | Designer-developer workflow automation |
| Coqui   | Speech Technology | Text-to-speech | Open speech technology research |
| Contenda | Content Creation | Content transformation | Cross-format content repurposing |

Sources: [ARCHIVE.md:5-8]()

## Historical Context and Timeline

These archived projects represent different evolutionary phases of generative AI technologies. While no longer operational, they contributed to the development of techniques and approaches that influenced current tools in their respective domains.

```mermaid
timeline
    title "Evolution of Archived Generative AI Projects"
    
    section "Code Assistance"
        "Kite" : "AI-powered code completions"
        : "Preceded many current AI coding assistants"
    
    section "Design Automation"
        "Pygma" : "Figma designs to code conversion"
        : "Early design-to-code automation"
    
    section "Speech Technology"  
        "Coqui" : "Open speech technology platform"
        : "Advanced text-to-speech research"
    
    section "Content Generation"
        "Contenda" : "Content repurposing platform"
        : "Automated content transformation"
```

Sources: [ARCHIVE.md:5-8]()

## Relationship to Repository Structure

The archive functions as an integral component of the awesome-generative-ai repository ecosystem:

```mermaid
graph TD
    Repo["awesome-generative-ai Repository"] --> README["README.md<br/>Active Projects"]
    Repo --> DISCOVERIES["DISCOVERIES.md<br/>Emerging Projects"]
    Repo --> CONTRIBUTING["CONTRIBUTING.md<br/>Contribution Guidelines"]
    Repo --> ARCHIVE["ARCHIVE.md<br/>Historical Projects"]
    
    README -->|"Project becomes inactive"| ARCHIVE
    DISCOVERIES -->|"Project becomes inactive"| ARCHIVE
    
    NewProject["New Project Submission"] -->|"Meets main list criteria"| README
    NewProject -->|"Interesting but not main list"| DISCOVERIES
    
    ARCHIVE -->|"Project revives"| README
```

Sources: [ARCHIVE.md:1-9]()

## Significance to Generative AI Research

The archived projects section provides several benefits to researchers, developers, and the broader generative AI community:

1. **Historical Perspective**: Documents the evolution of generative AI approaches and techniques
2. **Lessons Learned**: Provides insights from previous attempts and solutions
3. **Inspiration Source**: Offers ideas that may be revisited with newer technologies
4. **Trend Analysis**: Helps identify patterns in technology adoption and obsolescence

Maintaining records of discontinued projects complements the repository's focus on current and emerging tools, creating a more complete picture of the generative AI landscape.

Sources: [ARCHIVE.md:1-3]()

## Archive Maintenance

The archive is periodically updated as projects in the main list or discoveries list become inactive. When a project is discontinued, maintainers:

1. Verify the project's inactive status through official announcements
2. Document the final state of the project including farewell messages
3. Preserve links to code repositories when available
4. Move the project entry from README.md or DISCOVERIES.md to ARCHIVE.md

This systematic approach ensures that the historical record is maintained while keeping the main resources list current and reliable.

Sources: [ARCHIVE.md:1-9]()