<!-- source: DeepWiki mcp.deepwiki.com · repo kwsch/PKHeX · page 5 Legality System · fetched 2026-11-16 -->

# Legality System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKHeX.Core/Legality/Encounters/Generator/EncounterGenerator.cs](PKHeX.Core/Legality/Encounters/Generator/EncounterGenerator.cs)
- [PKHeX.Core/Legality/Encounters/Templates/Gen1/EncounterTrade1.cs](PKHeX.Core/Legality/Encounters/Templates/Gen1/EncounterTrade1.cs)
- [PKHeX.Core/Legality/Encounters/Templates/Gen5/DreamWorldEntry.cs](PKHeX.Core/Legality/Encounters/Templates/Gen5/DreamWorldEntry.cs)
- [PKHeX.Core/Legality/Encounters/Templates/Gen9/AreaWeather9.cs](PKHeX.Core/Legality/Encounters/Templates/Gen9/AreaWeather9.cs)
- [PKHeX.Core/Legality/Encounters/Templates/Gen9/EncounterArea9.cs](PKHeX.Core/Legality/Encounters/Templates/Gen9/EncounterArea9.cs)
- [PKHeX.Core/Legality/Encounters/Verifiers/EncounterVerifier.cs](PKHeX.Core/Legality/Encounters/Verifiers/EncounterVerifier.cs)
- [PKHeX.Core/Legality/Learnset/Learnset.cs](PKHeX.Core/Legality/Learnset/Learnset.cs)
- [PKHeX.Core/Legality/Verifiers/Ball/BallContextHOME.cs](PKHeX.Core/Legality/Verifiers/Ball/BallContextHOME.cs)
- [PKHeX.Core/Legality/Verifiers/CXDVerifier.cs](PKHeX.Core/Legality/Verifiers/CXDVerifier.cs)
- [PKHeX.Core/Legality/Verifiers/FormVerifier.cs](PKHeX.Core/Legality/Verifiers/FormVerifier.cs)
- [PKHeX.Core/Legality/Verifiers/GenderVerifier.cs](PKHeX.Core/Legality/Verifiers/GenderVerifier.cs)
- [PKHeX.Core/Legality/Verifiers/ItemVerifier.cs](PKHeX.Core/Legality/Verifiers/ItemVerifier.cs)
- [PKHeX.Core/Legality/Verifiers/LanguageVerifier.cs](PKHeX.Core/Legality/Verifiers/LanguageVerifier.cs)
- [PKHeX.Core/Legality/Verifiers/LevelVerifier.cs](PKHeX.Core/Legality/Verifiers/LevelVerifier.cs)
- [PKHeX.Core/Legality/Verifiers/MiscVerifier.cs](PKHeX.Core/Legality/Verifiers/MiscVerifier.cs)
- [PKHeX.Core/Legality/Verifiers/NicknameVerifier.cs](PKHeX.Core/Legality/Verifiers/NicknameVerifier.cs)
- [PKHeX.Core/Legality/Verifiers/Ribbons/MarkRules.cs](PKHeX.Core/Legality/Verifiers/Ribbons/MarkRules.cs)
- [PKHeX.Core/Legality/Verifiers/TrainerNameVerifier.cs](PKHeX.Core/Legality/Verifiers/TrainerNameVerifier.cs)
- [PKHeX.Core/Legality/Verifiers/TransferVerifier.cs](PKHeX.Core/Legality/Verifiers/TransferVerifier.cs)
- [PKHeX.Core/PKM/Util/PokeCrypto.cs](PKHeX.Core/PKM/Util/PokeCrypto.cs)
- [PKHeX.Core/Resources/byte/personal/personal_swsh](PKHeX.Core/Resources/byte/personal/personal_swsh)
- [PKHeX.Core/Resources/legality/wild/Gen9/encounter_dist_paldea.pkl](PKHeX.Core/Resources/legality/wild/Gen9/encounter_dist_paldea.pkl)
- [PKHeX.Core/Resources/legality/wild/Gen9/encounter_fixed_paldea.pkl](PKHeX.Core/Resources/legality/wild/Gen9/encounter_fixed_paldea.pkl)
- [PKHeX.Core/Resources/legality/wild/Gen9/encounter_gem_blueberry.pkl](PKHeX.Core/Resources/legality/wild/Gen9/encounter_gem_blueberry.pkl)
- [PKHeX.Core/Resources/legality/wild/Gen9/encounter_might_paldea.pkl](PKHeX.Core/Resources/legality/wild/Gen9/encounter_might_paldea.pkl)
- [PKHeX.Core/Resources/legality/wild/Gen9/encounter_outbreak_paldea.pkl](PKHeX.Core/Resources/legality/wild/Gen9/encounter_outbreak_paldea.pkl)
- [PKHeX.Core/Resources/legality/wild/Gen9/encounter_wild_paldea.pkl](PKHeX.Core/Resources/legality/wild/Gen9/encounter_wild_paldea.pkl)
- [PKHeX.Core/Saves/Substructures/Gen5/Entree/EntreeForest.cs](PKHeX.Core/Saves/Substructures/Gen5/Entree/EntreeForest.cs)
- [PKHeX.Core/Saves/Substructures/Gen5/Entree/EntreeSlot.cs](PKHeX.Core/Saves/Substructures/Gen5/Entree/EntreeSlot.cs)
- [PKHeX.WinForms/Subforms/Save Editors/SAV_Chatter.Designer.cs](PKHeX.WinForms/Subforms/Save Editors/SAV_Chatter.Designer.cs)

</details>



## Purpose and Scope

The Legality System validates whether a Pokémon's data conforms to the rules and constraints of the Pokémon games. It determines if a Pokémon could have been legitimately obtained by checking moves, abilities, encounters, ribbons, and other attributes against game-specific rules and encounter databases.

This page provides an overview of the legality system architecture and validation process. See the subsections for detailed information about specific components:
- **5.1 System Overview**: `LegalityAnalysis` orchestration and `CheckResult` system
- **5.2 Encounter Generation and Matching**: How possible encounters are generated and matched
- **5.3 Encounter Data Resources**: Binary encounter data files and generation-specific implementations
- **5.4 Verification Components**: Individual verifier classes and their validation rules
- **5.5 Marks and Ribbons**: Mark and ribbon validation system

## Two-Phase Validation Process

The legality system implements a two-phase approach to validation:

**Phase 1: Encounter Generation**
- `EncounterGenerator` generates all possible encounters that could have produced the Pokémon based on its species, moves, level, and other attributes
- Generation-specific generators (`EncounterGenerator12`, `EncounterGenerator3`, etc.) handle game-specific encounter logic
- The system attempts to find the most likely matching encounter from wild slots, static encounters, eggs, trades, and mystery gifts

**Phase 2: Verification**
- Specialized `Verifier` classes validate different aspects of the Pokémon against the matched encounter
- Each verifier checks specific attributes (nickname, form, moves, etc.) and produces `CheckResult` objects
- `LegalityAnalysis` coordinates all verifiers and collects results

**Diagram: Two-Phase Validation Flow**

```mermaid
graph LR
    PKM["PKM Entity"] --> Phase1["Phase 1:<br/>Encounter Generation"]
    Phase1 --> EncGen["EncounterGenerator.GetEncounters()"]
    EncGen --> Encounters["IEnumerable&lt;IEncounterable&gt;"]
    Encounters --> Phase2["Phase 2:<br/>Verification"]
    Phase2 --> Verifiers["Verifier.Verify()"]
    Verifiers --> Results["CheckResult[]"]
    Results --> Valid{"All Valid?"}
    Valid -->|Yes| LegalPKM["Legal Pokémon"]
    Valid -->|No| IllegalPKM["Illegal Pokémon"]
```

Sources:
- [PKHeX.Core/Legality/Encounters/Generator/EncounterGenerator.cs:10-34]()
- [PKHeX.Core/Legality/Verifiers/MiscVerifier.cs:8-77]()

## LegalityAnalysis: Central Orchestrator

`LegalityAnalysis` is the entry point for all legality checking. It coordinates the two-phase process and maintains the validation state.

**Diagram: LegalityAnalysis Workflow**

```mermaid
graph TD
    LA["LegalityAnalysis(PKM pk)"] --> Info["LegalInfo info"]
    Info --> Gen["Determine Generation"]
    Gen --> EncGen["EncounterGenerator.GetEncounters(pk, info)"]
    EncGen --> Match["Select Best Match"]
    Match --> Store["Store in info.EncounterMatch"]
    Store --> RunVer["Run All Verifiers"]
    RunVer --> NickVer["NicknameVerifier.Verify()"]
    RunVer --> FormVer["FormVerifier.Verify()"]
    RunVer --> MiscVer["MiscVerifier.Verify()"]
    RunVer --> TransVer["TransferVerifier.Verify()"]
    RunVer --> Others["Other Verifiers..."]
    NickVer --> Collect["Collect CheckResults"]
    FormVer --> Collect
    MiscVer --> Collect
    TransVer --> Collect
    Others --> Collect
    Collect --> Valid["Set Valid Property"]
```

Sources:
- [PKHeX.Core/Legality/Encounters/Generator/EncounterGenerator.cs:20-34]()

## Verifier Architecture

Verifiers are specialized classes that validate specific aspects of a Pokémon. Each verifier inherits from the abstract `Verifier` base class and implements a `Verify(LegalityAnalysis data)` method that adds `CheckResult` objects to the analysis.

**Diagram: Verifier Organization**

```mermaid
graph TD
    Verifier["Verifier (abstract)"] --> Category1["Attribute Verifiers"]
    Verifier --> Category2["Context Verifiers"]
    Verifier --> Category3["Composite Verifiers"]
    
    Category1 --> NickVer["NicknameVerifier"]
    Category1 --> FormVer["FormVerifier"]
    Category1 --> LevelVer["LevelVerifier"]
    Category1 --> GenderVer["GenderVerifier"]
    Category1 --> LangVer["LanguageVerifier"]
    
    Category2 --> TransVer["TransferVerifier"]
    Category2 --> TrainerVer["TrainerNameVerifier"]
    Category2 --> EncVer["EncounterVerifier"]
    
    Category3 --> MiscVer["MiscVerifier"]
    
    MiscVer --> Egg["EggVerifier"]
    MiscVer --> EncDet["MiscEncounterDetailsVerifier"]
    MiscVer --> Fateful["MiscFatefulEncounterVerifier"]
    MiscVer --> Scale["MiscScaleVerifier"]
    MiscVer --> Pokerus["MiscPokerusVerifier"]
    MiscVer --> Date["MiscDateVerifier"]
    MiscVer --> Evolution["MiscEvolutionVerifier"]
```

Sources:
- [PKHeX.Core/Legality/Verifiers/MiscVerifier.cs:8-77]()
- [PKHeX.Core/Legality/Verifiers/NicknameVerifier.cs:8-11]()
- [PKHeX.Core/Legality/Verifiers/FormVerifier.cs:9-11]()
- [PKHeX.Core/Legality/Verifiers/TransferVerifier.cs:9-11]()
- [PKHeX.Core/Legality/Verifiers/TrainerNameVerifier.cs:9-11]()

### Verifier Categories

Verifiers are organized into three categories:

1. **Attribute Verifiers**: Check individual PKM properties
   - `NicknameVerifier`: Validates nickname matches species or is appropriately flagged
   - `FormVerifier`: Validates form value is legal for species and encounter
   - `LevelVerifier`: Validates level is within legal range for encounter
   - `GenderVerifier`, `LanguageVerifier`, `ItemVerifier`, etc.

2. **Context Verifiers**: Check cross-generational or transfer-related constraints
   - `TransferVerifier`: Validates data when transferred between generations (VC, Pal Park, Transfer, HOME)
   - `TrainerNameVerifier`: Validates OT name length and character restrictions
   - `EncounterVerifier`: Validates encounter-specific constraints

3. **Composite Verifiers**: Delegate to multiple sub-verifiers
   - `MiscVerifier`: Coordinates 12+ specialized helper verifiers for miscellaneous checks

Sources:
- [PKHeX.Core/Legality/Verifiers/MiscVerifier.cs:13-32]()

## Generation-Specific Handling

The legality system uses a dispatcher pattern to route PKM validation to generation-specific implementations.

**Diagram: Generation Dispatcher Pattern**

```mermaid
graph TD
    EncGen["EncounterGenerator.GetEncounters(pk, info)"] --> Switch["Switch on info.Generation"]
    
    Switch --> Gen12["Generation 1-2:<br/>EncounterGenerator12.Instance"]
    Switch --> Gen3GBA["Generation 3 (GBA):<br/>EncounterGenerator3.Instance"]
    Switch --> Gen3GC["Generation 3 (GC):<br/>EncounterGenerator3GC.Instance"]
    Switch --> Gen4["Generation 4:<br/>EncounterGenerator4.Instance"]
    Switch --> Gen5["Generation 5:<br/>EncounterGenerator5.Instance"]
    Switch --> Gen6["Generation 6:<br/>EncounterGenerator6.Instance"]
    Switch --> Gen7["Generation 7:<br/>EncounterGenerator7X.Instance"]
    Switch --> Gen8["Generation 8:<br/>EncounterGenerator8X.Instance"]
    Switch --> Gen9["Generation 9:<br/>EncounterGenerator9X.Instance"]
    
    EncVer["EncounterVerifier.GetEncounterVerifierMethod(generation)"] --> VerSwitch["Switch on generation"]
    
    VerSwitch --> VerG12["Generation 1-2:<br/>VerifyEncounterG12()"]
    VerSwitch --> VerG3Plus["Generation 3+:<br/>VerifyEncounter()"]
```

Each generation has unique encounter formats, data structures, and validation rules. The dispatcher selects the appropriate implementation based on the PKM's origin generation.

Sources:
- [PKHeX.Core/Legality/Encounters/Generator/EncounterGenerator.cs:20-34]()
- [PKHeX.Core/Legality/Encounters/Verifiers/EncounterVerifier.cs:16-20]()

### Encounter Verification Methods

`EncounterVerifier` provides generation-specific validation methods that check encounter-specific constraints after an encounter is matched.

**Key Validation Methods:**

| Method | Description | Examples |
|--------|-------------|----------|
| `VerifyEncounterG12()` | Gen 1-2 specific checks | Headbutt tree validation, trade evolution requirements |
| `VerifyEncounter()` | Gen 3+ general checks | Mystery Gift validation, egg hatching validation, transfer validation |
| `VerifyWildEncounterGen2()` | Gen 2 wild slot checks | Headbutt tree TID matching |
| `VerifyEncounterEgg*()` | Egg encounter validation | Met location, egg location, met level for each generation |

Sources:
- [PKHeX.Core/Legality/Encounters/Verifiers/EncounterVerifier.cs:22-93]()

## Generation-Specific Rules

Each Pokémon game generation has specific rules that affect legality. The `Legal` class contains constants and boundaries for each generation:

```
Generation 1: Species ID 1-151, Move ID 1-165, Item ID 1-255, No Abilities
Generation 2: Species ID 1-251, Move ID 1-251, Item ID 1-255, No Abilities
Generation 3: Species ID 1-386, Move ID 1-354, Item ID varies by game
Generation 4: Species ID 1-493, Move ID 1-467, Item ID varies by game
Generation 5: Species ID 1-649, Move ID 1-559, Item ID varies by game
Generation 6: Species ID 1-721, Move ID varies by game, Item ID varies by game
Generation 7: Species ID varies by game version, Move ID varies by game
Generation 8: Species ID varies by game/DLC, Move ID varies by game/DLC
Generation 9: Species ID varies by game/DLC, Move ID varies by game/DLC
```

The legality system uses these bounds to ensure that a Pokémon doesn't have attributes that wouldn't be available in its origin generation.

Sources:
- [PKHeX.Core/Legality/Core.cs:10-135](PKHeX.Core/Legality/Core.cs:10-135)

## Ball Inheritance Rules

Ball inheritance is a complex area of legality checking that varies by generation. The system uses specialized contexts to handle these rules:

```mermaid
classDiagram
    class IBallContext {
        <<interface>>
        +BallInheritanceResult CanBreedWithBall(ushort species, byte form, Ball ball, PKM pk)
        +bool CanBreedWithBall(ushort species, byte form, Ball ball)
    }
    
    class BallContextHOME {
        +static readonly BallContextHOME Instance
        +bool CanBreedWithBall(ushort species, byte form, Ball ball)
        +BallInheritanceResult CanBreedWithBall(ushort species, byte form, Ball ball, PKM pk)
        +static bool IsAbilityPatchPossible(byte format, ushort species)
    }
    
    class BallVerifier {
        +static BallVerificationResult VerifyBall(LegalityAnalysis)
        -static BallVerificationResult VerifyBallEgg(IEncounterTemplate, Ball, PKM)
        -static BallVerificationResult VerifyBallInherited(IEncounterTemplate, Ball, PKM)
    }
    
    IBallContext <|.. BallContextHOME
    BallVerifier --> BallContextHOME: "Uses"
```

Ball inheritance rules change significantly between generations:
- Gen 6: Only mothers pass down Poké Balls, with some limits
- Gen 7: Both parents can pass down Poké Balls, with expanded options
- Gen 8: Further expanded inheritance rules
- HOME compatibility adds more complexity

Sources:
- [PKHeX.Core/Legality/Verifiers/Ball/BallVerifier.cs:95-166](PKHeX.Core/Legality/Verifiers/Ball/BallVerifier.cs:95-166)
- [PKHeX.Core/Legality/Verifiers/Ball/BallContextHOME.cs:10-96](PKHeX.Core/Legality/Verifiers/Ball/BallContextHOME.cs:10-96)

## Legality Result Reporting

The legality system produces a collection of `CheckResult` objects that describe which aspects of a Pokémon pass or fail legality verification:

```mermaid
classDiagram
    class LegalityAnalysis {
        +List~CheckResult~ Results
        +bool Valid
        +PKM Entity
        +EncounterTemplate EncounterMatch
        +void AddLine(CheckResult)
    }
    
    class CheckResult {
        +Severity Severity
        +CheckIdentifier Identifier
        +string Comment
    }
    
    class Severity {
        <<enum>>
        Valid
        Fishy
        Invalid
    }
    
    class CheckIdentifier {
        <<enum>>
        Ability
        Ball
        Encounter
        Form
        Ribbon
        etc...
    }
    
    LegalityAnalysis --> "many" CheckResult: Contains
    CheckResult --> Severity: Has
    CheckResult --> CheckIdentifier: Has
```

Each `CheckResult` includes:
- Severity (Valid, Fishy, or Invalid)
- Identifier (which aspect was checked)
- Comment (detailed explanation of the check result)

Sources:
- [PKHeX.Core/Legality/Verifiers/MiscVerifier.cs:425-459](PKHeX.Core/Legality/Verifiers/MiscVerifier.cs:425-459)
- [PKHeX.Core/Legality/Verifiers/Ball/BallVerifier.cs:180-186](PKHeX.Core/Legality/Verifiers/Ball/BallVerifier.cs:180-186)

## Specialized Rules and Edge Cases

The legality system handles numerous special cases and edge cases for specific Pokémon, games, or scenarios:

### Ability Patch and Ability Capsule

The system verifies proper usage of ability-changing items:
- Ability Capsule (swaps between primary and secondary abilities)
- Ability Patch (changes to Hidden Ability)

```
Ability Change Rules:
- Ability Capsule is available in Generations 6+
- Ability Patch is available in Generation 8+
- Not all Pokémon can have their ability changed (e.g., Pokémon with identical abilities)
- Some Pokémon cannot gain their Hidden Ability even with a patch
```

Sources:
- [PKHeX.Core/Legality/Verifiers/Ability/AbilityChangeRules.cs:9-85](PKHeX.Core/Legality/Verifiers/Ability/AbilityChangeRules.cs:9-85)
- [PKHeX.Core/Legality/Verifiers/Ability/AbilityBreedLegality.cs:8-54](PKHeX.Core/Legality/Verifiers/Ability/AbilityBreedLegality.cs:8-54)

### Generation-Specific Edge Cases

The system handles numerous generation-specific rules and edge cases:

- **Generation 1**: Type verification for Porygon/Conversion
- **Generation 3**: Fateful Encounter flag for certain events
- **Generation 5**: N's sparkle verification
- **Generation 7+**: Size and scale verification
- **Generation 8+**: Dynamax Level and Gigantamax verification
- **Generation 9**: Tera Type verification

Sources:
- [PKHeX.Core/Legality/Verifiers/MiscVerifier.cs:385-422](PKHeX.Core/Legality/Verifiers/MiscVerifier.cs:385-422)
- [PKHeX.Core/Legality/Verifiers/MiscVerifier.cs:225-270](PKHeX.Core/Legality/Verifiers/MiscVerifier.cs:225-270)

## Tables and Data Resources

The legality system relies on extensive data tables to verify that Pokémon attributes conform to the games' rules:

| Resource Type | Description | Example Files |
|---------------|-------------|--------------|
| Encounter Tables | Define where/how Pokémon can be found | encounter_might_paldea.pkl |
| Ball Inheritance Tables | Define which balls can be inherited | BallContextHOME.cs |
| Generation Limits | Max values for species, moves, items | Legal.cs |
| Ability Restrictions | Rules for hidden abilities | AbilityBreedLegality.cs |
| Legal Held Items | Items that can be held in each game | Legal.cs:141-155 |

Sources:
- [PKHeX.Core/Legality/Core.cs:141-155](PKHeX.Core/Legality/Core.cs:141-155)
- [PKHeX.Core/Resources/legality/wild/Gen9/encounter_might_paldea.pkl](PKHeX.Core/Resources/legality/wild/Gen9/encounter_might_paldea.pkl)
- [PKHeX.Core/Resources/legality/wild/Gen9/encounter_dist_paldea.pkl](PKHeX.Core/Resources/legality/wild/Gen9/encounter_dist_paldea.pkl)
- [PKHeX.Core/Resources/legality/wild/Gen9/encounter_outbreak_paldea.pkl](PKHeX.Core/Resources/legality/wild/Gen9/encounter_outbreak_paldea.pkl)

## Conclusion

The PKHeX Legality System is a comprehensive verification framework that ensures Pokémon data conforms to the rules of the games. Through its modular architecture with specialized verifiers, encounter matching, and extensive rule databases, it can accurately determine if a Pokémon could be legitimately obtained in the games.

The system continuously evolves to accommodate new games and mechanics, maintaining an accurate representation of what is possible within the Pokémon games' rules and constraints.

---

