<!-- source: DeepWiki mcp.deepwiki.com · repo heroiclabs/nakama · page 5 Authentication and Users · fetched 2026-11-12 -->

# Authentication and Users

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/console_account.go
- server/core_account.go
- server/core_authenticate.go
- server/core_friend.go
- server/core_link.go
- server/core_notification.go
- server/core_user.go
- server/core_wallet_test.go
- social/social.go

</details>





## Overview

The Authentication and Users system in Nakama manages user identity, authentication, account lifecycle, and user-to-user relationships. It provides a unified interface for multiple authentication providers, session management, account linking/unlinking, and user search.

For details on authentication provider support, see [Authentication Methods](#5.1). For social features, see [Social Features](#5.2). For group management, see [Groups and Clans](#5.3). For user data storage, see [Storage System](#6.1).

Sources: [server/core_authenticate.go](), [server/core_account.go](), [server/core_user.go](), [social/social.go]()


## Authentication Flow

Nakama supports multiple authentication methods, allowing users to authenticate via various identity providers or custom credentials. The authentication system validates credentials, creates or retrieves user accounts, and issues session tokens for client sessions.

### Authentication System and Code Entities

**Diagram: Authentication Flow and Related Code Entities**

```mermaid
flowchart TD
    A["Client"] -->|API Request| B["ApiServer.Authenticate*()"]
    B -->|Dispatch| C["server/core_authenticate.go"]
    C -->|Validate Tokens| D["social.Client (social/social.go)"]
    C -->|User Lookup/Create| DB["users (DB table)"]
    C -->|Generate| E["SessionTokenClaims JWT"]
    E -->|Token| A
    B -->|Cache| F["sessionCache"]
```

- `ApiServer.Authenticate*()` methods handle various auth requests ([server/api_authenticate.go]()).
- `core_authenticate.go` contains core logic for user lookup, creation, and validation.
- `social.Client` validates social provider tokens ([social/social.go]()).
- User accounts reside in the `users` table in the database.
- Sessions generate JWT tokens (`SessionTokenClaims`) and are cached in-memory.

Sources: [server/api_authenticate.go](), [server/core_authenticate.go](), [social/social.go]()



### Authentication Process

1. **Client Request**: The client sends an authentication request with credentials (email/password, device ID, social token, custom ID, etc.).
2. **Provider Validation**: The server validates credentials or tokens. Social tokens use the `social.Client` to verify with the provider.
3. **Account Lookup or Creation**: The system searches for an existing user matching the credentials. If none found and user creation is allowed, a new user record is inserted.
4. **Session Token Generation**: On success, a JWT session token is generated with user identity claims and returned.
5. **Session Caching**: The session is cached server-side for quick validation and presence tracking.

Sources: [server/core_authenticate.go](), [social/social.go]()


### Supported Authentication Methods

The following authentication methods are implemented with corresponding core functions and external validations:

| Method                 | Core Function                     | External Validation (social.Client)        | Storage Field       |
|------------------------|----------------------------------|--------------------------------------------|---------------------|
| Email/Password         | `AuthenticateEmail`              | N/A (bcrypt password hash)                  | `email` + `password`|
| Device ID              | `AuthenticateDevice`             | N/A                                        | `user_device` table  |
| Custom ID              | `AuthenticateCustom`             | N/A                                        | `custom_id`          |
| Apple Sign-In          | `AuthenticateApple`              | `CheckAppleToken`                           | `apple_id`           |
| Facebook Login         | `AuthenticateFacebook`           | `GetFacebookProfile`                        | `facebook_id`        |
| Facebook Instant Game  | `AuthenticateFacebookInstantGame`| `ExtractFacebookInstantGameID`              | `facebook_instant_game_id` |
| Google ID Token        | `AuthenticateGoogle`             | `CheckGoogleToken`                          | `google_id`          |
| GameCenter            | `AuthenticateGameCenter`          | `CheckGameCenterID`                         | `gamecenter_id`      |
| Steam                  | `AuthenticateSteam`              | `GetSteamProfile`                           | `steam_id`           |

- All social authentication methods verify tokens via respective social client methods.
- New accounts are created only if allowed (`create` boolean).
- Passwords for email auth are securely hashed with bcrypt.

Sources: [server/core_authenticate.go](), [social/social.go]()



#### Example: Email/Password Authentication

- Exposes `ApiServer.AuthenticateEmail` API method.
- Calls `AuthenticateEmail` in `core_authenticate.go`.
- Compares bcrypt-hashed password.
- Creates user if none exists (based on `create` flag).

Sources: [server/core_authenticate.go:284-356](), [server/api_authenticate.go:282-382]()


#### Example: Device ID Authentication

- Uses device identifier as credential.
- Calls `AuthenticateDevice` core function.
- Device ID linked in the `user_device` table for uniqueness.

Sources: [server/core_authenticate.go:182-282](), [server/api_authenticate.go:210-280]()


#### Example: Social Authentication

- Apple, Facebook, Google, Steam, and others handled similarly:
  - Validate token via `social.Client` methods like `CheckAppleToken`, `GetFacebookProfile`.
  - Create or fetch user account.
- See `AuthenticateApple`, `AuthenticateFacebook`, and `AuthenticateGoogle`.

Sources: [server/core_authenticate.go:39-119](), [server/core_authenticate.go:395-757](), [social/social.go:221-935]()


## User Accounts

User accounts represent players and their authentication identifiers, profile, and social metadata.

### User Data Model and Code Mapping

**Diagram: User Data Model and Code Entities**

```mermaid
classDiagram
    class users {
      <<table>>
      +UUID id
      +string username
      +string display_name
      +string avatar_url
      +string email
      +string password (bcrypt)
      +timestamp create_time
      +timestamp update_time
      +timestamp disable_time
      +json metadata
      +json wallet
      +string custom_id
      +string facebook_id
      +string facebook_instant_game_id
      +string google_id
      +string gamecenter_id
      +string steam_id
      +string apple_id
      +int edge_count
      +string lang_tag
      +string location
      +string timezone
    }

    class user_device {
      <<table>>
      +string id
      +UUID user_id
    }

    class user_edge {
      <<table>>
      +UUID source_id
      +UUID destination_id
      +int state
      +int position
      +timestamp update_time
      +json metadata
    }

    users "1" -- "*" user_device : "owns"
    users "1" -- "*" user_edge : "connected to"

    class api_Account {
      <<struct>>
    }
    class api_User {
      <<struct>>
    }
    users <.. api_Account : maps to
    users <.. api_User : maps to
```

- `users` table contains core user profile, credentials, social IDs, and metadata.
- User devices are stored in `user_device` table linking device IDs to users.
- Social friend/edge relations stored in `user_edge` table.
- API structs `api.Account` and `api.User` map database fields to API responses.

Sources: [server/core_account.go:54-142](), [server/core_user.go:213-248]()


### Account Properties

- **ID**: UUID unique user identifier.
- **Username**: Unique username string.
- **Authentication Identifiers**: IDs for Apple, Facebook, Google, Steam, custom IDs, email.
- **Profile Data**: Display name, avatar URL, language tag, location, timezone.
- **Metadata**: JSON field for arbitrary user data.
- **Wallet**: JSON field storing virtual currency and assets.
- **Edge Count**: Number of social connections.

Sources: [server/core_account.go:55-142](), [server/api_account.go:30-73]()



## Session Management

After successful authentication, Nakama issues a JWT session token representing the user session. Sessions are cached to enable presence tracking and rapid validation.

### Session Token Structure and Code Mapping

**Diagram: Session Token Claims and Code Entities**

```mermaid
classDiagram
    class SessionTokenClaims {
      +string TokenId
      +string UserId
      +string Username
      +map[string]string Vars
      +int64 ExpiresAt
      +int64 IssuedAt
    }
    SessionTokenClaims <--| inherits from | jwt_Claims
```

- `SessionTokenClaims` define JWT contents signed to create a session token.
- Contains user ID, username, session metadata.
- Defined in [server/api_authenticate.go:38-65]().

Sources: [server/api_authenticate.go:38-65]()



## Friend System

Supports friend relationships with states such as request sent/received, friends, blocked.

### Friend Relationship States and Code Mapping

**Diagram: Friend Relationship State Machine and Code Entities**

```mermaid
stateDiagram-v2
    [*] --> "Friends (state=0)"
    [*] --> "Request Sent (state=1)"
    [*] --> "Request Received (state=2)"
    [*] --> "Blocked (state=3)"

    "Request Sent (state=1)" --> "Friends (state=0)" : Accept
    "Request Received (state=2)" --> "Friends (state=0)" : Accept
    "Friends (state=0)" --> [*] : Delete
    "Request Sent (state=1)" --> [*] : Delete/Reject
    "Request Received (state=2)" --> [*] : Delete/Reject
    "Blocked (state=3)" --> [*] : Unblock

    note right of "Friends (state=0)"
      Both users connected
    end note
    note right of "Request Sent (state=1)"
      Outgoing friend request
    end note
    note right of "Request Received (state=2)"
      Incoming friend request
    end note
    note right of "Blocked (state=3)"
      User blocked
    end note
```

- Friend states stored as `state` in `user_edge` table.
- Operations like add, delete, block performed via core functions in `core_friend.go`.
- Notifications sent to users upon friend events.

Sources: [server/core_friend.go:189-321](), [server/core_friend.go:538-574](), [server/core_notification.go:41-48]()



### Friend Management Operations

| Operation    | Core Function    | Description                              |
|--------------|------------------|------------------------------------------|
| Add Friend   | `AddFriends`     | Send or accept friend requests           |
| List Friends | `ListFriends`    | Retrieve friends and pending requests    |
| Delete Friend| `DeleteFriends`  | Remove friend or cancel request           |
| Block Friend | `BlockFriends`   | Block user from interacting              |

- All update the `user_edge` edges between users.
- Notifications inform users of friend request, acceptance, and removal.

Sources: [server/core_friend.go](), [server/api_friend.go]()



### Friend Notifications

Friend actions generate notifications sent to involved users.

**Diagram: Friend Request Notification Flow**

```mermaid
sequenceDiagram
    participant User1
    participant ApiServer
    participant FriendUser

    User1->>ApiServer: Send AddFriends request
    ApiServer->>core_friend.go: Update user_edge state to 1 (Request Sent)
    core_friend.go->>core_notification.go: Send friend request notification (-2)
    ApiServer->>FriendUser: Deliver notification

    FriendUser->>ApiServer: Accept friend request
    ApiServer->>core_friend.go: Update user_edge state to 0 (Friends)
    core_friend.go->>core_notification.go: Send friend accept notification (-3)
    ApiServer->>User1: Deliver notification
```

Sources: [server/core_friend.go:512-534](), [server/core_notification.go:39-105]()



## Account Linking and Unlinking

Users can link multiple authentication methods to a single account to enable flexible login options. Conversely, they can unlink methods if desired.

### Account Linking/Unlinking and Code Entities

**Diagram: Authentication Methods Linked to User Account**

```mermaid
flowchart TD
    subgraph AuthenticationMethods
      AEmail["Email/Password"]
      ACustomID["Custom ID"]
      ADeviceID["Device ID"]
      AAppleID["Apple ID"]
      AFacebookID["Facebook ID"]
      AGoogleID["Google ID"]
      AGameCenter["GameCenter"]
      ASteamID["Steam ID"]
      AFBInstantGame["FB Instant Game"]
    end

    UserAccount["users (DB table)"]

    AEmail -->|Link/Unlink| UserAccount
    ACustomID -->|Link/Unlink| UserAccount
    ADeviceID -->|Link/Unlink| UserAccount
    AAppleID -->|Link/Unlink| UserAccount
    AFacebookID -->|Link/Unlink| UserAccount
    AGoogleID -->|Link/Unlink| UserAccount
    AGameCenter -->|Link/Unlink| UserAccount
    ASteamID -->|Link/Unlink| UserAccount
    AFBInstantGame -->|Link/Unlink| UserAccount

    ApiServerLink["ApiServer.Link*()"] -.-> |Calls| CoreLink["core_link.go"]
    ApiServerUnlink["ApiServer.Unlink*()"] -.-> |Calls| CoreUnlink["core_unlink.go"]

    Note[Note: A user must always have at least one linked authentication method to retain access.]
```

- Linking functions implement validation and database updates.
- Unlinking ensures user account does not become inaccessible by removing last auth method.
- API endpoints call the core link/unlink functions.

Sources: [server/core_link.go:34-195](), [server/core_unlink.go:30-143](), [server/api_link.go](), [server/api_unlink.go]()


### Linking Process

1. Validate new credentials or token for the auth method.
2. Check if credentials are already linked to another account.
3. Update the user's `users` table record to link the new identifier.
4. Import additional info if provided (e.g., email on Apple ID link).

Sources: [server/core_link.go:34-82](), [server/core_link.go:84-111](), [server/core_link.go:113-158](), [server/core_link.go:160-210]()



### Unlinking Process

1. Verify the user has more than one linked authentication method.
2. Remove the specified authentication ID from the user record.
3. Reject the operation if unlinking would orphan the account (no login methods left).

Sources: [server/core_unlink.go:30-143](), [server/api_unlink.go]()



## User Search and Retrieval

Nakama exposes APIs and core functions to retrieve user information and explore social graphs.

| Operation       | API Method          | Core Function      | Description                         |
|-----------------|---------------------|-------------------|-----------------------------------|
| Get Users       | `ApiServer.GetUsers` | `GetUsers`        | Retrieve users by IDs, usernames, Facebook IDs |
| List Friends    | `ApiServer.GetFriends`| `ListFriends`     | Return friends and friend requests |
| Get Friend IDs  | `GetFriendIDs`      | `GetFriendIDs`     | User's friend UUIDs                |
| Random Users    | `GetRandomUsers`    | `GetRandomUsers`   | Fetch random user list             |

Sources: [server/core_user.go:29-90](), [server/core_friend.go:46-186](), [server/api_user.go]()



## Summary

Nakama's Authentication and Users subsystem provides robust multi-provider authentication, comprehensive account management, and friend/social connection support. It integrates multiple external identity providers and supports custom auth schemes, linking them flexibly to user accounts stored securely in the database.

Sessions are managed through JWT tokens and cached for performance. Social features including friend requests, blocking, and notifications complement the core user management, supporting rich multiplayer experiences.

Deep technical details for authentication providers, social features, and groups are covered in the respective child pages:
- [Authentication Methods](#5.1)
- [Social Features](#5.2)
- [Groups and Clans](#5.3)

Sources: All above cited files and lines.

---

