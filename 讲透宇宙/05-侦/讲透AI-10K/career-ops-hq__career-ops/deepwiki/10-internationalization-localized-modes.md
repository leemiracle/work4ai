<!-- source: DeepWiki mcp.deepwiki.com · repo career-ops-hq/career-ops · page 10 Internationalization & Localized Modes · fetched 2026-11-19 -->

# Internationalization & Localized Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modes/ar/_shared.md](modes/ar/_shared.md)
- [modes/da/_shared.md](modes/da/_shared.md)
- [modes/de/_shared.md](modes/de/_shared.md)
- [modes/es/_shared.md](modes/es/_shared.md)
- [modes/fr/_shared.md](modes/fr/_shared.md)
- [modes/hi/_shared.md](modes/hi/_shared.md)
- [modes/id/_shared.md](modes/id/_shared.md)
- [modes/it/_shared.md](modes/it/_shared.md)
- [modes/ko/_shared.md](modes/ko/_shared.md)
- [modes/nl/_shared.md](modes/nl/_shared.md)

</details>



The `career-ops` system is designed with a global-first architecture, supporting multilingual job searches through localized prompts, evaluation frameworks, and documentation. This internationalization (i18n) effort ensures that candidates can evaluate jobs, generate CVs, and prepare for interviews in their native language or the language of the target job market.

The system supports a wide range of locales, including: `es` (Spanish), `fr` (French), `pt` (Portuguese), `de` (German), `it` (Italian), `ja` (Japanese), `zh` (Simplified Chinese), `zh-TW` (Traditional Chinese), `ar` (Arabic), `ko` (Korean), `ru` (Russian), `ua` (Ukrainian), `hi` (Hindi), `da` (Danish), `nl` (Dutch), `id` (Indonesian), and `tr` (Turkish).

## Architecture of Localization

Localization in `career-ops` is not merely about translating strings; it involves providing the AI agent with culture-specific and language-specific instructions for evaluation and application. This is achieved through the `modes/` directory, where each locale has its own subdirectory containing specialized Markdown prompts.

### The Natural Language to Code Mapping

The following diagram illustrates how user-facing localized commands and files map to the underlying system entities and file structures.

**Localization Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space (Locales)"
        L_ES["'es' (Spanish)"]
        L_JA["'ja' (Japanese)"]
        L_AR["'ar' (Arabic)"]
        L_IT["'it' (Italian)"]
        L_DE["'de' (German)"]
        L_FR["'fr' (French)"]
        L_HI["'hi' (Hindi)"]
        L_ID["'id' (Indonesian)"]
        L_KO["'ko' (Korean)"]
        L_NL["'nl' (Dutch)"]
        L_DA["'da' (Danish)"]
    end

    subgraph "Code Entity Space (modes/)"
        M_ES["modes/es/"]
        M_JA["modes/ja/"]
        M_AR["modes/ar/"]
        M_IT["modes/it/"]
        M_DE["modes/de/"]
        M_FR["modes/fr/"]
        M_HI["modes/hi/"]
        M_ID["modes/id/"]
        M_KO["modes/ko/"]
        M_NL["modes/nl/"]
        M_DA["modes/da/"]
        
        SHARED["_shared.md (Locale Rules)"]
        EVAL["oferta.md / kyujin.md / fursah.md"]
        APPLY["apply.md / oubo.md / basvuru.md"]
    end

    L_ES --> M_ES
    L_JA --> M_JA
    L_AR --> M_AR
    L_IT --> M_IT
    L_DE --> M_DE
    L_FR --> M_FR
    L_HI --> M_HI
    L_ID --> M_ID
    L_KO --> M_KO
    L_NL --> M_NL
    L_DA --> M_DA

    M_ES --> SHARED
    M_JA --> SHARED
    M_AR --> SHARED
    M_IT --> SHARED
    M_DE --> SHARED
    M_FR --> SHARED
    M_HI --> SHARED
    M_ID --> SHARED
    M_KO --> SHARED
    M_NL --> SHARED
    M_DA --> SHARED

    M_ES --> EVAL
    M_JA --> EVAL
    M_AR --> EVAL
    M_IT --> EVAL
    M_DE --> EVAL
    M_FR --> EVAL
    M_HI --> EVAL
    M_ID --> EVAL
    M_KO --> EVAL
    M_NL --> EVAL
    M_DA --> EVAL
```
**Sources:** [README.md:5-5](), [README.es.md:5-5](), [README.cn.md:5-5]()

## Locale Mode Files

Each locale subdirectory within `modes/` contains a set of files that define the AI's behavior for that specific language. The core of this is the `_shared.md` file, which acts as a language-specific "system prompt" extension, defining scoring rules and cultural nuances in the local tongue.

Key components of a locale directory include:
*   **Evaluation Modes**: Language-specific evaluation prompts (e.g., `kyujin.md` for Japanese [modes/ja/kyujin.md](), `fursah.md` for Arabic [modes/ar/fursah.md](), or `oferta.md` for Spanish/Portuguese [modes/pt/oferta.md]()).
*   **Application Modes**: Instructions for filling out forms (e.g., `oubo.md` in Japanese [modes/ja/oubo.md]() or `basvuru.md` in Turkish [modes/tr/basvuru.md]()).
*   **Pipeline Tracking**: Localized status management and instructions for `pipeline.md` [modes/ja/pipeline.md]().

For details on how these files are structured and how to contribute a new language, see [Locale Mode Files](#10.1).

**Sources:** [modes/ja/kyujin.md:1-1](), [modes/ar/fursah.md:1-1](), [modes/tr/basvuru.md:1-1](), [modes/it/_shared.md:1-220](), [modes/es/_shared.md:1-217](), [modes/de/_shared.md:1-215](), [modes/fr/_shared.md:1-219](), [modes/hi/_shared.md:1-222](), [modes/nl/_shared.md:1-223](), [modes/id/_shared.md:1-217](), [modes/ko/_shared.md:1-216](), [modes/da/_shared.md:1-215]()

## Multilingual Documentation

The project maintains high-quality translations of its primary documentation to ensure accessibility for a global community. This includes the main `README.md` and several language-specific variants like `README.es.md` [README.es.md:1-99](), `README.cn.md` [README.cn.md:1-139](), and `README.ru.md` [README.ru.md:1-90]().

### Documentation Syncing
The system uses a header-based navigation system in the README files to allow users to switch between languages easily. These files are kept in sync to ensure that features like the "Human-in-the-Loop" guarantee and the "A-H Evaluation Framework" are accurately described across all supported languages.

**Documentation Navigation Structure**
```mermaid
graph LR
    subgraph "User Entry Point"
        R_EN["README.md (English)"]
    end

    subgraph "Translated Documentation"
        R_ES["README.es.md"]
        R_CN["README.cn.md"]
        R_RU["README.ru.md"]
        R_JP["README.ja.md"]
        R_FR["README.fr.md"]
        R_DE["README.de.md"]
        R_IT["README.it.md"]
        R_HI["README.hi.md"]
        R_AR["README.ar.md"]
        R_KO["README.ko.md"]
        R_DA["README.da.md"]
        R_NL["README.nl.md"]
        R_ID["README.id.md"]
    end

    R_EN -- "Language Switcher" --> R_ES
    R_EN -- "Language Switcher" --> R_CN
    R_EN -- "Language Switcher" --> R_RU
    R_EN -- "Language Switcher" --> R_JP
    R_EN -- "Language Switcher" --> R_FR
    R_EN -- "Language Switcher" --> R_DE
    R_EN -- "Language Switcher" --> R_IT
    R_EN -- "Language Switcher" --> R_HI
    R_EN -- "Language Switcher" --> R_AR
    R_EN -- "Language Switcher" --> R_KO
    R_EN -- "Language Switcher" --> R_DA
    R_EN -- "Language Switcher" --> R_NL
    R_EN -- "Language Switcher" --> R_ID
```
**Sources:** [README.md:5-5](), [README.es.md:5-5](), [README.cn.md:5-5]()

For details on documentation maintenance and the list of available translations, see [Multilingual README & Documentation](#10.2).

**Sources:** [README.md:1-105](), [README.es.md:1-99](), [README.cn.md:1-139](), [README.ru.md:1-90]()

---

