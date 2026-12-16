<!-- source: DeepWiki mcp.deepwiki.com · repo wangrongding/wechat-bot · page 5 Message Handling · fetched 2026-11-19 -->

# Message Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sponsors/server.jpg](sponsors/server.jpg)
- [src/wechaty/sendMessage.js](src/wechaty/sendMessage.js)
- [src/xunfei/__test__.js](src/xunfei/__test__.js)
- [src/xunfei/index.js](src/xunfei/index.js)
- [src/xunfei/xunfei.js](src/xunfei/xunfei.js)

</details>



This document explains how the WeChat bot processes, filters, and responds to messages received from WeChat. It details the message flow from receipt to response, including filtering mechanisms, service routing, and response generation.

For information about AI service integration and specific AI providers, see [AI Service Integration](#6).

## Message Handling Overview

The message handling system is responsible for receiving messages from WeChat, filtering them based on configured rules, routing them to appropriate AI services, and sending responses back to the user. The system works with both private chats and group chats, with different handling logic for each.

```mermaid
flowchart TD
    subgraph Input
        wechatMsg["Incoming WeChat Message"]
    end
    
    subgraph "Message Filtering"
        isText["Is Text Message?"]
        isSelf["Is From Bot Itself?"]
        isRoom["Is Group Chat?"]
        roomWhitelist["Room in Whitelist?"]
        contactWhitelist["Contact in Whitelist?"]
        prefixMatch["Message Matches Prefix?"]
        mentioned["Bot Mentioned?"]
    end
    
    subgraph "Processing"
        extractQuestion["Extract Question"]
        aiServiceRouter["AI Service Router"]
        generateResponse["Generate Response"]
    end
    
    subgraph Output
        sendResponse["Send Response"]
    end
    
    wechatMsg --> isText
    isText -->|"Yes"| isSelf
    isText -->|"No"| ignore["Ignore Message"]
    
    isSelf -->|"Yes"| ignore
    isSelf -->|"No"| isRoom
    
    isRoom -->|"Yes"| roomWhitelist
    isRoom -->|"No"| contactWhitelist
    
    roomWhitelist -->|"No"| ignore
    roomWhitelist -->|"Yes"| mentioned
    
    mentioned -->|"No"| ignore
    mentioned -->|"Yes"| prefixMatch
    
    contactWhitelist -->|"No"| ignore
    contactWhitelist -->|"Yes"| prefixMatch
    
    prefixMatch -->|"No"| ignore
    prefixMatch -->|"Yes"| extractQuestion
    
    extractQuestion --> aiServiceRouter
    aiServiceRouter --> generateResponse
    generateResponse --> sendResponse
```

Sources: [src/wechaty/sendMessage.js:20-64]()

## Message Flow Sequence

The following sequence diagram shows the detailed flow of a message through the system, from when it's received until a response is sent back.

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Bot as "WeChat Bot"
    participant Handler as "Message Handler"
    participant Filter as "Message Filter"
    participant AIRouter as "AI Service Router"
    participant AIService as "AI Service"
    
    User->>Bot: Send Message
    Bot->>Handler: defaultMessage(msg, bot, serviceType)
    Handler->>Filter: Check message type
    Filter-->>Handler: Is text message?
    
    alt Not a text message
        Handler-->>Bot: Ignore message
    else Is a text message
        Filter->>Filter: Check if from bot itself
        Filter-->>Handler: Not from bot itself
        
        alt Group chat
            Filter->>Filter: Check room whitelist
            Filter->>Filter: Check if bot mentioned
            Filter->>Filter: Check prefix match
            Filter-->>Handler: Passes all filters
            Handler->>Handler: Extract question from mention
            Handler->>AIRouter: getServe(serviceType)
            AIRouter->>AIService: Send question
            AIService-->>AIRouter: Return response
            AIRouter-->>Handler: Return response
            Handler->>Bot: room.say(response)
            Bot->>User: Send response to group
        else Private chat
            Filter->>Filter: Check contact whitelist
            Filter->>Filter: Check prefix match
            Filter-->>Handler: Passes all filters
            Handler->>Handler: Extract question
            Handler->>AIRouter: getServe(serviceType)
            AIRouter->>AIService: Send question
            AIService-->>AIRouter: Return response
            AIRouter-->>Handler: Return response
            Handler->>Bot: contact.say(response)
            Bot->>User: Send response to user
        end
    end
```

Sources: [src/wechaty/sendMessage.js:20-64]()

## Core Components

The message handling system consists of several key components:

1. **Message Handler (`defaultMessage` function)**: The entry point for message processing
2. **Message Filters**: Logic for determining which messages to respond to
3. **AI Service Router (`getServe` function)**: Routes requests to the appropriate AI service
4. **Response Generator**: Generates and formats responses from AI services

### Message Handler

The `defaultMessage` function serves as the main message handler. It takes a message object, the bot instance, and an optional service type parameter:

```mermaid
classDiagram
    class defaultMessage {
        +async function(msg, bot, ServiceType)
        -Extract message metadata
        -Check message filters
        -Route to AI service
        -Format and send response
    }
    
    class Message {
        +talker()
        +to()
        +text()
        +room()
        +type()
        +mentionText()
    }
    
    class AIServiceRouter {
        +getServe(ServiceType)
    }
    
    defaultMessage --> Message: processes
    defaultMessage --> AIServiceRouter: routes to
```

Sources: [src/wechaty/sendMessage.js:20-64]()

## Message Filtering

The system employs several filtering mechanisms to determine which messages to respond to:

### Filter Types

| Filter Type | Description | Implementation |
|-------------|-------------|----------------|
| Message Type | Only processes text messages | `isText = msg.type() === bot.Message.Type.Text` |
| Self Message | Ignores messages sent by the bot itself | `isBotSelf = botName === @${remarkName} || botName === @${name}` |
| Room Whitelist | Only responds in whitelisted group chats | `isRoom = roomWhiteList.includes(roomName) && content.includes(${botName})` |
| Contact Whitelist | Only responds to whitelisted contacts | `isAlias = aliasWhiteList.includes(remarkName) || aliasWhiteList.includes(name)` |
| Prefix Match | Optional prefix for triggering responses | `content.trimStart().startsWith(${autoReplyPrefix})` |

Sources: [src/wechaty/sendMessage.js:37-40](), [src/wechaty/sendMessage.js:47-55]()

### Configuration

Message filtering is configured through environment variables in the `.env` file:

```
BOT_NAME=@YourBotName
ALIAS_WHITELIST=Contact1,Contact2
ROOM_WHITELIST=Room1,Room2
AUTO_REPLY_PREFIX=''
```

This configuration determines:
- The bot's name used for mentions in group chats
- Which contacts can trigger responses in private chats
- Which rooms (group chats) the bot will respond in
- An optional prefix that messages must start with to trigger a response

Sources: [src/wechaty/sendMessage.js:6-16]()

## Message Processing Logic

Once a message passes all filters, it's processed differently depending on whether it's from a group chat or a private message:

### Group Chat Processing

```mermaid
flowchart LR
    receive["Receive Group Message"] --> whitelist{"Room in\nWhitelist?"}
    whitelist -->|"No"| ignore["Ignore Message"]
    whitelist -->|"Yes"| mentioned{"Bot\nMentioned?"}
    mentioned -->|"No"| ignore
    mentioned -->|"Yes"| prefix{"Matches\nPrefix?"}
    prefix -->|"No"| ignore
    prefix -->|"Yes"| extract["Extract Question\nfrom Mention"]
    extract --> aiService["Get AI Service\nResponse"]
    aiService --> formatReply["Format Reply"]
    formatReply --> sendToRoom["Send to Room"]
```

For group chats, the system:
1. Checks if the room is in the whitelist
2. Verifies the bot was mentioned
3. Checks for the optional prefix
4. Extracts the question by removing the mention and prefix
5. Gets a response from the AI service
6. Sends the response to the group

Sources: [src/wechaty/sendMessage.js:47-52]()

### Private Chat Processing

```mermaid
flowchart LR
    receive["Receive Private Message"] --> whitelist{"Contact in\nWhitelist?"}
    whitelist -->|"No"| ignore["Ignore Message"]
    whitelist -->|"Yes"| prefix{"Matches\nPrefix?"}
    prefix -->|"No"| ignore
    prefix -->|"Yes"| extract["Extract Question\nby Removing Prefix"]
    extract --> aiService["Get AI Service\nResponse"]
    aiService --> formatReply["Format Reply"]
    formatReply --> sendToContact["Send to Contact"]
```

For private chats, the system:
1. Checks if the contact is in the whitelist
2. Checks for the optional prefix
3. Extracts the question by removing the prefix
4. Gets a response from the AI service
5. Sends the response directly to the contact

Sources: [src/wechaty/sendMessage.js:55-60]()

## AI Service Integration

The message handler delegates the actual response generation to various AI services through the `getServe` function:

```mermaid
flowchart LR
    defaultMessage["defaultMessage()"] --> getServe["getServe(ServiceType)"]
    getServe --> getReply["AI Service Response"]
    getReply --> contact["contact.say(response)"]
    getReply --> room["room.say(response)"]
    
    subgraph "AI Services"
    direction TB
        getServe --- ChatGPT["ChatGPT"]
        getServe --- Xunfei["Xunfei"]
        getServe --- Kimi["Kimi"]
        getServe --- DeepSeek["DeepSeek"]
        getServe --- Claude["Claude"]
        getServe --- Tongyi["Tongyi"]
        getServe --- Ollama["Ollama"]
        getServe --- Dify["Dify"]
        getServe --- Other["Other Services"]
    end
```

The `getServe` function selects the appropriate AI service based on the provided `ServiceType` parameter. For example, when using the Xunfei service:

1. The message handler calls `getServe('Xunfei')` to get the Xunfei AI service
2. The `getReply` function from Xunfei is used to generate a response
3. The response is returned to the message handler
4. The message handler sends the response to the appropriate destination (contact or room)

Sources: [src/wechaty/sendMessage.js:28](), [src/xunfei/index.js:3-9]()

## Special Case Handling

### Long Message Handling

For long messages, the system includes a utility function to split them into smaller chunks:

```mermaid
flowchart TD
    trySay["trySay(talker, msg)"] --> checkLength{"Message > 500\ncharacters?"}
    checkLength -->|"Yes"| splitMessage["Split into\nChunks"]
    checkLength -->|"No"| sendMessage["Send as\nSingle Message"]
    splitMessage --> sendParts["Send Each\nChunk Separately"]
```

This function splits messages longer than 500 characters into multiple messages to ensure they can be sent properly through WeChat.

Sources: [src/wechaty/sendMessage.js:98-118]()

### Debug Messages

The system includes special handling for debug messages, such as "你是谁" (who are you):

```
isBotSelfDebug = content.trimStart().startsWith('你是谁')
```

These messages bypass certain filters to allow for testing and debugging the bot.

Sources: [src/wechaty/sendMessage.js:41-43]()

## Example Workflow

Here's an example of the entire workflow for a group chat message:

1. User sends a message "@MyBot tell me about the weather" in a group chat
2. Message is received by the `defaultMessage` function
3. System checks if:
   - The message is a text message
   - The message is not from the bot itself
   - The group is in the room whitelist
   - The message mentions the bot
   - The message starts with the auto-reply prefix (if configured)
4. The question "tell me about the weather" is extracted from the message
5. The question is sent to the configured AI service via `getServe`
6. The AI service generates a response
7. The response is sent back to the group chat

This process ensures that the bot only responds to relevant messages and provides appropriate responses based on the configured AI service.

Sources: [src/wechaty/sendMessage.js:20-64]()

---

