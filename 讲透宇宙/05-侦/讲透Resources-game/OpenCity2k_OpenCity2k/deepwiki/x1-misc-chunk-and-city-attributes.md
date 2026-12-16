<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCity2k/OpenCity2k · extra page MISC Chunk and City Attributes · fetched 2026-11-16 -->

# MISC Chunk and City Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sc2_parse.py](sc2_parse.py)
- [sc2_serialize.py](sc2_serialize.py)

</details>



The MISC chunk is a critical 4800-byte block contained within the IFF structure of a SimCity 2000 save file (`.sc2` or `.scn`). It acts as the central repository for global simulation states, city attributes, game settings, historical graph data, neighboring city trade links, building category counts, the municipal budget, and enacted ordinances. 

This section details the layout of the 4800-byte MISC offset table, graph interleaving techniques, neighbor state representations, budget parsing, and ordinance tracking as implemented in the OpenCity2k core engine.

Sources: `sc2_serialize.py:51-167` [sc2_serialize.py:51-167](), `sc2_parse.py:33-70` [sc2_parse.py:33-70]()

---

## 4800-Byte MISC Offset Table Layout

The MISC chunk is serialized and deserialized as a fixed-size byte array of exactly 4800 bytes (`0x12C0` bytes, though serialization populates up to offset `0x1050` with extra padding up to 4800 bytes). The layout is organized into specific fixed-width integer fields, sub-tables, and variable-length blocks.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["City Attributes"]
        B["Graph Histories"]
        C["Tile & Building Counts"]
        D["Neighbour Connections"]
        E["Budget & Ordinances"]
    end
    subgraph "Code Entity Space"
        F["City.city_attributes"]
        G["interleave_data"]
        H["City.building_count"]
        I["serialize_misc"]
        J["City.budget & Ordinances"]
    end
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
*Diagram 1: Mapping high-level city metadata concepts to OpenCity2k code entities.*
Sources: `sc2_serialize.py:60-167` [sc2_serialize.py:60-167](), `sc2_serialize.py:171-188` [sc2_serialize.py:171-188]()

The major offset ranges within the 4800-byte structure include:

| Offset Range | Attribute Group | Key Fields / Handlers |
| :--- | :--- | :--- |
| `0x0000` - `0x0078` | Core Game State & Demographics | `FirstEntry`, `GameMode`, `Compass`, `baseYear`, `simCycle`, `TotalFunds`, `TotalBonds`, `GameLevel`, `CityStatus`, `CityValue`, `LandValue`, `CrimeCount`, `TrafficCount`, `Pollution`, `CityFame`, `Advertising`, `Garbage`, `WorkerPercent`, `WorkerHealth`, `WorkerEducate`, `NationalPop`, `NationalValue`, `NationalTax`, `NationalTrend`, `heat`, `wind`, `humid`, `weatherTrend`, `NewDisaster`, `oldResPop`, `Rewards` [sc2_serialize.py:60-77]() |
| `0x007c` - `0x016c` | Population Graphs | Multi-series demographic history, processed via `interleave_data` [sc2_serialize.py:77-92]() |
| `0x016c` - `0x01f0` | Industry Graphs | Industrial ratios, tax rates, and demand history [sc2_serialize.py:93-94]() |
| `0x01f0` - `0x05f0` | Tile / Building Counts | Category counters mapped to `City.building_count` [sc2_serialize.py:94-94](), [sc2_serialize.py:185-188]() |
| `0x05f0` - `0x0610` | Zone Population Arrays | `ZonePop|0` through `ZonePop|7` [sc2_serialize.py:95-102]() |
| `0x0610` - `0x06d8` | Municipal Bonds | Active bond tracking and financial instruments [sc2_serialize.py:103-103]() |
| `0x06d8` - `0x0718` | Neighbour Information | Trade connections and regional neighbor states stored in `City.neighbor_info` [sc2_serialize.py:104-104]() |
| `0x0718` - `0x0738` | Economic Valves | `Valve?|0` through `Valve?|7` (global development valves) [sc2_serialize.py:105-112]() |
| `0x0738` - `0x077c` | Inventions & Tech Tree | `gas_power`, `nuclear_power`, `solar_power`, `wind_power`, `microwave_power`, `fusion_power`, `airport`, `highways`, `buses`, `subways`, `water_treatment`, `desalinisation`, `plymouth`, `forest`, `darco`, `launch`, `highway_2` [sc2_serialize.py:113-129]() |
| `0x077c` - `0x0e3c` | Budget Structure | Municipal income, expenses, and funding allocations managed via `City.budget` [sc2_serialize.py:130-130]() |
| `0x0e3c` - `0x0e50` | Simulator Settings | `YearEnd`, `GlobalSeaLevel`, `terCoast`, `terRiver`, `Military` [sc2_serialize.py:131-135]() |
| `0x0e50` - `0x0fa0` | Newspapers & Reports | `Paper List` and `News List` structs [sc2_serialize.py:136-137]() |
| `0x0fa0` - `0x0fa4` | Ordinances | Enacted city policies and by-laws [sc2_serialize.py:138-138]() |
| `0x0fec` - `0x1004` | Game Settings | `GameSpeed`, `AutoBudget`, `AutoGo`, `UserSoundOn`, `UserMusicOn`, `NoDisasters` [sc2_serialize.py:142-147]() |
| `0x1004` - `0x1050` | Extended UI & Disasters | `PaperDeliver`, `Zoom`, `CityCentX`, `CityCentY`, `CurrentDisaster`, `GoDisaster`, `Extra` [sc2_serialize.py:148-167]() |

Sources: `sc2_serialize.py:60-167` [sc2_serialize.py:60-167]()

---

## Graph Interleaving Mechanism

Historical graph data (such as population trends, health, education, and industrial ratios) is not stored as contiguous blocks per series. Instead, SimCity 2000 interleaves data points across multiple time slices. 

During serialization and parsing, helper methods such as `interleave_data` reassemble these multi-series time arrays from the raw byte stream found at offset `0x007c` (Population Graphs) and `0x016c` (Industry Graphs).

```mermaid
graph TD
    subgraph "Serialization Pipeline"
        A["City Object"] --> B["serialize_misc"]
        B --> C["Population Graphs Dict"]
        B --> D["Industry Graphs Dict"]
        C --> E["interleave_data"]
        D --> E
        E --> F["4800-Byte MISC Buffer"]
    end
```
*Diagram 2: Data flow during MISC chunk graph serialization.*
Sources: `sc2_serialize.py:51-58` [sc2_serialize.py:51-58](), `sc2_serialize.py:177-184` [sc2_serialize.py:177-184]()

The `City` class maps graph series definitions directly to memory slices:
* **Population Graphs**: Includes `population_percent`, `health_le`, and `education_eq` [sc2_parse.py:24-24]().
* **Industry Graphs**: Includes `industrial_ratios`, `industrial_tax_rate`, and `industrial_demand` [sc2_parse.py:25-25]().

Sources: `sc2_parse.py:21-25` [sc2_parse.py:21-25](), `sc2_serialize.py:177-184` [sc2_serialize.py:184-184]()

---

## Neighbours, Budget, and Ordinances

### Neighbour Info
Stored around offset `0x06d8`, the neighbor information block dictates the state of regional connections (roads, rails, power, and population exchange with adjacent cities). OpenCity2k captures these structures in `City.neighbor_info` for regional simulation tracking [sc2_parse.py:49-49](), [sc2_serialize.py:104-104]().

### Budget Parsing
The budget block spans from offset `0x077c` to `0x0e3c` [sc2_serialize.py:130-130](). It tracks funding levels for police, fire, transportation, and public services, alongside tax revenues and bond obligations. The `City` class exposes this through the `City.budget` attribute object [sc2_parse.py:48-48](). Special handling in `serialize_misc` ensures proper byte alignment and structural serialization for financial balance sheets.

### Ordinances
Located at offset `0x0fa0`, the ordinances field represents active city policies (e.g., legalizing gambling, promoting transit, energy conservation) as bit-packed flags [sc2_serialize.py:138-138](). These flags are parsed and saved as part of the specialized attribute pass in `serialize_misc`.

Sources: `sc2_parse.py:47-50` [sc2_parse.py:47-50](), `sc2_serialize.py:104-138` [sc2_serialize.py:104-138]()

---

