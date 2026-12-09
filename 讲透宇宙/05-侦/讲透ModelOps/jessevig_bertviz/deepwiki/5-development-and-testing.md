<!-- source: DeepWiki mcp.deepwiki.com · repo jessevig/bertviz · page 5 Development and Testing · fetched 2026-11-28 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bertviz/tests/test_attention.py](bertviz/tests/test_attention.py)

</details>



This document provides technical guidance for developers who want to contribute to or extend the BERTViz library. It covers the development environment setup, testing framework, and extension patterns. For information about using BERTViz as an end-user, please refer to [Overview](#1) and [Example Usage](#4).

## Development Environment Setup

Setting up a development environment for BERTViz requires the following steps:

1. Clone the repository from GitHub:
   ```bash
   git clone https://github.com/jessevig/bertviz.git
   cd bertviz
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install the package in development mode:
   ```bash
   pip install -e .
   ```

4. Install development dependencies:
   ```bash
   pip install torch jupyter pytest
   ```

Sources: [.gitignore:1-2]()

## Project Structure

The following diagram illustrates the development-focused view of BERTViz's architecture:

```mermaid
graph TD
    subgraph "Core Visualization Modules"
        HeadView["head_view.py"]
        ModelView["model_view.py"]
        NeuronView["neuron_view.py"]
    end
    
    subgraph "Support Modules"
        Attention["attention.py"]
        Util["util.py"]
    end
    
    subgraph "Testing"
        TestAttention["test_attention.py"]
    end
    
    subgraph "Frontend Assets"
        HeadViewJS["head_view.js"]
        ModelViewJS["model_view.js"]
        NeuronViewJS["neuron_view.js"]
    end
    
    HeadView --> HeadViewJS
    ModelView --> ModelViewJS
    NeuronView --> NeuronViewJS
    
    Attention --> HeadView
    Attention --> ModelView
    Attention --> NeuronView
    
    Util --> HeadView
    Util --> ModelView
    
    TestAttention --> Attention
    TestAttention --> NeuronView
```

## Testing Framework

BERTViz uses the standard Python `unittest` framework for testing. The primary test file is `test_attention.py`, which validates the attention extraction functionality across different transformer models.

```mermaid
flowchart LR
    subgraph "test_attention.py"
        direction TB
        setUp["setUp()"]
        testBERT["test_bert_attn()"]
        testRoBERTa["test_roberta_attn()"]
        testGPT2["test_gpt2_attn()"]
        testXLNet["test_xlnet_attn()"]
    end
    
    setUp -->|"Environment check"| testBERT
    setUp -->|"Environment check"| testRoBERTa
    setUp -->|"Environment check"| testGPT2
    setUp -->|"Environment check"| testXLNet
    
    testBERT -->|"Validates"| BERTAttention["BERT attention extraction"]
    testRoBERTa -->|"Validates"| RoBERTaAttention["RoBERTa attention extraction"]
    testGPT2 -->|"Validates"| GPT2Attention["GPT-2 attention extraction"]
    testXLNet -->|"Validates"| XLNetAttention["XLNet attention extraction"]
    
    BERTAttention & RoBERTaAttention & GPT2Attention & XLNetAttention -->|"Use"| get_attention["get_attention()"]
```

Sources: [bertviz/tests/test_attention.py:5-193]()

### Running Tests

To run the tests, you must first set an environmental variable to enable testing:

```bash
export BERTVIZ_DO_TESTS=true  # On Windows: set BERTVIZ_DO_TESTS=true
python -m unittest bertviz.tests.test_attention
```

This requirement exists because the tests download model weights, which consume significant disk space.

Sources: [bertviz/tests/test_attention.py:11-15]()

### Test Structure

The test suite validates several aspects of the attention extraction process:

1. **Token extraction**: Verifies that tokens are correctly extracted and formatted from the input text.
2. **Attention matrix structure**: Checks that attention matrices have the expected dimensions and properties.
3. **Probability integrity**: Ensures that attention probabilities sum to 1 across each token.
4. **Component reconstruction**: For models like BERT and RoBERTa, verifies that the attention matrix can be reconstructed from its component parts (for attention between different segments).

A typical test follows this pattern:

```python
# Initialize the model and tokenizer
model = ModelClass.from_pretrained('model-name')
tokenizer = TokenizerClass.from_pretrained('model-name')

# Get attention data for input text
attn_data = get_attention(model, 'model-type', tokenizer, text, include_queries_and_keys=False)

# Verify token extraction
self.assertEqual(attn_data['all']['left_text'], expected_tokens)

# Check attention structure and probabilities
attn_all = attn_data['all']['attn']
for layer in range(num_layers):
    # Verify probabilities sum to 1
    sum_probs = torch.tensor(attn_all[layer]).sum(dim=-1)
    expected = torch.ones(num_heads, seq_len, dtype=torch.float32)
    self.assertTrue(torch.allclose(sum_probs, expected))
```

Sources: [bertviz/tests/test_attention.py:17-152](), [bertviz/tests/test_attention.py:154-189]()

## Extending BERTViz

When extending BERTViz to support new models or features, consider the following components:

### Adding Support for New Models

The following table outlines the key steps to add support for a new transformer model:

| Step | Description |
|------|-------------|
| 1 | Import the model and tokenizer from Hugging Face |
| 2 | Identify how attention is extracted from the model |
| 3 | Add model-specific logic to the `get_attention` function |
| 4 | Create test cases for the new model |

The model-specific attention extraction logic should address:

- Handling of model-specific tokens (e.g., CLS, SEP, padding)
- Managing bidirectional vs. unidirectional attention patterns
- Processing model-specific attention formats

### Extending Visualization Types

To create a new visualization type beyond the existing Head View, Model View, and Neuron View:

1. Create a new Python module (e.g., `new_view.py`) that processes attention data
2. Create a corresponding JavaScript file (e.g., `new_view.js`) for rendering
3. Implement functions to transform attention data into a format suitable for visualization
4. Use D3.js to create interactive visualizations in the JavaScript component

```mermaid
flowchart TD
    subgraph "New Visualization Development"
        PyModule["1. Create Python module"]
        JSModule["2. Create JavaScript module"]
        DataTransform["3. Implement data transformations"]
        D3Visualize["4. Implement D3.js visualization"]
    end
    
    PyModule --> DataTransform
    DataTransform --> JSModule
    JSModule --> D3Visualize
    
    subgraph "Integration"
        IntegrateExisting["5. Integrate with existing BERTViz components"]
        TestNew["6. Create tests for new visualization"]
        Document["7. Document new visualization"]
    end
    
    D3Visualize --> IntegrateExisting
    IntegrateExisting --> TestNew
    TestNew --> Document
```

## Development Best Practices

When contributing to BERTViz, adhere to these best practices:

1. **Test coverage**: Add tests for any new functionality using the existing test patterns in `test_attention.py`.
2. **Documentation**: Update or add documentation for new features or changes.
3. **Backward compatibility**: Maintain compatibility with existing visualizations when making changes.
4. **Performance**: Be mindful of performance, especially when processing large models or long sequences.
5. **Browser compatibility**: Ensure visualizations work across major browsers.

### Pull Request Process

When submitting changes to BERTViz:

1. Fork the repository and create a feature branch
2. Add your changes with appropriate tests
3. Ensure all tests pass with `BERTVIZ_DO_TESTS=true`
4. Submit a pull request with a clear description of the changes

Sources: [bertviz/tests/test_attention.py:5-193]()