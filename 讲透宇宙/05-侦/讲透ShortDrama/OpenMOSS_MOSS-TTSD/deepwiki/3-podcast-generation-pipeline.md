<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTSD · page 3 Podcast Generation Pipeline · fetched 2026-11-12 -->

# Podcast Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- legacy/v0.7/README.md
- legacy/v0.7/podcast_generate.py

</details>



## Purpose and Scope

The Podcast Generation Pipeline (`podcast_generate.py`) automates the conversion of written content into spoken podcast-style dialogue. It extracts text from diverse sources (web URLs, PDF documents, plain text files), generates natural two-speaker dialogue scripts using an LLM (Gemini 2.5 Pro), and synthesizes audio using the MOSS-TTSD system with zero-shot voice cloning.

This pipeline handles the entire workflow from content acquisition to final audio output. It serves as a specialized application layer on top of the core `generation_utils.py` logic.

**Sources:** [README.md:57-57](), [legacy/v0.7/podcast_generate.py:1-13](), [legacy/v0.7/podcast_generate.py:177-226]()

---

## System Architecture

The pipeline consists of three primary stages: **Content Extraction**, **Script Generation**, and **Audio Synthesis**. Each stage is implemented as a discrete processing step with clearly defined inputs and outputs.

### Complete Pipeline Flow

```mermaid
graph TB
    Input["Input Source<br/>URL | PDF | TXT"]
    
    subgraph "Stage 1: Content Extraction"
        ParseInput["parse_input_content()<br/>legacy/v0.7/podcast_generate.py:177"]
        CheckType{Input Type?}
        URLExtract["extract_web_content()<br/>BeautifulSoup parsing<br/>legacy/v0.7/podcast_generate.py:58"]
        PDFExtract["extract_text_from_pdf()<br/>PyPDF2.PdfReader<br/>legacy/v0.7/podcast_generate.py:38"]
        TXTExtract["extract_text_from_txt()<br/>UTF-8/GBK encoding<br/>legacy/v0.7/podcast_generate.py:153"]
        CleanedContent["Cleaned Text Content<br/>Title + Body"]
    end
    
    subgraph "Stage 2: Script Generation"
        GeminiClient["OpenAI Client<br/>OPENAI_API_KEY<br/>OPENAI_API_BASE"]
        LangSelect{Language?}
        ZHPrompt["Chinese Prompt<br/>1500+ chars<br/>legacy/v0.7/podcast_generate.py:242-278"]
        ENPrompt["English Prompt<br/>1500+ chars<br/>legacy/v0.7/podcast_generate.py:282-318"]
        GeminiAPI["Gemini 2.5 Pro API<br/>gemini-2.5-pro"]
        DialogueScript["Formatted Script<br/>[S1]...[S2]...[S1]..."]
    end
    
    subgraph "Stage 3: Voice Selection"
        LangVoice{Language?}
        ZHVoices["Chinese Voices<br/>pod_f_enhanced.wav<br/>pod_m_enhanced.wav<br/>legacy/v0.7/podcast_generate.py:28-31"]
        ENVoices["English Voices<br/>m1.wav<br/>m2.wav<br/>legacy/v0.7/podcast_generate.py:22-25"]
    end
    
    subgraph "Stage 4: Audio Synthesis"
        BuildItem["Build TTS Item<br/>text + prompt_audio_speaker1/2<br/>prompt_text_speaker1/2<br/>legacy/v0.7/podcast_generate.py:413-422"]
        ProcessBatch["process_batch()<br/>generation_utils.py"]
        SaveAudio["torchaudio.save()<br/>generated_podcast_N.wav<br/>legacy/v0.7/podcast_generate.py:448"]
    end
    
    Input --> ParseInput
    ParseInput --> CheckType
    CheckType -->|"http(s)://"| URLExtract
    CheckType -->|".pdf"| PDFExtract
    CheckType -->|".txt"| TXTExtract
    URLExtract --> CleanedContent
    PDFExtract --> CleanedContent
    TXTExtract --> CleanedContent
    
    CleanedContent --> GeminiClient
    GeminiClient --> LangSelect
    LangSelect -->|"zh"| ZHPrompt
    LangSelect -->|"en"| ENPrompt
    ZHPrompt --> GeminiAPI
    ENPrompt --> GeminiAPI
    GeminiAPI --> DialogueScript
    
    DialogueScript --> LangVoice
    LangVoice -->|"zh"| ZHVoices
    LangVoice -->|"en"| ENVoices
    
    DialogueScript --> BuildItem
    ZHVoices --> BuildItem
    ENVoices --> BuildItem
    BuildItem --> ProcessBatch
    ProcessBatch --> SaveAudio
```

**Sources:** [legacy/v0.7/podcast_generate.py:361-456](), [legacy/v0.7/podcast_generate.py:12-12]()

---

## Content Extraction

The pipeline supports three input formats through dedicated extraction functions. Each function returns plain text with minimal formatting.

### Input Format Handlers

| Input Type | Function | Library | Key Features |
|------------|----------|---------|--------------|
| Web URL | `extract_web_content()` | BeautifulSoup | Title extraction via h1/meta tags, script/style removal, text cleaning |
| PDF Document | `extract_text_from_pdf()` | PyPDF2 | Page-by-page extraction, newline preservation |
| Text File | `extract_text_from_txt()` | built-in | UTF-8 with GBK fallback, encoding detection |

### URL Content Extraction

The `extract_web_content()` function [legacy/v0.7/podcast_generate.py:58-150]() implements a robust web scraping strategy:

```mermaid
flowchart TB
    Request["HTTP GET Request<br/>User-Agent header<br/>10s timeout"]
    Parse["BeautifulSoup Parser<br/>html.parser<br/>UTF-8 encoding"]
    
    subgraph "Title Extraction Strategy"
        TryH1["Search all h1 tags"]
        TryTitle["Fallback: title tag"]
        TryMeta["Fallback: meta[property='og:title']"]
    end
    
    subgraph "Content Cleaning"
        RemoveUnwanted["Remove script, style, noscript<br/>decompose()"]
        GetText["get_text(separator='\\n', strip=True)"]
        CleanText["Remove excess whitespace<br/>Filter short lines<br/>Remove noise patterns"]
    end
    
    Request --> Parse
    Parse --> TryH1
    TryH1 -->|"if h1.text"| ExtractedTitle
    TryH1 -->|"if no h1"| TryTitle
    TryTitle -->|"if title"| ExtractedTitle
    TryTitle -->|"if no title"| TryMeta
    TryMeta --> ExtractedTitle["Extracted Title"]
    
    Parse --> RemoveUnwanted
    RemoveUnwanted --> GetText
    GetText --> CleanText
    CleanText --> CleanedContent["Cleaned Content"]
    
    ExtractedTitle --> Output["(title, content)"]
    CleanedContent --> Output
```

**Implementation details:**
- HTTP request includes a modern `User-Agent` header to avoid bot detection [legacy/v0.7/podcast_generate.py:69-74]().
- Multiple fallback strategies for title extraction including `h1`, `title` tag, and `og:title` [legacy/v0.7/podcast_generate.py:82-101]().
- Regex-based text cleaning removes lines matching `^[0-9\s\-\/\.]+$` [legacy/v0.7/podcast_generate.py:128]().
- Filters lines shorter than 3 characters and common noise patterns [legacy/v0.7/podcast_generate.py:125-130]().

### PDF and Text File Extraction

PDF extraction [legacy/v0.7/podcast_generate.py:38-55]() uses `PyPDF2.PdfReader` to iterate over all pages and extract text content.

Text file extraction [legacy/v0.7/podcast_generate.py:153-174]() attempts UTF-8 first, falling back to GBK encoding for legacy Chinese content.

**Sources:** [legacy/v0.7/podcast_generate.py:38-174](), [legacy/v0.7/podcast_generate.py:177-226]()

---

## Script Generation with LLM

The `generate_podcast_script()` function [legacy/v0.7/podcast_generate.py:231-356]() uses Gemini 2.5 Pro to convert extracted content into natural two-speaker dialogue.

### Gemini API Configuration

The system uses an OpenAI-compatible API with a Gemini-specific endpoint. The client initialization [legacy/v0.7/podcast_generate.py:235-238]() retrieves configuration from environment variables.

| Environment Variable | Purpose |
|---------------------|---------|
| `OPENAI_API_KEY` | Gemini API authentication key |
| `OPENAI_API_BASE` | `https://generativelanguage.googleapis.com/v1beta/openai/` |

### Prompt Structure

The prompts are extensive (1500+ characters) and provide detailed instructions for natural conversation.

```mermaid
graph TB
    subgraph "Prompt Components"
        RolePlay["Role Definition<br/>两位中文播客主持人 / two English podcast hosts"]
        
        LanguageStyle["Language Style<br/>- Natural, casual expressions<br/>- Simple vocabulary<br/>- Colloquialisms allowed"]
        
        SentenceStructure["Sentence Structure<br/>- Filler words: 这个, 其实, like, actually<br/>- Allow pauses and repetition"]
        
        DialogueStructure["Dialogue Structure<br/>- [S1]/[S2] speaker tags<br/>- Active listener feedback: 嗯, 对, Yeah, Right"]
        
        Formatting["Punctuation & Formatting<br/>- Strict punctuation limits<br/>- Numbers spelled out contextually"]
        
        ContentReqs["Content Requirements<br/>- Rewrite source material completely<br/>- Add analogies for complex concepts"]
    end
    
    RolePlay --> LanguageStyle
    LanguageStyle --> SentenceStructure
    SentenceStructure --> DialogueStructure
    DialogueStructure --> Formatting
    Formatting --> ContentReqs
```

**Key prompt engineering features:**

1. **Active Listener Feedback**: The prompts explicitly request frequent interjections like "嗯。" or "Right." to simulate natural listening behavior [legacy/v0.7/podcast_generate.py:259](), [legacy/v0.7/podcast_generate.py:296]().
2. **Number Pronunciation**: Contextual conversion rules for years and abbreviations are included to ensure correct TTS readout [legacy/v0.7/podcast_generate.py:265]().
3. **Strict Formatting**: To prevent TTS synthesis artifacts, prompts limit punctuation to commas, periods, and question marks [legacy/v0.7/podcast_generate.py:262](), [legacy/v0.7/podcast_generate.py:302]().

### API Call and Post-Processing

The function calls the Gemini API [legacy/v0.7/podcast_generate.py:325-329]() with model `gemini-2.5-pro`. Post-processing removes all newlines from the generated script [legacy/v0.7/podcast_generate.py:334]() to ensure continuous dialogue flow.

**Sources:** [legacy/v0.7/podcast_generate.py:231-356]()

---

## Voice Selection and Configuration

Voice references are language-specific and configured as module-level constants.

### Voice Configuration Table

| Language | Speaker | Audio File | Text Sample |
|----------|---------|------------|-------------|
| Chinese | Speaker 1 | `examples/pod_f_enhanced.wav` | Finance professional text [legacy/v0.7/podcast_generate.py:28-29]() |
| Chinese | Speaker 2 | `examples/pod_m_enhanced.wav` | Actuarial academy text [legacy/v0.7/podcast_generate.py:30-31]() |
| English | Speaker 1 | `examples/m1.wav` | Short query [legacy/v0.7/podcast_generate.py:22-23]() |
| English | Speaker 2 | `examples/m2.wav` | Conversational response [legacy/v0.7/podcast_generate.py:24-25]() |

The `process_input_to_audio()` function [legacy/v0.7/podcast_generate.py:372-382]() selects voice references based on the `language` parameter provided by the user.

**Sources:** [legacy/v0.7/podcast_generate.py:14-32](), [legacy/v0.7/podcast_generate.py:361-386]()

---

## Audio Synthesis Integration

The pipeline integrates with the MOSS-TTSD generation utilities through the `process_batch()` function.

### TTS Item Construction

The pipeline constructs a batch item [legacy/v0.7/podcast_generate.py:413-422]() using the following structure:

```python
{
    "text": script,                              # [S1]...[S2]... dialogue
    "base_path": "",                             # Empty for absolute paths
    "prompt_audio_speaker1": prompt_audio_speaker1,  # Voice reference 1
    "prompt_text_speaker1": prompt_text_speaker1,    # Text for voice 1
    "prompt_audio_speaker2": prompt_audio_speaker2,  # Voice reference 2
    "prompt_text_speaker2": prompt_text_speaker2     # Text for voice 2
}
```

### Model Loading and Processing

The `load_model()` function [legacy/v0.7/podcast_generate.py:406]() initializes the tokenizer, model, and codec. The `process_batch()` call [legacy/v0.7/podcast_generate.py:430-439]() then performs the inference.

**Model configuration constants:**
- `SYSTEM_PROMPT`: Standard instruction for the synthesizer [legacy/v0.7/podcast_generate.py:15]().
- `MODEL_PATH`: `"fnlp/MOSS-TTSD-v0.5"` (default for this pipeline version) [legacy/v0.7/podcast_generate.py:16]().
- `SPT_CONFIG_PATH` & `SPT_CHECKPOINT_PATH`: Paths for the XY-Tokenizer [legacy/v0.7/podcast_generate.py:17-18]().

### Output Saving

Generated audio is saved using `torchaudio.save()` [legacy/v0.7/podcast_generate.py:448-450](). The output filename format is `generated_podcast_{idx}.wav`.

**Sources:** [legacy/v0.7/podcast_generate.py:404-456](), [legacy/v0.7/podcast_generate.py:12-12]()

---

## Command-Line Interface

The pipeline is invoked via a CLI with support for URLs, PDFs, and text files.

### Arguments Table

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `input_path` | Positional | N/A | URL or file path [legacy/v0.7/podcast_generate.py:477]() |
| `-o`, `--output` | Optional | `"outputs"` | Output directory [legacy/v0.7/podcast_generate.py:478]() |
| `-l`, `--language` | Optional | `"zh"` | Script language (`"en"` or `"zh"`) [legacy/v0.7/podcast_generate.py:479]() |

### Usage Example

```bash
python podcast_generate.py "https://www.open-moss.com/cn/moss-ttsd/" -l zh
```

The argument parsing is implemented using `argparse.ArgumentParser` [legacy/v0.7/podcast_generate.py:461-479]().

**Sources:** [legacy/v0.7/podcast_generate.py:460-487]()

---

## Error Handling and Fallbacks

The pipeline implements defensive programming at each stage.

### Content Extraction Errors

- `extract_web_content()` includes `requests` exception handling and a 10s timeout [legacy/v0.7/podcast_generate.py:72](), [legacy/v0.7/podcast_generate.py:142-144]().
- `extract_text_from_txt()` handles `UnicodeDecodeError` by switching between UTF-8 and GBK [legacy/v0.7/podcast_generate.py:165-171]().

### Script Generation Fallback

If the LLM API call fails, the `generate_podcast_script()` function prints the error and returns a predefined sample script to allow for testing the downstream synthesis [legacy/v0.7/podcast_generate.py:350-355]().

**Sources:** [legacy/v0.7/podcast_generate.py:38-226](), [legacy/v0.7/podcast_generate.py:350-456]()

---

