<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 10 Instant Messaging (IM) Module · fetched 2026-11-17 -->

# Instant Messaging (IM) Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/friend/ImFriendRequestController.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/friend/ImFriendRequestController.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/group/ImGroupController.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/group/ImGroupController.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/group/vo/ImGroupRespVO.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/group/vo/ImGroupRespVO.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/manager/friend/ImFriendRequestManagerController.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/manager/friend/ImFriendRequestManagerController.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/manager/friend/vo/ImFriendManagerPageReqVO.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/manager/friend/vo/ImFriendManagerPageReqVO.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/manager/friend/vo/ImFriendManagerRespVO.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/manager/friend/vo/ImFriendManagerRespVO.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/manager/friend/vo/ImFriendRequestManagerPageReqVO.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/manager/friend/vo/ImFriendRequestManagerPageReqVO.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/manager/friend/vo/ImFriendRequestManagerRespVO.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/controller/admin/manager/friend/vo/ImFriendRequestManagerRespVO.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/group/ImGroupDO.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/group/ImGroupDO.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/mysql/friend/ImFriendRequestMapper.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/mysql/friend/ImFriendRequestMapper.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/mysql/group/ImGroupMemberMapper.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/mysql/group/ImGroupMemberMapper.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/mysql/group/ImGroupRequestMapper.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/mysql/group/ImGroupRequestMapper.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/enums/friend/ImFriendStateEnum.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/enums/friend/ImFriendStateEnum.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/mq/consumer/friend/AdminUserProfileUpdateConsumer.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/mq/consumer/friend/AdminUserProfileUpdateConsumer.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/friend/ImFriendRequestService.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/friend/ImFriendRequestService.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/friend/ImFriendRequestServiceImpl.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/friend/ImFriendRequestServiceImpl.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/friend/ImFriendService.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/friend/ImFriendService.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/friend/ImFriendServiceImpl.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/friend/ImFriendServiceImpl.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/group/ImGroupMemberService.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/group/ImGroupMemberService.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/group/ImGroupMemberServiceImpl.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/group/ImGroupMemberServiceImpl.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/group/ImGroupRequestService.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/group/ImGroupRequestService.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/group/ImGroupRequestServiceImpl.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/group/ImGroupRequestServiceImpl.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/group/ImGroupServiceImpl.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/group/ImGroupServiceImpl.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/message/ImGroupMessageServiceImpl.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/message/ImGroupMessageServiceImpl.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/message/ImPrivateMessageServiceImpl.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/message/ImPrivateMessageServiceImpl.java)
- [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/websocket/ImWebSocketServiceImpl.java](yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/websocket/ImWebSocketServiceImpl.java)
- [yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/dal/mysql/message/ImGroupMessageMapperTest.java](yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/dal/mysql/message/ImGroupMessageMapperTest.java)
- [yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/friend/ImFriendRequestServiceImplTest.java](yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/friend/ImFriendRequestServiceImplTest.java)
- [yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/friend/ImFriendServiceImplTest.java](yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/friend/ImFriendServiceImplTest.java)
- [yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/group/ImGroupMemberServiceImplTest.java](yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/group/ImGroupMemberServiceImplTest.java)
- [yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/group/ImGroupRequestServiceImplTest.java](yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/group/ImGroupRequestServiceImplTest.java)
- [yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/group/ImGroupServiceImplTest.java](yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/group/ImGroupServiceImplTest.java)
- [yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/message/ImGroupMessageServiceImplTest.java](yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/message/ImGroupMessageServiceImplTest.java)
- [yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/message/ImPrivateMessageServiceImplTest.java](yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/message/ImPrivateMessageServiceImplTest.java)
- [yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/rtc/ImRtcCallServiceImplTest.java](yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/rtc/ImRtcCallServiceImplTest.java)
- [yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/sensitiveword/ImSensitiveWordServiceImplTest.java](yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/sensitiveword/ImSensitiveWordServiceImplTest.java)
- [yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/websocket/ImWebSocketServiceImplTest.java](yudao-module-im/src/test/java/cn/iocoder/yudao/module/im/service/websocket/ImWebSocketServiceImplTest.java)

</details>



## Purpose and Scope

The Instant Messaging (IM) module provides a comprehensive communication suite integrated into the enterprise platform. It supports private (1-on-1) messaging, group chats, social graph management (friends and groups), and real-time audio/video calls (RTC). The module is designed for high concurrency and reliability, utilizing WebSocket for real-time delivery and Redis for state caching.

This page serves as a high-level overview of the IM architecture and core services. For deep technical implementation details, refer to the following child pages:
- [Private and Group Messaging](#10.1) — Details on message sending, recall, offline synchronization, and read receipts.
- [Friend and Group Social Graph](#10.2) — Workflows for friend requests, relationship management, and group administration.
- [Real-Time Calls (RTC)](#10.3) — Integration with LiveKit for voice and video communication.

---

## System Architecture

The IM module is organized into several key service layers that handle messaging logic, relationship state, and real-time transport.

### Core Service Components

```mermaid
graph TB
    subgraph "Messaging Layer"
        PM["ImPrivateMessageServiceImpl<br/>Private Messaging"]
        GM["ImGroupMessageServiceImpl<br/>Group Messaging"]
        SW["ImSensitiveWordServiceImpl<br/>Content Filtering"]
    end

    subgraph "Social Graph Layer"
        FS["ImFriendServiceImpl<br/>Friend Relationships"]
        FR["ImFriendRequestServiceImpl<br/>Friend Requests"]
        GS["ImGroupServiceImpl<br/>Group Management"]
        MS["ImGroupMemberServiceImpl<br/>Member Roles"]
    end

    subgraph "Transport & Sync Layer"
        WS["ImWebSocketServiceImpl<br/>Real-time Delivery"]
        CR["ImConversationReadServiceImpl<br/>Read State Sync"]
    end

    PM --> WS
    GM --> WS
    PM --> FS
    GM --> GS
    FS --> WS
    FR --> WS
    GS --> GM
```
**Sources:** [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/message/ImPrivateMessageServiceImpl.java:52-68](), [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/message/ImGroupMessageServiceImpl.java:60-79](), [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/friend/ImFriendServiceImpl.java:50-61]()

### Data Entity Relationship

The following diagram maps natural language concepts to the primary database entities and service classes used in the codebase.

```mermaid
classDiagram
    class User {
        <<System Module>>
        AdminUserDO
    }
    class FriendRelationship {
        <<Entity>>
        ImFriendDO
        +Long userId
        +Long friendUserId
        +Boolean blocked
    }
    class FriendRequest {
        <<Entity>>
        ImFriendRequestDO
        +Integer handleResult
    }
    class Group {
        <<Entity>>
        ImGroupDO
        +Long ownerUserId
        +Boolean muteAll
    }
    class GroupMember {
        <<Entity>>
        ImGroupMemberDO
        +Integer role
    }
    class Message {
        <<Entity>>
        ImPrivateMessageDO
        ImGroupMessageDO
        +Integer type
        +String content
    }

    User "1" -- "0..*" FriendRelationship : has
    FriendRelationship "1" -- "1" User : targets
    User "1" -- "0..*" FriendRequest : sends/receives
    User "1" -- "0..*" GroupMember : joins
    Group "1" -- "0..*" GroupMember : contains
    User "1" -- "0..*" Message : sends
```
**Sources:** [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/friend/ImFriendDO.java](), [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/group/ImGroupDO.java](), [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/dataobject/message/ImPrivateMessageDO.java]()

---

## Key Functional Areas

### 1. Messaging and Real-Time Delivery
The system supports both `ImPrivateMessageService` for 1-on-1 chats and `ImGroupMessageService` for multi-user conversations. Messaging features include:
- **Idempotency:** Messages are deduplicated using `clientMessageId` [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/message/ImPrivateMessageServiceImpl.java:72-79]().
- **Content Validation:** Supports various content types (text, image, voice, etc.) with sensitive word filtering [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/message/ImPrivateMessageServiceImpl.java:80-87]().
- **WebSocket Push:** Notifications are pushed asynchronously to all relevant user terminals via `ImWebSocketService` [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/websocket/ImWebSocketServiceImpl.java:54-73]().

For details, see [Private and Group Messaging](#10.1).

### 2. Friend and Group Management
The social graph is managed through `ImFriendService` and `ImGroupService`.
- **Friend Requests:** Handled by `ImFriendRequestService`, supporting automated acceptance based on configuration [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/friend/ImFriendRequestServiceImpl.java:113-128]().
- **Relationship States:** Friends can be blocked, muted, or pinned [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/friend/ImFriendServiceImpl.java:144-163]().
- **Group Roles:** Groups support `OWNER`, `ADMIN`, and `NORMAL` roles, with specific permissions for muting members or updating group info [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/group/ImGroupMemberServiceImpl.java:118-131]().

For details, see [Friend and Group Social Graph](#10.2).

### 3. Real-Time Calls (RTC)
The IM module integrates with **LiveKit** to provide low-latency voice and video calls.
- **Session Management:** Tracks call participants and lifecycle.
- **Webhooks:** Processes server-side events from LiveKit to update call statuses in the local database.

For details, see [Real-Time Calls (RTC)](#10.3).

---

## Technical Specifications

### Standard Response and Notification Pattern
All IM actions follow a standardized notification pattern where the backend performs a database write and then triggers a WebSocket event.

| Event Type | Service Method | Notification Class |
|------------|----------------|--------------------|
| New Message | `sendPrivateMessage` | `ImPrivateMessageNotification` |
| Friend Request | `applyFriend` | `FriendRequestNotification` |
| Group Created | `createGroup` | `ImGroupMessageNotification` (type: `GROUP_CREATE`) |
| Read Receipt | `receiveReceipt` | `ImMessageReceiptNotification` |

**Sources:** [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/message/ImPrivateMessageServiceImpl.java:106-110](), [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/friend/ImFriendRequestServiceImpl.java:100-109](), [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/group/ImGroupServiceImpl.java:124-127]()

### Caching Strategy
The module heavily uses Redis to store volatile state and improve performance:
- **Friend State:** Cached via `FRIEND_STATE` key to avoid frequent joins during message validation [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/friend/ImFriendServiceImpl.java:64-65]().
- **Group Member IDs:** Cached via `GROUP_MEMBER_IDS` to quickly resolve message recipients for large groups [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/service/group/ImGroupMemberServiceImpl.java:94-96]().

**Sources:** [yudao-module-im/src/main/java/cn/iocoder/yudao/module/im/dal/redis/RedisKeyConstants.java]()

---

