<!-- source: DeepWiki mcp.deepwiki.com · repo binary-husky/gpt_academic · page 10 Multi-language Support · fetched 2026-11-19 -->

# Multi-language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/self_analysis.md](docs/self_analysis.md)
- [docs/translate_english.json](docs/translate_english.json)
- [docs/translate_japanese.json](docs/translate_japanese.json)
- [docs/translate_std.json](docs/translate_std.json)
- [docs/translate_traditionalchinese.json](docs/translate_traditionalchinese.json)
- [multi_language.py](multi_language.py)
- [tests/test_plugins.py](tests/test_plugins.py)
- [themes/gui_advanced_plugin_class.py](themes/gui_advanced_plugin_class.py)

</details>



## Purpose and Scope

The multi-language support system in GPT Academic enables automatic translation of the entire codebase from Chinese to other languages, including English, Japanese, Traditional Chinese, and others. This system extracts Chinese text from source code (function names, comments, string literals) and uses Large Language Models to generate translated versions of the complete project.

For information about the UI theming system, see [UI and Theming System](#2.3). For details about LLM integration used by the translation system, see [LLM Integration](#3).

## Translation System Architecture

The translation system operates through a two-step process that first translates core identifiers (function names, class names) and then handles string literals and comments.

```mermaid
graph TB
    subgraph "Translation Input"
        A["Source Code Files"] --> B["extract_chinese_characters()"]
        B --> C["Chinese Function Names"]
        B --> D["Chinese String Literals"]
        B --> E["Chinese Comments"]
    end
    
    subgraph "Translation Processing"
        C --> F["step_1_core_key_translate()"]
        D --> G["step_2_core_key_translate()"]
        E --> G
        F --> H["trans() with CamelCase"]
        G --> I["trans_json() with prompts"]
    end
    
    subgraph "LLM Integration"
        H --> J["request_gpt_model_multi_threads_with_very_awesome_ui_and_high_efficiency()"]
        I --> J
        J --> K["Multiple LLM Providers"]
    end
    
    subgraph "Translation Output"
        K --> L["Translation Mappings"]
        L --> M["docs/translate_{language}.json"]
        L --> N["multi-language/{LANG}/"]
        N --> O["Translated Project Files"]
    end
```

Sources: [multi_language.py:1-527](), [multi_language.py:295-388](), [multi_language.py:390-527]()

## Core Translation Components

### Translation Functions

The system provides several key translation functions that handle different aspects of the translation process:

| Function | Purpose | Input Type |
|----------|---------|------------|
| `trans()` | Translates lists of strings using LLM | List of Chinese strings |
| `trans_json()` | Translates using JSON format with prompts | List of Chinese strings |
| `contains_chinese()` | Detects Chinese characters in text | String |
| `split_list()` | Splits lists for batch processing | List and batch size |

```mermaid
graph LR
    subgraph "Translation Configuration"
        A["LANG"] --> B["Target Language"]
        C["TransPrompt"] --> D["Translation Instructions"]
        E["CACHE_ONLY"] --> F["Use Cached Translations"]
    end
    
    subgraph "Translation Execution"
        B --> G["step_1_core_key_translate()"]
        D --> H["trans_json()"]
        F --> I["read_map_from_json()"]
        G --> J["Function Name Translation"]
        H --> K["String Literal Translation"]
        I --> L["Cached Translation Lookup"]
    end
    
    subgraph "Output Generation"
        J --> M["map_to_json()"]
        K --> M
        L --> M
        M --> N["Translation JSON Files"]
        N --> O["Project File Replacement"]
    end
```

Sources: [multi_language.py:182-242](), [multi_language.py:245-292](), [multi_language.py:146-158]()

## Translation Process Workflow

### Step 1: Core Key Translation

The first step focuses on translating core programming identifiers such as function names, class names, and module imports.

```mermaid
graph TD
    subgraph "AST Analysis"
        A["Python Source Files"] --> B["ast.parse()"]
        B --> C["ast.walk()"]
        C --> D["Extract ast.Name nodes"]
        C --> E["Extract ast.Import nodes"]
        C --> F["Extract ast.ImportFrom nodes"]
    end
    
    subgraph "Identifier Processing"
        D --> G["contains_chinese() filter"]
        E --> G
        F --> G
        G --> H["Unique Chinese Identifiers"]
        H --> I["Check cached_translation"]
    end
    
    subgraph "Translation Execution"
        I --> J["trans() with special=True"]
        J --> K["CamelCase Translation"]
        K --> L["map_to_json() to std.json"]
    end
    
    subgraph "Code Replacement"
        L --> M["Read Project Files"]
        M --> N["Replace Chinese Identifiers"]
        N --> O["Write to multi-language/{LANG}/"]
    end
```

Sources: [multi_language.py:295-388](), [multi_language.py:317-327](), [multi_language.py:373-387]()

### Step 2: String Literal Translation

The second step handles string literals, comments, and other textual content within the code.

```mermaid
graph TD
    subgraph "Text Extraction"
        A["Translated Project Files"] --> B["ast.parse() for strings"]
        A --> C["re.findall() for comments"] 
        B --> D["ast.Str nodes"]
        C --> E["Comment Text"]
    end
    
    subgraph "Text Processing"
        D --> F["load_string() processing"]
        E --> F
        F --> G["advanced_split() by delimiters"]
        G --> H["Chinese Text Segments"]
    end
    
    subgraph "Batch Translation"
        H --> I["split_list() into batches"]
        I --> J["trans_json() with TransPrompt"]
        J --> K["JSON Format Translation"]
    end
    
    subgraph "Final Replacement"
        K --> L["Update cached_translation"]
        L --> M["File Content Replacement"]
        M --> N["Final Translated Files"]
    end
```

Sources: [multi_language.py:390-527](), [multi_language.py:435-468](), [multi_language.py:498-524]()

## Configuration and Usage

### Language Configuration

The translation system is configured through several key variables in `multi_language.py`:

```python
LANG = "English"  # Target language
TransPrompt = "Replace each json value `#` with translated results in English..."
CACHE_ONLY = False  # Use only cached translations
```

### Supported Languages

Based on the translation files present, the system supports:

| Language | File | Status |
|----------|------|--------|
| English | `docs/translate_english.json` | Complete |
| Traditional Chinese | `docs/translate_traditionalchinese.json` | Complete |
| Japanese | `docs/translate_japanese.json` | Complete |
| Standard (CamelCase) | `docs/translate_std.json` | Complete |

Sources: [multi_language.py:45-52](), [docs/translate_english.json:1-1328](), [docs/translate_traditionalchinese.json:1-687]()

## Translation Mapping System

### JSON Structure

Translation mappings are stored in JSON files with the following structure:

```json
{
    "原始中文文本": "TranslatedText",
    "函数名": "FunctionName",
    "用户界面": "UserInterface"
}
```

### Mapping Functions

| Function | Purpose | File Location |
|----------|---------|---------------|
| `map_to_json()` | Save translation mappings | [multi_language.py:146-150]() |
| `read_map_from_json()` | Load translation mappings | [multi_language.py:152-158]() |
| `advanced_split()` | Split text by delimiters | [multi_language.py:160-177]() |

```mermaid
graph LR
    subgraph "Translation Storage"
        A["Chinese Source Text"] --> B["Translation Process"]
        B --> C["Translation Result"]
        C --> D["map_to_json()"]
        D --> E["docs/translate_{lang}.json"]
    end
    
    subgraph "Translation Retrieval"
        F["read_map_from_json()"] --> G["Cached Translations"]
        E --> F
        G --> H["contains_chinese() filter"]
        H --> I["Valid Translation Pairs"]
    end
    
    subgraph "Usage"
        I --> J["Code Replacement"]
        I --> K["Cache Lookup"]
        J --> L["Translated Files"]
        K --> M["Skip Translation"]
    end
```

Sources: [multi_language.py:146-158](), [multi_language.py:179-181]()

## Output Structure

### Generated Directory Structure

The translation system creates a complete translated copy of the project:

```
multi-language/
├── English/
│   ├── main.py
│   ├── config.py
│   ├── toolbox.py
│   ├── crazy_functions/
│   │   ├── BatchGenerateFunctionComments.py
│   │   ├── ParsePythonProject.py
│   │   └── ...
│   └── request_llms/
└── docs/
    ├── translate_english.json
    ├── translate_std.json
    └── ...
```

### File Processing

The system processes all Python files in the project, excluding certain directories defined in the blacklist:

```python
blacklist = ['multi-language', CACHE_FOLDER, '.git', 'private_upload', 
            'multi_language.py', 'build', '.github', '.vscode', 
            '__pycache__', 'venv']
```

Sources: [multi_language.py:43](), [multi_language.py:358-368](), [multi_language.py:373-387]()

## Integration with LLM System

The translation system leverages the project's LLM integration capabilities through the `request_gpt_model_multi_threads_with_very_awesome_ui_and_high_efficiency()` function, which provides:

- Multi-threaded translation processing
- Support for multiple LLM providers
- UI feedback during translation
- Error handling and retry mechanisms

```mermaid
graph TB
    subgraph "Translation Request"
        A["trans() / trans_json()"] --> B["ChatBotWithCookies"]
        B --> C["llm_kwargs configuration"]
        C --> D["request_gpt_model_multi_threads...()"]
    end
    
    subgraph "LLM Processing"
        D --> E["inputs_array preparation"]
        E --> F["sys_prompt_array setup"]
        F --> G["Multi-threaded LLM requests"]
    end
    
    subgraph "Result Processing"
        G --> H["Translation results"]
        H --> I["JSON parsing"]
        I --> J["Error handling"]
        J --> K["Translation mappings"]
    end
```

Sources: [multi_language.py:206-221](), [multi_language.py:269-292](), [multi_language.py:184-194]()

---

