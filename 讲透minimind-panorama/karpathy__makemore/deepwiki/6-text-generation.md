<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/makemore · page 6 Text Generation · fetched 2026-11-26 -->

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [makemore.py](makemore.py)

</details>



This document explains how makemore generates text using trained language models. It covers the generation process, sampling methods, and how to use text generation functionality.

For information about the training process itself, see [Training Process](#5), and for details about specific model architectures, see [Model Architectures](#3).

## Generation Process Overview

Text generation in makemore produces new text sequences one token (character) at a time in an autoregressive fashion. The process begins with a start token and iteratively generates new tokens until a stop condition is met.

```mermaid
flowchart TD
    A["Initialize with<br>start token [0]"] --> B["Feed sequence<br>to model"]
    B --> C["Get logits<br>for next token"]
    C --> D["Apply temperature<br>and sampling controls"]
    D --> E["Add new token<br>to sequence"]
    E --> F{"Stop token or<br>max length reached?"}
    F -- "No" --> B
    F -- "Yes" --> G["Return<br>generated sequence"]
```

Sources: [makemore.py:429-457](), [makemore.py:459-485]()

## Implementation Details

The core text generation functionality is implemented in the `generate()` function:

```mermaid
sequenceDiagram
    participant User
    participant Generator as "generate()"
    participant Model
    
    User->>Generator: Call with model, initial tokens
    loop For each new token (up to max_new_tokens)
        Generator->>Generator: Crop sequence if exceeds block_size
        Generator->>Model: Forward pass
        Model-->>Generator: Return logits
        Generator->>Generator: Extract final position logits
        Generator->>Generator: Scale logits by temperature
        opt If top-k is specified
            Generator->>Generator: Keep only top-k logits
        end
        Generator->>Generator: Apply softmax to get probabilities
        alt do_sample=True
            Generator->>Generator: Sample from distribution
        else do_sample=False
            Generator->>Generator: Take most likely token
        end
        Generator->>Generator: Append token to sequence
    end
    Generator-->>User: Return completed sequence
```

Sources: [makemore.py:429-457]()

The `generate()` function takes these parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model` | The trained language model | Required |
| `idx` | Initial sequence of token indices | Required |
| `max_new_tokens` | Number of new tokens to generate | Required |
| `temperature` | Controls randomness | 1.0 |
| `do_sample` | Use probabilistic sampling | False |
| `top_k` | Limit sampling to top-k tokens | None |

## Controlling Generation Output

### Temperature Scaling

Temperature controls the "creativity" of the generated text by scaling the logits before they're converted to probabilities:

```python
logits = logits[:, -1, :] / temperature
```

| Temperature | Effect |
|-------------|--------|
| < 1.0 | More conservative, focused outputs |
| = 1.0 | Standard model predictions |
| > 1.0 | More diverse, surprising outputs |

### Sampling Methods

Two sampling approaches are available:

1. **Greedy sampling** (`do_sample=False`):
   ```python
   _, idx_next = torch.topk(probs, k=1, dim=-1)
   ```
   Always selects the most probable token.

2. **Probabilistic sampling** (`do_sample=True`):
   ```python
   idx_next = torch.multinomial(probs, num_samples=1)
   ```
   Randomly samples from the probability distribution, enabling variety in outputs.

### Top-k Filtering

Top-k filtering restricts sampling to only the k most likely next tokens:

```python
if top_k is not None:
    v, _ = torch.topk(logits, top_k)
    logits[logits < v[:, [-1]]] = -float('Inf')
```

This prevents the model from selecting unlikely tokens that might produce nonsensical output.

Sources: [makemore.py:429-457]()

## From Tokens to Text

The generated token indices are converted to readable text through the dataset's `decode` method:

```mermaid
flowchart LR
    A["Token Indices<br>[0, 4, 7, 12, 3]"] --> B["dataset.decode()"]
    B --> C["Map indices to characters<br>using itos dictionary"]
    C --> D["Join characters<br>into string"]
    D --> E["Human-readable text<br>'hello'"]
```

The decoding process:
1. Takes a sequence of token indices
2. Maps each index to its corresponding character using the dataset's `itos` (index-to-string) dictionary
3. Joins the characters into a readable string

Sources: [makemore.py:531-533](), [makemore.py:459-485]()

## Sample Categorization

After generating samples, makemore categorizes them to help evaluate the model:

```mermaid
flowchart TD
    A["Generated Text<br>Samples"] --> B{"In Training<br>Dataset?"}
    B -- "Yes" --> C["Training<br>Samples"]
    B -- "No" --> D{"In Test<br>Dataset?"}
    D -- "Yes" --> E["Test<br>Samples"]
    D -- "No" --> F["New<br>Samples"]
```

This categorization helps assess:
- **Memorization**: How much the model reproduces training examples
- **Generalization**: How well it produces examples similar to test data
- **Creativity**: Its ability to generate novel examples

The categorization is performed in the `print_samples()` function, which:
1. Generates the requested number of samples
2. Processes each sample (removing start tokens and cropping at stop tokens)
3. Decodes the token sequences to text
4. Checks if each sample exists in the training or test datasets
5. Prints the samples grouped by category

Sources: [makemore.py:459-485]()

## Using Text Generation

### Command-line Usage

To generate samples from a trained model:

```
python makemore.py --sample-only --work-dir <directory> [--top-k <k>]
```

Parameters:
- `--sample-only`: Flag to only generate samples without training
- `--work-dir`: Directory containing the trained model checkpoint
- `--top-k`: Optional parameter for top-k filtering (default: -1, meaning no filtering)

Example:
```
python makemore.py --sample-only --work-dir output --top-k 10
```

When using `--sample-only`, the system:
1. Loads the model from the specified directory
2. Generates 50 samples (hardcoded in the `print_samples` function)
3. Categorizes and displays the samples by group

Sources: [makemore.py:594-720](), [makemore.py:459-485]()

### During Training

During model training, samples are automatically generated every 200 steps:

```python
if step > 0 and step % 200 == 0:
    print_samples(num=10)
```

This provides visibility into how generation quality improves as training progresses.

Sources: [makemore.py:712-713]()

## Practical Tips

For best results when generating text:

1. **Model selection**: Different architectures have different generation characteristics:
   - **Bigram models**: Simple next-character prediction based only on previous character
   - **MLP models**: Use a fixed context window of previous characters
   - **RNN/GRU models**: Capture longer dependencies through recurrent state
   - **Transformer models**: Model complex patterns with attention mechanisms

2. **Temperature tuning**:
   - Start with temperature=1.0 
   - Lower (e.g., 0.7) for more predictable output
   - Higher (e.g., 1.3) for more creative but potentially less coherent output

3. **Top-k sampling**:
   - Values between 5-40 work well for most cases
   - Lower values (5-10) produce more "safe" output
   - Higher values allow more diversity

4. **Sample evaluation**:
   - A good model should produce a mix of training, test, and new samples
   - Too many training samples suggests memorization
   - Too many bizarre new samples suggests underfitting

Sources: [makemore.py:429-457](), [makemore.py:459-485](), [makemore.py:594-720]()

---

