<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/chatbot · page 5 API Reference · fetched 2026-11-19 -->

# 5. API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(chat)/api/document/route.ts](app/(chat)/api/document/route.ts)
- [app/(chat)/api/history/route.ts](app/(chat)/api/history/route.ts)
- [app/(chat)/api/suggestions/route.ts](app/(chat)/api/suggestions/route.ts)
- [app/(chat)/api/vote/route.ts](app/(chat)/api/vote/route.ts)
- [lib/errors.ts](lib/errors.ts)

</details>



This document provides an overview of the application's API architecture, including the HTTP endpoints, error handling system, and common request/response patterns. For detailed documentation on specific endpoints, see [Chat API](#5.1), [Resource APIs](#5.2), and [Server Actions](#5.3).

## Overview

The application exposes a RESTful-style API built on Next.js App Router route handlers. All API routes are located under `app/(chat)/api/` and implement authentication via `auth()`, authorization checks, and standardized error handling using the `ChatbotError` class.

### API Endpoints

The following table summarizes all available API endpoints:

| Endpoint | Methods | Purpose |
|----------|---------|---------|
| `/api/chat` | POST, DELETE | Submit messages and receive streaming AI responses; delete chats |
| `/api/history` | GET, DELETE | Retrieve paginated chat history; delete all user chats |
| `/api/document` | GET, POST, DELETE | Manage document versions and artifact storage |
| `/api/vote` | GET, PATCH | Retrieve and submit message votes (up/down) |
| `/api/suggestions` | GET | Fetch AI-generated suggestions for documents |
| `/api/files/upload` | POST | Upload file attachments for multimodal chat |
| `/api/models` | GET | Fetch available AI models and their capabilities |

**Sources:** [app/(chat)/api/history/route.ts:6-49](), [app/(chat)/api/document/route.ts:19-158](), [app/(chat)/api/vote/route.ts:12-81](), [app/(chat)/api/suggestions/route.ts:5-37]()

## Error Handling

### ChatbotError Class

The application uses a custom `ChatbotError` class for consistent error handling across all API endpoints. This class extends the native `Error` class and provides structured error responses.

```mermaid
classDiagram
    class ChatbotError {
        +ErrorType type
        +Surface surface
        +number statusCode
        +string message
        +string cause
        +constructor(errorCode, cause)
        +toResponse() Response
    }
    
    class ErrorType {
        <<enumeration>>
        "bad_request"
        "unauthorized"
        "forbidden"
        "not_found"
        "rate_limit"
        "offline"
    }
    
    class Surface {
        <<enumeration>>
        "chat"
        "auth"
        "api"
        "stream"
        "database"
        "history"
        "vote"
        "document"
        "suggestions"
        "activate_gateway"
    }
    
    ChatbotError --> ErrorType
    ChatbotError --> Surface
```

**Sources:** [lib/errors.ts:38-80]()

### Error Code Format

Error codes follow the pattern `${ErrorType}:${Surface}`, creating a structured taxonomy of errors:

| Error Type | HTTP Status | Description |
|------------|-------------|-------------|
| `bad_request` | 400 | Invalid request parameters or body |
| `unauthorized` | 401 | Authentication required |
| `forbidden` | 403 | Insufficient permissions |
| `not_found` | 404 | Resource does not exist |
| `rate_limit` | 429 | Request quota exceeded |
| `offline` | 503 | Network connectivity issue |

**Sources:** [lib/errors.ts:1-21](), [lib/errors.ts:124-141]()

### Error Response Format

All API errors return a consistent JSON structure via the `toResponse()` method:

```typescript
{
  code: ErrorCode,      // e.g., "forbidden:document"
  message: string,      // Human-readable error message
  cause?: string        // Optional technical details
}
```

The `visibilityBySurface` mapping determines if an error is returned to the client or merely logged. Errors with a `database` surface are logged server-side and return a generic message to clients for security.

**Sources:** [lib/errors.ts:25-36](), [lib/errors.ts:59-79]()

## Common Patterns

### Authentication and Ownership Flow

All API endpoints follow a strict pattern to ensure users only access their own data, typically calling `auth()` and then verifying the `userId` of the retrieved database record.

```mermaid
sequenceDiagram
    participant Client
    participant Route as "API Route Handler"
    participant Auth as "auth()"
    participant DB as "Database (Drizzle)"
    
    Client->>Route: "HTTP Request (e.g. GET /api/document?id=...)"
    Route->>Auth: "await auth()"
    Auth-->>Route: "session"
    
    alt No session
        Route-->>Client: "401 Unauthorized"
    else Has session
        Route->>DB: "getDocumentsById({ id })"
        DB-->>Route: "document[]"
        
        alt document.userId !== session.user.id
            Route-->>Client: "403 Forbidden"
        else Ownership verified
            Route->>Route: "Process Request"
            Route-->>Client: "200 OK (JSON)"
        end
    end
```

**Sources:** [app/(chat)/api/document/route.ts:30-46](), [app/(chat)/api/vote/route.ts:23-37](), [app/(chat)/api/history/route.ts:23-34]()

### Request Validation

API routes use `zod` schemas for runtime request validation. This ensures that inputs like `chatId`, `messageId`, or artifact `kind` match the expected types before processing.

```mermaid
flowchart LR
    Request["HTTP Request"] --> Parse["JSON.parse(body)"]
    Parse --> Schema["documentSchema / voteSchema"]
    Schema -->|Valid| Process["Business Logic"]
    Schema -->|Invalid| Error["ChatbotError('bad_request:api')"]
    Process --> Response["Success (200)"]
    Error --> ErrorResponse["Error (400)"]
```

**Sources:** [app/(chat)/api/document/route.ts:12-17](), [app/(chat)/api/vote/route.ts:6-10]()

## Server Actions

Next.js Server Actions are used for state changes that don't require a full REST endpoint, such as updating UI preferences or generating metadata.

- `saveChatModelAsCookie`: Persists the user's selected model in a cookie.
- `generateTitleFromUserMessage`: Uses the `titleModel` to generate a summary of the chat.
- `deleteTrailingMessages`: Removes messages from a specific point in the conversation.
- `updateChatVisibility`: Changes chat visibility (e.g., private vs public).
- `getSuggestions`: Fetches suggestions specifically for artifact tool execution.

For details, see [Server Actions](#5.3).

**Sources:** [app/(chat)/actions.ts:1-100](), [lib/artifacts/actions.ts:10-18]()

## Summary of Status Codes

| Status Code | Meaning | Scenarios |
|-------------|---------|-----------|
| 200 | Success | Successful resource retrieval or update |
| 400 | Bad Request | Missing parameters (e.g., missing `chatId`) or schema failure |
| 401 | Unauthorized | User not logged in via `auth()` |
| 403 | Forbidden | Resource `userId` does not match session `userId` |
| 404 | Not Found | Resource (chat, document) does not exist in DB |
| 429 | Rate Limit | User exceeded message quota |
| 503 | Offline | Network connectivity issue |

**Sources:** [lib/errors.ts:124-141](), [app/(chat)/api/document/route.ts:23-46]()

---

