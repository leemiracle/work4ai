<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/char-rnn · page 4 Model Architectures · fetched 2026-11-19 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/GRU.lua](model/GRU.lua)
- [model/LSTM.lua](model/LSTM.lua)
- [model/RNN.lua](model/RNN.lua)

</details>



This page provides a technical overview of the recurrent neural network (RNN) architectures implemented in the char-rnn system. The system supports three distinct RNN variants: Long Short-Term Memory (LSTM), Gated Recurrent Unit (GRU), and the basic RNN. Each architecture can be selected for character-level language modeling tasks with different trade-offs in computational complexity, memory requirements, and performance.

For information about how these architectures are used in the training process, see [Training Pipeline](#2). For details on text generation with these models, see [Text Generation](#3).

## Common Architecture Design

All three architectures share a similar design pattern and interface within the char-rnn framework:

```mermaid
graph TD
    subgraph "Network Architecture Pattern"
        input["Input Character<br/>(One-Hot Encoded)"] --> layer1["Layer 1"]
        layer1 --> layer2["Layer 2<br/>(if n>=2)"]
        layer2 --> dots["..."]
        dots --> layerN["Layer n"]
        layerN --> proj["Linear Projection<br/>(rnn_size → input_size)"]
        proj --> logsoft["LogSoftMax<br/>(Character Probabilities)"]
        
        dropout["Dropout<br/>(Between Layers)"] -.-> layer1
        dropout -.-> layer2
        dropout -.-> layerN
    end
```

### Shared Interface Parameters

Each architecture module (`LSTM.lua`, `GRU.lua`, and `RNN.lua`) exports a function that takes the same parameters:

| Parameter | Description |
|-----------|-------------|
| `input_size` | Size of input vocabulary (number of unique characters) |
| `rnn_size` | Size of the hidden state in the recurrent units |
| `n` | Number of layers in the network |
| `dropout` | Dropout probability (0 means no dropout) |

### Common Implementation Features

All architecture implementations share these characteristics:

1. **Multi-layer support**: Each implementation can stack multiple identical cells
2. **One-hot encoding**: First layer converts input characters to one-hot vectors
3. **Dropout regularization**: Optional dropout between layers (but not applied to input)
4. **Final projection**: Top hidden state is projected back to vocabulary size
5. **Log-softmax output**: Final output is log probabilities for the next character
6. **Torch module**: Each returns a network as a `nn.gModule` with identical interfaces

Sources: [model/LSTM.lua:3-62](). [model/GRU.lua:8-61](). [model/RNN.lua:3-42]().

## LSTM Architecture

The LSTM (Long Short-Term Memory) is the most sophisticated RNN variant in the system, designed to capture long-range dependencies in text.

### LSTM Cell Structure

```mermaid
graph TD
    subgraph "LSTM Cell Implementation"
        x["x (Input)"] --> i2h["i2h Linear<br/>(input_size → 4*rnn_size)"]
        prev_h["prev_h"] --> h2h["h2h Linear<br/>(rnn_size → 4*rnn_size)"]
        
        i2h --> all_input_sums["all_input_sums<br/>(i2h + h2h)"]
        h2h --> all_input_sums
        
        all_input_sums --> split["Split into 4 Parts"]
        
        split --> n1["n1"]
        split --> n2["n2"]
        split --> n3["n3"]
        split --> n4["n4"]
        
        n1 --> in_gate["in_gate<br/>(Sigmoid)"]
        n2 --> forget_gate["forget_gate<br/>(Sigmoid)"]
        n3 --> out_gate["out_gate<br/>(Sigmoid)"]
        n4 --> in_transform["in_transform<br/>(Tanh)"]
        
        in_gate --> mul1["×"]
        in_transform --> mul1
        
        forget_gate --> mul2["×"]
        prev_c["prev_c"] --> mul2
        
        mul1 --> add["+"]
        mul2 --> add
        
        add --> next_c["next_c"]
        next_c --> tanh_c["Tanh"]
        
        tanh_c --> mul3["×"]
        out_gate --> mul3
        
        mul3 --> next_h["next_h"]
    end
```

### Implementation Details

The LSTM implementation is found in [model/LSTM.lua]() and uses:

1. **State representation**: Each LSTM layer maintains two states:
   - Cell state (`prev_c`): Long-term memory storage
   - Hidden state (`prev_h`): Current output of the cell

2. **Gate mechanism**: LSTM uses three gates to control information flow:
   - Input gate: Controls what new information to add to cell state
   - Forget gate: Controls what information to remove from cell state 
   - Output gate: Controls what from cell state to output

3. **Implementation flow**:
   - Combined linear transformation for efficiency ([LSTM.lua:30-32]())
   - Gates computed using sigmoid activations ([LSTM.lua:37-39]())
   - Cell state update through gating mechanism ([LSTM.lua:43-46]())
   - Output generation using output gate ([LSTM.lua:48]())

4. **Layer stacking**: When stacking multiple layers, the output `next_h` of layer L-1 becomes the input to layer L, optionally with dropout applied.

Sources: [model/LSTM.lua:3-62]().

## GRU Architecture

The GRU (Gated Recurrent Unit) is a simplified RNN architecture that achieves performance similar to LSTM with fewer parameters.

### GRU Cell Structure

```mermaid
graph TD
    subgraph "GRU Cell Implementation"
        x["x (Input)"] --> update_gate_in["Linear for update gate"]
        x --> reset_gate_in["Linear for reset gate"]
        x --> p1["p1 Linear<br/>(input_size → rnn_size)"]
        
        prev_h["prev_h"] --> update_gate_h["Linear for update gate"]
        prev_h --> reset_gate_h["Linear for reset gate"]
        
        update_gate_in --> update_sum["+"]
        update_gate_h --> update_sum
        
        reset_gate_in --> reset_sum["+"]
        reset_gate_h --> reset_sum
        
        update_sum --> update_gate["update_gate<br/>(Sigmoid)"]
        reset_sum --> reset_gate["reset_gate<br/>(Sigmoid)"]
        
        reset_gate --> mul1["×"]
        prev_h --> mul1
        
        mul1 --> gated_hidden["gated_hidden"]
        gated_hidden --> p2["p2 Linear<br/>(rnn_size → rnn_size)"]
        
        p1 --> add1["+"]
        p2 --> add1
        
        add1 --> hidden_candidate["hidden_candidate<br/>(Tanh)"]
        
        update_gate --> mul2["×"]
        hidden_candidate --> mul2
        
        update_gate --> inv["1 - update_gate"]
        inv --> mul3["×"]
        prev_h --> mul3
        
        mul2 --> next_h["+"]
        mul3 --> next_h
    end
```

### Implementation Details

The GRU implementation is found in [model/GRU.lua]() and is based on the paper referenced in the code comments ([GRU.lua:6]()).

1. **State representation**: GRU maintains only a hidden state (`prev_h`), combining the concepts of cell and hidden state.

2. **Gate mechanism**: GRU uses two gates:
   - Update gate (`update_gate`): Controls how much of the previous state to keep
   - Reset gate (`reset_gate`): Controls how much of the previous state to forget when computing new candidate

3. **Implementation flow**:
   - Helper function `new_input_sum` for gate computations ([GRU.lua:17-21]())
   - Compute update and reset gates ([GRU.lua:39-40]())
   - Apply reset gate to previous hidden state ([GRU.lua:42]())
   - Compute candidate hidden state ([GRU.lua:45]())
   - Blend previous and candidate states using update gate ([GRU.lua:47-49]())

4. **Efficient update**: The update gate creates an interpolation between the previous hidden state and the candidate hidden state, eliminating the need for a separate cell state.

Sources: [model/GRU.lua:4-63]().

## RNN Architecture

The basic RNN is the simplest recurrent architecture, using a direct transformation of input and previous state to compute the next state.

### RNN Cell Structure

```mermaid
graph TD
    subgraph "Basic RNN Cell Implementation"
        x["x (Input)"] --> i2h["i2h Linear<br/>(input_size → rnn_size)"]
        prev_h["prev_h"] --> h2h["h2h Linear<br/>(rnn_size → rnn_size)"]
        
        i2h --> add["+"]
        h2h --> add
        
        add --> tanh["Tanh"]
        
        tanh --> next_h["next_h"]
    end
```

### Implementation Details

The basic RNN implementation is found in [model/RNN.lua]() and is the most straightforward:

1. **State representation**: RNN maintains a single hidden state (`prev_h`).

2. **Hidden state update**:
   - Linear transformation of input (`i2h`) ([RNN.lua:28]())
   - Linear transformation of previous hidden state (`h2h`) ([RNN.lua:29]())
   - Addition of both transformations
   - Application of tanh activation function ([RNN.lua:30]())

3. **Simplicity**: The RNN lacks gating mechanisms to control information flow, making it simpler but more prone to training difficulties with long sequences.

Sources: [model/RNN.lua:3-44]().

## Architecture Comparison

### Technical Comparison

| Architecture | Parameters Per Layer | States | Gates | Vanishing Gradient Resistance |
|--------------|---------------------|--------|-------|-------------------------------|
| LSTM | 4 × rnn_size × (input_size + rnn_size + 1) | Cell state, Hidden state | Input, Forget, Output | High |
| GRU | 3 × rnn_size × (input_size + rnn_size + 1) | Hidden state | Update, Reset | Medium-High |
| RNN | rnn_size × (input_size + rnn_size + 1) | Hidden state | None | Low |

### Memory and Computational Requirements

```mermaid
graph LR
    subgraph "Resource Requirements"
        lstm["LSTM"]
        gru["GRU"]
        rnn["RNN"]
        
        subgraph "Memory"
            lstm_mem["High"]
            gru_mem["Medium"]
            rnn_mem["Low"]
        end
        
        subgraph "Computation"
            lstm_comp["High"]
            gru_comp["Medium"]
            rnn_comp["Low"]
        end
        
        lstm --> lstm_mem
        lstm --> lstm_comp
        gru --> gru_mem
        gru --> gru_comp
        rnn --> rnn_mem
        rnn --> rnn_comp
    end
```

### Selection Guidelines

- **LSTM**: Best for capturing long-term dependencies in text. Use when training on long sequences where relationships between distant characters matter (like structured text with matching parentheses or quotes).

- **GRU**: Good balance between performance and efficiency. Use when computational resources are constrained but still need good modeling of medium-range dependencies.

- **RNN**: Fastest to train and run but limited in capturing long dependencies. Use for simple character-level models where only very short-range dependencies matter, or for educational purposes to understand the challenges of basic RNNs.

Sources: [model/LSTM.lua](), [model/GRU.lua](), [model/RNN.lua]().

## Implementation Note

All three model architectures ultimately return a `nn.gModule` with identical input/output interfaces, making them interchangeable in the training and sampling pipelines. The model selection is done at initialization time through command-line parameters.

Sources: [model/LSTM.lua:61](), [model/GRU.lua:60](), [model/RNN.lua:41]().

---

