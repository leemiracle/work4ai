<!-- source: DeepWiki mcp.deepwiki.com · repo LaihoE/demoparser · page 4 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/js/README.md](documentation/js/README.md)
- [documentation/python/README.md](documentation/python/README.md)
- [src/python/demoparser2.pyi](src/python/demoparser2.pyi)
- [src/python/tests/mypy-stubtest-allowlist.txt](src/python/tests/mypy-stubtest-allowlist.txt)
- [src/python/tests/signature_tests.py](src/python/tests/signature_tests.py)

</details>



This document provides comprehensive API reference documentation for all language bindings of demoparser2. It covers the complete public API surface including method signatures, parameters, return types, and usage patterns for both Python and JavaScript/Node.js bindings.

For architectural information about how these APIs are implemented, see [Architecture](#2). For language-specific binding implementation details, see [Language Bindings](#3).

## API Structure Overview

The demoparser2 API follows a query-based paradigm where users specify exactly what data they want to extract from CS2 demo files. The API is designed around selective data parsing rather than full demo streaming.

```mermaid
graph TB
    subgraph "Python API"
        DemoParser["DemoParser"]
        WantedPropState["WantedPropState"]
        
        DemoParser --> parse_header["parse_header()"]
        DemoParser --> parse_ticks["parse_ticks()"]
        DemoParser --> parse_event["parse_event()"]
        DemoParser --> parse_events["parse_events()"]
        DemoParser --> parse_grenades["parse_grenades()"]
        DemoParser --> parse_player_info["parse_player_info()"]
        DemoParser --> parse_voice["parse_voice()"]
        DemoParser --> parse_skins["parse_skins()"]
        DemoParser --> parse_item_drops["parse_item_drops()"]
        DemoParser --> list_game_events["list_game_events()"]
        DemoParser --> list_updated_fields["list_updated_fields()"]
        
        parse_ticks -.-> WantedPropState
    end
    
    subgraph "JavaScript API"
        parseHeader["parseHeader()"]
        parseTicks["parseTicks()"]
        parseEvent["parseEvent()"]
        parseEvents["parseEvents()"]
        parseGrenades["parseGrenades()"]
        parsePlayerInfo["parsePlayerInfo()"]
        listGameEvents["listGameEvents()"]
        parseChatMessages["parseChatMessages()"]
    end
    
    subgraph "Return Types"
        DataFrame["pandas.DataFrame"]
        Dict["Dict[str, str]"]
        List["List[str]"]
        JSON["JSON Objects"]
        Bytes["Dict[str, bytes]"]
    end
    
    parse_header --> Dict
    parse_ticks --> DataFrame
    parse_event --> DataFrame
    parse_events --> List
    parse_grenades --> DataFrame
    parse_player_info --> DataFrame
    parse_voice --> Bytes
    list_game_events --> List
    
    parseHeader --> JSON
    parseTicks --> JSON
    parseEvent --> JSON
    parseEvents --> JSON
    parseGrenades --> JSON
    parsePlayerInfo --> JSON
    
    style DemoParser fill:#e3f2fd
    style WantedPropState fill:#f3e5f5
```

Sources: [src/python/demoparser2.pyi:19-73](), [documentation/python/README.md:1-138](), [documentation/js/README.md:1-229]()

## Python API Reference

The Python API is exposed through the `DemoParser` class and `WantedPropState` helper class. All parsing methods return pandas DataFrames or Python native types.

### Core Classes

#### DemoParser Class

```python
class DemoParser:
    def __init__(self, path: str) -> None
```

**Parameters:**
- `path`: File path to the CS2 demo file (.dem)

**Usage:**
```python
from demoparser2 import DemoParser
parser = DemoParser("path/to/demo.dem")
```

Sources: [src/python/demoparser2.pyi:24-25]()

#### WantedPropState Class

```python
class WantedPropState:
    def __init__(self, prop: str, state: Union[bool, str, int, float]) -> None
```

Used for filtering entities based on property states in `parse_ticks()`.

**Parameters:**
- `prop`: Property name to filter on
- `state`: Required state value for the property

Sources: [src/python/demoparser2.pyi:19-21]()

### Parsing Methods

#### parse_header()

```python
def parse_header(self) -> Dict[str, str]
```

Extracts demo file metadata without parsing game data.

**Returns:** Dictionary with header fields including `map_name`, `server_name`, `demo_version_name`, etc.

**Example:**
```python
header = parser.parse_header()
print(header["map_name"])  # "de_dust2"
```

Sources: [src/python/demoparser2.pyi:26](), [documentation/python/README.md:106-114]()

#### parse_ticks()

```python
def parse_ticks(
    self,
    wanted_props: Sequence[str],
    *,
    players: Optional[Sequence[int]] = None,
    ticks: Optional[Sequence[int]] = None,
    prop_states: Optional[Sequence[WantedPropStateProtocol | WantedPropState]] = None,
) -> pd.DataFrame
```

Extracts specified properties for players at specified ticks.

**Parameters:**
- `wanted_props`: List of property names to extract (e.g., `["X", "Y", "health"]`)
- `players`: Steam IDs of players to include (default: all players)
- `ticks`: Specific ticks to parse (default: all ticks)  
- `prop_states`: Filters for entity states using `WantedPropState` objects

**Returns:** DataFrame with columns for each wanted property plus `tick`, `steamid`, `name`

**Example:**
```python
df = parser.parse_ticks(["X", "Y", "health"], ticks=[1000, 2000])
alive_players = parser.parse_ticks(
    ["X", "Y"], 
    prop_states=[WantedPropState("is_alive", True)]
)
```

Sources: [src/python/demoparser2.pyi:50-71](), [documentation/python/README.md:74-94]()

#### parse_event()

```python
def parse_event(
    self,
    event_name: str,
    *,
    player: Optional[Sequence[str]] = None,
    other: Optional[Sequence[str]] = None,
) -> pd.DataFrame
```

Extracts events of a specific type with optional enrichment from player/game state.

**Parameters:**
- `event_name`: Name of game event (e.g., `"player_death"`, `"bomb_planted"`)
- `player`: Additional player properties to include (prefixed with player role)
- `other`: Game state properties to include

**Returns:** DataFrame with event data and any requested additional columns

**Example:**
```python
deaths = parser.parse_event("player_death", player=["X", "Y"], other=["total_rounds_played"])
# Columns: attacker_X, attacker_Y, victim_X, victim_Y, total_rounds_played, ...
```

Sources: [src/python/demoparser2.pyi:35-41](), [documentation/python/README.md:40-62]()

#### parse_events()

```python
def parse_events(
    self,
    event_name: Sequence[str],
    *,
    player: Optional[Sequence[str]] = None,
    other: Optional[Sequence[str]] = None,
) -> List[Tuple[str, pd.DataFrame]]
```

Extracts multiple event types in a single call.

**Parameters:** Same as `parse_event()` but `event_name` is a sequence

**Returns:** List of tuples containing event name and corresponding DataFrame

**Example:**
```python
events = parser.parse_events(["player_death", "weapon_fire"])
for event_name, df in events:
    print(f"{event_name}: {len(df)} events")
```

Sources: [src/python/demoparser2.pyi:42-48](), [documentation/python/README.md:65-70]()

### Specialized Parsing Methods

#### parse_grenades()

```python
def parse_grenades(
    self, 
    *, 
    extra: Optional[Sequence[str]] = None, 
    grenades: bool = True
) -> pd.DataFrame
```

Extracts grenade trajectory and explosion data.

**Parameters:**
- `extra`: Additional properties to include
- `grenades`: Whether to include grenade entities

**Returns:** DataFrame with columns `X`, `Y`, `Z`, `tick`, `thrower_steamid`, `grenade_type`, `entity_id`

Sources: [src/python/demoparser2.pyi:29-31](), [documentation/python/README.md:127-138]()

#### parse_player_info()

```python
def parse_player_info(self) -> pd.DataFrame
```

Extracts player metadata including names and team assignments.

**Returns:** DataFrame with columns `steamid`, `name`, `team_number`

Sources: [src/python/demoparser2.pyi:32](), [documentation/python/README.md:115-125]()

#### parse_voice()

```python
def parse_voice(self) -> Dict[str, bytes]
```

Extracts voice chat audio data.

**Returns:** Dictionary mapping player identifiers to raw audio bytes

Sources: [src/python/demoparser2.pyi:49]()

#### parse_skins() and parse_item_drops()

```python
def parse_skins(self) -> pd.DataFrame
def parse_item_drops(self) -> pd.DataFrame
```

Extract weapon skin and item drop information respectively.

Sources: [src/python/demoparser2.pyi:33-34]()

### Utility Methods

#### list_game_events()

```python
def list_game_events(self) -> List[str]
```

Lists all available game event types in the demo.

**Returns:** List of event names that can be used with `parse_event()`

Sources: [src/python/demoparser2.pyi:28](), [documentation/python/README.md:96-102]()

#### list_updated_fields()

```python  
def list_updated_fields(self) -> list[str]
```

Lists all entity properties that change during the demo.

**Returns:** List of property names that can be used with `parse_ticks()`

Sources: [src/python/demoparser2.pyi:27]()

## JavaScript/Node.js API Reference

The JavaScript API provides similar functionality but uses a functional interface where each function takes the demo file path as the first parameter.

### API Method Mapping

```mermaid
graph LR
    subgraph "JavaScript Functions"
        parseHeader["parseHeader(path)"]
        parseTicks["parseTicks(path, props, ticks?)"]
        parseEvent["parseEvent(path, event, player?, other?)"]
        parseEvents["parseEvents(path, events, player?, other?)"]
        parseGrenades["parseGrenades(path)"]
        parsePlayerInfo["parsePlayerInfo(path)"]
        listGameEvents["listGameEvents(path)"]
        parseChatMessages["parseChatMessages(path)"]
    end
    
    subgraph "Python Methods"
        py_parse_header["DemoParser.parse_header()"]
        py_parse_ticks["DemoParser.parse_ticks()"]
        py_parse_event["DemoParser.parse_event()"]
        py_parse_events["DemoParser.parse_events()"]
        py_parse_grenades["DemoParser.parse_grenades()"]
        py_parse_player_info["DemoParser.parse_player_info()"]
        py_list_game_events["DemoParser.list_game_events()"]
    end
    
    parseHeader -.-> py_parse_header
    parseTicks -.-> py_parse_ticks
    parseEvent -.-> py_parse_event
    parseEvents -.-> py_parse_events
    parseGrenades -.-> py_parse_grenades
    parsePlayerInfo -.-> py_parse_player_info
    listGameEvents -.-> py_list_game_events
    
    style parseHeader fill:#fff3e0
    style py_parse_header fill:#e3f2fd
```

Sources: [documentation/js/README.md:1-12]()

### Core Functions

#### parseHeader()

```typescript
function parseHeader(path: string): any
```

**Parameters:**
- `path`: File path to demo file

**Returns:** Object with header metadata

**Example:**
```javascript
const header = parseHeader("demo.dem");
console.log(header.map_name); // "de_dust2"
```

Sources: [documentation/js/README.md:6](), [documentation/js/README.md:166-186]()

#### parseTicks()

```typescript
function parseTicks(
    path: string, 
    wantedProps: Array<string>, 
    wantedTicks?: Array<number> | undefined | null
): any
```

**Parameters:**
- `path`: Demo file path
- `wantedProps`: Array of property names to extract
- `wantedTicks`: Optional array of specific ticks to parse

**Returns:** Array of objects with player data for each tick, or struct-of-arrays format

**Example:**
```javascript
const data = parseTicks("demo.dem", ["X", "Y"], [1000, 1001]);
// Returns: [{ name: "player1", steamid: "123", tick: 1000, X: 100.5, Y: 200.3 }, ...]
```

Sources: [documentation/js/README.md:11](), [documentation/js/README.md:54-152]()

#### parseEvent()

```typescript
function parseEvent(
    path: string, 
    eventName: string, 
    extraPlayer?: Array<string> | undefined | null, 
    extraOther?: Array<string> | undefined | null
): any
```

**Parameters:**
- `path`: Demo file path
- `eventName`: Name of game event to extract
- `extraPlayer`: Additional player properties to include
- `extraOther`: Additional game state properties to include

**Returns:** Array of event objects

**Example:**
```javascript
const deaths = parseEvent("demo.dem", "player_death", ["X", "Y"], ["total_rounds_played"]);
```

Sources: [documentation/js/README.md:9](), [documentation/js/README.md:17-39]()

#### parseEvents()

```typescript
function parseEvents(
    path: string, 
    eventNames?: Array<string> | undefined | null, 
    extraPlayer?: Array<string> | undefined | null, 
    extraOther?: Array<string> | undefined | null
): any
```

Batch version of `parseEvent()` for multiple event types.

Sources: [documentation/js/README.md:10](), [documentation/js/README.md:44-49]()

### Specialized Functions

#### parseGrenades()

```typescript
function parseGrenades(path: string): any
```

**Returns:** Array of grenade trajectory objects with `x`, `y`, `z`, `tick`, `steamid`, `grenade_type`, `entity_id`

Sources: [documentation/js/README.md:5](), [documentation/js/README.md:209-229]()

#### parsePlayerInfo()

```typescript
function parsePlayerInfo(path: string): any
```

**Returns:** Array of player objects with `name`, `steamid`, `team_number`

Sources: [documentation/js/README.md:7](), [documentation/js/README.md:188-207]()

#### listGameEvents()

```typescript
function listGameEvents(path: string): any
```

**Returns:** Array of available event names

Sources: [documentation/js/README.md:4](), [documentation/js/README.md:157-163]()

#### parseChatMessages()

```typescript
function parseChatMessages(path: string): any
```

**Returns:** Array of chat message objects

Sources: [documentation/js/README.md:3]()

## Parameter Reference

### Common Property Names

The following properties are commonly used with `parse_ticks()` and as `player`/`other` parameters:

**Player Properties:**
- `X`, `Y`, `Z` - Player coordinates
- `health`, `armor` - Player status
- `is_alive`, `is_bot` - Boolean states
- `weapon_name`, `ammo` - Equipment data
- `velocity_X`, `velocity_Y` - Movement vectors

**Game State Properties:**
- `total_rounds_played` - Round counter
- `is_bomb_planted`, `is_bomb_defused` - Bomb status
- `game_time` - Current game timer

**Event Names:**
- `player_death`, `player_hurt` - Player events
- `weapon_fire`, `weapon_reload` - Weapon events  
- `bomb_planted`, `bomb_defused` - Objective events
- `round_start`, `round_end` - Round events

Sources: [documentation/python/README.md:40-94](), [documentation/js/README.md:17-152]()

## Error Handling

Both APIs validate input parameters and raise appropriate errors:

**Python API:**
- `TypeError` for incorrect parameter types
- `AttributeError` for missing required attributes
- Runtime errors for invalid demo files or corrupted data

**JavaScript API:**
- Type validation at runtime
- Exceptions for file access or parsing errors

Sources: [src/python/tests/signature_tests.py:39-178]()

---

