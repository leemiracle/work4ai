<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · extra page Text Models and ULMFiT · fetched 2026-11-19 -->

# Text Models and ULMFiT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/text/learner.py](fastai/text/learner.py)
- [fastai/text/models/awdlstm.py](fastai/text/models/awdlstm.py)
- [fastai/text/models/core.py](fastai/text/models/core.py)
- [nbs/32_text.models.awdlstm.ipynb](nbs/32_text.models.awdlstm.ipynb)
- [nbs/33_text.models.core.ipynb](nbs/33_text.models.core.ipynb)
- [nbs/34_callback.rnn.ipynb](nbs/34_callback.rnn.ipynb)
- [nbs/35_tutorial.wikitext.ipynb](nbs/35_tutorial.wikitext.ipynb)
- [nbs/37_text.learner.ipynb](nbs/37_text.learner.ipynb)
- [nbs/examples/camvid.ipynb](nbs/examples/camvid.ipynb)
- [nbs/examples/ulmfit.ipynb](nbs/examples/ulmfit.ipynb)

</details>



## Purpose and Scope
This page documents fastai's Natural Language Processing (NLP) model infrastructure, focusing on the AWD-LSTM architecture, core text model components, RNN training callbacks, text learners, and the Universal Language Model Fine-Tuning (ULMFiT) workflow. It details how pre-trained models are adapted to new vocabularies, regularized, and trained for language modeling and classification tasks.

---

## 1. AWD-LSTM Architecture and Specialized Regularization

Fastai implements the AWD-LSTM (ASGD Weight-Dropped LSTM) architecture introduced by Smerity et al. Unlike standard LSTMs, AWD-LSTM drops the use of traditional dropout layers in favor of specialized regularization techniques applied across embeddings, recurrent hidden states, and weight matrices.

### Core Regularization Modules
- **`dropout_mask`**: Generates multiplicative binary dropout masks of shape `sz` with probability `p`, scaling surviving elements by `1/(1-p)` (`[fastai/text/models/awdlstm.py:16-22]()`).
- **`RNNDropout`**: Applies `dropout_mask` consistently across the sequence length dimension (axis 0) for hidden state dropout (`[fastai/text/models/awdlstm.py:25-32]()`).
- **`WeightDropout`**: Wraps any PyTorch RNN module (such as `nn.LSTM`) to apply dropout directly to hidden-to-hidden weight tensors (`weight_hh_l0`) during training while preserving raw weights (`[fastai/text/models/awdlstm.py:34-74]()`).
- **`EmbeddingDropout`**: Applies dropout across embedding weights row-wise based on vocabulary indices (`[fastai/text/models/awdlstm.py:76-94]()`).

### `AWD_LSTM` Model Class
The `AWD_LSTM` module constructs the encoder stack using embedding layers, embedding dropout, stacked LSTM layers with `WeightDropout`, and input/hidden `RNNDropout` modules (`[fastai/text/models/awdlstm.py:96-152]()`).

```mermaid
graph TD
    Title["AWD-LSTM Architecture & Component Flow"]
    Input["Input Token IDs"] --> Emb["nn.Embedding (vocab_sz, emb_sz)"]
    Emb --> EmbDrop["EmbeddingDropout"]
    EmbDrop --> InpDrop["RNNDropout (input_p)"]
    InpDrop --> LSTM1["WeightDropout(nn.LSTM) Layer 1"]
    LSTM1 --> HidDrop1["RNNDropout (hidden_p)"]
    HidDrop1 --> LSTM_N["WeightDropout(nn.LSTM) Layer N"]
    LSTM_N --> Output["Hidden States / Encoded Sequence"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `fastai/text/models/awdlstm.py`

---

## 2. Text Model Cores and Decoders

Text architectures separate the feature extractor (encoder) from the task-specific head (decoder or classifier).

### Language Model Decoders
- **`LinearDecoder`**: Sits on top of an RNN core to map hidden features (`n_hid`) to vocabulary probabilities (`n_out`), supporting weight tying with the input embedding (`[fastai/text/models/core.py:28-48]()`).
- **`SequentialRNN`**: A subclass of `nn.Sequential` that propagates `.reset()` calls to all child modules, ensuring hidden states are cleared between batches (`[fastai/text/models/core.py:50-54]()`).
- **`get_language_model`**: Factory function that combines an encoder architecture (e.g., `AWD_LSTM`) with a `LinearDecoder` and applies configuration dropout multipliers (`[fastai/text/models/core.py:56-73]()`).

### Classification Heads
- **`SentenceEncoder`**: Processes full sentences in chunks defined by backpropagation through time (`bptt`), managing masking for padded tokens (`[fastai/text/models/core.py:81-107]()`).
- **`masked_concat_pool`**: Pools `SentenceEncoder` outputs across the time dimension by concatenating the last hidden state, max pooling, and average pooling (`[fastai/text/models/core.py:110-122]()`).
- **`PoolingLinearClassifier`**: Constructs a multi-layer perceptron head with batch normalization and dropout (`LinBnDrop`) over the pooled sequence representation (`[fastai/text/models/core.py:125-144]()`).

```mermaid
graph TD
    Title["Natural Language Space to Code Entity Space: Model Cores"]
    LMTask["Language Modeling Task"] --> GLM["get_language_model"]
    GLM --> Enc1["AWD_LSTM Encoder"]
    GLM --> Dec["LinearDecoder"]
    Dec --> Tie["Weight Tying (tie_encoder)"]

    ClasTask["Classification Task"] --> GTC["get_text_classifier"]
    GTC --> Enc2["SentenceEncoder"]
    Enc2 --> MCP["masked_concat_pool"]
    MCP --> PLC["PoolingLinearClassifier"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `fastai/text/models/core.py`

---

## 3. RNN Training Callbacks and Regularization

To support AWD-LSTM training objectives (such as activation regularization and temporal activation regularization), fastai implements specialized callbacks in `fastai.callback.rnn`.

- **`ModelResetter`**: Resets the model's hidden state tensors (`self.model.reset()`) at the start of training, validation, and fitting phases (`[fastai/callback/rnn.py:45]()`).
- **`RNNCallback`**: Extracts model predictions, raw outputs, and dropped-out outputs during the forward pass (`[fastai/callback/rnn.py:45]()`).
- **`RNNRegularizer`**: Injects Activation Regularization (AR) and Temporal Activation Regularization (TAR) into `self.learn.loss_grad` during training (`[fastai/callback/rnn.py:45]()`).
- **`rnn_cbs`**: Convenience function returning the complete set of RNN training callbacks (`ModelResetter`, `RNNCallback`, and `RNNRegularizer`) (`[fastai/callback/rnn.py:45]()`).

Sources: `fastai/callback/rnn`

---

## 4. Language Model and Classifier Learners (`TextLearner`)

`TextLearner` and its subclasses manage optimization, weight loading, and vocabulary adaptation for NLP tasks (`[fastai/text/learner.py:107-119]()`).

### Vocabulary Adaptation (`match_embeds`)
When fine-tuning a pretrained language model on a new corpus, vocabularies rarely match. `match_embeds` aligns old pretrained embedding weights (`old_wgts`) to a new vocabulary (`new_vocab`):
- Words present in both vocabularies retain their pretrained weights.
- Words unique to `new_vocab` are initialized to the mean vector of all pretrained embeddings (`[fastai/text/learner.py:21-42]()`).

### Learner Methods
- **`save_encoder` / `load_encoder`**: Saves and loads the encoder portion (`self.model[0]`) of the text model separately from the decoder, enabling transfer learning from language model to classifier (`[fastai/text/learner.py:120-142]()`).
- **`load_pretrained`**: Loads pretrained weights and automatically invokes `match_embeds` against the current DataLoaders' vocabulary (`[fastai/text/learner.py:143-157]()`).

Sources: `fastai/text/learner.py`

---

## 5. The ULMFiT Transfer Learning Workflow

The ULMFiT (Universal Language Model Fine-Tuning) workflow consists of three primary stages: pretraining a language model on a large general corpus (e.g., Wikitext-103), fine-tuning the language model on target domain text, and training a text classifier using the fine-tuned encoder.

```mermaid
graph TD
    Title["Natural Language Space to Code Entity Space: ULMFiT Workflow"]
    
    Sub1["1. General Language Model Pretraining"] --> LML["language_model_learner"]
    LML --> Fit1["Learner.fit_one_cycle"]
    
    Sub2["2. Domain Fine-Tuning"] --> LoadPT["load_pretrained"]
    LoadPT --> Match["match_embeds"]
    Match --> Fit2["Learner.fine_tune"]
    Fit2 --> SaveEnc["save_encoder('finetuned_enc')"]

    Sub3["3. Text Classification"] --> TCL["text_classifier_learner"]
    TCL --> LoadEnc["load_encoder('finetuned_enc')"]
    LoadEnc --> Freeze["Learner.freeze_to / freeze"]
    Freeze --> FitClas["Learner.fine_tune"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

### Summary of ULMFiT Code API
| Workflow Stage | Key Fastai Classes & Functions | Description |
| --- | --- | --- |
| **LM Dataloaders** | `LMDataLoader`, `Datasets` | Concatenates corpus texts and feeds continuous batches with backpropagation through time (`bptt`). |
| **LM Learner** | `language_model_learner`, `TextLearner` | Instantiates model via `get_language_model` with `AWD_LSTM` and `LinearDecoder`. |
| **Domain Adaptation** | `load_pretrained`, `match_embeds` | Adapts embedding matrices and decoder biases to the new target corpus vocabulary. |
| **Encoder Export** | `TextLearner.save_encoder`, `TextLearner.load_encoder` | Persists the feature extractor weights while discarding task-specific decoder weights. |
| **Classification** | `text_classifier_learner`, `PoolingLinearClassifier` | Builds a classifier head with pooling over the encoder and trains with discriminative learning rates. |

Sources: `fastai/text/learner.py`, `nbs/examples/ulmfit.ipynb`

---

