# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Carrot repository serves as a comprehensive directory of free ChatGPT mirror sites and various AI tools. It functions as a curated list that allows users to discover and access a wide range of AI services, organized by category, functionality, and accessibility requirements. This document provides an overview of the repository's purpose, structure, and organization.

For detailed information about the AI tool classification system used in the repository, see [AI Tool Classification System](#2).

Sources: [README.md:1-11]()

## Repository Purpose

The primary purpose of the Carrot repository is to provide a centralized, organized directory of AI tools, with a particular focus on free ChatGPT mirror sites. The repository helps users find alternatives to access AI services that might otherwise be restricted by region, payment requirements, or other limitations.

The repository is maintained as an open-source project, with its main content published at https://cc.ai55.cc/, allowing users to easily browse and access the listed AI tools.

### Repository Architecture

```mermaid
flowchart TD
    subgraph "Carrot Repository"
        A["README.md"] --> B["Tool Listings"]
        A --> C["Tag Explanations"]
        A --> D["Contribution Links"]
    end
    
    B --> B1["Recommended Tools"]
    B --> B2["Hot Tools"]
    B --> B3["ChatGPT Sites"]
    B --> B4["AI Painting Sites"]
    B --> B5["Domestic AI Models"]
    B --> B6["Foreign AI Models"]
    B --> B7["Office Tools"]
    B --> B8["AI Programming Tools"]
    B --> B9["AI Life Tools"]
    B --> B10["ChatGPT Applications"]
    B --> B11["AI Navigation Sites"]
    
    User1["Website User"] --> |"Browses"| Website["cc.ai55.cc"]
    User2["GitHub User"] --> |"Contributes via Issues"| E["GitHub Issues"]
    
    Website --> A
    E --> |"Updates"| A
```

Sources: [README.md:1-11](), [README.md:1929-1932]()

## Content Structure

The Carrot repository is primarily structured around a single README.md file that contains all the tool listings. The content is organized into distinct categories, each containing a table of relevant AI tools. The repository does not contain complex code structures or applications but functions as a well-organized directory.

### Main Components

1. **Header Section**: Contains repository introduction, main site URL, and contribution links
2. **Recommended Tools Section**: Features specially highlighted AI tools
3. **Tag Explanation**: Describes the classification system used throughout the directory
4. **Categorized Tool Listings**: Multiple sections organizing tools by type and function
5. **Footer**: Contains links to GitHub, submission forms, and update timestamp

Sources: [README.md:1-11](), [README.md:15-46](), [README.md:52-55](), [README.md:1929-1934]()

## Tool Categories

The repository organizes AI tools into 11 primary categories, each focusing on a specific type of AI service or functionality:

```mermaid
mindmap
    root("AI Tool Categories")
        Recommended["Recommended AI Tools"]
            ::icon(fa fa-star)
        Hot["Hot/Trending AI Tools"]
            ::icon(fa fa-fire)
        ChatGPT["ChatGPT Mirror Sites"]
            ::icon(fa fa-comments)
        AI_Painting["AI Painting & Drawing Tools"]
            ::icon(fa fa-paint-brush)
        Domestic_Models["Domestic AI Large Models"]
            ::icon(fa fa-server)
        Foreign_Models["Foreign AI Large Models"]
            ::icon(fa fa-globe)
        Office_Tools["Office & Productivity Tools"]
            ::icon(fa fa-briefcase)
        Programming["AI Programming Tools"] 
            ::icon(fa fa-code)
        Life_Tools["AI Life Tools"]
            ::icon(fa fa-home)
        Applications["ChatGPT Applications"]
            ::icon(fa fa-cog)
        Navigation["AI Navigation Sites"]
            ::icon(fa fa-compass)
```

Sources: [README.md:15-1923]()

## Tool Entry Format

Each AI tool in the directory is listed with consistent information in a tabular format:

| Component | Description |
|-----------|-------------|
| Index Number | Sequential position in the category |
| Favicon | Small icon representing the website |
| Tool Name | Name of the AI tool with hyperlink |
| Description | Brief explanation of the tool's features and functions |
| Tags | Classification indicators (free, login required, etc.) |
| URL Link | Direct link to the tool represented as 🔗 |

Below is an example of how tool entries appear in the repository:

```
1 | [Icon] | 1Chat国内免费 | 免登录、无限免费GPT站 | 🔗
2 | [Icon] | AI问答宝 | 免费GPT-4及ChatGPT镜像站，支持o1模型 | 🔗
```

Sources: [README.md:17-46]()

## Tool Classification System

The repository employs a tagging system to quickly communicate key attributes of each listed tool:

```mermaid
classDiagram
    class "AI Tool" {
        name
        description
        url
        hasTag(tagType)
    }
    
    class "Tag Types" {
        Update Status
        Recommendation Status
        Access Type
        Authentication
    }
    
    class "Update Tags" {
        🆕 : Recently Updated
    }
    
    class "Recommendation Tags" {
        ⭐ : Recommended
    }
    
    class "Access Tags" {
        ✈️ : Requires International Network
    }
    
    class "Authentication Tags" {
        😄 : Free to Use
        🔑 : Requires Login/Password
    }
    
    "AI Tool" -- "Tag Types" : has
    "Tag Types" <|-- "Update Tags"
    "Tag Types" <|-- "Recommendation Tags"
    "Tag Types" <|-- "Access Tags"
    "Tag Types" <|-- "Authentication Tags"
```

The tag system allows users to quickly identify tools that meet their specific requirements, such as free access, no login requirement, or domestic (Chinese) accessibility.

Sources: [README.md:52-55]()

## User Interaction Flow

The repository serves as a reference point for users seeking AI tools, particularly ChatGPT alternatives. Here's how users typically interact with it:

```mermaid
sequenceDiagram
    participant User
    participant Website as cc.ai55.cc
    participant GitHub as GitHub Repository
    
    User->>Website: Visits directory website
    Website->>User: Displays categorized AI tool listings
    User->>Website: Browses categories and tools
    User->>Website: Identifies tool based on tags/description
    User->>Website: Clicks on tool link
    Website-->>User: Redirects to selected AI tool
    
    alt User wants to contribute
        User->>GitHub: Opens GitHub issue
        User->>GitHub: Reports issue or suggests new site
        GitHub->>Website: Maintainer updates directory
        Website->>User: Updated content available
    end
```

Sources: [README.md:1-11](), [README.md:1929-1932]()

## Repository Maintenance

The Carrot repository is actively maintained with regular updates to add new AI tools, remove defunct ones, and update information about existing entries. The last update date is included at the bottom of the README.md file, indicating the currency of the information provided.

Users can contribute to the repository by:
1. Reporting issues with existing listings
2. Suggesting new AI tools for inclusion
3. Noting incorrect information or broken links

All contributions are managed through GitHub issues, allowing for transparent tracking and discussion of changes.

Sources: [README.md:1929-1934]()

## AI Tool Ecosystem Coverage

The repository covers a broad spectrum of the AI tool ecosystem, with a particular focus on ChatGPT mirrors and alternatives. It provides balanced coverage of both domestic (Chinese) and international AI tools, catering to users with different access capabilities and requirements.

```mermaid
graph TD
    subgraph "AI Tool Ecosystem in Carrot"
        A["Language Models"] --- A1["ChatGPT & Mirrors"]
        A --- A2["Domestic LLMs"]
        A --- A3["Foreign LLMs"]
        
        B["Creative AI"] --- B1["AI Painting/Drawing"]
        
        C["Productivity"] --- C1["Office Tools"]
        C --- C2["Life Tools"]
        
        D["Development"] --- D1["AI Programming Tools"]
        
        E["Meta Resources"] --- E1["AI Navigation Sites"]
        E --- E2["ChatGPT Applications"]
    end
    
    User1["Users with International Access"] -->|"Can access"| A1
    User1 -->|"Can access"| A3
    User1 -->|"Can access"| B1
    User1 -->|"Can access"| C1
    User1 -->|"Can access"| C2
    User1 -->|"Can access"| D1
    User1 -->|"Can access"| E1
    User1 -->|"Can access"| E2
    
    User2["Users with Domestic Access Only"] -->|"Can access"| A2
    User2 -->|"Can access"| B1
    User2 -->|"Can access"| C1
    User2 -->|"Can access"| C2
    User2 -->|"Can access"| D1
    User2 -->|"Can access"| E1
    User2 -->|"Can access"| E2
```

Sources: [README.md:15-1923]()

## Conclusion

The Carrot repository serves as a valuable resource for users seeking to navigate the rapidly evolving landscape of AI tools, with a particular emphasis on providing access to ChatGPT functionality through various mirrors and alternatives. Its simple structure, consistent organization, and clear tagging system make it an effective directory for discovering and accessing AI services based on specific user needs and access constraints.

For more detailed information about specific aspects of the repository, please refer to the other sections of this wiki:
- [AI Tool Classification System](#2) for details on the tagging system
- [Main AI Tool Categories](#3) for in-depth coverage of the tool categories
- [Contributing](#5) for information on how to contribute to the repository

Sources: [README.md:1-1934]()

---

# Page: AI Tool Classification System

# AI Tool Classification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the tagging and categorization system used in the carrot repository to classify AI tools. The system helps users quickly identify tools that meet their specific requirements regarding accessibility, cost, authentication needs, and update status.

For information about the high-level organization of the repository, see [Overview](#1).

## Tag System

The carrot repository uses a standardized set of emoji tags to provide at-a-glance information about each AI tool:

```mermaid
flowchart LR
    A["AI Tool Tags"] --> B["🆕: Recently Updated"]
    A --> C["⭐: Recommended"]
    A --> D["😄: Free to Use"]
    A --> E["🔑: Requires Login/Password"]
    A --> F["✈️: Requires International Network"]
```

### Tag Descriptions

| Tag | Meaning | Description |
|-----|---------|-------------|
| 🆕 | Recently Updated | Tools that have been recently added or significantly updated |
| ⭐ | Recommended | Tools considered particularly valuable by repository maintainers |
| 😄 | Free to Use | Tools that can be used without payment |
| 🔑 | Requires Login/Password | Tools requiring user registration or authentication |
| ✈️ | Requires International Network | Tools needing access from outside mainland China or via VPN |

Sources: [README.md:51-54]()

## Tool Categories

The repository organizes AI tools into eleven main categories, each containing related tools with appropriate tags:

```mermaid
flowchart TD
    A["AI Tools Directory"] --> B["Recommended"]
    A --> C["Hot"]
    A --> D["ChatGPT Sites"]
    A --> E["AI Painting"]
    A --> F["Domestic AI Large Models"]
    A --> G["Foreign AI Large Models"]
    A --> H["Office Tools"]
    A --> I["AI Programming Tools"]
    A --> J["AI Life Tools"]
    A --> K["ChatGPT Applications"]
    A --> L["AI Navigation Sites"]
    
    B --> B1["High-quality tools selected by maintainers"]
    C --> C1["Popular and trending AI tools"]
    D --> D1["ChatGPT mirrors and alternatives"]
    E --> E1["AI art generation tools"]
    F --> F1["Chinese LLMs (文心一言, 通义千问, etc.)"]
    G --> G1["Non-Chinese LLMs (GPT, Claude, Gemini, etc.)"]
    H --> H1["Productivity and document tools"]
    I --> I1["Code and development assistants"]
    J --> J1["General personal use AI tools"]
    K --> K1["Applications built on ChatGPT technology"]
    L --> L1["Directories that themselves list AI tools"]
```

Sources: [README.md:15-1923]()

### Category Details

1. **Recommended (推荐)**: Curated selection of high-quality AI tools endorsed by repository maintainers.
2. **Hot (热门)**: Popular and trending AI tools with significant user adoption.
3. **ChatGPT Sites**: Direct mirrors and alternative interfaces for accessing ChatGPT functionality.
4. **AI Painting (AI绘画)**: Tools for AI-generated art and image creation.
5. **Domestic AI Large Models (国产AI大模型)**: Chinese-developed large language models.
6. **Foreign AI Large Models (国外AI大模型)**: Non-Chinese large language models.
7. **Office Tools (办公)**: AI tools for productivity and document creation.
8. **AI Programming (AI编程)**: Tools for coding assistance and development.
9. **AI Life Tools (AI生活)**: AI applications for general life use.
10. **ChatGPT Applications (ChatGPT应用)**: Specialized applications built with ChatGPT.
11. **AI Navigation Sites (AI导航站)**: Directories and portals aggregating AI tools.

Sources: [README.md:15-1923]()

## Tool Entry Format

Each AI tool in the repository is listed in a standardized table format:

```mermaid
flowchart LR
    A["Tool Entry"] --> B["Index Number"]
    A --> C["Icon/Favicon"]
    A --> D["Name with Link"]
    A --> E["Description with Tags"]
    A --> F["Direct Link"]
```

### Entry Fields

| Field | Description | Example |
|-------|-------------|---------|
| Index Number | Sequential number within category | `1`, `2`, `3`... |
| Icon/Favicon | Visual identifier for the tool | <img src="..."> |
| Name with Link | Tool name linked to homepage | `<a href="https://chat.openai.com/">ChatGPT</a>` |
| Description with Tags | Brief description with tags | `🆕✈️ Official ChatGPT website` |
| Direct Link | Quick access link | `🔗` |

Sources: [README.md:17-1003]()

## Classification Decision Tree

The following diagram illustrates how users can use the classification system to find tools that meet their specific needs:

```mermaid
flowchart TD
    A["User Need"] --> B{"Access Location?"}
    B -->|"Mainland China"| C["Filter out ✈️ tools"]
    B -->|"International"| D["Can use all tools"]
    
    C --> E{"Authentication?"}
    D --> E
    
    E -->|"Can register"| F["Include 🔑 tools"]
    E -->|"No registration"| G["Focus on 😄 tools"]
    
    F --> H{"Quality Priority?"}
    G --> H
    
    H -->|"Yes"| I["Prioritize ⭐ tools"]
    H -->|"No"| J["Consider all matching tools"]
    
    I --> K{"Category needed?"}
    J --> K
    
    K -->|"Chat"| L["ChatGPT Sites section"]
    K -->|"Art"| M["AI Painting section"]
    K -->|"Chinese LLMs"| N["Domestic AI Models section"]
    K -->|"Foreign LLMs"| O["Foreign AI Models section"]
    K -->|"Work"| P["Office Tools section"]
    K -->|"Coding"| Q["AI Programming section"]
    K -->|"Meta-search"| R["AI Navigation Sites section"]
```

## Tag Distribution Matrix

The distribution of tags varies across categories. This table shows which tags are commonly found in each category:

| Category | 🆕 Recent | ⭐ Recommended | 😄 Free | 🔑 Login Required | ✈️ International |
|----------|-----------|---------------|---------|-------------------|-------------------|
| Recommended | Common | Very Common | Common | Common | Less Common |
| Hot | Very Common | Less Common | Common | Less Common | Common |
| ChatGPT | Common | Less Common | Very Common | Common | Common |
| AI Painting | Less Common | Less Common | Common | Common | Less Common |
| Domestic AI Models | Very Common | Less Common | Less Common | Common | Rare |
| Foreign AI Models | Common | Less Common | Less Common | Common | Very Common |
| Office Tools | Common | Less Common | Common | Common | Common |
| AI Programming | Common | Less Common | Common | Common | Common |
| AI Life Tools | Less Common | Less Common | Common | Less Common | Common |
| ChatGPT Applications | Common | Less Common | Common | Common | Common |
| AI Navigation Sites | Less Common | Less Common | Common | Less Common | Common |

Sources: [README.md:15-1923]()

## Common Use Cases

The classification system supports several typical user scenarios:

### Domestic Users Seeking Free Tools

A user in mainland China looking for free AI tools would:
1. Skip tools marked with ✈️ (requires international network)
2. Focus on tools with 😄 (free to use)
3. Choose from appropriate categories based on their needs

### Users Seeking Latest Updates

A user interested in the newest AI tools would:
1. Look for entries marked with 🆕 (recently updated)
2. Check the "Hot" and "Recommended" sections first

### Professional Users Seeking Premium Tools

A user looking for professional-grade tools would:
1. Include tools with 🔑 (requires login/password)
2. Focus on tools with ⭐ (recommended)
3. Browse specific categories based on their professional needs

Sources: [README.md:15-1923]()

## Maintenance and Updates

The classification system is regularly maintained through:

1. **Addition of new tools**: Recently discovered tools are added with the 🆕 tag
2. **Status updates**: Tags are updated as tool accessibility or features change
3. **Community contributions**: Users can suggest additions or corrections via GitHub issues
4. **Regular reviews**: The entire list is periodically reviewed for accuracy

Sources: [README.md:1929-1931]()

## Relationship to Repository Structure

The classification system directly maps to the README.md file structure in the repository:

```mermaid
flowchart TD
    A["GitHub Repository Structure"] --> B["README.md"]
    B --> C["Header & Introduction"]
    B --> D["Tag System Explanation"]
    B --> E["Categorized Tool Tables"]
    E --> E1["Recommended Section"]
    E --> E2["Hot Section"]
    E --> E3["ChatGPT Section"]
    E --> E4["AI Painting Section"]
    E --> E5["Domestic AI Models Section"]
    E --> E6["Foreign AI Models Section"]
    E --> E7["Office Tools Section"]
    E --> E8["AI Programming Section"]
    E --> E9["AI Life Tools Section"]
    E --> E10["ChatGPT Applications Section"]
    E --> E11["AI Navigation Sites Section"]
    B --> F["Footer & Contribution Info"]
```

Sources: [README.md:1-1934]()

---

# Page: Main AI Tool Categories

# Main AI Tool Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of the main categories of AI tools listed in the carrot repository. The categorization system helps users navigate the extensive collection of AI tools, particularly focusing on free ChatGPT mirrors and various AI services, organized by functionality, accessibility, and other characteristics.

For information about specific classification tags used in the repository, see [AI Tool Classification System](#2).

## Purpose of Categorization

The carrot repository organizes AI tools into several distinct categories to help users:
- Quickly identify tools based on their functionality
- Find tools that match their access requirements (free, login required, etc.)
- Discover tools that work in their region (domestic or international access)
- Locate newly updated or recommended tools

## Main Category Structure

The repository structures AI tools into 11 main categories that reflect both the type of AI service and its intended use case:

```mermaid
flowchart TD
    A["Free ChatGPT Site List"] --> B["Recommended Sites"]
    A --> C["Hot Sites"]
    A --> D["ChatGPT Sites"]
    A --> E["AI Painting Sites"]
    A --> F["Domestic AI Large Models"]
    A --> G["Foreign AI Large Models"]
    A --> H["Office Tools"]
    A --> I["AI Programming Tools"]
    A --> J["AI Life Tools"]
    A --> K["ChatGPT Applications"]
    A --> L["AI Navigation Sites"]
```

Sources: [README.md:15-1002](),(README.md:1003-1034](),(README.md:1035-1199](),(README.md:1200-1228](),(README.md:1232-1394](),(README.md:1395-1512](),(README.md:1516-1525](),(README.md:1529-1597](),(README.md:1599-1922]()

## Category Descriptions

### 1. Recommended Sites

This category features specially selected tools that offer exceptional value or functionality. These are highlighted at the top of the repository for easy access.

**Key examples:**
- 1Chat - Free ChatGPT service without login requirement
- AI问答宝 - Free GPT-4 and ChatGPT mirror supporting o1 model
- Poixe AI - API forwarding service supporting GPT-4.1

Sources: [README.md:15-48]()

### 2. Hot Sites

This section showcases trending or particularly popular AI tools receiving significant attention. These represent the current focal points in the AI tool ecosystem.

**Key examples:**
- ChatGPT - The official OpenAI website
- Grok - The AI assistant designed by xAI
- 秘塔AI搜索 (Metaso) - AI search engine from Shanghai
- Kimi - AI with extensive knowledge base
- DeepSeek - Popular domestic AI large model

Sources: [README.md:58-101]()

### 3. ChatGPT Sites

The largest category in the repository, listing numerous mirror sites and alternative implementations of ChatGPT-like functionality. These sites provide varying levels of access to GPT models with different features.

**Key examples:**
- AItianhu - Unlimited GPT-3.5 service
- 问小白 (Wenxiaobai) - AI assistant
- 聊点聚合站 (Liaobots) - AI aggregation site
- Various specialized ChatGPT implementations

Sources: [README.md:104-1002]()

### 4. AI Painting Sites

This category focuses on AI image generation and drawing tools, allowing users to create images from text descriptions.

**Key examples:**
- 商汤秒画 (SenseMirage) - Image generation from SenseTime
- 360鸿图 - Text-to-image tool from 360
- 瓜皮AI绘画 - Midjourney-based AI painting service

Sources: [README.md:1006-1033]()

### 5. Domestic AI Large Models

This section lists AI large language models developed by Chinese companies, representing China's growing AI capabilities.

**Key examples:**
- 华为小艺 (Huawei Xiaoyi) - Huawei's AI assistant
- 通义千问 (Qwen) - Alibaba's evolving AI model
- 讯飞星火 (Xinghua) - iFlytek's cognitive model
- 文心一言 (Ernie Bot) - Baidu's multifunctional AI
- 腾讯混元 (Hunyuan) - Tencent's language model

Sources: [README.md:1037-1198]()

### 6. Foreign AI Large Models

This category covers non-Chinese large language models, providing access to international AI developments.

**Key examples:**
- Gemini - Google's AI model
- Llama - Meta's language model
- Claude AI - Anthropic's assistant

Sources: [README.md:1202-1227]()

### 7. Office Tools

This section lists AI tools designed for productivity and office tasks, helping users with document processing, writing, and business-related activities.

**Key examples:**
- 范文喵 (Fanwenmiao) - Writing tool for college students
- FineTBot - One-stop AI tool platform
- 得理法律大模型 - Smart legal service
- ChatDOC - AI document chat
- DocsGPT - Technical documentation helper

Sources: [README.md:1232-1392]()

### 8. AI Programming Tools

This category includes tools that assist with programming and development tasks, from code generation to SQL creation.

**Key examples:**
- Fynix.ai - AI coding assistant
- Wbot-2 - Language model from WZH team
- sqlkiller.com - AI SQL generation
- Tabnine AI - Coding assistant
- GitHub Copilot - Code generation

Sources: [README.md:1398-1512]()

### 9. AI Life Tools

This smaller category includes AI tools designed for everyday use and lifestyle enhancement.

**Key example:**
- HOTOKE AI - Conversational AI for daily life

Sources: [README.md:1516-1525]()

### 10. ChatGPT Applications

This section focuses on specialized applications built on top of ChatGPT or similar models, providing domain-specific functionality.

**Key examples:**
- LLM+RAG systems for document processing
- AgentGPT - Autonomous AI agent platform
- ggwk - AI chat platform
- DetectorTools.ai - Text, deepfake, and code detection tools

Sources: [README.md:1530-1596]()

### 11. AI Navigation Sites

This meta-category includes sites that help users discover other AI tools, serving as directories to the broader AI tool ecosystem.

**Key examples:**
- 曼巴比特 (Mambabit) - AI tool directory
- AI导航星 (AI Navigation Star) - Directory with 10,000+ AI tools
- Gpt Demo - Directory for ChatGPT and generative AI
- Various specialized AI tool directories

Sources: [README.md:1600-1922]()

## Tool Classification Tags

In addition to categorization by function, the repository uses a tagging system to indicate key characteristics of each tool:

```mermaid
flowchart LR
    A["AI Tool Entry"] --> B["Tool Name"]
    A --> C["Description"]
    A --> D["Access URL"]
    A --> E["Classification Tags"]
    
    E --> E1["🆕 Recently Updated"]
    E --> E2["⭐ Recommended"]
    E --> E3["😄 Free to Use"]
    E --> E4["🔑 Requires Login"]
    E --> E5["✈️ Requires International Network"]
```

Sources: [README.md:52-55]()

## Tools by Functionality

The following diagram shows how AI tools in the repository are organized by their primary function, independent of their category placement:

```mermaid
graph TD
    A["AI Tool Types"] --> B["Language Models"]
    A --> C["Creative Tools"]
    A --> D["Productivity Tools"]
    A --> E["Development Tools"]
    A --> F["Navigation Tools"]
    
    B --> B1["ChatGPT mirrors"]
    B --> B2["Chinese models"]
    B --> B3["Foreign models"]
    
    C --> C1["Image generation"]
    C --> C2["Content creation"]
    
    D --> D1["Document processing"]
    D --> D2["Writing assistance"]
    D --> D3["Legal tools"]
    
    E --> E1["Code generation"]
    E --> E2["SQL generation"]
    E --> E3["Programming assistance"]
    
    F --> F1["Tool directories"]
    F --> F2["Meta-search engines"]
```

Sources: [README.md:104-1002](),(README.md:1006-1033](),(README.md:1037-1198](),(README.md:1202-1227](),(README.md:1232-1392](),(README.md:1398-1512](),(README.md:1600-1922]()

## Domestic vs Foreign AI Model Ecosystem

The repository makes a clear distinction between Chinese and non-Chinese AI models, reflecting the developing parallel AI ecosystems:

```mermaid
graph TB
    A["AI Large Language Models"] --> B["Domestic Chinese Models"]
    A --> C["Foreign Models"]
    
    B --> B1["通义千问 (Qwen)"]
    B --> B2["文心一言 (Ernie Bot)"]
    B --> B3["讯飞星火 (Xinghua)"]
    B --> B4["360智脑 (Zhinao)"]
    B --> B5["百川大模型 (Baichuan)"]
    B --> B6["豆包 (Doubao)"]
    B --> B7["天工 (Tiangong)"]
    B --> B8["智谱清言 (ChatGLM)"]
    B --> B9["鱼聪明AI (Yucongming)"]
    B --> B10["腾讯混元 (Hunyuan)"]
    B --> B11["华为小艺 (Xiaoyi)"]
    
    C --> C1["ChatGPT/GPT-3.5/GPT-4"]
    C --> C2["Gemini"]
    C --> C3["Llama"]
    C --> C4["Claude AI"]
    C --> C5["Grok"]
```

Sources: [README.md:1037-1198](),(README.md:1202-1227]()

## User Interaction Flow

The following diagram illustrates how users interact with the repository to find and access AI tools:

```mermaid
flowchart LR
    A["User"] --> B["Repository Categories"]
    B --> C["Tool Selection"]
    
    C --> D1["Direct Free Tools"]
    C --> D2["Login Required Tools"]
    C --> D3["International Access Tools"]
    
    D1 --> E["AI Service"]
    D2 --> E
    D3 --> E
    
    E --> F1["Conversation"]
    E --> F2["Image Generation"]
    E --> F3["Content Creation"]
    E --> F4["Programming Assistance"]
    
    G["AI Navigation Sites"] -.-> |"Help find"| B
```

Sources: [README.md:6-10](),(README.md:52-55]()

## Category Distribution and Examples

The following table provides a summary of the number of tools in each main category along with representative examples:

| Category | Approx. Count | Notable Examples |
|----------|---------------|------------------|
| Recommended Sites | 4 | 1Chat, AI问答宝, Poixe AI |
| Hot Sites | 5 | ChatGPT, Grok, Kimi, DeepSeek |
| ChatGPT Sites | 112 | AItianhu, 问小白, 聊点聚合站 |
| AI Painting Sites | 3 | 商汤秒画, 360鸿图, 瓜皮AI绘画 |
| Domestic AI Models | 20 | 华为小艺, 通义千问, 文心一言 |
| Foreign AI Models | 3 | Gemini, Llama, Claude AI |
| Office Tools | 20 | 范文喵, ChatDOC, DeepL Write |
| AI Programming Tools | 14 | Fynix.ai, sqlkiller.com, GitHub Copilot |
| AI Life Tools | 1 | HOTOKE AI |
| ChatGPT Applications | 8 | LLM+RAG, AgentGPT, ggwk |
| AI Navigation Sites | 40 | 曼巴比特, AI导航星, Gpt Demo |

Sources: [README.md:15-1922]()

---

# Page: Recommended and Hot AI Tools

# Recommended and Hot AI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the specially highlighted AI tools featured in the carrot repository. These are the select tools that appear at the beginning of the repository's main listing under the "Recommended" and "Hot" sections, serving as entry points for users seeking high-quality AI services. For information about specific categories of AI tools, see [Main AI Tool Categories](#3).

## Purpose and Function

The Recommended and Hot AI Tools sections serve as curated entry points for users, highlighting particularly valuable or trending AI tools from the larger directory. These sections perform two key functions:

1. **Quick access to quality tools**: Placing vetted recommendations at the top allows users to find reliable options immediately
2. **Highlighting trending services**: The Hot section keeps users informed about popular or newly significant AI tools in the rapidly evolving AI landscape

These featured sections help users navigate the extensive collection of AI tools more efficiently by providing editorial guidance on where to start.

Sources: [README.md:15-101]()

## Recommendation System

The repository employs a structured process for determining which tools appear in the featured sections. Tools that demonstrate exceptional quality, utility, or popularity may be promoted to these sections.

### Recommendation Selection Process

```mermaid
flowchart TD
    A["Tool Submission/Discovery"] --> B["Initial Evaluation"]
    B --> C["Regular Repository Listing"]
    C --> D{"Meets Special\nCriteria?"}
    D -->|"Yes: Exceptional\nQuality/Utility"| E["Promoted to Recommended"]
    D -->|"Yes: Current\nPopularity/Trend"| F["Featured in Hot Section"]
    D -->|"No"| G["Remains in Standard Category"]
    
    H["User Feedback"] -.-> D
    I["Repository Maintainer\nReview"] -.-> D
    J["Usage Trends"] -.-> D
```

The repository administrators evaluate tools based on several factors to determine which ones receive featured status in the Recommended or Hot sections.

Sources: [README.md:15-101]()

### Tool Entry Structure

Each tool entry in the featured sections follows a consistent format that provides essential information at a glance:

```mermaid
flowchart LR
    A["Tool Entry"] --> B["Numeric Index"]
    A --> C["Icon/Favicon"]
    A --> D["Tool Name with Link"]
    A --> E["Description Text"]
    A --> F["Direct Link"]
    
    C --> C1["Visual identity\nfor recognition"]
    D --> D1["Primary access point\nwith descriptive name"]
    E --> E1["Brief explanation\nof tool's purpose"]
    E --> E2["Special tags/indicators\nfor attributes"]
    F --> F1["Quick access\nalternative link"]
```

This consistent structure allows users to quickly scan the featured tools and identify options that meet their needs.

Sources: [README.md:15-46](), [README.md:58-101]()

## Recommended AI Tools

The Recommended section showcases a small selection of AI tools that the repository maintainers have identified as particularly valuable. This section appears at the very top of the repository, indicating its importance as a starting point for users.

### Current Recommended Tools Example

The Recommended section typically includes 4-5 high-quality tools that represent different use cases and capabilities within the AI ecosystem:

| Tool | Description | Key Feature |
|------|-------------|-------------|
| 1Chat | Free GPT service without login requirements | Unlimited free access |
| AI问答宝 | Free GPT-4/ChatGPT mirror site | Supports o1 model |
| Poixe AI | API forwarding service | Supports GPT-4.1 |
| 1Ai-GPT4.0 | Professional GPT version | Unlimited GPT-4.0 access |

> Note: The repository explicitly indicates that recommended tools may include paid service options.

Sources: [README.md:15-49]()

## Hot AI Tools

The Hot section features currently trending or especially noteworthy AI tools. This section helps users stay informed about popular or newly significant services in the rapidly evolving AI landscape.

### Current Hot Tools Example

The Hot section typically includes 5-6 tools that represent current trends or significant developments in AI:

| Tool | Description | Significance |
|------|-------------|-------------|
| ChatGPT | Official ChatGPT website | Original flagship service |
| Grok | Designed by xAI | New competitor from X/Twitter |
| 秘塔AI搜索 | AI-powered search | New search paradigm |
| Kimi | AI with vast knowledge base | Notable for context capacity |
| DeepSeek | Popular domestic AI model | Emerging Chinese AI model |

Sources: [README.md:58-101]()

## Tagging and Classification System

Tools in the Recommended and Hot sections (as well as throughout the repository) use a consistent tagging system to communicate key attributes at a glance.

### Tag Meaning and Usage

```mermaid
graph LR
    A["AI Tool Entry"] --> B["Tool Tags"]
    
    B --> C["🆕 Recently Updated"]
    B --> D["⭐ Recommended"]
    B --> E["😄 Free to Use"]
    B --> F["🔑 Requires Login/Password"]
    B --> G["✈️ Requires International Network"]
    
    C --> C1["Indicates new or\nrecently modified tools"]
    D --> D1["Highlights tools with\nexceptional quality/value"]
    E --> E1["No cost or authentication\nrequired to use"]
    F --> F1["User must create account\nor enter credentials"]
    G --> G1["Tool requires VPN or\nglobal network access"]
```

This tagging system provides users with immediate information about important attributes of each tool, helping them quickly identify options that match their needs and access capabilities.

Sources: [README.md:52-54]()

## Relationship to Other Categories

The Recommended and Hot sections exist alongside the repository's primary categorization system but serve a different purpose.

```mermaid
flowchart TD
    A["Free ChatGPT Site List\n(Main Repository)"]
    
    B["Featured Sections"] 
    B1["Recommended Tools"] 
    B2["Hot Tools"]
    
    C["Category-Based Sections"]
    C1["ChatGPT Sites"]
    C2["AI Painting Sites"]
    C3["Domestic AI Large Models"]
    C4["Foreign AI Large Models"]
    C5["Office Tools"]
    C6["AI Programming Tools"]
    C7["AI Life Tools"]
    C8["ChatGPT Applications"]
    C9["AI Navigation Sites"]
    
    A --> B
    A --> C
    
    B --> B1
    B --> B2
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
    C --> C6
    C --> C7
    C --> C8
    C --> C9
    
    D1["User Entry Points"] --> B
    D2["Categorical Browsing"] --> C
    
    B1 --> E["May include tools\nfrom any category"]
    B2 --> E
```

Tools in the Recommended and Hot sections may come from any of the repository's categories, chosen for their quality, popularity, or utility rather than their functional classification.

Sources: [README.md:15-101](), [README.md:104-1924]()

## Implementation Details

The Recommended and Hot sections are implemented directly in the repository's README.md file as HTML tables near the top of the document. This placement gives them prominence and visibility as entry points for users exploring the repository.

The sections are structured as follows in the document:

1. Repository banner and introduction
2. Recommended section (with 4-5 tools)
3. Note about recommendations possibly including paid services
4. Tag/notation explanation
5. Hot section (with 5 tools)
6. Category-based sections (for the remainder of the document)

This organization ensures that users see the curated selections first before exploring the more extensive categorical listings.

Sources: [README.md:1-101]()

## Updating and Maintenance

The Recommended and Hot sections are actively maintained as part of the repository's regular updates. Tools may be added to or removed from these sections based on:

1. Changes in tool quality or reliability
2. Emergence of new, better alternatives
3. Shifts in popularity or utility
4. User feedback and suggestions

The repository includes mechanisms for users to contribute by suggesting new sites or reporting issues with existing listings, which may influence which tools receive featured status.

Sources: [README.md:9-10](), [README.md:1930-1934]()

## Usage Guidelines

When exploring the Recommended and Hot AI Tools sections, users should:

1. Pay attention to the tags for important information about accessibility and requirements
2. Note that recommended tools may include paid service options
3. Consider Hot tools as trending but not necessarily as vetted as Recommended tools
4. Check the update timestamp at the bottom of the repository to gauge currency
5. Use the issue submission process to report problems or suggest new entries

These sections serve as starting points rather than comprehensive listings, with more specialized tools available in the category-based sections.

Sources: [README.md:15-101](), [README.md:1930-1934]()

---

# Page: ChatGPT and Mirror Sites

# ChatGPT and Mirror Sites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the ChatGPT mirror sites section of the carrot repository, explaining what these mirror sites are, how they're classified, and their purpose in the overall repository structure. For information about the broader AI model ecosystem including both domestic and foreign large language models, see [AI Large Model Ecosystem](#3.3).

## Purpose and Scope

The carrot repository serves as a comprehensive directory of free ChatGPT mirror sites and other AI tools. ChatGPT mirror sites are alternative access points that allow users to interact with ChatGPT or similar AI chat services, often without the official site's restrictions (such as geographic limitations, payment requirements, or mandatory account registration).

Sources: [README.md:1-11]()

## What are ChatGPT Mirror Sites?

ChatGPT mirror sites are web services that provide access to ChatGPT functionality through unofficial channels. These mirrors typically fall into three categories:

1. **Direct API Integration**: Sites that connect to OpenAI's API to provide ChatGPT services
2. **Custom Interfaces**: Sites that wrap the ChatGPT experience in their own UI while using the underlying model
3. **Similar Model Implementations**: Sites using similar large language models but marketed as ChatGPT alternatives

### Mirror Site Architecture

```mermaid
flowchart TB
    User[["User"]]
    
    subgraph "Direct Access"
        OfficialService["Official ChatGPT Service"]
    end
    
    subgraph "Mirror Sites Access Methods"
        APIBased["API-Based Mirrors"]
        WebProxy["Web Proxy Mirrors"]
        AccountShare["Account Sharing Services"]
        AlternativeModel["Alternative Model Services"]
    end
    
    User --> OfficialService
    User --> APIBased
    User --> WebProxy
    User --> AccountShare
    User --> AlternativeModel
    
    APIBased --> OpenAIAPI["OpenAI API"]
    WebProxy --> OfficialService
    AccountShare --> OfficialService
    OpenAIAPI --> OfficialBackend["OpenAI Backend"]
    OfficialService --> OfficialBackend
    AlternativeModel --> AlternativeBackend["Alternative LLM Backends"]
```

Sources: [README.md:104-1003]()

## Classification System

The repository uses a standardized tagging system to help users quickly identify the characteristics of each ChatGPT mirror site:

| Tag | Meaning | Description |
|-----|---------|-------------|
| 🆕 | Recently Updated | Sites that have been recently added or updated in the repository |
| ⭐ | Recommended | Sites that are recommended by the repository maintainers |
| 😄 | Free to Use | Sites that can be used without payment |
| 🔑 | Requires Login/Password | Sites that require user registration or credentials |
| ✈️ | Requires International Network | Sites that need VPN or international network access |

The classification system enables users to quickly filter sites based on their accessibility needs and preferences.

```mermaid
graph TD
    subgraph "Mirror Site Classification"
        A["ChatGPT Mirror Sites"] --> B["Access Requirements"]
        A --> C["Pricing Model"]
        A --> D["Feature Set"]
        A --> E["Status in Repository"]
        
        B --> B1["Domestic Access"]
        B --> B2["International Access Required (✈️)"]
        
        C --> C1["Free Use (😄)"]
        C --> C2["Paid/Premium Features"]
        
        D --> D1["Basic ChatGPT"]
        D --> D2["GPT-4 Support"]
        D --> D3["Additional Features"]
        
        E --> E1["Recently Updated (🆕)"]
        E --> E2["Recommended (⭐)"]
        E --> E3["Standard Listing"]
        
        F["Authentication"] --> F1["No Login Required (😄)"]
        F["Authentication"] --> F2["Login Required (🔑)"]
        
        A --> F
    end
```

Sources: [README.md:52-55]()

## Types of ChatGPT Mirror Sites

The repository lists over 100 different ChatGPT mirror sites, which can be categorized into several types:

### 1. Free, No-Login Mirrors

These services provide free access to ChatGPT (typically GPT-3.5) without requiring user registration. They are the most accessible type but may have limitations in features or usage quotas.

Examples: AItianhu, FreelyAi, ChatForAI

### 2. Login-Required Mirrors

These services require user registration but may offer enhanced features, persistence of chat history, or better reliability. Some may offer free tiers with limited functionality.

Examples: GPTplus.io, Wielded, Gnomic AI

### 3. International Access Mirrors

Sites requiring international network access (VPN or similar) to function properly. These often provide more direct access to models most similar to the official service.

Examples: Character.AI, TheB.AI, PowerChat

### 4. Enhanced Feature Mirrors

Sites offering advanced capabilities beyond basic ChatGPT functionality, such as GPT-4 access, image generation, or specialized use cases.

Examples: Claude.free2gpt.xyz, liaox.ai, Free ChatGPT API

### Feature Comparison

| Mirror Type | Registration | Payment | Model Access | Limitations |
|-------------|--------------|---------|--------------|-------------|
| Basic Mirrors | No | Free | GPT-3.5 | May have usage limits, stability issues |
| Enhanced Mirrors | Usually | Free/Paid tiers | GPT-3.5/GPT-4 | May require payment for advanced features |
| International Mirrors | Varies | Varies | Multiple models | Requires VPN or international network |
| Aggregator Mirrors | Usually | Varies | Multiple AI services | Complex interface, may have stability issues |

Sources: [README.md:104-1003]()

## User Access Flow

The following diagram illustrates how users interact with different types of ChatGPT mirrors:

```mermaid
sequenceDiagram
    actor "User"
    participant "Mirror Site Interface" as Mirror
    participant "OpenAI API" as API
    participant "Alternative LLM" as AltLLM
    
    User->>Mirror: Enter query
    
    alt API-based Mirror
        Mirror->>API: Forward request
        API->>Mirror: Return response
    else Alternative Model Mirror
        Mirror->>AltLLM: Process with alternative model
        AltLLM->>Mirror: Return response
    end
    
    Mirror->>User: Display response
    
    alt Login Required Mirror
        Note over User,Mirror: Initial authentication required
        User->>Mirror: Login
        Mirror->>User: Session established
    end
    
    alt International Network Required
        Note over User,Mirror: VPN or international network needed
    end
```

Sources: [README.md:104-1003]()

## Notable Mirror Sites

The repository highlights certain mirror sites as particularly noteworthy. These include:

### Recommended Sites

The repository specifically recommends a few mirror sites at the beginning of the listing, suggesting these provide the best combination of reliability, features, and accessibility:

1. **1Chat**: Free GPT service without login requirements
2. **AI问答宝**: Supports GPT-4 and provides ChatGPT mirror functionality
3. **Poixe AI**: API forwarding service supporting GPT-4.1
4. **1Ai-GPT4.0专业版**: Offers GPT-4 with unlimited access and GPT-3.5 free tier

### Popular Aggregators

Some sites function as aggregators, providing access to multiple AI models through a single interface:

1. **聊点聚合站**: Described as "the fastest updating AI aggregator site"
2. **liao镜像站**: Supports various models including text-to-image generation
3. **无限 AI 助手**: Offers 40+ models without usage limits

Sources: [README.md:17-46](), [README.md:104-150]()

## Repository Organization

ChatGPT mirror sites are a central component of the carrot repository, but exist as part of a broader ecosystem of AI tools. The following diagram illustrates how the ChatGPT mirrors section fits into the overall repository structure:

```mermaid
graph TD
    subgraph "Free ChatGPT Site List Repository"
        A["README.md Main Document"]
        
        B["Recommended Sites Section"]
        C["Hot Sites Section"]
        D["ChatGPT Mirrors Section"]
        E["Other AI Tool Categories"]
        
        A --> B
        A --> C
        A --> D
        A --> E
        
        E --> E1["AI Painting Sites"]
        E --> E2["Domestic AI Models"]
        E --> E3["Foreign AI Models"]
        E --> E4["Office Tools"]
        E --> E5["AI Programming Tools"]
        E --> E6["AI Life Tools"]
        E --> E7["ChatGPT Applications"]
        E --> E8["AI Navigation Sites"]
    end
    
    D --> |"Contains"| D1["Free, No-Login Mirrors"]
    D --> |"Contains"| D2["Login-Required Mirrors"]
    D --> |"Contains"| D3["International Access Mirrors"]
    D --> |"Contains"| D4["Enhanced Feature Mirrors"]
```

Sources: [README.md:1-11](), [README.md:104-1003]()

## Benefits and Limitations

### Benefits of Using Mirror Sites

1. **Accessibility**: Access to ChatGPT functionality in regions where the official service is limited or blocked
2. **Free Access**: Many mirrors offer free access to capabilities that might require payment on the official platform
3. **No Registration**: Some mirrors allow usage without creating an account
4. **Feature Extensions**: Some mirrors add capabilities beyond what the official service offers

### Limitations and Considerations

1. **Reliability**: Mirror sites may not be as stable or reliable as the official service
2. **Security Concerns**: Users should exercise caution with sensitive information as mirror sites lack official security guarantees
3. **Model Quality**: Some mirrors may use different models or configurations that produce lower-quality results
4. **Legal Considerations**: Some mirror sites may operate in gray areas regarding terms of service

## Finding the Right Mirror Site

When selecting a ChatGPT mirror site from the repository, users should consider:

1. **Access Requirements**: Whether they need a VPN or can access domestically
2. **Authentication Needs**: Whether they're willing to register or prefer no-login options
3. **Feature Requirements**: Whether they need specific capabilities like GPT-4 access
4. **Reliability Preferences**: Whether they prioritize recommended sites for better stability

The repository's tagging system and organization make it easy to filter options based on these criteria.

Sources: [README.md:52-55](), [README.md:104-1003]()

## Related Resources

For users looking to explore beyond ChatGPT mirror sites, the repository provides additional categories:

1. **AI Navigation Sites**: Directories of AI tools beyond those listed in the repository
2. **AI Large Model Ecosystem**: Information about other large language models, both domestic and international
3. **ChatGPT Applications**: Specialized applications built on top of ChatGPT

Users can refer to these sections for more specialized AI tool needs beyond basic ChatGPT functionality.

Sources: [README.md:1600-1922](), [README.md:1036-1228](), [README.md:1530-1596]()

---

# Page: AI Large Model Ecosystem

# AI Large Model Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of the large language models (LLMs) listed in the carrot repository, both domestic (primarily Chinese) and international. It explains their categorization, key characteristics, and how they fit within the broader AI tools ecosystem that the repository catalogs. For information about ChatGPT mirror sites specifically, see [ChatGPT and Mirror Sites](#3.2).

## Introduction to Large Language Models

Large Language Models (LLMs) form the foundation of many AI applications in the carrot repository. These models are massive neural networks trained on extensive text data, enabling them to understand and generate human-like text, answer questions, create content, and perform various language-based tasks. 

The repository tracks both domestic (primarily Chinese) and foreign large models, providing users with information about their capabilities, access methods, and unique features.

```mermaid
graph TB
    subgraph "AI Large Model Ecosystem"
        subgraph "Domestic Models"
            dom1["通义千问/Qwen"] 
            dom2["文心一言/Ernie Bot"]
            dom3["讯飞星火/Xinghuo"]
            dom4["360智脑/360 Zhinao"]
            dom5["百川大模型/Baichuan"]
            dom6["豆包/Doubao"]
            dom7["天工/Tiangong"]
            dom8["智谱清言/ChatGLM"]
            dom9["腾讯混元/Hunyuan"]
            dom10["华为小艺/Xiaoyi"]
            dom11["扣子/Koze"]
            dom12["Deep Seek"]
        end
        
        subgraph "Foreign Models"
            for1["ChatGPT/GPT-4"]
            for2["Gemini"]
            for3["Llama"]
            for4["Claude AI"]
            for5["Grok"]
        end
    end
```

Sources: [README.md:1036-1228]()

## Domestic AI Large Models

The repository lists a comprehensive collection of Chinese AI large models, which have seen rapid development and widespread adoption within China. These models are often developed by major technology companies and have specific strengths in Chinese language understanding and cultural context.

### Key Domestic Models

| Model Name | Developer | Key Features |
|------------|-----------|--------------|
| 华为小艺 (Xiaoyi) | Huawei | Huawei's flagship AI assistant |
| 通义千问 (Tongyi Qianwen) | Alibaba | Continuously evolving AI model with strong knowledge capabilities |
| 文心一言 (Ernie Bot) | Baidu | Versatile model for content creation and document processing |
| 讯飞星火 (Xinghuo) | iFLYTEK | Cognitive large model with speech recognition integration |
| 腾讯混元 (Hunyuan) | Tencent | Powerful language model with strong reasoning abilities |
| 豆包 (Doubao) | ByteDance | ByteDance's AI assistant with creative capabilities |
| 智谱清言 (ChatGLM) | Zhipu Technology | Based on GLM architecture with conversational abilities |
| 百川大模型 (Baichuan) | Baichuan AI | Focused on world knowledge and creative writing |
| 360智脑 (Zhinao) | 360 | Security-focused AI platform |
| 天工 (Tiangong) | - | Featured on Jiangsu TV, general-purpose AI |

```mermaid
flowchart TD
    subgraph "Domestic LLM Access Methods"
        A["Official Websites"] --> B["Direct API Access"]
        A --> C["Web Interfaces"]
        A --> D["Mobile Applications"]
        
        E["Mirror/Third-Party Sites"] --> F["Alternative Access Points"]
    end
    
    subgraph "Model Categories"
        G["General-Purpose Models"] 
        H["Domain-Specific Models"]
        I["Programming-Focused"]
        J["Creative & Content"]
    end
    
    G --- dom1["通义千问"]
    G --- dom2["文心一言"]
    G --- dom3["讯飞星火"]
    G --- dom10["华为小艺"]
    
    I --- dom9["豆包MarsCode"]
    I --- dom12["Deep Seek"]
    
    J --- dom6["豆包"]
    J --- dom7["天工"]
```

Sources: [README.md:1036-1198]()

## Foreign AI Large Models

The repository catalogs several major international AI large models. These models often require international network access (indicated by the ✈️ symbol in the repository) for users in China.

### Key Foreign Models

| Model Name | Developer | Key Features |
|------------|-----------|--------------|
| ChatGPT/GPT-4 | OpenAI | Pioneer in conversational AI with strong reasoning |
| Gemini | Google | Google's advanced multimodal AI model |
| Llama | Meta | Open-source large language model from Meta |
| Claude AI | Anthropic | Focus on helpful, harmless, and honest AI interactions |
| Grok | xAI | Newer entrant in the LLM space |

Sources: [README.md:1202-1228]()

## Ecosystem Integration and Access Methods

Large language models in the carrot repository connect with the broader AI ecosystem through various interfaces and access methods. The repository uses a tagging system to indicate model characteristics:

- 🆕 Recently updated model
- ⭐ Recommended model or service
- 😄 Free to use
- 🔑 Requires login/password
- ✈️ Requires international network access

```mermaid
graph TD
    subgraph "Language Model Ecosystem Integration"
        A["Large Language Models"] --> B["Mirror Sites"]
        A --> C["Direct Official Access"]
        A --> D["API Services"]
        A --> E["Multi-Model Aggregators"]
        
        B --> F["ChatGPT Mirrors"]
        C --> G["Official Web Interfaces"]
        D --> H["Developer Applications"]
        E --> I["AI Tool Platforms"]
        
        subgraph "Applications"
            J["Office Tools"]
            K["Creative Tools"] 
            L["Programming Tools"]
            M["Life Tools"]
        end
        
        F --> J
        F --> K
        F --> L
        F --> M
        
        G --> J
        G --> K
        G --> L
        G --> M
        
        H --> J
        H --> K
        H --> L
        H --> M
        
        I --> J
        I --> K
        I --> L
        I --> M
    end
```

Sources: [README.md:52-55](), [README.md:1036-1228]()

## Model Selection and Feature Comparison

The large language models in the repository vary significantly in terms of their capabilities, access requirements, and specialized features. Users can select models based on their specific needs:

```mermaid
flowchart LR
    subgraph "User Requirements"
        A["Language Support"] 
        B["Specialized Knowledge"]
        C["Access Location"]
        D["Authentication"]
        E["Cost"]
    end
    
    subgraph "Model Selection"
        F["Domestic Models"]
        G["Foreign Models"]
    end
    
    A --> |"Chinese-focused"| F
    A --> |"English-focused"| G
    
    B --> |"Programming"| prog["豆包MarsCode / GitHub Copilot"]
    B --> |"Creative writing"| creative["通义千问 / Claude"]
    B --> |"Scientific"| sci["DeepSeek / ChatGPT"]
    
    C --> |"Within China"| F
    C --> |"International"| G
    
    D --> |"No login preferred"| free["免费无需登录模型"]
    D --> |"Account available"| account["需要账号模型"]
    
    E --> |"Free services"| free2["免费服务"]
    E --> |"Paid services"| paid["付费服务"]
```

Sources: [README.md:1036-1228]()

## Model to Application Relationships

The large language models serve as the foundation for various specialized applications in the AI ecosystem, forming a hierarchical relationship:

| Application Category | Example Applications | Underlying Models |
|----------------------|----------------------|-------------------|
| ChatGPT Mirrors | liaobots.work, chat.freegpt.work | GPT-3.5/4 |
| Office Tools | 范文喵, ChatDOC, FineTBot | Various LLMs |
| Programming Tools | Fynix.ai, sqlkiller.com | CodeGPT, ChatGPT |
| AI Painting | 商汤秒画, 360鸿图 | Specialized image models |
| Life Tools | HOTOKE AI | Various LLMs |

Sources: [README.md:104-986](), [README.md:1008-1032](), [README.md:1232-1394](), [README.md:1400-1513](), [README.md:1518-1526]()

## Accessibility and Usage Considerations

When selecting a large language model from the repository, users should consider several factors:

1. **Geographic Accessibility**: Models marked with ✈️ require international network access
2. **Authentication Requirements**: Models marked with 🔑 require login or registration
3. **Cost**: Models marked with 😄 are free to use
4. **Recency**: Models marked with 🆕 have been recently updated
5. **Quality**: Models marked with ⭐ are recommended by the repository maintainers

```mermaid
flowchart TD
    subgraph "User Decision Process"
        A["Need for AI Service"] --> B["Location Consideration"]
        B --> |"In China without VPN"| C["Domestic Models"]
        B --> |"Global access"| D["All Models Available"]
        
        C --> E["Authentication Preference"]
        D --> E
        
        E --> |"No login"| F["Free & Open Models"]
        E --> |"Login acceptable"| G["Account-based Models"]
        
        F --> H["Feature Requirements"]
        G --> H
        
        H --> |"General purpose"| I["Recommended General LLMs"]
        H --> |"Specialized need"| J["Domain-specific LLMs"]
        
        I --> K["Make final selection"]
        J --> K
    end
```

Sources: [README.md:52-55](), [README.md:1036-1228]()

## Summary

The AI Large Model Ecosystem in the carrot repository represents a comprehensive catalog of both domestic Chinese and international large language models. These models form the foundation of many specialized AI applications and are accessible through various interfaces including official websites, mirror sites, and specialized platforms.

The repository's classification system helps users identify models based on their accessibility, cost, authentication requirements, and special features, facilitating informed choices for different use cases and requirements.

---

# Page: Creative AI Tools

# Creative AI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the creative AI tools listed in the Carrot repository, focusing specifically on AI-powered tools for creative content generation such as images, artwork, and creative writing. For information about productivity AI tools or AI programming assistants, see [Productivity and Development AI Tools](#3.5).

## Overview of Creative AI Tools

Creative AI tools in the Carrot repository primarily include image generation platforms and creative writing assistants. These tools allow users to generate visual and written content through AI capabilities, typically by providing text prompts or descriptions that are then transformed into creative outputs.

The repository categorizes creative AI tools under dedicated sections, primarily "AI绘画" (AI Painting) for image generation tools, while creative writing tools are found within the "办公" (Office) section.

### Creative AI Tools Classification

Creative AI tools in the repository follow the same classification system as other tools, using icons to indicate:

| Icon | Meaning |
|------|---------|
| 🆕 | Recently updated tool |
| ⭐ | Recommended tool |
| 😄 | Free to use without restrictions |
| 🔑 | Requires login or password |
| ✈️ | Requires international network access |

Sources: [README.md:53-54]()

## AI Image Generation Tools

The repository lists several AI image generation tools that transform text descriptions into visual artwork. These tools are primarily listed in the "AI绘画" (AI Painting) section.

### Key AI Image Generation Tools

The repository highlights three main AI painting/image generation tools:

1. **商汤秒画 (SenseMiaohua)** - An AI image generation tool from SenseTime that creates images based on text descriptions
2. **360鸿图 (360 Hongtu)** - A text-to-image creation platform by 360 company
3. **瓜皮AI绘画 (Guapi MJ)** - A Midjourney-based AI painting tool

These tools represent the primary focus of the dedicated AI painting section, offering various approaches to AI-powered image creation.

Sources: [README.md:1006-1033]()

### AI Image Generation Tool Structure

```mermaid
flowchart TD
    subgraph "AI绘画 Section"
        MainSection["AI Painting Tools\n(README.md:1006-1033)"]
        Tool1["SenseMiaohua\n商汤秒画\nText-to-image from SenseTime"]
        Tool2["360 Hongtu\n360鸿图\nText-to-image platform"]
        Tool3["Guapi MJ\n瓜皮AI绘画\nMidjourney-based painting"]
        
        MainSection --> Tool1
        MainSection --> Tool2
        MainSection --> Tool3
    end
```

Sources: [README.md:1010-1032]()

## Creative Writing Tools

While not categorized in a dedicated creative writing section, the repository includes several AI-powered writing and content generation tools within the "办公" (Office) section that serve creative purposes.

### Key Creative Writing Tools

Notable creative writing tools in the repository include:

1. **范文喵 (FanwenMiao)** - A writing tool targeted at university students
2. **朱鸾AI写作助手 (Zhuluan AI Writing Assistant)** - An AI article generation tool
3. **Friday AI** - An intelligent writing assistant
4. **BibiGPT** - A tool for summarizing audio and video content
5. **MotionGo** - A tool for generating PowerPoint presentations through conversational commands

These tools enable users to create various types of written content with AI assistance.

Sources: [README.md:1232-1395]()

### Creative Writing Tool Structure

```mermaid
flowchart TD
    subgraph "办公 Section"
        MainSection["Creative Writing Tools\n(Selected from Office section)"]
        
        Tool1["FanwenMiao\n范文喵\nWriting tool for students"]
        Tool2["Zhuluan\n朱鸾AI写作助手\nAI article generator"]
        Tool3["Friday AI\nIntelligent writing"]
        Tool4["BibiGPT\nAudio/video content summarization"]
        Tool5["MotionGo\nPPT generation through AI commands"]
        
        MainSection --> Tool1
        MainSection --> Tool2
        MainSection --> Tool3
        MainSection --> Tool4
        MainSection --> Tool5
    end
```

Sources: [README.md:1246-1250](), [README.md:1309-1313](), [README.md:1334-1338](), [README.md:1318-1322](), [README.md:1342-1346]()

## User Interaction Flow with Creative AI Tools

The following diagram illustrates how users interact with creative AI tools through the Carrot repository:

```mermaid
sequenceDiagram
    actor User
    participant Repo as "Carrot Repository"
    participant AITool as "Creative AI Tool"
    participant Output as "Creative Output"
    
    User->>Repo: Browse Creative AI sections
    Repo->>User: Display available tools with tags (😄,🔑,✈️)
    User->>Repo: Select tool based on needs
    Repo->>User: Provide link to external tool
    User->>AITool: Access tool through provided link
    
    alt Text-to-Image Generation
        User->>AITool: Enter text description of desired image
        AITool->>Output: Generate image based on description
        Output->>User: Deliver AI-generated artwork
    else Creative Writing
        User->>AITool: Provide writing context or requirements
        AITool->>Output: Generate creative text content
        Output->>User: Deliver AI-written content
    end
```

Sources: [README.md:1010-1032](), [README.md:1246-1350]()

## Tool Entry Structure

Each creative AI tool in the repository is listed with a consistent structure, making it easy for users to find and evaluate tools. The structure of each tool entry is as follows:

```mermaid
graph LR
    subgraph "Tool Entry Components"
        A["Index Number"] --> B["Favicon"]
        B --> C["Tool Name with Link"]
        C --> D["Description"]
        D --> E["Tags/Indicators"]
        E --> F["Direct Link"]
    end
    
    subgraph "Example: SenseMiaohua Entry"
        G1["1"] --> G2["Favicon Image"]
        G2 --> G3["商汤秒画 (with link)"]
        G3 --> G4["商汤秒画SenseMirage..."]
        G4 --> G5["(Tags if any)"]
        G5 --> G6["🔗"]
    end
```

Sources: [README.md:1010-1016]()

## Relationship Between Creative AI Tools and Other Repository Sections

Creative AI tools are part of a broader ecosystem of AI tools in the repository. The following diagram shows how these tools relate to other main categories:

```mermaid
graph TD
    subgraph "Carrot Repository Structure"
        Main["Free ChatGPT Site List\n(Main Repository)"]
        
        ChatGPT["ChatGPT Sites\n(README.md:104-1003)"]
        CreativeAI["Creative AI Tools\n(Current Section)"]
        LLMs["AI Large Models\n(README.md:1036-1228)"]
        Office["Office Tools\n(README.md:1232-1395)"]
        Programming["AI Programming\n(README.md:1399-1513)"]
        Life["AI Life Tools\n(README.md:1517-1526)"]
        
        Main --> ChatGPT
        Main --> CreativeAI
        Main --> LLMs
        Main --> Office
        Main --> Programming
        Main --> Life
        
        CreativeAI --> Painting["AI Painting\n(README.md:1006-1033)"]
        Office --> Writing["Writing Tools\n(Creative writing subset)"]
        
        Painting --> P1["SenseMiaohua\n商汤秒画"]
        Painting --> P2["360 Hongtu\n360鸿图"]
        Painting --> P3["Guapi MJ\n瓜皮AI绘画"]
        
        Writing --> W1["FanwenMiao\n范文喵"]
        Writing --> W2["Zhuluan\n朱鸾AI写作助手"]
        Writing --> W3["Friday AI"]
        Writing --> W4["BibiGPT"]
        Writing --> W5["MotionGo"]
    end
```

Sources: [README.md:1-1922]()

## Features of AI Image Generation Tools

The AI image generation tools featured in the repository allow users to:

1. Generate images from text descriptions
2. Create artwork in various styles and aesthetics
3. Produce visual content without requiring artistic skills
4. Obtain usable images for personal or professional purposes

The tools differ in their approach, with SenseMiaohua (商汤秒画) offering a quick drawing solution, 360 Hongtu (360鸿图) providing an integrated platform, and Guapi MJ (瓜皮AI绘画) leveraging Midjourney technology.

Sources: [README.md:1010-1032]()

## Features of Creative Writing Tools

The creative writing tools found in the Office section of the repository enable:

1. AI-assisted content creation for various formats
2. Article and essay writing assistance
3. Content summarization
4. Presentation generation
5. Specialized writing for students and professionals

These tools leverage AI to assist with the creative writing process, offering solutions for different types of written content needs.

Sources: [README.md:1246-1346]()

## Finding and Selecting Creative AI Tools

When searching for creative AI tools in the repository, users should consider:

1. **Tool type** - Whether they need image generation, writing assistance, or other creative functions
2. **Access requirements** - Free use (😄) vs. login required (🔑) vs. international network access (✈️)
3. **Recommendation status** - Tools marked with (⭐) are highlighted as particularly useful
4. **Update status** - Recently updated tools (🆕) may offer newer features or improvements

The repository's structure makes it straightforward to find creative AI tools by browsing the dedicated AI Painting section for image generation or the Office section for writing tools.

Sources: [README.md:53-54](), [README.md:1006-1033](), [README.md:1232-1350]()

## Summary

Creative AI tools in the Carrot repository focus primarily on image generation and creative writing capabilities. These tools allow users to leverage AI for creating visual and written content through simple interfaces, typically by providing descriptive prompts that the AI transforms into creative outputs.

The repository's organization and tagging system make it easy to find appropriate creative AI tools based on specific needs, access requirements, and recommendation status, helping users navigate the growing landscape of AI-powered creative solutions.

Sources: [README.md:1006-1033](), [README.md:1232-1395]()

---

# Page: Productivity and Development AI Tools

# Productivity and Development AI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the productivity and development-focused AI tools listed in the carrot repository. These tools leverage AI to enhance workplace efficiency, automate content creation, aid in document processing, and assist with software development tasks. The document outlines the classification, features, and organization of these tools within the repository's broader AI tool ecosystem.

## Overview of Productivity and Development AI Tools

The carrot repository categorizes AI tools into various sections, with Productivity and Development tools representing two major categories. These tools are designed to assist users with work-related tasks and programming challenges through AI capabilities.

### Tool Classification System

All productivity and development tools use the same classification system as other tools in the repository:

| Symbol | Meaning |
|--------|---------|
| 🆕 | Recently updated tool |
| ⭐ | Recommended by repository maintainers |
| 😄 | Free to use without restrictions |
| 🔑 | Requires login or password |
| ✈️ | Requires international network access |

### Ecosystem Positioning

```mermaid
graph TD
    AIToolsEcosystem["AI Tools Ecosystem"] --> ConversationalAI["Conversational AI"]
    AIToolsEcosystem --> CreativeAI["Creative AI"]
    AIToolsEcosystem --> ProductivityAI["Productivity AI"]
    AIToolsEcosystem --> DevelopmentAI["Development AI"]
    
    ProductivityAI --> OfficeTools["Office Document Tools"]
    ProductivityAI --> WritingAssistants["Writing Assistants"]
    ProductivityAI --> DataVisualization["Data & Visualization"]
    ProductivityAI --> SpecializedTools["Specialized Tools"]
    
    DevelopmentAI --> CodeGeneration["Code Generation"]
    DevelopmentAI --> SQLTools["SQL & Database Tools"]
    DevelopmentAI --> DevAssistants["Developer Assistants"]
    DevelopmentAI --> SpecializedDevTools["Specialized Dev Tools"]
    
    OfficeTools -.-> DocTools["ChatDOC, DocsGPT"]
    WritingAssistants -.-> WriteTools["DeepL Write, 朱鸾AI, 范文喵"]
    DataVisualization -.-> VisTools["BibiGPT, AI Colors"]
    SpecializedTools -.-> SpecTools["MotionGo, 周报通, 得理法律大模型"]
    
    CodeGeneration -.-> CodeTools["GitHub Copilot, Codeium"]
    SQLTools -.-> DbTools["SQL Killer, aihelperbot"]
    DevAssistants -.-> DevTools["Tabnine AI, Fynix.ai, Wbot-2"]
    SpecializedDevTools -.-> SpecDevTools["regex.ai, cursor.so"]
```

Sources: [README.md:1232-1513]()

## Productivity AI Tools

The productivity tools section includes AI-powered solutions for office tasks, document processing, writing, and specialized work functions.

### Document Processing Tools

Document processing tools help users analyze, summarize, and extract information from documents:

- **ChatDOC**: AI-powered document analysis and interaction tool
- **DocsGPT**: Technical documentation assistant focused on extracting information
- **Chat2doc.cn**: Document processing and analysis platform

### Writing and Content Creation

These tools assist with generating and refining written content:

- **范文喵 (FanWenMiao)**: Writing tool specifically targeting university students
- **DeepL Write**: AI-powered writing assistant with multilingual support
- **朱鸾AI写作助手 (ZhuLuan AI)**: AI article generator
- **Friday AI**: Smart writing assistant for various content types

### Presentation and Visualization

Tools for creating visual content and presentations:

- **MotionGo**: Command-based intelligent dialog system for PowerPoint generation
- **AI Colors**: AI-powered color palette generator for design work
- **BibiGPT**: Tool for summarizing audio and video content with one click

### Specialized Office Tools

Task-specific productivity tools:

- **周报通 (ZhouBaoTong)**: Work report generator
- **AI帮个忙 (AI Help)**: Multi-function AI assistant for various office tasks
- **得理法律大模型 (Deli Legal Model)**: AI legal model for legal document and case analysis
- **Notion AI**: Integrated AI assistant within the Notion platform

```mermaid
flowchart TD
    ProductivityTools["Productivity AI Tools"] --> DocumentProcessing["Document Processing"]
    ProductivityTools --> ContentCreation["Writing & Content Creation"]
    ProductivityTools --> Visualization["Presentation & Visualization"]
    ProductivityTools --> SpecializedOffice["Specialized Office Tools"]
    
    DocumentProcessing --> ChatDOC["ChatDOC\n(Document Analysis)"]
    DocumentProcessing --> DocsGPT["DocsGPT\n(Technical Documentation)"]
    
    ContentCreation --> DeepLWrite["DeepL Write\n(Multilingual Writing)"]
    ContentCreation --> ZhuluanAI["朱鸾AI写作助手\n(Article Generation)"]
    ContentCreation --> FanWenMiao["范文喵\n(Academic Writing)"]
    
    Visualization --> MotionGo["MotionGo\n(PowerPoint Generation)"]
    Visualization --> AIColors["AI Colors\n(Color Palette Generation)"]
    Visualization --> BibiGPT["BibiGPT\n(Media Summarization)"]
    
    SpecializedOffice --> ZhouBaoTong["周报通\n(Work Reports)"]
    SpecializedOffice --> DeliLegal["得理法律大模型\n(Legal Analysis)"]
    SpecializedOffice --> AIBangGeMang["AI帮个忙\n(Office Assistant)"]
```

Sources: [README.md:1232-1394]()

## Development AI Tools

Development tools focus on assisting programmers, data scientists, and IT professionals with code creation, database queries, and other technical tasks.

### Code Generation

These tools generate code based on natural language descriptions:

- **Fynix.ai**: AI coding assistant for developers
- **GitHub Copilot**: AI pair programming tool integrated with IDEs
- **Codeium**: Code completion platform similar to Copilot
- **cursor.so**: AI-powered code generation tool

### SQL and Database Tools

Specialized tools for database interactions:

- **sqlkiller.com**: Fast SQL generation using AI
- **aihelperbot.com**: AI-powered SQL builder

### Developer Assistants

General programming assistance tools:

- **Tabnine AI**: AI coding assistant that integrates with multiple IDEs
- **Wbot-2**: Second-generation language model from the WZH team
- **bito.ai**: Programming assistance tool
- **智普AI (ZhiPu AI)**: Cognitive model for developers

### Specialized Development Tools

Tools for specific development needs:

- **regex.ai**: AI tool for generating regular expressions
- **AWS CodeWhisperer**: Amazon's AI code generator

```mermaid
flowchart TD
    DevelopmentTools["Development AI Tools"] --> CodeGeneration["Code Generation"]
    DevelopmentTools --> SQLDatabase["SQL & Database Tools"]
    DevelopmentTools --> DevAssistants["Developer Assistants"]
    DevelopmentTools --> SpecializedDevTools["Specialized Dev Tools"]
    
    CodeGeneration --> GitHubCopilot["GitHub Copilot\n(AI Pair Programming)"]
    CodeGeneration --> Codeium["Codeium\n(Code Completion)"]
    CodeGeneration --> CursorSo["cursor.so\n(AI Code Generation)"]
    
    SQLDatabase --> SQLKiller["SQL Killer\n(SQL Generation)"]
    SQLDatabase --> AIHelperBot["aihelperbot\n(SQL Builder)"]
    
    DevAssistants --> TabnineAI["Tabnine AI\n(IDE Integration)"]
    DevAssistants --> FynixAI["Fynix.ai\n(Coding Helper)"]
    DevAssistants --> Wbot2["Wbot-2\n(Language Model)"]
    DevAssistants --> BitoAI["bito.ai\n(Programming Assistant)"]
    
    SpecializedDevTools --> RegexAI["regex.ai\n(Regular Expression Generator)"]
    SpecializedDevTools --> CodeWhisperer["AWS CodeWhisperer\n(Amazon's AI Code Generator)"]
    SpecializedDevTools --> ZhiPuAI["智普AI\n(Cognitive Model)"]
```

Sources: [README.md:1398-1513]()

## User Interaction and Workflow

The following diagram illustrates how users interact with productivity and development AI tools:

```mermaid
sequenceDiagram
    participant User
    participant NLInterface as "Natural Language Interface"
    participant AIProcessing as "AI Processing Engine"
    participant ProductivityTool as "Productivity Tool"
    participant DevelopmentTool as "Development Tool"
    participant Output as "Generated Output"
    
    User->>NLInterface: Enter natural language request
    NLInterface->>AIProcessing: Process request
    
    alt Productivity Task
        AIProcessing->>ProductivityTool: Route to appropriate tool
        ProductivityTool->>ProductivityTool: Generate content
        ProductivityTool->>Output: Format document/presentation
    else Development Task
        AIProcessing->>DevelopmentTool: Route to appropriate tool
        DevelopmentTool->>DevelopmentTool: Generate code/query
        DevelopmentTool->>Output: Format solution
    end
    
    Output->>User: Deliver completed work
    User->>Output: Review and refine
    Output->>User: Final product
```

Sources: [README.md:1232-1513]()

## Key Features and Capabilities

### Productivity Tools Features

- Natural language interfaces for generating documents and content
- Document analysis and summarization capabilities
- Data visualization and transformation
- Specialized domain knowledge (legal, business, academic)
- Multi-format content generation (text, slides, reports)

### Development Tools Features

- Code generation based on natural language descriptions
- Code completion and suggestion
- SQL query generation and optimization
- Specialized tools for specific development tasks
- Integration with development environments and workflows

## Tool Accessibility Matrix

The following table shows the accessibility characteristics of various productivity and development tools:

| Category | Tool | Free (😄) | Login Required (🔑) | International Network (✈️) |
|----------|------|-----------|---------------------|---------------------------|
| Document Processing | ChatDOC | ❌ | ✅ | ✅ |
| Document Processing | DocsGPT | ❌ | ❌ | ✅ |
| Content Creation | DeepL Write | ✅ | ❌ | ❌ |
| Content Creation | 范文喵 | ✅ | ❌ | ❌ |
| Code Generation | GitHub Copilot | ❌ | ✅ | ✅ |
| Code Generation | Codeium | ✅ | ✅ | ❌ |
| SQL Tools | SQL Killer | ❌ | ❌ | ✅ |
| Developer Assistant | Tabnine AI | ✅ | ✅ | ❌ |

Sources: [README.md:1232-1513]()

## Notable Tools Highlights

### Featured Productivity Tools

- **ChatDOC**: Allows AI-powered conversations with PDF documents
- **MotionGo**: Generates professional PowerPoint presentations from simple text prompts
- **得理法律大模型**: Specializes in legal document analysis and case research using AI
- **范文喵**: Provides academic writing assistance for university students

### Featured Development Tools  

- **Fynix.ai**: Coding assistant recently updated (marked with 🆕)
- **SQL Killer**: Generates efficient SQL queries from natural language descriptions
- **regex.ai**: Simplifies the creation of regular expressions through AI
- **GitHub Copilot**: Industry-leading AI pair programming assistant

Sources: [README.md:1232-1513]()

## Integration with Other Repository Sections

The productivity and development tools complement other AI tools in the repository:

- They can work alongside ChatGPT mirrors for enhanced functionality
- They often leverage large language models covered in the AI Large Model Ecosystem section
- Some tools cross over with creative AI tools, especially in content generation
- Many tools are included in AI navigation sites listed in the repository

Sources: [README.md:1232-1513]()

---

# Page: Navigation and Discovery

# Navigation and Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how to effectively use the carrot repository to find appropriate AI tools and understand the role of AI navigation sites in discovering additional AI resources. For information about how AI tools are categorized and tagged in the repository, see [AI Tool Classification System](#2).

## Repository Structure and Organization

The carrot repository is organized as a README.md file containing a curated list of AI tools categorized by functionality. The repository is published at https://cc.ai55.cc/ and structured to help users quickly find appropriate AI tools based on their needs.

### Repository Structure Diagram

```mermaid
flowchart TD
    A["README.md Structure"] --> B["推荐 (Recommended)"]
    A --> C["热门 (Hot)"]
    A --> D["ChatGPT"]
    A --> E["AI绘画 (AI Painting)"]
    A --> F["国产AI大模型 (Domestic AI Large Models)"]
    A --> G["国外AI大模型 (Foreign AI Large Models)"]
    A --> H["办公 (Office)"]
    A --> I["AI编程 (AI Programming)"]
    A --> J["AI生活 (AI Life)"]
    A --> K["ChatGPT应用 (ChatGPT Applications)"]
    A --> L["AI导航站 (AI Navigation Sites)"]
```

Sources: [README.md:15-1923]()

Each category contains multiple AI tools presented in table format with consistent columns:
1. Numbering
2. Icon
3. Tool name with hyperlink
4. Brief description
5. Link button

### Tag System Reference

To help users identify tool characteristics at a glance, the repository employs a consistent tagging system:

| Tag | Meaning |
|-----|---------|
| 🆕 | Recently updated |
| ⭐ | Recommended tool |
| 😄 | Free to use |
| 🔑 | Requires login or password |
| ✈️ | Requires international network access |

Sources: [README.md:52-54]()

## Tool Discovery Process

The discovery process in the carrot repository is designed to help users find appropriate AI tools based on their specific needs, accessibility requirements, and preferences.

### Repository Navigation Flow

```mermaid
flowchart TD
    A["User"] --> B["README.md"]
    B -->|"Lines 15-48"| C["推荐 (Recommended)"]
    B -->|"Lines 58-101"| D["热门 (Hot)"]
    B -->|"Lines 104-1003"| E["ChatGPT"]
    B -->|"Lines 1006-1033"| F["AI绘画 (AI Painting)"]
    B -->|"Lines 1036-1199"| G["国产AI大模型"]
    B -->|"Lines 1202-1228"| H["国外AI大模型"]
    B -->|"Lines 1231-1395"| I["办公 (Office)"]
    B -->|"Lines 1398-1514"| J["AI编程"]
    B -->|"Lines 1517-1527"| K["AI生活"]
    B -->|"Lines 1530-1597"| L["ChatGPT应用"]
    B -->|"Lines 1600-1923"| M["AI导航站"]
    
    N["Tag System (Lines 52-54)"] -.-> O["🆕:最近更新"]
    N -.-> P["⭐:推荐"]
    N -.-> Q["😄:免费使用"]
    N -.-> R["🔑:需要登陆或密码"]
    N -.-> S["✈️:需国际网络进行访问"]
```

Sources: [README.md:15-1923]()

### Key Discovery Paths

Depending on your specific needs, there are several entry points for discovering AI tools in the repository:

1. **Direct Category Navigation**: Browse to the specific category for your use case (e.g., ChatGPT, AI Painting)
2. **Start with Recommendations**: Begin with the "Recommended" section for high-quality, verified tools
3. **Check Hot Tools**: Review the "Hot" section for trending and popular tools
4. **Filter by Tags**: Use the tag system to find tools matching your accessibility requirements

### Tool Selection Workflow

The following diagram illustrates a typical workflow for selecting an appropriate AI tool from the repository:

```mermaid
sequenceDiagram
    participant User
    participant Repository as "README.md"
    participant Tool as "External AI Tool"
    
    User->>Repository: Visit repository
    alt Looking for specific functionality
        User->>Repository: Navigate to appropriate category section
    else Looking for quality options
        User->>Repository: Check "Recommended" section (lines 15-48)
    else Looking for popular options
        User->>Repository: Check "Hot" section (lines 58-101)
    end
    
    Repository->>User: Present tool options with tags
    User->>User: Filter based on tags and descriptions
    User->>Tool: Select and access tool via link
    Tool->>User: Provide AI service
    
    alt Tool unsuitable
        User->>Repository: Return and select alternative
    end
```

Sources: [README.md:15-101]()

## AI Tool Entry Mapping

Each AI tool in the repository follows a consistent structure with identifiable sections in the README.md file:

```mermaid
flowchart TD
    A["README.md (AI Tool Entries)"] --> B["ChatGPT Section (Lines 104-1003)"]
    A --> C["AI Painting Section (Lines 1006-1033)"]
    A --> D["Navigation Sites Section (Lines 1600-1923)"]
    
    B --> B1["AItianhu (Lines 108-114)"]
    B --> B2["问小白 (Lines 117-122)"]
    B --> B3["聊点聚合站 (Lines 125-130)"]
    
    C --> C1["商汤秒画 (Lines 1010-1016)"]
    C --> C2["360鸿图 (Lines 1019-1024)"]
    C --> C3["瓜皮AI绘画 (Lines 1027-1032)"]
    
    D --> D1["曼巴比特 (Lines 1605-1610)"]
    D --> D2["AI导航星 (Lines 1613-1618)"]
    D --> D3["Gpt Demo (Lines 1621-1626)"]
```

Sources: [README.md:104-1003](), [README.md:1006-1033](), [README.md:1600-1923]()

## Role of AI Navigation Sites

The repository includes a dedicated section for AI navigation sites (lines 1600-1923), which serve as comprehensive directories for discovering additional AI tools. These navigation sites complement the carrot repository by providing:

1. Broader coverage of AI tools
2. Specialized categorization systems
3. Additional filtering options
4. Regular updates on new tools

### Key AI Navigation Resources

The repository lists several important AI navigation sites that can help expand your discovery options:

| Navigation Site | Description | Repository Line Numbers |
|-----------------|-------------|------------------------|
| 曼巴比特 (Mamba Bit) | Tool finder for perfect AI solutions | 1605-1610 |
| AI导航星 | 10,000+ AI tools, 200+ categories | 1613-1618 |
| Gpt Demo | ChatGPT and generative AI resources | 1621-1626 |
| MeoAI | 17,000+ AI tools navigation | 1637-1642 |
| Tool List AI | Best AI tools finder | 1653-1658 |
| AI Valley | AI resource collection | 1669-1674 |
| AIGC导航 | Generative AI tool directory | 1693-1698 |

Sources: [README.md:1600-1923]()

### Navigation Site Utilization Process

The following diagram illustrates how to use AI navigation sites when the repository doesn't contain a suitable tool:

```mermaid
flowchart TD
    A["Need for AI Tool"] --> B{"Found in Carrot Repository?"}
    B -->|"Yes"| C["Use Tool from Repository"]
    B -->|"No"| D["Check AI Navigation Sites (Lines 1600-1923)"]
    D --> E["Browse Category on Navigation Site"]
    E --> F["Compare Multiple Tool Options"]
    F --> G["Select and Try Tool"]
    G --> H{"Tool Meets Needs?"}
    H -->|"Yes"| I["Continue Using Tool"]
    H -->|"No"| J["Return to Navigation Site"]
    J --> F
    
    K["Consider Contributing"] -.-> L["Report New Tool to Repository (Line 10)"]
    I -.-> K
```

Sources: [README.md:1600-1923](), [README.md:10]()

## Leveraging the Discovery System

To make the most effective use of the carrot repository's navigation and discovery features:

1. **Start with specific categories**: Direct your search based on the functionality you need
2. **Use tags to filter options**: Pay attention to the tag indicators for each tool
3. **Try recommended tools first**: Tools marked with ⭐ have been verified as high-quality options
4. **Check update status**: Recently updated tools (🆕) are more likely to be functional
5. **Explore AI navigation sites**: When you need more specialized tools or alternatives

### AI Tool Discovery Ecosystem

```mermaid
flowchart TD
    A["User"] --> B["Carrot Repository (README.md)"]
    B -->|"Direct Tool Links"| C["Specific AI Tools"]
    B -->|"Navigation Site Links (Lines 1600-1923)"| D["AI Navigation Directories"]
    D -->|"Extended Catalogs"| E["Additional AI Tools"]
    E --> C
    C --> F["Tool Feedback"]
    F --> A
    F -.->|"Contribute via Issues (Line 10)"| B
```

Sources: [README.md:1600-1923](), [README.md:10]()

## Contributing to the Discovery Ecosystem

The repository encourages users to contribute to improving the discovery system through the processes outlined in line 10 of the README.md:

1. **Report new sites**: Submit GitHub issues for new AI tools that should be added
2. **Report broken links**: Help maintain the repository by identifying non-functional tools
3. **Tag corrections**: Suggest updates to tags that may be incorrect
4. **Share feedback**: Provide information about your experience with listed tools

The repository provides specific links for contribution:
- Site submission: https://github.com/xx025/carrot/issues/new/choose
- Site feedback: https://github.com/xx025/carrot/issues/new/choose

For more detailed information on contributing to the repository, see the [Contributing](#5) wiki page.

Sources: [README.md:10](), [README.md:1929-1932]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details how to contribute to the carrot repository, which serves as a comprehensive directory of free ChatGPT mirror sites and various AI tools. The contribution process is designed to be straightforward, allowing users to submit new AI tools, report issues with existing entries, or suggest improvements to the repository.

## Why Contribute

The carrot repository aims to maintain an up-to-date, comprehensive list of AI tools and resources for the community. By contributing, you help:

- Keep the directory current with new AI tools
- Ensure existing links remain functional
- Improve categorization and descriptions
- Enhance the overall usability of the resource

## Contribution Methods

There are two primary methods to contribute to the carrot repository:

### 1. GitHub Issues

The main method for contributing is through GitHub issues, which allows you to submit new sites, report failed links, or suggest improvements.

```mermaid
flowchart TD
    A["Visit GitHub Repository<br>github.com/xx025/carrot"] --> B["Click 'Issues' Tab"]
    B --> C["Click 'New Issue' Button"]
    C --> D["Choose Issue Type"]
    D --> E1["New Site Suggestion"]
    D --> E2["Report Failed Site"]
    D --> E3["General Feedback"]
    E1 --> F1["Provide Site Information"]
    E2 --> F2["Provide Error Details"]
    E3 --> F3["Describe Suggestion/Feedback"]
    F1 --> G["Submit Issue"]
    F2 --> G
    F3 --> G
    G --> H["Maintainer Review"]
    H --> I["Changes Implemented in README.md"]
```

Sources: [README.md:10-10](), [README.md:1930-1932]()

### 2. Recommendation Form

For sites you wish to add to the "Recommended" section, you can use the dedicated QQ document form.

```mermaid
flowchart LR
    A["Access QQ Document<br>Link in Repository Footer"] --> B["Complete Recommendation Form"]
    B --> C["Submit Recommendation"]
    C --> D["Maintainer Review"]
    D --> E["Site Added to Recommended Section<br>if Approved"]
```

Sources: [README.md:1932-1932]()

## Contribution Guidelines

### What to Include When Suggesting a New Site

When suggesting a new AI tool or site, include the following information to ensure a complete submission:

```mermaid
flowchart TD
    A["New Site Submission"] --> B["Essential Information"]
    B --> B1["Site URL"]
    B --> B2["Site Name"]
    B --> B3["Brief Description"]
    B --> B4["Suggested Category"]
    
    A --> C["Access Classification"]
    C --> C1["Access Type:<br>Free/Login Required/International Network"]
    C --> C2["Update Status:<br>Recent Update or Standard"]
    C --> C3["Quality Assessment:<br>Recommended or Standard"]
    
    A --> D["Additional Notes"]
    D --> D1["Special Features"]
    D --> D2["Limitations"]
```

Sources: [README.md:18-24](), [README.md:52-54]()

### Understanding the Site Classification System

The repository uses a consistent tagging system to classify AI tools:

| Tag | Meaning |
|-----|---------|
| 🆕 | Recently updated |
| ⭐ | Recommended |
| 😄 | Free to use |
| 🔑 | Requires login or password |
| ✈️ | Requires international network access |

Your contribution should include suggestions for the appropriate tags based on the site's characteristics.

Sources: [README.md:52-54]()

### Site Categories

When suggesting a new site, consider which of the following categories it best fits into:

```mermaid
flowchart TD
    A["AI Tool Categories"] --> B["ChatGPT Sites"]
    A --> C["AI Painting Sites"]
    A --> D["Domestic AI Large Models"]
    A --> E["Foreign AI Large Models"]
    A --> F["Office Tools"]
    A --> G["AI Programming Tools"]
    A --> H["AI Life Tools"]
    A --> I["ChatGPT Applications"]
    A --> J["AI Navigation Sites"]
    
    B --> B1["Mirror sites and ChatGPT alternatives"]
    C --> C1["AI image generation tools"]
    D --> D1["Chinese language models"]
    E --> E1["Non-Chinese language models"]
    F --> F1["Productivity and document tools"]
    G --> G1["Code generation and programming assistants"]
    H --> H1["General lifestyle AI tools"]
    I --> I1["Applications built on top of ChatGPT"]
    J --> J1["Directories and listings of AI tools"]
```

Sources: [README.md:58-1883]()

## Contribution Review Process

Once you submit a contribution, it goes through the following review process:

```mermaid
flowchart LR
    A["Contribution Submitted"] --> B["Initial Review by Maintainers"]
    B --> C1["Approved"]
    B --> C2["Needs Additional Information"]
    B --> C3["Rejected"]
    
    C1 --> D1["Added to README.md"]
    C2 --> D2["Maintainer Requests More Details"]
    D2 --> E["Contributor Provides Information"]
    E --> B
    
    D1 --> F["Site Appears in Repository"]
    F --> G["Periodic Verification of Site Status"]
```

Sources: [README.md:1930-1934]()

## Example of a Good Contribution

Here's an example of what a good site submission in a GitHub issue might look like:

```
Site URL: https://example-ai-tool.com
Site Name: Example AI Assistant
Brief Description: Free chatbot with support for multiple languages and document analysis
Suggested Category: ChatGPT Sites
Access Type: Free to use, no login required
Special Features: Supports document upload and analysis
```

## Site Entry Format

Sites in the repository are formatted in HTML tables with the following structure:

| # | Icon | Name | Description | Link |
|---|------|------|-------------|------|
| Number | Site favicon | Site name linked to URL | Brief description | Quick link |

The repository maintainers will handle the formatting and favicon inclusion when adding your suggested site.

Sources: [README.md:18-24]()

## Best Practices for Contributors

1. **Check for duplicates**: Before submitting, search the repository to ensure the site isn't already listed.
2. **Test the site**: Verify the site is functional before submitting.
3. **Be descriptive**: Provide a clear, concise description of the site's purpose and features.
4. **Use appropriate tags**: Suggest the correct classification tags for your submission.
5. **Provide complete information**: Include all necessary details to make the review process efficient.

## Getting Help

If you have questions about the contribution process, you can:

1. Review this documentation
2. Open a GitHub issue with your question
3. Check existing issues for similar questions

## Conclusion

Your contributions help maintain the carrot repository as a valuable resource for the AI community. Whether you're submitting new sites, reporting issues, or suggesting improvements, your efforts help keep this directory comprehensive and up-to-date.

Thank you for contributing to the Free ChatGPT Site List!