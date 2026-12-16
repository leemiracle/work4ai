<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-course · page 3 Multilingual Content System · fetched 2026-11-19 -->

# Multilingual Content System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [locale.json](locale.json)
- [meta.json](meta.json)
- [netlify.toml](netlify.toml)
- [src/components/home.js](src/components/home.js)
- [src/components/layout.js](src/components/layout.js)
- [src/components/seo.js](src/components/seo.js)
- [src/markdown.js](src/markdown.js)
- [src/styles/choice.module.sass](src/styles/choice.module.sass)
- [src/styles/index.sass](src/styles/index.sass)
- [src/styles/layout.module.sass](src/styles/layout.module.sass)
- [src/styles/typography.module.sass](src/styles/typography.module.sass)
- [static/logos.svg](static/logos.svg)
- [static/social.jpg](static/social.jpg)
- [static/social_es.jpg](static/social_es.jpg)
- [static/social_fr.jpg](static/social_fr.jpg)
- [static/social_ja.jpg](static/social_ja.jpg)
- [static/social_pt.jpg](static/social_pt.jpg)

</details>



This document describes the multilingual content system used in the spaCy course repository. This system enables the course to be presented in multiple languages with consistent organization and navigation while maintaining language-specific content.

## Overview

The spaCy course is available in seven languages, each with translated course content, user interface elements, and where possible, language-specific code examples. The multilingual system ensures an integrated experience where users can easily switch between languages while maintaining their place in the course content.

For information about how exercises work within each language, see [Exercise System](#5).

### Supported Languages

| Language Code | Language Name | Content Source | Text Examples Language |
|---------------|---------------|----------------|------------------------|
| en | English | chapters/en, exercises/en | English |
| de | German | chapters/de, exercises/de | German |
| es | Spanish | chapters/es, exercises/es | Spanish |
| fr | French | chapters/fr, exercises/fr | French |
| ja | Japanese | chapters/ja, exercises/ja | Japanese |
| zh | Chinese | chapters/zh, exercises/zh | Chinese |
| pt | Portuguese | chapters/pt, exercises/pt | English |

Sources: [README.md:20-30]()

## Content Organization

The multilingual content is organized in a consistent directory structure that mirrors each supported language.

### Directory Structure for Multilingual Content

```mermaid
flowchart TD
    Root["Repository Root"]
    Chapters["chapters/"]
    Exercises["exercises/"]
    Locale["locale.json"]
    
    Root --> Chapters
    Root --> Exercises
    Root --> Locale
    
    Chapters --> En_ch["en/"]
    Chapters --> De_ch["de/"]
    Chapters --> Es_ch["es/"]
    Chapters --> Fr_ch["fr/"]
    Chapters --> Ja_ch["ja/"]
    Chapters --> Zh_ch["zh/"]
    Chapters --> Pt_ch["pt/"]
    
    Exercises --> En_ex["en/"]
    Exercises --> De_ex["de/"]
    Exercises --> Es_ex["es/"]
    Exercises --> Fr_ex["fr/"]
    Exercises --> Ja_ex["ja/"]
    Exercises --> Zh_ex["zh/"]
    Exercises --> Pt_ex["pt/"]
    
    En_ch --> Chapter_md["Chapter Markdown Files"]
    En_ch --> Slides_md["Slide Markdown Files"]
    
    En_ex --> Ex_py["Exercise Python Files"]
    En_ex --> Sol_py["Solution Python Files"]
    En_ex --> Test_py["Test Python Files"]
    
    Locale --> UI_Text["UI Text Translations"]
    Locale --> SiteMetadata["Site Metadata"]
```

Sources: [README.md:34-38](), [README.md:206-223]()

### Content Types by Language

Each language directory contains the following types of content:

1. **Chapter Content** (`/chapters/{lang}/`):
   - Markdown files for chapter content
   - Markdown files for slide presentations

2. **Exercise Content** (`/exercises/{lang}/`):
   - Python exercise files (e.g., `exc_01_02_01.py`)
   - Solution files (e.g., `solution_01_02_01.py`)
   - Test files (e.g., `test_01_02_01.py`)

The organization allows for consistent navigation paths across all languages while maintaining language-specific content.

Sources: [README.md:223-238]()

## Translation System

The spaCy course uses a centralized translation file (`locale.json`) for UI elements and site metadata, combined with translated Markdown and code files for course content.

### UI Translation and Metadata

The `locale.json` file contains translations for UI elements and site metadata for each supported language:

```mermaid
flowchart LR
    LocaleJSON["locale.json"]

    subgraph "English (en)"
        EN_langName["langName: 'English'"]
        EN_title["title: 'Advanced NLP with spaCy'"]
        EN_slogan["slogan: 'A free online course'"]
        EN_UIText["uiText: {...}"]
    end

    subgraph "German (de)"
        DE_langName["langName: 'Deutsch'"]
        DE_title["title: 'Modernes NLP mit spaCy'"]
        DE_slogan["slogan: 'Ein Gratis-Onlinekurs'"]
        DE_UIText["uiText: {...}"]
    end

    subgraph "Japanese (ja)"
        JA_langName["langName: '日本語'"]
        JA_title["title: 'spaCyを使った先進的な自然言語処理'"]
        JA_slogan["slogan: '無料のオンラインコース'"]
        JA_UIText["uiText: {...}"]
    end

    LocaleJSON --> EN_langName
    LocaleJSON --> DE_langName
    LocaleJSON --> JA_langName
```

Each language section in `locale.json` includes:

- `langName`: The name of the language in its native form
- `title`: Translated course title
- `slogan`: Translated slogan
- `description`: Translated course description
- `bio`: Translated author bio
- `footerLinks`: Translated footer links
- `socialImage`: Language-specific social image
- `uiText`: Translations for various UI elements (buttons, labels, messages)

Sources: [locale.json:1-319]()

### UI Element Translation Example

The following table shows an example of how UI elements are translated across languages:

| Element | English (en) | German (de) | Spanish (es) | Japanese (ja) |
|---------|--------------|-------------|--------------|---------------|
| aboutMe | "About me" | "Über mich" | "Sobre mi" | "私について" |
| markAsCompleted | "Mark as completed" | "Als gelöst markieren" | "Marcar como completado" | "完了とする" |
| submit | "Submit" | "Antworten" | "Enviar" | "提出" |
| showSolution | "Show solution" | "Lösung zeigen" | "Mostrar solución" | "解答を見る" |

Sources: [locale.json:23-48](), [locale.json:72-95](), [locale.json:110-133](), [locale.json:252-273]()

## Language Switching System

The course includes a language selector component that allows users to switch between available languages while maintaining their location in the course structure.

### Language Selection Flow

```mermaid
sequenceDiagram
    participant User
    participant LangSelect as "Language Selector"
    participant Router as "Gatsby Router"
    participant ContentLoader as "Content Loader"
    participant LocaleProvider as "Locale Context Provider"
    
    User->>LangSelect: Selects new language
    LangSelect->>Router: Navigate to new path (/{newLang}/{pageName})
    Router->>ContentLoader: Request content for new language
    ContentLoader->>ContentLoader: Filter content by selected language
    ContentLoader->>LocaleProvider: Update UI text for language
    LocaleProvider->>User: Display page in new language
```

Sources: [src/components/layout.js:14-27](), [src/components/home.js:15-18]()

### Implementation Details

The language switching functionality is implemented in the `layout.js` component:

```javascript
const langs = Object.keys(locale).map(c => ({ langCode: c, langName: locale[c].langName }))
const handleChangeLang = useCallback(
    ({ target }) => {
        const newLang = target.value
        if (newLang !== lang) {
            navigate(pageName ? `/${newLang}/${pageName}` : `/${newLang}`)
        }
    },
    [lang, pageName]
)
```

When a user selects a language, the site navigates to the corresponding path (e.g., `/es/chapter1` for Spanish), loading content from the appropriate language directories while preserving the current chapter or page.

Sources: [src/components/layout.js:14-27](), [src/components/layout.js:32-44]()

## URL Structure and Redirects

The multilingual system uses a URL structure that includes the language code as the first path segment.

### URL Pattern

```
https://course.spacy.io/{language_code}/{page_name}
```

For example:
- English Chapter 1: `/en/chapter1`
- German Chapter 2: `/de/chapter2`
- Spanish Home: `/es`

### Default Language Redirects

The site defaults to English when no language is specified. This is configured in `netlify.toml`:

```
{from = "/", to="/en", force = true }
{from = "/chapter1", to="/en/chapter1", force = true }
{from = "/chapter2", to="/en/chapter2", force = true }
{from = "/chapter3", to="/en/chapter3", force = true }
{from = "/chapter4", to="/en/chapter4", force = true }
```

Sources: [netlify.toml:3-9]()

## Content Translation and Language-Specific Examples

The course not only translates UI elements and instructions but also, where possible, provides language-specific code examples and uses language-appropriate models.

### Language-Specific spaCy Models

```mermaid
flowchart LR
    subgraph "Language Content Integration"
        Content["Course Content"]
        Models["spaCy Models"]
        Examples["Text Examples"]
    end
    
    subgraph "English Version"
        EN_Content["English Content"]
        EN_Models["en_core_web_sm/md"]
        EN_Examples["English Examples"]
    end
    
    subgraph "German Version"
        DE_Content["German Content"]
        DE_Models["de_core_news_sm"]
        DE_Examples["German Examples"]
    end
    
    subgraph "Spanish Version"
        ES_Content["Spanish Content"]
        ES_Models["es_core_news_sm/md"]
        ES_Examples["Spanish Examples"]
    end
    
    Content --> EN_Content
    Content --> DE_Content
    Content --> ES_Content
    
    Models --> EN_Models
    Models --> DE_Models
    Models --> ES_Models
    
    Examples --> EN_Examples
    Examples --> DE_Examples
    Examples --> ES_Examples
```

Each language version of the course tries to use appropriate language models and example texts when possible. However, as noted in the README:

> It's not always possible to translate all code examples, so some translations may still use and analyze English text as part of the course.

Sources: [README.md:34-38]()

## Translation Contribution Process

The project supports two methods for contributing translations:

1. **Community translation project**:
   - Fork the repository
   - Copy-paste the English version
   - Change the language code
   - Translate content
   - Invite others to contribute (optional)
   
2. **Commissioned translations**:
   - Contact Explosion AI
   - Include offer, estimated timeline, and background information

Sources: [README.md:72-97]()

## End-to-End Content Flow

This diagram illustrates how content flows through the multilingual system from repository organization to user presentation:

```mermaid
flowchart TD
    User["User"]
    URL["URL with Language Code"]
    Router["Gatsby Router"]
    LocaleProvider["Locale Context Provider"]
    ContentFilter["Content Filter by Language"]
    ChaptersDir["chapters/{lang}/"]
    ExercisesDir["exercises/{lang}/"]
    LocaleFile["locale.json"]
    
    User -->|"Visits /fr/chapter2"| URL
    URL --> Router
    Router --> LocaleProvider
    LocaleProvider -->|"Set locale to fr"| ContentFilter
    ContentFilter -->|"Load French content"| ChaptersDir
    ContentFilter -->|"Load French exercises"| ExercisesDir
    LocaleProvider -->|"Load French UI text"| LocaleFile
    ChaptersDir --> User
    ExercisesDir --> User
    LocaleFile --> User
```

Sources: [src/components/layout.js:14-98](), [src/components/seo.js:1-93](), [src/components/home.js:10-42]()

## Multi-language SEO Support

The system also provides proper SEO for each language version through the `SEO` component, which handles language-specific metadata:

```javascript
const pageTitle = title
    ? `${title} · ${localeData.title}`
    : `${localeData.title} · ${localeData.slogan}`
const pageDesc = description || localeData.description
const image = `${siteUrl}/${socialImage}`
```

This ensures that each language version has appropriate meta tags for title, description, and social sharing images.

Sources: [src/components/seo.js:10-15]()

## Conclusion

The multilingual content system in the spaCy course repository enables a seamless experience for users across seven languages. By combining a structured directory organization with a centralized translation file, the system maintains consistency while allowing for language-specific content. The architecture supports easy navigation between languages and provides a framework for expanding to additional languages in the future.

---

