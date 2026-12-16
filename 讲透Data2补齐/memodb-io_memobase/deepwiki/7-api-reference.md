<!-- source: DeepWiki mcp.deepwiki.com · repo memodb-io/memobase · page 7 API Reference · fetched 2026-11-22 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/api-reference/blobs/delete_blob.mdx](docs/site/api-reference/blobs/delete_blob.mdx)
- [docs/site/api-reference/blobs/get_all_data.mdx](docs/site/api-reference/blobs/get_all_data.mdx)
- [docs/site/api-reference/blobs/get_blob.mdx](docs/site/api-reference/blobs/get_blob.mdx)
- [docs/site/api-reference/events/get_events.mdx](docs/site/api-reference/events/get_events.mdx)
- [docs/site/api-reference/events/search_events_by_tags.mdx](docs/site/api-reference/events/search_events_by_tags.mdx)
- [docs/site/api-reference/overview.mdx](docs/site/api-reference/overview.mdx)
- [docs/site/api-reference/profiles/delete_profile.mdx](docs/site/api-reference/profiles/delete_profile.mdx)
- [docs/site/api-reference/profiles/profile.mdx](docs/site/api-reference/profiles/profile.mdx)
- [docs/site/api-reference/project/get_profile_config.mdx](docs/site/api-reference/project/get_profile_config.mdx)
- [docs/site/api-reference/project/update_profile_config.mdx](docs/site/api-reference/project/update_profile_config.mdx)
- [docs/site/api-reference/users/create_user.mdx](docs/site/api-reference/users/create_user.mdx)
- [docs/site/api-reference/users/delete_user.mdx](docs/site/api-reference/users/delete_user.mdx)
- [docs/site/api-reference/users/get_user.mdx](docs/site/api-reference/users/get_user.mdx)
- [docs/site/docs.json](docs/site/docs.json)
- [docs/site/features/event/event_tag.mdx](docs/site/features/event/event_tag.mdx)
- [docs/site/openapi.json](docs/site/openapi.json)
- [src/server/api/api.py](src/server/api/api.py)
- [src/server/api/memobase_server/api_layer/docs/event.py](src/server/api/memobase_server/api_layer/docs/event.py)
- [src/server/api/memobase_server/controllers/profile.py](src/server/api/memobase_server/controllers/profile.py)
- [src/server/api/memobase_server/models/response.py](src/server/api/memobase_server/models/response.py)
- [src/server/api/tests/test_api.py](src/server/api/tests/test_api.py)

</details>



This document provides a complete reference for the Memobase REST API endpoints. It covers authentication, request/response formats, error codes, and detailed documentation for all available endpoints organized by functional category.

For information about the Python, JavaScript, and Go SDKs that wrap these APIs, see [Client SDKs](#4). For deployment configuration including API keys and project URLs, see [Configuration Guide](#8.2).

## Base URL and Authentication

### API Servers

Memobase API is available at the following base URLs:

| Environment | Base URL |
|-------------|----------|
| Global | `https://api.memobase.dev` |
| China | `https://api.memobase.cn` |
| Self-hosted | Configured via deployment |

All API endpoints are prefixed with `/api/v1`. For example: `https://api.memobase.dev/api/v1/users`.

### Authentication

All endpoints except `/api/v1/healthcheck` require Bearer token authentication. Include your project API key in the `Authorization` header:

```http
Authorization: Bearer YOUR_PROJECT_API_KEY
```

**Authentication Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Middleware as "AuthMiddleware"
    participant API as "API Endpoint"
    participant DB as "Database"
    
    Client->>Middleware: "Request + Bearer Token"
    Middleware->>DB: "Validate project_id via token"
    alt Valid Token
        DB-->>Middleware: "project_id"
        Middleware->>Middleware: "Set request.state.memobase_project_id"
        Middleware->>API: "Forward request"
        API-->>Client: "Response"
    else Invalid Token
        Middleware-->>Client: "401 Unauthorized"
    end
```

The authentication middleware extracts the project ID from the API key and attaches it to `request.state.memobase_project_id` for downstream handlers.

**Sources:** [src/server/api/api.py:281-287](), [src/server/api/api.py:69-75]()

### CORS Configuration

CORS is disabled by default. Enable it via environment variables:

```bash
USE_CORS=true
API_HOSTS=https://api.memobase.dev,https://api.memobase.cn
```

**Sources:** [src/server/api/api.py:36-49]()

## Response Format

All API responses follow a consistent structure defined by the `BaseResponse` model:

```json
{
  "errno": 0,
  "errmsg": "",
  "data": {}
}
```

| Field | Type | Description |
|-------|------|-------------|
| `errno` | `int` | Error code (0 = success) |
| `errmsg` | `string` | Error message (empty on success) |
| `data` | `object` | Response payload (varies by endpoint) |

### Error Codes

The `CODE` enum defines all possible error codes:

| Code | Name | Description |
|------|------|-------------|
| `0` | `SUCCESS` | Request completed successfully |
| `400` | `BAD_REQUEST` | Malformed request syntax |
| `401` | `UNAUTHORIZED` | Authentication required |
| `403` | `FORBIDDEN` | Insufficient permissions |
| `404` | `NOT_FOUND` | Resource not found |
| `409` | `CONFLICT` | Resource conflict |
| `422` | `UNPROCESSABLE_ENTITY` | Invalid request data |
| `500` | `INTERNAL_SERVER_ERROR` | Server error |
| `503` | `SERVICE_UNAVAILABLE` | Service temporarily unavailable (e.g., billing limit) |
| `520` | `SERVER_PARSE_ERROR` | Server-side parsing error |

**Sources:** [src/server/api/memobase_server/models/response.py:12-32]()

## API Endpoint Structure

**Endpoint Organization**

```mermaid
graph TB
    API["/api/v1"]
    
    subgraph "Project Management"
        PC["GET /project/profile_config"]
        PCU["POST /project/profile_config"]
        PB["GET /project/billing"]
        PU["GET /project/users"]
        PUG["GET /project/usage"]
    end
    
    subgraph "User Management"
        UC["POST /users"]
        UG["GET /users/{user_id}"]
        UU["PUT /users/{user_id}"]
        UD["DELETE /users/{user_id}"]
        UB["GET /users/blobs/{user_id}/{blob_type}"]
    end
    
    subgraph "Blob Operations"
        BI["POST /blobs/insert/{user_id}"]
        BG["GET /blobs/{user_id}/{blob_id}"]
        BD["DELETE /blobs/{user_id}/{blob_id}"]
    end
    
    subgraph "Profile Operations"
        PG["GET /users/profile/{user_id}"]
        PA["POST /users/profile/{user_id}"]
        PUP["PUT /users/profile/{user_id}/{profile_id}"]
        PD["DELETE /users/profile/{user_id}/{profile_id}"]
    end
    
    subgraph "Event Operations"
        EG["GET /users/event/{user_id}"]
        ES["GET /users/event/search/{user_id}"]
        EST["GET /users/event_tags/search/{user_id}"]
        EGS["GET /users/event_gist/search/{user_id}"]
        EU["PUT /users/event/{user_id}/{event_id}"]
        ED["DELETE /users/event/{user_id}/{event_id}"]
    end
    
    subgraph "Buffer Operations"
        BF["POST /users/buffer/{user_id}/{buffer_type}"]
        BC["GET /users/buffer/capacity/{user_id}/{buffer_type}"]
    end
    
    subgraph "Context"
        CTX["GET /users/context/{user_id}"]
    end
    
    API --> PC
    API --> UC
    API --> BI
    API --> PG
    API --> EG
    API --> BF
    API --> CTX
```

**Sources:** [src/server/api/api.py:88-272]()

## Health Check

### GET /healthcheck

Check if the Memobase server is running correctly. This endpoint does not require authentication.

**Response:** `BaseResponse`

```json
{
  "errno": 0,
  "errmsg": "",
  "data": {}
}
```

**Example:**

```python
from memobase import MemoBaseClient

memobase = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
assert memobase.ping()
```

**Sources:** [src/server/api/api.py:91-93](), [docs/site/openapi.json:17-56]()

## Project Management

### GET /project/profile_config

Retrieve the project's profile configuration string, which defines custom profile topics and sub-topics.

**Response:** `ProfileConfigDataResponse`

```json
{
  "errno": 0,
  "errmsg": "",
  "data": {
    "profile_config": "overwrite_user_profiles:\n  - topic: \"Food\"\n..."
  }
}
```

**Sources:** [src/server/api/api.py:107-111](), [docs/site/openapi.json:79-114]()

### POST /project/profile_config

Update the project's profile configuration. The configuration must be valid YAML following the profile config schema.

**Request Body:** `ProfileConfigData`

```json
{
  "profile_config": "overwrite_user_profiles:\n  - topic: \"Food\"\n    sub_topics:\n      - name: \"Dietary Preference\"\n        description: \"...\""
}
```

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:101-105](), [docs/site/openapi.json:116-172]()

### GET /project/billing

Get project billing information including token usage and limits.

**Response:** `BillingResponse`

```json
{
  "errno": 0,
  "errmsg": "",
  "data": {
    "token_left": 1000000,
    "next_refill_at": "2024-02-01T00:00:00",
    "project_token_cost_month": 50000
  }
}
```

**Example:**

```python
from memobase import MemoBaseClient

memobase = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
print(memobase.get_usage())
```

**Sources:** [src/server/api/api.py:114-118](), [docs/site/openapi.json:174-205]()

### GET /project/users

Get a paginated list of users in the project with optional search and ordering.

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `search` | `string` | `""` | Search string in username field |
| `order_by` | `enum` | `"updated_at"` | Order by: `updated_at`, `profile_count`, `event_count` |
| `order_desc` | `boolean` | `true` | Sort descending |
| `limit` | `integer` | `10` | Number of results |
| `offset` | `integer` | `0` | Pagination offset |

**Response:** `ProjectUsersDataResponse`

**Sources:** [src/server/api/api.py:121-125](), [docs/site/openapi.json:207-316]()

### GET /project/usage

Get daily usage statistics for the project over the specified time range.

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `last_days` | `integer` | `7` | Number of days to retrieve |

**Response:** `UsageResponse`

```json
{
  "errno": 0,
  "data": [
    {
      "date": "2024-01-15",
      "total_insert": 100,
      "total_success_insert": 98,
      "total_input_token": 5000,
      "total_output_token": 2000
    }
  ]
}
```

**Sources:** [src/server/api/api.py:128-132](), [docs/site/openapi.json:318-374]()

## User Management

### POST /users

Create a new user in the project. Optionally specify a UUID for the user.

**Request Body:** `UserData`

```json
{
  "data": {"any": "custom_data"},
  "id": "optional-uuid-v4-or-v5"
}
```

**Response:** `IdResponse`

```json
{
  "errno": 0,
  "data": {
    "id": "user-uuid"
  }
}
```

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
uid = client.add_user({"ANY": "DATA"})
```

**Sources:** [src/server/api/api.py:135-139](), [src/server/api/memobase_server/api_layer/user.py:10-19]()

### GET /users/{user_id}

Retrieve user data by user ID.

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `user_id` | `UUID` | User ID (UUID v4 or v5) |

**Response:** `UserDataResponse`

**Sources:** [src/server/api/api.py:142-146](), [src/server/api/memobase_server/api_layer/user.py:22-28]()

### PUT /users/{user_id}

Update user data. The provided data will be merged with existing data.

**Path Parameters:** `user_id` (UUID)

**Request Body:** Arbitrary JSON object

**Response:** `IdResponse`

**Sources:** [src/server/api/api.py:149-153](), [src/server/api/memobase_server/api_layer/user.py:31-38]()

### DELETE /users/{user_id}

Delete a user and all associated data (profiles, events, blobs, buffer entries).

**Path Parameters:** `user_id` (UUID)

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:155-159](), [src/server/api/memobase_server/api_layer/user.py:41-47]()

### GET /users/blobs/{user_id}/{blob_type}

Retrieve paginated list of blob IDs for a specific user and blob type.

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `user_id` | `UUID` | User ID |
| `blob_type` | `BlobType` | Blob type: `chat`, `summary`, `doc` |

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | `integer` | `0` | Page number (0-indexed) |
| `page_size` | `integer` | `10` | Items per page |

**Response:** `IdsResponse`

**Sources:** [src/server/api/api.py:162-166](), [src/server/api/memobase_server/api_layer/user.py:50-61]()

## Blob Operations

Blobs are the raw data units inserted into Memobase before processing. For detailed information about blob types and structure, see [Blob Types](#5.3).

### POST /blobs/insert/{user_id}

Insert a new blob for processing. The blob will be added to the buffer and processed when the buffer is flushed.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `wait_process` | `boolean` | `false` | Wait for blob to be processed before returning |

**Request Body:** `BlobData`

```json
{
  "blob_type": "chat",
  "blob_data": {
    "messages": [
      {
        "role": "user",
        "content": "Hi, I'm here again"
      },
      {
        "role": "assistant",
        "content": "Hi, Gus! How can I help you?"
      }
    ]
  },
  "fields": {
    "custom": "metadata"
  }
}
```

**Response:** `BlobInsertResponse`

```json
{
  "errno": 0,
  "data": {
    "id": "blob-uuid",
    "chat_results": [
      {
        "event_id": "event-uuid",
        "add_profiles": ["profile-uuid-1"],
        "update_profiles": [],
        "delete_profiles": []
      }
    ]
  }
}
```

**Processing Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant BlobAPI as "blob.insert_blob"
    participant Billing
    participant BlobCtrl as "controllers.blob"
    participant BufferCtrl as "controllers.buffer"
    participant BG as "Background Task"
    
    Client->>BlobAPI: "POST /blobs/insert/{user_id}"
    BlobAPI->>Billing: "Check token limit"
    alt Token Limit Exceeded
        Billing-->>Client: "503 Service Unavailable"
    else OK
        BlobAPI->>BlobCtrl: "insert_blob()"
        BlobCtrl-->>BlobAPI: "blob_id"
        BlobAPI->>BufferCtrl: "insert_blob_to_buffer()"
        BlobAPI->>BufferCtrl: "detect_buffer_full_or_not()"
        alt Buffer Full
            alt wait_process=true
                BufferCtrl->>BufferCtrl: "flush_buffer_by_ids()"
                BufferCtrl-->>Client: "Results in response"
            else wait_process=false
                BufferCtrl->>BG: "Schedule flush_buffer_by_ids()"
                BufferCtrl-->>Client: "blob_id (no results)"
            end
        else Buffer Not Full
            BufferCtrl-->>Client: "blob_id"
        end
    end
```

**Example:**

```python
from memobase import MemoBaseClient
from memobase.core.blob import ChatBlob

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

b = ChatBlob(messages=[
    {"role": "user", "content": "Hi, I'm here again"},
    {"role": "assistant", "content": "Hi, Gus! How can I help you?"}
])
bid = u.insert(b)
```

**Sources:** [src/server/api/api.py:169-173](), [src/server/api/memobase_server/api_layer/blob.py:14-98]()

### GET /blobs/{user_id}/{blob_id}

Retrieve a specific blob by ID.

**Path Parameters:** `user_id` (UUID), `blob_id` (UUID)

**Response:** `BlobDataResponse`

**Sources:** [src/server/api/api.py:176-180](), [src/server/api/memobase_server/api_layer/blob.py:101-108]()

### DELETE /blobs/{user_id}/{blob_id}

Delete a blob. Note that if the blob has already been processed, the extracted profiles and events remain.

**Path Parameters:** `user_id` (UUID), `blob_id` (UUID)

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:183-187](), [src/server/api/memobase_server/api_layer/blob.py:111-118]()

## Profile Management

User profiles store structured facts about users organized by topic and sub-topic. For detailed information about profile structure and processing, see [Profile Management](#3.6).

### GET /users/profile/{user_id}

Retrieve user profiles with filtering, ordering, and token budget options.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `topk` | `integer` | None | Max number of profiles to return |
| `max_token_size` | `integer` | None | Max total tokens across all profiles |
| `prefer_topics` | `array[string]` | None | Topics to prioritize in filtering |
| `only_topics` | `array[string]` | None | Return only these topics |
| `max_subtopic_size` | `integer` | None | Max sub-topics per topic |
| `topic_limits_json` | `string` | `"{}"` | JSON dict of per-topic limits: `{"topic1": 3}` |
| `chats_str` | `string` | `"[]"` | Recent chat messages in JSON to enable relevance search |

**Response:** `UserProfileResponse`

```json
{
  "errno": 0,
  "data": {
    "profiles": [
      {
        "id": "profile-uuid",
        "content": "User is a junior school student",
        "attributes": {
          "topic": "education",
          "sub_topic": "level"
        },
        "created_at": "2024-01-15T10:00:00",
        "updated_at": "2024-01-15T10:00:00"
      }
    ]
  }
}
```

**Profile Filtering Logic:**

```mermaid
graph TD
    A["Get all profiles"]
    B["Sort by updated_at DESC"]
    C{"prefer_topics?"}
    D["Reorder: prefer_topics first"]
    E{"only_topics?"}
    F["Filter to only_topics"]
    G{"max_subtopic_size or topic_limits?"}
    H["Apply per-topic limits"]
    I{"topk?"}
    J["Take first topk"]
    K{"max_token_size?"}
    L["Truncate by token budget"]
    M["Return profiles"]
    
    A-->B
    B-->C
    C-->|Yes|D
    C-->|No|E
    D-->E
    E-->|Yes|F
    E-->|No|G
    F-->G
    G-->|Yes|H
    G-->|No|I
    H-->I
    I-->|Yes|J
    I-->|No|K
    J-->K
    K-->|Yes|L
    K-->|No|M
    L-->M
```

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

# Get all profiles
profiles = u.profile()

# Get only 'education' profiles, max 5
profiles = u.profile(only_topics=['education'], topk=5)

# Get profiles with token budget
profiles = u.profile(max_token_size=500)
```

**Sources:** [src/server/api/api.py:190-194](), [src/server/api/memobase_server/api_layer/profile.py:14-80](), [src/server/api/memobase_server/controllers/profile.py:10-72]()

### POST /users/profile/{user_id}

Add a new profile for the user.

**Path Parameters:** `user_id` (UUID)

**Request Body:** `ProfileDelta`

```json
{
  "content": "User likes basketball",
  "attributes": {
    "topic": "interest",
    "sub_topic": "sports"
  }
}
```

**Response:** `IdResponse`

**Sources:** [src/server/api/api.py:196-200](), [src/server/api/memobase_server/api_layer/profile.py:112-128]()

### PUT /users/profile/{user_id}/{profile_id}

Update an existing profile.

**Path Parameters:** `user_id` (UUID), `profile_id` (UUID)

**Request Body:** `ProfileDelta`

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:207-211](), [src/server/api/memobase_server/api_layer/profile.py:94-109]()

### DELETE /users/profile/{user_id}/{profile_id}

Delete a profile.

**Path Parameters:** `user_id` (UUID), `profile_id` (UUID)

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:213-217](), [src/server/api/memobase_server/api_layer/profile.py:83-91]()

## Event Management

Events represent user interactions and life events with temporal context. For detailed information about event structure and search, see [Event Management](#3.7).

### GET /users/event/{user_id}

Retrieve recent user events ordered by creation time (newest first).

**Path Parameters:** `user_id` (UUID)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `topk` | `integer` | `10` | Number of events to retrieve |
| `max_token_size` | `integer` | None | Max total tokens across all events |
| `need_summary` | `boolean` | `false` | Include event summaries |

**Response:** `UserEventsDataResponse`

```json
{
  "errno": 0,
  "data": {
    "events": [
      {
        "id": "event-uuid",
        "event_data": {
          "profile_delta": [
            {
              "content": "Gus",
              "attributes": {"topic": "basic_info", "sub_topic": "name"}
            }
          ],
          "event_tip": "User introduced themselves as Gus",
          "event_tags": [
            {"tag": "emotion", "value": "happy"}
          ]
        },
        "created_at": "2024-01-15T10:00:00",
        "updated_at": "2024-01-15T10:00:00"
      }
    ]
  }
}
```

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

events = u.event(topk=10, max_token_size=1000)
```

**Sources:** [src/server/api/api.py:231-235](), [src/server/api/memobase_server/api_layer/event.py:9-29]()

### GET /users/event/search/{user_id}

Search events by semantic similarity to a query string using embedding-based search.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | `string` | Required | Search query |
| `topk` | `integer` | `10` | Number of results |
| `similarity_threshold` | `float` | `0.2` | Minimum similarity score (0-1) |
| `time_range_in_days` | `integer` | `180` | Only search events within this time range |
| `use_gists` | `boolean` | `true` | Search event gists (compressed) or full events |

**Response:** `UserEventGistsDataResponse` or `UserEventsDataResponse`

```json
{
  "errno": 0,
  "data": {
    "events": [
      {
        "id": "event-uuid",
        "event_data": {...},
        "similarity": 0.85,
        "created_at": "2024-01-15T10:00:00"
      }
    ]
  }
}
```

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

# Search events
events = u.search_event('happy moments', topk=5)

# Search with custom threshold
events = u.search_event('work meetings', similarity_threshold=0.5, time_range_in_days=30)
```

**Sources:** [src/server/api/api.py:249-253](), [src/server/api/memobase_server/api_layer/event.py:55-81]()

### GET /users/event_gist/search/{user_id}

Search compressed event summaries (gists) by semantic similarity. Gists provide more efficient search for large event histories.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:** Same as event search

**Response:** `UserEventGistsDataResponse`

**Sources:** [src/server/api/api.py:255-259](), [src/server/api/memobase_server/api_layer/event.py:84-100]()

### GET /users/event_tags/search/{user_id}

Search events by tags. Tags must be configured in `config.yaml` under `event_tags`. See [Event Tagging and Summarization](#6.4) for configuration details.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tags` | `string` | None | Comma-separated tag names (AND condition): `"emotion,romance"` |
| `tag_values` | `string` | None | Comma-separated tag=value pairs: `"emotion=happy,topic=work"` |
| `topk` | `integer` | `10` | Number of results |

**Response:** `UserEventsDataResponse`

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

# Search for events with specific tags (AND condition)
events = u.search_event_by_tags(tags=["emotion", "romance"])

# Search for events with specific tag values
events = u.search_event_by_tags(tag_values={"emotion": "happy", "topic": "work"})

# Combine both filters
events = u.search_event_by_tags(tags=["emotion"], tag_values={"topic": "work"})
```

**Sources:** [src/server/api/api.py:261-265](), [src/server/api/memobase_server/api_layer/event.py:103-128](), [docs/site/features/event/event_tag.mdx:40-56]()

### PUT /users/event/{user_id}/{event_id}

Update event data.

**Path Parameters:** `user_id` (UUID), `event_id` (UUID)

**Request Body:** `EventData`

```json
{
  "event_tip": "Updated event description",
  "event_tags": [
    {"tag": "emotion", "value": "excited"}
  ]
}
```

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:237-241](), [src/server/api/memobase_server/api_layer/event.py:42-52]()

### DELETE /users/event/{user_id}/{event_id}

Delete an event.

**Path Parameters:** `user_id` (UUID), `event_id` (UUID)

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:243-247](), [src/server/api/memobase_server/api_layer/event.py:32-39]()

## Buffer Management

The buffer system accumulates blobs before batch processing to optimize LLM API costs. For detailed information about the buffer system, see [Buffer System and Async Processing](#3.3).

### POST /users/buffer/{user_id}/{buffer_type}

Manually flush the buffer for a user, triggering immediate processing of all idle blobs.

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `user_id` | `UUID` | User ID |
| `buffer_type` | `BlobType` | Buffer type: `chat`, `summary`, `doc` |

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `wait_process` | `boolean` | `false` | Wait for processing to complete |

**Response:** `ChatModalAPIResponse`

```json
{
  "errno": 0,
  "data": [
    {
      "event_id": "event-uuid",
      "add_profiles": ["profile-1", "profile-2"],
      "update_profiles": [],
      "delete_profiles": []
    }
  ]
}
```

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

# Asynchronous flush (returns immediately)
u.flush()

# Synchronous flush (waits for processing)
results = u.flush(sync=True)
```

**Sources:** [src/server/api/api.py:219-223](), [src/server/api/memobase_server/api_layer/buffer.py:10-48]()

### GET /users/buffer/capacity/{user_id}/{buffer_type}

Get buffer IDs filtered by status.

**Path Parameters:** `user_id` (UUID), `buffer_type` (BlobType)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `status` | `enum` | `"processing"` | Status: `idle`, `processing`, `failed`, `done` |

**Response:** `IdsResponse`

**Sources:** [src/server/api/api.py:225-229](), [src/server/api/memobase_server/api_layer/buffer.py:51-64]()

## Context Generation

Context generation combines profiles and events into a formatted string for use in LLM prompts. For detailed information, see [Context Generation](#3.8).

### GET /users/context/{user_id}

Generate a formatted context string combining user profiles and relevant events.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_token_size` | `integer` | `1000` | Max total tokens for context |
| `prefer_topics` | `array[string]` | None | Topics to prioritize |
| `only_topics` | `array[string]` | None | Only include these topics |
| `max_subtopic_size` | `integer` | None | Max sub-topics per topic |
| `topic_limits_json` | `string` | `"{}"` | Per-topic limits JSON |
| `profile_event_ratio` | `float` | `0.6` | Ratio of tokens for profiles vs events |
| `require_event_summary` | `boolean` | `false` | Include event summaries |
| `chats_str` | `string` | `"[]"` | Recent chat messages for relevance search |
| `event_similarity_threshold` | `float` | `0.2` | Similarity threshold for event search |
| `time_range_in_days` | `integer` | `180` | Event time range |
| `customize_context_prompt` | `string` | None | Custom template with `{profile_section}` and `{event_section}` |
| `full_profile_and_only_search_event` | `boolean` | `true` | If false, search both profiles and events |
| `fill_window_with_events` | `boolean` | `false` | Fill remaining tokens with more events |

**Response:** `UserContextDataResponse`

```json
{
  "errno": 0,
  "data": {
    "context": "# User Information\n\n## Basic Info\n- name: Gus\n\n## Education\n- level: junior school student\n\n# Recent Events\n- User introduced themselves (2024-01-15)"
  }
}
```

**Context Generation Flow:**

```mermaid
graph TD
    A["Get user profiles"]
    B["Calculate token budgets"]
    C{"chats_str provided?"}
    D["Search relevant events by embedding"]
    E["Get recent events by time"]
    F["Truncate profiles by token budget"]
    G["Truncate events by token budget"]
    H{"customize_context_prompt?"}
    I["Use custom template"]
    J["Use default template"]
    K["Format final context"]
    
    A-->B
    B-->C
    C-->|Yes|D
    C-->|No|E
    D-->F
    E-->F
    F-->G
    G-->H
    H-->|Yes|I
    H-->|No|J
    I-->K
    J-->K
```

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

# Basic context
context = u.context(max_token_size=1000)

# Context with relevance search
recent_messages = [
    {"role": "user", "content": "What do you know about my education?"}
]
context = u.context(
    max_token_size=1000,
    chats_str=json.dumps(recent_messages),
    only_topics=['education']
)

# Custom template
custom_prompt = """
# Memory
## Background:
{profile_section}

## Recent Events:
{event_section}
"""
context = u.context(customize_context_prompt=custom_prompt)
```

**Sources:** [src/server/api/api.py:267-271](), [src/server/api/memobase_server/api_layer/context.py:12-122]()

## Experimental Endpoints

### POST /users/profile/import/{user_id}

Import external context as chat messages for processing. This experimental endpoint allows bulk import of user information.

**Path Parameters:** `user_id` (UUID)

**Request Body:** `UserContextImport`

```json
{
  "context": "User is a software engineer living in San Francisco..."
}
```

The context is wrapped in a chat message and processed through the standard pipeline.

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:202-205](), [src/server/api/memobase_server/api_layer/profile.py:131-186]()

### POST /users/roleplay/proactive/{user_id}

Experimental endpoint for generating proactive conversation topics based on user profiles and current conversation.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:** Same profile filtering as `/users/profile/{user_id}`

**Request Body:** `ProactiveTopicRequest`

```json
{
  "messages": [
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi!"}
  ],
  "agent_context": "You are a friendly assistant..."
}
```

**Response:** `ProactiveTopicResponse`

```json
{
  "errno": 0,
  "data": {
    "action": "new_topic",
    "topic_prompt": "Ask about their education journey"
  }
}
```

**Sources:** [src/server/api/api.py:274-278](), [src/server/api/memobase_server/api_layer/roleplay.py:12-61]()

## Data Models Reference

### Common Types

**UUID Types**

UUIDs can be either UUID v4 or UUID v5 format:
- UUID v4: Random UUID
- UUID v5: Deterministic UUID based on namespace and name

**ProfileAttributes**

```json
{
  "topic": "string",
  "sub_topic": "string"
}
```

**EventTag**

```json
{
  "tag": "string",
  "value": "string"
}
```

**OpenAICompatibleMessage**

```json
{
  "role": "user|assistant|system",
  "content": "string",
  "alias": "optional_string",
  "created_at": "optional_datetime"
}
```

**Sources:** [src/server/api/memobase_server/models/response.py:34-169]()

## Testing and Validation

The API test suite demonstrates all endpoint functionality:

**Test Coverage:**

```mermaid
graph LR
    subgraph "Test Categories"
        T1["User CRUD"]
        T2["Blob CRUD"]
        T3["Profile Operations"]
        T4["Event Operations"]
        T5["Buffer Processing"]
        T6["Search"]
        T7["Config Validation"]
    end
    
    T1 --> TC1["test_user_api_curd"]
    T1 --> TC2["test_user_create_with_id"]
    T2 --> TC3["test_blob_api_curd"]
    T2 --> TC4["test_chat_blob_param_api"]
    T3 --> TC5["test_api_user_profile"]
    T4 --> TC6["test_api_user_event"]
    T5 --> TC7["test_api_user_flush_buffer"]
    T6 --> TC8["test_api_event_search"]
    T6 --> TC9["test_api_event_search_by_tags"]
    T7 --> TC10["test_api_project_invalid_profile_config"]
```

**Sources:** [src/server/api/tests/test_api.py:105-722]()

## Error Handling Best Practices

1. **Check errno**: Always check `errno` in the response. Non-zero values indicate errors.

2. **Handle 503 Service Unavailable**: This typically indicates billing limits. Check `errmsg` for details about quota refill time.

3. **Validate UUIDs**: Ensure user IDs and other IDs are valid UUID v4 or v5 format. Invalid UUIDs return 422 status.

4. **Handle 404 Not Found**: Resource may have been deleted or never existed.

5. **Retry Logic**: For 500-level errors (except 503), implement exponential backoff retry.

**Example Error Handling:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')

try:
    user = client.get_user('invalid-uuid')
except Exception as e:
    print(f"Error: {e}")
    # Handle specific error codes
```

**Sources:** [src/server/api/memobase_server/models/response.py:12-32](), [src/server/api/api.py:51-82]()

---

