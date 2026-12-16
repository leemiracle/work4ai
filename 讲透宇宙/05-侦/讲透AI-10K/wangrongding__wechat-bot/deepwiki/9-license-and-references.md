<!-- source: DeepWiki mcp.deepwiki.com · repo wangrongding/wechat-bot · page 9 License and References · fetched 2026-11-19 -->

# License and References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [RECORD.md](RECORD.md)
- [sponsors/server.jpg](sponsors/server.jpg)
- [src/deepseek-free/__test__.js](src/deepseek-free/__test__.js)

</details>



This page provides comprehensive information about the licensing terms for the WeChat Bot project and references to external services, resources, and platforms that are integral to the system. For information about system architecture and technical implementation details, see [Core Architecture](#4).

## License Information

WeChat Bot is distributed under the MIT License, a permissive open-source license that allows for extensive freedom in using, modifying, and distributing the software.

### MIT License Structure

**Title: MIT License Structure**
```mermaid
graph TB
    subgraph MITLicense["MIT License Components"]
        Rights["Permission Rights"]
        Conditions["License Conditions"]
        Disclaimer["Warranty Disclaimer"]
    end
    
    Rights --> Use["Right to use"]
    Rights --> Copy["Right to copy"]
    Rights --> Modify["Right to modify"]
    Rights --> Distribute["Right to distribute"]
    Rights --> Sublicense["Right to sublicense"]
    Rights --> Sell["Right to sell copies"]
    
    Conditions --> Notice["Include copyright notice"]
    Conditions --> Permission["Include permission notice"]
    
    Disclaimer --> AsIs["Software provided AS IS"]
    Disclaimer --> NoLiability["No liability for damages"]
```

The MIT License grants users the following rights:
- Use the software for any purpose
- Modify the software
- Distribute the software
- Sublicense the software
- Sell copies of the software

Under the following conditions:
- The original copyright notice must be included
- The permission notice must be included

With the disclaimer that the software is provided "as is" without warranty of any kind.

The full license text can be found in the [LICENSE.md]() file at the root of the repository.

Sources: [LICENSE.md:1-10](), [README.md:307-309]()

## AI Service Integrations

The WeChat Bot integrates with multiple AI services through a central routing mechanism to provide natural language processing capabilities.

### AI Service Architecture

**Title: AI Service Integration Architecture**
```mermaid
graph TB
    subgraph WechatBotCore["WeChat Bot Core System"]
        Router["serve.js:getServe()"]
    end
    
    subgraph AIServices["AI Service Implementations"]
        ChatGPT["OpenAI/ChatGPT"]
        Deepseek["Deepseek"]
        Kimi["Kimi"]
        Xunfei["Xunfei"]
        DeepseekFree["Deepseek Free"]
        AI302["302AI"]
        Dify["Dify"]
        Ollama["Ollama"]
        Tongyi["Tongyi Qianwen"]
        Claude["Claude"]
    end
    
    Router -->|"serviceType='ChatGPT'"| ChatGPT
    Router -->|"serviceType='deepseek'"| Deepseek
    Router -->|"serviceType='Kimi'"| Kimi
    Router -->|"serviceType='Xunfei'"| Xunfei
    Router -->|"serviceType='deepseek-free'"| DeepseekFree
    Router -->|"serviceType='302AI'"| AI302
    Router -->|"serviceType='dify'"| Dify
    Router -->|"serviceType='ollama'"| Ollama
    Router -->|"serviceType='tongyi'"| Tongyi
    Router -->|"serviceType='claude'"| Claude
    
    ChatGPT --> OpenAIAPI["OpenAI API"]
    Deepseek --> DeepseekAPI["Deepseek API"]
    Kimi --> KimiAPI["Kimi API"]
    Xunfei --> XunfeiAPI["Xunfei API"]
    DeepseekFree --> DeepseekFreeAPI["Deepseek Free API"]
    AI302 --> AI302API["302AI API"]
    Dify --> DifyAPI["Dify API"]
    Ollama --> OllamaAPI["Ollama API"]
    Tongyi --> TongyiAPI["Tongyi API"]
    Claude --> ClaudeAPI["Claude API"]
```

The AI service architecture uses a central routing function `getServe()` in `serve.js` that selects the appropriate AI service implementation based on the provided `serviceType`. Each service implementation handles communication with its respective external API. For detailed information on each integration, see [AI Service Integration](#6).

Sources: [README.md:25-128]()

### Supported AI Services

| Service | Description | API Documentation | Environment Variables |
|---------|-------------|-------------------|----------------------|
| Deepseek | LLM service by Deepseek | [Deepseek Platform](https://platform.deepseek.com/usage) | `DEEPSEEK_FREE_TOKEN` |
| ChatGPT | OpenAI's language model | [OpenAI Platform](https://platform.openai.com/settings/organization/api-keys) | `OPENAI_API_KEY` |
| Tongyi Qianwen | Alibaba Cloud's AI service | [Alibaba Cloud](https://dashscope.aliyuncs.com/compatible-mode/v1) | `TONGYI_API_KEY`, `TONGYI_URL`, `TONGYI_MODEL` |
| Xunfei | iFLYTEK's language model | [Xunfei Console](https://console.xfyun.cn/services/bm35) | Xunfei-specific keys |
| Kimi | Moonshot AI's service | [Moonshot Platform](https://platform.moonshot.cn/console/api-keys) | Kimi-specific keys |
| Dify | AI application platform | [Dify.AI](https://dify.ai/) | `DIFY_API_KEY`, `DIFY_URL` |
| Ollama | Local AI service | Local deployment | `OLLAMA_URL`, `OLLAMA_MODEL`, `OLLAMA_SYSTEM_MESSAGE` |
| 302.AI | AI aggregation platform | [302.AI Dashboard](https://dash.302.ai/apis/list) | `_302AI_API_KEY`, `_302AI_MODEL` |
| Claude | Anthropic's AI assistant | [Anthropic Console](https://console.anthropic.com) | `CLAUDE_API_KEY`, `CLAUDE_API_VERSION`, `CLAUDE_MODEL`, `CLAUDE_SYSTEM` |

Sources: [README.md:25-128]()

## External Resources and References

### API and Development Resources

The project references several external API resources and platforms that can be used for development:

1. **gpt4free** - A repository providing access to GPT-4-like models: [GitHub Repository](https://github.com/xtekky/gpt4free)
2. **chatanywhere** - A platform offering free GPT API services: [GitHub Repository](https://github.com/chatanywhere/GPT_API_free)

Sources: [README.md:130-133]()

### Technical Framework References

The WeChat Bot is built upon two primary technical frameworks:

1. **OpenAI ChatGPT** - A language model based on the GPT architecture, designed for natural language processing and conversation. It remembers conversation context and generates responses based on pre-learned knowledge.

2. **Wechaty** - A Node.js library facilitating integration with WeChat to implement chatbot functionality. It provides a simplified interface for building applications that interact with WeChat users.

Related documentation:
- [OpenAI Documentation](https://openai.com/blog/chatgpt/)
- [Wechaty Documentation](https://wechaty.js.org/)
- [Wechaty Chatbot Examples](https://wechaty.js.org/docs/examples/chatbot/)
- [Wechaty Tutorials](https://wechaty.js.org/docs/tutorials/chatbot-tutorial/)

Sources: [RECORD.md:3-30]()

## Community References

### Contribution Process

**Title: Contribution Workflow**
```mermaid
graph LR
    subgraph ContributionProcess["GitHub Contribution Process"]
        Developer["Repository User"]
        Fork["Fork Repository"]
        Implement["Implement AI Service Integration"]
        PR["Submit Pull Request"]
        Review["Code Review"]
        Merge["Merge to Main Branch"]
    end
    
    Developer --> Fork
    Fork --> Implement
    Implement --> PR
    PR --> Review
    Review --> Merge
```

The project welcomes contributions, especially for integrating additional AI services. The README specifically encourages developers to submit PRs to connect more AI services and improve functionality.

Sources: [README.md:14-21]()

### Project Status and Recognition

The WeChat Bot project has gained significant recognition in the developer community:

- Featured on GitHub Trending 27 times
- Reached the #1 position on GitHub Trending on February 13, 2023
- Has a growing community of contributors as displayed in the README

The project maintains a Star History Chart showing its growth over time.

Sources: [README.md:302-305]()

### Sponsors

The project lists 302.AI as a primary sponsor, an enterprise-level AI application platform that provides on-demand services with an open-source ecosystem.

Sources: [README.md:135-157]()

## Testing References

For testing the integration with AI services like DeepSeek Free, the project includes test files such as `src/deepseek-free/__test__.js`. These files provide examples of how to interact with the various AI services programmatically.

Sources: [src/deepseek-free/__test__.js:1-10]()