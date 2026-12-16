<!-- source: DeepWiki mcp.deepwiki.com · repo OthersideAI/self-operating-computer · page 5 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This guide provides essential information for developers who want to contribute to or extend the Self-Operating Computer project. It covers the development workflow, project structure, testing methods, and guidelines for adding new features. For basic installation and usage instructions, see [Installation and Setup](#1.1) and [Basic Usage](#1.3).

## Development Environment Setup

Setting up your development environment for the Self-Operating Computer involves a few straightforward steps:

1. **Fork the repository** on GitHub
2. **Clone your fork** to your local machine
3. **Install dependencies**:
   ```bash
   pip install -e .  # Install in development mode
   pip install -r requirements.txt
   pip install -r requirements-audio.txt  # If working with voice mode
   ```
4. **Configure API keys** for the models you'll be using during development

The development mode installation (`pip install -e .`) ensures that changes to the code are immediately reflected without requiring reinstallation.

Sources: [CONTRIBUTING.md:11-14]()

## Project Structure

The Self-Operating Computer codebase is organized as follows:

```mermaid
graph TD
    Root["self-operating-computer/"]
    Root --> OperateDir["operate/"]
    Root --> SetupFiles["setup.py, requirements.txt, etc."]
    Root --> Docs["README.md, CONTRIBUTING.md"]
    Root --> Tools["evaluate.py"]
    
    OperateDir --> MainEntry["main.py (CLI entry point)"]
    OperateDir --> Core["operate.py (main operation logic)"]
    OperateDir --> Config["config.py (configuration management)"]
    OperateDir --> ModelsDir["models/"]
    OperateDir --> UtilsDir["utils/"]
    
    ModelsDir --> ApisFile["apis.py (model integrations)"]
    ModelsDir --> PromptsFile["prompts.py (system prompts)"]
    ModelsDir --> WeightsDir["weights/ (YOLO model weights)"]
    
    UtilsDir --> ScreenshotFile["screenshot.py"]
    UtilsDir --> OcrFile["ocr.py"]
    UtilsDir --> LabelFile["label.py (SoM processing)"]
    UtilsDir --> OsFile["operating_system.py (I/O control)"]
    UtilsDir --> MiscFile["misc.py (utilities)"]
    
    style Root fill:#f5f5f5,stroke:#333,stroke-width:1px
    style OperateDir fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ModelsDir fill:#f5f5f5,stroke:#333,stroke-width:1px
    style UtilsDir fill:#f5f5f5,stroke:#333,stroke-width:1px
```

### Key Components

| Component | File | Description |
|-----------|------|-------------|
| Command-line Interface | `operate/main.py` | Entry point for the CLI tool |
| Main Operation Logic | `operate/operate.py` | Core logic for capturing screenshots, getting AI responses, and executing actions |
| Model Integration | `operate/models/apis.py` | Handlers for different AI models (GPT-4o, Claude, Gemini, etc.) |
| System Prompts | `operate/models/prompts.py` | Prompt templates for guiding AI models |
| Operating System Interaction | `operate/utils/operating_system.py` | Mouse and keyboard control functions |
| Screenshot Capture | `operate/utils/screenshot.py` | Screen capture functionality |
| OCR Processing | `operate/utils/ocr.py` | Optical Character Recognition for enhancing text detection |
| YOLO Object Detection | `operate/utils/label.py` | Set-of-Mark (SoM) processing for visual elements |

Sources: All architecture diagrams, specifically the "Package and Module Structure" diagram

## Development Workflow

The Self-Operating Computer project follows a standard GitHub workflow:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Fork as "Forked Repo"
    participant Upstream as "Upstream Repo"
    participant CI as "CI/Testing"
    
    Dev->>Upstream: Fork repository
    Dev->>Fork: Clone fork
    Dev->>Fork: Create feature branch
    Note over Dev,Fork: git checkout -b feature-branch
    
    loop Development
        Dev->>Fork: Make changes
        Dev->>Dev: Test locally with `operate`
        Dev->>Dev: Run `evaluate.py`
    end
    
    Dev->>Fork: Commit changes
    Note over Dev,Fork: git commit -am "Add feature"
    Dev->>Fork: Push changes
    Note over Dev,Fork: git push origin feature-branch
    
    Dev->>Upstream: Create Pull Request
    CI->>Upstream: Run tests
    
    alt Tests Pass
        Upstream->>Upstream: Review PR
        Upstream->>Upstream: Merge PR
    else Tests Fail
        Upstream->>Dev: Request changes
        Dev->>Fork: Fix issues
        Dev->>Upstream: Update PR
    end
```

### Making and Testing Changes

1. Make changes primarily in the core files
2. Run `pip install .` to update your installation
3. Test your changes using the `operate` command
4. Verify functionality with the evaluation script:
   ```bash
   python3 evaluate.py
   ```

The evaluation script runs a series of test cases to ensure the Self-Operating Computer can still perform common tasks after your changes.

Sources: [CONTRIBUTING.md:11-27]()

## Testing Framework

The project includes an automated testing system in `evaluate.py` that helps verify the functionality of your changes:

### How Evaluation Works

```mermaid
flowchart TD
    Start["evaluate.py execution"] --> LoadTests["Load test cases"]
    LoadTests --> RunTests["For each test case"]
    
    subgraph "Test Case Execution"
        RunTests --> RunOperate["Run operate with test objective"]
        RunOperate --> CaptureResult["Capture final screenshot"]
        CaptureResult --> EvaluateResult["AI evaluation of success"]
        EvaluateResult --> DeterminePass{Pass or Fail?}
        DeterminePass -->|Pass| MarkPass["Mark test as PASSED"]
        DeterminePass -->|Fail| MarkFail["Mark test as FAILED"]
    end
    
    MarkPass & MarkFail --> NextTest{More tests?}
    NextTest -->|Yes| RunTests
    NextTest -->|No| Summary["Generate test summary"]
    Summary --> End["End evaluation"]
```

The evaluation script:
1. Executes `operate` with predefined test objectives
2. Captures the final state after each objective
3. Uses GPT-4v to determine if the objective was successfully completed
4. Provides a summary of passed and failed tests

When submitting a PR, include a screenshot of the `evaluate.py` output to demonstrate that your changes don't break existing functionality.

Sources: [CONTRIBUTING.md:16-27](), [evaluate.py]()

## Adding New Features

### Adding Support for New AI Models

To add a new AI model to the system:

```mermaid
flowchart TD
    A["Identify New Model"] --> B["Add API client setup in config.py"]
    B --> C["Create model handler in models/apis.py"]
    C --> D["Add model to get_next_action selection"]
    D --> E["Test with evaluate.py"]
    E --> F["Document model capabilities"]
    
    subgraph "Model Handler Function" 
        G["Process screenshot"] --> H["Format prompt for model"]
        H --> I["Make API call"]
        I --> J["Parse response"]
        J --> K["Return standardized format"]
    end
```

The model handler function should:
1. Process the screenshot (using OCR if needed)
2. Format the prompt according to the model's requirements
3. Make the API call to the model
4. Parse the response to extract the operation
5. Return the operation in a standardized format

Sources: Model Integration Architecture diagram, [operate/models/apis.py]()

### Improving Screenshot Processing

The system uses a grid overlay on screenshots to help models identify click locations. To improve this system:

1. Experiment with different grid sizes and formats
2. Evaluate performance across different screen resolutions
3. Consider adding visual markup to improve model accuracy
4. Test with the evaluation script to measure improvements

Sources: [CONTRIBUTING.md:30-31]()

### Enhancing Security Features

When implementing security features:

1. Add confirmation prompts for potentially harmful actions
2. Create rules for identifying risky operations
3. Implement a permission system for different levels of access
4. Balance security with usability

Sources: [CONTRIBUTING.md:35]()

## Development Best Practices

### Code Organization Philosophy

The project follows a "Software 2.0" philosophy, which emphasizes:

1. Simplicity over complex abstractions
2. Keeping code centralized in main files until necessary to split
3. Letting AI capabilities drive design decisions

As per contributing guidelines, refactoring into separate files should be avoided until `main.py` exceeds 1000 lines.

Sources: [CONTRIBUTING.md:39-42]()

### Pull Request Guidelines

When submitting a PR:

1. Clearly describe what your PR accomplishes
2. Reference any related issues
3. Specify the type of change (bug fix, new feature, etc.)
4. Ensure you've self-reviewed your code
5. Include `evaluate.py` results to demonstrate functionality
6. Follow the PR template structure

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-27]()

### Bug Reports and Feature Requests

For effective bug reports:
- Provide clear steps to reproduce
- Include expected vs. actual behavior
- Specify your environment details
- Add screenshots where relevant

For feature requests:
- Describe the problem your feature solves
- Outline your proposed solution
- Consider alternatives you've explored

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-38](), [.github/ISSUE_TEMPLATE/feature_request.md:1-21]()

## Contribution Ideas

The project welcomes contributions in several areas:

| Area | Description |
|------|-------------|
| Screenshot Grid Optimization | Find the optimal grid for click location accuracy |
| System Prompt Improvements | Enhance the `SUMMARY_PROMPT` for better comprehension |
| Cross-Platform Compatibility | Resolve issues on Linux and Windows platforms |
| New Multimodal Models | Integrate additional vision-language models |
| Accurate Mode Enhancement | Improve the `--accurate` flag functionality |
| Security Features | Add confirmation for potentially harmful actions |

Sources: [CONTRIBUTING.md:29-36]()

## Conclusion

The Self-Operating Computer is an evolving project that welcomes contributions from developers interested in AI-controlled computer interaction. By following this development guide and the project's contribution guidelines, you can effectively extend and improve the system.

For more detailed information about specific components, refer to the [System Architecture](#2) and [Core Components](#3) documentation.

---

