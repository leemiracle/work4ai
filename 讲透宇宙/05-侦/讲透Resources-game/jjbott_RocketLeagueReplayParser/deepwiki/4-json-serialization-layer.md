<!-- source: DeepWiki mcp.deepwiki.com · repo jjbott/RocketLeagueReplayParser · page 4 JSON Serialization Layer · fetched 2026-11-16 -->

# JSON Serialization Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/Serializers/JsonSerializer.cs](RocketLeagueReplayParser/Serializers/JsonSerializer.cs)
- [RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs](RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs)

</details>



The JSON Serialization Layer is responsible for transforming fully parsed and decoded `Replay` object graphs into structured JSON output. Located within the `RocketLeagueReplayParser.Serializers` namespace, this subsystem provides mechanisms for both human-readable "pretty" serialization—which post-processes data to remove redundancy and convert frame indices to absolute times—and "raw" serialization that preserves the exact internal structures of the parsed replay file [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:12-78]().

```mermaid
graph TD
    ReplayObject["Replay"] -->|"Passes instance to"| JsonSerializer["JsonSerializer"]
    JsonSerializer -->|"Executes"| PrettyPath["Serialize"]
    JsonSerializer -->|"Executes"| RawPath["SerializeRaw"]
    PrettyPath -->|"Applies filters & transforms"| CleanJson["Pretty JSON Output"]
    RawPath -->|"Preserves raw data structures"| RawJson["Raw JSON Output"]
```
Sources: `RocketLeagueReplayParser/Serializers/JsonSerializer.cs:12-78`

---

## 4.1 JsonSerializer Pipeline

The `JsonSerializer` class acts as the primary entry point for turning a `Replay` into a JSON string [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:12-77](). It exposes two main methods: `Serialize` and `SerializeRaw` [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:35,60](). 

The `Serialize` method provides a cleaned-up, post-processed representation where duplicate data is pruned, keyframes are filtered, and frame numbers are translated into relative timestamps using callback functions [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:28-51](). Conversely, `SerializeRaw` bypasses these cleanup steps, outputting an exhaustive representation of every recorded element without joining new and updated state transitions [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:53-76](). Both methods accept `minimal` and `indent` configuration flags to toggle compact ID-based lookups and pretty-printing formatting via `Newtonsoft.Json` [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:35-76]().

For details on configuration flags, converter registration order, and frame-to-time callback implementations, see [JsonSerializer Pipeline](#4.1).

Sources: `RocketLeagueReplayParser/Serializers/JsonSerializer.cs:12-78`

---

## 4.2 Custom JsonConverters

To handle complex domain objects that `Newtonsoft.Json` cannot serialize natively, the serialization pipeline registers an array of custom `JsonConverter` implementations [RocketLeagueReplayParser/Serializers/JsonSerializer.cs:39-50,64-75](). 

These converters map specialized types—such as `Replay`, `Frame`, `Property`, `PropertyDictionary`, `ActorState`, and `ClassIndex`—into custom JSON schemas. For instance, `MetadataPropertyConverter` dynamically swaps raw frame counter integers for floating-point timestamps depending on whether raw mode is active [RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs:12-49](), while `MetadataPropertyDictionaryConverter` strips out empty properties and handles nested structures [RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs:51-90]().

```mermaid
graph TD
    Serializer["Newtonsoft.Json.JsonSerializer"] -->|"Dispatches types to"| MetadataConv["MetadataPropertyConverter"]
    Serializer -->|"Dispatches types to"| DictConv["MetadataPropertyDictionaryConverter"]
    Serializer -->|"Dispatches types to"| ActorConv["ActorStateJsonConverter"]
    Serializer -->|"Dispatches types to"| ClassConv["ClassIndexJsonConverter"]
    MetadataConv -->|"Formats Property"| JsonStream["JSON Output Stream"]
    DictConv -->|"Formats PropertyDictionary"| JsonStream
    ActorConv -->|"Formats ActorState"| JsonStream
    ClassConv -->|"Formats ClassIndex"| JsonStream
```
Sources: `RocketLeagueReplayParser/Serializers/JsonSerializer.cs:39-50`, `RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs:12-90`

For details on individual converter implementations, serialization logic for actor states, class net caches, and float handling, see [Custom JsonConverters](#4.2).

Sources: `RocketLeagueReplayParser/Serializers/JsonSerializer.cs:39-75`, `RocketLeagueReplayParser/Serializers/MetadataPropertyConverter.cs:12-90`

---

