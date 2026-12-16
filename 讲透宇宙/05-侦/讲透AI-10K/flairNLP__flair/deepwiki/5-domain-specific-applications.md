<!-- source: DeepWiki mcp.deepwiki.com · repo flairNLP/flair · page 5 Domain-Specific Applications · fetched 2026-11-19 -->

# Domain-Specific Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/datasets/biomedical.py](flair/datasets/biomedical.py)
- [flair/file_utils.py](flair/file_utils.py)
- [flair/models/entity_mention_linking.py](flair/models/entity_mention_linking.py)
- [flair/models/prefixed_tagger.py](flair/models/prefixed_tagger.py)
- [flair/tokenization.py](flair/tokenization.py)
- [resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md](resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md)
- [tests/test_augmentation.py](tests/test_augmentation.py)
- [tests/test_biomedical_entity_linking.py](tests/test_biomedical_entity_linking.py)
- [tests/test_datasets_biomedical.py](tests/test_datasets_biomedical.py)
- [tests/test_tokenize_sentence.py](tests/test_tokenize_sentence.py)

</details>



This page describes domain-specific applications in the Flair NLP library, focusing primarily on biomedical text analysis capabilities. Flair provides specialized tools for handling scientific and biomedical text, including named entity recognition (NER), entity linking, and specialized text processing.

## Biomedical Text Analysis

Flair's biomedical text analysis capabilities are primarily implemented through HunFlair, a specialized system for biomedical named entity recognition and entity linking. HunFlair supports the identification and normalization of various biomedical entities in scientific literature.

### Supported Entity Types

HunFlair recognizes the following biomedical entity types, defined in `flair/datasets/biomedical.py`:

| Entity Type | Description | Tag Constant |
|-------------|-------------|--------------|
| Disease | Medical conditions and disorders | `DISEASE_TAG` |
| Chemical | Chemical compounds, drugs, substances | `CHEMICAL_TAG` | 
| Gene | Genes and gene products | `GENE_TAG` |
| Species | Organisms and taxonomic entities | `SPECIES_TAG` |
| Cell Line | Cultured cell lines | `CELL_LINE_TAG` |

### Biomedical NLP Architecture

```mermaid
graph TD
    subgraph "Biomedical Text Processing Pipeline"
        RawText["Raw Biomedical Text"] --> SciSpacyTokenizer["SciSpacyTokenizer"]
        SciSpacyTokenizer --> SentenceObj["Sentence Object"]
        
        SentenceObj --> HunFlair["HunFlair (NER Tagger)"]
        HunFlair --> AnnotatedSentence["Sentence with NER Spans"]
        
        AnnotatedSentence --> EntityLinkers["Entity Linkers"]
        EntityLinkers --> DiseaseLinker["disease-linker"]
        EntityLinkers --> GeneLinker["gene-linker"]
        EntityLinkers --> ChemicalLinker["chemical-linker"]
        EntityLinkers --> SpeciesLinker["species-linker"]
        
        DiseaseLinker --> CTDDiseases["CTD_DISEASES_DICTIONARY"]
        GeneLinker --> NCBIGene["NCBI_GENE_HUMAN_DICTIONARY"]
        ChemicalLinker --> CTDChemicals["CTD_CHEMICALS_DICTIONARY"]
        SpeciesLinker --> NCBITaxonomy["NCBI_TAXONOMY_DICTIONARY"]
        
        EntityLinkers --> LinkedSentence["Sentence with Linked Entities"]
    end
```

Sources: [flair/datasets/biomedical.py:41-47](), [flair/models/entity_mention_linking.py:72-73](), [resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md]()

## Domain-Specific Data Structures

### Core Data Structures

Flair uses several specialized data structures to represent biomedical data:

1. **Entity**: Represents a biomedical entity annotation with character span and type
   ```python
   class Entity:
       def __init__(self, char_span: tuple[int, int], entity_type: str)
   ```

2. **InternalBioNerDataset**: Internal representation of a biomedical NER dataset
   ```python
   class InternalBioNerDataset:
       def __init__(self, documents, entities_per_document, entity_types)
   ```

3. **HunerDataset**: Base class for HUNER (HUman-annotated Named Entity Recognition) datasets

```mermaid
classDiagram
    class Entity {
        char_span: range
        type: str
        is_before()
        contains()
        overlaps()
    }
    
    class InternalBioNerDataset {
        documents: dict
        entities_per_document: dict
        entity_types: list
    }
    
    class HunerDataset {
        <<abstract>>
        to_internal()
        split_url()
        get_corpus_sentence_splitter()
    }
    
    class ColumnCorpus {
        train: Dataset
        dev: Dataset
        test: Dataset
    }
    
    ColumnCorpus <|-- HunerDataset
    HunerDataset -- InternalBioNerDataset
    InternalBioNerDataset -- Entity
```

Sources: [flair/datasets/biomedical.py:53-95](), [flair/datasets/biomedical.py:97-109](), [flair/datasets/biomedical.py:436-543]()

### Biomedical Datasets

Flair supports various biomedical corpora through specialized dataset classes:

```mermaid
classDiagram
    class HunerDataset {
        <<abstract>>
        to_internal()
        split_url()
        get_corpus_sentence_splitter()
    }
    
    class HUNER_GENE_BIO_INFER {
        entity_type_mapping: dict
    }
    
    class HUNER_GENE_JNLPBA {
        entity_type_mapping: dict
    }
    
    class HUNER_CELL_LINE_JNLPBA {
        entity_type_mapping: dict
    }
    
    class HUNER_ALL_JNLPBA {
        entity_type_mapping: dict
    }
    
    class HUNER_CELL_LINE_CELL_FINDER {
        entity_type_mapping: dict
    }
    
    HunerDataset <|-- HUNER_GENE_BIO_INFER
    HunerDataset <|-- HUNER_GENE_JNLPBA
    HunerDataset <|-- HUNER_CELL_LINE_JNLPBA
    HunerDataset <|-- HUNER_ALL_JNLPBA
    HunerDataset <|-- HUNER_CELL_LINE_CELL_FINDER
```

Sources: [flair/datasets/biomedical.py:624-649](), [flair/datasets/biomedical.py:792-850](), [flair/datasets/biomedical.py:935-950]()

## Science-Specific Text Processing

### Specialized Tokenizers

Flair provides specialized tokenizers for scientific text:

```mermaid
graph TD
    subgraph "Science Tokenizers"
        Text["Scientific Text"] --> Tokenizers["Tokenizers"]
        Tokenizers --> SciSpacyTokenizer["SciSpacyTokenizer"]
        Tokenizers --> SpaceTokenizer["SpaceTokenizer"]
        
        SciSpacyTokenizer --> Features["Special Features"]
        Features --> HandleFormulas["Handle Chemical Formulas"]
        Features --> HandleBrackets["Special Bracket Handling"]
        Features --> HandleSymbols["Scientific Symbol Handling"]
    end
```

The `SciSpacyTokenizer` class is specifically designed for scientific and biomedical text:

```python
class SciSpacyTokenizer(Tokenizer):
    """Tokenizer that uses the en_core_sci_sm Spacy model and some special heuristics."""
```

This tokenizer includes special rules for handling scientific content like brackets, hyphens, and chemical formulas.

Sources: [flair/tokenization.py:226-309]()

### Entity Preprocessors

For entity linking, Flair provides specialized entity preprocessors:

```mermaid
classDiagram
    class EntityPreprocessor {
        <<abstract>>
        initialize()
        process_mention()
        process_entity_name()
    }
    
    class BioSynEntityPreprocessor {
        lowercase: bool
        remove_punctuation: bool
        process_entity_name()
    }
    
    class Ab3PEntityPreprocessor {
        preprocessor: EntityPreprocessor
        ab3p: Ab3p
        abbreviation_dict: dict
        initialize()
        process_mention()
        process_entity_name()
    }
    
    EntityPreprocessor <|-- BioSynEntityPreprocessor
    EntityPreprocessor <|-- Ab3PEntityPreprocessor
```

1. **BioSynEntityPreprocessor**: Performs standardization like lowercasing and punctuation removal
2. **Ab3PEntityPreprocessor**: Resolves biomedical abbreviations (e.g., "AD" → "Alzheimer's Disease")

Sources: [flair/models/entity_mention_linking.py:152-348]()

## Entity Mention Linking

Flair provides a comprehensive entity linking system that connects biomedical entity mentions to standard identifiers in knowledge bases.

### Entity Linking Architecture

```mermaid
graph TD
    subgraph "Entity Linking Components"
        EntityMention["Entity Mention"] --> EntityPreprocessor["EntityPreprocessor"]
        EntityPreprocessor --> NormalizedMention["Normalized Mention"]
        
        NormalizedMention --> CandidateSearchIndex["CandidateSearchIndex"]
        
        EntityLinkingDictionary["EntityLinkingDictionary"] --> CandidateSearchIndex
        
        CandidateSearchIndex --> ExactMatchIndex["ExactMatchCandidateSearchIndex"]
        CandidateSearchIndex --> SemanticSearchIndex["SemanticCandidateSearchIndex"]
        
        SemanticSearchIndex --> DenseEmbeddings["Dense Embeddings (Transformers)"]
        SemanticSearchIndex --> SparseEmbeddings["Sparse Embeddings (TF-IDF)"]
        SemanticSearchIndex --> HybridSearch["Hybrid Search"]
        
        ExactMatchIndex --> CandidateList["Candidate List (entity_id, score)"]
        SemanticSearchIndex --> CandidateList
    end
```

Sources: [flair/models/entity_mention_linking.py:352-636]()

### Biomedical Knowledge Bases

Flair connects to several biomedical knowledge bases through dictionary classes:

```python
BIOMEDICAL_DICTIONARIES: dict[str, type] = {
    "ctd-diseases": CTD_DISEASES_DICTIONARY,
    "ctd-chemicals": CTD_CHEMICALS_DICTIONARY,
    "ncbi-gene": NCBI_GENE_HUMAN_DICTIONARY,
    "ncbi-taxonomy": NCBI_TAXONOMY_DICTIONARY,
}
```

These dictionaries link entities to standard identifiers:

| Entity Type | Knowledge Base | Example Identifier |
|-------------|----------------|-------------------|
| Disease | CTD-Diseases, MESH | `MESH:D000326` |
| Chemical | CTD-Chemicals, MESH | `MESH:D008628` |
| Gene | NCBI Gene (Human) | `215` |
| Species | NCBI Taxonomy | `9726` |

Sources: [flair/models/entity_mention_linking.py:93-98]()

### Pretrained Models

Flair provides pretrained entity linking models:

```python
# Dense embedding models
PRETRAINED_DENSE_MODELS = [
    "cambridgeltl/SapBERT-from-PubMedBERT-fulltext",
]

# Hybrid models (dense + sparse)
PRETRAINED_HYBRID_MODELS = {
    "dmis-lab/biosyn-sapbert-bc5cdr-disease": "disease",
    "dmis-lab/biosyn-sapbert-ncbi-disease": "disease",
    "dmis-lab/biosyn-sapbert-bc5cdr-chemical": "chemical",
    # ...more models
}
```

Sources: [flair/models/entity_mention_linking.py:37-51]()

## Domain-Specific Task Augmentation

Flair also supports specialized task augmentation strategies for domain-specific applications:

```mermaid
classDiagram
    class SentenceAugmentationStrategy {
        <<abstract>>
        augment_sentence()
        apply_predictions()
        _get_state_dict()
    }
    
    class EntityTypeTaskPromptAugmentationStrategy {
        entity_types: list[str]
        task_prompt: list[str]
        augment_sentence()
        apply_predictions()
        _build_tag_prompt_prefix()
    }
    
    SentenceAugmentationStrategy <|-- EntityTypeTaskPromptAugmentationStrategy
```

The `EntityTypeTaskPromptAugmentationStrategy` creates prompts to specify which entity types to tag:

- For a single entity type: `[Tag gene]`
- For multiple entity types: `[Tag gene, disease and chemical]`

This approach is specifically useful for biomedical NER tasks where different entity types need to be targeted.

Sources: [flair/models/prefixed_tagger.py:112-198]()

## Usage Examples

### Basic Biomedical NER and Entity Linking

```python
from flair.data import Sentence
from flair.nn import Classifier
from flair.models import EntityMentionLinker
from flair.tokenization import SciSpacyTokenizer

# Create sentence with scientific tokenizer
sentence = Sentence(
    "The mutation in the ABCD1 gene causes X-linked adrenoleukodystrophy.",
    use_tokenizer=SciSpacyTokenizer()
)

# Apply biomedical NER
ner_tagger = Classifier.load("hunflair")
ner_tagger.predict(sentence)

# Apply entity linking
disease_linker = EntityMentionLinker.load("disease-linker")
disease_linker.predict(sentence)

gene_linker = EntityMentionLinker.load("gene-linker")
gene_linker.predict(sentence)

# Print results
for span in sentence.get_spans():
    print(span)
```

Output:
```
Span[4:5]: "ABCD1" → Gene (0.9575)
Span[4:5]: "ABCD1" → abcd1 - NCBI-GENE-HUMAN:215 (14.5503)
Span[7:9]: "X-linked adrenoleukodystrophy" → Disease (0.9867)
Span[7:9]: "X-linked adrenoleukodystrophy" → x linked adrenoleukodystrophy - CTD-DISEASES:MESH:D000326 (13.9717)
```

Sources: [resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md:5-34]()

## Summary

Flair's domain-specific applications, particularly for biomedical text, provide specialized components for accurate analysis of scientific content:

1. **Biomedical NER (HunFlair)**: Recognition of diseases, genes, chemicals, species, and cell lines
2. **Entity Linking**: Connection to biomedical knowledge bases and ontologies
3. **Specialized Processing**: Scientific text tokenization and entity preprocessing
4. **Comprehensive Knowledge Bases**: Pre-built dictionaries for major biomedical entity types

These components work together as a pipeline to enable accurate extraction and normalization of biomedical entities from scientific literature.

Sources: [flair/datasets/biomedical.py](), [flair/models/entity_mention_linking.py](), [resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md]()

---

