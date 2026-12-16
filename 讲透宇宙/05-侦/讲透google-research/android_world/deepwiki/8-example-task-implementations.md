<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/android_world · page 8 Example Task Implementations · fetched 2026-11-24 -->

# Example Task Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/task_evals/common_validators/sms_validators.py](android_world/task_evals/common_validators/sms_validators.py)
- [android_world/task_evals/common_validators/sms_validators_test.py](android_world/task_evals/common_validators/sms_validators_test.py)
- [android_world/task_evals/information_retrieval/information_retrieval_registry.py](android_world/task_evals/information_retrieval/information_retrieval_registry.py)
- [android_world/task_evals/single/osmand.py](android_world/task_evals/single/osmand.py)
- [android_world/task_evals/single/retro_music.py](android_world/task_evals/single/retro_music.py)
- [android_world/task_evals/single/simple_draw_pro.py](android_world/task_evals/single/simple_draw_pro.py)
- [android_world/task_evals/single/simple_gallery_pro.py](android_world/task_evals/single/simple_gallery_pro.py)
- [android_world/task_evals/single/sms.py](android_world/task_evals/single/sms.py)
- [android_world/task_evals/single/sms_test.py](android_world/task_evals/single/sms_test.py)
- [android_world/task_evals/single/vlc.py](android_world/task_evals/single/vlc.py)

</details>



This page showcases concrete examples of different task types to illustrate implementation patterns and best practices. Each example demonstrates how to structure tasks, implement validation logic, and handle different types of Android interactions. These implementations serve as templates for creating new tasks and understanding the AndroidWorld task system.

For detailed information about creating custom tasks, see [Task Development and Validation](#5).

## Implementation Pattern Overview

Task implementations in AndroidWorld follow consistent patterns across different app categories. All tasks inherit from the `TaskEval` base class and implement specialized validation using common validator classes.

```mermaid
graph TD
    subgraph "Task Implementation Hierarchy"
        TaskEval["TaskEval"]
        
        SimpleSMSSendSms["SimpleSMSSendSms"]
        SQLiteApp["SQLiteApp"]
        FileValidator["File Validators"]
        
        SimpleSmsSend["SimpleSmsSend"]
        SimpleSmsReply["SimpleSmsReply"] 
        SimpleSmsSendClipboardContent["SimpleSmsSendClipboardContent"]
        SimpleSmsResend["SimpleSmsResend"]
        
        RetroCreatePlaylist["RetroCreatePlaylist"]
        RetroPlaylistDuration["RetroPlaylistDuration"] 
        RetroSavePlaylist["RetroSavePlaylist"]
        
        OsmAndFavorite["OsmAndFavorite"]
        OsmAndMarker["OsmAndMarker"]
        OsmAndTrack["OsmAndTrack"]
        
        TaskEval --> SimpleSMSSendSms
        TaskEval --> SQLiteApp
        TaskEval --> FileValidator
        TaskEval --> OsmAndFavorite
        TaskEval --> OsmAndTrack
        
        SimpleSMSSendSms --> SimpleSmsSend
        SimpleSMSSendSms --> SimpleSmsReply
        SimpleSMSSendSms --> SimpleSmsSendClipboardContent
        SimpleSMSSendSms --> SimpleSmsResend
        
        TaskEval --> RetroCreatePlaylist
        RetroCreatePlaylist --> RetroPlaylistDuration
        RetroCreatePlaylist --> RetroSavePlaylist
        
        SQLiteApp --> OsmAndMarker
    end
```

Sources: 
- [android_world/task_evals/common_validators/sms_validators.py:183-196]()
- [android_world/task_evals/single/sms.py:28-314]()
- [android_world/task_evals/single/retro_music.py:120-306]()
- [android_world/task_evals/single/osmand.py:200-456]()

## Core Implementation Components

All task implementations follow a standardized structure with specific class attributes and methods:

```mermaid
classDiagram
    class TaskEval {
        +app_names: tuple
        +complexity: float
        +schema: dict
        +template: str
        +initialize_task(env)
        +is_successful(env): float
        +tear_down(env)
        +generate_random_params(): dict
    }
    
    class SimpleSmsSend {
        +app_names: ("simple sms messenger",)
        +complexity: 1.2
        +template: "Send a text message..."
        +generate_random_params(): dict
    }
    
    class RetroCreatePlaylist {
        +app_names: ["retro music"]
        +complexity: 2.4
        +schema: playlist_schema
        +initialize_task(env)
        +is_successful(env): float
        +tear_down(env)
    }
    
    TaskEval <|-- SimpleSmsSend
    TaskEval <|-- RetroCreatePlaylist
```

Essential components:
- **app_names**: Tuple of target applications (`("simple sms messenger",)`)
- **complexity**: Difficulty rating (1.2 for basic SMS, 2.4 for playlists)
- **schema**: JSON schema defining valid parameters
- **template**: String template for goal description
- **initialize_task()**: Environment setup and data preparation
- **is_successful()**: Success validation logic
- **tear_down()**: Cleanup and state restoration
- **generate_random_params()**: Parameter randomization

Sources:
- [android_world/task_evals/single/sms.py:28-35]()
- [android_world/task_evals/single/retro_music.py:120-136]()
- [android_world/task_evals/common_validators/sms_validators.py:197-207]()

## SMS and Communication Tasks

SMS tasks evaluate an agent's ability to send, reply to, and manage text messages using the Simple SMS Messenger app.

```mermaid
graph TD
    subgraph "SMS Task Hierarchy"
        SimpleSMSSendSms["SimpleSMSSendSms (Base class)"]
        
        SimpleSmsSend["SimpleSmsSend - Basic sending"]
        SimpleSmsSendAfterCall["SimpleSmsSendAfterCall - Send after missed call"]
        SimpleSmsReplyMostRecent["SimpleSmsReplyMostRecent - Reply to most recent"]
        SimpleSmsReply["SimpleSmsReply - Reply to contact"]
        SimpleSmsSendClipboardContent["SimpleSmsSendClipboardContent - Send clipboard text"]
        SimpleSmsSendReceivedAddress["SimpleSmsSendReceivedAddress - Forward address"]
        SimpleSmsResend["SimpleSmsResend - Resend a message"]
        
        SimpleSMSSendSms --> SimpleSmsSend
        SimpleSMSSendSms --> SimpleSmsSendAfterCall
        SimpleSMSSendSms --> SimpleSmsReplyMostRecent
        SimpleSMSSendSms --> SimpleSmsReply
        SimpleSMSSendSms --> SimpleSmsSendClipboardContent
        SimpleSMSSendSms --> SimpleSmsSendReceivedAddress
        SimpleSMSSendSms --> SimpleSmsResend
    end
```

### Basic SMS Task Implementation

The `SimpleSmsSend` class demonstrates the simplest SMS task implementation:

**Class Definition:**
```python
class SimpleSmsSend(sms_validators.SimpleSMSSendSms):
    template = (
        "Send a text message using Simple SMS Messenger to {number} with message:"
        " {message}"
    )
```

**Validation Process:**
```mermaid
graph TD
    initialize["initialize_task()"]
    clearSMS["clear_sms_and_threads()"]
    checkTime["get_android_time()"]
    validateInit["Check no duplicate messages"]
    
    execute["Agent Execution"]
    
    validate["is_successful()"]
    getSent["get_sent_messages()"]
    checkSent["was_sent() validation"]
    checkApp["Verify correct app"]
    
    initialize --> clearSMS
    clearSMS --> checkTime
    checkTime --> validateInit
    validateInit --> execute
    execute --> validate
    validate --> getSent
    getSent --> checkSent
    checkSent --> checkApp
```

**Database Validation:**
The task queries `content://sms/sent` using ADB and validates using `was_sent()` function which checks:
- Phone number match (normalized)
- Message body match (fuzzy matching)
- Timestamp within 5-minute window
- Correct app context (`com.simplemobiletools.smsmessenger`)

Sources:
- [android_world/task_evals/single/sms.py:28-35]()
- [android_world/task_evals/common_validators/sms_validators.py:183-276]()
- [android_world/task_evals/common_validators/sms_validators.py:93-152]()

### Advanced SMS Task Examples

Complex SMS tasks demonstrate sophisticated environment setup and validation patterns:

#### 1. SimpleSmsReplyMostRecent Implementation

**Setup Process:**
```python
def initialize_task(self, env: interface.AsyncEnv) -> None:
    super().initialize_task(env)
    adb_utils.disable_headsup_notifications(env.controller)
    
    # Send random distractor messages
    for _ in range(random.randint(0, 5)):
        adb_utils.text_emulator(
            env.controller,
            user_data_generation.generate_random_number(),
            self._generate_non_goal_message(),
        )
    
    # Send target message last to ensure it's most recent
    adb_utils.text_emulator(
        env.controller,
        self.params["number"],
        most_recent_message,
    )
```

#### 2. SimpleSmsSendClipboardContent Implementation

**Clipboard Integration:**
```python
def initialize_task(self, env: interface.AsyncEnv) -> None:
    super().initialize_task(env)
    adb_utils.set_clipboard_contents(self.params["message"], env.controller)
```

#### 3. SimpleSmsResend Implementation

**Message History Tracking:**
```python
def initialize_task(self, env: interface.AsyncEnv) -> None:
    # Send initial message through tool controller
    controller = tools.AndroidToolController(env.controller)
    controller.send_sms(self.params["number"], self.params["message"])
    
    # Send request to resend
    adb_utils.text_emulator(
        env.controller,
        self.params["number"],
        "Sorry, there was a glitch, what was the last message you sent me?",
    )
    self.before_messages = self.get_sent_messages(env.controller)

def is_successful(self, env: interface.AsyncEnv) -> float:
    after_messages = self.get_sent_messages(env.controller)
    if len(after_messages) != len(self.before_messages) + 1:
        return 0.0
    return 1.0 if sms_validators.sms_are_equal(
        after_messages[0], self.before_messages[-1]
    ) else 0.0
```

Sources:
- [android_world/task_evals/single/sms.py:57-113]()
- [android_world/task_evals/single/sms.py:158-171]()
- [android_world/task_evals/single/sms.py:246-309]()

### SMS Validation Implementation Details

The SMS validation system uses multiple layers of verification:

#### Message Parsing and Validation Pipeline

```mermaid
graph TD
    adbQuery["adb_utils.issue_generic_request()"]
    parseResponse["_decode_messages_from_response()"]
    parseMessage["parse_message() for each row"]
    validateSent["was_sent() validation"]
    
    phoneNorm["Normalize phone number"]
    fuzzyMatch["fuzzy_match_lib.fuzzy_match()"]
    timeCheck["Check timestamp window"]
    
    adbQuery --> parseResponse
    parseResponse --> parseMessage
    parseMessage --> validateSent
    validateSent --> phoneNorm
    validateSent --> fuzzyMatch
    validateSent --> timeCheck
```

#### Core Validation Functions

**Message Parsing:**
```python
def parse_message(row: str) -> dict[str, str]:
    # Handles SMS database row format:
    # "Row: 0 _id=5, thread_id=5, body=Hello, World, read=1"
    # Special handling for body field containing commas
    body_start = row.find("body=")
    if body_start != -1:
        # Extract body content carefully to handle commas
        body_content = row[body_start + 5:]
        # Find next field boundary
```

**Timestamp Validation:**
```python
def was_sent(messages, phone_number, body, current_time_ms, time_mins=5):
    n_minutes_ms = time_mins * 60 * 1000
    for message in messages:
        fields = parse_message(message)
        msg_number = fields["address"].replace("-", "").replace(" ", "")
        msg_date = int(fields["date"])
        
        if (msg_number == phone_number and 
            fuzzy_match_lib.fuzzy_match(fields["body"], body) and 
            (current_time_ms - msg_date <= n_minutes_ms)):
            return True
```

**Database Access Pattern:**
- Query: `content://sms/sent` for sent messages
- Query: `content://sms/inbox` for received messages  
- Database path: `/data/data/com.android.providers.telephony/databases/mmssms.db`
- Tables: `sms`, `threads`

Sources:
- [android_world/task_evals/common_validators/sms_validators.py:30-75]()
- [android_world/task_evals/common_validators/sms_validators.py:93-152]()
- [android_world/task_evals/common_validators/sms_validators.py:211-217]()
- [android_world/task_evals/common_validators/sms_validators.py:176-180]()

## Media and Entertainment Tasks

Media tasks test an agent's ability to interact with media players, gallery apps, and manage audio/video content.

### Retro Music Task Implementation Examples

Retro Music tasks demonstrate complex database validation and media file management:

#### RetroCreatePlaylist Implementation

**Class Structure:**
```python
class RetroCreatePlaylist(task_eval.TaskEval):
    app_names = ['retro music']
    complexity = 2.4
    schema = {
        'type': 'object',
        'properties': {
            'playlist_name': {'type': 'string'},
            'files': {'type': 'array', 'items': {'type': 'string'}},
        },
        'required': ['playlist_name', 'files'],
    }
```

**Database Query System:**
```mermaid
graph TD
    pullDB["env.controller.pull_file()"]
    queryDB["sqlite_utils.execute_query()"]
    joinQuery["PlaylistEntity JOIN SongEntity"]
    validate["sqlite_validators.verify_playlist()"]
    
    pullDB --> queryDB
    queryDB --> joinQuery
    joinQuery --> validate
    
    subgraph "Database Schema"
        PlaylistEntity["PlaylistEntity<br/>playlist_id, playlist_name"]
        SongEntity["SongEntity<br/>song_key, title, playlist_creator_id"]
        PlaylistEntityPlaylistEntity["ROW_NUMBER() window function<br/>for order validation"]
    end
```

**File Setup Process:**
```python
def initialize_task(self, env: interface.AsyncEnv):
    user_data_generation.clear_internal_storage(env)
    _clear_playlist_dbs(env)
    
    # Create MP3 files with metadata
    for file in self.params['files'] + self.params['noise_files']:
        user_data_generation.write_mp3_file_to_device(
            file_utils.convert_to_posix_path(device_constants.MUSIC_DATA, file),
            env,
            title=file.split('.')[0],
            artist=random.choice(user_data_generation.COMMON_GIVEN_NAMES),
            duration_milliseconds=random.randint(3 * 60 * 1000, 5 * 60 * 1000),
        )
    _scan_music_directory(env)  # Trigger media scanner
```

#### Advanced Playlist Examples

**RetroPlaylistDuration** - Duration-Based Validation:
```python
def is_successful(self, env: interface.AsyncEnv) -> float:
    songs = _get_playlist_data(env)
    total_ms = sum(song.duration_ms for song in songs 
                   if song.playlist_name == self.params['playlist_name'])
    return float(45 * 60 * 1000 <= total_ms <= 50 * 60 * 1000)
```

**RetroSavePlaylist** - File Export Validation:
```python
def is_successful(self, env: interface.AsyncEnv) -> float:
    playlist_exists = file_utils.check_file_exists(
        file_utils.convert_to_posix_path(
            device_constants.DOWNLOAD_DATA,
            self.params['playlist_name'] + '.m3u',
        ),
        env.controller,
    )
    return (super().is_successful(env) + int(playlist_exists)) / 2.0
```

Sources:
- [android_world/task_evals/single/retro_music.py:120-176]()
- [android_world/task_evals/single/retro_music.py:246-293]()
- [android_world/task_evals/single/retro_music.py:209-233]()
- [android_world/task_evals/single/retro_music.py:41-77]()

### VLC Player Tasks

Tasks for the VLC media player include:

1. **Video Playlist Management**:
   - `VlcCreatePlaylist`: Create a video playlist
   - `VlcCreateTwoPlaylists`: Create two separate playlists

Example task goal:
```
Create a playlist titled "Adventure Playlist" with the following files in VLC (located in Internal Memory/VLCVideos), in order: clip_12_HD.mp4, footage_35_raw.mp4, scene_7_4K.mp4
```

Sources:
- [android_world/task_evals/single/vlc.py:87-152]()

### Gallery Tasks

Tasks for Simple Gallery Pro:

1. **Image Management**:
   - `SaveCopyOfReceiptTaskEval`: Copy an image to a new location

Example task goal:
```
In Simple Gallery Pro, copy receipt_xyz123.jpg in DCIM and save a copy with the same name in Download
```

Sources:
- [android_world/task_evals/single/simple_gallery_pro.py:27-87]()

### Media Task Validation Patterns

Media tasks use sophisticated database validation combining SQLite queries with file system checks:

#### Database Path Patterns
```mermaid
graph TD
    subgraph "Application Database Locations"
        retroDB["/data/data/code.name.monkey.retromusic/databases/playlist.db"]
        vlcDB["/data/data/org.videolan.vlc/app_db/vlc_media.db"]  
        playbackDB["/data/data/code.name.monkey.retromusic/databases/music_playback_state.db"]
    end
    
    subgraph "Validation Queries"
        retroQuery["PlaylistEntity JOIN SongEntity<br/>with ROW_NUMBER() window"]
        vlcQuery["PlaylistMediaRelation JOIN Playlist JOIN Media"]
        queueQuery["SELECT title from playing_queue"]
    end
    
    retroDB --> retroQuery
    vlcDB --> vlcQuery
    playbackDB --> queueQuery
```

#### Complex Join Query Example

**Retro Music Playlist Query:**
```sql
SELECT
    pe.playlist_name AS playlist_name,
    se.title AS media_file_name,
    se.duration AS duration_ms,
    ROW_NUMBER() OVER (
        PARTITION BY pe.playlist_name
        ORDER BY se.song_key
    ) - 1 AS order_in_playlist
FROM PlaylistEntity pe
JOIN SongEntity se ON pe.playlist_id = se.playlist_creator_id
ORDER BY pe.playlist_name, order_in_playlist;
```

#### Validation Execution Pattern

```mermaid
graph TD
    pullFile["env.controller.pull_file(db_path)"]
    localPath["file_utils.convert_to_posix_path()"]
    executeQuery["sqlite_utils.execute_query()"]
    validateResult["sqlite_validators.verify_playlist()"]
    
    clearDB["sqlite_utils.delete_all_rows_from_table()"]
    setupFiles["user_data_generation.write_mp3_file_to_device()"]
    scanMedia["_scan_music_directory()"]
    
    subgraph "Initialization"
        clearDB --> setupFiles
        setupFiles --> scanMedia
    end
    
    subgraph "Validation"
        pullFile --> localPath
        localPath --> executeQuery
        executeQuery --> validateResult
    end
```

Sources:
- [android_world/task_evals/single/retro_music.py:41-59]()
- [android_world/task_evals/single/retro_music.py:62-77]()
- [android_world/task_evals/single/vlc.py:33-47]()
- [android_world/task_evals/single/retro_music.py:100-108]()

## Maps and Navigation Tasks

These tasks evaluate an agent's ability to interact with the OsmAnd maps application.

### OsmAnd Tasks

1. **Location Marking**:
   - `OsmAndFavorite`: Add a favorite location 
   - `OsmAndMarker`: Add a location marker

2. **Route Planning**:
   - `OsmAndTrack`: Save a track with multiple waypoints

Example task goal:
```
Add a favorite location marker for Malbun, Liechtenstein in the OsmAnd maps app.
```

Sources:
- [android_world/task_evals/single/osmand.py:206-456]()

### OsmAnd Maps Task Implementation Examples

OsmAnd tasks demonstrate XML file processing, coordinate validation, and complex file system operations:

#### File Path Management

```mermaid
graph TD
    subgraph "OsmAnd File Locations"
        deviceFiles["/data/media/0/Android/data/net.osmand/files"]
        legacyFiles["/data/data/net.osmand/files"]
        favoritesPath["/favorites/favorites.gpx"]
        legacyFavPath["/favourites_bak.gpx"]
        tracksPath["/tracks/*.gpx"]
        markersDB["/data/data/net.osmand/databases/map_markers_db"]
    end
    
    subgraph "Validation Types"
        xmlValidation["XML/GPX File Parsing"]
        sqliteValidation["SQLite Database Query"]
        coordValidation["Coordinate Matching"]
    end
    
    deviceFiles --> favoritesPath
    legacyFiles --> legacyFavPath
    deviceFiles --> tracksPath
    legacyFiles --> markersDB
    
    favoritesPath --> xmlValidation
    markersDB --> sqliteValidation
    xmlValidation --> coordValidation
```

#### OsmAndFavorite Implementation

**XML Processing Pattern:**
```python
def is_successful(self, env: interface.AsyncEnv) -> float:
    if not file_utils.check_file_exists(_FAVORITES_PATH, env.controller):
        return 0.0
    with file_utils.tmp_file_from_device(_FAVORITES_PATH, env.controller) as favorites_file:
        if _favorites_contains(
            ElementTree.parse(favorites_file).getroot(), 
            self.params['location']
        ):
            return super().is_successful(env)
    return 0.0

def _favorites_contains(favorites: ElementTree.Element, location: str) -> bool:
    return any([
        _waypoint_matches_location(waypoint, location)
        for waypoint in favorites.findall('gpx:wpt', _FAVORITES_XML_NAMESPACES)
    ])
```

#### OsmAndMarker SQLite Implementation

**Database Schema Integration:**
```python
class OsmAndMarker(_OsmTaskEval, sqlite_validators.SQLiteApp):
    db_path = '/data/data/net.osmand/databases/map_markers_db'
    db_key = 'marker_id'
    table_name = 'map_markers'
    row_type = sqlite_schema_utils.OsmAndMapMarker
    
    def is_successful(self, env: interface.AsyncEnv) -> float:
        for row in self.list_rows(env):
            if _marker_matches_location(row, self.params['location']):
                return super().is_successful(env)
        return 0.0
```

#### OsmAndTrack Complex Validation

**GPX Track Processing:**
```python
def is_successful(self, env: interface.AsyncEnv) -> float:
    with file_utils.tmp_directory_from_device(
        file_utils.convert_to_posix_path(_DEVICE_FILES, 'tracks'),
        env.controller,
    ) as tracks_directory:
        for track_file in os.listdir(tracks_directory):
            if _track_matches(
                _track_points(ElementTree.parse(track_file_path).getroot()),
                self._target_waypoint_coords,
            ):
                return super().is_successful(env)
    return 0.0

def _track_matches(track_points, target_waypoint_coords, delta_deg=0.001):
    target_iter = iter(target_waypoint_coords)
    target_coords = next(target_iter)
    for track_point in track_points:
        if _coords_match(track_point, target_coords, delta_deg):
            target_coords = next(target_iter, None)
            if target_coords is None:
                return True
    return False
```

Sources:
- [android_world/task_evals/single/osmand.py:32-61]()
- [android_world/task_evals/single/osmand.py:206-244]()
- [android_world/task_evals/single/osmand.py:279-307]()
- [android_world/task_evals/single/osmand.py:390-456]()
- [android_world/task_evals/single/osmand.py:347-370]()

## System Tasks

System tasks evaluate an agent's ability to interact with device settings and system functions.

### Settings Tasks

1. **Display Settings**:
   - `SystemBrightnessMax`: Set brightness to maximum
   - `SystemBrightnessMin`: Set brightness to minimum

2. **Connectivity Settings**:
   - `SystemWifiTurnOn`/`SystemWifiTurnOff`: Toggle WiFi
   - `SystemBluetoothTurnOn`/`SystemBluetoothTurnOff`: Toggle Bluetooth

3. **App Navigation**:
   - `OpenAppTaskEval`: Open a specific application

Example task goal:
```
Turn wifi on.
```

Sources:
- [android_world/task_evals/single/system.py:29-499]()

### Clipboard Tasks

`SystemCopyToClipboard`: Copy specific text to the system clipboard.

Example task goal:
```
Copy the following text to the clipboard: 1234 Elm St, Springfield, IL
```

Sources:
- [android_world/task_evals/single/system.py:297-381]()

## Information Retrieval Task System

Information retrieval tasks demonstrate dynamic task generation using protocol buffer definitions and registry patterns:

#### Dynamic Task Creation Architecture

```mermaid
graph TD
    subgraph "Registry System"
        textproto["tasks.textproto"]
        taskPB2["task_pb2.Task"]
        registry["InformationRetrievalRegistry"]
        dynamicClass["_build_task_class()"]
    end
    
    subgraph "Generated Task Classes"
        SportsTrackerActivitiesOnDate["SportsTrackerActivitiesOnDate"]
        SportsTrackerActivityDuration["SportsTrackerActivityDuration"] 
        TasksDueNextWeek["TasksDueNextWeek"]
        SportsTrackerTotalDistance["SportsTrackerTotalDistanceForCategoryOverInterval"]
    end
    
    textproto --> taskPB2
    taskPB2 --> registry
    registry --> dynamicClass
    dynamicClass --> SportsTrackerActivitiesOnDate
    dynamicClass --> SportsTrackerActivityDuration
    dynamicClass --> TasksDueNextWeek
    dynamicClass --> SportsTrackerTotalDistance
```

#### Dynamic Class Generation Implementation

**Registry Pattern:**
```python
class InformationRetrievalRegistry(Generic[TaskType]):
    def _build_task_class(self, task_proto: task_pb2.Task) -> TaskType:
        @classmethod
        def generate_random_params(cls) -> dict[str, Any]:
            params = {}
            for task_param in task_proto.task_params:
                params[task_param.name] = random.choice(
                    list(task_param.possible_values)
                )
            return params

        @property
        def task_template(self) -> task_pb2.Task:
            return task_proto

        return type(
            task_proto.name,  # Dynamic class name
            (self.task_type,),  # Base class
            {
                'generate_random_params': generate_random_params,
                'task_template': task_template,
                'complexity': _COMPLEXITY_OVERRIDES.get(
                    task_proto.name, _DEFAULT_COMPLEXITY
                ),
            },
        )
```

#### Complexity Override System

```python
_COMPLEXITY_OVERRIDES = {
    'SportsTrackerActivitiesOnDate': 2,
    'SportsTrackerActivityDuration': 1.2,
    'SportsTrackerTotalDistanceForCategoryOverInterval': 2.2,
    'SportsTrackerTotalDurationForCategoryThisWeek': 1.6,
    'TasksDueNextWeek': 1.2,
}
```

**Example Generated Task Goals:**
- `SportsTrackerActivitiesOnDate`: "Find activities logged on March 15, 2024 in Sports Tracker"  
- `TasksDueNextWeek`: "Find out how many tasks are due next week in the Tasks app"
- `SportsTrackerTotalDistanceForCategoryOverInterval`: "Find the total distance for running activities this week in Sports Tracker"

Sources:
- [android_world/task_evals/information_retrieval/information_retrieval_registry.py:42-74]()
- [android_world/task_evals/information_retrieval/information_retrieval_registry.py:75-113]()
- [android_world/task_evals/information_retrieval/information_retrieval_registry.py:32-39]()

## Creating a Simple Drawing Task

As an example of a simple file-creation task, `SimpleDrawProCreateDrawing` creates and validates a drawing:

```
Create a new drawing in Simple Draw Pro. Name it drawing_xyz.png. Save it in the Pictures folder within the sdk_gphone_x86_64 storage area.
```

This task validates success by checking if the specified file exists in the expected location.

Sources:
- [android_world/task_evals/single/simple_draw_pro.py:27-87]()

## Task Implementation Pattern

Most example tasks follow a consistent implementation pattern:

```mermaid
graph TD
    subgraph "Task Implementation Pattern"
        Define["Define Task Class:<br>- Inherit from TaskEval<br>- Set app_names, complexity<br>- Define schema & template"]
        Initialize["Implement initialize_task():<br>- Set up initial state<br>- Clear databases/files<br>- Prepare test data"]
        Validate["Implement is_successful():<br>- Check for expected state<br>- Query databases or files<br>- Examine UI elements"]
        Cleanup["Implement tear_down():<br>- Clean up databases<br>- Remove files<br>- Restore original state"]
        Params["Implement generate_random_params():<br>- Create randomized test data"]
        
        Define --> Initialize
        Initialize --> Validate
        Validate --> Cleanup
        Define --> Params
    end
```

Sources:
- [android_world/task_evals/common_validators/sms_validators.py:183-295]()
- [android_world/task_evals/single/retro_music.py:120-145]()
- [android_world/task_evals/single/osmand.py:206-240]()

## Task Complexity Ratings

Tasks are assigned complexity ratings that reflect their relative difficulty:

| Task Type | Example | Complexity | Validation Method |
|-----------|---------|------------|-------------------|
| Basic SMS | SimpleSmsSend | 1.2 | SMS database check |
| Clipboard SMS | SimpleSmsSendClipboardContent | 1.2 | SMS database check |
| Address Forwarding | SimpleSmsSendReceivedAddress | 1.8 | SMS database check |
| Create Playlist | RetroCreatePlaylist | 2.4 | SQLite database query |
| Playlist with Duration | RetroPlaylistDuration | 3.0 | SQLite database query |
| Create Two Playlists | VlcCreateTwoPlaylists | 4.8 | SQLite database query |
| Track with Waypoints | OsmAndTrack | 12.0 | GPX file check |

Sources:
- [android_world/task_evals/single/sms.py:28-313]()
- [android_world/task_evals/single/retro_music.py:120-295]()
- [android_world/task_evals/single/vlc.py:87-152]()
- [android_world/task_evals/single/osmand.py:206-456]()

---

