<!-- source: DeepWiki mcp.deepwiki.com · repo jessevig/bertviz · page 4 Example Usage · fetched 2026-11-28 -->

# Example Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/model_view_bart.ipynb](notebooks/model_view_bart.ipynb)
- [notebooks/model_view_encoder_decoder.ipynb](notebooks/model_view_encoder_decoder.ipynb)
- [setup.py](setup.py)

</details>



This page provides a comprehensive guide on how to use BERTViz to visualize attention patterns in transformer models. BERTViz offers three visualization types: Head View, Model View, and Neuron View, each providing different perspectives on the attention mechanism. This page focuses on practical examples of using BERTViz with different types of models and customization options.

For an overview of BERTViz, see [Overview](#1). For details on the specific visualization types, see [Visualization Types](#2).

## Basic Usage Workflow

The general workflow for using BERTViz follows these steps:

```mermaid
flowchart TD
    A["1. Install BERTViz"] --> B["2. Import Libraries"]
    B --> C["3. Load Model"]
    C --> D["4. Prepare Input Text"]
    D --> E["5. Run Model"]
    E --> F["6. Extract Attention"]
    F --> G["7. Visualize"]
    
    subgraph "Visualization Options"
        H1["head_view()"]
        H2["model_view()"] 
        H3["neuron_view.show()"]
    end
    
    G --> H1
    G --> H2
    G --> H3
```

Sources: [README.md:86-101]()

## Self-Attention Models Example

Here's how to visualize attention in a self-attention model like BERT:

```mermaid
sequenceDiagram
    participant User
    participant AutoTokenizer
    participant AutoModel
    participant BERTViz
    
    User->>AutoTokenizer: tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")
    User->>AutoModel: model = AutoModel.from_pretrained("bert-base-uncased", output_attentions=True)
    User->>AutoTokenizer: inputs = tokenizer.encode("The cat sat on the mat", return_tensors='pt')
    User->>AutoModel: outputs = model(inputs)
    User->>User: attention = outputs[-1]
    User->>AutoTokenizer: tokens = tokenizer.convert_ids_to_tokens(inputs[0])
    User->>BERTViz: model_view(attention, tokens)
```

A complete example for using the model view with BERT:

1. Install BERTViz:
```
pip install bertviz
```

2. Import the required libraries:
```python
from transformers import AutoTokenizer, AutoModel, utils
from bertviz import model_view
utils.logging.set_verbosity_error()  # Suppress standard warnings
```

3. Load the model and tokenizer:
```python
model_name = "microsoft/xtremedistil-l12-h384-uncased"
model = AutoModel.from_pretrained(model_name, output_attentions=True)
tokenizer = AutoTokenizer.from_pretrained(model_name)
```

4. Prepare input and run the model:
```python
input_text = "The cat sat on the mat"
inputs = tokenizer.encode(input_text, return_tensors='pt')
outputs = model(inputs)
```

5. Extract attention and tokens:
```python
attention = outputs[-1]  # Retrieve attention from model outputs
tokens = tokenizer.convert_ids_to_tokens(inputs[0])
```

6. Visualize the attention patterns:
```python
model_view(attention, tokens)
```

Sources: [README.md:86-101](), [README.md:146-169]()

## Encoder-Decoder Models Example

BERTViz also supports encoder-decoder models like BART, T5, or MarianMT:

```mermaid
flowchart TD
    subgraph "BERTViz Visualization Flow for Encoder-Decoder Models"
        A1["AutoTokenizer"] --> B1["tokenize encoder text"]
        A1 --> B2["tokenize decoder text"]
        B1 --> C1["encoder_input_ids"]
        B2 --> C2["decoder_input_ids"]
        C1 --> D["AutoModel"]
        C2 --> D
        D --> E1["encoder_attentions"]
        D --> E2["decoder_attentions"]
        D --> E3["cross_attentions"]
        E1 --> F["model_view()"]
        E2 --> F
        E3 --> F
        B1 --> G1["encoder_tokens"]
        B2 --> G2["decoder_tokens"]
        G1 --> F
        G2 --> F
        F --> H["Interactive Visualization"]
    end
```

Example with a translation model (Helsinki-NLP/opus-mt-en-de):

```python
from transformers import AutoTokenizer, AutoModel, utils
from bertviz import model_view

# Initialize tokenizer and model
tokenizer = AutoTokenizer.from_pretrained("Helsinki-NLP/opus-mt-en-de")
model = AutoModel.from_pretrained("Helsinki-NLP/opus-mt-en-de", output_attentions=True)

# Prepare inputs
encoder_input_ids = tokenizer("She sees the small elephant.", return_tensors="pt", add_special_tokens=True).input_ids
with tokenizer.as_target_tokenizer():
    decoder_input_ids = tokenizer("Sie sieht den kleinen Elefanten.", return_tensors="pt", add_special_tokens=True).input_ids

# Run model
outputs = model(input_ids=encoder_input_ids, decoder_input_ids=decoder_input_ids)

# Extract tokens
encoder_text = tokenizer.convert_ids_to_tokens(encoder_input_ids[0])
decoder_text = tokenizer.convert_ids_to_tokens(decoder_input_ids[0])

# Visualize attention
model_view(
    encoder_attention=outputs.encoder_attentions,
    decoder_attention=outputs.decoder_attentions,
    cross_attention=outputs.cross_attentions,
    encoder_tokens=encoder_text,
    decoder_tokens=decoder_text
)
```

Sources: [notebooks/model_view_encoder_decoder.ipynb:11-38]()

## Visualizing BART Models

BART models, which are particularly effective for summarization tasks, can be visualized in a similar way:

```python
from transformers import AutoTokenizer, AutoModel, utils
from bertviz import model_view

# Load BART fine-tuned for summarization
model_name = "facebook/bart-large-cnn"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModel.from_pretrained(model_name, output_attentions=True)

# Prepare inputs
encoder_input_ids = tokenizer("The House Budget Committee voted Saturday to pass a $3.5 trillion spending bill", 
                             return_tensors="pt", add_special_tokens=True).input_ids
decoder_input_ids = tokenizer("The House Budget Committee passed a spending bill.", 
                             return_tensors="pt", add_special_tokens=True).input_ids

# Run model
outputs = model(input_ids=encoder_input_ids, decoder_input_ids=decoder_input_ids)

# Extract tokens
encoder_text = tokenizer.convert_ids_to_tokens(encoder_input_ids[0])
decoder_text = tokenizer.convert_ids_to_tokens(decoder_input_ids[0])

# Visualize attention
model_view(
    encoder_attention=outputs.encoder_attentions,
    decoder_attention=outputs.decoder_attentions,
    cross_attention=outputs.cross_attentions,
    encoder_tokens=encoder_text,
    decoder_tokens=decoder_text
)
```

Sources: [notebooks/model_view_bart.ipynb:11-39]()

## Neuron View Example

The Neuron View provides a deeper look at the attention mechanism, showing individual neurons in query and key vectors:

```mermaid
flowchart TD
    subgraph "BERTViz Neuron View Workflow"
        A["Import specialized model versions"] --> B["Load model and tokenizer"]
        B --> C["Prepare input sentences"]
        C --> D["neuron_view.show()"]
        D --> E["Interactive Visualization"]
    end
    
    subgraph "Specialized Model Imports"
        F1["bertviz.transformers_neuron_view.BertModel"]
        F2["bertviz.transformers_neuron_view.BertTokenizer"]
        F3["bertviz.neuron_view"]
    end
```

```python
# Import specialized versions of models (that return query/key vectors)
from bertviz.transformers_neuron_view import BertModel, BertTokenizer
from bertviz.neuron_view import show

model_type = 'bert'
model_version = 'bert-base-uncased'
do_lower_case = True
sentence_a = "The cat sat on the mat"
sentence_b = "The cat lay on the rug"
model = BertModel.from_pretrained(model_version, output_attentions=True)
tokenizer = BertTokenizer.from_pretrained(model_version, do_lower_case=do_lower_case)
show(model, model_type, tokenizer, sentence_a, sentence_b, layer=2, head=0)
```

Sources: [README.md:183-195]()

## Customization Options

BERTViz provides several options to customize the visualizations:

| Feature | Function | Parameters | Description |
|---------|----------|------------|-------------|
| Display Mode | `model_view()`, `head_view()` | `display_mode="light"` or `"dark"` | Sets light or dark mode (dark is default) |
| Filter Layers | `model_view()`, `head_view()` | `include_layers=[layer_indices]` | Restricts visualization to specific layers |
| Filter Heads | `model_view()` | `include_heads=[head_indices]` | Restricts visualization to specific attention heads |
| Default Selection | `head_view()` | `layer=index, heads=[indices]` | Pre-selects specific layer and heads |
| Sentence Pairs | `head_view()`, `model_view()` | `sentence_b_start=index` | Enables filtering attention between sentences |
| HTML Output | `head_view()`, `model_view()`, `neuron_view.show()` | `html_action='return'` | Returns HTML instead of displaying visualization |

Sources: [README.md:258-388]()

### Display Mode Example

```python
model_view(attention, tokens, display_mode="light")
```

### Filtering Layers Example

```python
model_view(attention, tokens, include_layers=[5, 6])
```

### Setting Default Selection Example

```python
head_view(attention, tokens, layer=2, heads=[3,5])
```

### Sentence Pairs Example

```python
# For BERT sentence pairs
sentence_a = "the rabbit quickly hopped"
sentence_b = "The turtle slowly crawled"
inputs = tokenizer.encode_plus(sentence_a, sentence_b, return_tensors='pt')
input_ids = inputs['input_ids']
token_type_ids = inputs['token_type_ids']
attention = model(input_ids, token_type_ids=token_type_ids)[-1]
sentence_b_start = token_type_ids[0].tolist().index(1)
token_ids = input_ids[0].tolist()
tokens = tokenizer.convert_ids_to_tokens(token_ids)    
head_view(attention, tokens, sentence_b_start)
```

### Obtaining HTML Representations

```python
html_head_view = head_view(attention, tokens, html_action='return')

with open("head_view.html", 'w') as file:
    file.write(html_head_view.data)
```

Sources: [README.md:258-388]()

## Performance Considerations

When working with large models or long input texts, BERTViz may run slowly. To improve performance:

1. Filter layers to display only a subset:
   ```python
   model_view(attention, tokens, include_layers=[0, 5, 11])
   ```

2. For encoder-decoder models, consider visualizing only specific attention types:
   ```python
   model_view(
       encoder_attention=outputs.encoder_attentions,
       decoder_attention=None,  # Skip decoder attention
       cross_attention=outputs.cross_attentions,
       encoder_tokens=encoder_text,
       decoder_tokens=decoder_text
   )
   ```

3. For long inputs, consider truncating the text or analyzing segments separately.

Sources: [README.md:401-406]()

---

