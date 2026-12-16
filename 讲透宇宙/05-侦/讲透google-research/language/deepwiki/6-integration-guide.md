<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/language · page 6 Integration Guide · fetched 2026-11-24 -->

# Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/canine/config_utils.py](language/canine/config_utils.py)
- [language/canine/local_attention.py](language/canine/local_attention.py)
- [language/canine/modeling.py](language/canine/modeling.py)
- [language/canine/modeling_test.py](language/canine/modeling_test.py)
- [language/canine/special_codepoints.py](language/canine/special_codepoints.py)
- [language/canine/tensor_contracts.py](language/canine/tensor_contracts.py)
- [language/canine/tensor_contracts_test.py](language/canine/tensor_contracts_test.py)
- [language/canine/tydiqa/char_splitter.py](language/canine/tydiqa/char_splitter.py)
- [language/canine/tydiqa/data.py](language/canine/tydiqa/data.py)
- [language/canine/tydiqa/preproc.py](language/canine/tydiqa/preproc.py)
- [language/canine/tydiqa/preproc_test.py](language/canine/tydiqa/preproc_test.py)
- [language/mentionmemory/README.md](language/mentionmemory/README.md)
- [language/mentionmemory/encoders/readtwice_encoder_test.py](language/mentionmemory/encoders/readtwice_encoder_test.py)
- [language/mentionmemory/modules/entity_attention_layer_test.py](language/mentionmemory/modules/entity_attention_layer_test.py)
- [language/mentionmemory/modules/mention_losses.py](language/mentionmemory/modules/mention_losses.py)
- [language/mentionmemory/modules/retrieval_update_layers_test.py](language/mentionmemory/modules/retrieval_update_layers_test.py)
- [language/mentionmemory/tasks/mention_based_entity_qa_task.py](language/mentionmemory/tasks/mention_based_entity_qa_task.py)
- [language/mentionmemory/tasks/mention_based_entity_qa_task_test.py](language/mentionmemory/tasks/mention_based_entity_qa_task_test.py)
- [language/mentionmemory/tasks/mention_memory_task.py](language/mentionmemory/tasks/mention_memory_task.py)
- [language/mentionmemory/tasks/mention_memory_task_test.py](language/mentionmemory/tasks/mention_memory_task_test.py)
- [language/mentionmemory/tasks/readtwice_task.py](language/mentionmemory/tasks/readtwice_task.py)
- [language/mentionmemory/tasks/relation_classifier_task.py](language/mentionmemory/tasks/relation_classifier_task.py)
- [language/mentionmemory/tasks/text_classifier.py](language/mentionmemory/tasks/text_classifier.py)
- [language/mentionmemory/utils/jax_utils.py](language/mentionmemory/utils/jax_utils.py)
- [language/mentionmemory/utils/mention_utils.py](language/mentionmemory/utils/mention_utils.py)
- [language/mentionmemory/utils/metric_utils.py](language/mentionmemory/utils/metric_utils.py)
- [language/nql/nql/__init__.py](language/nql/nql/__init__.py)
- [language/nql/nql/symbol.py](language/nql/nql/symbol.py)
- [language/orqa/requirements.txt](language/orqa/requirements.txt)
- [language/qresp/README.md](language/qresp/README.md)
- [language/search_agents/muzero/agent_lib.py](language/search_agents/muzero/agent_lib.py)
- [language/search_agents/muzero/env.py](language/search_agents/muzero/env.py)
- [language/search_agents/muzero/muzero_main.py](language/search_agents/muzero/muzero_main.py)
- [language/search_agents/muzero/transformer_encoder.py](language/search_agents/muzero/transformer_encoder.py)
- [language/xsp/data_preprocessing/abstract_sql_converters.py](language/xsp/data_preprocessing/abstract_sql_converters.py)
- [language/xsp/data_preprocessing/convert_to_examples.py](language/xsp/data_preprocessing/convert_to_examples.py)
- [language/xsp/data_preprocessing/spider_preprocessing.py](language/xsp/data_preprocessing/spider_preprocessing.py)
- [language/xsp/data_preprocessing/sql_parsing.py](language/xsp/data_preprocessing/sql_parsing.py)
- [language/xsp/data_preprocessing/wikisql_preprocessing.py](language/xsp/data_preprocessing/wikisql_preprocessing.py)

</details>



This guide provides comprehensive instructions for integrating different components of the language repository. It explains how to effectively combine core language models like CANINE and MentionMemory with task-specific systems like XSP and NQL, as well as how to leverage shared utilities for metrics, data processing, and memory management.

For information about individual components, please refer to their respective documentation pages:
- For core language models, see [Core Language Models](#2)
- For task-specific systems, see [Data Processing and Task-Specific Systems](#4)
- For utility frameworks, see [Frameworks and Utilities](#5)

## System Architecture Overview

Before diving into integration details, let's understand the high-level architecture of the language repository and how components relate to each other.

```mermaid
flowchart TD
    subgraph "Core Models"
        CANINE["CANINE<br/>Character-level Model"]
        MentionMemory["MentionMemory<br/>Entity Memory"]
    end
    
    subgraph "Task Systems"
        EntityQA["Entity QA Task"]
        XSP["XSP (NL to SQL)"]
        NQL["Neural Query Language"]
    end
    
    subgraph "Utility Systems"
        Metrics["Metric Utilities"]
        DataProcess["Data Processing"]
        Memory["Memory Management"]
    end
    
    CANINE --> EntityQA
    MentionMemory --> EntityQA
    CANINE --> XSP
    MentionMemory --> NQL
    
    Metrics --> EntityQA
    Metrics --> XSP
    DataProcess --> XSP
    Memory --> MentionMemory
```

Sources: [language/canine/modeling.py](https://github.com/google-research/language/blob/master/language/canine/modeling.py), [language/mentionmemory/tasks/mention_memory_task.py](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task.py), [language/xsp/data_preprocessing/abstract_sql_converters.py](https://github.com/google-research/language/blob/master/language/xsp/data_preprocessing/abstract_sql_converters.py), [language/nql/nql/__init__.py](https://github.com/google-research/language/blob/master/language/nql/nql/__init__.py)

## Integration Patterns

The language repository uses several consistent patterns that facilitate component integration.

### Model-Task Integration

The primary integration pattern used in this repository is a task-based architecture where tasks are registered with a registry and bound to specific model classes.

```mermaid
classDiagram
    class BaseTask {
        +build_model(model_config)
        +make_loss_fn(config)
        +make_preprocess_fn(config)
        +make_collater_fn(config)
        +dummy_input(config)
    }
    
    class MentionMemoryTask {
        +model_class: MentionMemoryModel
        +encoder_name: "mention_memory"
        +build_model(model_config)
        +make_loss_fn(config)
    }
    
    class MentionBasedEntityQATask {
        +model_class: MentionMemoryQAModel
        +encoder_name: "mention_memory" 
        +make_loss_fn(config)
    }
    
    class RelationClassifierTask {
        +model_class: RelationClassifierModel
        +build_model(model_config)
        +make_loss_fn(config)
    }
    
    BaseTask <|-- MentionMemoryTask
    BaseTask <|-- MentionBasedEntityQATask
    BaseTask <|-- RelationClassifierTask
```

Sources: [language/mentionmemory/tasks/mention_memory_task.py:69-70](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task.py#L69), [language/mentionmemory/tasks/mention_based_entity_qa_task.py:85-86](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_based_entity_qa_task.py#L85), [language/mentionmemory/tasks/relation_classifier_task.py:106-107](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/relation_classifier_task.py#L106)

### Data Flow Integration

Components communicate by passing standardized data structures such as dictionary-based batches, ml_collections configs, and tensors with consistent shapes.

```mermaid
flowchart TD
    Input["Input Data"]
    PreprocessFn["make_preprocess_fn()"]
    CollaterFn["make_collater_fn()"]
    Model["model(batch, deterministic)"]
    LossFn["make_loss_fn()"]
    PostprocessFn["make_output_postprocess_fn()"]
    Output["Output Data"]

    Input --> PreprocessFn
    PreprocessFn --> CollaterFn
    CollaterFn --> Model
    Model --> LossFn
    LossFn --> PostprocessFn
    PostprocessFn --> Output
```

Sources: [language/mentionmemory/tasks/mention_memory_task_test.py:148-153](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task_test.py#L148), [language/mentionmemory/tasks/text_classifier.py:151-159](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/text_classifier.py#L151)

## Integrating with CANINE

CANINE is a character-level language model that can be used as a foundation for text processing tasks without requiring tokenization.

### Basic CANINE Integration

To integrate with CANINE, follow these steps:

1. Create a configuration:
```python
config = modeling.CanineModelConfig(
    hidden_size=768,
    num_hidden_layers=12,
    num_attention_heads=12,
    intermediate_size=3072,
    downsampling_rate=4)
```

2. Initialize the model:
```python
model = modeling.CanineModel(
    config=config,
    atom_input_ids=input_ids,        # Character IDs [batch, seq_len]
    atom_input_mask=input_mask,      # Mask [batch, seq_len]
    atom_segment_ids=segment_ids,    # Segment IDs [batch, seq_len]
    is_training=is_training)
```

3. Get outputs for downstream tasks:
```python
sequence_output = model.get_sequence_output()  # [batch, seq_len, hidden_size]
pooled_output = model.get_pooled_output()      # [batch, hidden_size]
```

Sources: [language/canine/modeling.py:77-111](https://github.com/google-research/language/blob/master/language/canine/modeling.py#L77), [language/canine/modeling.py:613-623](https://github.com/google-research/language/blob/master/language/canine/modeling.py#L613)

### Handling Character-Level Outputs

Unlike token-based models, CANINE outputs are at the character level. For tasks that require token-level processing:

```python
# 1. Get character-level encodings
char_encodings = model.get_sequence_output()

# 2. Map character positions to token positions
# (assuming token_ranges contains start/end positions for each token)
token_encodings = []
for batch_idx, sample_ranges in enumerate(token_ranges):
    sample_encodings = []
    for start, end in sample_ranges:
        # Pool character encodings for each token
        token_encoding = char_encodings[batch_idx, start:end, :].mean(axis=0)
        sample_encodings.append(token_encoding)
    token_encodings.append(sample_encodings)
```

Sources: [language/canine/modeling.py:344-368](https://github.com/google-research/language/blob/master/language/canine/modeling.py#L344)

## Integrating with MentionMemory

MentionMemory is an entity-aware memory system that maintains representations of entity mentions and supports entity retrieval operations.

### Memory System Structure

```mermaid
flowchart LR
    subgraph "MentionMemory System"
        InputText["Input Text with<br>Mention Boundaries"]
        MentionExtract["Mention Extraction"]
        MemoryBank["Memory Bank<br>(Entity Mentions)"]
        MemoryRetrieval["Memory Retrieval"]
        EntityRepresentations["Enhanced Entity<br>Representations"]
        
        InputText --> MentionExtract
        MentionExtract --> MemoryRetrieval
        MemoryBank --> MemoryRetrieval
        MemoryRetrieval --> EntityRepresentations
    end
```

Sources: [language/mentionmemory/tasks/mention_memory_task.py](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task.py)

### Basic MentionMemory Integration

To integrate with MentionMemory:

1. Define the encoder configuration:
```python
encoder_config = {
    'dtype': 'float32',
    'vocab_size': 30522,
    'memory_key_dim': 64,
    'memory_value_dim': 64,
    'separate_memory_values': False,
    'memory_update_type': 'additive',
    'memory_update_config': {},
    'same_passage_memory_policy': 'disallow',
    'k_top_device': 10,
    'k_top_post_selection': None,
    'rows': 512,
    'splits': 8,
    'max_length': 512,
    'max_positions': 512,
    'hidden_size': 768,
    'intermediate_dim': 3072,
    'num_attention_heads': 12,
    'num_initial_layers': 1,
    'num_final_layers': 1,
    'dropout_rate': 0.1
}
```

2. Create a model configuration:
```python
model_config = {
    'encoder_config': encoder_config
}
config = ml_collections.FrozenConfigDict({'model_config': model_config})
```

3. Initialize the model and memory tables:
```python
# Create empty memory tables
memory_keys = np.random.normal(scale=0.02, size=[rows, table_size // rows, memory_key_dim])
memory_values = memory_keys.reshape(-1, memory_key_dim)
memory_identifiers = np.arange(table_size)
memory_entity_ids = memory_identifiers

# Initialize the model
model = MentionMemoryTask.build_model(config)
variables = model.init(rng, dummy_input)

# Add memory tables to the model constants
variables['constants'] = {
    'encoder': {
        'memory_keys': memory_keys,
        'memory_values': memory_values,
        'memory_identifiers': memory_identifiers,
        'memory_entity_ids': memory_entity_ids
    }
}
```

4. Use the model for entity-aware tasks:
```python
# Run forward pass
outputs, loss_helpers, logging_helpers = model.apply(
    variables, batch, deterministic=False, rngs={'dropout': dropout_rng})

# Access entity-related outputs
memory_attention_weights = loss_helpers['memory_attention_weights']
top_entity_ids = loss_helpers['top_entity_ids']
```

Sources: [language/mentionmemory/tasks/mention_memory_task_test.py:137-190](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task_test.py#L137)

## Integrating Task-Specific Systems

### Entity QA Task Integration

For entity-based question answering using MentionMemory:

1. Register a QA task that uses MentionMemory:
```python
@task_registry.register_task('mention_based_entity_qa')
class MentionBasedEntityQATask(entity_qa_task.EntityQATask):
    model_class = MentionMemoryQAModel
    encoder_name = 'mention_memory'
```

2. Define a task-specific loss function:
```python
@classmethod
def make_loss_fn(cls, config):
    def loss_fn(model_config, model_params, model_vars, batch, deterministic, dropout_rng=None):
        variable_dict = {'params': model_params}
        variable_dict.update(model_vars)
        loss_helpers, _ = cls.build_model(model_config).apply(
            variable_dict, batch, deterministic=deterministic, rngs=dropout_rng)
        
        # Extract entity-related information
        qa_attention_weights = loss_helpers['final_memory_attention_weights']
        qa_memory_entity_ids = loss_helpers['final_top_entity_ids']
        qa_entity_ids = batch['mention_target_ids']
        qa_weights = batch['mention_target_weights']
        
        # Compute loss and metrics
        loss, correct_entity_avg_prob, loss_denom = metric_utils.compute_loss_and_prob_from_probs_with_duplicates(
            qa_attention_weights, qa_memory_entity_ids, qa_entity_ids, qa_weights)
        
        # Generate predictions
        predictions_max = get_predictions_max(qa_attention_weights, qa_memory_entity_ids, qa_weights)
        predictions_sum = get_predictions_sum(qa_attention_weights, qa_memory_entity_ids, qa_weights, 
                                            config.entity_vocab_size)
        
        # Compute metrics
        metrics = {
            'agg': {
                'loss': loss,
                'correct_entity_avg_prob': correct_entity_avg_prob,
                'acc_max': acc_max,
                'acc_sum': acc_sum,
                'denominator': loss_denom,
            }
        }
        
        return loss, metrics, auxiliary_output
    
    return loss_fn
```

Sources: [language/mentionmemory/tasks/mention_based_entity_qa_task.py:85-173](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_based_entity_qa_task.py#L85)

### XSP (NL-to-SQL) Integration

To integrate with XSP for natural language to SQL conversion:

1. Convert natural language to examples:
```python
def convert_to_nl_sql_example(utterance, schema, tokenizer):
    example = NLToSQLExample()
    
    # Populate utterance information
    example = populate_utterance(example, utterance, schema, tokenizer)
    
    # Convert database schema
    table_schemas = abstract_sql_converters.spider_db_to_table_tuples(schema)
    foreign_keys = abstract_sql_converters.spider_db_to_foreign_key_tuples(schema)
    
    # Parse SQL (for training examples)
    if sql_query:
        sql_spans = abstract_sql.parse_sql_to_spans(sql_query)
        abstract_sql_converters.populate_example_from_sql_spans(
            sql_spans, example, anonymize_values=True)
    
    return example
```

2. Process database schemas:
```python
def process_db_schema(db_file):
    with open(db_file) as f:
        db_json = json.load(f)
    
    table_schemas = abstract_sql_converters.spider_db_to_table_tuples(db_json)
    foreign_keys = abstract_sql_converters.spider_db_to_foreign_key_tuples(db_json)
    
    return {
        'table_schemas': table_schemas,
        'foreign_keys': foreign_keys
    }
```

Sources: [language/xsp/data_preprocessing/abstract_sql_converters.py:166-197](https://github.com/google-research/language/blob/master/language/xsp/data_preprocessing/abstract_sql_converters.py#L166), [language/xsp/data_preprocessing/wikisql_preprocessing.py:55-121](https://github.com/google-research/language/blob/master/language/xsp/data_preprocessing/wikisql_preprocessing.py#L55)

### NQL (Neural Query Language) Integration

For integrating with NQL for structured knowledge graph queries:

1. Set up an NQL context:
```python
# Create a context
context = nql.NeuralQueryContext()

# Declare entity types
context.declare_entity_type('person', max_id=10000)
context.declare_entity_type('movie', max_id=50000)

# Declare relations
context.declare_relation('acted_in', 'person', 'movie', 
                        matrix=person_movie_matrix)
context.declare_relation('directed', 'person', 'movie',
                        matrix=director_movie_matrix)
```

2. Define and execute neural queries:
```python
# Create neural query expressions
actor = context.one('Tom_Hanks', 'person')
movies = actor.follow('acted_in')
directors = movies.follow('directed', inverted=-1).filter(lambda x: x != 'Tom_Hanks')

# Execute the query
results = directors.eval(as_dicts=True)
```

Sources: [language/nql/nql/__init__.py:112-557](https://github.com/google-research/language/blob/master/language/nql/nql/__init__.py#L112)

## Utility Integration

### Metrics Utilities

The repository provides common utilities for computing losses and metrics:

```python
# Compute weighted cross-entropy loss
loss, denom = metric_utils.compute_weighted_cross_entropy(
    logits, target_ids, weights)

# Compute weighted accuracy
acc, denom = metric_utils.compute_weighted_accuracy(
    logits, target_ids, weights)

# Compute precision, recall metrics
tp, fp, fn = metric_utils.compute_tp_fp_fn_weighted(
    predictions, labels, weights, ignore_class)
```

Sources: [language/mentionmemory/utils/metric_utils.py:28-62](https://github.com/google-research/language/blob/master/language/mentionmemory/utils/metric_utils.py#L28), [language/mentionmemory/utils/metric_utils.py:65-83](https://github.com/google-research/language/blob/master/language/mentionmemory/utils/metric_utils.py#L65)

### Mention Utilities

For mention processing and operations:

```python
# Compare all mentions to each other
same_ids = mention_utils.all_compare(mention_ids1, mention_ids2)

# Sum values by batch position
sum_per_batch = mention_utils.sum_by_batch_position(
    mention_batch_positions, values, batch_size)

# Get globally consistent batch positions
local_positions, global_positions = mention_utils.get_globally_consistent_batch_positions(
    mention_batch_positions, batch_size)
```

Sources: [language/mentionmemory/utils/mention_utils.py:24-35](https://github.com/google-research/language/blob/master/language/mentionmemory/utils/mention_utils.py#L24), [language/mentionmemory/utils/mention_utils.py:58-91](https://github.com/google-research/language/blob/master/language/mentionmemory/utils/mention_utils.py#L58)

### Jax Utilities

For JAX-specific operations:

```python
# Slice an array based on indices
sliced_array = jax_utils.matmul_slice(array, indices)

# Add values to specific indices in an array
updated_array = jax_utils.matmul_index_add(array, indices, values)
```

Sources: [language/mentionmemory/utils/jax_utils.py:27-59](https://github.com/google-research/language/blob/master/language/mentionmemory/utils/jax_utils.py#L27)

## Best Practices for Integration

### Configuration Management

Standardize configuration using ml_collections:

```python
def create_config():
    config = ml_collections.ConfigDict()
    
    # Model configuration
    config.model_config = ml_collections.ConfigDict()
    config.model_config.encoder_config = ml_collections.ConfigDict({
        'vocab_size': 30522,
        'hidden_size': 768,
        'num_attention_heads': 12,
        # ...other encoder parameters
    })
    
    # Task configuration
    config.seed = 42
    config.per_device_batch_size = 32
    config.learning_rate = 1e-4
    config.max_mentions = 100
    config.max_mention_targets = 10
    
    return config

# For immutable configs
frozen_config = ml_collections.FrozenConfigDict(create_config())
```

Sources: [language/mentionmemory/tasks/mention_memory_task_test.py:145](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task_test.py#L145)

### Component Registration Pattern

Use task registry for discoverability and dynamic loading:

```python
@task_registry.register_task('your_task_name')
class YourTask(BaseTask):
    model_class = YourModel
    encoder_name = 'your_encoder'
    
    @classmethod
    def make_loss_fn(cls, config):
        # Implement task-specific loss function
        pass
    
    @staticmethod
    def make_preprocess_fn(config):
        # Implement preprocessing logic
        pass
```

Sources: [language/mentionmemory/tasks/mention_memory_task.py:69](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task.py#L69), [language/mentionmemory/tasks/text_classifier.py:80](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/text_classifier.py#L80)

### Memory Management

For managing memory in MentionMemory:

```python
# 1. Initialize memory with appropriate dimensions
rows = config.model_config.encoder_config.rows
table_size = 10000
memory_key_dim = config.model_config.encoder_config.memory_key_dim

# 2. Create memory tables with proper sharing across devices
memory_table = np.random.rand(rows, table_size // rows, memory_key_dim)
memory_keys = jax.device_put_replicated(memory_table, devices)

# 3. Add to model constants
variables['constants'] = {
    'encoder': {
        'memory_keys': memory_keys,
        'memory_values': memory_values,
        'memory_identifiers': memory_identifiers,
        'memory_entity_ids': memory_entity_ids,
    }
}
```

Sources: [language/mentionmemory/tasks/mention_memory_task_test.py:159-170](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task_test.py#L159)

### Testing Integration

Test integration points thoroughly:

```python
def test_integration():
    # 1. Create a small test configuration
    config = ml_collections.FrozenConfigDict({...})
    
    # 2. Initialize model and components
    model = YourTask.build_model(config.model_config)
    preprocessor = YourTask.make_preprocess_fn(config)
    collater = YourTask.make_collater_fn(config)
    loss_fn = YourTask.make_loss_fn(config)
    
    # 3. Create test inputs
    test_examples = [create_test_example() for _ in range(batch_size)]
    processed_examples = [preprocessor(ex) for ex in test_examples]
    batch = collater(stack(processed_examples))
    
    # 4. Run model and verify outputs
    outputs = model(batch, deterministic=True)
    loss, metrics, auxiliary = loss_fn(config.model_config, params, vars, batch, True)
    
    # 5. Check shapes and values
    assert outputs['logits'].shape == expected_shape
    assert metrics['agg']['loss'] >= 0
```

Sources: [language/mentionmemory/tasks/mention_memory_task_test.py:292-304](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task_test.py#L292)

## Complete Integration Example

Here's an end-to-end example showing how to integrate multiple components:

```mermaid
flowchart TD
    Input["Input: Text with Entity Mentions"]
    Preprocess["Preprocess: Extract Mentions"]
    Encoder["Encoder: MentionMemory"]
    EntityQA["Task: Entity QA"]
    RelationTask["Task: Relation Classification"]
    Output["Output: Entity Predictions"]
    
    Input --> Preprocess
    Preprocess --> Encoder
    Encoder --> EntityQA
    Encoder --> RelationTask
    EntityQA --> Output
    
    subgraph "Memory Integration"
        MemoryKeys["Memory Keys"]
        MemoryValues["Memory Values"]
        MemoryIds["Memory Entity IDs"]
        
        MemoryKeys --> Encoder
        MemoryValues --> Encoder
        MemoryIds --> Encoder
    end
    
    subgraph "Utility Integration"
        MetricUtils["Metric Utilities"]
        MentionUtils["Mention Utilities"]
        
        MetricUtils --> EntityQA
        MentionUtils --> Preprocess
    end
```

Sources: [language/mentionmemory/tasks/mention_memory_task.py](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_memory_task.py), [language/mentionmemory/tasks/mention_based_entity_qa_task.py](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/mention_based_entity_qa_task.py), [language/mentionmemory/tasks/relation_classifier_task.py](https://github.com/google-research/language/blob/master/language/mentionmemory/tasks/relation_classifier_task.py)

By following these integration patterns and best practices, you can effectively combine different components of the language repository to build complex language processing systems tailored to your specific needs.