# RoflLens

[简体中文](README.zh-CN.md)

RoflLens is a read-only Python library and command-line toolkit for League of
Legends `.rofl` replay files. It parses the ROFL v2 container and network
transport without starting or modifying the League client. Patch-bound semantic
decoders are isolated behind an exact client version, protocol digest, and
executable SHA-256 check.

RoflLens never turns an unverified guess into a confirmed game event. Unknown
opcodes and fields retain their transport values and can be exported for later
research.

## Install

RoflLens supports Python 3.11 through 3.13.

```bash
python -m pip install .
```

Install the optional semantic and reverse-engineering dependencies only when
you need patch-specific decoding:

```bash
python -m pip install ".[semantic]"
```

## Five-minute start

```bash
rofllens inspect replay.rofl --verify
rofllens histogram replay.rofl
rofllens export-blocks replay.rofl --output blocks.jsonl
rofllens export-blocks replay.rofl --output blocks-with-payload.jsonl --include-payload
rofllens capabilities
rofllens capabilities --json
```

Filter large exports before payload bytes are copied:

```bash
rofllens export-blocks replay.rofl --output movement.jsonl \
  --streams gameChunk --opcodes 0x022c --limit 100
```

All JSON and JSONL output uses `schemaVersion: 1`. File exports are written to a
temporary `.part` file, flushed, and atomically renamed only after completion.

## Python API

```python
from rofllens import ReplayReader

with ReplayReader.open("replay.rofl") as replay:
    print(replay.summary(verify=True).as_dict())
    for block in replay.iter_blocks(
        streams={"gameChunk"},
        opcodes={0x022C},
        include_payload=False,
    ):
        print(block.timestamp, block.packet_id, block.param)
```

The default iterator exposes metadata without copying payload bytes. Request
raw payloads explicitly with `include_payload=True`.

## Capabilities

`verified` means the structure or semantic fields have repeatable evidence.
`candidate` means the structure is stable but at least one business meaning is
unresolved. `unknown` means no semantic label is claimed.

<!-- capabilities:start -->
| Status | Support | Opcodes | Capability |
| --- | --- | --- | --- |
| verified | rofl-v2 | - | ROFL v2 container: Header, signature and metadata boundaries, raw/Zstandard chunks, and streams. |
| verified | rofl-v2 | - | Network block framing: Absolute/relative timestamps, reused opcodes, param deltas, and u8/u32 payload lengths. |
| verified | rofl-v2 | - | Participant metadata: Riot ID, PUUID, summoner ID, champion, team, position, and end-of-game statistics. |
| verified | 16.14.794.5912 | `0x0023`, `0x0193`, `0x03a0` | Animation state: Entity, animation name, state code, and preserved raw rate. |
| verified | 16.14.794.5912 | `0x015c` | Named channel state: Recall, teleport, and named channel start/end markers. |
| verified | 16.14.794.5912 | `0x022c` | Movement path: Entity ID, speed, all waypoints, and player-entity classification. |
| verified | 16.14.794.5912 | `0x0226` | Object and ward spawn: Object/owner IDs, names, coordinates, and verified ward classifications. |
| verified | 16.14.794.5912 | `0x00c5` | Spell cast: Caster and chain owner, spell hashes/slot/level, targets, timing, cooldown, and cost; unresolved vectors remain candidates. |
| verified | 16.14.794.5912 | `0x036f` | Champion death: Killer, victim, victim champion name, and context entities. |
| verified | 16.14.794.5912 | `0x02ef` | Missile trajectory: Missile/source/owner IDs, hashes, speed, time, and 3D geometry. |
| verified | 16.14.794.5912 | `0x03c3`, `0x019b` | Object lifecycle: Temporary network object start/end boundaries. |
| verified | 16.14.794.5912 | `0x035d` | Force-create missile: Verified force-create missile transport fields. |
| verified | 16.14.794.5912 | `0x0048` | Player gold delta: Signed gold changes for player object IDs. |
| verified | 16.14.794.5912 | `0x018e` | Buff removal: Subject, slot, and verified Buff remove fields. |
| verified | 16.14.794.5912 | `0x006d` | Stat formula output: Profile-bound object stat/formula output records. |
| candidate | 16.14.794.5912 | `0x0214` | Perk, inventory, and rune state batch: Verified subrecords coexist with unresolved type-specific semantics. |
| candidate | 16.14.794.5912 | `0x0278` | UnitApplyDamage: Core amount/source/target fields are recovered; owner attribution and enums remain unresolved. |
| candidate | 16.14.794.5912 | `0x0357` | Object position vector: Object IDs and 3D vectors without an unverified hit/target label. |
| candidate | 16.14.794.5912 | `0x0318`, `0x0035` | Team, visibility, and routing candidates: Player mappings validate, while non-player routing semantics remain unresolved. |
| candidate | 16.14.794.5912 | `0x0399`, `0x015f`, `0x0103` | Buff add/update candidates: Core slot/count/hash/time fields are preserved without overstating branch semantics. |
| candidate | 16.14.794.5912 | `0x00f6`, `0x01eb`, `0x0314`, `0x02ab` | Periodic grid, item group, flag/value, and lifecycle markers: Stable structures whose game-level roles are not yet proven. |
| unknown | rofl-v2 | - | Unresolved gameplay semantics: Healing, shields, full damage attribution, purchases, experience, full Buff branches, and map objectives. |
<!-- capabilities:end -->

The authoritative machine-readable list is `rofllens capabilities --json`.
Detailed field evidence and unresolved boundaries are documented in
[Semantic decoders](docs/semantic-decoders.md) and the
[full Chinese research notes](docs/research-notes.zh-CN.md).

## Semantic profiles

The bundled `16.14.794.5912` profile contains derived configuration, RVAs, and
hashes only. It does not contain Riot executable code or extracted PE sections.
To run its semantic decoders, provide your own exact matching
`League of Legends.exe`:

```powershell
rofllens export-spells replay.rofl `
  --output spells.jsonl --players-only --qwer-only `
  --semantic-profile "path\to\profile.json" `
  --client-exe "path\to\League of Legends.exe"
```

At runtime RoflLens verifies the executable SHA-256, extracts the required PE
sections in memory, and verifies each section hash and RVA. A version, protocol,
or hash mismatch produces transport-only output or a fixed mismatch error; the
old decoder is never applied silently.

`profile-skeleton` can create a local research profile for another client. Its
extracted sections remain in the user's local profile directory and are ignored
by Git:

```powershell
rofllens profile-skeleton "path\to\League of Legends.exe" `
  --client-version 16.14.794.5912 `
  --protocol-digest 509c49fd988fca11
```

## Sample replays

Five unmodified `16.14.794.5912` KR replay files are attached to the
[`v0.1.0` release](https://github.com/ss26367098/rofllens/releases/tag/v0.1.0),
along with `samples-manifest.json`. They are not stored in Git.

The files contain Riot IDs, PUUIDs, summoner IDs, and match data for 50 real
players. Read [SAMPLE_DATA_NOTICE.md](SAMPLE_DATA_NOTICE.md) before downloading
or redistributing them.

## Development

```bash
python -m unittest discover -s tests -v
python tools/render_capabilities.py --check
python -m build
```

Research utilities live under `tools/`. Contributions must keep verified,
candidate, and unknown data separate; see [CONTRIBUTING.md](CONTRIBUTING.md).

## Legal

RoflLens is an independent, unofficial project and is not endorsed by Riot
Games. League of Legends and Riot Games are trademarks of Riot Games, Inc. The
MIT license covers RoflLens code and documentation, not Riot software, replay
content, trademarks, Data Dragon assets, or extracted client sections. See
[NOTICE.md](NOTICE.md).
