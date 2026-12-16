<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenKE · page 5 Benchmark Datasets · fetched 2026-11-19 -->

# Benchmark Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarks/FB15K/n-n.py](benchmarks/FB15K/n-n.py)
- [benchmarks/WN18/n-n.py](benchmarks/WN18/n-n.py)
- [benchmarks/WN18/type_constrain.txt](benchmarks/WN18/type_constrain.txt)

</details>



## Purpose and Overview

This document provides detailed information about the benchmark datasets used in OpenKE for evaluating knowledge graph embedding models. OpenKE supports several standard knowledge graph datasets that are widely used in the research community to evaluate the performance of different embedding approaches. For information about model implementations, see [Knowledge Graph Embedding Models](#3), and for training and evaluation procedures, see [Training and Evaluation](#4).

Knowledge graph benchmark datasets consist of a collection of triples in the form (head entity, relation, tail entity), which represent factual knowledge. These datasets are typically split into training, validation, and test sets to facilitate the training and evaluation of knowledge graph embedding models.

Sources: [README.md:49-59]()

## Dataset Format

All benchmark datasets in OpenKE follow a standardized format consisting of the following files:

### Required Files

#### For Training
- **train2id.txt**: Contains training triples; the first line indicates the number of triples, followed by lines in the format `e1 e2 rel` representing head entity, tail entity, and relation IDs.
- **entity2id.txt**: Maps entity names to IDs; the first line shows the number of entities.
- **relation2id.txt**: Maps relation names to IDs; the first line shows the number of relations.

#### Additional Files for Testing
- **test2id.txt**: Contains test triples in the same format as train2id.txt.
- **valid2id.txt**: Contains validation triples in the same format as train2id.txt.
- **type_constrain.txt**: Contains type constraints for each relation, used for "type constrained" evaluation. This file lists possible head and tail entity types for each relation.

Sources: [README.md:100-117]()

## Data Structure Diagram

```mermaid
graph TD
    subgraph "Benchmark Dataset"
        train["train2id.txt<br>(Training Triples)"]
        valid["valid2id.txt<br>(Validation Triples)"]
        test["test2id.txt<br>(Test Triples)"]
        entity["entity2id.txt<br>(Entity Mapping)"]
        relation["relation2id.txt<br>(Relation Mapping)"]
        typeConstraint["type_constrain.txt<br>(Type Constraints)"]
    end

    subgraph "OpenKE Framework"
        DataLoader["DataLoader Classes"]
    end

    train --> DataLoader
    valid --> DataLoader
    test --> DataLoader
    entity --> DataLoader
    relation --> DataLoader
    typeConstraint --> DataLoader

    subgraph "Triple Format"
        triple["(head_id, tail_id, relation_id)"]
    end

    train -.- triple
    valid -.- triple
    test -.- triple
```

Sources: [README.md:100-117]()

## Main Benchmark Datasets

OpenKE supports several widely used benchmark datasets for knowledge graph embedding tasks. Each dataset has specific characteristics and is used for different evaluation purposes.

### FB15K and FB15K237

#### FB15K
- **Source**: Subset of Freebase, a large collaborative knowledge base
- **Content**: Contains general knowledge facts
- **Scale**: 14,951 entities, 1,345 relations, and 592,213 triples
- **Limitation**: Contains many inverse relation pairs, which can lead to information leakage in the test set

#### FB15K237
- **Source**: Derived from FB15K by removing inverse relations
- **Content**: More challenging version of FB15K
- **Scale**: 14,541 entities, 237 relations, and 310,116 triples
- **Usage**: More commonly used in recent literature due to its more realistic evaluation scenario

Sources: [README.md:62-74]()

### WN18 and WN18RR

#### WN18
- **Source**: Subset of WordNet, a lexical database of English
- **Content**: Focuses on lexical relations between words
- **Scale**: 40,943 entities, 18 relations, and 151,442 triples
- **Limitation**: Contains many symmetric relations, which can lead to information leakage in the test set

#### WN18RR
- **Source**: Derived from WN18 by removing inverse relations
- **Content**: More challenging version of WN18
- **Scale**: 40,943 entities, 11 relations, and 93,003 triples
- **Usage**: More commonly used in recent literature for more realistic evaluation

Sources: [README.md:62-74]()

### YAGO3-10

- **Source**: Subset of YAGO, a knowledge base derived from Wikipedia, WordNet, and GeoNames
- **Content**: Contains factual information with a focus on individuals, organizations, and geography
- **Scale**: 123,182 entities, 37 relations, and 1,089,040 triples
- **Characteristic**: Higher entity-to-relation ratio compared to other datasets

### NELL-995

- **Source**: Subset of the Never-Ending Language Learning (NELL) project
- **Content**: Automatically extracted knowledge from web pages
- **Scale**: 75,492 entities, 200 relations, and 154,213 triples
- **Characteristic**: Contains more noisy triples due to the automatic extraction process

## Relation Types and Dataset Characteristics

Knowledge graph relations can be categorized based on their cardinality patterns:

```mermaid
graph LR
    subgraph "Relation Types"
        oneToOne["1-1 Relations<br>(One-to-One)"]
        oneToMany["1-N Relations<br>(One-to-Many)"]
        manyToOne["N-1 Relations<br>(Many-to-One)"]
        manyToMany["N-N Relations<br>(Many-to-Many)"]
    end

    subgraph "Examples"
        e1["'capital_of'<br>(Country→City)"] -.- oneToOne
        e2["'has_part'<br>(Car→Components)"] -.- oneToMany
        e3["'born_in'<br>(People→Country)"] -.- manyToOne
        e4["'works_with'<br>(People→People)"] -.- manyToMany
    end
```

The n-n.py scripts in the benchmarks directory analyze the distribution of relation types in the datasets and generate the type_constrain.txt file that can be used for type-constrained evaluation.

Sources: [benchmarks/FB15K/n-n.py:1-154](), [benchmarks/WN18/n-n.py:1-154]()

## Size Comparison

The following table compares the size of each benchmark dataset:

| Dataset    | Entities  | Relations | Training Triples | Validation Triples | Test Triples |
|------------|-----------|-----------|------------------|-------------------|--------------|
| FB15K      | 14,951    | 1,345     | 483,142          | 50,000            | 59,071       |
| FB15K237   | 14,541    | 237       | 272,115          | 17,535            | 20,466       |
| WN18       | 40,943    | 18        | 141,442          | 5,000             | 5,000        |
| WN18RR     | 40,943    | 11        | 86,835           | 3,034             | 3,134        |
| YAGO3-10   | 123,182   | 37        | 1,079,040        | 5,000             | 5,000        |
| NELL-995   | 75,492    | 200       | 149,678          | 543               | 3,992        |

## Type Constraints

The OpenKE framework supports type-constrained evaluation, which restricts the corrupted entities during link prediction to only those that have been observed with a specific relation. This makes the evaluation more realistic and computationally efficient.

The type constraints are derived from the training, validation, and test sets by analyzing which entities appear as heads or tails for each relation. This information is stored in the type_constrain.txt file.

The script to generate this file is provided in the benchmarks directory for each dataset (e.g., [benchmarks/FB15K/n-n.py]() and [benchmarks/WN18/n-n.py]()).

### Type Constraint Generation

The n-n.py script performs the following steps:
1. Collects all head-relation and relation-tail pairs from training, validation, and test sets
2. For each relation, creates lists of possible head entities and tail entities
3. Writes this information to type_constrain.txt
4. Categorizes test triples based on relation cardinality (1-1, 1-n, n-1, n-n)

Sources: [benchmarks/FB15K/n-n.py:65-76](), [benchmarks/WN18/n-n.py:65-76]()

## Dataset Usage with OpenKE

```mermaid
flowchart TD
    subgraph "Data Loading"
        loadData["Load Dataset Files"]
        createLoaders["Create Train/Test DataLoaders"]
    end

    subgraph "Model Training"
        configureModel["Configure KGE Model"]
        train["Train Model"]
    end

    subgraph "Evaluation"
        linkPrediction["Link Prediction"]
        metrics["Calculate Metrics<br>Hits@10/3/1, MR, MRR"]
    end

    loadData --> createLoaders
    createLoaders --> configureModel
    configureModel --> train
    train --> linkPrediction
    linkPrediction --> metrics
```

### Evaluation Protocol in OpenKE

For each test triplet (h, r, t), OpenKE performs two types of evaluations:

1. **Head Prediction**: Replace h with each entity e in the entity set and compute the score of (e, r, t)
2. **Tail Prediction**: Replace t with each entity e in the entity set and compute the score of (h, r, e)

The scores are sorted to get the rank of the correct entity. Two evaluation settings are used:

- **Raw**: Simple ranking without filtering
- **Filtered**: Removes other true triplets (from train/valid/test sets) from the ranking

The metrics reported include Hits@10/3/1 (proportion of correct entities in top 10/3/1), Mean Rank (MR), and Mean Reciprocal Rank (MRR).

Sources: [README.md:51-58]()

## Performance Comparison

The OpenKE toolkit has been used to evaluate various knowledge graph embedding models on these benchmark datasets. According to the results reported in the README, models such as TransE, TransR, and RotatE achieve competitive performance on FB15K237 and WN18RR datasets.

The performance of different models varies across datasets, suggesting that no single model is universally best for all types of knowledge graphs. For instance, RotatE shows strong performance on WN18RR, while TransR performs well on FB15K237.

Sources: [README.md:62-76]()

---

