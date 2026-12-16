<!-- source: DeepWiki mcp.deepwiki.com · repo Zezombye/overpy · page 6 Language Reference · fetched 2026-11-16 -->

# Language Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/autocomplete.ts](src/autocomplete.ts)
- [src/compiler/functions/__dict__.ts](src/compiler/functions/__dict__.ts)
- [src/compiler/functions/__modifyVar__.ts](src/compiler/functions/__modifyVar__.ts)
- [src/compiler/functions/__valueInArray__.ts](src/compiler/functions/__valueInArray__.ts)
- [src/compiler/functions/splitDictArray.ts](src/compiler/functions/splitDictArray.ts)
- [src/data/opy/keywords.ts](src/data/opy/keywords.ts)
- [src/data/opy/macros.ts](src/data/opy/macros.ts)
- [src/data/opy/textures.ts](src/data/opy/textures.ts)
- [src/extension.ts](src/extension.ts)
- [src/tests/astMacros.opy](src/tests/astMacros.opy)
- [src/tests/results/functions.txt](src/tests/results/functions.txt)
- [src/utils/compilation.ts](src/utils/compilation.ts)
- [src/utils/varNames.ts](src/utils/varNames.ts)

</details>



This document provides a comprehensive reference for the OverPy language syntax and features. OverPy is a high-level language for the Overwatch Workshop with Python-like syntax, enabling more modern development practices. For information about compiler internals, see [Compiler Architecture](#2).

## Language Overview

OverPy is a language that compiles to Overwatch Workshop code. It features Python-inspired syntax while maintaining full compatibility with all Workshop features. The language supports both compilation from OverPy to Workshop code and decompilation from Workshop code to OverPy.

```mermaid
flowchart LR
    OPY["OverPy Code (.opy files)"] --> |"compile()"| WORKSHOP["Workshop Code"]
    WORKSHOP --> |"decompile()"| OPY
```

Sources: [README.md:3-5](), [src/extension.ts:113-116]()

## Basic Syntax

### Comments and Code Structure

OverPy uses Python-style comments and indentation:

- Line comments begin with `#`
- Multiline comments use `/* ... */`
- Indentation (4 spaces) is required for code blocks 
- Each line typically represents one Workshop instruction

```mermaid
flowchart TD
    OPY["OverPy Source File"] --> TOKENS["Tokens"]
    TOKENS --> AST["Abstract Syntax Tree"]
    
    subgraph "Code Structure"
        RULES["Rule Declarations"]
        SUBROUTINES["Subroutine Definitions"]
        GLOBALS["Global Declarations"]
        PREPROCESSOR["Preprocessor Directives"]
    end
    
    AST --> RULES
    AST --> SUBROUTINES
    AST --> GLOBALS
    AST --> PREPROCESSOR
```

Sources: [README.md:78-87]()

### Rules and Subroutines

Rules form the backbone of OverPy programs:

```
rule "Rule Name":
    # Rule content here
    action1()
    action2()
```

Subroutines provide reusable code blocks:

```
def mySubroutine():
    # Subroutine content here
    action1()
    action2()
```

Rules and subroutines can be annotated with metadata:

```
rule "Player event":
    @Event eachPlayer
    @Condition eventPlayer.isAlive()
    # Actions here
```

Sources: [README.md:84-114](), [src/data/opy/keywords.ts:47-50](), [src/data/opy/keywords.ts:241-244]()

## Data Types

OverPy supports the following data types:

| Type | Description | Example |
|------|-------------|---------|
| Number | Floating-point values | `3.14`, `-42` |
| Boolean | True/false values | `true`, `false` |
| String | Text values | `"Hello"`, `'World'` |
| Array | Collection of values | `[1, 2, "three"]` |
| Vector | 3D coordinate | `vect(x, y, z)` |
| Player | Player reference | `eventPlayer` |
| Dictionary | Key-value mapping | `{"key": value}` |
| Null | Empty/unset value | `null` |

Type annotations can be used to specify expected value types:

```
int          # Integer values
float        # Floating point values
bool         # Boolean values
```

Range-limited types are also supported:

```
int[-5:10]   # Integers between -5 and 10
float[0:1]   # Floats between 0 and 1
```

Sources: [src/data/opy/keywords.ts:36-40](), [src/data/opy/keywords.ts:96-99](), [src/data/opy/keywords.ts:122-126]()

## Variables

### Declaration and Scope

Variables must be declared before use:

```
globalvar score       # Global variable
playervar health      # Player variable
```

You can optionally specify an index or initialize the variable:

```
globalvar money 5     # Index 5
globalvar pos = vect(0, 0, 0)  # With initialization
```

Default variable names (A-Z, AA-DX) do not need declaration.

Sources: [README.md:125-131](), [src/data/opy/keywords.ts:127-130](), [src/data/opy/keywords.ts:204-207](), [src/utils/varNames.ts:113-138]()

### Variable Access

Global variables can be accessed directly by their name, while player variables are accessed through the player object:

```
score = 100           # Global variable
eventPlayer.health = 200  # Player variable
```

Arrays and dictionaries can be accessed using indices:

```
myArray[0] = "first"  # Array access
```

Sources: [README.md:171-181](), [src/compiler/functions/__valueInArray__.ts:24-71]()

## Operators

### Arithmetic Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `+` | Addition | `a + b` |
| `-` | Subtraction | `a - b` |
| `*` | Multiplication | `a * b` |
| `/` | Division | `a / b` |
| `%` | Modulo | `a % b` |
| `**` | Exponentiation | `a ** b` |

### Assignment Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `=` | Assignment | `a = b` |
| `+=` | Add and assign | `a += b` |
| `-=` | Subtract and assign | `a -= b` |
| `*=` | Multiply and assign | `a *= b` |
| `/=` | Divide and assign | `a /= b` |
| `%=` | Modulo and assign | `a %= b` |
| `**=` | Exponentiate and assign | `a **= b` |
| `min=` | Min and assign | `a min= b` |
| `max=` | Max and assign | `a max= b` |

### Comparison Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `==` | Equal to | `a == b` |
| `!=` | Not equal to | `a != b` |
| `<` | Less than | `a < b` |
| `<=` | Less than or equal to | `a <= b` |
| `>` | Greater than | `a > b` |
| `>=` | Greater than or equal to | `a >= b` |

### Logical Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `and` | Logical AND | `a and b` |
| `or` | Logical OR | `a or b` |
| `not` | Logical NOT | `not a` |
| `in` | Membership test | `a in b` |

### Conditional Operator

The conditional (ternary) operator provides a compact if-else expression:

```
result = value_if_true if condition else value_if_false
```

Sources: [README.md:177-268](), [src/data/opy/keywords.ts:31-34](), [src/data/opy/keywords.ts:119-121](), [src/data/opy/keywords.ts:193-196](), [src/compiler/functions/__modifyVar__.ts:23-48]()

## Control Flow

### Conditional Statements

If/elif/else statements determine execution paths based on conditions:

```
if a == 1:
    doSomething()
elif a == 2:
    doSomethingElse()
else:
    doDefault()
```

### Loops

While loops execute as long as a condition is true:

```
while a < 10:
    a += 1
    wait()  # Important to prevent infinite loops
```

For loops iterate over a range of values:

```
globalvar i
for i in range(10):
    doSomething(i)  # Executes for i = 0, 1, 2, ..., 9
```

Different forms of range:
- `range(stop)` - from 0 to stop-1 with step 1
- `range(start, stop)` - from start to stop-1 with step 1
- `range(start, stop, step)` - from start to stop-1 with step

### Switch Statements

Switch statements provide a more efficient way to handle multiple conditions:

```
switch heroType:
    case Hero.ANA:
        healTeam()
        break
    case Hero.REINHARDT:
        shieldTeam()
        break
    default:
        fightNormally()
```

### Goto Statements

Gotos allow jumping to labeled positions:

```
if condition:
    goto label_1
doSomething()
label_1:
doSomethingElse()
```

Sources: [README.md:374-456](), [src/data/opy/keywords.ts:60-72](), [src/data/opy/keywords.ts:109-117](), [src/data/opy/keywords.ts:132-137](), [src/data/opy/keywords.ts:236-239](), [src/data/opy/keywords.ts:251-254]()

## Functions and Actions

### Function Syntax

OverPy uses a camelCase naming convention for functions:

```
setMatchTime(3600)        # Set match time to 3600 seconds
createEffect(...)         # Create an effect
```

Member functions operate on specific objects:

```
eventPlayer.teleport(position)  # Teleport player
myArray.append(value)           # Add to array
```

### Function Arguments

Arguments can be positional or named:

```
createEffect(players, Effect.SPHERE, Color.RED, position, 1.0)  # Positional
createEffect(effect=Effect.SPHERE, position=pos, radius=1.0)     # Named
```

Many functions have default arguments:

```
wait()  # Equivalent to wait(0.016, Wait.IGNORE_CONDITION)
```

### List Comprehensions

OverPy supports Python-like list comprehensions:

```
# Filter array
[player for player in getAllPlayers() if player.isAlive()]

# Map array
[player.getPosition() for player in getAllPlayers()]

# Map with index
[value * i for value, i in myArray]
```

### Built-in Macros

OverPy provides many built-in utility macros:

```
print(value)               # Debug output
hudHeader(text="Title")    # Display HUD header
getAllPlayers()            # Get all players
timeToString(seconds)      # Format time as H:MM:SS
```

Sources: [README.md:133-161](), [src/data/opy/macros.ts:30-527](), [src/autocomplete.ts:399-453]()

## Annotations and Metadata

Rule annotations provide metadata for rule execution:

| Annotation | Description | Example |
|------------|-------------|---------|
| `@Event` | Trigger event | `@Event eachPlayer` |
| `@Condition` | Rule condition | `@Condition eventPlayer.isAlive()` |
| `@Team` | Team restriction | `@Team 1` |
| `@Hero` | Hero restriction | `@Hero widowmaker` |
| `@Slot` | Player slot restriction | `@Slot 0` |
| `@Name` | Subroutine name | `@Name "My Subroutine"` |
| `@Disabled` | Disabled rule | `@Disabled` |
| `@SuppressWarnings` | Suppress specific warnings | `@SuppressWarnings w_wait_9999` |

Sources: [README.md:92-104](), [src/autocomplete.ts:367-389]()

## Macros and Preprocessing

### Macro Definition

OverPy has a powerful macro system for code reuse and abstraction:

```
macro BOSS_HP = 1000 + getNumberOfPlayers() * 300

macro add(a, b):
    a + b
```

Member macros operate on specific objects:

```
macro Player.setPowerLevel(self, powerLevel):
    self.setMaxHealth(powerLevel * 300)
    self.setDamageDealt(100 + powerLevel * 20)
```

### Preprocessor Directives

Preprocessor directives begin with `#!`:

```
#!include "otherfile.opy"         # Include another file
#!mainFile "../main.opy"          # Specify main file
#!suppressWarnings w_type_check    # Suppress warnings
#!optimizeForSize                  # Optimize for size
```

### Enums

Enums provide named constants:

```
enum GameStatus:
    GAME_NOT_STARTED = 1
    GAME_IN_PROGRESS
    GAME_FINISHED
```

You can also extend existing enums:

```
enum Team:
    HUMANS = Team.2
    ZOMBIES = Team.1
```

Sources: [README.md:573-606](), [src/data/opy/keywords.ts:147-192](), [src/utils/compilation.ts:118-179]()

## String Handling

### String Literals

Strings are enclosed in single or double quotes:

```
"This is a string"
'This is also a string'
```

Adjacent strings are automatically concatenated:

```
"This " "string" " will be joined" # "This string will be joined"
```

### String Formatting

String concatenation uses the `.format()` method:

```
"Hello, {}!".format(playerName)
"Player {0} scored {1} points".format(name, score)
```

### String Modifiers

String modifiers are placed before the string:

| Modifier | Description | Example |
|----------|-------------|---------|
| `w` | Fullwidth characters | `w"wide text"` |
| `b` | Big letters font | `b"big text"` |
| `c` | Case-sensitive | `c"Case Sensitive"` |
| `t` | Include in translations | `t"Translate me"` |
| `f` | Inline formatting | `f"Value: {score}"` |

### Escape Sequences

| Sequence | Description |
|----------|-------------|
| `\"` | Double quote |
| `\'` | Single quote |
| `\\` | Backslash |
| `\n` | Newline |
| `\t` | Tab |
| `\r` | Carriage return |
| `\z` | Zero-width space |
| `\xHH` | Byte escape (HH = hex digits) |
| `\uHHHH` | Unicode escape (HHHH = hex digits) |
| `\&name;` | String entity |

### Tags

With `#!setupTags`, you can use texture and color tags in strings:

```
"<fgFF0000FF>Red text</fg>"  # Red text
"<TXC0000000002DD21>"        # Texture
```

Texture tags can also use the `Texture` enum:

```
"Mouse cursor: {}".format(Texture.MOUSE_CURSOR)
```

Sources: [README.md:457-502](), [src/data/opy/textures.ts:32-125]()

## Custom Game Settings

### Settings Declaration

Custom game settings are defined using the `settings` keyword:

```
settings {
    "main": {
        "description": "My game mode"
    },
    "gamemodes": {
        "skirmish": {
            "enabledMaps": ["workshopIsland"]
        },
        "general": {
            "heroLimit": "off",
            "respawnTime%": 30
        }
    }
}
```

Settings can also be imported from a JSON file:

```
settings "gamesettings.opy.json"
```

The settings format matches the Workshop's structure but uses JavaScript object syntax.

Sources: [README.md:331-368](), [src/data/opy/keywords.ts:226-229](), [src/utils/compilation.ts:34-98]()

## Optimizations and Workshop Considerations

### Automatic Optimizations

OverPy automatically optimizes code:
- Removing useless operations (`A * 1`, `A + 0`)
- Precomputing constant expressions
- Replacing patterns with more efficient functions
- Splitting long strings

### Workshop Limitations

Important Workshop limitations to be aware of:
- 128 character limit for strings (OverPy splits automatically)
- Maximum of 3 placeholders per string
- Instruction limits per rule
- Variable count limits (global and player)

### Debugging

For quick debugging, use the `print()` macro:

```
print("Debug value: {}".format(someValue))
```

This creates an orange HUD text at the top left of the screen.

Sources: [README.md:542-566](), [src/data/opy/macros.ts:472-483]()

## Workflow Integration

```mermaid
flowchart TD
    subgraph "Development Environment"
        OPY["OverPy Code (.opy)"]
        VS["VS Code Extension"]
        SYNTAX["Syntax Highlighting"]
        AUTOCOMPLETE["Autocompletion"]
        DOC["Documentation"]
    end
    
    subgraph "Compilation Process"
        COMPILE["Compile"]
        DECOMPILE["Decompile"]
        WORKSHOP["Workshop Code"]
    end
    
    subgraph "Game Integration"
        PASTE["Paste into Overwatch"]
        GAME["Playable Game Mode"]
    end
    
    OPY --> VS
    VS --> SYNTAX
    VS --> AUTOCOMPLETE
    VS --> DOC
    VS --> COMPILE
    WORKSHOP --> DECOMPILE
    DECOMPILE --> OPY
    COMPILE --> WORKSHOP
    WORKSHOP --> PASTE
    PASTE --> GAME
```

Sources: [src/extension.ts:49-298](), [README.md:8-13]()

## Reference Tables

### Built-in Vector Constants

| Constant | Description | Value |
|----------|-------------|-------|
| `Vector.UP` | Upward direction | `vect(0, 1, 0)` |
| `Vector.DOWN` | Downward direction | `vect(0, -1, 0)` |
| `Vector.FORWARD` | Forward direction | `vect(0, 0, 1)` |
| `Vector.BACKWARD` | Backward direction | `vect(0, 0, -1)` |
| `Vector.LEFT` | Left direction | `vect(-1, 0, 0)` |
| `Vector.RIGHT` | Right direction | `vect(1, 0, 0)` |

### Common Enums

| Enum Category | Examples |
|---------------|----------|
| `Hero` | `Hero.ANA`, `Hero.REINHARDT`, `Hero.LUCIO` |
| `Team` | `Team.1`, `Team.2`, `Team.ALL` |
| `Button` | `Button.PRIMARY_FIRE`, `Button.ABILITY_1` |
| `Map` | `Map.HANAMURA`, `Map.KINGS_ROW` |
| `Color` | `Color.RED`, `Color.WHITE`, `Color.BLUE` |
| `Effect` | `Effect.SPHERE`, `Effect.GOOD_AURA` |

Sources: [README.md:195-325](), [src/tests/results/functions.txt:78-79]()

---

