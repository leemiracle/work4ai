<!-- source: DeepWiki mcp.deepwiki.com · repo fuergaosi233/wechat-chatgpt · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-docker-hub.yml](.github/workflows/publish-docker-hub.yml)
- [.gitignore](.gitignore)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/.gitignore](public/.gitignore)
- [src/interface.ts](src/interface.ts)

</details>



This document provides comprehensive information for developers who want to understand, modify, or contribute to the WeChat-ChatGPT codebase. It covers the project structure, development environment setup, build process, and contribution guidelines.

For information about deploying the application, see [Deployment](#4), and for usage instructions, see [Usage Guide](#5).

## 1. Project Structure

The WeChat-ChatGPT project is organized as a TypeScript Node.js application with a clear separation of concerns. Below is an overview of the key files and directories:

```mermaid
flowchart TD
    subgraph "Project Structure"
        direction TB
        Root["wechat-chatgpt/"]
        SRC["src/"]
        Public["public/"]
        Config[".env & configuration files"]
        GitHub[".github/"]
        
        Root --> SRC
        Root --> Public
        Root --> Config
        Root --> GitHub
        Root --> Package["package.json"]
        
        SRC --> Main["main.ts\nEntry point"]
        SRC --> Bot["bot.ts\nChatGPTBot implementation"]
        SRC --> OpenAI["openai.ts\nOpenAI services"]
        SRC --> DataStorage["data.ts\nMemory system"]
        SRC --> ConfigModule["config.ts\nConfiguration"]
        SRC --> Interface["interface.ts\nType definitions"]
        SRC --> Utils["utils.ts\nUtility functions"]
    end
```

Sources: [package.json:1-43](), [src/interface.ts:1-17]()

### 1.1 Core Files and Their Purposes

| File | Purpose |
|------|---------|
| src/main.ts | Entry point that initializes the Wechaty SDK and the ChatGPTBot |
| src/bot.ts | Core implementation of the bot that handles messages and commands |
| src/openai.ts | Integration with OpenAI services (ChatGPT, DALL-E, Whisper) |
| src/config.ts | Configuration management using environment variables |
| src/data.ts | Memory/storage system for conversation history |
| src/interface.ts | TypeScript interfaces and type definitions |
| src/utils.ts | Utility functions used across the application |

Sources: [src/interface.ts:1-17](), [package.json:5-6]()

## 2. Development Environment Setup

### 2.1 Prerequisites

Before setting up the development environment, ensure you have the following installed:

- Node.js (v16 or later)
- npm (v7 or later)
- Git

### 2.2 Local Development Setup

```mermaid
flowchart LR
    Clone["Clone Repository"] --> Install["Install Dependencies"]
    Install --> Configure["Configure Environment"]
    Configure --> Run["Run Development Server"]
```

1. **Clone the repository**:
   ```bash
   git clone https://github.com/fuergaosi233/wechat-chatgpt.git
   cd wechat-chatgpt
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Configure environment variables**:
   - Create a `.env` file in the project root based on the example configuration
   - Set your OpenAI API key and other required configurations

4. **Start the development server**:
   ```bash
   npm run dev
   ```

Sources: [package.json:7-10](), [.gitignore:80-84]()

## 3. Building and Running

The project uses TypeScript, which needs to be compiled to JavaScript before it can be run in a production environment.

### 3.1 Build Commands

```bash
# Build the project
npm run build

# Run the built project
node dist/main.js
```

The build process compiles TypeScript files from the `src` directory into JavaScript files in the `dist` directory.

Sources: [package.json:7-10](), [package.json:5-6]()

### 3.2 Development Server

During development, you can use the `dev` script, which uses `nodemon` to automatically restart the server when changes are detected:

```bash
npm run dev
```

This command watches for changes in the `src` directory and restarts the server accordingly.

Sources: [package.json:8](), [package.json:31-41]()

## 4. Project Architecture

The WeChat-ChatGPT system follows a modular architecture that separates concerns and makes the codebase maintainable.

### 4.1 Component Relationships

```mermaid
graph TB
    Main["main.ts\nEntry Point"] --> Wechaty["Wechaty SDK\nWeChat Interface"]
    Main --> Bot["bot.ts\nChatGPTBot"]
    
    Bot --> OpenAI["openai.ts\nAPI Integration"]
    Bot --> ConfigModule["config.ts\nEnvironment Config"]
    Bot --> Storage["data.ts\nMemory System"]
    
    OpenAI --> ConfigModule
    OpenAI --> Storage
    
    ConfigModule --> Interface["interface.ts\nType Definitions"]
    Storage --> Interface
    
    subgraph "External Dependencies"
        Wechaty
        OpenAIAPI["OpenAI API"]
    end
    
    OpenAI --> OpenAIAPI
```

The architecture follows a clear separation of concerns:
- `main.ts` initializes the application
- `bot.ts` processes messages and commands
- `openai.ts` handles interactions with OpenAI services
- `config.ts` manages application configuration
- `data.ts` provides persistence for conversation state
- `interface.ts` defines data structures and interfaces

Sources: [package.json:5-6](), [src/interface.ts:1-17]()

### 4.2 Message Processing Flow

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Wechaty as "wechaty.ts"
    participant Bot as "bot.ts"
    participant DB as "data.ts"
    participant OpenAI as "openai.ts"
    
    User->>Wechaty: Send message
    Wechaty->>Bot: onMessage(message)
    
    alt is Audio Message
        Bot->>OpenAI: transcribeAudio()
        OpenAI-->>Bot: transcription
    else is Command Message
        Bot->>DB: processCommand()
    else is Image Generation Request
        Bot->>OpenAI: generateImage()
        OpenAI-->>Bot: image URL
    else is ChatGPT Request
        Bot->>DB: getHistory()
        Bot->>OpenAI: chatCompletion()
        OpenAI-->>Bot: GPT response
        Bot->>DB: saveHistory()
    end
    
    Bot->>User: Send response
```

This diagram illustrates how different types of messages are processed by the system, showing the flow through the various components.

Sources: [package.json:13-22]()

## 5. Configuration System

The application is configured using environment variables, which can be set directly or through a `.env` file.

### 5.1 Configuration Properties

The `IConfig` interface in `interface.ts` defines the configuration properties used by the application:

```typescript
export interface IConfig {
  api?: string;
  openai_api_key: string;
  model: string;
  chatTriggerRule: string;
  disableGroupMessage: boolean;
  temperature: number;
  blockWords: string[];
  chatgptBlockWords: string[];
  chatPrivateTriggerKeyword: string;
}
```

These properties control the behavior of the bot, including:
- OpenAI API integration
- Chat triggering rules
- Content filtering
- Model parameters

Sources: [src/interface.ts:3-13](), [.gitignore:80-84]()

## 6. Extending the System

The modular nature of the codebase makes it relatively straightforward to extend with new functionality.

### 6.1 Adding New Command Handlers

To add a new command to the system:

1. Locate the command handling logic in the `bot.ts` file
2. Add a new command case in the command processing switch statement
3. Implement the command logic, potentially interacting with other modules

### 6.2 Integrating Additional OpenAI Features

To integrate additional OpenAI services:

1. Add new methods to the OpenAI service class in `openai.ts`
2. Update necessary interfaces in `interface.ts`
3. Add command handling in `bot.ts` to expose the new functionality

```mermaid
graph TB
    Feature["New Feature Idea"] --> Interface["Update Interfaces\ninterface.ts"]
    Feature --> OpenAI["Add API Integration\nopenai.ts"]
    Feature --> Bot["Add Command Handling\nbot.ts"]
    Interface --> Test["Test Implementation"]
    OpenAI --> Test
    Bot --> Test
```

Sources: [src/interface.ts:1-17](), [package.json:13-22]()

## 7. Contribution Guidelines

### 7.1 Code Style and Standards

- The project uses TypeScript with strict type checking
- Follow the existing code style and patterns
- Ensure all functions and classes have appropriate JSDoc comments
- Maintain type safety by using proper interfaces and type annotations

### 7.2 Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-new-feature`)
3. Commit your changes (`git commit -am 'Add some feature'`)
4. Push to the branch (`git push origin feature/my-new-feature`)
5. Create a new Pull Request

### 7.3 Continuous Integration

The project uses GitHub Actions for CI/CD. The workflow defined in `.github/workflows/publish-docker-hub.yml` automatically builds and publishes Docker images when:
- Changes are pushed to specific branches
- New releases are published

This ensures that the Docker image is always up-to-date with the latest code.

Sources: [.github/workflows/publish-docker-hub.yml:1-46]()

## 8. Development Tips

### 8.1 Debugging

For local development, you can enable verbose logging by setting appropriate environment variables:

```bash
DEBUG=wechaty* npm run dev
```

This will provide detailed logs of Wechaty's operation, which can be helpful for troubleshooting.

### 8.2 Working with the Memory System

The memory system in `data.ts` manages conversation history. When implementing features that interact with conversation state:

1. Use the existing storage methods to retrieve and update history
2. Be mindful of token limits when working with ChatGPT
3. Consider the performance implications of large conversation histories

Sources: [package.json:31-41]()

## 9. Common Development Tasks

### 9.1 Updating Dependencies

To update project dependencies:

```bash
npm update
```

For major version updates, review the change logs of the updated packages to ensure compatibility.

### 9.2 Adding New Dependencies

When adding new dependencies, consider:

- The package size and impact on the application's footprint
- Compatibility with existing dependencies
- License considerations

```bash
npm install --save <package-name>
```

For development dependencies:

```bash
npm install --save-dev <package-name>
```

Sources: [package.json:13-29]()

## Conclusion

This development guide provides the essential information needed to understand, modify, and contribute to the WeChat-ChatGPT project. By following the architecture and patterns established in the codebase, you can effectively extend the system with new features while maintaining its maintainability and robustness.