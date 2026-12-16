<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 14 Utility Tools · fetched 2026-11-16 -->

# Utility Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GBFRDataTools/Misc/EnemyBreakPartRewardSummarizer.cs](GBFRDataTools/Misc/EnemyBreakPartRewardSummarizer.cs)
- [GBFRDataTools/Misc/GachaSummarizer.cs](GBFRDataTools/Misc/GachaSummarizer.cs)
- [GBFRDataTools/Misc/HashListFixer.cs](GBFRDataTools/Misc/HashListFixer.cs)
- [GBFRDataTools/Misc/ItemListDumper.cs](GBFRDataTools/Misc/ItemListDumper.cs)
- [GBFRDataTools/Misc/WeaponMaterialSummarizer.cs](GBFRDataTools/Misc/WeaponMaterialSummarizer.cs)
- [GBFRDataTools/unknown_hash_to_folder.txt](GBFRDataTools/unknown_hash_to_folder.txt)

</details>



This page documents miscellaneous utility tools in the `GBFRDataTools.Misc` namespace that perform specialized data analysis, summarization, and processing tasks. These tools are primarily used for generating human-readable documentation and performing one-off data transformations.

For conversion between game file formats, see [File Format Conversions](#6). For database manipulation, see [Database System](#5). For general data extraction, see [Archive System](#3).

---

## Overview

The utility tools fall into two categories:

1. **Data Summarizers** - Generate formatted markdown documentation from game database tables
2. **Analysis Tools** - Extract and transform data for documentation or hash resolution

All summarizers follow a common pattern: connect to a SQLite database (converted from `.tbl` files), query relevant tables, and output markdown-formatted summaries. Analysis tools perform one-off transformations on text files or JSON data.

```mermaid
graph TB
    subgraph "Data Summarizers"
        GS["GachaSummarizer<br/>Transmutation rates & rewards"]
        EBS["EnemyBreakPartRewardSummarizer<br/>Enemy part break rewards"]
        WMS["WeaponMaterialSummarizer<br/>Weapon upgrade materials"]
    end
    
    subgraph "Analysis Tools"
        ILD["ItemListDumper<br/>Extract items from JSON"]
        HLF["HashListFixer<br/>Transform hash list entries"]
    end
    
    subgraph "Inputs"
        DB["SQLite Database<br/>(converted .tbl files)"]
        CSV["CSV Files<br/>quest_id.csv<br/>item_id.csv"]
        JSON["JSON Files<br/>(localized text)"]
        HashList["hashlist.txt<br/>(hash → string)"]
    end
    
    subgraph "Outputs"
        MD["Markdown Documentation"]
        CSV2["CSV Output<br/>(item lists)"]
        HashList2["new_hash_list.txt<br/>(processed hashes)"]
    end
    
    GS --> DB
    EBS --> DB
    WMS --> DB
    
    GS --> CSV
    EBS --> CSV
    WMS --> CSV
    
    GS --> MD
    EBS --> MD
    WMS --> MD
    
    ILD --> JSON
    ILD --> CSV2
    
    HLF --> HashList
    HLF --> HashList2
```

**Sources:** [GBFRDataTools/Misc/GachaSummarizer.cs:1-276](), [GBFRDataTools/Misc/EnemyBreakPartRewardSummarizer.cs:1-261](), [GBFRDataTools/Misc/WeaponMaterialSummarizer.cs:1-278](), [GBFRDataTools/Misc/ItemListDumper.cs:1-83](), [GBFRDataTools/Misc/HashListFixer.cs:1-58]()

---

## Data Summarizers

Data summarizers connect to a SQLite database (created by converting `.tbl` files - see [SQLite Conversion](#5.2)), query game data tables, and generate formatted markdown output suitable for wikis or documentation.

### Common Architecture

All summarizers share the same architectural pattern:

```mermaid
graph LR
    subgraph "Initialization"
        Ctor["Constructor<br/>Opens SQLite connection<br/>Loads CSV mappings"]
    end
    
    subgraph "Data Loading"
        Load["Load()<br/>Query database tables<br/>Build in-memory structures"]
    end
    
    subgraph "Output Generation"
        Describe["Describe*()<br/>Format data as markdown<br/>Write to StreamWriter"]
    end
    
    Ctor --> Load
    Load --> Describe
    
    CSV["quest_id.csv<br/>item_id.csv"] --> Ctor
    DB["SQLite Database"] --> Load
    MD["Markdown Output"] --> Describe
```

**Sources:** [GBFRDataTools/Misc/GachaSummarizer.cs:20-50](), [GBFRDataTools/Misc/EnemyBreakPartRewardSummarizer.cs:19-36](), [GBFRDataTools/Misc/WeaponMaterialSummarizer.cs:20-50]()

#### Database Access Pattern

Each summarizer opens a `SqliteConnection` in its constructor and maintains it for the lifetime of the object:

| Class | Database Tables | Purpose |
|-------|----------------|---------|
| `GachaSummarizer` | `gacha`, `gacha_rate_group`, `gacha_lot` | Transmutation system rates and rewards |
| `EnemyBreakPartRewardSummarizer` | `enemy_parts`, `reward`, `reward_lot` | Enemy break part rewards by body part index |
| `WeaponMaterialSummarizer` | `weapon`, `item_tier_map`, `item_material_list` | Weapon uncap and awakening material requirements |

**Sources:** [GBFRDataTools/Misc/GachaSummarizer.cs:20-23](), [GBFRDataTools/Misc/EnemyBreakPartRewardSummarizer.cs:19-22](), [GBFRDataTools/Misc/WeaponMaterialSummarizer.cs:20-23]()

#### CSV Mapping Files

All summarizers load CSV files to map identifiers to human-readable names:

- **quest_id.csv** - Maps quest IDs (uint) to quest names
- **item_id.csv** - Maps item IDs (string) to item names

These CSV files are loaded using the `CsvHelper` library and stored in dictionaries for fast lookup during output generation.

**Sources:** [GBFRDataTools/Misc/GachaSummarizer.cs:25-49](), [GBFRDataTools/Misc/EnemyBreakPartRewardSummarizer.cs:24-35](), [GBFRDataTools/Misc/WeaponMaterialSummarizer.cs:25-49]()

---

### GachaSummarizer

The `GachaSummarizer` class generates documentation for the game's transmutation (gacha) system, including drop rates, item pools, and unlock requirements.

#### Data Model

```mermaid
graph TD
    GT["GachaTier"]
    RG["RateGroup"]
    R["Reward"]
    
    GT -->|"GemGroups<br/>StoneGroups"| RG
    RG -->|"Rewards<br/>(List)"| R
    
    GT -->|"Properties"| GTP["Tier: int<br/>GemChancePercent: int<br/>WrightstoneChancePercent: int<br/>GemRateGroup: string<br/>UnlockQuestID: uint"]
    
    RG -->|"Properties"| RGP["Weight: int<br/>Flag: int"]
    
    R -->|"Properties"| RP["ItemId: string<br/>QuestMin: uint<br/>QuestMax: uint<br/>Weight: int<br/>TraitLevel: int"]
```

**Sources:** [GBFRDataTools/Misc/GachaSummarizer.cs:244-274]()

#### Processing Flow

The `Load()` method builds the gacha tier structure:

1. Query the `gacha` table for all transmutation tiers
2. For each tier, extract gem and wrightstone rate groups
3. For each rate group, query `gacha_rate_group` table
4. For each rate group entry, query `gacha_lot` table for reward items
5. Build weighted probability structures with quest-based availability

**Sources:** [GBFRDataTools/Misc/GachaSummarizer.cs:54-89]()

#### Output Format

The `DescribeGachaTier()` method generates markdown in this structure:

```markdown
## Level N Transmutation (Total Weight: X)
- Gem (Sigil) Chance: **X%**
- Stone Chance: **X%**
- Unlock Requirement: **Quest Name**

### :simple-rubygems: Gem/Sigils
#### Gem Group #N (X%, weight Y)
```
  - Item Name Lvl.N (X%, weight Y) (Starting Quest) (Until Quest)
```

### :material-diamond-stone: Stones
#### Stone Group #N (X%, weight Y)
```
  - Stone Name
```
```

The weighted probabilities are calculated by dividing individual item weights by the total weight of all items in the group.

**Sources:** [GBFRDataTools/Misc/GachaSummarizer.cs:144-220]()

---

### EnemyBreakPartRewardSummarizer

The `EnemyBreakPartRewardSummarizer` class documents rewards obtained from breaking specific enemy body parts (e.g., tails, wings, horns).

#### Data Model

```mermaid
graph TD
    E["Enemy"]
    EBP["EnemyBreakParts"]
    R["Reward"]
    RL["RewardLot"]
    RI["RewardItem"]
    
    E -->|"BreakParts<br/>(List)"| EBP
    EBP -->|"RewardPerPart<br/>(List)"| R
    R -->|"Lots<br/>(List)"| RL
    RL -->|"Items<br/>(List)"| RI
    
    E -->|"Properties"| EP["Key: string"]
    EBP -->|"Properties"| EBPP["BodyPartIndices: List<int><br/>UnkFlag: int"]
    RI -->|"Properties"| RIP["ItemId: string<br/>Weight: int<br/>Count: int<br/>RewardRank: int"]
```

**Sources:** [GBFRDataTools/Misc/EnemyBreakPartRewardSummarizer.cs:225-260]()

#### Enemy Identification

The summarizer includes hardcoded mappings for enemy IDs to names and body part indices to part names:

| Enemy ID | Name | Body Parts Mapped |
|----------|------|-------------------|
| `EM0500` | Quakadile | ✗ |
| `EM1800` | Ancient Dragon | ✗ |
| `EM7500` | Angra Mainyu | ✗ |
| `EM3100` | Pyet-A | ✓ (Tail, Right Leg, Face) |

**Sources:** [GBFRDataTools/Misc/EnemyBreakPartRewardSummarizer.cs:38-62]()

#### Processing Flow

1. Query `enemy_parts` table for all enemy break part configurations
2. For each break part entry, extract up to 3 body part indices
3. For each body part, fetch the associated reward ID
4. Recursively resolve reward IDs through `reward` and `reward_lot` tables
5. Build nested structure: Enemy → BreakParts → BodyPartIndex → Rewards

**Sources:** [GBFRDataTools/Misc/EnemyBreakPartRewardSummarizer.cs:66-163]()

#### Output Format

```markdown
## Enemy Name (EMXXXX)
### Part Group #N
UnkFlag/Id: X
#### Body Part N (Part Name)
```
  - [RN] Item Name (weight)
```
```

Rewards are grouped by reward rank (`R0`, `R1`, etc.) and sorted by rank then weight.

**Sources:** [GBFRDataTools/Misc/EnemyBreakPartRewardSummarizer.cs:175-223]()

---

### WeaponMaterialSummarizer

The `WeaponMaterialSummarizer` class generates documentation for weapon upgrade material requirements, including both uncapping (level cap increases) and awakening (trait unlocks).

#### Data Model

```mermaid
graph TD
    W["Weapon"]
    TM["TierMap"]
    ML["MaterialList"]
    I["Item"]
    
    W -->|"UncapTiers"| TM
    W -->|"AwakeningTiers"| TM
    TM -->|"MaterialListPerTier<br/>[15]"| ML
    ML -->|"Items<br/>[21]"| I
    
    W -->|"Properties"| WP["Key: string"]
    ML -->|"Properties"| MLP["Cost: int"]
    I -->|"Properties"| IP["ItemId: string<br/>Count: int"]
```

**Sources:** [GBFRDataTools/Misc/WeaponMaterialSummarizer.cs:250-277]()

#### Character Identification

The summarizer maps player model IDs to character names:

```
PL0000 → Gran
PL0100 → Djeeta
PL0200 → Katalina
...
PL2300 → Tweyen
NP0300 → Rolan
```

**Sources:** [GBFRDataTools/Misc/WeaponMaterialSummarizer.cs:54-81]()

#### Processing Flow

1. Query `weapon` table for all weapon entries
2. Filter out `PL0100` (Djeeta duplicate) and `A0` suffix weapons
3. For base weapons (3-part keys), extract `UncapMaterialTierMapId`
4. For awakening variants (4-part keys), extract `AwakeMaterialTierMapId`
5. Resolve tier map IDs through `item_tier_map` table (up to 15 tiers)
6. For each tier, resolve material list ID through `item_material_list` table
7. Each material list contains up to 12 items with counts and a coin cost

**Sources:** [GBFRDataTools/Misc/WeaponMaterialSummarizer.cs:83-170]()

#### Output Format

```markdown
### Weapon Name
:material-key: Key: `PL####_WPXXXX_XX`
```
[Uncap Tiers]
- TierN (Cost: X)
xN Item Name

[Awakening Levels]
- TierN (Cost: X)
xN Item Name
```
```

Weapons are grouped by character, with each character getting a `##` heading.

**Sources:** [GBFRDataTools/Misc/WeaponMaterialSummarizer.cs:172-248]()

---

## Analysis Tools

Analysis tools perform one-off data transformations and extractions, primarily for building hash resolution databases and documentation.

### ItemListDumper

The `ItemListDumper` class is a static utility that extracts item names and IDs from localized JSON text files and outputs them as CSV with computed hash values.

#### Processing Flow

```mermaid
graph LR
    JSON["JSON Text File<br/>(localized strings)"] --> Parse["Parse with JsonDocument"]
    Parse --> Filter1["Filter 1:<br/>TXT_GEEN* entries"]
    Parse --> Filter2["Filter 2:<br/>TXT_WEP_* entries"]
    Parse --> Filter3["Filter 3:<br/>TXT_ITEM* entries"]
    
    Filter1 --> Hash1["Compute XXHash32<br/>of ID string"]
    Filter2 --> Hash2["Compute XXHash32<br/>of ID string"]
    Filter3 --> Hash3["Compute XXHash32<br/>of ID string"]
    
    Hash1 --> CSV["CSV Output:<br/>ID,Name,Hash"]
    Hash2 --> CSV
    Hash3 --> CSV
```

**Sources:** [GBFRDataTools/Misc/ItemListDumper.cs:1-83]()

#### Text Pattern Matching

The tool processes three categories of text entries:

| Pattern | Purpose | ID Transformation | Example |
|---------|---------|-------------------|---------|
| `TXT_GEEN*` (excluding `*GEEN_INFO_*`) | Gem/Sigil names | Strip `TXT_` prefix | `TXT_GEEN_001` → `GEEN_001` |
| `TXT_WEP_*` (excluding `*WEP_EXPLAIN*`) | Weapon names | Strip `TXT_`, `NAME_`, `_MAX` | `TXT_WEP_NAME_PL0000_WP0001` → `PL0000_WP0001` |
| `TXT_ITEM*` (excluding `*ITEM_INFO_*`) | Item names | Strip `TXT_` prefix | `TXT_ITEM_POTION` → `ITEM_POTION` |

**Sources:** [GBFRDataTools/Misc/ItemListDumper.cs:22-80]()

#### JSON Structure Expected

The tool expects a JSON structure like:

```json
{
  "category": [
    {
      "entry_key": {
        "id_hash_": "TXT_GEEN_001",
        "text_": "Attack Power +100"
      }
    }
  ]
}
```

It uses `JsonDocument` for parsing with trailing commas and comments allowed.

**Sources:** [GBFRDataTools/Misc/ItemListDumper.cs:14-23]()

#### Output Format

The tool writes to standard output in CSV format:

```
ID,Name,Hash
GEEN_001,Attack Power +100,A1B2C3D4
WEP_PL0000_WP0001,"Sword of Eos",E5F6A7B8
ITEM_POTION,Potion,12345678
```

Weapon names are quoted to handle multi-word names. Item names with newlines have the newlines replaced with spaces.

**Sources:** [GBFRDataTools/Misc/ItemListDumper.cs:30-80]()

---

### HashListFixer

The `HashListFixer` class is a static utility that processes `hashlist.txt` files to normalize UI property names, converting lowercase underscore-suffixed names to PascalCase.

#### Purpose

UI property definitions in the game use different naming conventions. This tool standardizes them for the ID database (see [ID Database](#4.2)). Specifically, it transforms patterns like:

```
obj_property_ → ObjProperty
button_state_ → ButtonState
```

**Sources:** [GBFRDataTools/Misc/HashListFixer.cs:13-16]()

#### Processing Flow

```mermaid
graph TD
    Input["hashlist.txt"] --> Parse["Parse lines"]
    Parse --> Check["Check each line:<br/>Ends with '_'?<br/>Starts with lowercase?"]
    
    Check -->|"No"| Keep["Keep original"]
    Check -->|"Yes"| Transform["Transform:<br/>1. Strip trailing '_'<br/>2. PascalCase first char"]
    
    Keep --> Hash1["Compute XXHash32"]
    Transform --> Hash2["Compute XXHash32<br/>of transformed"]
    
    Hash1 --> Dedup["Deduplicate by hash<br/>using TryAdd"]
    Hash2 --> Dedup
    
    Dedup --> Output["new_hash_list.txt<br/>Format: 0xHASH|source|string"]
```

**Sources:** [GBFRDataTools/Misc/HashListFixer.cs:16-47]()

#### Input Format

The input file `hashlist.txt` uses the format:

```
0xHASH|source|string
```

or

```
0xHASH|string
```

The tool parses lines by splitting on `|` and expects the first field to be an 8-character hex hash.

**Sources:** [GBFRDataTools/Misc/HashListFixer.cs:22-29]()

#### Transformation Logic

The transformation is applied if both conditions are true:
1. String ends with `_` character
2. First character is a lowercase ASCII letter

The transformation:
1. Removes trailing `_` using `TrimEnd('_')`
2. Converts first character to uppercase using a helper method

**Sources:** [GBFRDataTools/Misc/HashListFixer.cs:34-39](), [GBFRDataTools/Misc/HashListFixer.cs:49-55]()

#### Deduplication

The tool uses a `Dictionary<uint, (string, string)>` with `TryAdd()` to automatically deduplicate entries by hash value. If multiple strings hash to the same value, only the first is kept.

**Sources:** [GBFRDataTools/Misc/HashListFixer.cs:21-32]()

---

## Common Patterns and Usage

### Database Connection Pattern

All summarizers follow this pattern:

```csharp
private SqliteConnection _con;

public Summarizer(string sqliteFile)
{
    _con = new SqliteConnection($"Data Source={sqliteFile}");
    _con.Open();
    
    // Load CSV mappings...
}
```

The connection remains open for the lifetime of the object. No explicit disposal is shown in the code, relying on garbage collection.

**Sources:** [GBFRDataTools/Misc/GachaSummarizer.cs:15-23]()

### CSV Loading with CsvHelper

All summarizers use the same pattern to load CSV mapping files:

```csharp
using (var reader = new StreamReader("csv_data/quest_id.csv"))
using (var csv = new CsvReader(reader, CultureInfo.InvariantCulture))
{
    csv.Read(); // Skip header
    
    while (csv.Read())
    {
        // Parse and add to dictionary
    }
}
```

**Sources:** [GBFRDataTools/Misc/GachaSummarizer.cs:25-36]()

### Query Execution Pattern

Database queries are executed inline without parameterization:

```csharp
var com = _con.CreateCommand();
com.CommandText = $"SELECT * FROM table WHERE Key = '{keyValue}'";
var reader = com.ExecuteReader();

while (reader.Read())
{
    // Process row
    string value = (string)reader["ColumnName"];
    int intValue = (int)(long)reader["IntColumn"]; // Note: cast through long
}
```

Integer values are cast through `long` first, then to `int`, due to SQLite type handling.

**Sources:** [GBFRDataTools/Misc/GachaSummarizer.cs:56-68]()

### Markdown Generation Pattern

All summarizers write markdown using `StreamWriter`:

```csharp
public void DescribeSomething(StreamWriter sw)
{
    sw.WriteLine($"## Heading");
    sw.WriteLine($"Text with {variable}");
    sw.WriteLine();  // Blank line
    sw.WriteLine("```");
    // Code block content
    sw.WriteLine("```");
}
```

**Sources:** [GBFRDataTools/Misc/GachaSummarizer.cs:144-158]()

### Usage Example Workflow

A typical usage workflow for a summarizer:

```mermaid
graph TD
    Start["Start"] --> Convert["Convert .tbl to SQLite:<br/>GBFRDataTools -d game.db<br/>system/table/*.tbl"]
    Convert --> PrepCSV["Prepare CSV files:<br/>quest_id.csv<br/>item_id.csv"]
    PrepCSV --> Instantiate["Instantiate Summarizer:<br/>var gs = new GachaSummarizer('game.db')"]
    Instantiate --> Load["Call Load():<br/>gs.Load()"]
    Load --> Output["Generate Output:<br/>using var sw = new StreamWriter('output.md')<br/>gs.DescribeAllGachaTiers(sw)"]
    Output --> End["End:<br/>output.md contains markdown"]
```

**Sources:** [GBFRDataTools/Misc/GachaSummarizer.cs:13-142]()

---

## Tool Comparison

| Tool | Input | Output | Primary Use Case |
|------|-------|--------|------------------|
| `GachaSummarizer` | SQLite DB + CSV | Markdown | Document transmutation drop rates |
| `EnemyBreakPartRewardSummarizer` | SQLite DB + CSV | Markdown | Document enemy part break rewards |
| `WeaponMaterialSummarizer` | SQLite DB + CSV | Markdown | Document weapon upgrade costs |
| `ItemListDumper` | JSON (localized text) | CSV with hashes | Build item name → hash mappings |
| `HashListFixer` | hashlist.txt | new_hash_list.txt | Normalize UI property names |

All tools are one-off utilities meant to be invoked manually or via custom scripts, not through the main CLI.

**Sources:** [GBFRDataTools/Misc/GachaSummarizer.cs:1-276](), [GBFRDataTools/Misc/EnemyBreakPartRewardSummarizer.cs:1-261](), [GBFRDataTools/Misc/WeaponMaterialSummarizer.cs:1-278](), [GBFRDataTools/Misc/ItemListDumper.cs:1-83](), [GBFRDataTools/Misc/HashListFixer.cs:1-58]()

---

