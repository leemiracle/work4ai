<!-- source: DeepWiki mcp.deepwiki.com · repo chenfei-wu/TaskMatrix · page 4 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.txt](LICENSE.txt)

</details>



This document provides guidelines and instructions for contributing to the TaskMatrix repository. It outlines the contribution process, code of conduct, and licensing considerations. For information about setting up the repository components, please refer to [Installation and Setup](#2).

## Code of Conduct

TaskMatrix has adopted the Microsoft Open Source Code of Conduct. All contributors are expected to adhere to this when participating in the project community.

```mermaid
graph TD
    subgraph "Code of Conduct Framework"
        Conduct["Microsoft Open Source Code of Conduct"]
        FAQ["Code of Conduct FAQ"]
        Contact["Contact: opencode@microsoft.com"]
        
        Conduct --> FAQ
        Conduct --> Contact
    end
```

Sources: [CODE_OF_CONDUCT.md]()

## Contribution Workflow

The following diagram illustrates the standard workflow for contributing to the TaskMatrix repository:

```mermaid
sequenceDiagram
    participant Contributor
    participant Fork as "Your Fork"
    participant Origin as "Original Repository"
    participant Maintainer
    
    Contributor->>Origin: 1. Fork repository
    Origin-->>Fork: Creates fork
    Contributor->>Fork: 2. Clone forked repository
    Note over Contributor,Fork: git clone https://github.com/YOUR-USERNAME/TaskMatrix.git
    Contributor->>Fork: 3. Create branch
    Note over Contributor,Fork: git checkout -b "feature-branch"
    Contributor->>Fork: 4. Make changes
    Contributor->>Fork: 5. Stage changes
    Note over Contributor,Fork: git add .
    Contributor->>Fork: 6. Commit changes
    Note over Contributor,Fork: git commit -m "description"
    Contributor->>Fork: 7. Push changes
    Note over Contributor,Fork: git push origin feature-branch
    Contributor->>Origin: 8. Create pull request
    Origin-->>Maintainer: Notifies of PR
    Maintainer->>Origin: 9. Review changes
    alt Changes approved
        Maintainer->>Origin: 10a. Merge PR
        Origin-->>Fork: Update with merged changes
    else Changes need work
        Maintainer->>Contributor: 10b. Request changes
        Contributor->>Fork: 11. Make requested changes
        Contributor->>Origin: 12. Update PR
        Maintainer->>Origin: 13. Review again
    end
```

Sources: [CONTRIBUTING.md:1-54]()

### Step-by-Step Contribution Process

1. **Fork the repository**: Click the "Fork" button on the TaskMatrix GitHub page to create your own copy of the repository.

2. **Clone your fork**: Clone your forked repository to your local machine.
   ```
   git clone https://github.com/YOUR-GITHUB-USERNAME/TaskMatrix.git
   cd TaskMatrix
   ```

3. **Create a branch**: Create a new branch for your changes.
   ```
   git checkout -b "branch-name"
   ```

4. **Make changes**: Make your changes to the code or documentation.

5. **Stage changes**: Add your changes to the staging area.
   ```
   git add .
   ```

6. **Commit changes**: Commit your changes with a descriptive message.
   ```
   git commit -m "your commit message"
   ```

7. **Push changes**: Push your changes to your forked repository.
   ```
   git push origin branch-name
   ```

8. **Create a pull request**: Go to the GitHub website and navigate to your forked repository. Click "New pull request" and select your branch.

9. **Await review**: Project maintainers will review your changes and provide feedback.

10. **Address feedback**: Make any necessary changes based on feedback received.

11. **PR acceptance**: Once approved, maintainers will merge your changes into the main project.

12. **Update your fork**: After your PR is merged, update your fork and local repository.
    ```
    git fetch upstream
    git checkout main
    git merge upstream/main
    ```

13. **Clean up**: Delete the branch you created.
    ```
    git branch -d branch-name
    ```

Sources: [CONTRIBUTING.md:1-54]()

## Repository Structure and Contribution Areas

Understanding the repository structure helps you target your contributions effectively. TaskMatrix consists of two primary systems, each with different components.

```mermaid
graph TD
    subgraph "TaskMatrix Repository Code Structure"
        VC["Visual ChatGPT System"]
        LC["LowCodeLLM System"]
        
        VC --> VCMain["visual_chatgpt.py"]
        VC --> VCTools["Visual Foundation Model Tools"]
        
        LC --> LCComponents["LowCodeLLM_Components/"]
        LCComponents --> LCAPI["api_server.py"]
        LCComponents --> LCPlanning["planning_llm.py"]
        LCComponents --> LCExecuting["executing_llm.py"]
        LCComponents --> LCWebUI["web_ui/"]
    end
```

Sources: Based on repository overview

### Code Entity to System Component Mapping

This diagram maps specific code files and classes to the system components they implement, helping contributors understand which files to modify for specific features:

```mermaid
graph TD
    subgraph "Code Entity to System Mapping"
        VCGPy["visual_chatgpt.py"]
        CBClass["ConversationBot class"]
        ToolClass["BaseModel class"]
        
        APISrv["api_server.py"]
        PlanLLM["planning_llm.py"]
        ExecLLM["executing_llm.py"]
        
        VCGPy --> CBClass
        VCGPy --> ToolClass
        
        CBClass --> ConvSystem["run_text() & run_image() methods"]
        ToolClass --> ToolSystem["load(), inference() methods"]
        
        APISrv --> APIEndpoints["/api/get_workflow & /api/execute endpoints"]
        PlanLLM --> PlanSystem["get_workflow() method"]
        ExecLLM --> ExecSystem["execute() method"]
    end
```

Sources: Based on repository overview and code structure

### Contribution Areas by Component

The following table outlines the main areas where contributions are welcome:

| Component | Description | Contribution Areas |
|-----------|-------------|-------------------|
| Visual ChatGPT | Multimodal conversation system | - Model integration<br>- Conversation handling<br>- Tool management<br>- Documentation |
| LowCodeLLM API Server | Flask server for LowCodeLLM | - API endpoints<br>- Request/response handling<br>- Error handling |
| Planning LLM | Workflow generation component | - Prompt engineering<br>- LLM integration<br>- Workflow parsing |
| Executing LLM | Workflow execution component | - Execution logic<br>- LLM integration<br>- Output formatting |
| Web UI | User interface for LowCodeLLM | - UI components<br>- User experience<br>- Workflow visualization |

## Testing Contributions

Before submitting a pull request, ensure your changes are properly tested. For detailed information about testing the components of TaskMatrix, see [Testing](#3).

## Licensing Information

TaskMatrix is released under the MIT License, which allows for free use, modification, and distribution, with the requirement to include the original copyright notice.

```mermaid
graph TD
    subgraph "Licensing Framework"
        MIT["MIT License"]
        Rights["Rights Granted"]
        Conditions["Conditions"]
        Models["Model Usage Note"]
        
        MIT --> Rights
        MIT --> Conditions
        MIT --> Models
        
        Rights --> Use["Use"]
        Rights --> Modify["Modify"]
        Rights --> Distribute["Distribute"]
        
        Conditions --> Copyright["Include Copyright Notice"]
        
        Models --> Compliance["Comply with Model Licenses"]
        Models --> Liability["Microsoft Not Liable"]
        Models --> Contact["Contact: chewu@microsoft.com"]
    end
```

Sources: [LICENSE.txt:1-24]()

### Important Licensing Notes

The repository includes visual foundation models provided as examples for scientific research purposes. When using these recommended models, you must comply with their respective licenses. Microsoft is not liable for any infringement of third-party rights resulting from your usage of these models.

If you believe that any part of the repository infringes on your rights, please contact the project owner at chewu@microsoft.com.

Sources: [LICENSE.txt:22-24]()