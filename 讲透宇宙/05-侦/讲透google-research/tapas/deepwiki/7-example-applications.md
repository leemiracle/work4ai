<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tapas · page 7 Example Applications · fetched 2026-11-24 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOT.md](DOT.md)
- [notebooks/retrieval_predictions.ipynb](notebooks/retrieval_predictions.ipynb)
- [notebooks/sqa_predictions.ipynb](notebooks/sqa_predictions.ipynb)
- [notebooks/tabfact_predictions.ipynb](notebooks/tabfact_predictions.ipynb)
- [notebooks/wtq_predictions.ipynb](notebooks/wtq_predictions.ipynb)

</details>



This page provides practical examples of using the TAPAS framework to solve table understanding tasks. It demonstrates how to use pre-trained TAPAS models for question answering over tables, fact verification, and table retrieval through ready-to-use Jupyter notebooks.

For information about the core architecture of TAPAS, see [Core Architecture](#2). For details on specialized systems built on top of TAPAS, see [Specialized Systems](#6).

## Overview of Example Applications

TAPAS provides several example applications in the form of Jupyter notebooks that demonstrate how to use pre-trained models for different table understanding tasks:

1. **Question Answering Applications**:
   - Sequential Question Answering (SQA)
   - WikiTableQuestions (WTQ)
   - Table Fact Verification (TabFact)

2. **Table Retrieval Applications**:
   - Dense Table Retriever (retrieving relevant tables for a query)
   - End-to-end Question Answering with Table Retrieval

```mermaid
graph TD
    subgraph "Example Application Workflow"
        A["Load Pre-trained Model"] --> B["Prepare Table and Questions"]
        B --> C["Convert to TF Examples"]
        C --> D["Run Prediction"]
        D --> E["Process and Display Results"]
    end
```

Sources: [notebooks/sqa_predictions.ipynb](), [notebooks/wtq_predictions.ipynb](), [notebooks/tabfact_predictions.ipynb]()

## Running Example Notebooks

All example notebooks follow a similar pattern:

1. Install the TAPAS package
2. Download pre-trained model checkpoints
3. Prepare tables and queries
4. Convert to TensorFlow examples
5. Run prediction
6. Process and display results

The examples can be run directly in Google Colab by clicking the "Open in Colab" button at the top of each notebook.

```mermaid
graph LR
    subgraph "Code Entity to Notebook Mapping"
        TapasClassifier["TAPAS Classifier Model"] --> SQA["sqa_predictions.ipynb"]
        TapasClassifier --> WTQ["wtq_predictions.ipynb"]
        TapasClassifier --> TabFact["tabfact_predictions.ipynb"]
        
        TableRetriever["Dense Table Retriever"] --> Retrieval["retrieval_predictions.ipynb"]
        ReaderModel["TAPAS Reader Model"] --> Retrieval
        
        TFExampleUtils["tf_example_utils.py"] --> SQA
        TFExampleUtils --> WTQ
        TFExampleUtils --> TabFact
        TFExampleUtils --> Retrieval
        
        PredictionUtils["prediction_utils.py"] --> SQA
        PredictionUtils --> WTQ
        PredictionUtils --> TabFact
        PredictionUtils --> Retrieval
    end
```

Sources: [notebooks/sqa_predictions.ipynb](), [notebooks/wtq_predictions.ipynb](), [notebooks/tabfact_predictions.ipynb](), [notebooks/retrieval_predictions.ipynb]()

## Question Answering Applications

### Sequential Question Answering (SQA)

The SQA example demonstrates how to use TAPAS for answering sequential questions about a table, where follow-up questions may refer to previous questions and answers.

#### Example Usage

The notebook loads a TAPAS model fine-tuned on the SQA dataset and uses it to answer questions about a Formula 1 race results table:

```
Initial Question: "what were the drivers names?"
Follow-up: "of these, which points did patrick carpentier and bruno junqueira score?"
Follow-up: "who scored higher?"
```

The model selects the relevant cells from the table to answer each question, handling the context from previous questions.

#### Key Components

1. Model loading: Downloads a pre-trained checkpoint from Google Storage
2. Data conversion: Converts tables and questions to the format required by TAPAS
3. Prediction: Runs the model to select cells that answer the question
4. Result visualization: Displays the table with highlighted answers

```python
def predict(table_data, queries):
  table = [list(map(lambda s: s.strip(), row.split("|"))) 
           for row in table_data.split("\n") if row.strip()]
  examples = convert_interactions_to_examples([(table, queries)])
  # ... run prediction ...
  # ... process results ...
  return all_coordinates
```

Sources: [notebooks/sqa_predictions.ipynb:228-306]()

### WikiTableQuestions (WTQ)

The WTQ example shows how to use TAPAS for answering complex questions that may require aggregation operations over table cells.

#### Example Usage

The notebook demonstrates answering questions that require different types of reasoning:

```
Question: "Who are the drivers with 87 laps?"
Question: "Sum of laps for team Walker Racing?"
Question: "Average grid for the drivers with less than 80 laps?"
```

The model can select cells and perform aggregation operations (SUM, AVERAGE, COUNT) to answer these questions.

#### Key Components

The WTQ example uses a more advanced model that includes aggregation capabilities:

```python
def aggregation_to_string(index):
  if index == 0:
    return "NONE"
  if index == 1:
    return "SUM"
  if index == 2:
    return "AVERAGE"
  if index == 3:
    return "COUNT"
  raise ValueError(f"Unknown index: {index}")
```

Sources: [notebooks/wtq_predictions.ipynb:274-283]()

### Table Fact Verification (TabFact)

The TabFact example demonstrates how to use TAPAS for verifying whether statements about a table are supported or refuted by the table content.

#### Example Usage

The notebook shows how to verify statements about a table:

```
Statement: "The most frequently occurring number of events is 4"
Statement: "The most frequently occurring number of events is 3"
```

The model classifies each statement as either SUPPORTS or REFUTES based on the table content.

#### Key Components

The TabFact example uses a classifier that predicts whether a statement is supported by the table:

```python
supported = int(row["pred_cls"])
score = float(row["logits_cls"])
if supported:
  print("> SUPPORTS:", queries[position])
else:
  print("> REFUTES:", queries[position])
```

Sources: [notebooks/tabfact_predictions.ipynb:301-309]()

## Table Retrieval Applications

### Dense Table Retriever

The table retrieval example demonstrates an end-to-end pipeline for retrieving relevant tables for a query and then answering questions using those tables.

```mermaid
flowchart LR
    subgraph "TAPAS Table Retrieval Pipeline"
        Query["Query Input"] --> DualEncoder["Dual Encoder\ntapas_retriever"]
        Tables["Table Corpus"] --> DualEncoder
        DualEncoder --> Embeddings["Query & Table\nEmbeddings"]
        Embeddings --> NearestNeighbors["Nearest Neighbors\nSearch"]
        NearestNeighbors --> RelevantTables["Relevant Tables"]
        RelevantTables --> ReaderModel["Reader Model\ntapas_reader"]
        Query --> ReaderModel
        ReaderModel --> Answer["Final Answer"]
    end
```

Sources: [notebooks/retrieval_predictions.ipynb]()

#### Example Usage

The notebook shows a complete pipeline:

1. First, it encodes a question using the retriever model
2. It finds the most relevant tables in a corpus using similarity search
3. Then it uses the reader model to extract answers from these tables

```python
# Example query processing
def predict():
  # ... prediction code ...
  print("query >", query_text)
  print("            > table id: ", table_id)
  print("            > table prediction score: ", row["logits_cls"])
  # ... display answers ...
```

Sources: [notebooks/retrieval_predictions.ipynb:274-311]()

#### Key Components

1. **Dual Encoder**: Uses embeddings to represent queries and tables in the same space
2. **Nearest Neighbors Search**: Finds tables most similar to the query
3. **Reader Model**: Extracts answers from the retrieved tables

```python
def get_nearest_neighbors(num_neighbors):
  queries_pred = eval_table_retriever_utils.read_queries("results/nq_retrieval/model/queries/predict_results_0.tsv")
  tables = eval_table_retriever_utils.read_tables("results/nq_retrieval/model/tables.tsv", make_tables_unique=False)
  index = eval_table_retriever_utils.build_table_index(tables)
  similarities, neighbors = eval_table_retriever_utils._retrieve(queries_pred, index)
  # ... processing results ...
  return selected_tables
```

Sources: [notebooks/retrieval_predictions.ipynb:231-246]()

## Using DoT with Example Applications

The Double Transformer (DoT) is an efficient variant of TAPAS designed for faster processing of tables. It can be used with the same example applications but offers improved speed.

### DoT Architecture for Table Tasks

DoT uses a two-stage approach:
1. A pruning transformer that selects the most relevant 256 tokens
2. A task-specific transformer that processes these tokens to solve the task

```mermaid
flowchart LR
    subgraph "DoT Architecture"
        Input["Input Table\n(1024 tokens)"] --> PruningTransformer["Pruning Transformer\n(Small/Medium)"]
        PruningTransformer --> Selection["Token Selection\n(256 tokens)"]
        Selection --> TaskTransformer["Task Transformer\n(Large)"]
        TaskTransformer --> Output["Task Output\n(Answer/Classification)"]
    end
```

Sources: [DOT.md]()

### Available DoT Models

DoT can be used for the same tasks as standard TAPAS models with significant speed improvements:

| Task     | Model                    | Speed (NPE/s) |
|----------|--------------------------|---------------|
| WikiSQL  | HEM-1024->DoT(s-256->l)  | 1250          |
| TabFact  | HEM-1024->DoT(s-256->l)  | 1300          |
| WikiTQ   | CC-1024->C-DoT(m-256->l) | 950           |

Sources: [DOT.md:9-14]()

To use DoT with the example applications, you would follow the same workflow but use the DoT checkpoint instead of the standard TAPAS checkpoint.

## Conclusion

The example applications demonstrate the capabilities of TAPAS for various table understanding tasks. The Jupyter notebooks provide a convenient way to get started with these applications, allowing users to quickly see how TAPAS works on real-world examples.

For more detailed information about specific tasks or components, refer to the corresponding wiki pages such as [Task Execution System](#4) and [Training and Optimization](#5).

---

