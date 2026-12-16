<!-- source: DeepWiki mcp.deepwiki.com · repo davidteather/TikTok-Api · page 3 API Endpoints · fetched 2026-11-17 -->

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [TikTokApi/api/hashtag.py](TikTokApi/api/hashtag.py)
- [TikTokApi/api/sound.py](TikTokApi/api/sound.py)
- [TikTokApi/api/trending.py](TikTokApi/api/trending.py)
- [TikTokApi/api/user.py](TikTokApi/api/user.py)
- [TikTokApi/api/video.py](TikTokApi/api/video.py)
- [TikTokApi/exceptions.py](TikTokApi/exceptions.py)
- [TikTokApi/helpers.py](TikTokApi/helpers.py)
- [examples/user_example.py](examples/user_example.py)
- [examples/video_example.py](examples/video_example.py)
- [imgs/tikhub.png](imgs/tikhub.png)
- [tests/test_video.py](tests/test_video.py)

</details>



This page provides an overview of the API entity classes in TikTokApi. These classes provide high-level interfaces for interacting with different TikTok data types such as users, videos, hashtags, sounds, and more. Each entity class follows common design patterns and delegates HTTP requests to the parent `TikTokApi` instance.

For details on specific entity classes, see the individual pages: [User API](#3.1), [Video API](#3.2), [Hashtag API](#3.3), [Sound API](#3.4), [Trending API](#3.5), [Search API](#3.6), [Comment API](#3.7), and [Playlist API](#3.8). For information about the core `TikTokApi` class that manages these entities, see [TikTokApi Main Class](#2.1).

---

## Entity Class Architecture

All API entity classes follow a consistent architectural pattern centered around the parent reference and factory method design.

### Parent Reference Pattern

Every entity class maintains a `parent: ClassVar[TikTokApi]` class variable that references the parent `TikTokApi` instance. This reference is critical because:

- **All HTTP requests are delegated** to `parent.make_request()` rather than being executed directly
- **Session management is centralized** through the parent's session pool
- **Entity creation uses factory methods** on the parent to maintain the reference chain
- **Authentication and headers** are managed by the parent

Example from [TikTokApi/api/user.py:21]():
```python
parent: ClassVar[TikTokApi]
```

Example from [TikTokApi/api/video.py:29]():
```python
parent: ClassVar[TikTokApi]
```

### Factory Method Pattern

Entity objects are created using factory methods on the `TikTokApi` class. These methods ensure the parent reference is properly established. Factory methods accept either initialization parameters (like `username`, `id`, `url`) or raw data dictionaries from API responses.

**Factory Method Pattern Diagram**

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant API as "TikTokApi Instance"
    participant Entity as "Entity Object<br/>(User/Video/etc)"
    
    App->>API: "api.user(username='therock')"
    API->>Entity: "Create User instance"
    API->>Entity: "Set parent = self"
    API-->>App: "Return User object"
    
    App->>Entity: "async for video in user.videos()"
    Entity->>API: "parent.make_request(url, params)"
    API-->>Entity: "Response data"
    
    loop "For each item in response"
        Entity->>API: "parent.video(data=item)"
        API->>Entity: "Create Video instance"
        API-->>Entity: "Video object with parent set"
    end
    
    Entity-->>App: "yield Video objects"
```

Sources: [TikTokApi/api/user.py:141-192](), [TikTokApi/api/video.py:48-76]()

### Request Delegation

Entity classes never make HTTP requests directly. All requests flow through `parent.make_request()`, which handles:

- Session selection from the pool
- X-Bogus signature generation
- msToken parameter injection
- Header merging
- Error handling and retry logic
- Session recovery on failure

Example from [TikTokApi/api/user.py:77-82]():
```python
resp = await self.parent.make_request(
    url="https://www.tiktok.com/api/user/detail/",
    params=url_params,
    headers=kwargs.get("headers"),
    session_index=kwargs.get("session_index"),
)
```

Sources: [TikTokApi/api/user.py:77-82](), [TikTokApi/api/hashtag.py:71-76](), [TikTokApi/api/video.py:283-288]()

---

## Common Method Patterns

API entity classes implement two primary data retrieval patterns: `info()` methods for single entity metadata and async generator methods for paginated collections.

### info() Method Pattern

The `info()` method returns a single dictionary containing all metadata for an entity. This method:

- Makes an HTTP request to fetch entity details
- Updates the entity's internal state (`as_dict`, extracted fields)
- Returns the raw response dictionary
- Raises `InvalidResponseException` if TikTok returns an invalid response

**Common info() Method Signature**:
```python
async def info(self, **kwargs) -> dict:
    """Returns a dictionary of all data associated with this entity."""
```

Implementations:
- [TikTokApi/api/user.py:48-89]() - User profile data
- [TikTokApi/api/video.py:78-178]() - Video metadata (HTML parsing required)
- [TikTokApi/api/hashtag.py:51-83]() - Hashtag/challenge details
- [TikTokApi/api/sound.py:46-85]() - Sound/music metadata

Sources: [TikTokApi/api/user.py:48-89](), [TikTokApi/api/video.py:78-178](), [TikTokApi/api/hashtag.py:51-83](), [TikTokApi/api/sound.py:46-85]()

### Async Generator Pattern

Async generator methods yield collections of related entities using pagination. These methods:

- Accept `count` (number of items to retrieve) and `cursor` (pagination offset) parameters
- Yield entity objects (not raw dictionaries)
- Handle pagination automatically using `hasMore` flags and cursor values
- Use the factory pattern to create yielded entities

**Common Async Generator Signature**:
```python
async def videos(self, count=30, cursor=0, **kwargs) -> AsyncIterator[Video]:
    """Returns videos associated with this entity."""
```

Implementations:
- [TikTokApi/api/user.py:141-192]() - `User.videos()`
- [TikTokApi/api/user.py:194-247]() - `User.liked()`
- [TikTokApi/api/user.py:91-139]() - `User.playlists()`
- [TikTokApi/api/hashtag.py:85-137]() - `Hashtag.videos()`
- [TikTokApi/api/sound.py:87-140]() - `Sound.videos()`
- [TikTokApi/api/video.py:257-302]() - `Video.comments()`
- [TikTokApi/api/video.py:304-345]() - `Video.related_videos()`

Sources: [TikTokApi/api/user.py:141-192](), [TikTokApi/api/hashtag.py:85-137](), [TikTokApi/api/sound.py:87-140](), [TikTokApi/api/video.py:257-302]()

### Pagination Loop Pattern

All async generators follow a consistent pagination pattern:

```python
found = 0
while found < count:
    params = {
        # Entity-specific parameters
        "count": 35,
        "cursor": cursor,
    }
    
    resp = await self.parent.make_request(url=api_url, params=params, ...)
    
    if resp is None:
        raise InvalidResponseException(resp, "TikTok returned an invalid response.")
    
    for item in resp.get("itemList", []):  # or "playList", "comments"
        yield self.parent.video(data=item)  # Factory method creates entity
        found += 1
    
    if not resp.get("hasMore", False):
        return
    
    cursor = resp.get("cursor")
```

Sources: [TikTokApi/api/user.py:166-192](), [TikTokApi/api/hashtag.py:111-137]()

---

## Entity Class Relationships

Entity classes have compositional relationships where one entity type can contain references to others.

**Entity Compositional Relationships**

```mermaid
graph TB
    Video["Video"]
    User["User"]
    Sound["Sound"]
    Hashtag["Hashtag"]
    Playlist["Playlist"]
    Comment["Comment"]
    
    Video -->|"author: User"| User
    Video -->|"sound: Sound"| Sound
    Video -->|"hashtags: List[Hashtag]"| Hashtag
    
    Sound -->|"author: User"| User
    Playlist -->|"creator: User"| User
    
    User -.->|"videos() yields"| Video
    User -.->|"liked() yields"| Video
    User -.->|"playlists() yields"| Playlist
    
    Hashtag -.->|"videos() yields"| Video
    Sound -.->|"videos() yields"| Video
    Playlist -.->|"videos() yields"| Video
    
    Video -.->|"comments() yields"| Comment
    Video -.->|"related_videos() yields"| Video
```

Sources: [TikTokApi/api/video.py:227-250](), [TikTokApi/api/sound.py:142-173]()

### Video Composition

When a `Video` object is created from API data, it automatically creates related entity objects:

From [TikTokApi/api/video.py:227-250]():
- **author**: Created using `self.parent.user(data=author)` or `self.parent.user(username=author)`
- **sound**: Created using `self.parent.sound(data=data)`
- **hashtags**: List created using `[self.parent.hashtag(data=hashtag) for hashtag in data.get("challenges", [])]`

### Sound and Playlist Composition

From [TikTokApi/api/sound.py:146-151]():
- **Sound.author**: Created using `self.parent.user(data=author)` or `self.parent.user(username=author)`

Playlists similarly have a creator field that references a User object.

Sources: [TikTokApi/api/video.py:227-250](), [TikTokApi/api/sound.py:146-151]()

---

## Entity Initialization Patterns

Each entity class supports multiple initialization patterns to accommodate different use cases.

### Initialization Parameters by Entity Type

| Entity Class | Primary Parameters | Data Parameter | Notes |
|--------------|-------------------|----------------|-------|
| **User** | `username`, `user_id`, `sec_uid` | `data: dict` | Must provide `username` OR (`user_id` AND `sec_uid`) |
| **Video** | `id`, `url` | `data: dict` | Must provide `id` OR `url`; URL extraction uses `extract_video_id_from_url()` |
| **Hashtag** | `name`, `id` | `data: dict` | Must provide `name` OR `id` |
| **Sound** | `id` | `data: dict` | Must provide `id` |
| **Playlist** | `id` | `data: dict` | Must provide `id` |
| **Comment** | `id` | `data: dict` | Must provide `id` |

Sources: [TikTokApi/api/user.py:32-46](), [TikTokApi/api/video.py:48-76](), [TikTokApi/api/hashtag.py:32-49](), [TikTokApi/api/sound.py:34-44]()

### Direct Initialization vs. Factory Methods

Entities can be created in two ways:

**1. Direct instantiation** (not recommended):
```python
# This will not have a parent reference set
video = Video(id='7041997751718137094')
```

**2. Factory method** (recommended):
```python
# Parent reference is automatically set
video = api.video(id='7041997751718137094')
```

The factory method approach is required for entity methods to function because they depend on `self.parent.make_request()`.

Sources: [examples/video_example.py:18-20](), [examples/user_example.py:18-19]()

### Data Extraction Pattern

When an entity is initialized with a `data` dictionary, it calls a private `__extract_from_data()` method to populate fields:

From [TikTokApi/api/video.py:60-62]():
```python
if data is not None:
    self.as_dict = data
    self.__extract_from_data()
```

The extraction method parses the raw API response and populates strongly-typed fields like `id`, `username`, `create_time`, etc.

Sources: [TikTokApi/api/video.py:60-62](), [TikTokApi/api/user.py:44-46](), [TikTokApi/api/hashtag.py:47-49]()

---

## Available Entity Classes

The TikTokApi library provides the following entity classes:

### Primary Content Entities

| Class | Purpose | Key Methods | Detailed Documentation |
|-------|---------|-------------|----------------------|
| **User** | Represents a TikTok user/profile | `info()`, `videos()`, `liked()`, `playlists()` | [User API](#3.1) |
| **Video** | Represents a TikTok video | `info()`, `bytes()`, `comments()`, `related_videos()` | [Video API](#3.2) |
| **Hashtag** | Represents a hashtag/challenge | `info()`, `videos()` | [Hashtag API](#3.3) |
| **Sound** | Represents a sound/music track | `info()`, `videos()` | [Sound API](#3.4) |
| **Playlist** | Represents a user playlist | `info()`, `videos()` | [Playlist API](#3.8) |

### Discovery and Interaction Entities

| Class | Purpose | Key Methods | Detailed Documentation |
|-------|---------|-------------|----------------------|
| **Trending** | Static methods for trending content | `videos()` | [Trending API](#3.5) |
| **Search** | Search functionality | `users()`, `videos()` | [Search API](#3.6) |
| **Comment** | Represents a video comment | N/A (primarily used as data container) | [Comment API](#3.7) |

Sources: [TikTokApi/api/user.py:11-19](), [TikTokApi/api/video.py:19-27](), [TikTokApi/api/hashtag.py:11-21](), [TikTokApi/api/sound.py:11-19](), [TikTokApi/api/trending.py:11-12]()

### Special Case: Trending Class

The `Trending` class is unique because it uses static methods rather than instance methods. From [TikTokApi/api/trending.py:14-17]():

```python
parent: TikTokApi

@staticmethod
async def videos(count=30, **kwargs) -> AsyncIterator[Video]:
```

The `parent` class variable is still used within the static method via `Trending.parent.make_request()`.

Sources: [TikTokApi/api/trending.py:11-61]()

---

## API Endpoint URLs

Each entity class makes requests to specific TikTok API endpoints. Understanding these URLs is important for debugging and understanding rate limits.

**API Endpoints by Entity**

| Entity | Method | Endpoint URL | Response Key |
|--------|--------|--------------|--------------|
| User | `info()` | `https://www.tiktok.com/api/user/detail/` | Root object |
| User | `videos()` | `https://www.tiktok.com/api/post/item_list/` | `itemList` |
| User | `liked()` | `https://www.tiktok.com/api/favorite/item_list` | `itemList` |
| User | `playlists()` | `https://www.tiktok.com/api/user/playlist` | `playList` |
| Hashtag | `info()` | `https://www.tiktok.com/api/challenge/detail/` | Root object |
| Hashtag | `videos()` | `https://www.tiktok.com/api/challenge/item_list/` | `itemList` |
| Sound | `info()` | `https://www.tiktok.com/api/music/detail/` | Root object |
| Sound | `videos()` | `https://www.tiktok.com/api/music/item_list/` | `itemList` |
| Video | `comments()` | `https://www.tiktok.com/api/comment/list/` | `comments` |
| Video | `related_videos()` | `https://www.tiktok.com/api/related/item_list/` | `itemList` |
| Trending | `videos()` | `https://www.tiktok.com/api/recommend/item_list/` | `itemList` |

Sources: [TikTokApi/api/user.py:78](), [TikTokApi/api/user.py:174](), [TikTokApi/api/user.py:229](), [TikTokApi/api/user.py:121](), [TikTokApi/api/hashtag.py:72](), [TikTokApi/api/hashtag.py:119](), [TikTokApi/api/sound.py:74](), [TikTokApi/api/sound.py:122](), [TikTokApi/api/video.py:284](), [TikTokApi/api/video.py:332](), [TikTokApi/api/trending.py:44]()

---

## Exception Handling

All entity methods can raise exceptions from the [TikTokApi/exceptions.py]() hierarchy. The most common exception is `InvalidResponseException`, raised when TikTok returns an unexpected or invalid response.

Example from [TikTokApi/api/user.py:84-85]():
```python
if resp is None:
    raise InvalidResponseException(resp, "TikTok returned an invalid response.")
```

For detailed information about exception handling and recovery, see [Error Handling & Recovery](#2.5).

Sources: [TikTokApi/api/user.py:84-85](), [TikTokApi/api/hashtag.py:78-79](), [TikTokApi/exceptions.py:34-36]()

---

## Usage Examples

### Creating Entity Objects

**Using factory methods** (recommended):

```python
# From examples/user_example.py
user = api.user("therock")

# From examples/video_example.py
video = api.video(url="https://www.tiktok.com/@davidteathercodes/video/7074717081563942186")

# Using ID
video = api.video(id="7041997751718137094")

# Hashtag
hashtag = api.hashtag(name="funny")

# Sound
sound = api.sound(id="7016547803243022337")
```

Sources: [examples/user_example.py:18](), [examples/video_example.py:18-19]()

### Retrieving Metadata

```python
# Get user profile information
user_data = await api.user(username='therock').info()

# Get video metadata (requires HTML request)
video_info = await api.video(url=url).info()

# Get hashtag details
hashtag_data = await api.hashtag(name='funny').info()
```

Sources: [examples/user_example.py:19](), [examples/video_example.py:26]()

### Using Async Generators

```python
# From examples/user_example.py:22-24
async for video in user.videos(count=30):
    print(video)
    print(video.as_dict)

# From examples/video_example.py:22-24
async for related_video in video.related_videos(count=10):
    print(related_video)
    print(related_video.as_dict)

# User's playlists
async for playlist in user.playlists():
    print(playlist)
```

Sources: [examples/user_example.py:22-24](), [examples/video_example.py:22-24](), [examples/user_example.py:26-27]()

### Accessing Composed Entities

```python
async for video in user.videos(count=10):
    # Access the video's author
    print(video.author.username)
    
    # Access the video's sound
    if video.sound:
        print(video.sound.title)
    
    # Access hashtags
    for hashtag in video.hashtags:
        print(hashtag.name)
```

This works because `Video.__extract_from_data()` automatically creates `User`, `Sound`, and `Hashtag` objects using factory methods.

Sources: [TikTokApi/api/video.py:227-250]()

---

## Raw Data Access

Every entity object stores the raw API response in the `as_dict` attribute. This is useful when you need fields not exposed as strongly-typed properties.

```python
video = api.video(id='7041997751718137094')
video_info = await video.info()

# Access raw data
print(video.as_dict)  # Full response dictionary
print(video.stats)    # Parsed stats field
print(video.create_time)  # Parsed as datetime object
```

The `as_dict` attribute is populated:
1. During initialization if `data` parameter is provided
2. After calling `info()` method
3. Automatically when objects are created by async generators

Sources: [TikTokApi/api/video.py:45-46](), [TikTokApi/api/user.py:29-30](), [examples/user_example.py:24]()

---

