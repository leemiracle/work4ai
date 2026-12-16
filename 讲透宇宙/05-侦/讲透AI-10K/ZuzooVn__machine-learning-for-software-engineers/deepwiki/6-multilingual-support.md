<!-- source: DeepWiki mcp.deepwiki.com · repo ZuzooVn/machine-learning-for-software-engineers · page 6 Multilingual Support · fetched 2026-11-19 -->

# Multilingual Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-fr-FR.md](README-fr-FR.md)
- [README-pt-BR.md](README-pt-BR.md)
- [README-zh-CN.md](README-zh-CN.md)

</details>



This document provides a technical overview of the multilingual support system implemented in the Machine Learning for Software Engineers repository. It details the structure, organization, and functionality of the language translations available in the codebase, enabling non-English speaking users to access the learning path in their preferred language.

## Available Languages

The repository currently supports the following languages:

- English (default)
- Chinese (Simplified)
- French
- Portuguese (Brazilian)

Each language version maintains the same structure and content as the original English version but is translated to accommodate speakers of different languages.

### Language Distribution Diagram

```mermaid
graph TD
    Root["Machine Learning for Software Engineers"]
    English["English (README.md)"]
    Chinese["Chinese (README-zh-CN.md)"]
    French["French (README-fr-FR.md)"]
    Portuguese["Portuguese (README-pt-BR.md)"]
    
    Root --> English
    Root --> Chinese
    Root --> French
    Root --> Portuguese
```

Sources: [README-zh-CN.md:1-13](), [README-fr-FR.md:1-20](), [README-pt-BR.md:1-16]()

## File Structure and Naming Convention

The multilingual support follows a consistent file naming pattern:

- The primary English version is stored in `README.md`
- Translated versions follow the pattern: `README-{language-code}.md`

Language codes use the format `{language}-{COUNTRY}` where:
- `language` is the lowercase ISO 639-1 language code
- `COUNTRY` is the uppercase ISO 3166-1 country/region code

### Naming Convention Diagram

```mermaid
flowchart TD
    Convention["File Naming Convention"]
    Default["README.md (Default English)"]
    Translated["README-{language-code}.md (Translations)"]
    
    Convention --> Default
    Convention --> Translated
    
    subgraph "Language Codes Used"
        ZhCN["zh-CN: Chinese (Simplified)"]
        FrFR["fr-FR: French"]
        PtBR["pt-BR: Portuguese (Brazil)"]
    end
    
    Translated --> ZhCN
    Translated --> FrFR
    Translated --> PtBR
```

Sources: [README-zh-CN.md](), [README-fr-FR.md](), [README-pt-BR.md]()

## Cross-Language Navigation

Users can easily switch between different language versions through dedicated translation links included in each file. Each README file contains links to all other language versions, creating a fully connected network of language options.

### Language Navigation Diagram

```mermaid
graph LR
    English["English (README.md)"]
    Chinese["Chinese (README-zh-CN.md)"]
    French["French (README-fr-FR.md)"]
    Portuguese["Portuguese (README-pt-BR.md)"]
    
    English <--> Chinese
    English <--> French
    English <--> Portuguese
    Chinese <--> French
    Chinese <--> Portuguese
    French <--> Portuguese
```

The navigation links are typically placed near the top of each document, making it easy for users to switch languages without scrolling through content.

Sources: [README-fr-FR.md:17](), [README-zh-CN.md:7-9]()

## Content Structure

All language versions maintain the same structural organization as the original English version. This consistent structure ensures that users can easily find corresponding information regardless of which language version they are using.

### Translation Content Structure

```mermaid
graph TD
    subgraph "Content Structure (Consistent Across All Languages)"
        Intro["Introduction"]
        Purpose["Purpose & Goals"]
        TOC["Table of Contents"]
        Prerequisites["Prerequisites"]
        Plan["Daily Learning Plan"]
        Resources["Learning Resources"]
        Community["Community Resources"]
        Interview["Interview Questions"]
    end
    
    English["README.md (English)"]
    Chinese["README-zh-CN.md (Chinese)"]
    French["README-fr-FR.md (French)"]
    Portuguese["README-pt-BR.md (Portuguese)"]
    
    English --- Intro
    English --- Purpose
    English --- TOC
    English --- Prerequisites
    English --- Plan
    English --- Resources
    English --- Community
    English --- Interview
    
    Chinese --- Intro
    Chinese --- Purpose
    Chinese --- TOC
    Chinese --- Prerequisites
    Chinese --- Plan
    Chinese --- Resources
    Chinese --- Community
    Chinese --- Interview
```

Sources: [README-zh-CN.md:22-53](), [README-fr-FR.md:32-62](), [README-pt-BR.md:18-42]()

## Translation Process and Acknowledgements

Each translated version includes attribution to the translator who contributed the work:

- Chinese (README-zh-CN.md): Translated by [lsvih](https://github.com/lsvih)
- French and Portuguese: No specific translator attribution found in the files

The translation process appears to be community-driven, with contributors helping to translate the content into their native languages.

Sources: [README-zh-CN.md:9]()

## Table of Languages and Features

| Language | File | Last Updated | Translator | Special Features |
|----------|------|-------------|------------|-----------------|
| English | README.md | - | Original author | Base version |
| Chinese | README-zh-CN.md | - | lsvih | Complete translation |
| French | README-fr-FR.md | - | Not specified | Complete translation |
| Portuguese | README-pt-BR.md | - | Not specified | Includes social sharing options |

Sources: [README-zh-CN.md:9](), [README-fr-FR.md:16-17](), [README-pt-BR.md:4-7]()

## Implementation Details

The multilingual system is implemented through separate markdown files rather than a dynamic language selection mechanism. This approach has several technical advantages:

1. No dependency on complex internationalization frameworks
2. Simple file-based navigation between languages
3. Easy contribution process for new translations
4. Direct file access for each language version

The repository uses GitHub's native markdown support for rendering these files, requiring no additional infrastructure for the multilingual capabilities.

Sources: [README-zh-CN.md](), [README-fr-FR.md](), [README-pt-BR.md]()

## Content Synchronization

Each translation follows the same content structure as the original English version, with sections such as introduction, table of contents, prerequisites, learning resources, and community resources. The table of contents in each language version reflects the translated section titles while maintaining the same hierarchical structure.

Chinese translation contains 54 sections in its table of contents (lines 25-53), French has 62 sections (lines 34-62), and Portuguese has 42 sections (lines 20-42), all preserving the logical organization of the original content.

Sources: [README-zh-CN.md:25-53](), [README-fr-FR.md:34-62](), [README-pt-BR.md:20-42]()

## Future Language Support

The repository's structure readily supports additional translations by following the established naming convention. To add a new language, one would create a new file named `README-{language-code}.md` and translate the content while preserving the structure.

No formal documentation on the translation contribution process was found in the provided files, suggesting that translations are handled on a case-by-case basis through pull requests.