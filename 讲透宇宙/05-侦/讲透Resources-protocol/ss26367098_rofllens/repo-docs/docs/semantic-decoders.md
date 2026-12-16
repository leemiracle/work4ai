# Semantic decoders

Semantic decoders are optional, profile-bound, and read-only. A complete
profile identifies one exact client version, network protocol digest, and
`League of Legends.exe` SHA-256. The runtime also verifies every PE section hash
and RVA before executing a decoder offline in Unicorn.

The confidence contract is part of the public interface:

- `verified`: repeatable structure and field meaning with independent evidence.
- `candidate`: stable structure with at least one unresolved game-level role.
- `unknown`: no compatible decoder or a decoder failure; raw transport survives.

The current profile targets `16.14.794.5912`. Verified families include player
identity attribution, animations, named channels, movement paths, object/ward
spawns, ward lifecycle, spell casts, champion deaths, missile trajectories,
temporary object lifecycles, force-create missile packets, player gold deltas,
Buff removal, and stat formula outputs.

`0x0214` has verified perk, inventory-mask, and rune-state subrecords inside a
broader candidate event. `UnitApplyDamage`, position vectors, routing classes,
Buff add/update packets, item-group keyframes, periodic grids, and lifecycle
branch markers retain candidate labels where the evidence stops.

Run `rofllens capabilities --json` for the versioned source of truth. The full
packet-by-packet evidence is retained in
[research-notes.zh-CN.md](research-notes.zh-CN.md).
