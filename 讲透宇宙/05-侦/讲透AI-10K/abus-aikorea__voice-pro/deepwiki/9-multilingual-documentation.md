<!-- source: DeepWiki mcp.deepwiki.com · repo abus-aikorea/voice-pro · page 9 Multilingual Documentation · fetched 2026-11-19 -->

# Multilingual Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.deu.md](docs/README.deu.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.jpn.md](docs/README.jpn.md)
- [docs/README.kor.md](docs/README.kor.md)
- [docs/README.por.md](docs/README.por.md)
- [docs/README.spa.md](docs/README.spa.md)
- [docs/README.tw.md](docs/README.tw.md)
- [docs/README.zh.md](docs/README.zh.md)

</details>



This document describes the multilingual documentation system in Voice-Pro. It covers the supported languages, file organization, navigation mechanisms, and localized assets that enable users worldwide to access documentation in their native language.

For information about the Web UI language settings and runtime translation features, see the Translation Tab documentation [4.3](#4.3).

---

## Overview

Voice-Pro provides comprehensive documentation in eight languages to support its global user base. All documentation files maintain identical structure and content, differing only in language, enabling users to access installation guides, feature descriptions, and troubleshooting information in their preferred language.

The multilingual documentation system consists of parallel README files in the `docs/` directory, each containing a complete translation of the project documentation along with localized screenshots and navigation elements.

Sources: [README.md:58-82](), [docs/README.eng.md:55-83](), [docs/README.kor.md:55-80]()

---

## Supported Languages

Voice-Pro documentation is available in the following languages:

| Language | Code | File Name | Flag Source |
|----------|------|-----------|-------------|
| English | eng | README.eng.md | 🇺🇸 US flag |
| Korean | kor | README.kor.md | 🇰🇷 KR flag |
| Japanese | jpn | README.jpn.md | 🇯🇵 JP flag |
| Chinese (Simplified) | zh | README.zh.md | 🇨🇳 CN flag |
| Chinese (Traditional) | tw | README.tw.md | 🇹🇼 TW flag |
| Spanish | spa | README.spa.md | 🇪🇸 ES flag |
| German | deu | README.deu.md | 🇩🇪 DE flag |
| Portuguese | por | README.por.md | 🇵🇹 PT flag |

The primary English documentation is also maintained in the root directory as `README.md`, which mirrors the content in `docs/README.eng.md`.

Sources: [README.md:58-82](), [docs/README.eng.md:1-12](), [docs/README.kor.md:1-12]()

---

## Documentation File Structure

```mermaid
graph TB
    Root["Repository Root"]
    Docs["docs/"]
    Images["docs/images/"]
    Celeb["docs/celebrities30s/"]
    
    Root --> MainReadme["README.md<br/>(Primary English)"]
    Root --> Docs
    
    Docs --> EngReadme["README.eng.md"]
    Docs --> KorReadme["README.kor.md"]
    Docs --> JpnReadme["README.jpn.md"]
    Docs --> ZhReadme["README.zh.md"]
    Docs --> TwReadme["README.tw.md"]
    Docs --> SpaReadme["README.spa.md"]
    Docs --> DeuReadme["README.deu.md"]
    Docs --> PorReadme["README.por.md"]
    
    Docs --> Images
    Docs --> Celeb
    
    Images --> MainPageEng["main_page.eng.jpg"]
    Images --> MainPageKor["main_page.kor.jpg"]
    Images --> MainPageJpn["main_page.jpn.jpg"]
    Images --> MainPageZh["main_page.zh.jpg"]
    Images --> MainPageTw["main_page.tw.jpg"]
    Images --> MainPageSpa["main_page.spa.jpg"]
    Images --> MainPageDeu["main_page.deu.jpg"]
    
    Images --> CropEng["main_page_crop.eng.jpg"]
    Images --> CropKor["main_page_crop.kor.jpg"]
    
    Celeb --> English["English/"]
    Celeb --> Chinese["Chinese/"]
    Celeb --> Korean["Korean/"]
    Celeb --> Japanese["Japanese/"]
```

**Documentation File Structure**

The documentation follows a hierarchical organization where all translated README files reside in the `docs/` directory, while the main English version is duplicated at the repository root for GitHub default display.

Sources: [README.md:1-590](), [docs/README.eng.md:48-50](), [docs/README.kor.md:48-50]()

---

## Language Selection Navigation

Each documentation file includes an identical language selector navigation component that allows users to switch between languages:

```mermaid
graph LR
    LangNav["Language Navigation Bar"]
    
    LangNav --> KorLink["Korean Link<br/>README.kor.md"]
    LangNav --> EngLink["English Link<br/>README.eng.md"]
    LangNav --> ZhLink["Chinese Simplified<br/>README.zh.md"]
    LangNav --> TwLink["Chinese Traditional<br/>README.tw.md"]
    LangNav --> JpnLink["Japanese<br/>README.jpn.md"]
    LangNav --> DeuLink["German<br/>README.deu.md"]
    LangNav --> SpaLink["Spanish<br/>README.spa.md"]
    LangNav --> PorLink["Portuguese<br/>README.por.md"]
    
    KorLink --> KorFlag["🇰🇷 flagcdn.com/16x12/kr.png"]
    EngLink --> EngFlag["🇺🇸 flagcdn.com/16x12/us.png"]
    ZhLink --> ZhFlag["🇨🇳 flagcdn.com/16x12/cn.png"]
    TwLink --> TwFlag["🇹🇼 flagcdn.com/16x12/tw.png"]
    JpnLink --> JpnFlag["🇯🇵 flagcdn.com/16x12/jp.png"]
    DeuLink --> DeuFlag["🇩🇪 flagcdn.com/16x12/de.png"]
    SpaLink --> SpaFlag["🇪🇸 flagcdn.com/16x12/es.png"]
    PorLink --> PorFlag["🇵🇹 flagcdn.com/16x12/pt.png"]
```

**Language Navigation Component**

The navigation bar is implemented using HTML anchor tags with flag images from `flagcdn.com`. Each link points to the corresponding README file in the `docs/` directory.

Implementation example from English README:

```markdown
<p>  
  <a href="README.kor.md">
    <img src="https://flagcdn.com/16x12/kr.png" alt="South Korea Flag" style="vertical-align: middle;"> 한국어
  </a> ∙ 
  <a href="README.eng.md">
    <img src="https://flagcdn.com/16x12/us.png" alt="United Kingdom Flag" style="vertical-align: middle;"> English
  </a> ∙ 
  ...
</p>
```

Sources: [README.md:58-82](), [docs/README.eng.md:58-83](), [docs/README.kor.md:55-80]()

---

## Content Organization

All language versions maintain identical structural organization with the following major sections:

### Section Structure

| Section | English Title | Purpose |
|---------|---------------|---------|
| Header | Voice-Pro | Project title and tagline |
| Notice | Please Note | Version compatibility and upgrade notes |
| News | News & History | Version changelog and feature additions |
| Showcase | YouTube Showcase | Demo video gallery |
| Features | Key Features | Core capabilities overview |
| WebUI | WebUI | Tab descriptions (Dubbing Studio, Whisper Caption, Translate, Speech Generation) |
| Reference | Reference Voice | Celebrity voice samples by language |
| Requirements | System Requirements | Hardware/software prerequisites |
| Installation | Installation | Setup instructions with batch scripts |
| Tips | Tips & Tricks | Troubleshooting and optimization |
| Notice | Notice | Version tier comparison (Trial/Contributor/Subscription) |
| SaaS | SaaS Platforms | Competitor comparison table |
| Contributions | Contributions | Support information |
| Contact | Contact | Email and purchasing links |
| Credits | Credits | Third-party library acknowledgments |
| Copyright | Copyright | ABUS branding |

Sources: [README.md:54-590](), [docs/README.eng.md:55-580](), [docs/README.kor.md:53-656]()

---

## Localized Screenshot Assets

```mermaid
graph TB
    subgraph "Screenshot Asset Organization"
        Images["docs/images/"]
        
        Images --> FullScreen["Full Screenshots<br/>(main_page.*.jpg)"]
        Images --> CroppedScreen["Cropped Screenshots<br/>(main_page_crop.*.jpg)"]
        Images --> SharedAssets["Shared Screenshots"]
        
        FullScreen --> FullEng["main_page.eng.jpg"]
        FullScreen --> FullKor["main_page.kor.jpg"]
        FullScreen --> FullJpn["main_page.jpn.jpg"]
        FullScreen --> FullZh["main_page.zh.jpg"]
        FullScreen --> FullTw["main_page.tw.jpg"]
        FullScreen --> FullSpa["main_page.spa.jpg"]
        FullScreen --> FullDeu["main_page.deu.jpg"]
        
        CroppedScreen --> CropEng["main_page_crop.eng.jpg"]
        CroppedScreen --> CropKor["main_page_crop.kor.jpg"]
        CroppedScreen --> CropJpn["main_page_crop.jpn.jpg"]
        CroppedScreen --> CropZh["main_page_crop.zh.jpg"]
        CroppedScreen --> CropTw["main_page_crop.tw.jpg"]
        CroppedScreen --> CropSpa["main_page_crop.spa.jpg"]
        CroppedScreen --> CropDeu["main_page_crop.deu.jpg"]
        
        SharedAssets --> LiveTransBBC["live_translation_bbc.jpg"]
        SharedAssets --> TTSF5["tts_f5_multi.jpg"]
        SharedAssets --> Logo["ABUS-logo.jpg"]
    end
```

**Localized Screenshot Asset Structure**

Screenshots showing the Voice-Pro interface are localized for each language to display UI elements in the target language. The naming convention uses language codes as suffixes: `main_page.{lang}.jpg` for full screenshots and `main_page_crop.{lang}.jpg` for cropped header images.

### Screenshot Usage Patterns

- **Header images** (cropped): Used at the top of each README to show branded interface
- **Full interface screenshots**: Embedded in WebUI section to demonstrate tabs
- **Shared screenshots**: Language-agnostic images like BBC live translation demo

Example references:
- English: `<img src="images/main_page_crop.eng.jpg?raw=true" alt="Dubbing Studio"/>`
- Korean: `<img src="images/main_page_crop.kor.jpg?raw=true" alt="Dubbing Studio"/>`
- Japanese: `<img src="images/main_page_crop.jpn.jpg?raw=true" alt="Dubbing Studio"/>`

Sources: [README.md:48](), [docs/README.eng.md:49](), [docs/README.kor.md:48](), [docs/README.jpn.md:47]()

---

## Celebrity Voice Reference Organization

The celebrity voice reference section is organized by language, with each language having its own subdirectory containing voice sample images:

```mermaid
graph TB
    Celeb["docs/celebrities30s/"]
    
    Celeb --> English["English/"]
    Celeb --> Chinese["Chinese/"]
    Celeb --> Korean["Korean/"]
    Celeb --> Japanese["Japanese/"]
    
    English --> EngVoices["39 English Celebrity Voices<br/>Andrew Bustamante.jpg<br/>Elon Musk.jpg<br/>Joe Rogan.jpg<br/>..."]
    
    Chinese --> ChnVoices["6 Chinese Celebrity Voices<br/>Dilraba Dilmurat.jpg<br/>Jolin Tsai.jpg<br/>..."]
    
    Korean --> KorVoices["6 Korean Celebrity Voices<br/>BTS Jin.jpg<br/>IU.jpg<br/>..."]
    
    Japanese --> JpnVoices["1 Japanese Celebrity Voice<br/>Ayase Haruka.jpg"]
```

**Celebrity Voice Sample Organization**

Voice samples are organized by language directory and referenced in the corresponding section of each README. Each celebrity voice is represented by a JPEG image file with the celebrity's name.

Example from English README:
```markdown
<details>
<summary>English</summary>

<table>
  <tr>
    <td align="center"><img src="celebrities30s/English/Andrew Bustamante.jpg" width="150"><br>Andrew Bustamante</td>
    <td align="center"><img src="celebrities30s/English/Joe Rogan.jpg" width="150"><br>Joe Rogan</td>
    ...
  </tr>
</table>
</details>
```

Sources: [README.md:288-406](), [docs/README.eng.md:281-399](), [docs/README.kor.md:270-392]()

---

## Metadata and SEO

Each language-specific README file includes HTML comment metadata at the beginning for SEO and documentation purposes:

```markdown
<!--
    title: Voice-Pro: Ultimate AI Voice Conversion and Multilingual Translation Tool
    description: Powerful AI-powered web application for YouTube video processing...
    keywords: AI voice conversion, YouTube translation, subtitle generation...
    author: ABUS
    version: 2.0.0
    last-updated: 2025-02-23
    product-type: AI Multimedia Processing Software
    platforms: Windows
    technology-stack: Whisper, Edge-TTS, Gradio, CUDA...
    license: LGPL
-->
```

This metadata structure is consistent across all language versions with translated titles, descriptions, and keywords appropriate to each language.

Sources: [README.md:1-12](), [docs/README.eng.md:1-12](), [docs/README.kor.md:1-12](), [docs/README.jpn.md:1-12]()

---

## Translation Consistency

### Consistent Structural Elements

All language versions maintain identical structural components:

1. **Badge bar**: GitHub stats, YouTube, Amazon, Shopify, Buy Me a Coffee, Release version, Star count
2. **Version tiers table**: Comparing Trial, Contributor, and Subscription versions
3. **YouTube showcase**: Video embedding grid with identical video IDs
4. **External links**: Uniform URLs to stores, documentation, and social media

### Language-Specific Adaptations

While structure remains consistent, certain elements are adapted per language:

- **Product descriptions**: Translated taglines and feature descriptions
- **UI element names**: Tab names and button labels translated
- **Celebrity names**: Some maintain original names, others include local transliteration
- **Example paths**: Showing localized filenames (e.g., `main_page.kor.jpg` vs `main_page.eng.jpg`)

Sources: [README.md:14-46](), [docs/README.eng.md:16-46](), [docs/README.kor.md:15-45]()

---

## Maintenance Guidelines

### Adding a New Language

To add documentation for a new language:

1. Create `docs/README.{lang-code}.md` using three-letter language code
2. Translate all content sections maintaining identical structure
3. Create localized screenshots: `images/main_page.{lang-code}.jpg` and `images/main_page_crop.{lang-code}.jpg`
4. Update language navigation bar in all existing README files to include the new language
5. Add metadata comment block with translated title/description/keywords
6. Add flag image reference from `flagcdn.com/16x12/{country-code}.png`

### Version Update Process

When updating documentation across all languages:

1. Update main `README.md` with new content
2. Apply identical structural changes to all language-specific READMEs
3. Translate new text content for each language version
4. Update version numbers in metadata comments
5. Regenerate localized screenshots if UI changes affect them
6. Test all navigation links between language versions

### Content Synchronization

The following sections require special attention during updates:

- **Version History** (News & History section): Add new version entries consistently
- **System Requirements**: Update hardware/software specifications uniformly
- **Installation Instructions**: Keep batch file references synchronized
- **Version Tier Table**: Ensure pricing and feature lists match across languages
- **External Links**: Verify all URLs work correctly for all regions

Sources: [README.md:104-143](), [docs/README.eng.md:103-142](), [docs/README.kor.md:104-143]()

---

## Documentation Access Points

Users can access multilingual documentation through multiple entry points:

1. **GitHub Repository**: README.md (English) displayed by default
2. **Language Navigation Bar**: Present at top of every README file
3. **Direct URL Access**: Linking to `docs/README.{lang}.md` files
4. **README Links**: Each file cross-references other language versions

The navigation bar appears prominently below the project description in every language version, ensuring users can switch languages at any point while reading documentation.

Sources: [README.md:57-83](), [docs/README.eng.md:58-83](), [docs/README.kor.md:55-80]()