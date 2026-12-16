<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-models · page 5 Language Coverage · fetched 2026-11-19 -->

# Language Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta/el_core_news_sm-2.2.0.json](meta/el_core_news_sm-2.2.0.json)
- [meta/zh_core_web_lg-3.0.0a0.json](meta/zh_core_web_lg-3.0.0a0.json)
- [tests/.flake8](tests/.flake8)
- [tests/lang/de/test_parser.py](tests/lang/de/test_parser.py)
- [tests/lang/de/test_tagger.py](tests/lang/de/test_tagger.py)
- [tests/lang/zh/__init__.py](tests/lang/zh/__init__.py)
- [tests/lang/zh/test_tagger.py](tests/lang/zh/test_tagger.py)

</details>



## Purpose and Scope

This document provides an overview of the languages supported by the spaCy models repository, their specific linguistic characteristics, pipeline configurations, and testing requirements. It covers the technical implementation details of how different languages are handled within the model architecture, including tagset variations, pipeline component differences, and language-specific processing requirements.

For detailed information about European language implementations, see [European Languages](#5.1). For Asian language specifics including Chinese and Japanese models, see [Asian Languages](#5.2).

## Language Organization and Distribution

The spaCy models repository organizes languages into distinct categories based on linguistic families and technical requirements. The following diagram illustrates the current language coverage and model distribution:

### Language Coverage Architecture

```mermaid
graph TB
    subgraph "European Languages"
        GERMANIC["Germanic Languages<br/>en, de, da, nb, sv, nl"]
        ROMANCE["Romance Languages<br/>es, fr, it, pt, ro"]  
        HELLENIC["Hellenic Languages<br/>el"]
        FINNO_UGRIC["Finno-Ugric Languages<br/>fi"]
    end
    
    subgraph "Slavic Languages"
        WEST_SLAVIC["West Slavic<br/>pl"]
        EAST_SLAVIC["East Slavic<br/>ru, uk"]
        SOUTH_SLAVIC["South Slavic<br/>hr, sl"]
        BALTIC["Baltic<br/>lt"]
    end
    
    subgraph "Asian Languages"
        SINO_TIBETAN["Sino-Tibetan<br/>zh"]
        JAPONIC["Japonic<br/>ja"]
        KOREANIC["Koreanic<br/>ko"]
    end
    
    subgraph "Multilingual Models"
        XX_MODELS["xx_ent_wiki_sm<br/>Cross-language NER"]
    end
    
    subgraph "Pipeline Components"
        TOK2VEC["tok2vec"]
        TAGGER["tagger"]  
        PARSER["parser"]
        NER["ner"]
        SENTER["senter"]
        ATTR_RULER["attribute_ruler"]
        MORPHOLOGIZER["morphologizer"]
    end
    
    GERMANIC --> TOK2VEC
    ROMANCE --> TOK2VEC
    HELLENIC --> TAGGER
    SINO_TIBETAN --> TOK2VEC
    
    TOK2VEC --> TAGGER
    TOK2VEC --> PARSER
    TAGGER --> PARSER
    PARSER --> NER
    SENTER --> NER
    NER --> ATTR_RULER
    MORPHOLOGIZER --> PARSER
```

Sources: [meta/el_core_news_sm-2.2.0.json:21-25](), [meta/zh_core_web_lg-3.0.0a0.json:131-137]()

## Pipeline Architecture Variations

Different languages require distinct pipeline configurations based on their linguistic properties. The following diagram shows the technical implementation of pipeline variations across language families:

### Language-Specific Pipeline Configurations

```mermaid
graph LR
    subgraph "Greek Models"
        EL_PIPELINE["el_core_news_sm<br/>tagger → parser → ner"]
        EL_TAGSET["Greek Tagset<br/>ADJ, ADP, ADV, AUX<br/>AtDf, AsPpSp"]
        EL_NER["Greek NER<br/>EVENT, GPE, LOC<br/>ORG, PERSON, PRODUCT"]
    end
    
    subgraph "Chinese Models"  
        ZH_PIPELINE["zh_core_web_lg<br/>tok2vec → tagger → parser → ner"]
        ZH_TAGSET["Chinese Tagset<br/>AD, AS, BA, CC, CD<br/>NN, NR, NT, VV"]
        ZH_NER["Chinese NER<br/>CARDINAL, DATE, EVENT<br/>GPE, PERSON, ORG"]
        ZH_DISABLED["Disabled Components<br/>senter"]
    end
    
    subgraph "German Models"
        DE_TAGSET["German STTS Tagset<br/>ADJA, ADJD, ADV, APPR<br/>NN, VVFIN, PPER"]
        DE_PUNCT["German Punctuation<br/>$., $(, $,"]
        DE_DEPS["German Dependencies<br/>ROOT, ac, adc, ag, ams<br/>sb, oa, nk"]
    end
    
    EL_PIPELINE --> EL_TAGSET
    EL_PIPELINE --> EL_NER
    ZH_PIPELINE --> ZH_TAGSET  
    ZH_PIPELINE --> ZH_NER
    ZH_PIPELINE --> ZH_DISABLED
    DE_TAGSET --> DE_PUNCT
    DE_TAGSET --> DE_DEPS
```

Sources: [meta/el_core_news_sm-2.2.0.json:44-63](), [meta/zh_core_web_lg-3.0.0a0.json:20-56](), [tests/lang/de/test_tagger.py:31-38](), [tests/lang/de/test_parser.py:14-23]()

## Language-Specific Testing Patterns

Each language implements specialized testing patterns to validate linguistic accuracy and model performance. The testing infrastructure adapts to language-specific requirements:

| Language | Test Components | Tagset Validation | Special Considerations |
|----------|----------------|-------------------|----------------------|
| German (`de`) | `test_tagger.py`, `test_parser.py` | STTS tagset (38 tags) | Punctuation handling, compound words |
| Chinese (`zh`) | `test_tagger.py` | Chinese tagset (35 tags) | Space tokenization, segmentation |
| Greek (`el`) | Metadata validation | Universal Dependencies | Custom NER schema |

### German Language Testing

German models implement comprehensive tagset validation using the STTS (Stuttgart-Tübingen Tagset):

```python
# Validated STTS tags from test_de_tagger_tagset
gold_tags = {"$(", "$,", "$.", "ADJA", "ADJD", "ADV", "APPO", "APPR",
             "APPRART", "APZR", "ART", "CARD", "FM", "ITJ", "KOKOM", "KON",
             "KOUI", "KOUS", "NE", "NN", "NNE", "PDAT", "PDS", "PIAT",
             "PIS", "PPER", "PPOSAT", "PPOSS", "PRELAT", "PRELS", "PRF",
             "PROAV", "PTKA", "PTKANT", "PTKNEG", "PTKVZ", "PTKZU", "PWAT",
             "PWAV", "PWS", "TRUNC", "VAFIN", "VAIMP", "VAINF", "VAPP",
             "VMFIN", "VMINF", "VMPP", "VVFIN", "VVIMP", "VVINF", "VVIZU",
             "VVPP", "XY"}
```

The German dependency parser validates against a specific dependency tagset including specialized German grammatical relations like `sb` (subject), `oa` (accusative object), and `nk` (noun kernel modifier).

Sources: [tests/lang/de/test_tagger.py:31-38](), [tests/lang/de/test_parser.py:14-23]()

### Chinese Language Processing

Chinese models require special handling for tokenization and space processing due to the lack of explicit word boundaries:

```python
# Chinese space handling validation
def test_zh_tagger_spaces(NLP):
    doc = NLP("作为语言而言，为世界使用人数最多的语言，  目前世界有五分之一人口做\n\n为母语。")
    for t in doc:
        if t.is_space:
            assert t.pos_ == "SPACE"
            assert t.tag_ == "_SP"
```

The Chinese pipeline includes a specialized segmenter and uses the `spacy-pkuseg` dependency for accurate tokenization.

Sources: [tests/lang/zh/test_tagger.py:1-11](), [meta/zh_core_web_lg-3.0.0a0.json:171-173]()

## Model Performance and Resource Requirements

Different languages exhibit varying performance characteristics and resource requirements based on their linguistic complexity:

### Performance Metrics by Language

| Language | Model Size | Accuracy Metrics | Special Requirements |
|----------|------------|------------------|---------------------|
| Greek (`el_core_news_sm`) | 10 MB | LAS: 80.98, UAS: 84.40, NER F1: 71.88 | CC BY-NC-SA 3.0 license |
| Chinese (`zh_core_web_lg`) | 582 MB | UAS: 70.45, LAS: 65.38, NER F1: 70.04 | 500K word vectors, pkuseg |

The Chinese large model requires significantly more resources due to its 500,000 word vectors and specialized tokenization requirements, while the Greek small model prioritizes efficiency with a compact 10 MB footprint.

Sources: [meta/el_core_news_sm-2.2.0.json:29-36](), [meta/zh_core_web_lg-3.0.0a0.json:149-162](), [meta/zh_core_web_lg-3.0.0a0.json:12-17]()

## Tagset and Label System Variations

Each language family implements distinct tagset systems reflecting their linguistic properties:

### Cross-Language Tagset Comparison

```mermaid
graph TB
    subgraph "Universal Dependencies Base"
        UD_CORE["ADJ, ADP, ADV, AUX<br/>CCONJ, DET, NOUN<br/>NUM, PART, PRON"]
    end
    
    subgraph "Greek Specific Extensions"  
        EL_TAGS["AsPpSp, AtDf<br/>Language-specific morphology"]
    end
    
    subgraph "Chinese Specific Tags"
        ZH_TAGS["BA, DEC, DEG, DER<br/>Chinese grammatical particles"]
        ZH_FUNCTION["AS, CC, CS<br/>Functional categories"]
    end
    
    subgraph "German STTS System"
        DE_VERBAL["VAFIN, VAIMP, VAINF<br/>Auxiliary verb forms"]
        DE_NOMINAL["NN, NNE, NE<br/>Noun categories"]
        DE_FUNCTIONAL["KOKOM, KOUS, KOUI<br/>Conjunction types"]
    end
    
    UD_CORE --> EL_TAGS
    UD_CORE --> ZH_TAGS
    ZH_TAGS --> ZH_FUNCTION
    DE_VERBAL --> DE_NOMINAL
    DE_NOMINAL --> DE_FUNCTIONAL
```

Sources: [meta/el_core_news_sm-2.2.0.json:44-64](), [meta/zh_core_web_lg-3.0.0a0.json:20-56](), [tests/lang/de/test_tagger.py:31-38]()

## Testing Infrastructure Integration

The language coverage system integrates with the repository's testing infrastructure through standardized test patterns:

- Test files located in `tests/lang/{language_code}/` directories
- Common test utilities in `tests/util.py` for cross-language functionality  
- Performance threshold validation via `performance_thresholds.csv`
- Language-specific test data in `tests/data/test_files/{language_code}/`

Each language implements the `NLP` fixture pattern for model loading and validation, ensuring consistent testing across all supported languages while accommodating language-specific requirements.

Sources: [tests/lang/de/test_tagger.py:7-9](), [tests/lang/zh/__init__.py:1]()

---

