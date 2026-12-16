<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spaCy · page 8 Language Support · fetched 2026-11-19 -->

# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/contributors/mpuig.md](.github/contributors/mpuig.md)
- [spacy/lang/bn/__init__.py](spacy/lang/bn/__init__.py)
- [spacy/lang/ca/__init__.py](spacy/lang/ca/__init__.py)
- [spacy/lang/ca/lex_attrs.py](spacy/lang/ca/lex_attrs.py)
- [spacy/lang/ca/punctuation.py](spacy/lang/ca/punctuation.py)
- [spacy/lang/ca/syntax_iterators.py](spacy/lang/ca/syntax_iterators.py)
- [spacy/lang/ca/tokenizer_exceptions.py](spacy/lang/ca/tokenizer_exceptions.py)
- [spacy/lang/da/__init__.py](spacy/lang/da/__init__.py)
- [spacy/lang/de/__init__.py](spacy/lang/de/__init__.py)
- [spacy/lang/el/__init__.py](spacy/lang/el/__init__.py)
- [spacy/lang/en/__init__.py](spacy/lang/en/__init__.py)
- [spacy/lang/es/__init__.py](spacy/lang/es/__init__.py)
- [spacy/lang/fr/__init__.py](spacy/lang/fr/__init__.py)
- [spacy/lang/hu/__init__.py](spacy/lang/hu/__init__.py)
- [spacy/lang/id/__init__.py](spacy/lang/id/__init__.py)
- [spacy/lang/it/__init__.py](spacy/lang/it/__init__.py)
- [spacy/lang/ja/__init__.py](spacy/lang/ja/__init__.py)
- [spacy/lang/ja/tag_map.py](spacy/lang/ja/tag_map.py)
- [spacy/lang/nb/__init__.py](spacy/lang/nb/__init__.py)
- [spacy/lang/nl/__init__.py](spacy/lang/nl/__init__.py)
- [spacy/lang/pl/__init__.py](spacy/lang/pl/__init__.py)
- [spacy/lang/pt/__init__.py](spacy/lang/pt/__init__.py)
- [spacy/lang/ru/__init__.py](spacy/lang/ru/__init__.py)
- [spacy/lang/ru/lemmatizer.py](spacy/lang/ru/lemmatizer.py)
- [spacy/lang/ru/stop_words.py](spacy/lang/ru/stop_words.py)
- [spacy/lang/ru/tokenizer_exceptions.py](spacy/lang/ru/tokenizer_exceptions.py)
- [spacy/lang/sv/__init__.py](spacy/lang/sv/__init__.py)
- [spacy/lang/th/__init__.py](spacy/lang/th/__init__.py)
- [spacy/lang/uk/__init__.py](spacy/lang/uk/__init__.py)
- [spacy/lang/uk/lemmatizer.py](spacy/lang/uk/lemmatizer.py)
- [spacy/lang/zh/__init__.py](spacy/lang/zh/__init__.py)
- [spacy/ml/models/multi_task.py](spacy/ml/models/multi_task.py)
- [spacy/tests/conftest.py](spacy/tests/conftest.py)
- [spacy/tests/lang/ca/__init__.py](spacy/tests/lang/ca/__init__.py)
- [spacy/tests/lang/ca/test_exception.py](spacy/tests/lang/ca/test_exception.py)
- [spacy/tests/lang/ca/test_prefix_suffix_infix.py](spacy/tests/lang/ca/test_prefix_suffix_infix.py)
- [spacy/tests/lang/ca/test_text.py](spacy/tests/lang/ca/test_text.py)
- [spacy/tests/lang/it/test_prefix_suffix_infix.py](spacy/tests/lang/it/test_prefix_suffix_infix.py)
- [spacy/tests/lang/ja/test_lemmatization.py](spacy/tests/lang/ja/test_lemmatization.py)
- [spacy/tests/lang/ja/test_morphologizer_factory.py](spacy/tests/lang/ja/test_morphologizer_factory.py)
- [spacy/tests/lang/ja/test_tokenizer.py](spacy/tests/lang/ja/test_tokenizer.py)
- [spacy/tests/lang/ko/test_lemmatization.py](spacy/tests/lang/ko/test_lemmatization.py)
- [spacy/tests/lang/pl/test_text.py](spacy/tests/lang/pl/test_text.py)
- [spacy/tests/lang/ru/test_lemmatizer.py](spacy/tests/lang/ru/test_lemmatizer.py)
- [spacy/tests/lang/uk/test_lemmatizer.py](spacy/tests/lang/uk/test_lemmatizer.py)
- [spacy/tests/lang/zh/__init__.py](spacy/tests/lang/zh/__init__.py)
- [spacy/tests/lang/zh/test_serialize.py](spacy/tests/lang/zh/test_serialize.py)
- [spacy/tests/lang/zh/test_text.py](spacy/tests/lang/zh/test_text.py)
- [spacy/tests/lang/zh/test_tokenizer.py](spacy/tests/lang/zh/test_tokenizer.py)
- [spacy/tests/training/test_pretraining.py](spacy/tests/training/test_pretraining.py)

</details>



spaCy is designed to be a multilingual library, supporting a wide range of languages through a modular architecture. Each language is represented by a specific subclass of `Language`, which encapsulates the rules, data, and logic necessary to process text in that language. This includes everything from basic tokenization rules to language-specific pipeline components like lemmatizers. spaCy currently supports tokenization and training for over 70 languages.

### Multilingual Architecture

The core of spaCy's language support lies in the `spacy.lang` module. Every supported language has its own directory containing a `Language` subclass and a `Defaults` class (or a configuration block). The `Language` subclass defines the language code (e.g., `en`, `de`, `zh`), while the `Defaults` class provides the specific data required for the `Tokenizer` and other components.

#### Language to Code Entity Mapping

The following diagram illustrates how natural language concepts are mapped to specific classes and files within the spaCy codebase.

**Bridging Language Concepts to Code**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["English (en)"]
        B["Chinese (zh)"]
        C["Russian (ru)"]
        D["Thai (th)"]
        E["Japanese (ja)"]
    end

    subgraph "Code Entity Space"
        direction TB
        L_EN["class English(Language)"]
        L_ZH["class Chinese(Language)"]
        L_RU["class Russian(Language)"]
        L_TH["class Thai(Language)"]
        L_JA["class Japanese(Language)"]
        
        D_EN["class EnglishDefaults(BaseDefaults)"]
        D_ZH["DEFAULT_CONFIG (str)"]
        D_TH["class ThaiDefaults(BaseDefaults)"]
        
        T_ZH["class ChineseTokenizer(DummyTokenizer)"]
        T_TH["class ThaiTokenizer(DummyTokenizer)"]
        T_JA["class JapaneseTokenizer(DummyTokenizer)"]
        LEM_RU["class RussianLemmatizer(Lemmatizer)"]
    end

    A --> L_EN
    B --> L_ZH
    C --> L_RU
    D --> L_TH
    E --> L_JA
    
    L_EN --> D_EN
    L_ZH --> D_ZH
    L_ZH --> T_ZH
    L_RU --> LEM_RU
    L_TH --> D_TH
    L_TH --> T_TH
    L_JA --> T_JA

    style L_EN stroke-dasharray: 5 5
    style L_ZH stroke-dasharray: 5 5
    style L_RU stroke-dasharray: 5 5
    style L_TH stroke-dasharray: 5 5
    style L_JA stroke-dasharray: 5 5
```
**Sources:** [spacy/lang/en/__init__.py:22-24](), [spacy/lang/zh/__init__.py:56-57](), [spacy/lang/ru/lemmatizer.py:14-14](), [spacy/lang/th/__init__.py:47-49](), [spacy/lang/ja/__init__.py:42-42]()

### Language Data & Tokenizer Exceptions

Each language requires specific data to handle linguistic nuances during tokenization and initial processing. This data is typically stored in the `Defaults` class of the language module. Key data types include:

*   **Tokenizer Exceptions:** Rules for splitting or merging specific strings (e.g., "don't" in English) [spacy/lang/en/__init__.py:15-15]().
*   **Punctuation Rules:** Regular expressions for prefixes, suffixes, and infixes [spacy/lang/id/__init__.py:11-13]().
*   **Stop Words:** Lists of common words usually filtered out in NLP tasks [spacy/lang/da/__init__.py:14-14]().
*   **Lexical Attributes:** Functions to calculate properties like `is_num` or `like_url` based on the token text [spacy/lang/en/__init__.py:17-17]().

For example, the English implementation `EnglishDefaults` inherits from `BaseDefaults` to wire these constants into the pipeline [spacy/lang/en/__init__.py:14-20]().

For details on how these data structures are organized and applied, see **[Language Data & Tokenizer Exceptions](#8.1)**.

**Sources:** [spacy/lang/en/__init__.py:14-20](), [spacy/lang/id/__init__.py:9-16](), [spacy/lang/da/__init__.py:9-15]()

### Specialized Tokenization

While many Western languages use a standard rule-based tokenizer, some languages require external libraries or specialized logic to handle scripts without whitespace or complex segmentation needs.

*   **Chinese (`zh`):** Uses a `ChineseTokenizer` that supports different segmenters like `jieba`, `pkuseg`, or character-based splitting [spacy/lang/zh/__init__.py:56-75]().
*   **Thai (`th`):** Implements a `ThaiTokenizer` that wraps the `PyThaiNLP` library [spacy/lang/th/__init__.py:23-38]().
*   **Japanese (`ja`):** Uses a `JapaneseTokenizer` wrapping `SudachiPy`, supporting multiple split modes (A, B, or C) to handle sub-tokens [spacy/lang/ja/__init__.py:42-91]().
*   **External Dependencies:** Languages like Japanese and Korean require external packages, which are verified in tests via `pytest.importorskip` [spacy/tests/conftest.py:251-266]().

**Sources:** [spacy/lang/zh/__init__.py:39-47](), [spacy/lang/th/__init__.py:23-38](), [spacy/lang/ja/__init__.py:42-91](), [spacy/tests/conftest.py:251-266]()

### Language-Specific Components

Beyond tokenization, some languages implement custom versions of standard pipeline components. A common example is the `Lemmatizer`.

*   **Russian & Ukrainian:** These languages share a `RussianLemmatizer` base that integrates with `pymorphy2` or `pymorphy3` to handle complex Slavic morphology [spacy/lang/ru/lemmatizer.py:14-53](), [spacy/lang/uk/lemmatizer.py:10-20]().
*   **English:** Uses an `EnglishLemmatizer` which is registered as a factory via `@English.factory` [spacy/lang/en/__init__.py:27-48]().
*   **Polish:** Implements a `PolishLemmatizer` using a `pos_lookup` mode by default [spacy/lang/pl/__init__.py:31-52]().

**Pipeline Component Registration**
```mermaid
graph LR
    subgraph "Registry System"
        R["@Language.factory"]
    end

    subgraph "Language Modules"
        EN["spacy.lang.en"]
        RU["spacy.lang.ru"]
        UK["spacy.lang.uk"]
        PL["spacy.lang.pl"]
    end

    EN -- "lemmatizer" --> R
    RU -- "lemmatizer" --> R
    UK -- "lemmatizer" --> R
    PL -- "lemmatizer" --> R

    R --> C["Pipeline Initialization"]
```
**Sources:** [spacy/lang/en/__init__.py:27-37](), [spacy/lang/ru/lemmatizer.py:14-24](), [spacy/lang/uk/lemmatizer.py:10-20](), [spacy/lang/pl/__init__.py:31-41]()

### Adding a New Language

Adding support for a new language involves creating a new directory in `spacy/lang`, defining the `Language` and `Defaults` classes, and providing the necessary linguistic data files. This process ensures that the new language can be instantiated using `spacy.blank("code")` and used to train new models. The language must also be registered in the language registry to be accessible via `util.get_lang_class` [spacy/tests/conftest.py:4-5]().

For a step-by-step guide on the implementation requirements and registration process, see **[Adding a New Language](#8.2)**.

**Sources:** [spacy/lang/id/__init__.py:19-21](), [spacy/lang/th/__init__.py:47-49](), [spacy/tests/conftest.py:54-56]()

---

