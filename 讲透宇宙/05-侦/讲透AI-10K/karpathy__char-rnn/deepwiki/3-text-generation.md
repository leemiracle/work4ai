<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/char-rnn · page 3 Text Generation · fetched 2026-11-19 -->

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample.lua](sample.lua)

</details>



This page documents the text generation capabilities of the char-rnn system, focusing on how the trained character-level language models can be used to generate new text. For information about the training process itself, see [Training Pipeline](#2).

## Overview

The char-rnn system uses trained recurrent neural networks to generate new text one character at a time. This process uses the probabilistic language model to predict the next character based on the previously generated sequence. The text generation functionality is implemented in `sample.lua`, which loads a previously trained model checkpoint and samples characters sequentially to produce coherent text.

Sources: [sample.lua:1-10]()

## Text Generation Process

The text generation in char-rnn follows these steps:

```mermaid
flowchart TD
    A["Load Model Checkpoint"] --> B["Initialize RNN State"]
    B --> C{"Is prime text provided?"}
    C -->|"Yes"| D["Seed RNN with prime text"]
    C -->|"No"| E["Use uniform probability for first character"]
    D --> F["Begin character generation loop"]
    E --> F
    F --> G{"Sampling method?"}
    G -->|"Argmax (sample=0)"| H["Select most probable character"]
    G -->|"Probabilistic (sample=1)"| I["Sample based on probability distribution"]
    H --> J["Forward RNN with selected character"]
    I --> J
    J --> K["Update RNN state"]
    K --> L["Add character to output"]
    L --> M{"Reached length limit?"}
    M -->|"No"| F
    M -->|"Yes"| N["Return generated text"]
```

The generation loop processes one character at a time, using the current RNN state to predict the next character. At each step, the sampled character is fed back into the network to update the state for the next prediction.

Sources: [sample.lua:82-160]()

## Loading a Model

When generating text, the system first loads a model checkpoint (saved during training):

```mermaid
flowchart TD
    A["checkpoint = torch.load(model_path)"] --> B["Extract protos (model components)"]
    B --> C["Set model to evaluation mode"]
    C --> D["Extract vocabulary mapping"]
    D --> E["Create inverse vocabulary mapping"]
    E --> F["Initialize RNN state"]
```

The checkpoint contains the model architecture, parameters, and vocabulary mappings needed for generation.

Sources: [sample.lua:82-93]()

## State Initialization

Before generation begins, the RNN state must be initialized:

```mermaid
flowchart TD
    A["Create empty current_state table"] --> B["For each layer in the network"]
    B --> C["Create zero-initialized hidden state tensor"]
    C --> D{"Model type == LSTM?"}
    D -->|"Yes"| E["Add two state tensors (h and c) to current_state"]
    D -->|"No"| F["Add one state tensor (h) to current_state"]
    E & F --> G{"More layers?"}
    G -->|"Yes"| B
    G -->|"No"| H["State initialization complete"]
```

The state initialization differs slightly between LSTM and other model types. For LSTM models, each layer has both a cell state (c) and a hidden state (h), while other models only have a hidden state.

Sources: [sample.lua:95-109]()

## Seeding with Prime Text

If prime text is provided, the model processes each character to establish an initial state:

```mermaid
flowchart TD
    A["Start with empty state"] --> B["For each character in prime text"]
    B --> C["Convert character to tensor using vocabulary mapping"]
    C --> D["Forward RNN with character and current state"]
    D --> E["Extract updated state from RNN output"]
    E --> F{"More characters in prime text?"}
    F -->|"Yes"| B
    F -->|"No"| G["Seeding complete, begin sampling"]
```

This priming process allows you to influence the generation by providing an initial context.

Sources: [sample.lua:111-126]()

## Character Sampling Methods

The system offers two sampling methods controlled by the `sample` parameter:

```mermaid
flowchart TD
    A["prediction (log probabilities from RNN)"] --> B{"Sampling method"}
    B -->|"Argmax (sample=0)"| C["Find maximum probability character"]
    B -->|"Sampling (sample=1)"| D["Scale logits by temperature parameter"]
    D --> E["Convert to probabilities with softmax"]
    E --> F["Normalize probabilities to sum to 1"]
    F --> G["Sample from multinomial distribution"]
    C & G --> H["Return selected character index"]
```

The temperature parameter (when using sampling mode) affects the randomness of the output:
- Lower temperature (< 1.0): More conservative, focuses on high-probability characters
- Higher temperature (> 1.0): More diversity, but potentially less coherent text

Sources: [sample.lua:137-150]()

## Command-Line Options

The text generation process can be customized with several command-line options:

| Option | Default | Description |
|--------|---------|-------------|
| `-model` | (required) | Path to the model checkpoint file |
| `-seed` | 123 | Random number generator seed for reproducibility |
| `-sample` | 1 | Sampling method (0 = argmax, 1 = probabilistic) |
| `-primetext` | "" | Text used to "seed" the RNN state before generation |
| `-length` | 2000 | Number of characters to generate |
| `-temperature` | 1 | Controls randomness in sampling (lower = more conservative) |
| `-gpuid` | 0 | GPU to use (-1 for CPU) |
| `-opencl` | 0 | Use OpenCL instead of CUDA (1 = yes, 0 = no) |
| `-verbose` | 1 | Print diagnostics (0 = only print generated text) |

Sources: [sample.lua:20-36]()

## Generation Loop

The core text generation loop operates as follows:

```mermaid
flowchart TD
    A["Start with initial state and prediction"] --> B["For i = 1 to specified length"]
    B --> C{"Sampling method?"}
    C -->|"Argmax"| D["Select character with highest probability"]
    C -->|"Probabilistic"| E["Apply temperature scaling"]
    E --> F["Convert to probability distribution"]
    F --> G["Sample character from distribution"]
    D & G --> H["Forward RNN with selected character"]
    H --> I["Update current state"]
    I --> J["Get new prediction from RNN output"]
    J --> K["Output the selected character"]
    K --> L{"Reached length limit?"}
    L -->|"No"| B
    L -->|"Yes"| M["Generation complete"]
```

This loop continually generates characters one by one, using each prediction to inform the next, creating a coherent text stream.

Sources: [sample.lua:136-160]()

## Hardware Utilization

The system supports generation on both CPU and GPU (CUDA or OpenCL):

```mermaid
flowchart TD
    A["Check requested hardware configuration"] --> B{"GPU requested?"}
    B -->|"Yes, CUDA"| C{"CUDA libraries available?"}
    B -->|"Yes, OpenCL"| D{"OpenCL libraries available?"}
    B -->|"No"| E["Use CPU mode"]
    C -->|"Yes"| F["Set CUDA device and seed"]
    C -->|"No"| G["Fall back to CPU mode"]
    D -->|"Yes"| H["Set OpenCL device and seed"]
    D -->|"No"| I["Fall back to CPU mode"]
    F & H & E & G & I --> J["Continue with text generation"]
```

GPU acceleration can significantly speed up the generation process, especially for larger models.

Sources: [sample.lua:46-78]()

## Example Usage

To generate text using a trained model:

```bash
th sample.lua -model cv/checkpoint_10000.t7 -length 1000 -temperature 0.8 -primetext "Once upon a time"
```

This command would:
1. Load the model from `cv/checkpoint_10000.t7`
2. Seed the generation with "Once upon a time"
3. Generate 1000 characters
4. Use a temperature of 0.8 (slightly more conservative than the default)

## Integration with Training Pipeline

The text generation component fits into the overall char-rnn system as follows:

```mermaid
flowchart LR
    A["Training Pipeline"] --> B["Model Checkpoint (.t7 file)"]
    B --> C["Text Generation (sample.lua)"]
    C --> D["Generated Text Output"]
    
    E["Optional: GPU→CPU Conversion"] -.-> B
    
    subgraph "Input Configuration"
        F["Model Selection"]
        G["Sampling Parameters"]
        H["Prime Text"]
        I["Hardware Selection"]
    end
    
    F & G & H & I --> C
```

This diagram shows how the text generation module consumes the output of the training pipeline and produces new text based on the provided configuration.

Sources: [sample.lua:1-160]()

## Relationship to Model Architecture

Text generation works with any of the RNN architectures supported by char-rnn:

```mermaid
flowchart TD
    A["sample.lua"] --> B["Load model checkpoint"]
    B --> C{"Model type?"}
    C -->|"LSTM"| D["LSTM.lua architecture"]
    C -->|"GRU"| E["GRU.lua architecture"]
    C -->|"RNN"| F["RNN.lua architecture"]
    
    D & E & F --> G["Character-by-character generation"]
    G --> H["Generated text"]
```

The checkpoint contains information about which architecture was used during training, and `sample.lua` automatically uses the correct model type.

Sources: [sample.lua:82-88](), [sample.lua:96-108]()

## Performance Considerations

When generating text, several factors can affect performance:

1. **Model Size**: Larger models (more layers, more units per layer) require more computation
2. **Hardware**: GPU acceleration can significantly speed up generation
3. **Length**: Generating more characters takes proportionally more time
4. **Sampling Method**: Argmax is slightly faster than probabilistic sampling

For very long text generation, consider using a GPU if available, especially with larger models.

Sources: [sample.lua:46-78]()

---

