<!-- source: DeepWiki mcp.deepwiki.com · repo fchollet/deep-learning-with-python-notebooks · page 4 Sequence Processing · fetched 2026-11-19 -->

# Sequence Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter10_dl-for-timeseries.ipynb](chapter10_dl-for-timeseries.ipynb)
- [chapter11_part01_introduction.ipynb](chapter11_part01_introduction.ipynb)
- [chapter11_part02_sequence-models.ipynb](chapter11_part02_sequence-models.ipynb)

</details>



## Purpose and Scope

This document provides a technical overview of sequence processing techniques implemented in the Deep Learning with Python repository. Sequence processing refers to techniques for working with data where the order of elements matters, specifically time series and text data. The document covers data preparation, model architectures, and training methodologies for sequential data.

For computer vision approaches, see [Computer Vision with Deep Learning](#3), and for generative sequence models, see [Generative Deep Learning](#5).

## Overview of Sequence Data Types

The repository implements two main types of sequence processing:

1. **Time Series Data** - Numerical sequences ordered by time (e.g., temperature readings, sensor data)
2. **Text Data** - Sequences of words or tokens with semantic meaning

Both data types share common processing patterns but require specialized techniques to handle their unique characteristics.

```mermaid
flowchart TD
    subgraph "Sequence Processing Approaches"
        time["Time Series Processing"]
        text["Text Processing"]
    end

    subgraph "Time Series Components"
        ts_prep["Data Preparation"]
        ts_norm["Normalization"]
        ts_window["Window Creation"]
        ts_models["Sequential Models<br>RNN/LSTM/GRU/Conv1D"]
    end

    subgraph "Text Processing Components"
        text_prep["Text Preprocessing"]
        text_token["Tokenization"]
        text_vocab["Vocabulary Creation"]
        text_vector["TextVectorization"]
        text_embed["Word Embeddings"]
        text_models["Sequential Models<br>LSTM/Bidirectional"]
    end

    time --> ts_prep --> ts_norm --> ts_window --> ts_models
    text --> text_prep --> text_token --> text_vocab --> text_vector --> text_embed --> text_models
```

Sources: [chapter10_dl-for-timeseries.ipynb:12-28](), [chapter11_part01_introduction.ipynb:12-35]()

## Time Series Processing

Time series processing focuses on analyzing and predicting sequential numerical data with temporal dependencies.

### Data Preparation

The repository demonstrates time series processing with the Jena Climate dataset, which contains weather measurements recorded every 10 minutes over several years.

#### Loading and Preprocessing

The time series workflow begins with:
1. Loading raw data
2. Parsing into numerical arrays
3. Normalizing values
4. Creating windowed samples

```python
# Data normalization for time series
mean = raw_data[:num_train_samples].mean(axis=0)
raw_data -= mean
std = raw_data[:num_train_samples].std(axis=0)
raw_data /= std
```

Sources: [chapter10_dl-for-timeseries.ipynb:39-204]()

#### Windowing with TensorFlow's Dataset API

The repository uses `keras.utils.timeseries_dataset_from_array` to create windowed samples for training:

```mermaid
flowchart LR
    raw["Raw Time Series"]
    window["Windowed Samples"]
    batch["Dataset Batches"]
    model["Sequence Model"]

    subgraph "Windowing Process"
        direction TB
        inseq["Input Sequence<br>t-n to t-1"]
        target["Target Value<br>at time t+d"]
    end

    raw -->|"sampling_rate,<br>sequence_length"| window
    window -->|"batch_size"| batch
    batch --> model
    
    style inseq fill:#f9f9f9,stroke:#333
    style target fill:#f9f9f9,stroke:#333
```

Key parameters for time series windowing:
- `sampling_rate`: Interval between consecutive time steps
- `sequence_length`: Number of time steps in each input sequence
- `delay`: Prediction horizon (how far ahead to predict)

Sources: [chapter10_dl-for-timeseries.ipynb:213-277]()

### Time Series Model Architectures

The repository implements several architectures for time series forecasting:

| Model Type | Architecture | Features |
|------------|--------------|----------|
| Dense Network | Flattened input → Dense layers | Simple baseline |
| 1D Convolutional | Conv1D → MaxPooling → GlobalAveragePooling | Captures local patterns |
| SimpleRNN | Basic recurrent layer | Memory of past states |
| LSTM | Long Short-Term Memory cells | Better at capturing long-term dependencies |
| GRU | Gated Recurrent Units | Simplified gating mechanism |
| Stacked RNN | Multiple recurrent layers | Hierarchical feature extraction |
| Bidirectional | Forward + backward recurrent layers | Captures context from both directions |

Sources: [chapter10_dl-for-timeseries.ipynb:350-796]()

### Recurrent Neural Networks

Recurrent Neural Networks (RNNs) maintain internal state that gets updated with each element in a sequence, making them ideal for sequential data.

```mermaid
flowchart LR
    subgraph "Simple RNN Cell"
        direction TB
        input["Input x_t"] --> combine
        prev["Previous State h_t-1"] --> combine["Combine<br>tanh(Wx_t + Uh_t-1 + b)"]
        combine --> output["Output h_t"]
        output -.-> prev
    end
    
    subgraph "LSTM Cell"
        direction TB
        i_gate["Input Gate<br>i_t"]
        f_gate["Forget Gate<br>f_t"]
        o_gate["Output Gate<br>o_t"]
        c_tilde["Candidate<br>c̃_t"]
        c_t["Cell State<br>c_t"]
        h_t["Hidden State<br>h_t"]
    end
```

The repository includes a NumPy implementation of a simple RNN to demonstrate the core concept:

```python
# Core RNN computation (simplified)
output_t = np.tanh(np.dot(W, input_t) + np.dot(U, state_t) + b)
state_t = output_t  # Update state for next time step
```

Sources: [chapter10_dl-for-timeseries.ipynb:512-547]()

#### Advanced RNN Techniques

1. **Recurrent Dropout** - Regularization technique specific to recurrent connections
2. **Stacking RNN Layers** - Multiple layers for increased model capacity
3. **Bidirectional Processing** - Process sequences both forward and backward

```python
# Bidirectional LSTM example
inputs = keras.Input(shape=(sequence_length, raw_data.shape[-1]))
x = layers.Bidirectional(layers.LSTM(16))(inputs)
outputs = layers.Dense(1)(x)
```

Sources: [chapter10_dl-for-timeseries.ipynb:654-795]()

## Text Processing

Text processing requires special techniques to transform raw text into numerical formats suitable for deep learning models.

### Preprocessing Pipeline

```mermaid
flowchart LR
    raw["Raw Text"] --> clean["Text Cleaning<br>Standardization"]
    clean --> token["Tokenization<br>Words/Characters"]
    token --> vocab["Vocabulary Building"]
    vocab --> encoding["Integer Encoding"]
    encoding --> vectorize["TextVectorization"]
    vectorize --> ml["Machine Learning Model"]
```

Sources: [chapter11_part01_introduction.ipynb:36-250]()

### Text Standardization and Tokenization

Text standardization typically includes:
- Converting to lowercase
- Removing punctuation
- Handling special characters

Tokenization splits text into meaningful units:
- Words (most common)
- Characters
- Subword units

The repository uses TensorFlow's `TextVectorization` layer to handle these preprocessing steps:

```python
# TextVectorization configuration
text_vectorization = TextVectorization(
    max_tokens=20000,
    output_mode="int",
    output_sequence_length=max_length,
)
text_vectorization.adapt(text_only_train_ds)
```

Sources: [chapter11_part01_introduction.ipynb:83-146](), [chapter11_part02_sequence-models.ipynb:107-134]()

### Text Representation Approaches

The repository demonstrates two main approaches for text representation:

1. **Bag-of-Words (Set-based)** - Text as counts/presence of words, ignoring order
   - Binary encoding (word present/absent)
   - Count-based encoding (frequency of each word)
   - TF-IDF weighting (term frequency-inverse document frequency)

2. **Sequence Models** - Preserves word order for capturing contextual relationships
   - Integer sequences representing tokens
   - Word embeddings to capture semantic relationships

Sources: [chapter11_part01_introduction.ipynb:251-723](), [chapter11_part02_sequence-models.ipynb:18-164]()

### Word Embeddings

Word embeddings are dense vector representations of words that capture semantic relationships.

```mermaid
flowchart LR
    tokens["Integer Tokens<br>[4, 20, 63, 8]"] --> embed["Embedding Layer<br>Lookup Table"]
    embed --> vectors["Word Vectors<br>[4×256] Matrix"]
    
    subgraph "Embedding Space"
        direction TB
        word1["'king'"]
        word2["'queen'"]
        word3["'man'"]
        word4["'woman'"]
    end
    
    vectors --> rnn["RNN/LSTM Layer"]
```

The repository implements word embeddings in two ways:

1. **Learned embeddings** - Trained from scratch during model training
   ```python
   # Embedding layer with learned weights
   embedded = layers.Embedding(
       input_dim=max_tokens, 
       output_dim=256
   )(inputs)
   ```

2. **Pre-trained embeddings** - Using GloVe embeddings for transfer learning
   ```python
   # Using pre-trained GloVe embeddings
   embedding_layer = layers.Embedding(
       max_tokens,
       embedding_dim,
       embeddings_initializer=keras.initializers.Constant(embedding_matrix),
       trainable=False,
       mask_zero=True,
   )
   ```

Sources: [chapter11_part02_sequence-models.ipynb:198-229](), [chapter11_part02_sequence-models.ipynb:320-410]()

### Padding and Masking

Sequence models require inputs of uniform length, which is handled through:

1. **Padding** - Adding placeholder values (typically zeros) to shorter sequences
2. **Masking** - Telling the model to ignore padded values during computation

```python
# Embedding layer with masking enabled
embedded = layers.Embedding(
    input_dim=max_tokens, 
    output_dim=256, 
    mask_zero=True
)(inputs)
```

Sources: [chapter11_part02_sequence-models.ipynb:274-311]()

## Sequence Model Applications

The repository demonstrates sequence processing with two main applications:

### Temperature Forecasting

A time series forecasting task using the Jena Climate dataset to predict temperature based on previous measurements.

Models compared:
- Dense (baseline)
- 1D Convolutional
- Simple RNN
- LSTM
- GRU
- Stacked GRU with dropout
- Bidirectional LSTM

Sources: [chapter10_dl-for-timeseries.ipynb:35-796]()

### Sentiment Analysis

A text classification task using the IMDB movie reviews dataset to predict positive/negative sentiment.

Models implemented:
- One-hot encoded sequences with Bidirectional LSTM
- Learned word embeddings with LSTM
- Masked embedding layers for variable-length sequences
- Pre-trained GloVe embeddings with Bidirectional LSTM

Sources: [chapter11_part01_introduction.ipynb:267-723](), [chapter11_part02_sequence-models.ipynb:30-447]()

## Best Practices and Considerations

When working with sequence data, consider:

1. **Data Preprocessing**
   - Normalization is critical for time series
   - Text requires careful tokenization and vocabulary management
   - Sequence padding and masking for variable-length inputs

2. **Model Selection**
   - Simpler models (Dense, CNN) may work well for short-term patterns
   - LSTM/GRU better for capturing long-term dependencies
   - Bidirectional models improve performance when future context is available during training

3. **Regularization**
   - Recurrent dropout for RNNs (different from standard dropout)
   - Early stopping to prevent overfitting

4. **Training Efficiency**
   - Consider sequence length and batch size carefully
   - Use `cache()` for dataset efficiency

Sources: [chapter10_dl-for-timeseries.ipynb:657-701](), [chapter11_part02_sequence-models.ipynb:292-311]()

---

