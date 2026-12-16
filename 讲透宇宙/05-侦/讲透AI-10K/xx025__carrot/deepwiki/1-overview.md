<!-- source: DeepWiki mcp.deepwiki.com · repo xx025/carrot · page 1 Overview · fetched 2026-11-19 -->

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

