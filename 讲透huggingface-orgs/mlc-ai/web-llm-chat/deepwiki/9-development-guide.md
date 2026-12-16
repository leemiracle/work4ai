<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm-chat · page 9 Development Guide · fetched 2026-11-18 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [public/prompts.json](public/prompts.json)
- [scripts/fetch-prompts.mjs](scripts/fetch-prompts.mjs)
- [tsconfig.json](tsconfig.json)

</details>



This guide is intended for developers who want to contribute to the WebLLM Chat project. It provides information on setting up your development environment, understanding the project architecture, and contributing effectively to the codebase. For an overview of the system functionality, see [Overview](#1).

## Environment Setup

### Prerequisites

- Node.js
- Yarn package manager
- Git

### Setting up the Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/mlc-ai/web-llm-chat.git
   cd web-llm-chat
   ```

2. Configure local environment variables:
   Create a `.env.local` file in the root directory.

3. Install dependencies and start the development server:
   ```bash
   yarn install
   yarn dev
   ```

The development server will run at http://localhost:3000.

Sources: [README.md:47-55]()

## Project Structure

The WebLLM Chat codebase follows a typical Next.js structure with React components and Zustand state management.

```
web-llm-chat/
├── app/                  # Next.js application code
├── components/           # React UI components
├── public/               # Static assets
│   └── prompts.json      # Prompt templates
├── scripts/              # Utility scripts
├── stores/               # Zustand state management
└── .github/              # GitHub configuration
```

### Key Components Overview

```mermaid
graph TD
    subgraph "Client-Side Architecture"
        UI["React Components"]
        Stores["Zustand Stores"]
        WebLLMClient["WebLLMClient"]
        MLCLLMClient["MLCLLMClient"]
        
        UI <--> Stores
        Stores <--> WebLLMClient
        Stores <--> MLCLLMClient
    end
    
    WebLLMClient <--> WebGPU["WebGPU"]
    MLCLLMClient <--> RemoteAPI["MLC-LLM REST API"]
    
    WebGPU --> LocalInference["Local Model Inference"]
    RemoteAPI --> RemoteInference["Remote Model Inference"]
```

Sources: [README.md:17-31]()

## State Management

WebLLM Chat uses Zustand for state management. Understanding these stores is essential for development:

```mermaid
graph TD
    subgraph "Zustand State Management"
        ChatStore["useChatStore<br/>(Chat sessions & messages)"]
        ConfigStore["useAppConfig<br/>(App & model settings)"]
        PromptStore["usePromptStore<br/>(Prompt templates)"]
        TemplateStore["useTemplateStore<br/>(Chat contexts)"]
        
        ConfigStore --> ChatStore
        PromptStore --> ChatUI["Chat Interface"]
        TemplateStore --> ChatStore
    end
    
    ChatStore --> LLMClients["LLM Clients"]
    LLMClients --> ChatStore
    
    ChatUI --> ChatStore
    ChatUI --> ConfigStore
```

These stores persist state to localStorage and provide a central source of truth for the application.

## Build and Deployment

### Local Builds

```bash
# Standard production build
yarn build

# Static site export
yarn export
```

### Docker Deployment

```bash
# Build Docker image
docker build -t webllm_chat .

# Run container
docker run -d -p 3000:3000 webllm_chat

# With proxy configuration
docker run -d -p 3000:3000 \
   -e PROXY_URL=http://localhost:7890 \
   webllm_chat
```

Sources: [README.md:57-83](), [Dockerfile:1-54]()

## Development Workflow

### Chat System Data Flow

Understanding how data flows through the application is essential for development:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Chat UI"
    participant Store as "useChatStore"
    participant Client as "LLM Client"
    participant Model as "Language Model"
    
    User->>UI: Enter message
    UI->>Store: onUserInput(message)
    Store->>Store: Create user message
    Store->>Store: Create bot message
    Store->>Store: Build context with history
    Store->>Client: Send request with context
    Client->>Model: Process request
    
    loop For each token
        Model-->>Client: Stream token
        Client-->>Store: Update via callback
        Store-->>UI: Update UI with partial response
    end
    
    Model-->>Client: Complete response
    Client-->>Store: Finalize response
    Store-->>UI: Display complete response
```

## Contributing Guidelines

### Submitting Issues

When reporting bugs:
- Use the bug report template
- Provide clear steps to reproduce
- Include environment information
- Attach screenshots if applicable

For feature requests:
- Use the feature request template
- Describe the problem and proposed solution
- Explain alternatives you've considered

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-130](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-54]()

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request
6. Address feedback from reviewers

## Common Development Tasks

### Adding a New UI Component

1. Create a new component file in the appropriate directory
2. Implement the component using React and TypeScript
3. Import and use the component where needed
4. Update state management if necessary

### Working with LLM Integration

WebLLM Chat supports two ways to integrate LLMs:

| Integration Type | Description | Use Case |
|------------------|-------------|----------|
| WebLLM Client | Runs models directly in browser using WebGPU | Privacy-focused local inference |
| MLC-LLM REST API | Connects to remote inference endpoints | Custom models, more powerful inference |

To add support for a new model:
1. For WebLLM: Ensure compatibility with the WebLLM framework
2. For MLC-LLM API: Configure the endpoint in the app settings

Sources: [README.md:33-46]()

### Updating Prompts

The system includes built-in prompts for users. To update these:

1. Modify `public/prompts.json` directly, or
2. Update and run the `scripts/fetch-prompts.mjs` script:

```bash
node scripts/fetch-prompts.mjs
```

The script fetches prompts from external sources and formats them for the application.

Sources: [scripts/fetch-prompts.mjs:1-77](), [public/prompts.json:1-1058]()

## TypeScript Configuration

The project uses TypeScript with specific configuration:

```json
{
  "compilerOptions": {
    "target": "ES2015",
    "types": ["@serwist/next/typings", "@webgpu/types"],
    "lib": ["dom", "dom.iterable", "esnext", "webworker"],
    "paths": {
      "@/*": ["./*"]
    }
  }
}
```

When developing, use the `@/*` path alias for imports to maintain consistency with the codebase.

Sources: [tsconfig.json:1-36]()

## Testing and Debugging

While not explicitly documented in the provided files, we recommend:

- Using React DevTools for component debugging
- Chrome/Firefox DevTools for WebGPU debugging
- Console logging for runtime analysis
- Testing across multiple browsers for WebGPU compatibility

## Community Resources

- WebLLM Repository: https://github.com/mlc-ai/web-llm
- Discord Community: https://discord.gg/9Xpy2HGBuD
- MLC-LLM Documentation: https://llm.mlc.ai/

Join the community to ask questions and collaborate with other developers!

Sources: [README.md:85-93]()