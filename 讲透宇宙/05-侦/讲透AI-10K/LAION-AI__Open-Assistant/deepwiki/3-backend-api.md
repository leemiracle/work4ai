<!-- source: DeepWiki mcp.deepwiki.com · repo LAION-AI/Open-Assistant · page 3 Backend API · fetched 2026-11-19 -->

# Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/alembic/versions/2023_01_10_1733-846cc08ac79f_add_enabled_deleted_notes_fields_to_user.py](backend/alembic/versions/2023_01_10_1733-846cc08ac79f_add_enabled_deleted_notes_fields_to_user.py)
- [backend/alembic/versions/2023_01_12_0119-befa42582ea4_remove_accepted_messages_from_message_.py](backend/alembic/versions/2023_01_12_0119-befa42582ea4_remove_accepted_messages_from_message_.py)
- [backend/alembic/versions/2023_02_01_1010-f60958968ff8_add_won_prompt_lottery_date_to_mts.py](backend/alembic/versions/2023_02_01_1010-f60958968ff8_add_won_prompt_lottery_date_to_mts.py)
- [backend/main.py](backend/main.py)
- [backend/oasst_backend/api/deps.py](backend/oasst_backend/api/deps.py)
- [backend/oasst_backend/api/v1/api.py](backend/oasst_backend/api/v1/api.py)
- [backend/oasst_backend/api/v1/frontend_messages.py](backend/oasst_backend/api/v1/frontend_messages.py)
- [backend/oasst_backend/api/v1/frontend_users.py](backend/oasst_backend/api/v1/frontend_users.py)
- [backend/oasst_backend/api/v1/leaderboards.py](backend/oasst_backend/api/v1/leaderboards.py)
- [backend/oasst_backend/api/v1/messages.py](backend/oasst_backend/api/v1/messages.py)
- [backend/oasst_backend/api/v1/tasks.py](backend/oasst_backend/api/v1/tasks.py)
- [backend/oasst_backend/api/v1/users.py](backend/oasst_backend/api/v1/users.py)
- [backend/oasst_backend/api/v1/utils.py](backend/oasst_backend/api/v1/utils.py)
- [backend/oasst_backend/config.py](backend/oasst_backend/config.py)
- [backend/oasst_backend/database.py](backend/oasst_backend/database.py)
- [backend/oasst_backend/models/db_payload.py](backend/oasst_backend/models/db_payload.py)
- [backend/oasst_backend/models/message.py](backend/oasst_backend/models/message.py)
- [backend/oasst_backend/models/message_tree_state.py](backend/oasst_backend/models/message_tree_state.py)
- [backend/oasst_backend/models/user.py](backend/oasst_backend/models/user.py)
- [backend/oasst_backend/prompt_repository.py](backend/oasst_backend/prompt_repository.py)
- [backend/oasst_backend/task_repository.py](backend/oasst_backend/task_repository.py)
- [backend/oasst_backend/tree_manager.py](backend/oasst_backend/tree_manager.py)
- [backend/oasst_backend/user_repository.py](backend/oasst_backend/user_repository.py)
- [backend/oasst_backend/user_stats_repository.py](backend/oasst_backend/user_stats_repository.py)
- [oasst-shared/oasst_shared/exceptions/oasst_api_error.py](oasst-shared/oasst_shared/exceptions/oasst_api_error.py)
- [oasst-shared/oasst_shared/schemas/protocol.py](oasst-shared/oasst_shared/schemas/protocol.py)

</details>



The Backend API is the central component of the Open Assistant system that facilitates communication between the web frontend and the database. It manages users, tasks, message trees, and provides the infrastructure for data collection and model training. This page documents the architecture, key components, and functionality of the backend API.

For information about the Web Frontend, see [Web Frontend](#2), and for the Inference API, see [Inference System](#4).

## Architecture Overview

The Backend API is built with FastAPI and uses PostgreSQL as its database. It serves as the bridge between users interacting with the frontend and the data used for training models.

```mermaid
flowchart TD
    subgraph "Backend API System"
        APIEndpoints["API Endpoints"] --> Repositories
        Repositories --> TreeManager["Tree Manager"]
        TaskFlow["Task Distribution System"]
        Repositories --> Database[("PostgreSQL Database")]
    end

    WebFrontend["Web Frontend"] -->|"REST API calls"| APIEndpoints
    WebFrontend -->|"User Tasks & Responses"| TaskFlow
    TaskFlow --> Repositories
    TreeManager --> Database
    Database --> DataExport["Data Export for Training"]
```

Sources:
- [backend/main.py:34-36]()
- [backend/oasst_backend/api/v1/api.py:1-30]()
- [backend/oasst_backend/database.py:1-15]()

## Core Components

The Backend API consists of several key components that work together to manage data and process requests.

```mermaid
flowchart TD
    subgraph "API Endpoints"
        TasksAPI["Tasks API\n/api/v1/tasks"]
        MessagesAPI["Messages API\n/api/v1/messages"]
        UsersAPI["Users API\n/api/v1/users"]
        LeaderboardAPI["Leaderboard API\n/api/v1/leaderboards"]
        OtherAPIs["Other APIs"]
    end

    subgraph "Repositories"
        PromptRepository["PromptRepository\nManages messages & prompts"]
        UserRepository["UserRepository\nManages users"]
        TaskRepository["TaskRepository\nManages tasks"]
    end

    subgraph "Core Services"
        TreeManager["TreeManager\nManages conversation trees"]
        UserStatsRepository["UserStatsRepository\nHandles statistics & leaderboards"]
    end

    TasksAPI --> TaskRepository
    MessagesAPI --> PromptRepository
    UsersAPI --> UserRepository
    LeaderboardAPI --> UserStatsRepository

    PromptRepository --> TreeManager
    TaskRepository --> TreeManager
    
    TreeManager --> Database[("PostgreSQL")]
    PromptRepository --> Database
    TaskRepository --> Database
    UserRepository --> Database
    UserStatsRepository --> Database
```

Sources:
- [backend/oasst_backend/api/v1/api.py:1-30]()
- [backend/oasst_backend/prompt_repository.py:59-65]()
- [backend/oasst_backend/tree_manager.py:152-164]()
- [backend/oasst_backend/user_repository.py:17-23]()
- [backend/oasst_backend/user_stats_repository.py:95-101]()

### Main Repositories

1. **PromptRepository**: Manages messages and conversation data
   - Stores messages, handles replies, and manages message trees
   - Methods for retrieving conversations and message trees

2. **UserRepository**: Manages user data
   - Creates and updates user records
   - Authenticates users and manages user permissions

3. **TaskRepository**: Manages task distribution
   - Creates tasks for users
   - Tracks task status and completion
   - Handles task expiration

4. **TreeManager**: Core service that manages the lifecycle of conversation trees
   - Controls message tree state transitions
   - Handles task selection logic
   - Manages quality control for conversations

Sources:
- [backend/oasst_backend/prompt_repository.py:59-106]()
- [backend/oasst_backend/user_repository.py:17-23]()
- [backend/oasst_backend/task_repository.py:36-49]()
- [backend/oasst_backend/tree_manager.py:152-164]()

## Database Models

The Backend API uses several key database models to represent and store data.

| Model | Description | Key Fields |
|-------|-------------|------------|
| User | Represents a system user | id, username, auth_method, display_name, enabled, deleted |
| Message | Represents a message in a conversation | id, parent_id, message_tree_id, user_id, role, text, lang |
| MessageTreeState | Tracks the state of a conversation tree | message_tree_id, state, active, goal_tree_size |
| Task | Represents a task assigned to a user | id, user_id, message_tree_id, parent_message_id, done, ack |
| ApiClient | Represents a client application | id, api_key, description, trusted |

Sources:
- [backend/oasst_backend/models/user.py:11-63]()
- [backend/oasst_backend/models/message.py:18-102]()
- [backend/oasst_backend/models/message_tree_state.py:75-89]()
- [backend/oasst_backend/models/db_payload.py:8-49]()

## API Endpoints

### Tasks API

The Tasks API is responsible for distributing and managing tasks for users.

#### Request a Task
```
POST /api/v1/tasks/
```
- Creates a new task based on availability
- Returns a task for the client to complete
- Handled by `request_task()` in tasks.py

#### Check Task Availability
```
POST /api/v1/tasks/availability
```
- Returns a count of available tasks by type
- Handled by `tasks_availability()` in tasks.py

#### Task Acknowledgment
```
POST /api/v1/tasks/{task_id}/ack
```
- Client acknowledges receipt of a task
- Associates a frontend message ID with the task
- Handled by `tasks_acknowledge()` in tasks.py

#### Submit Task Interaction
```
POST /api/v1/tasks/interaction
```
- Client submits an interaction for a task (reply, rating, ranking, label)
- Handled by `tasks_interaction()` in tasks.py

Sources:
- [backend/oasst_backend/api/v1/tasks.py:21-57]()
- [backend/oasst_backend/api/v1/tasks.py:84-103]()
- [backend/oasst_backend/api/v1/tasks.py:106-133]()
- [backend/oasst_backend/api/v1/tasks.py:159-186]()

### Messages API

The Messages API handles retrieval and manipulation of messages and conversations.

#### Query Messages
```
GET /api/v1/messages/
```
- Retrieves messages based on query parameters
- Handled by `query_messages()` in messages.py

#### Get Message
```
GET /api/v1/messages/{message_id}
```
- Retrieves a specific message by ID
- Handled by `get_message()` in messages.py

#### Get Conversation
```
GET /api/v1/messages/{message_id}/conversation
```
- Retrieves a conversation starting from a message
- Handled by `get_conv()` in messages.py

#### Get Message Tree
```
GET /api/v1/messages/{message_id}/tree
```
- Retrieves an entire message tree
- Handled by `get_tree()` in messages.py

#### Delete Message
```
DELETE /api/v1/messages/{message_id}
```
- Marks a message as deleted
- Handled by `mark_message_deleted()` in messages.py

Sources:
- [backend/oasst_backend/api/v1/messages.py:22-56]()
- [backend/oasst_backend/api/v1/messages.py:149-162]()
- [backend/oasst_backend/api/v1/messages.py:165-179]()
- [backend/oasst_backend/api/v1/messages.py:182-200]()
- [backend/oasst_backend/api/v1/messages.py:318-327]()

### Users API

The Users API handles user management operations.

#### Get Users
```
GET /api/v1/users/by_username
GET /api/v1/users/by_display_name
GET /api/v1/users/cursor
```
- Retrieves users based on query parameters
- Handled by various functions in users.py

#### Get User
```
GET /api/v1/users/{user_id}
```
- Retrieves a specific user by ID
- Handled by `get_user()` in users.py

#### Update User
```
PUT /api/v1/users/{user_id}
```
- Updates a user's information
- Handled by `update_user()` in users.py

#### Delete User
```
DELETE /api/v1/users/{user_id}
```
- Marks a user as deleted
- Handled by `delete_user()` in users.py

Sources:
- [backend/oasst_backend/api/v1/users.py:21-47]()
- [backend/oasst_backend/api/v1/users.py:50-76]()
- [backend/oasst_backend/api/v1/users.py:173-185]()
- [backend/oasst_backend/api/v1/users.py:188-203]()
- [backend/oasst_backend/api/v1/users.py:206-217]()

## Authentication and Authorization

The Backend API uses API keys for authentication. Keys are passed either as a query parameter (`api_key`) or as a header (`X-API-Key`).

```mermaid
flowchart TD
    Client["API Client"] -->|"Request with API Key"| APIKeyValidation["API Key Validation"]
    APIKeyValidation -->|"Valid API Key"| APIClientLookup["API Client Lookup"]
    APIClientLookup -->|"Trusted Client"| FullAccess["Full API Access"]
    APIClientLookup -->|"Regular Client"| LimitedAccess["Limited API Access"]
    APIKeyValidation -->|"Invalid API Key"| Error["401 Unauthorized"]
```

The API distinguishes between two types of clients:
- **Trusted clients**: Have full access to all endpoints, including administrative functions
- **Regular clients**: Have limited access to certain endpoints

Authentication is handled by the `api_auth()` function in `deps.py`, which validates the API key and returns the corresponding `ApiClient` record.

The system also implements rate limiting using Redis to prevent abuse.

Sources:
- [backend/oasst_backend/api/deps.py:31-39]()
- [backend/oasst_backend/api/deps.py:92-105]()
- [backend/oasst_backend/api/deps.py:115-126]()
- [backend/main.py:111-132]()

## Task Distribution and Processing

The task distribution system is a core part of the Backend API, responsible for assigning appropriate tasks to users and processing their responses.

```mermaid
sequenceDiagram
    participant WebFrontend as "Web Frontend"
    participant TasksAPI as "Tasks API"
    participant TreeManager as "Tree Manager"
    participant PromptRepo as "Prompt Repository"
    participant Database as "Database"
    
    WebFrontend->>TasksAPI: POST /api/v1/tasks/
    TasksAPI->>TreeManager: next_task()
    TreeManager->>Database: Query available tasks
    Database-->>TreeManager: Task data
    TreeManager->>TreeManager: Determine appropriate task type
    TreeManager-->>TasksAPI: Task object
    TasksAPI-->>WebFrontend: Task object
    
    WebFrontend->>TasksAPI: POST /api/v1/tasks/{task_id}/ack
    TasksAPI->>Database: Update task status
    Database-->>TasksAPI: Confirmation
    TasksAPI-->>WebFrontend: 204 No Content
    
    WebFrontend->>TasksAPI: POST /api/v1/tasks/interaction
    TasksAPI->>TreeManager: handle_interaction()
    TreeManager->>PromptRepo: Store interaction
    PromptRepo->>Database: Update database
    Database-->>PromptRepo: Confirmation
    PromptRepo-->>TreeManager: Success
    TreeManager-->>TasksAPI: Task Done
    TasksAPI-->>WebFrontend: Task Done response
```

The task distribution process includes:

1. **Task Request**: Client requests a task via the Tasks API
2. **Task Selection**: TreeManager determines the appropriate task type based on:
   - Available message trees
   - User's role and capabilities
   - System priorities (e.g., prioritizing ranking tasks)
3. **Task Creation**: A task is created and returned to the client
4. **Task Acknowledgment**: Client acknowledges the task to indicate it's being worked on
5. **Task Interaction**: Client submits a response to the task
6. **Interaction Processing**: The interaction is processed and stored in the database

Sources:
- [backend/oasst_backend/api/v1/tasks.py:56-81]()
- [backend/oasst_backend/tree_manager.py:408-721]()
- [backend/oasst_backend/api/v1/tasks.py:159-186]()
- [backend/oasst_backend/tree_manager.py:723-822]()

## Message Tree Management

Message trees are a fundamental concept in Open Assistant, representing conversations with multiple branches. The TreeManager component manages the lifecycle of these trees.

```mermaid
stateDiagram-v2
    [*] --> INITIAL_PROMPT_REVIEW: "New Prompt Created"
    INITIAL_PROMPT_REVIEW --> PROMPT_LOTTERY_WAITING: "Passed Initial Review"
    INITIAL_PROMPT_REVIEW --> ABORTED_LOW_GRADE: "Failed Review"
    PROMPT_LOTTERY_WAITING --> GROWING: "Selected in Prompt Lottery"
    GROWING --> RANKING: "Sufficient Replies"
    RANKING --> READY_FOR_SCORING: "Sufficient Rankings"
    READY_FOR_SCORING --> READY_FOR_EXPORT: "Scoring Completed"
    READY_FOR_SCORING --> SCORING_FAILED: "Scoring Error"
    GROWING --> ABORTED_LOW_GRADE: "Poor Quality"
    GROWING --> HALTED_BY_MODERATOR: "Moderator Action"
    RANKING --> HALTED_BY_MODERATOR: "Moderator Action"
```

Message tree states include:

1. **INITIAL_PROMPT_REVIEW**: A new prompt is created and awaiting review
2. **PROMPT_LOTTERY_WAITING**: Prompt passed review and is waiting to be selected
3. **GROWING**: The prompt is active and collecting replies
4. **RANKING**: The tree has sufficient replies and is collecting rankings
5. **READY_FOR_SCORING**: The tree has sufficient rankings and is ready for scoring
6. **READY_FOR_EXPORT**: The tree has been scored and is ready for export
7. **ABORTED_LOW_GRADE**: The tree was aborted due to low quality
8. **HALTED_BY_MODERATOR**: The tree was halted by a moderator

The TreeManager handles the logic for transitioning between these states based on user interactions and system criteria.

Sources:
- [backend/oasst_backend/models/message_tree_state.py:11-53]()
- [backend/oasst_backend/tree_manager.py:152-164]()
- [backend/oasst_backend/tree_manager.py:251-347]()

## Configuration and Settings

The Backend API is configured through the `Settings` class in `config.py`, which uses Pydantic's `BaseSettings` for environment variable parsing and validation.

Key configuration areas include:

1. **TreeManagerConfiguration**: Controls tree growth parameters
   - `max_active_trees`: Maximum number of concurrently active trees
   - `max_tree_depth`: Maximum depth of any message tree
   - `max_children_count`: Maximum number of children per message
   - `goal_tree_size`: Target number of messages per tree

2. **Database Configuration**
   - Connection parameters for PostgreSQL
   - Pool sizes and connection limits

3. **Authentication Settings**
   - API key configurations
   - JWT token settings

4. **Rate Limiting**
   - Limits for different API endpoints
   - Redis settings for rate limit enforcement

Sources:
- [backend/oasst_backend/config.py:8-156]()
- [backend/oasst_backend/config.py:159-287]()

## Error Handling

The Backend API implements a comprehensive error handling system using the `OasstError` class and `OasstErrorCode` enum.

```mermaid
flowchart TD
    Request["API Request"] --> Handling["Request Handling"]
    Handling -->|"Error occurs"| ErrorHandler["Error Handler"]
    ErrorHandler --> OasstError["OasstError\nCustom error type"]
    OasstError --> ErrorResponse["JSON Error Response\n{error_code, message}"]
    ErrorResponse --> Client["Client"]
```

Errors are returned as JSON objects with a standardized structure:
```json
{
  "error_code": 2001,
  "message": "Message with ID XYZ not found"
}
```

Common error codes include:
- Generic errors (0-1000): General system errors
- Task errors (1000-2000): Errors related to tasks
- Repository errors (2000-3000): Errors in data manipulation
- User errors (4000-5000): User-related errors

The error handling system ensures consistent error reporting across the API and helps clients handle errors appropriately.

Sources:
- [oasst-shared/oasst_shared/exceptions/oasst_api_error.py:5-109]()
- [backend/main.py:39-58]()

## Integration with Other System Components

The Backend API integrates with other major components of the Open Assistant system:

1. **Web Frontend**: The primary client of the Backend API
   - Requests tasks for users
   - Submits user interactions
   - Retrieves user and conversation data

2. **Model Training System**: Consumes data exported from the Backend API
   - Uses message trees for training models
   - Requires properly formatted and cleaned data

3. **Inference System**: A separate API for chat interactions
   - Shares some database models with the Backend API
   - Operates independently for real-time inference

The Backend API is designed to be the central data management system, providing structured data for both user interactions and model training.

Sources:
- [backend/oasst_backend/api/v1/api.py:1-30]()
- [backend/oasst_backend/tree_manager.py:152-164]()

## Summary

The Backend API is a robust FastAPI-based system that serves as the backbone of the Open Assistant platform. It handles user management, task distribution, and conversation tree management, providing the necessary infrastructure for collecting high-quality conversational data for training language models.

Key aspects include:
- RESTful API design with clear endpoint organization
- Comprehensive data models with PostgreSQL storage
- Sophisticated tree management system for conversation quality
- Authentication and authorization mechanisms
- Error handling and validation
- Integration with other system components

The Backend API is designed to scale and support the data collection and preparation needed for training high-quality assistant models.

---

