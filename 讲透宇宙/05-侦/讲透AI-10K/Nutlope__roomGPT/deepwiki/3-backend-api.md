<!-- source: DeepWiki mcp.deepwiki.com · repo Nutlope/roomGPT · page 3 Backend API · fetched 2026-11-19 -->

# Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/generate/route.ts](app/generate/route.ts)

</details>



The Backend API of RoomGPT serves as the bridge between the frontend user interface and the AI infrastructure that performs room transformations. This document covers the server-side API implementation, its architecture, endpoints, and integration with external services. For information about frontend components that interact with this API, see [Frontend Components](#2).

## Architecture Overview

The RoomGPT Backend API is implemented as a serverless function using Next.js API routes. It follows a simple yet effective architecture pattern where a single endpoint handles image transformation requests, integrating with external services for AI processing and rate limiting.

```mermaid
flowchart TD
    subgraph "Frontend"
        DreamPage["Dream Page Component"]
    end
    
    subgraph "Backend API"
        GenerateRoute["generate/route.ts POST Handler"]
        RateLimiter["Upstash Rate Limiter"]
    end
    
    subgraph "External Services"
        ReplicateAPI["Replicate API"]
        ControlNet["ControlNet ML Model"]
        Redis["Upstash Redis"]
    end
    
    DreamPage -->|"POST /generate\n{imageUrl, theme, room}"| GenerateRoute
    GenerateRoute -->|"Check rate limit"| RateLimiter
    RateLimiter -->|"Uses"| Redis
    
    GenerateRoute -->|"POST /v1/predictions"| ReplicateAPI
    ReplicateAPI -->|"Runs model"| ControlNet
    ControlNet -->|"Generated image"| ReplicateAPI
    
    GenerateRoute -->|"Poll until complete"| ReplicateAPI
    ReplicateAPI -->|"Return image URL"| GenerateRoute
    GenerateRoute -->|"Return image URL"| DreamPage
```

Sources: [app/generate/route.ts](), [README.md]()

## API Endpoints

### Image Generation Endpoint

**Endpoint**: `/generate`  
**Method**: POST  
**Implementation**: The entire endpoint is implemented in [app/generate/route.ts]()

This endpoint receives room images and transformation parameters, processes them through the Replicate API, and returns the URL of the transformed image.

#### Request Format

```json
{
  "imageUrl": "string",  // URL of the uploaded room image
  "theme": "string",     // Selected theme (e.g., "Modern", "Vintage")
  "room": "string"       // Selected room type (e.g., "Living Room", "Gaming Room")
}
```

#### Response Format

- Success: The URL of the transformed image as a string
- Failure: Error message string
- Rate Limit Exceeded: 429 status code with appropriate headers

Sources: [app/generate/route.ts:15-92]()

## Rate Limiting Implementation

The API implements rate limiting to prevent abuse and ensure fair usage of the service. The rate limiting logic uses Upstash Redis through the `@upstash/ratelimit` package.

```mermaid
sequenceDiagram
    participant Client as Frontend Client
    participant APIHandler as "generate/route.ts"
    participant RateLimiter as "Upstash Ratelimit"
    participant Redis as "Upstash Redis"
    participant ReplicateAPI as "Replicate API"
    
    Client->>APIHandler: POST /generate request
    APIHandler->>RateLimiter: limit(ipIdentifier)
    RateLimiter->>Redis: Check limit for IP
    Redis->>RateLimiter: Return limit stats
    
    alt Limit exceeded
        RateLimiter->>APIHandler: result.success = false
        APIHandler->>Client: 429 Too Many Requests
        note over Client,APIHandler: With X-RateLimit headers
    else Limit not exceeded
        RateLimiter->>APIHandler: result.success = true
        APIHandler->>ReplicateAPI: Proceed with generation
        ReplicateAPI->>APIHandler: Return result
        APIHandler->>Client: Return generated image URL
    end
```

### Configuration

- **Limit**: 5 requests per 24 hours (1440 minutes)
- **Identifier**: User's IP address extracted from the `x-real-ip` header
- **Implementation**: Fixed window rate limiting strategy

When a rate limit is exceeded, the API returns a 429 status code with the following headers:
- `X-RateLimit-Limit`: Maximum number of requests allowed
- `X-RateLimit-Remaining`: Number of requests remaining in the current window

Sources: [app/generate/route.ts:1-35]()

## Replicate API Integration

The backend communicates with Replicate's API to run the ControlNet model for room transformations.

### Request Flow

1. **Initial Request**: The API sends a POST request to the Replicate predictions endpoint
   ```
   https://api.replicate.com/v1/predictions
   ```

2. **Model Parameters**: 
   - **Model Version**: `854e8727697a057c525cdb45ab037f64ecca770a1769cc52287c2e56472a247b`
   - **Input Parameters**:
     - `image`: URL of the uploaded room image
     - `prompt`: Generated based on theme and room (special handling for "Gaming Room")
     - `a_prompt`: Positive prompt enhancers for quality
     - `n_prompt`: Negative prompt to avoid common generation issues

3. **Result Polling**: After initiating the prediction, the API polls for results at 1-second intervals until completion.

### Prompt Construction

The model prompt is constructed differently based on the selected room type:

- For "Gaming Room": 
  ```
  "a room for gaming with gaming computers, gaming consoles, and gaming chairs"
  ```
- For other rooms: 
  ```
  `a ${theme.toLowerCase()} ${room.toLowerCase()}`
  ```

Additional prompt parameters enhance generation quality:

- `a_prompt` (positive enhancements):
  ```
  "best quality, extremely detailed, photo from Pinterest, interior, cinematic photo, ultra-detailed, ultra-realistic, award-winning"
  ```
- `n_prompt` (negative restrictions):
  ```
  "longbody, lowres, bad anatomy, bad hands, missing fingers, extra digit, fewer digits, cropped, worst quality, low quality"
  ```

Sources: [app/generate/route.ts:39-92]()

## Polling Mechanism

The API uses a polling mechanism to wait for the Replicate model to complete processing:

```mermaid
flowchart TD
    Start["Initiate Prediction Request"] -->|"Get polling URL"| PollLoop["Start Polling Loop"]
    PollLoop -->|"GET request"| CheckStatus["Check Generation Status"]
    
    CheckStatus --> StatusCheck{"Status?"}
    StatusCheck -->|"succeeded"| ExtractResult["Extract Image URL"]
    StatusCheck -->|"failed"| HandleFailure["Return Error Message"]
    StatusCheck -->|"processing"| Wait["Wait 1 second"]
    
    Wait --> PollLoop
    ExtractResult --> ReturnResult["Return Result to Client"]
    HandleFailure --> ReturnError["Return Error to Client"]
```

The polling implementation:
1. Retrieves the polling URL from the initial prediction response
2. Sends GET requests to check the prediction status
3. When status is "succeeded", extracts the output image URL
4. When status is "failed", returns an error message
5. Otherwise, waits 1 second before checking again

Sources: [app/generate/route.ts:65-88]()

## Error Handling

The Backend API handles several types of errors:

1. **Rate Limiting Errors**:
   - Returns 429 status code with appropriate headers
   - Includes message: "Too many uploads in 1 day. Please try again in a 24 hours."

2. **Generation Failures**:
   - Detects "failed" status from Replicate API
   - Returns message: "Failed to restore image"

3. **Polling Timeout**:
   - Continuous polling until explicit success or failure
   - No built-in timeout, relies on Replicate's internal timeouts

Sources: [app/generate/route.ts:17-93]()

## Environment Variables

For the Backend API to function correctly, the following environment variables must be configured:

| Variable | Purpose | Required |
|----------|---------|----------|
| `REPLICATE_API_KEY` | Authentication token for Replicate API | Yes |
| `UPSTASH_REDIS_REST_URL` | URL for Upstash Redis connection | For rate limiting |
| `UPSTASH_REDIS_REST_TOKEN` | Authentication token for Upstash Redis | For rate limiting |

If the Redis environment variables are not provided, the application will still function but without rate limiting.

Sources: [README.md:21-31](), [app/generate/route.ts:7-13](), [app/generate/route.ts:44]()

---

