<!-- source: DeepWiki mcp.deepwiki.com · repo xx025/carrot · page 2 AI Tool Classification System · fetched 2026-11-19 -->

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

