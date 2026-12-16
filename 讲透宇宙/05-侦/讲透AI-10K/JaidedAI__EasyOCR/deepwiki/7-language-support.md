<!-- source: DeepWiki mcp.deepwiki.com · repo JaidedAI/EasyOCR · page 7 Language Support · fetched 2026-11-19 -->

# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/character/ar_char.txt](easyocr/character/ar_char.txt)
- [easyocr/character/be_char.txt](easyocr/character/be_char.txt)
- [easyocr/character/bg_char.txt](easyocr/character/bg_char.txt)
- [easyocr/character/fa_char.txt](easyocr/character/fa_char.txt)
- [easyocr/character/tjk_char.txt](easyocr/character/tjk_char.txt)
- [easyocr/character/uk_char.txt](easyocr/character/uk_char.txt)
- [easyocr/character/ur_char.txt](easyocr/character/ur_char.txt)
- [easyocr/config.py](easyocr/config.py)
- [easyocr/dict/ar.txt](easyocr/dict/ar.txt)
- [easyocr/dict/be.txt](easyocr/dict/be.txt)
- [easyocr/dict/bg.txt](easyocr/dict/bg.txt)
- [easyocr/dict/fa.txt](easyocr/dict/fa.txt)
- [easyocr/dict/mn.txt](easyocr/dict/mn.txt)
- [easyocr/dict/ru.txt](easyocr/dict/ru.txt)
- [easyocr/dict/tjk.txt](easyocr/dict/tjk.txt)
- [easyocr/dict/ug.txt](easyocr/dict/ug.txt)
- [easyocr/dict/uk.txt](easyocr/dict/uk.txt)
- [easyocr/dict/ur.txt](easyocr/dict/ur.txt)

</details>



This document provides a comprehensive overview of how EasyOCR handles multiple languages and scripts, including supported languages, resource organization, and recognition models for different writing systems. For information on training custom language models, refer to [Custom Models](#8.1).

## Supported Languages Overview

EasyOCR supports a wide range of languages across several script families. The supported languages are defined in the configuration file and organized by script family.

### Script Families and Languages

| Script Family | Languages |
|---------------|-----------|
| Latin | English, French, German, Spanish, Italian, Portuguese, and 30+ others |
| CJK | Chinese (Simplified/Traditional), Japanese, Korean |
| Arabic | Arabic, Persian, Urdu, Uyghur |
| Cyrillic | Russian, Belarusian, Bulgarian, Ukrainian, Mongolian, and others |
| Devanagari | Hindi, Marathi, Nepali, and others |
| Bengali | Bengali, Assamese, Manipuri |
| Others | Thai, Tamil, Telugu, Kannada |

Sources: [easyocr/config.py:30-43]()

## Language Resource Architecture

EasyOCR's language support architecture consists of three primary components:

1. **Character Sets**: Define the valid characters for each language
2. **Dictionaries**: Word lists for post-processing and correction
3. **Recognition Models**: Trained models for specific scripts or languages

### Language Resource Organization Diagram

```mermaid
graph TD
    subgraph "Language Support"
        Script["Script Families"] --> Latin["Latin"]
        Script --> CJK["CJK"]
        Script --> Arabic["Arabic"]
        Script --> Cyrillic["Cyrillic"]
        Script --> Indic["Indic Scripts"]
        Script --> Others["Other Scripts"]
        
        Latin --> en["English"]
        Latin --> fr["French"]
        Latin --> de["German"]
        Latin --> es["Spanish"]
        
        CJK --> zh_sim["Chinese Simplified"]
        CJK --> zh_tra["Chinese Traditional"]
        CJK --> ja["Japanese"]
        CJK --> ko["Korean"]
        
        Arabic --> ar["Arabic"]
        Arabic --> fa["Persian"]
        Arabic --> ur["Urdu"]
        
        Cyrillic --> ru["Russian"]
        Cyrillic --> be["Belarusian"]
        Cyrillic --> bg["Bulgarian"]
        Cyrillic --> uk["Ukrainian"]
        Cyrillic --> mn["Mongolian"]
        
        Indic --> hi["Hindi"]
        Indic --> ta["Tamil"]
        Indic --> bn["Bengali"]
        Indic --> te["Telugu"]
        Indic --> kn["Kannada"]
    end
    
    subgraph "Resources Per Language"
        Resources --> CharSet["Character Set"]
        Resources --> Dict["Dictionary"]
        Resources --> Model["Recognition Model"]
    end
    
    en --> en_res["English Resources"]
    ar --> ar_res["Arabic Resources"]
    zh_sim --> zh_res["Chinese Resources"]
    mn --> mn_res["Mongolian Resources"]
    
    en_res --> Resources
    ar_res --> Resources
    zh_res --> Resources
    mn_res --> Resources
```

Sources: [easyocr/config.py:30-43](), [easyocr/character/ar_char.txt](), [easyocr/character/fa_char.txt](), [easyocr/character/ur_char.txt](), [easyocr/dict/ar.txt](), [easyocr/dict/fa.txt](), [easyocr/dict/mn.txt](), [easyocr/dict/be.txt](), [easyocr/dict/uk.txt]()

### Character Sets

Character sets define the valid characters that can be recognized for each language. They are stored in two ways:

1. **Direct definition in config.py**: Most character sets are defined directly in the configuration file
2. **Separate character files**: Some languages (like Arabic, Persian, and Urdu) have separate character files

For example, the Arabic character set includes:
```
ا أ إ آ ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ى ي ء ئ ؤ ة
```

Each recognition model is configured with its specific character set in [easyocr/config.py:53-209]().

Sources: [easyocr/character/ar_char.txt](), [easyocr/character/fa_char.txt](), [easyocr/character/ur_char.txt]()

### Dictionaries

Dictionaries are language-specific word lists used for post-processing and accuracy improvement. These are stored as text files in the `easyocr/dict/` directory, with one word per line. For example:

- Arabic ([easyocr/dict/ar.txt]()):
  ```
  في
  من
  على
  إلى
  أن
  ...
  ```

- Mongolian ([easyocr/dict/mn.txt]()):
  ```
  нь
  гэж
  ч
  юм
  тэр
  ...
  ```

Dictionaries help improve recognition accuracy by suggesting corrections for words that are similar to known words in the language.

Sources: [easyocr/dict/ar.txt](), [easyocr/dict/fa.txt](), [easyocr/dict/mn.txt](), [easyocr/dict/be.txt](), [easyocr/dict/uk.txt]()

## Recognition Models

EasyOCR uses two generations of recognition models:

1. **Generation 1 (gen1)**: The original models covering all supported scripts
2. **Generation 2 (gen2)**: Improved models for better accuracy, available for select languages

### Model Organization Diagram

```mermaid
graph TD
    subgraph "Recognition Models"
        Models["Models"] --> Gen1["Generation 1 (gen1)"]
        Models --> Gen2["Generation 2 (gen2)"]
        
        Gen1 --> Latin1["latin_g1"]
        Gen1 --> Arabic1["arabic_g1"]
        Gen1 --> Cyrillic1["cyrillic_g1"]
        Gen1 --> CJK1["zh_sim_g1, zh_tra_g1, japanese_g1, korean_g1"]
        Gen1 --> Indic1["devanagari_g1, bengali_g1, tamil_g1"]
        Gen1 --> Thai1["thai_g1"]
        
        Gen2 --> Latin2["latin_g2"]
        Gen2 --> English2["english_g2"]
        Gen2 --> CJK2["zh_sim_g2, japanese_g2, korean_g2"]
        Gen2 --> Cyrillic2["cyrillic_g2"]
        Gen2 --> Indic2["telugu_g2, kannada_g2"]
    end
```

Each model is defined in the configuration file with:
- Filename
- Download URL
- MD5 checksum (for verification)
- Character set
- Symbol set

Sources: [easyocr/config.py:53-209]()

### Model Mapping to Languages

The mapping between languages and recognition models is handled automatically based on script families. When you specify a language code (e.g., 'en' for English), EasyOCR determines:

1. Which script family the language belongs to
2. Which model generation to use (preferring gen2 if available)
3. Which specific model file to load

For instance:
- English ('en') → latin_g2 or english_g2 model
- Arabic ('ar') → arabic_g1 model
- Russian ('ru') → cyrillic_g2 model if available, otherwise cyrillic_g1

Sources: [easyocr/config.py:30-43](), [easyocr/config.py:53-209]()

## Language Loading Process

When initializing an EasyOCR Reader with specific languages, the system follows this process:

```mermaid
sequenceDiagram
    participant User
    participant Reader as "Reader Class"
    participant Config as "Configuration System"
    participant ModuleDir as "Module Directory"
    participant Models as "Model Repository"
    
    User->>Reader: Initialize(languages)
    Reader->>Config: Get model paths
    Config->>Reader: Return model configurations
    
    Reader->>ModuleDir: Check if models exist
    
    Note over Reader,ModuleDir: Optional download if models missing
    Reader->>Models: Download required models
    Models->>ModuleDir: Store downloaded models
    
    Reader->>ModuleDir: Load detection model
    Reader->>ModuleDir: Load recognition models for languages
    
    User->>Reader: readtext(image)
    Reader->>Reader: Process image through pipeline
    Reader->>User: Return recognized text
```

The configuration system uses environment variables to determine where to store and load models:
```python
MODULE_PATH = os.environ.get("EASYOCR_MODULE_PATH") or \
              os.environ.get("MODULE_PATH") or \
              os.path.expanduser("~/.EasyOCR/")
```

Sources: [easyocr/config.py:5-8]()

## Using Multiple Languages

EasyOCR allows you to use multiple languages simultaneously by providing a list of language codes when initializing the Reader:

```python
import easyocr
reader = easyocr.Reader(['en', 'ar', 'ja'])  # English, Arabic, Japanese
```

When multiple languages are specified:
1. All necessary recognition models are loaded (some languages may share models)
2. The system attempts to recognize text in any of the specified languages
3. Results include all recognized text, regardless of which language it belongs to

For optimal performance:
- Specify only the languages you expect to encounter
- List the most likely language first when possible
- Be aware that using many languages may increase processing time

Sources: [easyocr/config.py:30-43]()

## Language Configuration Structure

The language configuration in EasyOCR is centralized in the `config.py` file:

```mermaid
graph TD
    Config["easyocr/config.py"] --> LangLists["Language Lists"]
    Config --> RecModels["Recognition Models"]
    Config --> DetModels["Detection Models"]
    
    LangLists --> LatinList["latin_lang_list"]
    LangLists --> ArabicList["arabic_lang_list"]
    LangLists --> CyrillicList["cyrillic_lang_list"]
    LangLists --> BengaliList["bengali_lang_list"]
    LangLists --> DevanagariList["devanagari_lang_list"]
    LangLists --> OtherList["other_lang_list"]
    LangLists --> AllList["all_lang_list"]
    
    RecModels --> Gen1["gen1 Models"]
    RecModels --> Gen2["gen2 Models"]
    
    Gen1 --> LatinG1["latin_g1"]
    Gen1 --> ArabicG1["arabic_g1"]
    Gen1 --> CyrillicG1["cyrillic_g1"]
    
    Gen2 --> EnglishG2["english_g2"]
    Gen2 --> LatinG2["latin_g2"]
    Gen2 --> CyrillicG2["cyrillic_g2"]
```

The configuration defines:
1. Lists of language codes by script family
2. Character sets for each language/script
3. Model specifications including filenames and download URLs
4. Symbol sets for each model

Sources: [easyocr/config.py:30-43](), [easyocr/config.py:53-209]()

## Language Support Limitations

EasyOCR's language support has several limitations to be aware of:

1. **Variable Recognition Accuracy**: Recognition accuracy varies significantly between languages and scripts. Generally, Latin script languages have better support than others.

2. **Mixed-script Recognition Challenges**: Text mixing multiple scripts in the same line can be difficult to recognize accurately.

3. **Character Set Limitations**: Some languages may not have complete character set coverage, especially for rare characters or special symbols.

4. **Uneven Model Quality**: Not all languages have Generation 2 models, which typically provide better accuracy than Generation 1 models.

5. **Dictionary Limitations**: Dictionary-based post-processing may incorrectly "correct" valid but uncommon terms like technical vocabulary or proper nouns.

6. **Language-specific Features**: Some language-specific features (like right-to-left text flow in Arabic scripts) may require additional handling.

Sources: [easyocr/config.py:30-43](), [easyocr/config.py:144-209]()

## Adding Support for New Languages

Adding support for a new language involves several steps:

1. **Character Set Definition**: Create a character set file or add the characters to `config.py`
2. **Dictionary Creation**: Compile a dictionary of common words in the target language
3. **Model Training**: Train a recognition model for the language or adapt an existing model
4. **Configuration Update**: Add the language to the appropriate language list in `config.py`

For languages that use scripts already supported by EasyOCR, it may be possible to use existing models with a new dictionary and minimal configuration changes.

For more information on training custom models, see [Custom Models](#8.1) and [Training](#8.2).

Sources: [easyocr/config.py:30-43]()

---

