<!-- source: DeepWiki mcp.deepwiki.com · repo xpzouying/xiaohongshu-mcp · page 4 Xiaohongshu Platform Operations · fetched 2026-11-19 -->

# Xiaohongshu Platform Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/API.md](docs/API.md)
- [xiaohongshu/comment_feed.go](xiaohongshu/comment_feed.go)
- [xiaohongshu/feed_detail.go](xiaohongshu/feed_detail.go)
- [xiaohongshu/publish.go](xiaohongshu/publish.go)
- [xiaohongshu/publish_video.go](xiaohongshu/publish_video.go)

</details>



This section documents all operations that interact with the Xiaohongshu platform. Platform operations live in the `xiaohongshu/` package as typed `*Action` structs, each constructed with a `rod.Page` and exposing one or more methods. The `XiaohongshuService` in `service.go` orchestrates these actions by creating a browser, injecting cookies, and calling the appropriate action constructor.

Child pages cover each functional area in detail:

- [Content Publishing](#4.1) — `PublishAction` for image and video posts. Covers `NewPublishImageAction` and `NewPublishVideoAction` constructors.
- [Feed Management and Retrieval](#4.2) — `FeedsListAction` and `FeedDetailAction`. Includes the complex `commentLoader` subsystem for deep comment extraction.
- [Search Functionality](#4.3) — `SearchAction` and the `FilterOption` struct for faceted search.
- [User Engagement Actions](#4.4) — `LikeAction`, `FavoriteAction`, `CommentFeedAction`, and `UserProfileAction`.

## Action Layer Overview

All platform operations in the `xiaohongshu/` package follow a constructor pattern: a `New*Action(page *rod.Page)` function returns an action struct, and the struct's method performs the operation. Each action is invoked once and discarded — there is no shared state between calls.

**Action types mapped to files and MCP tools:**

| Action Type | File | MCP Tool(s) | Returns |
|---|---|---|---|
| `LoginAction` | `xiaohongshu/login.go` | `check_login_status`, `get_login_qrcode` | login status, QR image |
| `PublishAction` | `xiaohongshu/publish.go` | `publish_content`, `publish_with_video` | publish result |
| `FeedsListAction` | `xiaohongshu/feeds.go` | `list_feeds` | `[]Feed` |
| `SearchAction` | `xiaohongshu/search.go` | `search_feeds` | `[]Feed` |
| `FeedDetailAction` | `xiaohongshu/feed_detail.go` | `get_feed_detail` | `FeedDetailResponse` |
| `CommentFeedAction` | `xiaohongshu/comment_feed.go` | `post_comment_to_feed`, `reply_comment_in_feed` | success/error |
| `LikeAction` | `xiaohongshu/like.go` | `like_feed` | success/error |
| `FavoriteAction` | `xiaohongshu/favorite.go` | `favorite_feed` | success/error |
| `UserProfileAction` | `xiaohongshu/user_profile.go` | `user_profile` | `UserProfileResponse` |

**Action layer architecture — constructors and method grouping:**

```mermaid
graph LR
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["LoginAction\n(login.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["PublishAction\n(publish.go/publish_video.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["FeedsListAction\n(feeds.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["SearchAction\n(search.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["FeedDetailAction\n(feed_detail.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["CommentFeedAction\n(comment_feed.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["LikeAction\n(like.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["FavoriteAction\n(favorite.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["UserProfileAction\n(user_profile.go)"]

    subgraph "Publishing Methods"
        ["PublishAction\n(publish.go/publish_video.go)"] --> ["Publish(PublishImageContent)"]
        ["PublishAction\n(publish.go/publish_video.go)"] --> ["PublishVideo(PublishVideoContent)"]
    end

    subgraph "Engagement Methods"
        ["CommentFeedAction\n(comment_feed.go)"] --> ["PostComment()"]
        ["CommentFeedAction\n(comment_feed.go)"] --> ["ReplyToComment()"]
    end
```

Sources: [xiaohongshu/publish.go:30-38](), [xiaohongshu/publish_video.go:28-53](), [xiaohongshu/feed_detail.go:65-71](), [xiaohongshu/comment_feed.go:14-21](), [xiaohongshu/feeds.go:1-20](), [xiaohongshu/search.go:1-20]()

## Data Model Overview

All platform data models are defined in `xiaohongshu/types.go`. They reflect the shape of data embedded in Xiaohongshu's `window.__INITIAL_STATE__` object and returned to callers via `XiaohongshuService`.

### Core Structs in `xiaohongshu/types.go`

| Struct | Purpose | Key Fields |
|---|---|---|
| `Feed` | Single content item from list or search | `ID`, `XsecToken`, `NoteCard` |
| `NoteCard` | Metadata attached to a `Feed` | `DisplayTitle`, `User`, `InteractInfo`, `Cover`, `Video` |
| `User` | Author info embedded in `NoteCard` | `UserID`, `Nickname`, `Avatar` |
| `InteractInfo` | Engagement counters | `LikedCount`, `CommentCount`, `SharedCount`, `CollectedCount` |
| `FeedDetailResponse` | Top-level detail response | `FeedDetail`, `CommentList` |
| `Comment` | Single comment or reply | `ID`, `UserInfo`, `Content`, `SubComments` |
| `UserProfileResponse` | User profile result | `UserBasicInfo`, `UserInteractions`, `Feeds []Feed` |

**Data model hierarchy — structs and nesting:**

```mermaid
graph TD
    subgraph "Feed Retrieval Path"
        ["FeedResponse"] --> ["FeedData"]
        ["FeedData"] --> ["Feed"]
        ["Feed"] --> ["NoteCard"]
        ["NoteCard"] --> ["User"]
        ["NoteCard"] --> ["InteractInfo"]
        ["NoteCard"] --> ["Cover"]
        ["NoteCard"] --> ["Video (optional)"]
    end

    subgraph "Detail & Comment Path"
        ["FeedDetailResponse"] --> ["FeedDetail"]
        ["FeedDetailResponse"] --> ["CommentList"]
        ["CommentList"] --> ["Comment"]
        ["Comment"] --> ["SubComments []Comment"]
    end
```

Sources: [xiaohongshu/types.go:1-171]()

## Common Implementation Patterns

All actions in `xiaohongshu/` use two primary techniques to extract data from or interact with the platform.

### `window.__INITIAL_STATE__` Extraction

Read-oriented actions (`FeedDetailAction`, `UserProfileAction`, `FeedsListAction`) navigate to a page and then call `page.MustEval()` to read `window.__INITIAL_STATE__`, which Xiaohongshu pre-populates with structured JSON for the current page. The extracted JSON string is then unmarshalled into the typed structs defined in `xiaohongshu/types.go`.

```mermaid
sequenceDiagram
    participant SVC as "XiaohongshuService"
    participant ACT as "*Action (xiaohongshu/)"
    participant PAGE as "rod.Page"
    participant XHS as "xiaohongshu.com"

    SVC->>ACT: "NewXxxAction(page)"
    ACT->>PAGE: "page.MustNavigate(url)"
    PAGE->>XHS: "HTTP request"
    XHS-->>PAGE: "HTML with window.__INITIAL_STATE__"
    ACT->>PAGE: "page.MustEval(JSON.stringify(__INITIAL_STATE__))"
    PAGE-->>ACT: "JSON string"
    ACT->>ACT: "json.Unmarshal() into typed struct"
    ACT-->>SVC: "typed response"
```

Sources: [xiaohongshu/feed_detail.go:79-117](), [xiaohongshu/user_profile.go:29-42]()

### DOM Interaction and Automation

Write-oriented actions (`PublishAction`, `CommentFeedAction`) navigate to the appropriate page and use `rod.Page` element selectors to click buttons and fill form fields. These use CSS selectors targeting Xiaohongshu's frontend components and call methods like `Click()`, `Input()`, and `WaitDOMStable()`.

The `commentLoader` in `feed_detail.go` implements an advanced DOM automation pattern for "infinite scroll" data extraction:
- **Stagnation Detection**: Monitors if the comment count stops increasing after scrolls [xiaohongshu/feed_detail.go:245-260]().
- **Human-like Delay**: Uses `sleepRandom` with configurable ranges (e.g., `humanDelayRange`) to avoid bot detection [xiaohongshu/feed_detail.go:38-45]().
- **Interactive Loading**: Programmatically clicks "Show More" buttons using `clickShowMoreButtonsSmart` [xiaohongshu/feed_detail.go:224-243]().

Sources: [xiaohongshu/publish.go:71-95](), [xiaohongshu/comment_feed.go:24-80](), [xiaohongshu/feed_detail.go:152-191]()

## Platform Integration Architecture

The platform operations integrate with Xiaohongshu through multiple URL endpoints, each serving different functional purposes. The operations maintain security through `xsec_token` parameters and source identifiers.

### URL Construction and Security

| Operation | URL Pattern | Security Parameters | Data Source |
|-----------|-------------|-------------------|-------------|
| Feed Detail | `xiaohongshu.com/explore/{id}` | `xsec_token`, `xsec_source=pc_feed` | `noteDetailMap` |
| User Profile | `xiaohongshu.com/user/profile/{id}` | `xsec_token`, `xsec_source=pc_note` | `userPageData` |
| Content Publishing | `creator.xiaohongshu.com/publish/...` | Session cookies | Form submission |
| Feed Listing | `xiaohongshu.com` | Session cookies | `feeds._value` |

The security model relies on:
- **xsec_token**: Per-request security tokens extracted from previous responses (e.g., from `list_feeds` or `search_feeds`).
- **Session Cookies**: Persistent authentication maintained across browser sessions, loaded from `cookies.json`.

Sources: [xiaohongshu/publish.go:34-36](), [xiaohongshu/feed_detail.go:81-83](), [xiaohongshu/comment_feed.go:28-29](), [docs/API.md:318-321]()

---

