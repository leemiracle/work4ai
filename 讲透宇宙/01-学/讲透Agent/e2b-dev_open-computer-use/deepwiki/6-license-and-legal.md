<!-- source: DeepWiki mcp.deepwiki.com · repo e2b-dev/open-computer-use · page 6 License and Legal · fetched 2026-11-13 -->

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/architecture-light.png](assets/architecture-light.png)

</details>



This document provides essential information about the licensing terms, legal considerations, and compliance requirements for the Open Computer Use project. It covers the project's license, third-party dependencies, API usage considerations, and important disclaimers.

## Project License

The Open Computer Use project is licensed under the Apache License, Version 2.0 (Apache 2.0). This is a permissive open-source license that allows for free use, modification, and distribution of the software, subject to certain conditions.

```mermaid
flowchart TD
    subgraph "Apache License 2.0 - Key Components"
        A["License Grant"] --> B["Copyright License"]
        A --> C["Patent License"]
        D["Conditions"] --> E["Attribution"]
        D --> F["Modification Notice"]
        D --> G["License Copy"]
        H["Limitations"] --> I["Trademark Use"]
        H --> J["Liability"]
        H --> K["Warranty"]
    end
```

Sources: [LICENSE:1-201]()

### License Terms Summary

The Apache License 2.0 grants the following permissions:

- **Use**: You can freely use the software for any purpose
- **Modification**: You can modify the software
- **Distribution**: You can distribute the original or modified versions
- **Patent Rights**: Contributors grant patent rights for their contributions

The license requires that you:

- Include a copy of the license when redistributing the software
- Clearly mark any changes you make to the files
- Preserve copyright notices and attributions

The license explicitly does not grant:

- Trademark rights to use the names of contributors
- Any warranty or guarantee for the software

The full text of the license can be found in the [LICENSE]() file in the project repository.

Sources: [LICENSE:1-201]()

## Copyright Information

The Open Computer Use project is copyrighted by FoundryLabs, Inc. as stated in the license file:

```
Copyright 2024 FoundryLabs, Inc.
```

Sources: [LICENSE:189-189]()

## Third-Party Dependencies and Services

The Open Computer Use project relies on several third-party components and services, each with its own licensing terms. When using this project, you must comply with both the Open Computer Use license and the licenses of all dependencies.

### Key External Services

```mermaid
graph TD
    subgraph "External Services"
        E2B["E2B Desktop Sandbox"] 
        LLM["LLM Providers"]
    end
    
    subgraph "LLM Providers"
        OpenAI["OpenAI"]
        Anthropic["Anthropic"]
        Google["Google Gemini"]
        Fireworks["Fireworks"]
        Groq["Groq"]
        Mistral["Mistral AI"]
        OR["OpenRouter"]
        HF["HuggingFace Spaces"]
        MS["Moonshot"]
        DS["DeepSeek"]
        Llama["Llama API"]
    end
    
    User --> E2B
    User --> LLM
```

Sources: [README.md:9-11](), [README.md:35-51]()

### Software Dependencies

The project depends on several software libraries and tools, including:

- Python 3.10 or later
- Poetry (package management)
- FFmpeg (media processing)
- Various Python packages specified in the project configuration

Each of these dependencies is subject to its own license terms, which must be respected when using, modifying, or distributing the Open Computer Use project.

Sources: [README.md:59-60](), [README.md:68-69]()

## API Usage Considerations

The Open Computer Use project integrates with multiple external APIs, and proper legal use of these APIs requires adherence to their respective terms of service.

```mermaid
flowchart TD
    subgraph "API Key Usage Flow"
        Config["Configuration (.env file)"] --> KeyStorage["API Key Storage"]
        KeyStorage --> APIClient["API Client"]
        APIClient --> Provider["LLM Provider"]
        Provider --> Service["External Service"]
    end
```

Sources: [README.md:88-108]()

### API Key Requirements

The following API keys may be required depending on your configuration:

| API Provider | Environment Variable | Required For |
|--------------|----------------------|-------------|
| E2B | E2B_API_KEY | Core sandbox functionality |
| Fireworks | FIREWORKS_API_KEY | Llama models |
| OpenRouter | OPENROUTER_API_KEY | Various LLM models |
| Llama API | LLAMA_API_KEY | Llama models |
| Groq | GROQ_API_KEY | Llama models |
| Google | GEMINI_API_KEY | Gemini models |
| OpenAI | OPENAI_API_KEY | GPT models |
| Anthropic | ANTHROPIC_API_KEY | Claude models |
| Moonshot | MOONSHOT_API_KEY | Moonshot models |
| Hugging Face | HF_TOKEN | Gradio rate limit bypass |

Sources: [README.md:88-108]()

### Terms of Service Compliance

When using these APIs, you must comply with each provider's terms of service, which typically include:

1. Usage limitations and rate limits
2. Content policies regarding generated outputs
3. Data handling and privacy requirements
4. Billing and payment terms
5. Intellectual property considerations for model outputs

It is your responsibility to review and comply with the current terms of service for each API provider you use with the Open Computer Use project.

## Contributions and Licensing

When contributing to the Open Computer Use project, your contributions are subject to the same Apache License 2.0 terms as the original code. As specified in the license:

> Unless You explicitly state otherwise, any Contribution intentionally submitted for inclusion in the Work by You to the Licensor shall be under the terms and conditions of this License, without any additional terms or conditions.

This means that by submitting contributions (such as pull requests), you agree to license your contributions under the Apache License 2.0.

Sources: [LICENSE:130-135]()

```mermaid
sequenceDiagram
    participant Contributor
    participant Project as "Open Computer Use Project"
    participant License as "Apache License 2.0"
    
    Contributor->>Project: Submit contribution
    Note over Contributor,Project: Implicit license grant
    Project->>License: Contribution falls under license
    License-->>Contributor: Grants rights to others
    License-->>Project: Maintains consistent licensing
```

Sources: [LICENSE:130-135](), [README.md:53-53]()

## Disclaimer and Limitations of Liability

As stated in the Apache License 2.0, the Open Computer Use project is provided "AS IS" without warranties of any kind. Key disclaimers include:

### No Warranty

The software is provided without warranties or conditions of:
- Title
- Non-infringement
- Merchantability
- Fitness for a particular purpose

### Limitation of Liability

Contributors are not liable for damages arising from the use of the software, including:
- Direct, indirect, special, incidental, or consequential damages
- Loss of goodwill
- Work stoppage
- Computer failure or malfunction
- Any other commercial damages or losses

Users of the Open Computer Use project assume all risks associated with its use.

Sources: [LICENSE:143-163]()

## Legal Considerations for Automated Computer Use

When using the Open Computer Use system to automate computer interactions, be aware of potential legal considerations:

1. **Website Terms of Service**: Automated access to websites may violate terms of service
2. **Data Privacy**: Processing of data through LLMs may be subject to data protection regulations
3. **Content Generation**: Generated content may have intellectual property implications
4. **Security and Access**: Automated systems should not circumvent security measures

## Additional Resources

For information about system configuration, refer to [Configuration](#1.3).

For details about LLM integration, see [LLM Integration](#4).

For developer guidelines on extending the system, refer to [Developer Guide](#5).