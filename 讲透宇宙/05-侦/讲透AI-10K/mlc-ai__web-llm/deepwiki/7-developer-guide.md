<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm · page 7 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-site.yaml](.github/workflows/build-site.yaml)
- [docs/Makefile](docs/Makefile)
- [docs/README.md](docs/README.md)
- [docs/_static/img/mlc-logo-with-text-landscape.svg](docs/_static/img/mlc-logo-with-text-landscape.svg)
- [docs/conf.py](docs/conf.py)
- [docs/developer/add_models.rst](docs/developer/add_models.rst)
- [docs/developer/building_from_source.rst](docs/developer/building_from_source.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/chrome-extension-webgpu-service-worker/package.json](examples/chrome-extension-webgpu-service-worker/package.json)
- [examples/chrome-extension/package.json](examples/chrome-extension/package.json)
- [examples/get-started/package.json](examples/get-started/package.json)
- [examples/logit-processor/package.json](examples/logit-processor/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/gh_deploy_site.sh](scripts/gh_deploy_site.sh)
- [scripts/local_deploy_site.sh](scripts/local_deploy_site.sh)
- [utils/vram_requirements/package.json](utils/vram_requirements/package.json)

</details>



This guide provides the essential information for developers who want to contribute to WebLLM or build their own applications using WebLLM's codebase. For information about using WebLLM as a library in your own projects, see [Basic Usage](#3).

## Setting Up the Development Environment

### Prerequisites

- Node.js and npm
- Git
- A browser that supports WebGPU (Chrome is recommended)

### Building from Source

```bash
# Clone the repository
git clone https://github.com/mlc-ai/web-llm.git
cd web-llm

# Install dependencies
npm install

# Build the project
npm run build
```

Sources: [docs/developer/building_from_source.rst](), [package.json:8-13]()

### Project Structure

```mermaid
graph TD
    subgraph "Core Library"
        A["src/"]
        A --> A1["engine.ts - MLCEngine implementation"]
        A --> A2["config.ts - Configuration system"]
        A --> A3["llm_chat.ts - LLM chat pipeline"]
        A --> A4["conversation.ts - Conversation manager"]
        A --> A5["web_worker.ts - Web worker integration"]
        A --> A6["service_worker.ts - Service worker integration"]
        A --> A7["embedding.ts - Embedding pipeline"]
    end
    
    subgraph "Examples"
        B["examples/"]
        B --> B1["simple-chat/"]
        B --> B2["get-started/"]
        B --> B3["next-simple-chat/"]
        B --> B4["chrome-extension/"]
        B --> B5["function-calling/"]
        B --> B6["json-mode/"]
    end
    
    subgraph "Development Tools"
        C["docs/ - Sphinx documentation"]
        D["tests/ - Jest test suite"]
        E["utils/ - Utility scripts"]
    end
```

Sources: [package.json:14-17]()

## Development Workflow

### Code Standards

WebLLM uses ESLint for code linting and Prettier for code formatting:

```bash
# Check code style
npm run lint

# Format code
npm run format
```

Sources: [package.json:9-13]()

### Running Tests

WebLLM uses Jest for unit testing:

```bash
npm test
```

Sources: [package.json:11]()

### Testing Your Changes

When making changes to the WebLLM codebase, you can test your modifications using any of the example applications:

1. Build the WebLLM library:
   ```bash
   npm run build
   ```

2. Modify the example's `package.json` to use your local build instead of the published package:
   ```json
   // Change this line in examples/<example>/package.json
   "dependencies": {
     "@mlc-ai/web-llm": "../.."  // Points to your local WebLLM build
   }
   ```

3. Install dependencies and start the example:
   ```bash
   cd examples/<example>
   npm install
   npm start
   ```

Sources: [docs/developer/building_from_source.rst:23-36]()

## Architecture Overview

### Core Components and Relationships

```mermaid
graph TD
    subgraph "Application Layer"
        Client["Client App"]
        Client --> API["OpenAI-Compatible API"]
    end
    
    subgraph "Core Engine Layer"
        API --> MLCEngine["MLCEngine"]
        MLCEngine --> ChatSystem["Chat System"]
        MLCEngine --> EmbeddingSystem["Embedding System"]
        MLCEngine --> Workers["Worker Integration"]
        
        ChatSystem --> Config["ChatConfig"]
        ChatSystem --> Conversation["Conversation"]
        ChatSystem --> Pipeline["LLMChatPipeline"]
        
        Workers --> WebWorker["WebWorkerMLCEngine"]
        Workers --> ServiceWorker["ServiceWorkerMLCEngine"]
    end
    
    subgraph "Execution Layer"
        MLCEngine --> Runtime["TVM.js Runtime"]
        Runtime --> WebGPU["WebGPU"]
        MLCEngine --> Tokenizers["Tokenizers"]
    end
```

Sources: [package.json:30-31](), [package.json:54-55]()

### Request Flow for Chat Completion

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "OpenAI API Layer"
    participant Engine as "MLCEngine"
    participant Config as "Configuration"
    participant Conversation as "Conversation"
    participant Pipeline as "LLMChatPipeline"
    participant WebGPU as "WebGPU"
    
    Client->>API: chat.completions.create()
    API->>Engine: chatCompletion()
    Engine->>Engine: getLLMStates()
    Engine->>Config: Get configuration
    Engine->>Conversation: Create conversation
    
    alt stream=true
        Engine->>Pipeline: asyncGenerate()
        loop Until generation complete
            Pipeline->>WebGPU: Compute logits
            Pipeline->>Pipeline: sampleToken()
            Pipeline-->>Client: yield token
        end
    else stream=false
        Engine->>Pipeline: _generate()
        loop Until completion
            Pipeline->>WebGPU: Compute logits
            Pipeline->>Pipeline: sampleToken()
        end
        Pipeline-->>Client: return complete response
    end
```

Sources: [package.json:30-31]()

## Key Development Tasks

### Adding a New Model

To add support for a new model in WebLLM, you need to:

1. Compile the model using MLC LLM
2. Add model configuration in the model registry
3. Implement tokenizer support if needed

For detailed instructions on compiling and adding custom models, refer to the [Adding Models](#7.1) documentation.

Sources: [docs/developer/add_models.rst]()

### Extending Worker Functionality

WebLLM supports different execution environments through workers:

```mermaid
graph TD
    subgraph "MLCEngine Implementations"
        MainThread["MainThreadMLCEngine"]
        WebWorker["WebWorkerMLCEngine"]
        ServiceWorker["ServiceWorkerMLCEngine"]
    end
    
    subgraph "Worker Files"
        MainThread --> EngineFile["src/engine.ts"]
        WebWorker --> WorkerFile["src/web_worker.ts"]
        ServiceWorker --> ServiceFile["src/service_worker.ts"]
    end
    
    subgraph "Usage Examples"
        EngineFile --> SimpleEx["examples/simple-chat"]
        WorkerFile --> ComplexEx["examples/next-simple-chat"] 
        ServiceFile --> ChromeEx["examples/chrome-extension"]
    end
```

Sources: [package.json:35-36]()

### Implementing Advanced Features

WebLLM supports advanced features such as:

- Function calling
- JSON mode
- Logit processors (for custom token generation logic)

Each of these features has an example implementation in the `examples/` directory.

## Working with Dependencies

WebLLM has the following key dependencies:

| Dependency | Purpose | Version |
|------------|---------|---------|
| @mlc-ai/web-runtime | TVM.js runtime for WebGPU execution | 0.18.0-dev2 |
| @mlc-ai/web-tokenizers | Tokenizer implementations | ^0.1.5 |
| @mlc-ai/web-xgrammar | Grammar support for structured generation | 0.1.0 |
| loglevel | Logging utility | ^1.9.1 |

Sources: [package.json:29-59]()

## Contributing to Documentation

WebLLM's documentation is built using Sphinx:

1. Install documentation dependencies:
   ```bash
   cd docs
   pip install -r requirements.txt
   ```

2. Build the documentation:
   ```bash
   make html
   ```

3. View the documentation in your browser:
   ```bash
   cd _build/html
   python -m http.server
   ```

Sources: [docs/README.md](), [docs/requirements.txt](), [docs/Makefile]()

## Deployment Workflow

### Building and Deploying the Documentation Site

The documentation site is automatically built and deployed through GitHub Actions:

```mermaid
graph TD
    Push["Push to main branch"] --> GHAction["GitHub Action: build-site.yaml"]
    GHAction --> BuildDocs["Build Sphinx docs"]
    GHAction --> BuildSite["Build Jekyll site"]
    BuildDocs --> Merge["Merge docs into site/_site"]
    BuildSite --> Merge
    Merge --> DeployGH["Deploy to GitHub Pages"]
```

Sources: [.github/workflows/build-site.yaml](), [scripts/gh_deploy_site.sh]()

### Releasing a New Version

To release a new version of WebLLM:

1. Update version in `package.json`
2. Run tests and build
3. Publish to npm

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Build fails | TypeScript errors | Check error messages and fix type issues |
| WebGPU not available | Browser doesn't support WebGPU | Use Chrome with WebGPU enabled |
| Model loading fails | Missing or corrupted model files | Check browser console for specific errors |
| Worker communication errors | CORS issues or worker initialization | Ensure proper CORS configuration in your web server |

## Contributing Guidelines

When contributing to WebLLM:

1. Fork the repository
2. Create a feature branch
3. Make your changes following code standards
4. Write tests for your changes
5. Submit a pull request

By following this developer guide, you should be equipped to contribute to the WebLLM project effectively or build custom applications using the WebLLM codebase.

---

