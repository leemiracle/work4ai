<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-core · extra page BasicBlock and Loop Models · fetched 2026-11-16 -->

# BasicBlock and Loop Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java)

</details>



## Purpose and Scope
This page covers the core data structures used in control flow graph (CFG) construction and reduction within the `jd-core` decompilation pipeline: `BasicBlock`, `Loop`, and `WatchDog`. These classes represent individual basic blocks with rich semantic bitmask types, directed edges, structured loop boundaries, and cycle detection mechanisms to prevent infinite loops during graph traversal and transformation.

---

## 1. BasicBlock Types and Bitmask Groups

The `BasicBlock` class models a sequence of bytecode instructions with a single entry and single exit point, augmented with classification flags that describe its semantic role in the control flow graph [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:15-48]().

Types are defined as bitmasks (powers of two), allowing blocks to possess multiple characteristics simultaneously. Key type definitions include:
- `TYPE_START` and `TYPE_END`: Entry and exit boundaries [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:17-18]().
- `TYPE_STATEMENTS`: Standard sequential statement blocks [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:19]().
- `TYPE_IF`, `TYPE_IF_ELSE`, `TYPE_CONDITIONAL_BRANCH`: Branching and condition blocks [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:32-34]().
- `TYPE_LOOP`, `TYPE_LOOP_START`, `TYPE_LOOP_CONTINUE`, `TYPE_LOOP_END`: Loop structural markers [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:39-42]().
- `TYPE_SWITCH`, `TYPE_SWITCH_DECLARATION`, `TYPE_SWITCH_BREAK`: Switch statement structures [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:23-25]().
- `TYPE_TRY`, `TYPE_TRY_DECLARATION`, `TYPE_TRY_JSR`, `TYPE_TRY_ECLIPSE`: Exception handling blocks [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:26-29]().

To facilitate efficient querying during reduction passes, `BasicBlock` groups collections of types into bitmask categories [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:49-53]():
- `GROUP_SINGLE_SUCCESSOR`: Blocks that naturally flow into a single subsequent block [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:49]().
- `GROUP_SYNTHETIC`: Generated or structural markers [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:50]().
- `GROUP_CODE`: Executable statement or control instruction blocks [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:51]().
- `GROUP_END`: Terminal or flow-terminating nodes [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:52]().
- `GROUP_CONDITION`: Boolean condition evaluators [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:53]().

Additionally, immutable singleton constants are pre-defined for common synthetic control targets such as `SWITCH_BREAK`, `LOOP_START`, `LOOP_CONTINUE`, `LOOP_END`, `END`, and `RETURN` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:65-71]().

Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java`

---

## 2. BasicBlock Edges and Navigation

Each `BasicBlock` instance maintains directional references to successor blocks, conditions, and sub-expressions, along with bytecode offset boundaries (`fromOffset`, `toOffset`) [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:75-90]().

Key navigation and topology fields include:
- `next`: The primary sequential successor block.
- `branch`: The target block when a conditional branch succeeds or an alternate path is taken.
- `condition`: Associated condition block or expression evaluating the branch.
- `sub1`, `sub2`: Sub-components used in ternary operators or complex nested constructs.
- `exceptionHandlers`: Exception handlers covering this block [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:87]().
- `switchCases`: Case branches if the block represents a switch [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:88]().
- `predecessors`: A `HashSet` tracking incoming edges to the block for graph traversal and structural analysis [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:89]().

```mermaid
graph TD
    subgraph "ControlFlowGraph Space"
        BB1["BasicBlock (TYPE_STATEMENTS)"]
        BB2["BasicBlock (TYPE_IF)"]
        BB3["BasicBlock (TYPE_GOTO)"]
        BB4["BasicBlock (TYPE_RETURN)"]
        
        BB1 -->|"next"| BB2
        BB2 -->|"branch"| BB3
        BB2 -->|"next"| BB4
        BB3 -->|"predecessors"| BB2
    end
```
Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java`

---

## 3. Loop Model

The `Loop` class encapsulates structured loop constructs identified during CFG reduction [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java:13-17](). It tracks the loop's entry point, constituent basic blocks, and exit target:

- `start`: The header `BasicBlock` where the loop begins [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java:14]().
- `members`: A `HashSet<BasicBlock>` containing all blocks that belong to the loop body [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java:15]().
- `end`: The exit `BasicBlock` following loop termination [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java:16]().

The class implements standard `equals`, `hashCode`, and `toString` methods to support identification and manipulation in reduction passes [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java:44-78]().

```mermaid
graph TD
    subgraph "Loop Model Space"
        LP["Loop"]
        START["BasicBlock start"]
        MEMS["HashSet members"]
        END["BasicBlock end"]
        
        LP -->|"getStart"| START
        LP -->|"getMembers"| MEMS
        LP -->|"getEnd"| END
    end
```
Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java`

---

## 4. WatchDog Cycle Detection

Because control flow graphs derived from arbitrary bytecode can contain complex cycles, jumps, or malformed structures, `WatchDog` provides cycle detection during graph traversals and reductions [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java] [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java:14-31]().

`WatchDog` maintains a set of visited directed `Link` objects, where each link pairs a parent block index with a child block index [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java:15-40]().

- `check(BasicBlock parent, BasicBlock child)`: Verifies if the transition from `parent` to `child` has already been traversed. If the child is not part of `GROUP_END` and the link already exists in the tracking set, a `RuntimeException` is thrown to halt infinite recursion [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java:21-31]().
- `clear()`: Resets the watchdog state between independent analysis passes [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java:17-19]().

```mermaid
graph TD
    subgraph "WatchDog Verification Flow"
        WD["WatchDog.check(parent, child)"]
        MATCH["child.matchType(GROUP_END)?"]
        EXISTS{"Link already in links?"}
        ERR["Throw RuntimeException"]
        ADD["Add Link to HashSet"]
        
        WD --> MATCH
        MATCH -->|"Yes"| END([Pass])
        MATCH -->|"No"| EXISTS
        EXISTS -->|"Yes"| ERR
        EXISTS -->|"No"| ADD
    end
```
Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java`

---

