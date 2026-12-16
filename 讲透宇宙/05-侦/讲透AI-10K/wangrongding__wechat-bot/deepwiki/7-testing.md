<!-- source: DeepWiki mcp.deepwiki.com · repo wangrongding/wechat-bot · page 7 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/wechaty/testMessage.js](src/wechaty/testMessage.js)

</details>



This document provides detailed information on how to test the wechat-bot system and its various components. It covers built-in test scripts, methods for testing AI service integrations, and guidelines for verifying system functionality. For troubleshooting issues during testing, see [Troubleshooting](#8).

## Test Scripts Overview

The wechat-bot provides several npm scripts for testing various components of the system. These are defined in the package.json file and can be executed using npm.

| Script Name | Command | Purpose |
|-------------|---------|---------|
| `test` | `npm test` | Launches the interactive AI service testing utility |
| `test-openai` | `npm run test-openai` | Tests only the OpenAI/ChatGPT integration |
| `test-xunfei` | `npm run test-xunfei` | Tests only the Xunfei integration |
| `test-kimi` | `npm run test-kimi` | Tests only the Kimi integration |
| `test-dify` | `npm run test-dify` | Tests only the Dify integration |

Sources: [package.json:10-15]()

## Interactive Test Utility

The main test utility (`testMessage.js`) provides an interactive command-line interface for testing any of the integrated AI services. This is the primary tool for verifying that your AI service configurations are working properly.

### Test Utility Flow

```mermaid
flowchart TD
    A["npm test command"] --> B["testMessage.js"]
    B --> C["Service Selection Menu"]
    C --> D["handleRequest()"]
    
    D -->|"ChatGPT"| E1["getGptReply()"]
    D -->|"Kimi"| E2["getKimiReply()"]
    D -->|"Xunfei"| E3["getXunfeiReply()"]
    D -->|"deepseek-free"| E4["getDeepSeekFreeReply()"]
    D -->|"302AI"| E5["get302AiReply()"]
    D -->|"dify"| E6["getDifyReply()"]
    D -->|"ollama"| E7["getOllamaReply()"]
    
    E1 --> F["Display Response"]
    E2 --> F
    E3 --> F
    E4 --> F
    E5 --> F
    E6 --> F
    E7 --> F
```

Sources: [src/wechaty/testMessage.js:12-75](), [src/wechaty/testMessage.js:76-105]()

### Using the Interactive Test Utility

1. Run the test command:
   ```
   npm test
   ```

2. A service selection menu will appear:
   ```
   ? 请先选择服务类型 (Use arrow keys)
   > ChatGPT
     Kimi
     Xunfei
     deepseek-free
     302AI
     dify
     ollama
   ```

3. Select the AI service you want to test using arrow keys
4. The system will:
   - Check for required environment variables
   - Send a test message to the selected service
   - Display the response if successful, or an error message

Sources: [src/wechaty/testMessage.js:87-94](), [src/wechaty/testMessage.js:95-105]()

## Testing AI Service Integrations

Each AI service integration has specific testing requirements and environment variables that must be properly configured.

### Service Testing Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "Test CLI"
    participant Service as "AI Service Module"
    participant API as "External AI API"
    
    User->>CLI: Select service to test
    CLI->>CLI: Check environment variables
    
    alt Missing environment variables
        CLI-->>User: Display error message
    else Environment variables present
        CLI->>Service: Call test function with "hello" or "你好!"
        Service->>API: Send request to external API
        API->>Service: Return response
        Service->>CLI: Return formatted response
        CLI-->>User: Display response
    end
```

### Environment Requirements for Testing

For testing to work properly, you must have the appropriate environment variables configured in your `.env` file. Here are the required variables for each service:

| Service | Required Environment Variables |
|---------|-------------------------------|
| ChatGPT | `OPENAI_API_KEY` |
| Kimi | `KIMI_API_KEY` |
| Xunfei | `XUNFEI_APP_ID`, `XUNFEI_API_KEY`, `XUNFEI_API_SECRET` |
| deepseek-free | `DEEPSEEK_FREE_URL`, `DEEPSEEK_FREE_TOKEN`, `DEEPSEEK_FREE_MODEL` |
| 302AI | `_302AI_API_KEY` |
| dify | `DIFY_API_KEY`, `DIFY_URL` |
| ollama | `OLLAMA_URL` |

Sources: [src/wechaty/testMessage.js:16-72]()

## Code Organization for Testing

The testing code is organized into service-specific test files plus a main interactive test utility.

```mermaid
graph TD
    subgraph "Test Entry Points"
        A1["package.json npm scripts"]
        A2["testMessage.js (main test utility)"]
    end
    
    subgraph "Service Test Implementations"
        B1["src/openai/__test__.js"]
        B2["src/xunfei/__test__.js"] 
        B3["src/kimi/__test__.js"]
        B4["src/dify/__test__.js"]
    end
    
    subgraph "Service API Functions"
        C1["getGptReply()"]
        C2["getXunfeiReply()"]
        C3["getKimiReply()"]
        C4["getDeepSeekFreeReply()"]
        C5["get302AiReply()"]
        C6["getDifyReply()"]
        C7["getOllamaReply()"]
    end
    
    A1 -->|"npm test"| A2
    A1 -->|"test-openai"| B1
    A1 -->|"test-xunfei"| B2
    A1 -->|"test-kimi"| B3
    A1 -->|"test-dify"| B4
    
    A2 --> C1
    A2 --> C2
    A2 --> C3
    A2 --> C4
    A2 --> C5
    A2 --> C6
    A2 --> C7
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
    B4 --> C6
```

Sources: [package.json:10-15](), [src/wechaty/testMessage.js:1-9]()

## Best Practices for Testing

### What to Test

1. **AI Service Connectivity**: Verify that the bot can connect to each configured AI service
2. **Response Quality**: Check that responses from AI services meet your expectations
3. **Environment Configuration**: Validate that all required environment variables are set correctly
4. **Error Handling**: Test how the system responds when services are unavailable or return errors

### Testing Workflow

1. **Initial Setup Testing**
   - After installing the bot, run the interactive test utility to verify service configurations
   - Test each AI service you plan to use with your bot

2. **Pre-Deployment Testing**
   - Before deploying to production, test the specific AI service you plan to use as default
   - Verify that authentication is working for that service

3. **Periodic Testing**
   - Regularly test your AI service integrations to ensure they're still functioning
   - API changes or expired tokens can cause services to stop working

## Advanced Testing

While the wechat-bot doesn't include a comprehensive automated testing framework, you can enhance testing by:

1. **Creating Custom Test Scripts**: Write scripts that test specific functionality beyond the basic service tests

2. **End-to-End Testing**: Test the full flow from WeChat message receipt to AI processing and response

3. **Load Testing**: Test the system's performance under heavy load (many simultaneous requests)

Note that implementing these advanced testing methods would require additional development beyond what's provided in the standard repository.

Sources: [package.json:7-16](), [src/wechaty/testMessage.js:1-105]()

---

