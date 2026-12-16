<!-- source: DeepWiki mcp.deepwiki.com · repo d2l-ai/d2l-en · page 5 Sequence Models · fetched 2026-11-19 -->

# Sequence Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_recurrent-modern/beam-search.md](chapter_recurrent-modern/beam-search.md)
- [chapter_recurrent-modern/bi-rnn.md](chapter_recurrent-modern/bi-rnn.md)
- [chapter_recurrent-modern/deep-rnn.md](chapter_recurrent-modern/deep-rnn.md)
- [chapter_recurrent-modern/encoder-decoder.md](chapter_recurrent-modern/encoder-decoder.md)
- [chapter_recurrent-modern/gru.md](chapter_recurrent-modern/gru.md)
- [chapter_recurrent-modern/lstm.md](chapter_recurrent-modern/lstm.md)
- [chapter_recurrent-modern/machine-translation-and-dataset.md](chapter_recurrent-modern/machine-translation-and-dataset.md)
- [chapter_recurrent-neural-networks/bptt.md](chapter_recurrent-neural-networks/bptt.md)
- [chapter_recurrent-neural-networks/index.md](chapter_recurrent-neural-networks/index.md)
- [chapter_recurrent-neural-networks/language-model.md](chapter_recurrent-neural-networks/language-model.md)
- [chapter_recurrent-neural-networks/rnn-concise.md](chapter_recurrent-neural-networks/rnn-concise.md)
- [chapter_recurrent-neural-networks/rnn.md](chapter_recurrent-neural-networks/rnn.md)
- [chapter_recurrent-neural-networks/sequence.md](chapter_recurrent-neural-networks/sequence.md)
- [chapter_recurrent-neural-networks/text-sequence.md](chapter_recurrent-neural-networks/text-sequence.md)

</details>



Sequence models are neural network architectures designed to work with sequential data, where the order of elements matters. This page covers the fundamental concepts, architectures, and implementations of sequence models in the d2l-ai/d2l-en codebase, focusing on Recurrent Neural Networks (RNNs) and their variants. For information about attention-based sequence models, see [Attention and Transformers](#6).

## Key Concepts in Sequence Modeling

Sequence models address several unique challenges not present in standard feedforward networks:

1. **Variable-length inputs and outputs**: Unlike fixed-size inputs in traditional neural networks, sequences can have different lengths
2. **Preserving temporal dependencies**: The order of elements matters, and models need to capture relationships across time steps
3. **Maintaining state information**: Models need to remember context from earlier in the sequence

```mermaid
graph TD
    SequenceData["Sequential Data"] --> |"Challenge 1"| VariableLength["Variable Length Processing"]
    SequenceData --> |"Challenge 2"| TemporalDependency["Temporal Dependencies"]
    SequenceData --> |"Challenge 3"| StateMemory["State/Memory Management"]
    
    VariableLength --> |"Solutions"| PaddingTruncation["Padding/Truncation"]
    VariableLength --> |"Solutions"| RecurrentArch["Recurrent Architecture"]
    
    TemporalDependency --> |"Solutions"| HiddenStates["Hidden States"]
    
    StateMemory --> |"Solutions"| GatedUnits["Gated Units (GRU/LSTM)"]
    StateMemory --> |"Solutions"| MemoryCells["Memory Cells"]
```

Sources:
- [chapter_recurrent-neural-networks/index.md:9-48]()
- [chapter_recurrent-neural-networks/sequence.md:4-70]()

## Working with Sequence Data

### Processing Text Sequences

Text data must be converted to numerical form before being processed by neural networks. The codebase implements a standard pipeline:

```mermaid
flowchart LR
    A["Raw Text"] --> B["Tokenization"]
    B --> C["Build Vocabulary"]
    C --> D["Convert to Indices"]
    D --> E["Batch Preparation"]
    E --> F["Padding/Truncation"]
```

Sources:
- [chapter_recurrent-neural-networks/text-sequence.md:11-17]()
- [chapter_recurrent-neural-networks/text-sequence.md:101-127]()

The `TimeMachine` class handles text preprocessing, demonstrated here with its main components:

```mermaid
classDiagram
    class TimeMachine {
        +batch_size: int
        +num_steps: int
        +_download(): text
        +_preprocess(text): clean_text
        +_tokenize(text): tokens
        +build(raw_text, vocab): corpus, vocab
        +get_dataloader(train): DataLoader
    }
    
    class Vocab {
        +idx_to_token: list
        +token_to_idx: dict
        +__getitem__(tokens): indices
        +to_tokens(indices): tokens
    }
    
    TimeMachine --> Vocab: uses
```

Sources:
- [chapter_recurrent-neural-networks/text-sequence.md:74-206]()
- [chapter_recurrent-neural-networks/text-sequence.md:148-182]()
- [chapter_recurrent-neural-networks/language-model.md:265-292]()

### Language Models

Language models estimate the probability of text sequences, serving as the foundation for many NLP tasks. They typically predict the next token given the previous tokens:

$$P(x_1, x_2, \ldots, x_T) = \prod_{t=1}^T P(x_t \mid x_1, \ldots, x_{t-1})$$

The standard evaluation metric for language models is perplexity:

$$\text{Perplexity} = \exp\left(-\frac{1}{n} \sum_{t=1}^n \log P(x_t \mid x_{t-1}, \ldots, x_1)\right)$$

Lower perplexity indicates better model performance.

Sources:
- [chapter_recurrent-neural-networks/language-model.md:5-16]()
- [chapter_recurrent-neural-networks/language-model.md:170-216]()

## Recurrent Neural Networks (RNNs)

### Basic RNN Architecture

RNNs process sequences by maintaining a hidden state that gets updated at each time step:

```mermaid
graph LR
    subgraph "Time step t-1"
        X_prev["X_{t-1}"] --> H_prev["H_{t-1}"]
        H_prev_in["H_{t-2}"] --> H_prev
    end
    
    subgraph "Time step t"
        X_t["X_t"] --> H_t["H_t"]
        H_prev --> H_t
        H_t --> Y_t["O_t"]
    end
    
    subgraph "Time step t+1"
        X_next["X_{t+1}"] --> H_next["H_{t+1}"]
        H_t --> H_next
    end
```

The forward computation at each time step is:

$$\mathbf{H}_t = \phi(\mathbf{X}_t \mathbf{W}_{\textrm{xh}} + \mathbf{H}_{t-1} \mathbf{W}_{\textrm{hh}} + \mathbf{b}_\textrm{h})$$

Where:
- $\mathbf{X}_t$ is the input at time step $t$
- $\mathbf{H}_{t-1}$ is the hidden state from the previous time step
- $\mathbf{W}_{\textrm{xh}}$ and $\mathbf{W}_{\textrm{hh}}$ are weight matrices
- $\mathbf{b}_\textrm{h}$ is the bias vector
- $\phi$ is an activation function

Sources:
- [chapter_recurrent-neural-networks/rnn.md:83-113]()
- [chapter_recurrent-neural-networks/rnn.md:135-148]()
- [chapter_recurrent-neural-networks/rnn.md:149-202]()

### Implementation in the Codebase

The codebase provides both from-scratch and concise implementations of RNNs:

```mermaid
classDiagram
    class RNNScratch {
        +num_inputs: int
        +num_hiddens: int
        +W_xh: Parameter
        +W_hh: Parameter
        +b_h: Parameter
        +forward(inputs, state): outputs, state
    }
    
    class RNN {
        +num_inputs: int
        +num_hiddens: int
        +rnn: nn.RNN
        +forward(inputs, H): outputs, H
    }
    
    class RNNLMScratch {
        +rnn: RNN
        +vocab_size: int
        +forward(X, state): outputs, state
        +predict(prefix, num_preds, vocab): predictions
    }
    
    RNNLMScratch --> RNNScratch: uses
    RNNLMScratch --> RNN: uses
```

Sources:
- [chapter_recurrent-neural-networks/rnn-scratch.md]()
- [chapter_recurrent-neural-networks/rnn-concise.md:56-123]()

### Backpropagation Through Time (BPTT)

Training RNNs requires a specialized form of backpropagation called Backpropagation Through Time (BPTT). This involves unrolling the RNN and then backpropagating gradients through the unrolled network.

```mermaid
graph TD
    subgraph "Unrolled RNN"
        X1["X_1"] --> H1["H_1"]
        H1 --> O1["O_1"]
        H1 --> H2
        
        X2["X_2"] --> H2["H_2"]
        H2 --> O2["O_2"]
        H2 --> H3
        
        X3["X_3"] --> H3["H_3"]
        H3 --> O3["O_3"]
        H3 --> H4
        
        X4["X_4"] --> H4["H_4"]
        H4 --> O4["O_4"]
    end
    
    L1["Loss_1"] --> |"Backprop"| O1
    L2["Loss_2"] --> |"Backprop"| O2
    L3["Loss_3"] --> |"Backprop"| O3
    L4["Loss_4"] --> |"Backprop"| O4
```

BPTT can lead to:
- **Vanishing gradients**: When gradients become too small over many time steps
- **Exploding gradients**: When gradients grow too large during backpropagation

Solutions implemented in the codebase include:
- Gradient clipping
- Truncated BPTT (limiting backpropagation to a fixed number of steps)

Sources:
- [chapter_recurrent-neural-networks/bptt.md:10-37]()
- [chapter_recurrent-neural-networks/bptt.md:57-185]()
- [chapter_recurrent-neural-networks/bptt.md:239-412]()

## Advanced RNN Architectures

### Gated Recurrent Units (GRU)

GRUs introduce gates to control information flow, helping with the vanishing gradient problem:

```mermaid
graph TD
    X["Input X_t"] --> |"W_xr"| R_gate["Reset Gate R_t"]
    H_prev["H_{t-1}"] --> |"W_hr"| R_gate
    
    X --> |"W_xz"| Z_gate["Update Gate Z_t"]
    H_prev --> |"W_hz"| Z_gate
    
    X --> |"W_xh"| H_tilde["Candidate H~_t"]
    R_out["R_t ⊙ H_{t-1}"] --> |"W_hh"| H_tilde
    
    R_gate --> |"sigmoid"| R_out
    H_prev --> R_out
    
    H_tilde --> |"(1-Z_t) ⊙"| H["H_t"]
    Z_gate --> |"Z_t ⊙"| H_prev_to_H["H_{t-1} contribution"]
    H_prev_to_H --> H
    H_prev --> H_prev_to_H
```

The key equations for GRU:
1. Reset gate: $\mathbf{R}_t = \sigma(\mathbf{X}_t \mathbf{W}_{\textrm{xr}} + \mathbf{H}_{t-1} \mathbf{W}_{\textrm{hr}} + \mathbf{b}_\textrm{r})$
2. Update gate: $\mathbf{Z}_t = \sigma(\mathbf{X}_t \mathbf{W}_{\textrm{xz}} + \mathbf{H}_{t-1} \mathbf{W}_{\textrm{hz}} + \mathbf{b}_\textrm{z})$
3. Candidate state: $\tilde{\mathbf{H}}_t = \tanh(\mathbf{X}_t \mathbf{W}_{\textrm{xh}} + (\mathbf{R}_t \odot \mathbf{H}_{t-1}) \mathbf{W}_{\textrm{hh}} + \mathbf{b}_\textrm{h})$
4. Hidden state: $\mathbf{H}_t = \mathbf{Z}_t \odot \mathbf{H}_{t-1} + (1 - \mathbf{Z}_t) \odot \tilde{\mathbf{H}}_t$

Sources:
- [chapter_recurrent-modern/gru.md:52-68]()
- [chapter_recurrent-modern/gru.md:80-93]()
- [chapter_recurrent-modern/gru.md:96-128]()
- [chapter_recurrent-modern/gru.md:136-148]()

### Long Short-Term Memory (LSTM)

LSTMs use a memory cell and three gates (input, forget, output) to better manage long-term dependencies:

```mermaid
graph TD
    X["Input X_t"] --> I["Input Gate I_t"]
    H_prev["H_{t-1}"] --> I
    
    X --> F["Forget Gate F_t"]
    H_prev --> F
    
    X --> O["Output Gate O_t"]
    H_prev --> O
    
    X --> C_tilde["Candidate C~_t"]
    H_prev --> C_tilde
    
    C_tilde --> |"I_t ⊙"| C["Cell State C_t"]
    F --> |"F_t ⊙"| C_prev_to_C["C_{t-1} contribution"]
    C_prev["C_{t-1}"] --> C_prev_to_C
    C_prev_to_C --> C
    
    C --> |"tanh"| C_tanh["tanh(C_t)"]
    C_tanh --> |"O_t ⊙"| H["H_t"]
    O --> H
```

The key equations for LSTM:
1. Input gate: $\mathbf{I}_t = \sigma(\mathbf{X}_t \mathbf{W}_{\textrm{xi}} + \mathbf{H}_{t-1} \mathbf{W}_{\textrm{hi}} + \mathbf{b}_\textrm{i})$
2. Forget gate: $\mathbf{F}_t = \sigma(\mathbf{X}_t \mathbf{W}_{\textrm{xf}} + \mathbf{H}_{t-1} \mathbf{W}_{\textrm{hf}} + \mathbf{b}_\textrm{f})$
3. Output gate: $\mathbf{O}_t = \sigma(\mathbf{X}_t \mathbf{W}_{\textrm{xo}} + \mathbf{H}_{t-1} \mathbf{W}_{\textrm{ho}} + \mathbf{b}_\textrm{o})$
4. Candidate cell: $\tilde{\mathbf{C}}_t = \tanh(\mathbf{X}_t \mathbf{W}_{\textrm{xc}} + \mathbf{H}_{t-1} \mathbf{W}_{\textrm{hc}} + \mathbf{b}_\textrm{c})$
5. Cell state: $\mathbf{C}_t = \mathbf{F}_t \odot \mathbf{C}_{t-1} + \mathbf{I}_t \odot \tilde{\mathbf{C}}_t$
6. Hidden state: $\mathbf{H}_t = \mathbf{O}_t \odot \tanh(\mathbf{C}_t)$

Sources:
- [chapter_recurrent-modern/lstm.md:77-116]()
- [chapter_recurrent-modern/lstm.md:156-191]()
- [chapter_recurrent-modern/lstm.md:207-231]()

### Bidirectional RNNs

Bidirectional RNNs process sequences in both forward and backward directions, capturing context from both past and future:

```mermaid
graph TD
    subgraph "Forward Direction"
        X1["X_1"] --> H_f1["H^f_1"]
        H_f1 --> H_f2["H^f_2"]
        X2["X_2"] --> H_f2
        H_f2 --> H_f3["H^f_3"]
        X3["X_3"] --> H_f3
    end
    
    subgraph "Backward Direction"
        X3 --> H_b3["H^b_3"]
        H_b3 --> H_b2["H^b_2"]
        X2 --> H_b2
        H_b2 --> H_b1["H^b_1"]
        X1 --> H_b1
    end
    
    H_f1 --> Concat1["Concat"]
    H_b1 --> Concat1
    Concat1 --> O1["O_1"]
    
    H_f2 --> Concat2["Concat"]
    H_b2 --> Concat2
    Concat2 --> O2["O_2"]
    
    H_f3 --> Concat3["Concat"]
    H_b3 --> Concat3
    Concat3 --> O3["O_3"]
```

The final hidden state at each position is the concatenation of the forward and backward hidden states.

Sources:
- [chapter_recurrent-modern/bi-rnn.md:31-45]()
- [chapter_recurrent-modern/bi-rnn.md:47-87]()

### Deep RNNs

Deep RNNs stack multiple recurrent layers to increase model capacity:

```mermaid
graph TD
    X1["X_t"] --> H1["H^1_t"]
    H1_prev["H^1_{t-1}"] --> H1
    
    H1 --> H2["H^2_t"]
    H2_prev["H^2_{t-1}"] --> H2
    
    H2 --> H3["H^3_t"]
    H3_prev["H^3_{t-1}"] --> H3
    
    H3 --> O["Output O_t"]
```

The computation at each layer follows:

$$\mathbf{H}_t^{(l)} = \phi_l(\mathbf{H}_t^{(l-1)} \mathbf{W}_{\textrm{xh}}^{(l)} + \mathbf{H}_{t-1}^{(l)} \mathbf{W}_{\textrm{hh}}^{(l)} + \mathbf{b}_\textrm{h}^{(l)})$$

Where $l$ is the layer index, and $\mathbf{H}_t^{(0)} = \mathbf{X}_t$.

Sources:
- [chapter_recurrent-modern/deep-rnn.md:30-42]()
- [chapter_recurrent-modern/deep-rnn.md:49-92]()

## Sequence-to-Sequence Models

Sequence-to-sequence models transform input sequences into output sequences, potentially of different lengths. They're widely used in machine translation, summarization, and other tasks.

### Encoder-Decoder Architecture

The encoder-decoder architecture consists of:
1. An encoder that processes the input sequence into a context representation
2. A decoder that generates the output sequence based on the context

```mermaid
graph LR
    subgraph "Encoder"
        X1["x_1"] --> E1["Encoder"]
        X2["x_2"] --> E2["Encoder"]
        X3["x_3"] --> E3["Encoder"]
        X4["x_4"] --> E4["Encoder"]
        
        E1 --> E2
        E2 --> E3
        E3 --> E4
    end
    
    E4 --> C["Context"]
    
    subgraph "Decoder"
        C --> D1["Decoder"]
        D1 --> Y1["y_1"]
        D1 --> D2["Decoder"]
        D2 --> Y2["y_2"]
        D2 --> D3["Decoder"]
        D3 --> Y3["y_3"]
    end
```

The codebase implements this architecture with the following class structure:

```mermaid
classDiagram
    class Encoder {
        +forward(X, *args)
    }
    
    class Decoder {
        +init_state(enc_outputs, *args)
        +forward(X, state)
    }
    
    class EncoderDecoder {
        +encoder: Encoder
        +decoder: Decoder
        +forward(enc_X, dec_X, *args)
    }
    
    EncoderDecoder *-- Encoder
    EncoderDecoder *-- Decoder
```

Sources:
- [chapter_recurrent-modern/encoder-decoder.md:14-22]()
- [chapter_recurrent-modern/encoder-decoder.md:66-197]()
- [chapter_recurrent-modern/encoder-decoder.md:199-252]()

### Machine Translation

Machine translation is a primary application of sequence-to-sequence models. The codebase implements English-French translation using the `MTFraEng` class:

```mermaid
classDiagram
    class MTFraEng {
        +batch_size: int
        +num_steps: int
        +src_vocab: Vocab
        +tgt_vocab: Vocab
        +_download(): text
        +_preprocess(text): clean_text
        +_tokenize(text): src, tgt
        +_build_arrays(): arrays, src_vocab, tgt_vocab
        +get_dataloader(train): DataLoader
        +build(src_sentences, tgt_sentences): arrays
    }
    
    class DataModule {
        +save_hyperparameters()
        +get_tensorloader()
    }
    
    DataModule <|-- MTFraEng
```

Sources:
- [chapter_recurrent-modern/machine-translation-and-dataset.md:77-126]()
- [chapter_recurrent-modern/machine-translation-and-dataset.md:133-156]()
- [chapter_recurrent-modern/machine-translation-and-dataset.md:203-235]()

### Beam Search

Beam search is a decoding strategy that balances efficiency and quality when generating sequences:

```mermaid
graph TD
    Root["Start"] --> |"Top k=2"| A["A"]
    Root --> |"Top k=2"| C["C"]
    
    A --> |"Top k=2"| AB["A,B"]
    A --> |"..."| Ax["..."]
    C --> |"Top k=2"| CE["C,E"]
    C --> |"..."| Cx["..."]
    
    AB --> |"Top k=2"| ABD["A,B,D"]
    AB --> |"..."| ABx["..."]
    CE --> |"Top k=2"| CED["C,E,D"]
    CE --> |"..."| CEx["..."]
```

Beam search keeps the top k most probable partial sequences at each step, expanding each and keeping only the top k again. It outperforms greedy search (k=1) while being more efficient than exhaustive search.

Sources:
- [chapter_recurrent-modern/beam-search.md:53-85]()
- [chapter_recurrent-modern/beam-search.md:165-235]()

## Summary

Sequence models in the d2l-ai/d2l-en codebase provide a comprehensive framework for working with sequential data, focusing on Recurrent Neural Networks (RNNs) and their variants. The key components include:

1. Basic RNNs for capturing sequential dependencies
2. Advanced architectures like GRU and LSTM that address the vanishing/exploding gradient problem
3. Bidirectional RNNs for capturing context from both directions
4. Deep RNNs that stack multiple recurrent layers
5. Encoder-decoder architectures for sequence-to-sequence tasks
6. Practical applications in language modeling and machine translation

These building blocks enable a wide range of applications in natural language processing, time series analysis, and other sequential data domains.

---

