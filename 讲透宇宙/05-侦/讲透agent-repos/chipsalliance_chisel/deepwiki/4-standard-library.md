<!-- source: DeepWiki mcp.deepwiki.com · repo chipsalliance/chisel · page 4 Standard Library · fetched 2026-11-19 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/chisel3/util/Arbiter.scala](src/main/scala/chisel3/util/Arbiter.scala)
- [src/main/scala/chisel3/util/Decoupled.scala](src/main/scala/chisel3/util/Decoupled.scala)
- [src/main/scala/chisel3/util/Valid.scala](src/main/scala/chisel3/util/Valid.scala)

</details>



The Chisel Standard Library (`chisel3.util` package) provides reusable hardware components, communication interfaces, and utility functions that extend the core language with common design patterns. These components abstract frequent hardware idioms such as ready-valid handshaking, arbitration, queuing, and arithmetic utilities, enabling designers to compose complex systems from well-tested building blocks.

This page provides an overview of the standard library's organization and core abstractions. For detailed documentation on specific components, see:
- [Decoupled Interfaces](#4.1) for ready-valid communication protocols
- [Arbiters](#4.2) for multiplexing and priority selection
- [Queues and FIFOs](#4.3) for buffering and flow control
- [Counters and Utilities](#4.4) for common hardware primitives

Advanced features such as cross-module wiring and debug observability are covered in [Advanced Features](#5).

## Package Organization

The standard library is organized into several functional categories within the `chisel3.util` package:

| Category | Components | Purpose |
|----------|-----------|---------|
| **Communication Interfaces** | `Valid`, `DecoupledIO`, `IrrevocableIO`, `ReadyValidIO` | Producer-consumer communication protocols |
| **Arbitration** | `Arbiter`, `RRArbiter`, `LockingArbiter`, `LockingRRArbiter` | Multiplexing multiple producers to single consumer |
| **Queues** | `Queue` | FIFO buffering with backpressure |
| **Generators** | `Counter`, `LFSR`, `SRAM` | Stateful hardware primitives |
| **Multiplexing** | `Mux1H`, `PriorityMux`, `MuxCase`, `MuxLookup` | Selection and routing |
| **Arithmetic** | `PopCount`, `log2Ceil`, `log2Floor`, `log2Up`, `isPow2` | Bit manipulation and width computation |
| **Pattern Matching** | `BitPat`, `switch`, `is` | Decoder and case statement utilities |
| **Reflection** | `DataMirror`, `BoringUtils` | Design introspection and cross-module wiring |

Sources: [src/main/scala/chisel3/util/Decoupled.scala:1-82](), [src/main/scala/chisel3/util/Valid.scala:1-99](), [src/main/scala/chisel3/util/Arbiter.scala:1-172]()

## Communication Interface Hierarchy

The standard library defines a family of communication interfaces with progressively stronger semantics:

```mermaid
graph TB
    subgraph "Communication Protocols"
        Valid["Valid[T]<br/>src/main/scala/chisel3/util/Valid.scala"]
        ReadyValid["ReadyValidIO[T]<br/>Base trait"]
        Decoupled["DecoupledIO[T]<br/>src/main/scala/chisel3/util/Decoupled.scala"]
        Irrevocable["IrrevocableIO[T]<br/>No retraction"]
    end
    
    subgraph "Bundle Fields"
        ValidBits["valid: Bool<br/>bits: T"]
        ReadyValidBits["ready: Bool<br/>valid: Bool<br/>bits: T"]
    end
    
    subgraph "Factory Methods"
        ValidApply["Valid.apply[T](gen: T)"]
        DecoupledApply["Decoupled.apply[T](gen: T)"]
        EnqIO["EnqIO.apply[T](gen: T)"]
        DeqIO["DeqIO.apply[T](gen: T)"]
    end
    
    subgraph "Semantics"
        NoBackpressure["Producer-driven<br/>No consumer backpressure"]
        Backpressure["Consumer backpressure<br/>Data valid until consumed"]
        NoRetract["Valid cannot be retracted<br/>Once asserted, must complete"]
    end
    
    Valid --> ValidBits
    ReadyValid --> ReadyValidBits
    Decoupled --> ReadyValid
    Irrevocable --> Decoupled
    
    ValidApply --> Valid
    DecoupledApply --> Decoupled
    EnqIO --> Decoupled
    DeqIO --> Decoupled
    
    Valid --> NoBackpressure
    Decoupled --> Backpressure
    Irrevocable --> NoRetract
```

Sources: [src/main/scala/chisel3/util/Valid.scala:24-57](), [src/main/scala/chisel3/util/Decoupled.scala:19-67]()

### Valid Interface

`Valid[T]` is the simplest communication interface, consisting of a `valid` bit and a `bits` field containing payload data. The producer asserts `valid` when data is available, but there is no mechanism for the consumer to apply backpressure.

**Key Methods:**
- `fire: Bool` - returns `valid`, indicating data is present
- `map[B](f: T => B): Valid[B]` - transforms the payload type

**Example Structure:**
```
class Valid[T] extends Bundle {
  val valid = Output(Bool())
  val bits = Output(gen)
}
```

Sources: [src/main/scala/chisel3/util/Valid.scala:24-57]()

### DecoupledIO Interface

`DecoupledIO[T]` extends `ReadyValidIO[T]` with ready-valid handshaking semantics. It adds a `ready` signal from consumer to producer, enabling backpressure. The transaction completes when both `valid` and `ready` are asserted simultaneously.

**Key Methods:**
- `fire: Bool` - returns `ready && valid`, indicating transaction completion
- `map[B](f: T => B): DecoupledIO[B]` - transforms the payload while preserving handshaking

**Factory Aliases:**
- `EnqIO.apply[T](gen: T)` - producer side (outputs valid/bits, inputs ready)
- `DeqIO.apply[T](gen: T)` - consumer side (flipped, outputs ready, inputs valid/bits)

Sources: [src/main/scala/chisel3/util/Decoupled.scala:19-81]()

### IrrevocableIO Interface

`IrrevocableIO[T]` imposes the additional constraint that once `valid` is asserted, it must remain asserted with the same `bits` value until `ready` is asserted. This guarantees forward progress and prevents producer-side retraction.

**Conversion:**
The `Decoupled.apply(irr: IrrevocableIO[T])` method safely downcasts an `IrrevocableIO` to `DecoupledIO` on the producer side, dropping the irrevocability guarantee but maintaining functional correctness.

Sources: [src/main/scala/chisel3/util/Decoupled.scala:56-66]()

## Arbitration Architecture

Arbiters multiplex multiple `DecoupledIO` producers onto a single `DecoupledIO` consumer, implementing various priority and fairness policies:

```mermaid
graph TB
    subgraph "Arbiter Types"
        Arbiter["Arbiter[T]<br/>Fixed priority"]
        RRArbiter["RRArbiter[T]<br/>Round-robin"]
        LockingArbiter["LockingArbiter[T]<br/>Multi-cycle grants"]
        LockingRRArbiter["LockingRRArbiter[T]<br/>Multi-cycle RR"]
    end
    
    subgraph "ArbiterIO Bundle"
        ArbiterIn["io.in: Vec[n, Flipped(Decoupled[T])]"]
        ArbiterOut["io.out: Decoupled[T]"]
        ArbiterChosen["io.chosen: UInt<br/>Selected input index"]
    end
    
    subgraph "Control Logic"
        ArbiterCtrl["ArbiterCtrl.apply(request: Seq[Bool])<br/>Priority chain generator"]
        GrantLogic["Grant signals:<br/>in[i].ready := grant[i] && out.ready"]
        ChoiceLogic["Choice logic:<br/>Selects io.out.bits and io.chosen"]
    end
    
    subgraph "Locking Extensions"
        LockCounter["lockCount: Counter(count)<br/>Tracks remaining locked cycles"]
        LockIdx["lockIdx: Reg[UInt]<br/>Locked input index"]
        LockCondition["wantsLock: Option[T => Bool]<br/>Conditional locking"]
    end
    
    Arbiter --> ArbiterIO
    RRArbiter --> ArbiterIO
    LockingArbiter --> ArbiterIO
    LockingRRArbiter --> ArbiterIO
    
    ArbiterIO --> ArbiterIn
    ArbiterIO --> ArbiterOut
    ArbiterIO --> ArbiterChosen
    
    Arbiter --> ArbiterCtrl
    RRArbiter --> ArbiterCtrl
    
    ArbiterCtrl --> GrantLogic
    GrantLogic --> ChoiceLogic
    
    LockingArbiter --> LockCounter
    LockingArbiter --> LockIdx
    LockingArbiter --> LockCondition
    LockingRRArbiter --> LockCounter
    LockingRRArbiter --> LockIdx
```

Sources: [src/main/scala/chisel3/util/Arbiter.scala:1-172]()

### ArbiterIO Bundle

All arbiter modules use the `ArbiterIO[T]` bundle interface, which provides:

| Port | Direction | Width | Description |
|------|-----------|-------|-------------|
| `io.in` | `Vec[n, Flipped(Decoupled[T])]` | n producers | Input requests from producers |
| `io.out` | `Decoupled[T]` | 1 consumer | Arbitrated output to consumer |
| `io.chosen` | `Output(UInt)` | `log2Ceil(n)` | Index of selected producer |

The `io.chosen` signal indicates which input was granted access, valid when `io.out.fire` is true.

Sources: [src/main/scala/chisel3/util/Arbiter.scala:17-37]()

### Arbiter (Fixed Priority)

`Arbiter[T](gen: T, n: Int)` grants access to the lowest-indexed requesting producer. Higher-indexed producers are only granted if all lower-indexed producers have `valid` deasserted.

**Implementation Details:**
- Uses `ArbiterCtrl.apply(request: Seq[Bool])` to generate grant signals
- Priority chain: `grant[0] = request[0]`, `grant[i] = request[i] && !request[0] && ... && !request[i-1]`
- Selection logic iterates from `n-1` downto `0`, overwriting with lower indices when valid

Sources: [src/main/scala/chisel3/util/Arbiter.scala:41-47](), [src/main/scala/chisel3/util/Arbiter.scala:149-171]()

### RRArbiter (Round-Robin)

`RRArbiter[T](gen: T, n: Int, initLastGrant: Boolean)` extends `LockingRRArbiter` with `count=1` to implement fair round-robin arbitration. It maintains a `lastGrant` register to track the previous winner and prioritizes producers in circular order.

**Implementation Details:**
- `lastGrant` register stores the last granted input index
- `grantMask`: boolean array indicating which inputs are "after" `lastGrant` in circular order
- `validMask`: ANDs each input's `valid` with its `grantMask` position
- Prioritizes masked requests first, falls back to unmasked requests if none

Sources: [src/main/scala/chisel3/util/Arbiter.scala:78-103](), [src/main/scala/chisel3/util/Arbiter.scala:127-134]()

### LockingArbiter and LockingRRArbiter

These variants extend basic arbiters with multi-cycle locking. When a transaction begins, the arbiter locks to that producer for `count` cycles, preventing other producers from interrupting.

**Parameters:**
- `count: Int` - number of consecutive cycles to lock a grant
- `needsLock: Option[T => Bool]` - optional function to conditionally enable locking based on payload

**Locking Mechanism:**
- `lockCount: Counter(count)` tracks remaining locked cycles
- `lockIdx: Reg[UInt]` stores the locked input index
- When `io.out.fire && wantsLock`, sets `lockIdx := io.chosen` and increments `lockCount`
- While `locked`, forces `io.chosen := lockIdx` and gates all other inputs' `ready` signals

Sources: [src/main/scala/chisel3/util/Arbiter.scala:49-76](), [src/main/scala/chisel3/util/Arbiter.scala:105-112]()

## Type Transformation and Mapping

Both `Valid` and `DecoupledIO` provide `map` methods for transforming payload types while preserving interface semantics:

```mermaid
graph LR
    subgraph "map Method Pattern"
        Input["Original Interface<br/>Valid[A] or Decoupled[A]"]
        Transform["User Function<br/>f: A => B"]
        Output["Transformed Interface<br/>Valid[B] or Decoupled[B]"]
        Wire["Wire(...)<br/>Creates new interface"]
        Connect["Connections<br/>valid/ready preserved"]
    end
    
    Input --> Transform
    Transform --> Wire
    Wire --> Output
    Wire --> Connect
    
    subgraph "Valid.map Implementation"
        ValidMap1["_map_bits = f(bits)"]
        ValidMap2["_map = Wire(Valid(chiselTypeOf(_map_bits)))"]
        ValidMap3["_map.bits := _map_bits"]
        ValidMap4["_map.valid := valid"]
        ValidMap5["_map.readOnly"]
    end
    
    subgraph "DecoupledIO.map Implementation"
        DecMap1["_map_bits = f(bits)"]
        DecMap2["_map = Wire(Decoupled(chiselTypeOf(_map_bits)))"]
        DecMap3["_map.bits := _map_bits"]
        DecMap4["_map.valid := valid"]
        DecMap5["ready := _map.ready"]
    end
```

**Valid.map:**
```
def map[B <: Data](f: T => B): Valid[B] = {
  val _map_bits = f(bits)
  val _map = Wire(Valid(chiselTypeOf(_map_bits)))
  _map.bits := _map_bits
  _map.valid := valid
  _map.readOnly
}
```

**DecoupledIO.map:**
```
def map[B <: Data](f: T => B): DecoupledIO[B] = {
  val _map_bits = f(bits)
  val _map = Wire(Decoupled(chiselTypeOf(_map_bits)))
  _map.bits := _map_bits
  _map.valid := valid
  ready := _map.ready
  _map
}
```

The key difference is that `DecoupledIO.map` propagates `ready` backpressure from the mapped interface to the original, while `Valid.map` has no backpressure path.

Sources: [src/main/scala/chisel3/util/Valid.scala:46-56](), [src/main/scala/chisel3/util/Decoupled.scala:26-33]()

## Naming Conventions

The standard library follows consistent naming patterns to generate readable Verilog identifiers:

**Module Naming:**
Arbiter modules override `desiredName` to include type and width information:
- `Arbiter[UInt(8.W), 4]` → `"Arbiter4_UInt8"`
- `RRArbiter[Bool, 2]` → `"RRArbiter2_Bool"`

**Bundle Naming:**
`Valid` overrides `typeName` to embed the payload type:
- `Valid(UInt(4.W))` → `"Valid_UInt4"`

This ensures generated Verilog module and type names are descriptive and avoid collisions.

Sources: [src/main/scala/chisel3/util/Valid.scala:44](), [src/main/scala/chisel3/util/Arbiter.scala:133](), [src/main/scala/chisel3/util/Arbiter.scala:154]()

## Usage Patterns

### Producer-Consumer Communication

```
// Producer with backpressure
val producer = Wire(Decoupled(UInt(8.W)))
producer.valid := someCondition
producer.bits := someData
val canSend = producer.ready

// Consumer with backpressure
val consumer = Wire(Flipped(Decoupled(UInt(8.W))))
consumer.ready := canReceive
val hasData = consumer.valid
val receivedData = consumer.bits
val transactionOccurred = consumer.fire
```

### Multiplexing with Arbiters

```
val arb = Module(new RRArbiter(UInt(8.W), 3))
arb.io.in(0) <> producer0
arb.io.in(1) <> producer1
arb.io.in(2) <> producer2
consumer <> arb.io.out

// Monitor which producer won
val winner = arb.io.chosen
```

### Fire-and-Forget Communication

```
// Producer without backpressure
val valid_out = Wire(Valid(UInt(8.W)))
valid_out.valid := dataReady
valid_out.bits := data
// No ready signal to check
```

Sources: [src/main/scala/chisel3/util/Decoupled.scala:1-82](), [src/main/scala/chisel3/util/Arbiter.scala:120-126](), [src/main/scala/chisel3/util/Valid.scala:24-57]()

## Relationship to Core Language

The standard library builds upon core Chisel primitives:

| Standard Library Component | Core Language Dependencies |
|---------------------------|----------------------------|
| `Valid`, `DecoupledIO` | `Bundle`, `Bool`, `Output`, `Input` |
| `Arbiter`, `RRArbiter` | `Module`, `IO`, `Wire`, `Reg`, `Counter` |
| `ArbiterCtrl` | `Bool` sequence operations, `scanLeft` |
| `EnqIO`, `DeqIO` | `Flipped` |
| Payload transformation (`map`) | `Wire`, `chiselTypeOf`, `:=` operator |

All standard library components generate hardware during elaboration and convert to FIRRTL IR through the same pipeline as user-defined modules. They impose no special compilation requirements beyond the core language.

Sources: [src/main/scala/chisel3/util/Decoupled.scala:1-82](), [src/main/scala/chisel3/util/Valid.scala:1-99](), [src/main/scala/chisel3/util/Arbiter.scala:1-172]()

---

