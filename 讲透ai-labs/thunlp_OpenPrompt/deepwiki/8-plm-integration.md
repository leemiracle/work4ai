<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenPrompt · page 8 PLM Integration · fetched 2026-11-19 -->

# PLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openprompt/plms/__init__.py](openprompt/plms/__init__.py)
- [openprompt/plms/seq2seq.py](openprompt/plms/seq2seq.py)
- [openprompt/plms/utils.py](openprompt/plms/utils.py)
- [openprompt/prompts/prefix_tuning_template.py](openprompt/prompts/prefix_tuning_template.py)
- [openprompt/prompts/soft_template.py](openprompt/prompts/soft_template.py)
- [tutorial/0_basic.py](tutorial/0_basic.py)
- [tutorial/1.4_soft_template.py](tutorial/1.4_soft_template.py)

</details>



This page documents the Pre-trained Language Model (PLM) integration in OpenPrompt. It covers how different language models are loaded, configured, and integrated with the template and verbalizer systems. For information about specific template types see [Template Types](#3), and for verbalizer information see [Verbalizer Types](#4).

## Overview

OpenPrompt provides a flexible system to integrate various pre-trained language models (PLMs) from Hugging Face Transformers into the prompt-based learning framework. This integration involves:

1. Loading and configuring PLMs
2. Wrapping tokenizers to standardize their interface
3. Handling model-specific tokenization details
4. Managing special tokens for prompting

```mermaid
flowchart LR
    subgraph "PLM Integration"
        loadPLM["load_plm()"]
        modelClass["ModelClass"]
        wrappedTokenizer["TokenizerWrapper"]
    end
    
    subgraph "Pre-trained Models"
        huggingface["HuggingFace Models"]
        BERT["BERT Models"]
        T5["T5 Models"]
        GPT["GPT Models"]
    end
    
    subgraph "OpenPrompt Core"
        templates["Templates"]
        verbalizers["Verbalizers"]
        promptModel["PromptModel"]
    end
    
    huggingface --> loadPLM
    loadPLM --> modelClass
    modelClass --> wrappedTokenizer
    wrappedTokenizer --> templates
    wrappedTokenizer --> verbalizers
    wrappedTokenizer --> promptModel
```

Sources: [openprompt/plms/__init__.py:94-126](), [openprompt/plms/utils.py:14-53]()

## Supported PLMs

OpenPrompt supports multiple pre-trained language models through a registry system. Each model is registered with its configuration, tokenizer, model class, and appropriate tokenizer wrapper.

Currently supported models include:

| Model Type | Model Class | Tokenizer | Wrapper Type |
|------------|-------------|-----------|--------------|
| BERT | BertForMaskedLM | BertTokenizer | MLMTokenizerWrapper |
| RoBERTa | RobertaForMaskedLM | RobertaTokenizer | MLMTokenizerWrapper |
| ALBERT | AlbertForMaskedLM | AlbertTokenizer | MLMTokenizerWrapper |
| GPT | OpenAIGPTLMHeadModel | OpenAIGPTTokenizer | LMTokenizerWrapper |
| GPT-2 | GPT2LMHeadModel | GPT2Tokenizer | LMTokenizerWrapper |
| T5 | T5ForConditionalGeneration | T5Tokenizer | T5TokenizerWrapper |
| T5-LM | T5ForConditionalGeneration | T5Tokenizer | T5LMTokenizerWrapper |
| OPT | OPTForCausalLM | GPT2Tokenizer | LMTokenizerWrapper |
| ELECTRA | ElectraForMaskedLM | ElectraTokenizer | MLMTokenizerWrapper |
| GPT-J | GPTJForCausalLM | GPT2Tokenizer | LMTokenizerWrapper |

Each model is registered in the `_MODEL_CLASSES` dictionary, which maps model names to their respective configuration, tokenizer, model class, and wrapper.

Sources: [openprompt/plms/__init__.py:26-87]()

## Model Class Registry

OpenPrompt uses a `ModelClass` named tuple to organize the components needed for each PLM:

```mermaid
classDiagram
    class ModelClass {
        config
        tokenizer
        model
        wrapper
    }
    
    ModelClass --> "1" PreTrainedTokenizer: tokenizer
    ModelClass --> "1" PreTrainedModel: model
    ModelClass --> "1" TokenizerWrapper: wrapper
    ModelClass --> "1" PretrainedConfig: config
    
    class _MODEL_CLASSES {
        bert: ModelClass
        roberta: ModelClass
        albert: ModelClass
        gpt: ModelClass
        gpt2: ModelClass
        t5: ModelClass
        t5-lm: ModelClass
        opt: ModelClass
        electra: ModelClass
        gptj: ModelClass
    }
```

Sources: [openprompt/plms/__init__.py:24-87]()

## PLM Loading System

The PLM loading system centralizes the process of loading pre-trained models, tokenizers, configurations, and appropriate tokenizer wrappers. Two main functions handle this process:

### `load_plm(model_name, model_path, specials_to_add=None)`

This function loads a PLM based on the model name and path:

1. Gets the appropriate model class from the registry
2. Loads the model configuration
3. Loads the model with the configuration
4. Loads the tokenizer
5. Adds special tokens if needed
6. Returns the model, tokenizer, config, and wrapper

### `load_plm_from_config(config)`

This function loads a PLM based on a configuration object:

1. Gets the model name and path from the config
2. Performs the same steps as `load_plm()`
3. Particularly useful for loading models from experiment configurations

Sources: [openprompt/plms/__init__.py:94-157]()

## Tokenizer Wrappers

Tokenizer wrappers are a critical component that standardize the interface for tokenization across different model types. The base `TokenizerWrapper` class defines common functionality:

```mermaid
classDiagram
    class TokenizerWrapper {
        +tokenizer: PreTrainedTokenizer
        +max_seq_length: int
        +truncate_method: str
        +template_mask_token: str
        +special_tokens_maps: Dict
        +tokenize_one_example(wrapped_example, teacher_forcing): Dict
        +truncate(encoder_inputs): Dict
        +padding(input_dict, max_len, pad_id_for_inputs): Dict
        +add_special_tokens(encoder_inputs): Dict
    }
    
    TokenizerWrapper <|-- MLMTokenizerWrapper
    TokenizerWrapper <|-- LMTokenizerWrapper
    TokenizerWrapper <|-- T5TokenizerWrapper
    TokenizerWrapper <|-- T5LMTokenizerWrapper
    
    class T5TokenizerWrapper {
        +decoder_max_length: int
        +decode_from_pad: bool
        +predict_eos: bool
        +mask_token(i): str
        +mask_token_ids(i): int
        +truncate_decoder_inputs(inputs): Dict
    }
    
    class T5LMTokenizerWrapper {
        +decoder_max_length: int
        +decode_from_pad: bool
        +predict_eos: bool
        +mask_token(i): str
        +mask_token_ids(i): int
        +truncate_decoder_inputs(inputs): Dict
    }
```

The `TokenizerWrapper` handles common operations like:
- Truncating inputs that exceed maximum sequence length
- Padding sequences to a fixed length
- Adding special tokens
- Processing template placeholders

Each PLM type has a specialized tokenizer wrapper that handles model-specific tokenization details.

Sources: [openprompt/plms/utils.py:14-194](), [openprompt/plms/seq2seq.py:10-261]()

### T5 Tokenizer Wrappers

T5 and T5-LM models have specialized tokenizer wrappers:

#### T5TokenizerWrapper

This wrapper handles tokenization for T5 models used in a standard way:
- Encodes inputs with mask tokens (`<extra_id_N>`)
- Creates decoder inputs with appropriate mask tokens
- Manages loss IDs to indicate which tokens should be predicted

#### T5LMTokenizerWrapper

This wrapper is specifically designed for T5 when used in a language model fashion:
- Adapted from the approach in "The Power of Scale for Parameter-Efficient Prompt Tuning"
- Supports autoregressive generation from the end of text
- Special handling for teacher forcing mode

Sources: [openprompt/plms/seq2seq.py:10-129](), [openprompt/plms/seq2seq.py:136-260]()

## Special Token Handling

Special tokens are crucial for prompting, as they define the boundaries and placeholders in templates. OpenPrompt provides a unified interface for handling special tokens across different PLM types:

### `add_special_tokens(model, tokenizer, specials_to_add)`

This function:
1. Adds special tokens to the tokenizer if not already present
2. Resizes model embeddings to accommodate the new tokens
3. Particularly important for models like GPT that may need pad tokens added

Special token mapping between templating and actual tokens is handled through dictionaries:
- `template_mask_token` → model's mask token
- `template_eos_token` → model's EOS token
- And others for standardized template creation

Sources: [openprompt/plms/__init__.py:159-183](), [openprompt/plms/utils.py:35-51]()

## Integration with Templates

PLMs integrate with OpenPrompt templates through their tokenizer wrappers. This diagram shows the data flow from raw text through the PLM system:

```mermaid
flowchart TB
    input["Input Example"] --> template["Template"]
    template --> wrapped["Wrapped Example"]
    wrapped --> tokenizer["TokenizerWrapper"]
    tokenizer --> features["Input Features"]
    features --> promptModel["PromptModel"]
    promptModel --> outputs["Model Outputs"]
    
    subgraph "PLM Integration"
        tokenizer
        plm["Pre-trained LM"]
    end
    
    plm --> promptModel
```

Different template types interact with PLMs in specific ways:

1. **Manual Templates**: Text-based templates use the tokenizer wrapper directly
2. **Soft Templates**: Append soft prompts to PLM embeddings
3. **Prefix Tuning Templates**: Modify the PLM's attention mechanism

Sources: [openprompt/prompts/soft_template.py:88-117](), [openprompt/prompts/prefix_tuning_template.py:98-126]()

## Usage Example

To demonstrate how to use the PLM integration system, here's a basic workflow:

1. Load a PLM using the `load_plm` function:

```python
from openprompt.plms import load_plm
plm, tokenizer, model_config, WrapperClass = load_plm("t5", "t5-base")
```

2. Create a template using the loaded tokenizer:

```python
from openprompt.prompts import ManualTemplate
template_text = '{"placeholder":"text_a"} Question: {"placeholder":"text_b"}? Is it correct? {"mask"}.'
mytemplate = ManualTemplate(tokenizer=tokenizer, text=template_text)
```

3. Create a tokenizer wrapper for processing examples:

```python
wrapped_tokenizer = WrapperClass(max_seq_length=128, 
                                decoder_max_length=3, 
                                tokenizer=tokenizer,
                                truncate_method="head")
```

4. Process examples using the template and tokenizer wrapper:

```python
wrapped_example = mytemplate.wrap_one_example(example)
tokenized_example = wrapped_tokenizer.tokenize_one_example(wrapped_example, teacher_forcing=False)
```

Sources: [tutorial/0_basic.py:34-64]()

## Extending PLM Support

To add support for a new PLM:

1. Add the model to the `_MODEL_CLASSES` dictionary in `openprompt/plms/__init__.py`
2. Ensure an appropriate tokenizer wrapper exists for the model type
3. If needed, create a new tokenizer wrapper class that inherits from `TokenizerWrapper`

Sources: [openprompt/plms/__init__.py:26-87]()

## Performance Considerations

When using PLMs, consider:

1. Memory usage: Larger models require more GPU memory
2. Sequence length: Longer sequences require more memory and computation
3. Model parallelism: For large models, consider using model parallelism across GPUs
4. Truncation: Configure appropriate truncation strategies for your task

Sources: [tutorial/1.4_soft_template.py:54-93]()

---

