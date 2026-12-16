<!-- source: DeepWiki mcp.deepwiki.com · repo activeloopai/deeplake · page 5 Tensor Query Language (TQL) · fetched 2026-11-16 -->

# Tensor Query Language (TQL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/deeplake/__init__.py](python/deeplake/__init__.py)
- [python/deeplake/__init__.pyi](python/deeplake/__init__.pyi)
- [python/deeplake/_tensorflow.py](python/deeplake/_tensorflow.py)
- [python/deeplake/_torch.py](python/deeplake/_torch.py)
- [python/deeplake/core.py](python/deeplake/core.py)
- [python/deeplake/core.pyi](python/deeplake/core.pyi)
- [python/deeplake/formats.py](python/deeplake/formats.py)
- [python/deeplake/formats.pyi](python/deeplake/formats.pyi)
- [python/deeplake/schemas.py](python/deeplake/schemas.py)
- [python/deeplake/schemas.pyi](python/deeplake/schemas.pyi)
- [python/deeplake/storage.py](python/deeplake/storage.py)
- [python/deeplake/storage.pyi](python/deeplake/storage.pyi)
- [python/deeplake/tql.pyi](python/deeplake/tql.pyi)
- [python/deeplake/types.py](python/deeplake/types.py)
- [python/deeplake/types.pyi](python/deeplake/types.pyi)

</details>



Tensor Query Language (TQL) is Deep Lake's specialized query language for efficient data filtering and retrieval in machine learning workflows. TQL combines familiar SQL-like syntax with ML-specific capabilities such as vector similarity search and semantic text search.

This document covers TQL's core concepts, syntax, and features. For information about custom TQL functions, see page [5.2](#5.2).

## Overview

TQL allows users to efficiently execute complex queries on Deep Lake datasets, especially for AI-specific use cases like embedding search, document retrieval, and complex data filtering. It serves as the foundation for Deep Lake's vector database capabilities while maintaining integration with Deep Lake's storage and indexing systems.

```mermaid
graph TD
    subgraph "Client Layer"
        query["deeplake.query()"] --> TQL
        query_async["deeplake.query_async()"] --> TQL
    end
    
    subgraph "TQL Processing"
        TQL["TQL Parser"] --> QueryPlanner["Query Planner"]
        QueryPlanner --> QueryExecutor["Query Executor"]
        BuiltInFunctions["Built-in Functions"] --> QueryExecutor
        CustomFunctions["User-registered Functions"] --> QueryExecutor
    end
    
    subgraph "Data Access Layer"
        QueryExecutor --> DatasetView["DatasetView"]
        QueryExecutor --> Storage["Storage System"]
        QueryExecutor --> Indexes["Vector & Text Indexes"]
    end
```

Sources: [python/deeplake/__init__.pyi:543-735](). [python/deeplake/tql.pyi:1-38]().

## Key Features

TQL is designed specifically for ML data workflows with the following key capabilities:

| Feature | Description | Example |
|---------|-------------|---------|
| Vector similarity search | Find similar vectors using cosine similarity or Euclidean distance | `ORDER BY COSINE_SIMILARITY(embedding, ARRAY[0.1, 0.2])` |
| Semantic text search | Search text using BM25 ranking algorithm | `ORDER BY BM25_SIMILARITY(text, 'machine learning')` |
| Complex data filtering | Filter datasets using SQL-like WHERE clauses | `WHERE confidence > 0.9 AND label IN ('cat', 'dog')` |
| Dataset joins | Join multiple datasets for advanced feature engineering | `JOIN dataset2 ON dataset1.id = dataset2.id` |
| Async execution | Non-blocking query execution for better performance | `future = deeplake.query_async(...)` |

Sources: [python/deeplake/__init__.pyi:543-735]().

## TQL Syntax

TQL queries follow a SQL-like structure, with syntax specifically optimized for ML data access patterns.

### Basic Query Structure

```
SELECT [columns] FROM [dataset_path] 
WHERE [conditions]
ORDER BY [sorting criteria]
LIMIT [number]
```

### Examples of TQL Queries

Vector similarity search:
```sql
SELECT * FROM "s3://embeddings"
ORDER BY COSINE_SIMILARITY(vector, ARRAY[0.1, 0.2, 0.3]) DESC
LIMIT 100
```

Text semantic search:
```sql
SELECT * FROM "s3://documents" 
ORDER BY BM25_SIMILARITY(text, 'machine learning') DESC 
LIMIT 10
```

Complex filtering:
```sql
SELECT * FROM "s3://dataset" 
WHERE train_split = 'train' 
AND confidence > 0.9 
AND label IN ('cat', 'dog')
```

Joining datasets:
```sql
SELECT i.image, i.embedding, m.labels, m.metadata 
FROM "s3://images" AS i 
JOIN "s3://metadata" AS m ON i.id = m.image_id 
WHERE m.verified = true
```

Sources: [python/deeplake/__init__.pyi:605-652]().

## TQL Components and Architecture

TQL integrates with Deep Lake's indexing system and query processing to efficiently execute complex queries.

```mermaid
flowchart LR
    subgraph "TQL Query"
        SELECT["SELECT Statement"]
        FROM["FROM Clause"]
        WHERE["WHERE Clause"]
        ORDERBY["ORDER BY Clause"]
        JOIN["JOIN Statement"]
    end
    
    subgraph "Query Functions"
        WHERE --> TextConditions["Text Conditions"]
        WHERE --> ColumnConditions["Column Conditions"]
        ORDERBY --> SimilarityFunctions["Similarity Functions"]
        
        TextConditions --> CONTAINS["CONTAINS()"]
        SimilarityFunctions --> COSINE["COSINE_SIMILARITY()"]
        SimilarityFunctions --> BM25["BM25_SIMILARITY()"]
        SimilarityFunctions --> L2["L2_NORM()"]
        SimilarityFunctions --> MAXSIM["MAXSIM()"]
    end
    
    subgraph "Index Types"
        CONTAINS --> InvertedIndex["Inverted Index"]
        BM25 --> BM25Index["BM25 Index"]
        COSINE & L2 & MAXSIM --> EmbeddingIndex["Embedding Index"]
        
        InvertedIndex & BM25Index --> TextIndexType["TextIndexType"]
        EmbeddingIndex --> Clustered["Clustered Index"]
        EmbeddingIndex --> ClusteredQuantized["Clustered Quantized Index"]
    end
```

Sources: [python/deeplake/types.pyi:54-97](). [python/deeplake/types.pyi:163-207]().

## Built-in Functions

TQL includes several built-in functions optimized for common ML data operations:

### Vector Similarity Functions

- `COSINE_SIMILARITY(column, vector)`: Computes cosine similarity between a column's vectors and a query vector
- `L2_NORM(column, vector)`: Computes Euclidean distance
- `MAXSIM(column, vector)`: Computes maximum similarity for ColPali embeddings

### Text Search Functions

- `BM25_SIMILARITY(column, text)`: Performs semantic text search using the BM25 algorithm
- `CONTAINS(column, text)`: Performs keyword-based search using inverted indexes

Sources: [python/deeplake/__init__.pyi:555-560](). [python/deeplake/types.pyi:175-176]().

## Index Types for TQL Performance

TQL leverages Deep Lake's indexing system for high-performance queries. Creating appropriate indexes can significantly speed up vector and text searches.

### Embedding Indexes

For vector similarity searches, Deep Lake offers two index types:

- **Clustered Index**: The default embedding index that clusters similar vectors to speed up searches
- **Clustered Quantized Index**: Stores a binary quantized representation of embeddings to decrease storage requirements and increase search speed, with a slight accuracy tradeoff

```python
# Creating an embedding column with a quantized index
ds.add_column("embedding", deeplake.types.Embedding(
    768,  # embedding dimension
    index_type=deeplake.types.EmbeddingIndex(deeplake.types.ClusteredQuantized)
))
```

### Text Indexes

For text data, Deep Lake provides two index types:

- **Inverted Index**: Supports keyword lookup with the `CONTAINS` operator
- **BM25 Index**: Implements the BM25 ranking algorithm for semantic search

```python
# Creating a text column with BM25 index
ds.add_column("text", deeplake.types.Text(index_type=deeplake.types.BM25))
```

Sources: [python/deeplake/types.pyi:54-97](). [python/deeplake/types.pyi:163-207](). [python/deeplake/types.pyi:473-506]().

## Using TQL in Deep Lake

TQL is mainly accessed through two functions:

### Synchronous Querying

The `deeplake.query()` function executes TQL queries synchronously:

```python
results = deeplake.query('''
    SELECT * FROM "s3://embeddings" 
    ORDER BY COSINE_SIMILARITY(vector, ARRAY[0.1, 0.2, 0.3]) DESC 
    LIMIT 100
''')

# Use results in ML pipeline
dataloader = results.pytorch()
```

### Asynchronous Querying

For improved performance with large datasets, `deeplake.query_async()` executes queries asynchronously:

```python
# Run query without blocking
future = deeplake.query_async('''
    SELECT * FROM "s3://images"
    ORDER BY COSINE_SIMILARITY(embedding, ARRAY[0.1, 0.2, 0.3]) DESC
''')

# Do other work while query runs
prepare_training()

# Get results when needed
results = future.result()
```

TQL async queries can also be used with Python's async/await syntax:

```python
async def search_similar():
    results = await deeplake.query_async('''
        SELECT * FROM "s3://images"
        ORDER BY COSINE_SIMILARITY(embedding, ARRAY[0.1, 0.2, 0.3]) DESC
        LIMIT 100
    ''')
    return results
```

Sources: [python/deeplake/__init__.pyi:543-735]().

## Query Results: DatasetView

TQL queries return a `DatasetView` object, which is a read-only, filtered view of a dataset that can be:

1. Used directly in ML training
2. Further filtered with additional queries
3. Converted to PyTorch/TensorFlow dataloaders
4. Materialized into a new dataset

```python
# Get query results
results = deeplake.query("SELECT * WHERE label = 'cat'")

# Convert to PyTorch dataloader
dataloader = results.pytorch(transform=transform_fn)

# Convert to TensorFlow dataset
tf_dataset = results.tensorflow()
```

Sources: [python/deeplake/__init__.pyi:572-578](). [python/deeplake/_torch.py:11-29](). [python/deeplake/_tensorflow.py:26-44]().

## Extending TQL with Custom Functions

TQL can be extended with custom Python functions through the `register_function` API. For more details, see page [5.2](#5.2).

Basic usage:

```python
import numpy as np
import deeplake

def custom_similarity(vec1, vec2):
    # Custom implementation
    return np.sum(vec1 * vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

# Register the function with TQL
deeplake.tql.register_function(custom_similarity)

# Use in a query
results = deeplake.query('''
    SELECT * FROM "s3://my-dataset" 
    ORDER BY custom_similarity(embedding, ARRAY[0.1, 0.2, 0.3]) DESC
''')
```

Sources: [python/deeplake/tql.pyi:13-37]().

## Summary

Tensor Query Language (TQL) provides a powerful, SQL-like interface for searching, filtering, and retrieving data from Deep Lake datasets. It combines familiar SQL syntax with specialized ML capabilities like vector similarity search and semantic text search, making it ideal for AI and ML workflows. TQL queries can be executed both synchronously and asynchronously, with results that integrate seamlessly with PyTorch and TensorFlow training pipelines.

---

