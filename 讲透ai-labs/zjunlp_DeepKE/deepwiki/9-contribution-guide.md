<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · page 9 Contribution Guide · fetched 2026-11-19 -->

# Contribution Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/setup_docker.py](docker/setup_docker.py)
- [example/llm/InstructKGC/README.md](example/llm/InstructKGC/README.md)
- [example/llm/InstructKGC/README_CN.md](example/llm/InstructKGC/README_CN.md)
- [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash](example/llm/InstructKGC/ft_scripts/fine_qwen2.bash)
- [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash](example/llm/InstructKGC/infer_scripts/infer_qwen2.bash)
- [example/llm/README.md](example/llm/README.md)
- [example/llm/README_CN.md](example/llm/README_CN.md)
- [example/llm/assets/qwen_logo.png](example/llm/assets/qwen_logo.png)
- [pretrained/README_CN.md](pretrained/README_CN.md)
- [pretrained/readme.md](pretrained/readme.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/deepke/relation_extraction/few_shot/lit_models/base.py](src/deepke/relation_extraction/few_shot/lit_models/base.py)
- [src/deepke/relation_extraction/few_shot/lit_models/transformer.py](src/deepke/relation_extraction/few_shot/lit_models/transformer.py)
- [src/deepke/relation_extraction/standard/tools/__init__.py](src/deepke/relation_extraction/standard/tools/__init__.py)
- [src/deepke/relation_extraction/standard/tools/loss.py](src/deepke/relation_extraction/standard/tools/loss.py)

</details>



This guide explains how to contribute to the DeepKE repository, a deep learning-based knowledge extraction toolkit for knowledge graph construction. It covers setting up your development environment, coding standards, submitting pull requests, and other important aspects for contributors. For information about using DeepKE for specific knowledge extraction tasks, please refer to the task-specific guides in the documentation.

## Table of Contents

- [Development Environment Setup](#development-environment-setup)
- [Repository Structure](#repository-structure)
- [Contribution Workflow](#contribution-workflow)
- [Coding Standards](#coding-standards)
- [Testing Your Changes](#testing-your-changes)
- [Documentation Guidelines](#documentation-guidelines)
- [Adding New Features](#adding-new-features)
- [Community Guidelines](#community-guidelines)

## Development Environment Setup

DeepKE supports both manual environment setup and Docker-based development. Choose the method that works best for you.

### Manual Setup

```bash
# Clone the repository
git clone --depth 1 https://github.com/zjunlp/DeepKE.git
cd DeepKE

# Create and activate a virtual environment
conda create -n deepke python=3.8
conda activate deepke

# Install dependencies and the package in development mode
pip install -r requirements.txt
python setup.py install
python setup.py develop
```

### Docker Setup

```bash
# Pull the Docker image
docker pull zjunlp/deepke:latest

# Run the container
docker run -it zjunlp/deepke:latest /bin/bash
```

### Dependencies

DeepKE has specific version requirements for its dependencies. The main dependencies are listed in the table below:

| Dependency | Version |
|------------|---------|
| Python | 3.8 |
| PyTorch | >=1.5, <=1.11 |
| Transformers | 4.26.0 |
| Hydra-core | 1.0.6 |
| Scikit-learn | 0.24.1 |

For a complete list of dependencies, refer to [requirements.txt](). If you're working on DeepKE-LLM, a separate environment with Python 3.9 is required.

Sources: [requirements.txt:1-23](), [README.md:134-146](), [README.md:226-262]()

## Repository Structure

Understanding the repository structure is important for making effective contributions. Below is a diagram showing the main components of DeepKE:

```mermaid
graph TD
    subgraph "Repository Structure"
        root["DeepKE Repository Root"]
        src["src/ - Source Code"]
        example["example/ - Task Examples"]
        docs["docs/ - Documentation"]
        pretrained["pretrained/ - Model Weights"]
        docker["docker/ - Docker Files"]
        
        src --> deepke["deepke/ - Main Package"]
        
        deepke --> ner["Named Entity Recognition (NER)"]
        deepke --> re["Relation Extraction (RE)"]
        deepke --> ae["Attribute Extraction (AE)"]
        deepke --> ee["Event Extraction (EE)"]
        deepke --> common["common/ - Shared Utilities"]
        
        example --> ex_ner["ner/ - NER Examples"]
        example --> ex_re["re/ - RE Examples"]
        example --> ex_ae["ae/ - AE Examples"]
        example --> ex_ee["ee/ - EE Examples"]
        example --> ex_llm["llm/ - Large Language Models"]
    end
```

Sources: [README.md:71-126](), [setup.py:7-24]()

### Code Organization

DeepKE follows a modular architecture where each task type (NER, RE, AE, EE) has its own module. Within each task module, there are implementations for different scenarios (standard, few-shot, document-level, multimodal):

```mermaid
graph TD
    subgraph "Code Organization"
        deepke["src/deepke/"]
        
        deepke --> ner["ner/"]
        deepke --> re["relation_extraction/"]
        deepke --> ae["attribute_extraction/"]
        deepke --> ee["event_extraction/"]
        
        ner --> ner_std["standard/"]
        ner --> ner_few["few_shot/"]
        ner --> ner_mm["multimodal/"]
        
        re --> re_std["standard/"]
        re --> re_few["few_shot/"]
        re --> re_doc["document/"]
        re --> re_mm["multimodal/"]
        
        ae --> ae_std["standard/"]
        
        re_std --> models["models/"]
        re_std --> tools["tools/"]
        re_std --> modules["modules/"]
    end
```

Sources: [README.md:116-126](), [src/deepke/relation_extraction/standard/tools/__init__.py:1-7]()

## Contribution Workflow

The following diagram illustrates the typical workflow for contributing to DeepKE:

```mermaid
sequenceDiagram
    participant Contributor
    participant Fork as "Your Fork"
    participant Origin as "DeepKE Repository"
    
    Contributor->>Origin: 1. Fork repository
    Contributor->>Fork: 2. Clone your fork
    Contributor->>Fork: 3. Create feature branch
    Contributor->>Fork: 4. Make changes
    Contributor->>Fork: 5. Run tests
    Contributor->>Fork: 6. Commit changes
    Contributor->>Fork: 7. Push to your fork
    Contributor->>Origin: 8. Create pull request
    Origin->>Contributor: 9. Code review feedback
    Contributor->>Fork: 10. Address feedback
    Contributor->>Fork: 11. Push updates
    Origin->>Origin: 12. Merge pull request
```

### Step-by-Step Process

1. **Fork the Repository**: Create your own fork of the repository on GitHub.

2. **Clone Your Fork**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/DeepKE.git
   cd DeepKE
   ```

3. **Add Upstream Remote**:
   ```bash
   git remote add upstream https://github.com/zjunlp/DeepKE.git
   ```

4. **Create a Feature Branch**:
   ```bash
   git checkout -b feature-name
   ```
   Use a descriptive branch name related to your contribution.

5. **Make Your Changes**: Implement your feature or fix, following the coding standards outlined below.

6. **Commit Your Changes**:
   ```bash
   git add .
   git commit -m "Descriptive commit message"
   ```
   Write clear, concise commit messages that explain what and why (not how).

7. **Pull Latest Changes from Upstream**:
   ```bash
   git pull upstream main
   ```
   Resolve any conflicts that may arise.

8. **Push to Your Fork**:
   ```bash
   git push origin feature-name
   ```

9. **Create a Pull Request**: Go to the DeepKE repository on GitHub and create a pull request from your fork's feature branch.

10. **Respond to Feedback**: Address any feedback from reviewers by making additional commits to your branch.

Sources: [README.md:685-692]()

## Coding Standards

DeepKE follows specific coding standards to ensure consistency across the codebase. Here are the key guidelines:

### Python Version

- Use Python 3.8 for the main codebase and Python 3.9 for LLM-related code.

### Code Style

- Follow PEP 8 guidelines for Python code formatting.
- Use 4 spaces for indentation (not tabs).
- Keep line length to a maximum of 100 characters.
- Use meaningful variable and function names.
- Add docstrings to all classes and functions.

### Documentation

- Document all public classes and methods with docstrings.
- Include examples in docstrings where appropriate.
- Keep documentation up-to-date with code changes.

### Imports

- Organize imports in the following order:
  1. Standard library imports
  2. Related third-party imports
  3. Local application/library specific imports
- Use absolute imports when referencing modules from outside the current package.

### Example Code Style

```python
# Example of proper code style for a DeepKE module
import torch
import torch.nn as nn
from transformers import BertModel

class EntityExtractor(nn.Module):
    """
    Entity extraction model using pre-trained BERT.
    
    Args:
        model_name (str): Name or path of the pre-trained model
        num_labels (int): Number of entity types to classify
    """
    
    def __init__(self, model_name, num_labels):
        super().__init__()
        self.bert = BertModel.from_pretrained(model_name)
        self.classifier = nn.Linear(self.bert.config.hidden_size, num_labels)
        
    def forward(self, input_ids, attention_mask=None, token_type_ids=None):
        """
        Forward pass of the model.
        
        Args:
            input_ids (torch.Tensor): Token IDs
            attention_mask (torch.Tensor, optional): Attention mask
            token_type_ids (torch.Tensor, optional): Token type IDs
            
        Returns:
            torch.Tensor: Logits for each token and label
        """
        outputs = self.bert(
            input_ids=input_ids,
            attention_mask=attention_mask,
            token_type_ids=token_type_ids
        )
        
        sequence_output = outputs.last_hidden_state
        logits = self.classifier(sequence_output)
        
        return logits
```

Sources: [src/deepke/relation_extraction/few_shot/lit_models/base.py:1-11](), [src/deepke/relation_extraction/standard/tools/loss.py:1-36]()

## Testing Your Changes

Before submitting a pull request, make sure to thoroughly test your changes:

1. **Test on Sample Data**:
   - Each task example directory contains sample data for testing.
   - Use these samples to verify your implementation works correctly.

2. **Run Existing Tests**:
   - Run any existing tests to ensure your changes don't break existing functionality.

3. **Add New Tests**:
   - For new features, add appropriate tests.
   - For bug fixes, add tests that would have caught the bug.

4. **Test in Different Scenarios**:
   - If applicable, test your changes in different settings (standard, few-shot, document-level, multimodal).

## Documentation Guidelines

Good documentation is crucial for maintainability and usability. When contributing to DeepKE, follow these documentation guidelines:

### README Updates

- If you add a new feature, update the relevant README file.
- Keep the main README.md and README_CN.md in sync.
- For significant changes, consider updating the documentation website.

### Code Documentation

- Add docstrings to all new classes, methods, and functions.
- Use clear, concise language.
- Include parameters, return types, and examples where appropriate.

### Example Code

- Provide example code for new features.
- Place examples in the appropriate `example/` subdirectory.
- Include sample data or instructions for generating it.

## Adding New Features

When adding new features to DeepKE, follow these guidelines to ensure your contribution integrates well with the existing codebase:

```mermaid
flowchart TD
    subgraph "Feature Addition Process"
        identify["1. Identify Feature Type"]
        plan["2. Plan Implementation"]
        implement["3. Implement Feature"]
        test["4. Test Feature"]
        document["5. Document Feature"]
        submit["6. Submit Pull Request"]
        
        identify --> plan --> implement --> test --> document --> submit
    end
    
    subgraph "Feature Types"
        model["New Model"]
        task["New Task"]
        scenario["New Scenario"]
        utility["Utility Function"]
        enhancement["Enhancement"]
    end
    
    identify --> Feature_Types
```

### Adding a New Model

1. **Location**: Place your model in the appropriate task directory (e.g., `src/deepke/relation_extraction/standard/models/`).
2. **Interface**: Follow the existing model interfaces for consistency.
3. **Configuration**: Update configuration files to include your model.
4. **Documentation**: Add documentation explaining your model's architecture and usage.
5. **Example**: Provide an example showing how to use your model.

### Adding a New Task Scenario

1. **Structure**: Follow the existing directory structure for similar scenarios.
2. **Integration**: Ensure integration with the core DeepKE framework.
3. **README**: Create a detailed README explaining the new scenario.
4. **Examples**: Provide comprehensive examples.

### Adding a Utility Function

1. **Location**: Place utility functions in the appropriate tools directory.
2. **Documentation**: Document the function's purpose, parameters, and return values.
3. **Testing**: Add tests for your utility function.

Sources: [src/deepke/relation_extraction/standard/tools/loss.py:1-106](), [src/deepke/relation_extraction/few_shot/lit_models/transformer.py:1-96]()

## Community Guidelines

DeepKE is a community project, and we value all contributions. To ensure a positive and productive community:

1. **Be Respectful**: Treat all contributors with respect, regardless of experience level.
2. **Be Constructive**: Provide constructive feedback on pull requests and issues.
3. **Be Patient**: Maintainers are volunteers who review contributions in their spare time.
4. **Stay Focused**: Keep discussions on-topic and relevant to DeepKE development.

### Reporting Issues

When reporting issues, include:

- A clear, descriptive title
- Steps to reproduce the issue
- Expected behavior
- Actual behavior
- DeepKE version and environment details
- Any relevant logs or error messages

### Questions and Discussions

For general questions or discussions:

- Use GitHub Discussions
- Clearly state your question or topic
- Provide context and, if applicable, code examples

Sources: [README.md:597-607](), [README.md:685-692]()

## Conclusion

Contributing to DeepKE can be a rewarding experience that helps advance the field of knowledge extraction. By following these guidelines, you can ensure that your contributions are effective and maintainable. If you have any questions about the contribution process, don't hesitate to reach out to the maintainers.

Thank you for your interest in improving DeepKE!