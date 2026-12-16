<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 12 Item and Progression Systems · fetched 2026-11-16 -->

# Item and Progression Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GBFRDataTools.Database/Data/ids.txt](GBFRDataTools.Database/Data/ids.txt)
- [GBFRDataTools.Database/Headers/constant.headers](GBFRDataTools.Database/Headers/constant.headers)
- [GBFRDataTools.Database/Headers/gacha.headers](GBFRDataTools.Database/Headers/gacha.headers)
- [GBFRDataTools.Database/Headers/gacha_lot.headers](GBFRDataTools.Database/Headers/gacha_lot.headers)
- [GBFRDataTools.Database/Headers/gacha_rate_group.headers](GBFRDataTools.Database/Headers/gacha_rate_group.headers)
- [GBFRDataTools.Database/Headers/gem.headers](GBFRDataTools.Database/Headers/gem.headers)
- [GBFRDataTools.Database/Headers/gem_mix_rupi.headers](GBFRDataTools.Database/Headers/gem_mix_rupi.headers)
- [GBFRDataTools.Database/Headers/gem_mix_success.headers](GBFRDataTools.Database/Headers/gem_mix_success.headers)
- [GBFRDataTools.Database/Headers/gem_mix_ticket.headers](GBFRDataTools.Database/Headers/gem_mix_ticket.headers)
- [GBFRDataTools.Database/Headers/item.headers](GBFRDataTools.Database/Headers/item.headers)
- [GBFRDataTools.Database/Headers/item_category.headers](GBFRDataTools.Database/Headers/item_category.headers)
- [GBFRDataTools.Database/Headers/item_important.headers](GBFRDataTools.Database/Headers/item_important.headers)
- [GBFRDataTools.Database/Headers/item_junk_archive.headers](GBFRDataTools.Database/Headers/item_junk_archive.headers)
- [GBFRDataTools.Database/Headers/photo_mode.headers](GBFRDataTools.Database/Headers/photo_mode.headers)
- [GBFRDataTools.Database/Headers/photo_mode_frame.headers](GBFRDataTools.Database/Headers/photo_mode_frame.headers)
- [GBFRDataTools.Database/Headers/photo_mode_submenu.headers](GBFRDataTools.Database/Headers/photo_mode_submenu.headers)
- [GBFRDataTools.Database/Headers/weapon.headers](GBFRDataTools.Database/Headers/weapon.headers)

</details>



This page documents the game's item and progression mechanics, including the structure of items, weapons, gems (sigils), the gacha/loot system, and character progression constants. These systems define how players acquire, upgrade, and manage equipment throughout the game.

For information about quest rewards and drop tables, see [Quest System](#11.2). For character ability progression and skill trees, see [Player Action System](#11.3). For save file data related to player inventory, see [Save File System](#9).

---

## Overview

The item and progression systems in Granblue Fantasy: Relink are managed through a series of interconnected database tables (`.tbl` files) that define item properties, upgrade mechanics, and reward distributions. The core components are:

- **Items**: Consumables, materials, and collectibles with categories, rarity, and pricing
- **Weapons**: Character-specific equipment with skills, awakening levels, and uncapping mechanics
- **Gems (Sigils)**: Equipable skill modifiers with mixing/upgrading capabilities
- **Gacha**: Weighted loot table system for quest rewards and drops
- **Constants**: Global progression limits, rewards, and system parameters

Sources:
- [GBFRDataTools.Database/Headers/item.headers:1-55]()
- [GBFRDataTools.Database/Headers/weapon.headers:1-60]()
- [GBFRDataTools.Database/Headers/gem.headers:1-98]()
- [GBFRDataTools.Database/Headers/constant.headers:1-81]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Database Tables"
        ItemTable["item.tbl<br/>General Items"]
        WeaponTable["weapon.tbl<br/>Weapons"]
        GemTable["gem.tbl<br/>Gems/Sigils"]
        ItemCatTable["item_category.tbl<br/>Category Definitions"]
        GachaTable["gacha.tbl<br/>Gacha Definitions"]
        GachaLotTable["gacha_lot.tbl<br/>Loot Tables"]
        GachaRateTable["gacha_rate_group.tbl<br/>Rate Groups"]
        GemMixRupiTable["gem_mix_rupi.tbl<br/>Rupi Costs"]
        GemMixTicketTable["gem_mix_ticket.tbl<br/>Ticket Costs"]
        GemMixSuccessTable["gem_mix_success.tbl<br/>Success Rates"]
        ConstantTable["constant.tbl<br/>Global Constants"]
    end
    
    subgraph "Core Systems"
        ItemSystem["Item Management"]
        WeaponSystem["Weapon System"]
        GemSystem["Gem/Sigil System"]
        GachaSystem["Gacha/Loot System"]
        ProgressionSystem["Progression Limits"]
    end
    
    ItemTable --> ItemSystem
    ItemCatTable --> ItemSystem
    WeaponTable --> WeaponSystem
    GemTable --> GemSystem
    GemMixRupiTable --> GemSystem
    GemMixTicketTable --> GemSystem
    GemMixSuccessTable --> GemSystem
    GachaTable --> GachaSystem
    GachaLotTable --> GachaSystem
    GachaRateTable --> GachaSystem
    ConstantTable --> ProgressionSystem
    ConstantTable --> GemSystem
    
    ItemSystem --> |"materials for"| WeaponSystem
    ItemSystem --> |"materials for"| GemSystem
    WeaponSystem --> |"drops from"| GachaSystem
    GemSystem --> |"drops from"| GachaSystem
```

Sources:
- [GBFRDataTools.Database/Headers/item.headers:1-55]()
- [GBFRDataTools.Database/Headers/weapon.headers:1-60]()
- [GBFRDataTools.Database/Headers/gem.headers:1-98]()
- [GBFRDataTools.Database/Headers/gacha.headers:1-16]()

---

## Item Type Hierarchy

```mermaid
graph TB
    Item["Item Base Structure"]
    
    Item --> Consumable["Consumables<br/>OnUseMsp, OnUseExp"]
    Item --> Material["Materials<br/>ItemMaterialCommonStageIndex<br/>ItemMaterialCommonIndex"]
    Item --> Important["Important Items<br/>item_important.tbl<br/>Story items, quest keys"]
    Item --> Junk["Junk/Archive Items<br/>item_junk_archive.tbl<br/>Story notes"]
    Item --> Currency["Currency<br/>Rupies, Vouchers, Transmarvel"]
    
    Material --> WeaponMaterial["Weapon Materials<br/>For forging/uncapping"]
    Material --> GemMaterial["Gem Materials<br/>For awakening"]
    Material --> CommonMaterial["Common Materials<br/>General crafting"]
    
    Consumable --> Recovery["Recovery Items<br/>MSP/EXP gain"]
    Consumable --> Buff["Buff Items"]
```

Sources:
- [GBFRDataTools.Database/Headers/item.headers:1-55]()
- [GBFRDataTools.Database/Headers/item_important.headers:1-12]()
- [GBFRDataTools.Database/Headers/item_junk_archive.headers:1-7]()

---

## Item System

The `item.tbl` table defines general items in the game, including consumables, materials, and collectibles. Each item has properties for display, categorization, pricing, and usage effects.

### Item Structure

| Column | Type | Purpose |
|--------|------|---------|
| `Key` | hash_string | Unique item identifier |
| `ItemName` | hash_string | Display name text ID |
| `Description` | hash_string | Description text ID |
| `IconFileName` | raw_string (16 bytes) | Icon texture filename |
| `IconFileName2` | raw_string (16 bytes) | Alternative icon |
| `ItemCategoryId` | uint | References `item_category.tbl` |
| `Rarity` | int | 1=Common, 2=Uncommon, 3=Rare, 4=Epic, 5=Legendary |
| `Category` | uint | 500-699 = "high rarity treasure" (requires confirmation before selling) |
| `SellVoucherPrice` | uint | Sell price in vouchers |
| `SellRupiesPrice` | uint | Sell price in rupies |
| `OnUseMsp` | uint | MSP gained when consumed |
| `OnUseExp` | uint | EXP gained when consumed |
| `ItemMaterialCommonStageIndex` | int | Material tier (stage difficulty) |
| `ItemMaterialCommonIndex` | uint | Material index within tier |
| `ItemDialogBackgroundColor` | uint | 0=brown, 1=blue, 2=generic bg |
| `SortOrder` | uint | Display order in inventory |
| `MinFeatureVersion` | uint | Minimum game version required |
| `IsUnsellable` | byte | Cannot be sold to shop |
| `IsVisible` | byte | Shows in inventory |

Sources:
- [GBFRDataTools.Database/Headers/item.headers:1-55]()

### Item Categories

The `item_category.tbl` table defines item category properties:

| Column | Type | Purpose |
|--------|------|---------|
| `Key` | uint | Category ID |
| `MaxHoldable` | uint | Maximum stack size |
| `IsEmptyType` | byte | Category is unused/placeholder |

Sources:
- [GBFRDataTools.Database/Headers/item_category.headers:1-7]()

### Material System

Items used as crafting materials have `ItemMaterialCommonStageIndex` and `ItemMaterialCommonIndex` properties that reference shared material tables. The stage index typically corresponds to quest difficulty levels:

- **Stage Index**: Determines which difficulty tier the material drops from
- **Material Index**: Identifies the specific material within that tier

These indices are shared across items, weapons, and gems to create a unified material system.

Sources:
- [GBFRDataTools.Database/Headers/item.headers:11-12]()

---

## Weapon System

The `weapon.tbl` table defines character weapons with skills, awakening mechanics, uncapping levels, and material requirements.

### Weapon Structure

| Column | Type | Purpose |
|--------|------|---------|
| `WeaponId` | hash_string | Primary weapon identifier |
| `WeaponId2` | hash_string | Secondary identifier |
| `Key` | hash_string | Database key |
| `Name` | hash_string | Display name text ID |
| `Description` | hash_string | Description text ID |
| `CharaId` | hash_string | Associated character (e.g., `PL0000` for Gran) |
| `WeaponModelId` | hash_string | 3D model reference |
| `IconFileNameId` | raw_string (16 bytes) | Icon texture filename |
| `SkillId1` - `SkillId4` | hash_string | Base weapon skills |
| `AwakeningSkillId1` - `AwakeningSkillId4` | hash_string | Skills unlocked through awakening |
| `WeaponSkillLevelId1` - `WeaponSkillLevelId4` | hash_string | Skill level scaling tables |
| `AwakeningWeaponSkillLevelId1` - `AwakeningWeaponSkillLevelId4` | hash_string | Awakening skill level scaling |
| `MaxLevel` | int | Maximum weapon level |
| `MaxUncap` | int | Maximum uncap stars |
| `ForgedWeaponLevel` | int | Initial level when forged |
| `ForgedUncapLevel` | int | Initial uncap stars when forged |
| `LastAwakeningLevel` | int | Final awakening tier |
| `ForgeMaterialListId` | hash_string | Required materials to forge |
| `UncapMaterialTierMapId` | hash_string | Materials for uncapping |
| `AwakeMaterialTierMapId` | hash_string | Materials for awakening |
| `WeaponStatusPlusId` | hash_string | Stat bonus table |
| `WeaponStatusAwakeId` | hash_string | Awakening stat table |
| `ReqBadgeIdForAwake` | int | Required achievement badge for awakening |
| `ForgeUnlockQuestId` | hex_uint | Quest that must be completed to forge |
| `Color1` - `Color4` | hex_uint | UI color theming |
| `SortOrder` | int | Display order in crafting menu |
| `ItemMaterialCommonStageIndex` | int | Material tier (shared with items) |
| `ItemMaterialCommonIndex` | uint | Material index (shared with items) |
| `MinFeatureVersion` | int | Minimum game version (DLC weapons = 1, story weapons = 3-4) |
| `IsUnlockedByDefault` | byte | Available without quest completion |
| `IsEnabled` | byte | Weapon is active in game |

Sources:
- [GBFRDataTools.Database/Headers/weapon.headers:1-60]()

### Weapon Progression Flow

```mermaid
graph LR
    Forge["Forge Weapon<br/>ForgeMaterialListId"]
    Level["Level Up<br/>MaxLevel"]
    Uncap["Uncap<br/>UncapMaterialTierMapId<br/>MaxUncap"]
    Awaken["Awaken<br/>AwakeMaterialTierMapId<br/>LastAwakeningLevel"]
    
    Forge --> Level
    Level --> Uncap
    Uncap --> |"repeat 4x"| Level
    Level --> Awaken
    Awaken --> |"unlock AwakeningSkillId1-4"| MaxPower["Max Power"]
    
    ReqBadge["ReqBadgeIdForAwake<br/>Achievement Badge"] --> Awaken
```

Sources:
- [GBFRDataTools.Database/Headers/weapon.headers:36]()
- [GBFRDataTools.Database/Headers/weapon.headers:22]()
- [GBFRDataTools.Database/Headers/weapon.headers:25]()

### Weapon ID Mapping

The `ids.txt` file contains hash mappings for weapon IDs following the pattern `WEP_PL{character}_{variant}`:

```
AC65075C|ID|WEP_PL0000_01_01
D7CEE3B8|ID|WEP_PL0000_03
CF9C4808|ID|WEP_PL0000_05
...
C2D446F7|ID|WEP_PL0100_01_01
0E0287DC|ID|WEP_PL0100_03
```

- `PL0000` = Gran, `PL0100` = Katalina, `PL0200` = Rackam, etc.
- Variants `01-06` represent different weapon options per character
- Some characters have 7+ variants (e.g., `WEP_PL2100_07`, `WEP_PL2200_07`)

Sources:
- [GBFRDataTools.Database/Data/ids.txt:862-990]()

---

## Gem System

The `gem.tbl` table defines gems (called "sigils" in-game), which are equipable items that provide skill bonuses. Gems can be mixed together to create upgraded versions.

### Gem Structure

**Version Differences**: The gem table structure changed significantly across game versions 1.0.5, 1.1.0, and 1.2.0+, with column reordering and new features.

#### Version 1.2.0+ Structure

| Column | Type | Purpose |
|--------|------|---------|
| `SkillId1` | hash_string | Primary skill effect |
| `SkillId2` | hash_string | Secondary skill effect (for 2-skill gems) |
| `Key` | hash_string | Gem identifier |
| `Name` | hash_string | Display name text ID |
| `Description` | hash_string | Description text ID |
| `PlayerReq` | hash_string | Required character/class |
| `ItemTierId` | hash_string | Tier classification |
| `Category` | uint | >3 = "high rarity treasure" prompt before selling |
| `Rarity` | uint | Determines icon background (minus 1) |
| `ItemMaterialCommonAnimaSpecialBossColIndex` | uint | Special boss material index |
| `ItemMaterialCommonStageColIndex` | uint | Stage material index |
| `IsLuciliusGem` | uint | Special Lucilius-exclusive gem |
| `SkillTypeLotIdForRandom2ndSkill` | int | Used for random second skill generation |
| `SortOrderForRewards` | uint | Display order in reward screens |
| `CanSell` | byte | Can be sold to shop |
| `HideLevelNumber` | byte | Don't display level number |
| `CanOnlyHoldOne` | byte | Disables duplicate awakenings |
| `CanUseAzurite` | byte | Can use Azurite for upgrades |
| `CanGemMix` | byte | Can be used in gem mixing |

Sources:
- [GBFRDataTools.Database/Headers/gem.headers:57-97]()

### Gem Mixing System

Gem mixing allows combining two gems to create a more powerful version. The system uses three related tables:

#### Gem Mix Rupi Costs

The `gem_mix_rupi.tbl` table defines Rupi costs based on combined gem levels:

| Column | Type | Purpose |
|--------|------|---------|
| `KeyCombinedLevel` | uint | Sum of both gems' levels |
| `RupiCost` | uint | Cost in Rupies |
| `Cost2` | uint | (Removed in v1.3.0) |

Sources:
- [GBFRDataTools.Database/Headers/gem_mix_rupi.headers:1-7]()

#### Gem Mix Ticket Costs

The `gem_mix_ticket.tbl` table defines ticket costs (v1.3.0+):

| Column | Type | Purpose |
|--------|------|---------|
| `KeyCombinedLevel` | uint | Sum of both gems' levels |
| `TicketCost` | int | Cost in tickets |

Sources:
- [GBFRDataTools.Database/Headers/gem_mix_ticket.headers:8-12]()

#### Gem Mix Success Rates

The `gem_mix_success.tbl` table defines success chance weights:

| Column | Type | Purpose |
|--------|------|---------|
| `Key` | uint | Lookup key |
| `GreatSuccessChanceWeight` | uint | Weight for great success |
| `GrandSuccessChanceWeight` | uint | Weight for grand success |

The constants table defines thresholds for Siero's success chance messages:
- `GemMixRequiredGrandSuccessWeightForSieroMediumChanceMessage` - "Medium chance" threshold
- `GemMixRequiredGrandSuccessWeightForSieroHighChanceMessage` - "High chance" threshold

Sources:
- [GBFRDataTools.Database/Headers/gem_mix_success.headers:1-13]()
- [GBFRDataTools.Database/Headers/constant.headers:73-80]()

### Gem Mixing Flow

```mermaid
graph TD
    SelectGems["Select Two Gems<br/>Check CanGemMix"]
    CalcLevel["Calculate Combined Level<br/>gem1.level + gem2.level"]
    CalcCost["Look up Costs<br/>gem_mix_rupi.KeyCombinedLevel<br/>gem_mix_ticket.KeyCombinedLevel"]
    CalcSuccess["Look up Success Weight<br/>gem_mix_success.tbl"]
    CheckThreshold1{"Weight >= Medium<br/>Threshold?"}
    CheckThreshold2{"Weight >= High<br/>Threshold?"}
    ShowLowMsg["Show 'Low Chance'<br/>Message"]
    ShowMedMsg["Show 'Medium Chance'<br/>Message<br/>TXT_YOROZU_COMP_PROB_MID"]
    ShowHighMsg["Show 'High Chance'<br/>Message<br/>TXT_YOROZU_COMP_PROB_HIGH"]
    PerformMix["Perform Mix<br/>Deduct Costs"]
    RollSuccess["Roll Success Type<br/>Based on Weights"]
    
    SelectGems --> CalcLevel
    CalcLevel --> CalcCost
    CalcCost --> CalcSuccess
    CalcSuccess --> CheckThreshold1
    CheckThreshold1 --> |"No"| ShowLowMsg
    CheckThreshold1 --> |"Yes"| CheckThreshold2
    CheckThreshold2 --> |"No"| ShowMedMsg
    CheckThreshold2 --> |"Yes"| ShowHighMsg
    ShowLowMsg --> PerformMix
    ShowMedMsg --> PerformMix
    ShowHighMsg --> PerformMix
    PerformMix --> RollSuccess
```

Sources:
- [GBFRDataTools.Database/Headers/gem.headers:91]()
- [GBFRDataTools.Database/Headers/gem_mix_rupi.headers:1-2]()
- [GBFRDataTools.Database/Headers/gem_mix_ticket.headers:10-11]()
- [GBFRDataTools.Database/Headers/gem_mix_success.headers:1-12]()
- [GBFRDataTools.Database/Headers/constant.headers:76-79]()

---

## Gacha/Loot System

The gacha system manages quest rewards and loot drops through weighted probability tables. It consists of three interconnected tables: `gacha.tbl`, `gacha_rate_group.tbl`, and `gacha_lot.tbl`.

### Gacha Structure

The `gacha.tbl` table defines gacha tiers (difficulty levels):

| Column | Type | Purpose |
|--------|------|---------|
| `Key` | hash_string | Gacha tier identifier |
| `LevelNameTextId` | hash_string | Display name (e.g., "Normal", "Hard") |
| `Order` | uint | Display order |
| `GemRateGroup` | hash_string | References `gacha_rate_group.tbl` for gems |
| `WrightstoneRateGroup` | hash_string | References `gacha_rate_group.tbl` for wrightstones |
| `GemChancePercent` | uint | Base chance to drop a gem |
| `WrightstoneChancePercent` | uint | Base chance to drop a wrightstone |
| `VoucherCost` | uint | Cost to perform gacha |
| `TransmarvelCost` | uint | Alternative cost in Transmarvel |
| `TransmarvelEarned` | uint | Transmarvel earned per pull |
| `UnlockQuestID` | hex_uint | Quest that unlocks this tier |
| `BonusItemMessage` | hash_string | Text for bonus item notifications |

Sources:
- [GBFRDataTools.Database/Headers/gacha.headers:1-16]()

### Rate Groups

The `gacha_rate_group.tbl` table maps rate groups to specific loot tables:

| Column | Type | Purpose |
|--------|------|---------|
| `Key` | hash_string | Rate group identifier |
| `GachaLotId` | hash_string | References `gacha_lot.tbl` |
| `Weight` | uint | Probability weight |

Sources:
- [GBFRDataTools.Database/Headers/gacha_rate_group.headers:1-4]()

### Loot Tables

The `gacha_lot.tbl` table defines individual loot entries:

| Column | Type | Purpose |
|--------|------|---------|
| `Key` | hash_string | Lot entry identifier |
| `ItemId` | hash_string | Item/weapon/gem to drop |
| `Weight` | uint | Drop probability weight |
| `QuestIDMin` | hex_uint | Minimum quest ID for this drop |
| `QuestIDMax` | hex_uint | Maximum quest ID for this drop |
| `TraitLevel` | uint | Required trait/difficulty level |

The quest ID range allows different drops for different quests using the same gacha tier.

Sources:
- [GBFRDataTools.Database/Headers/gacha_lot.headers:1-6]()

### Gacha Weight Resolution

```mermaid
graph TD
    Quest["Quest Completion"]
    CheckGacha["Determine Gacha Tier<br/>Based on quest difficulty"]
    RollType["Roll Item Type<br/>Gem vs Wrightstone<br/>GemChancePercent<br/>WrightstoneChancePercent"]
    GetRateGroup["Get Rate Group<br/>GemRateGroup or<br/>WrightstoneRateGroup"]
    QueryRateGroup["Query gacha_rate_group.tbl<br/>Get list of GachaLotId"]
    QueryLots["Query gacha_lot.tbl<br/>Filter by QuestIDMin/Max<br/>Filter by TraitLevel"]
    CalcWeights["Calculate Total Weight<br/>Sum all matching entries"]
    RollItem["Roll Random Number<br/>Select ItemId based on weight"]
    
    Quest --> CheckGacha
    CheckGacha --> RollType
    RollType --> GetRateGroup
    GetRateGroup --> QueryRateGroup
    QueryRateGroup --> QueryLots
    QueryLots --> CalcWeights
    CalcWeights --> RollItem
```

Sources:
- [GBFRDataTools.Database/Headers/gacha.headers:1-16]()
- [GBFRDataTools.Database/Headers/gacha_rate_group.headers:1-4]()
- [GBFRDataTools.Database/Headers/gacha_lot.headers:1-6]()

---

## Progression Constants

The `constant.tbl` table stores global progression limits and system parameters. These are singleton values that affect the entire game.

### Prologue Reward Constants

Used by the prologue Bahamut fight (quest 100006) to determine rewards based on player damage:

| Constant | Type | Purpose |
|----------|------|---------|
| `PstReward_MinPlayerDamage1_1` | uint | Damage threshold for reward tier 1 |
| `PstReward_MinPlayerDamage2_1` | uint | Damage threshold for reward tier 2 |
| `PstReward_MinPlayerDamage3_1` | uint | Damage threshold for reward tier 3 |
| `PstReward_MinPlayerDamage1_2` | uint | Alternative tier 1 threshold (unused) |
| `PstReward_MinPlayerDamage2_2` | uint | Alternative tier 2 threshold (unused) |
| `PstReward_MinPlayerDamage3_2` | uint | Alternative tier 3 threshold (unused) |

Sources:
- [GBFRDataTools.Database/Headers/constant.headers:1-10]()

### Transmarvel System

| Constant | Type | Purpose |
|----------|------|---------|
| `MaxTransmarvelStock` | uint | Maximum storable Transmarvel |

Sources:
- [GBFRDataTools.Database/Headers/constant.headers:11]()

### Max Level Rewards (Version-Specific)

These constants define rewards for completing quests at max level:

#### Version 1.1.4 - 1.1.x

| Constant | Type | Purpose |
|----------|------|---------|
| `UnkRewardRelated` | uint | Unknown reward parameter |
| `MaxLevelRepeatXP` | uint | XP for max-level repeats |
| `MaxLevelMSPReward` | uint | MSP reward at max level |
| `MaxLevelVoucherReward` | uint | Vouchers at max level |
| `ResultRewardScreenWaitTime` | float | Delay before showing rewards |
| `BlacksmithLevelDialogWaitTime` | float | Delay for blacksmith dialog |

Sources:
- [GBFRDataTools.Database/Headers/constant.headers:14-20]()

#### Version 1.2.0 - 1.2.x

Column order changed in v1.2.0:

| Constant | Type | Purpose |
|----------|------|---------|
| `GemMixUnk1` | int | Gem mixing parameter (value = 1500) |
| `GemMixUnk2` | int | Gem mixing parameter |
| `RewardAndGachaResultDialogInputBlockTime` | float | Input block duration |
| `BlacksmithLevelDialogInputBlockTime` | float | Input block duration |
| `MaxLevelVoucherReward` | int | Type changed from uint |
| `MaxLevelMSPReward` | uint | Same as before |
| `MaxLevelRepeatXP` | int | Type changed from uint |

Sources:
- [GBFRDataTools.Database/Headers/constant.headers:33-47]()

#### Version 1.3.0+

Reverted to original order with new gem mix constants:

| Constant | Type | Purpose |
|----------|------|---------|
| `UnkXPRelatedMaybe` | int | XP calculation parameter |
| `MaxLevelRepeatXP` | int | XP for max-level repeats |
| `MaxLevelMSPReward` | int | MSP reward at max level |
| `MaxLevelVoucherReward` | int | Vouchers at max level |
| `ResultRewardScreenWaitTime` | float | Delay before showing rewards |
| `BlacksmithLevelDialogWaitTime` | float | Delay for blacksmith dialog |
| `GemMixRequiredGrandSuccessWeightForSieroMediumChanceMessage` | int | Threshold for "medium chance" message |
| `GemMixRequiredGrandSuccessWeightForSieroHighChanceMessage` | int | Threshold for "high chance" message |

Sources:
- [GBFRDataTools.Database/Headers/constant.headers:59-80]()

### Unknown Reward Weight Modifiers

These constants may add extra weight to reward calculations based on quest flags:

| Constant | Type | Purpose |
|----------|------|---------|
| `UnkExtraRewardWeightIfUnkQuestFlag0x5CTrue` | int | Extra weight if flag 0x5C is true |
| `UnkExtraRewardWeightIfUnkQuestFlag0x5CFalse` | int | Extra weight if flag 0x5C is false |

Sources:
- [GBFRDataTools.Database/Headers/constant.headers:23-26]()
- [GBFRDataTools.Database/Headers/constant.headers:49-53]()
- [GBFRDataTools.Database/Headers/constant.headers:67-68]()

---

## Version-Specific Schema Changes

The item and progression systems underwent significant schema changes across game versions, particularly affecting the `gem.tbl` and `constant.tbl` tables.

### Gem Table Evolution

```mermaid
graph LR
    V1_0["v1.0.5<br/>Original Order<br/>PlayerReq first"]
    V1_1["v1.1.0<br/>Column Shuffle<br/>Key moved up"]
    V1_2["v1.2.0+<br/>New Columns<br/>IsLuciliusGem<br/>CanOnlyHoldOne<br/>etc."]
    
    V1_0 --> |"Column reorder"| V1_1
    V1_1 --> |"New features"| V1_2
```

- **v1.0.5 and earlier**: Original column order with `PlayerReq` as the 4th column
- **v1.1.0 - v1.1.x**: Major column reordering, `Key` moved earlier in structure
- **v1.2.0+**: Added new boolean flags for special gem types, mixing restrictions, and Azurite usage

Sources:
- [GBFRDataTools.Database/Headers/gem.headers:8-51]()
- [GBFRDataTools.Database/Headers/gem.headers:57-97]()

### Constant Table Evolution

The `constant.tbl` table shows how progression mechanics evolved:

- **v1.1.4**: Initial max level reward system introduced
- **v1.2.0**: Gem mixing UI constants added, column types changed (uint → int)
- **v1.3.0**: Gem mixing success threshold messages added, reverted to original order

The gem mixing cost tables also changed:
- `gem_mix_rupi.tbl` removed `Cost2` column in v1.3.0
- `gem_mix_ticket.tbl` simplified to just `KeyCombinedLevel` and `TicketCost` in v1.3.0

Sources:
- [GBFRDataTools.Database/Headers/constant.headers:14-30]()
- [GBFRDataTools.Database/Headers/constant.headers:33-56]()
- [GBFRDataTools.Database/Headers/constant.headers:59-80]()
- [GBFRDataTools.Database/Headers/gem_mix_rupi.headers:4-6]()
- [GBFRDataTools.Database/Headers/gem_mix_ticket.headers:1-12]()

---

