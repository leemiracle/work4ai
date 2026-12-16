<!-- source: DeepWiki mcp.deepwiki.com · repo PDFMathTranslate/PDFMathTranslate · page 9 Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README_ja-JP.md](docs/README_ja-JP.md)
- [docs/README_ko-KR.md](docs/README_ko-KR.md)
- [docs/README_zh-CN.md](docs/README_zh-CN.md)
- [docs/README_zh-TW.md](docs/README_zh-TW.md)

</details>



This document describes the internationalization (i18n) capabilities of PDFMathTranslate, including localized documentation, multi-language translation support, and font infrastructure for rendering multilingual PDF content. For information about translation services and their configuration, see [Translation Services](#4). For font management details, see [Font Management](#6.2).

## Documentation Localization

PDFMathTranslate maintains fully localized documentation to support users worldwide. The project provides README files in five languages, accessible through language switchers at the top of each documentation page.

### Available Documentation Languages

The documentation structure follows a consistent pattern with a main English README and localized versions in a dedicated documentation directory:

```mermaid
graph TB
    [MainREADME] --> [DocsDir]
    [DocsDir] --> [ZhCN]
    [DocsDir] --> [ZhTW]
    [DocsDir] --> [JaJP]
    [DocsDir] --> [KoKR]
    
    [MainREADME] -.->|"Language Links"| [ZhCN]
    [MainREADME] -.->|"Language Links"| [ZhTW]
    [MainREADME] -.->|"Language Links"| [JaJP]
    [MainREADME] -.->|"Language Links"| [KoKR]

    subgraph "Filesystem"
    [MainREADME]["README.md<br/>(English)"]
    [DocsDir]["docs/ directory"]
    [ZhCN]["README_zh-CN.md<br/>(Simplified Chinese)"]
    [ZhTW]["README_zh-TW.md<br/>(Traditional Chinese)"]
    [JaJP]["README_ja-JP.md<br/>(Japanese)"]
    [KoKR]["README_ko-KR.md<br/>(Korean)"]
    end
```

| Language | File Location | Language Code |
|----------|--------------|---------------|
| English (Default) | `README.md` | en |
| Simplified Chinese | `docs/README_zh-CN.md` | zh-CN |
| Traditional Chinese | `docs/README_zh-TW.md` | zh-TW |
| Japanese | `docs/README_ja-JP.md` | ja-JP |
| Korean | `docs/README_ko-KR.md` | ko-KR |

Each localized README includes bidirectional navigation links at the top of the document, implemented as a language switcher bar.

**Sources:** [docs/README_zh-CN.md:3](), [docs/README_ja-JP.md:3](), [docs/README_zh-TW.md:3](), [docs/README_ko-KR.md:5]()

### Documentation Maintenance Structure

All localized documentation files maintain structural parity with the main English README, including:

- Feature descriptions and capabilities [docs/README_zh-CN.md:38-40]()
- Installation instructions for all platforms [docs/README_ja-JP.md:73-160]()
- Usage examples and CLI reference [docs/README_ko-KR.md:166-200]()
- Recent updates and contributor credits [docs/README_zh-TW.md:46-57]()

The localized versions translate interface text, examples, and explanations while preserving technical constants like environment variables (e.g., `HF_ENDPOINT`) and command-line flags.

**Sources:** [docs/README_zh-CN.md:1-209](), [docs/README_ja-JP.md:1-200](), [docs/README_ko-KR.md:1-200]()

## Translation Language Support

PDFMathTranslate supports a wide range of source and target languages. The system uses standardized language codes to identify languages across different translation backends.

### Language Code Mapping

The system handles language codes based on the selected service requirements. For instance, CLI options `-li` (lang-in) and `-lo` (lang-out) map to the respective service's API parameters.

```mermaid
graph LR
    [UserCLI] -- "-li / -lo" --> [KernelRegistry]
    [KernelRegistry] -- "params" --> [BaseTranslator]
    
    subgraph "Code Entity Space"
    [UserCLI]["CLI ArgumentParser"]
    [KernelRegistry]["KernelRegistry"]
    [BaseTranslator]["BaseTranslator Subclasses"]
    end

    subgraph "Language Logic"
    [GoogleCodes]["ISO 639-1<br/>(en, zh, ja)"]
    [DeepLCodes]["Service-Specific<br/>(EN, ZH, JA)"]
    end

    [BaseTranslator] --> [GoogleCodes]
    [BaseTranslator] --> [DeepLCodes]
```

**Sources:** [docs/README_zh-CN.md:231-232](), [docs/README_ja-JP.md:177-178]()

### Common Language Pairs

The most commonly used language pairs for scientific document translation:

| Language | CLI Code | Use Case |
|----------|-------------|----------|
| English | `en` | Source language for most scientific papers |
| Simplified Chinese | `zh` | Target language for Chinese users |
| Japanese | `ja` | Target language for Japanese users |
| Korean | `ko` | Target language for Korean users |
| Italian | `it` | Recently added GUI support [docs/README_ja-JP.md:50]() |

**Sources:** [docs/README_zh-CN.md:226](), [docs/README_ja-JP.md:50]()

## Font Infrastructure for Multilingual Output

PDFMathTranslate employs a font management system to render translated text correctly across diverse writing systems.

### Font Selection Strategy

1.  **Go Noto Universal**: Used for Latin, Cyrillic, Greek, and many other scripts to ensure broad compatibility.
2.  **Source Han Serif (Noto Serif CJK)**: Automatically utilized for Chinese, Japanese, and Korean (CJK) languages to ensure high-quality typographic rendering of ideographic characters.

### Font Injection Process

```mermaid
graph TB
    [PDFPageInterpreterEx] -- "Extract Text" --> [TranslateConverter]
    [TranslateConverter] -- "Translate" --> [BaseTranslator]
    [BaseTranslator] -- "Result" --> [DocumentReconstruction]
    [DocumentReconstruction] -- "Inject Fonts" --> [OutputPDF]

    subgraph "Font Logic"
    [NotoFonts]["Noto Fonts (Universal)"]
    [SourceHan]["Source Han Serif (CJK)"]
    end

    [NotoFonts] --> [DocumentReconstruction]
    [SourceHan] --> [DocumentReconstruction]
```

**Sources:** [docs/README_zh-CN.md:38](), [docs/README_ja-JP.md:38]()

## Language Configuration

Users configure source and target languages through command-line parameters, Python API arguments, or GUI selections.

### CLI Language Parameters

- **Source Language (`-li`)**: Specifies the original document language.
- **Target Language (`-lo`)**: Specifies the output language. Defaults to `zh`.

Example:
```bash
pdf2zh example.pdf -li en -lo ja
```

**Sources:** [docs/README_zh-CN.md:231-232](), [docs/README_ja-JP.md:177-178]()

### GUI Language Selection

The Gradio-based web interface (`pdf2zh -i`) provides interactive dropdowns for selecting source and target languages. The interface has been updated to support multiple UI languages, including Italian.

**Sources:** [docs/README_ja-JP.md:50](), [docs/README_zh-TW.md:53]()

## Language Detection and Fallback

When the source language (`-li`) is not specified, the system relies on the underlying translation service's ability to auto-detect the language from the extracted text stream.

- **Google/Bing**: Robust auto-detection capabilities.
- **LLM Services**: Detection depends on the prompt context and model capability.
- **Default Target**: If `-lo` is not provided, the system defaults to `zh` (Simplified Chinese).

**Sources:** [docs/README_zh-CN.md:226](), [docs/README_ko-KR.md:168]()

---

