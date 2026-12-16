<!-- source: DeepWiki mcp.deepwiki.com · repo fuergaosi233/wechat-chatgpt · page 5 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [src/bot.ts](src/bot.ts)

</details>



This document provides comprehensive instructions for users interacting with the WeChat-ChatGPT integration system after it has been deployed. For deployment instructions, see [Deployment](#4), and for configuration details, see [Configuration](#3).

## User Interaction Overview

The WeChat-ChatGPT system allows you to interact with OpenAI's services (ChatGPT, DALL-E, and Whisper) directly through WeChat. Below is a diagram showing the typical user interaction flow:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "WeChat" as WeChat
    participant "ChatGPTBot" as Bot
    participant "OpenAI Services" as OpenAI

    User->>WeChat: Send message to bot
    WeChat->>Bot: Forward message
    
    alt Text conversation
        Bot->>OpenAI: Process with ChatGPT
        OpenAI-->>Bot: Return response
        Bot->>WeChat: Send ChatGPT response
    else Command (/cmd)
        Bot->>Bot: Process command
        Bot->>WeChat: Send command result
    else Image request (/img)
        Bot->>OpenAI: Process with DALL-E
        OpenAI-->>Bot: Return image URL
        Bot->>WeChat: Send generated image
    else Audio message
        Bot->>OpenAI: Process with Whisper
        OpenAI-->>Bot: Return transcription
        Bot->>WeChat: Send transcribed text
    end
    
    WeChat->>User: Display bot response
```

Sources: [src/bot.ts:231-299](), [README.md:29-45]()

## Basic Chat Features

### Private Chat Interaction

In private chats, you can directly interact with ChatGPT by sending messages. The system's behavior depends on your configuration:

1. **With trigger keyword**: If `CHAT_PRIVATE_TRIGGER_KEYWORD` is set, you must include this keyword in your message to trigger the bot.
2. **Without trigger keyword**: If no keyword is set, all messages will be processed by ChatGPT.

```mermaid
flowchart TD
    A["Send message in private chat"] --> B{"Trigger keyword configured?"}
    B -->|"Yes"| C{"Message contains keyword?"}
    B -->|"No"| D["Message sent to ChatGPT"]
    C -->|"Yes"| D
    C -->|"No"| E["Message ignored"]
    D --> F["Receive ChatGPT response"]
```

Sources: [src/bot.ts:168-185](), [src/bot.ts:217-220]()

### Group Chat Interaction

In group chats, you need to mention the bot by name to trigger a response:

1. Use the format: `@BotName your question` to interact with ChatGPT
2. The bot will respond with your original question and ChatGPT's answer

Note: Group messages can be disabled entirely using the `DISABLE_GROUP_MESSAGE` setting.

```mermaid
flowchart TD
    A["Send message in group chat"] --> B{"Message format: '@BotName question'?"}
    B -->|"Yes"| C{"Group messages enabled?"}
    B -->|"No"| D["Message ignored"]
    C -->|"Yes"| E["Message sent to ChatGPT"]
    C -->|"No"| D
    E --> F["Receive response with original question"]
```

Sources: [src/bot.ts:222-230](), [src/bot.ts:289-295]()

## Command System

The bot responds to several commands that can be used in both private and group chats:

| Command | Description | Example |
|---------|-------------|---------|
| `/cmd help` | Display help information | `/cmd help` |
| `/cmd prompt <PROMPT>` | Set a custom system prompt | `/cmd prompt You are a helpful assistant.` |
| `/cmd clear` | Clear conversation history | `/cmd clear` |
| `/img <PROMPT>` | Generate an image using DALL-E | `/img a cat sitting on a chair` |

```mermaid
flowchart LR
    A["User Command"] --> B{"Command Type"}
    
    B -->|"/cmd help"| C["Display command list"]
    B -->|"/cmd prompt"| D["Set custom prompt for session"]
    B -->|"/cmd clear"| E["Clear conversation history"]
    B -->|"/img"| F["Generate image with DALL-E"]
    
    D --> G["DBUtils.setPrompt()"]
    E --> H["DBUtils.clearHistory()"]
    F --> I["OpenAI DALL-E API"]
```

Sources: [src/bot.ts:54-93](), [src/bot.ts:271-284](), [README.md:178-184]()

## Advanced Features

### Image Generation with DALL-E

You can generate images using OpenAI's DALL-E model by typing `/img` followed by your description:

```
/img a futuristic city with flying cars
```

The bot will process your request and respond with the generated image.

Sources: [src/bot.ts:271-284](), [README.md:42]()

### Audio Transcription with Whisper

The system automatically transcribes voice messages using OpenAI's Whisper API:

1. Send a voice message to the bot
2. The system will save the audio file
3. The audio will be transcribed using Whisper
4. The transcription will be sent back to you

This feature works in both private chats and group chats.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "WeChat" as WeChat
    participant "ChatGPTBot" as Bot
    participant "Whisper API" as Whisper

    User->>WeChat: Send voice message
    WeChat->>Bot: Process audio message
    Bot->>Bot: Save audio file
    Bot->>Whisper: Send for transcription
    Whisper-->>Bot: Return transcribed text
    Bot->>WeChat: Send text transcription
    WeChat->>User: Display transcription
```

Sources: [src/bot.ts:246-259](), [README.md:43]()

### Custom Prompts

You can set a custom system prompt for your conversations using the command:

```
/cmd prompt <YOUR CUSTOM PROMPT>
```

This prompt will be applied to future interactions in the current conversation (either private chat or group). The custom prompt helps guide the behavior and responses of ChatGPT in that specific conversation context.

Sources: [src/bot.ts:72-81](), [README.md:44]()

## Conversation Management

The system maintains separate conversation histories for each chat:

1. **Private chats**: Conversation history is stored based on the contact's name
2. **Group chats**: Conversation history is stored based on the group's topic name

Conversation history allows ChatGPT to maintain context across multiple messages. You can clear the conversation history using the `/cmd clear` command.

```mermaid
flowchart TD
    A["User message"] --> B{"Message triggers ChatGPT?"}
    B -->|"Yes"| C["Get conversation history"]
    B -->|"No"| D["Ignore message"]
    C --> E["Clean message text"]
    E --> F["Send to ChatGPT with history"]
    F --> G["Add response to history"]
    G --> H["Send response to user"]
```

Sources: [src/bot.ts:132-139](), [src/bot.ts:82-92]()

## Message Filtering

The system includes filtering mechanisms to protect both users and the bot:

1. **Block Words**: Messages containing configured block words are ignored
2. **ChatGPT Block Words**: Responses from ChatGPT containing block words are not sent

This helps prevent inappropriate content and protects the bot from potential account restrictions.

Sources: [src/bot.ts:141-146](), [src/bot.ts:187-192](), [README.md:155]()

## Troubleshooting Common Issues

### Bot Not Responding

If the bot isn't responding to your messages:

1. Check that you're using the correct trigger format (private chat keyword or @mention in groups)
2. Ensure your message doesn't contain any blocked words
3. For group chats, verify that group messages are enabled in the configuration

### Response Limitations

- The bot may split long responses into multiple messages (500 characters maximum per message)
- If you receive "Sorry, please try again later" messages, there may be issues with the OpenAI API

Sources: [src/bot.ts:147-166](), [README.md:155]()

## Feature Mapping to Code Components

The following diagram shows how user actions map to the core code components:

```mermaid
graph TD
    subgraph "User Actions"
        UA1["Send text message"]
        UA2["Send command"]
        UA3["Send image request"]
        UA4["Send voice message"]
    end
    
    subgraph "Core Components"
        CC1["onMessage()"]
        CC2["command()"]
        CC3["dalle()"]
        CC4["whisper()"]
        CC5["chatgpt()"]
        CC6["trySay()"]
        CC7["DBUtils"]
    end
    
    UA1 --> CC1
    UA2 --> CC1 --> CC2
    UA3 --> CC1 --> CC3
    UA4 --> CC1 --> CC4
    
    CC1 --> CC5
    CC5 --> CC6
    CC5 --> CC7
    CC2 --> CC7
```

Sources: [src/bot.ts:231-299](), [src/bot.ts:104-112]()

---

