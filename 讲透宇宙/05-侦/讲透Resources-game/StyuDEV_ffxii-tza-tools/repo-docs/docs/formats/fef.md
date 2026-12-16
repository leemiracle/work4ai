# `@FEF` — embedded effect image

**In plain words:** a small effect (light, sprites, sound) packed inside the model file, on gadgets and a few monsters. On PC the game loads a separate, already converted copy of it instead.

> Status: **container solved** — the payload is a complete embedded EFX
> effect container; its internals belong to the `.efx` format (a separate
> topic, not covered by this repository yet). How the PC build loads it is
> also solved (companion file, below).
>
> Validated on: 144/144 `@FEF` images of the model tree (size dword
> byte-exact); 149 carriers game-wide.

Present in **149/1066 `.cm`**, always as the **last chunk**. Distribution:
mostly *gadget* models (interactive objects/machinery), some monsters, one
NPC block, a few high-detail head parts and espers. Never present in any
`.ca`, and not in the playable characters' `.cm`.

## Payload

| Offset | Type | Description | Status |
|--------|------|-------------|--------|
| `0x30` | EFX image | a complete **`EFX0010` effect image** (`sub_count` = 1 embedded image). Its internal size dword at image `+0x0C` equals `chunk_size − 0x30` byte-exact on every `@FEF` game-wide | solved (container) |
| image `+0x10` | 12-byte records | section table `{u32 size; u16 0x100; u16 type; u32 id}`, registered into an effect context at bind time | solved (table) / not reversed (section internals, `.efx` topic) |

Worked example: the "empty" crystal gadgets `g0014`/`g0017`, whose `.cm` mesh
is a 2-4 vertex placeholder, carry the actual crystal in `@FEF` as model
elements plus embedded model resources, a light, sprites and a sound.

The earlier reading that `@FEF` "binds a BGM/ambient audio channel" is
withdrawn to **unverified**: nothing in the bind path is provably audio.

## How the PC build loads it: a pre-converted companion file

The PC does not convert the PS2-swizzled textures of this image at runtime.
It ships a converted copy as a separate archive file and the loader appends
it to the `.cm` in memory:

- The archive's file-size table sizes the `.cm` read buffer at
  `file_size + companion_size + 4` for exactly 144 `.cm` (the `@FEF`
  carriers of the model tree).
- After reading the `.cm`, the loader resolves
  `effect_finish/jp/chara/h<NNNN>.efx` from a table keyed by the model's
  letter and number, reads it whole at `buffer + file_size`, and stores
  `file_size` as a u32 in the **last 4 bytes** of the buffer. Measured live
  on `g0118.cm`: `0xC000` file + `h0121.efx` (`0x6700` bytes) + `u32 0xC000`.
- The companion is the same `EFX0010` image with its textures converted
  (format byte `0x81 → 0x01`, declared size doubled on both axes by the
  PSMT8-as-PSMCT32 rule); the `.cm`'s own `@FEF` stays untouched in the
  buffer. The effect binder receives the companion, not the chunk.
- 125 distinct companions serve the 144 models (`h0000` exists but is
  referenced by none). Shared images are listed once:

| Companion | `.cm` models |
|---|---|
| `h0001` | `m1232` |
| `h0002` | `m1064` |
| `h0003` | `m1006` |
| `h0004` | `m1109` |
| `h0005` | `m1158` |
| `h0006` | `m1148` |
| `h0007` | `m1217` |
| `h0008` | `m1071` |
| `h0009` | `m1111` |
| `h0010` | `m1112` |
| `h0011` | `m1113` |
| `h0012` | `m1160` |
| `h0013` | `m1161` |
| `h0014` | `m1162` |
| `h0015` | `m1163` |
| `h0016` | `m1164` |
| `h0017` | `m1165` |
| `h0018` | `m1166` |
| `h0019` | `m1167` |
| `h0020` | `m1168` |
| `h0021` | `m1169` |
| `h0022` | `m1170` |
| `h0023` | `m1171` |
| `h0024` | `m1039`, `m1040`, `m1098`, `m1258`, `m1259`, `m1260`, `m1261` |
| `h0025` | `m1043` |
| `h0026` | `m1132` |
| `h0027` | `m1044` |
| `h0028` | `m1133` |
| `h0029` | `m1049` |
| `h0030` | `m1050` |
| `h0031` | `g0018` |
| `h0032` | `m1101` |
| `h0033` | `m1189` |
| `h0034` | `m1212` |
| `h0035` | `g0014` |
| `h0036` | `g0017` |
| `h0037` | `g0037` |
| `h0038` | `m1209` |
| `h0039` | `m1210` |
| `h0040` | `m1211` |
| `h0041` | `m1213` |
| `h0042` | `m1214` |
| `h0043` | `m1089` |
| `h0044` | `m1120` |
| `h0045` | `n1097` |
| `h0046` | `n1108` |
| `h0047` | `n1180` |
| `h0048` | `n1181` |
| `h0049` | `n1098` |
| `h0050` | `m1218` |
| `h0051` | `m1220` |
| `h0052` | `m1185` |
| `h0053` | `m1186` |
| `h0054` | `m1216` |
| `h0055` | `m1108` |
| `h0056` | `n1178` |
| `h0057` | `n1179` |
| `h0058` | `m1219` |
| `h0059` | `n1177` |
| `h0060` | `n1182` |
| `h0061` | `n1183` |
| `h0062` | `n1119` |
| `h0063` | `n1128` |
| `h0064` | `n1121` |
| `h0065` | `n1129` |
| `h0066` | `m1221` |
| `h0067` | `n1038` |
| `h0068` | `n1184` |
| `h0069` | `m1121` |
| `h0070` | `n1096` |
| `h0071` | `m1069` |
| `h0072` | `n1159` |
| `h0073` | `m1208` |
| `h0074` | `s0002`, `s0019` |
| `h0075` | `s0010`, `s0026` |
| `h0076` | `s0012`, `s0028` |
| `h0077` | `s0006`, `s0023` |
| `h0078` | `s0007`, `s0024` |
| `h0079` | `s0011`, `s0027` |
| `h0080` | `s0009`, `s0025` |
| `h0081` | `s0013`, `s0029` |
| `h0082` | `s0005`, `s0022` |
| `h0083` | `s0004`, `s0021` |
| `h0084` | `s0014`, `s0030` |
| `h0085` | `s0003`, `s0020` |
| `h0086` | `s0015`, `s0031` |
| `h0087` | `m1097` |
| `h0088` | `m1199` |
| `h0089` | `m1143` |
| `h0090` | `m1268` |
| `h0091` | `m1114` |
| `h0092` | `m1115` |
| `h0093` | `m1027` |
| `h0094` | `m1086` |
| `h0095` | `m1053` |
| `h0096` | `m1087` |
| `h0097` | `m1203` |
| `h0098` | `m1204` |
| `h0099` | `m1205` |
| `h0100` | `m1172` |
| `h0101` | `m1262` |
| `h0102` | `m1141` |
| `h0103` | `m1263` |
| `h0104` | `m1264` |
| `h0105` | `m1096` |
| `h0106` | `m1266` |
| `h0107` | `m1267` |
| `h0108` | `n1094` |
| `h0109` | `n1186` |
| `h0110` | `n1187` |
| `h0111` | `n1188` |
| `h0112` | `n1095` |
| `h0113` | `n1189` |
| `h0114` | `n1190` |
| `h0115` | `m1102` |
| `h0116` | `m1134` |
| `h0117` | `n1105` |
| `h0118` | `n1172` |
| `h0119` | `g0042` |
| `h0120` | `g0058` |
| `h0121` | `g0118` |
| `h0122` | `g0072` |
| `h0123` | `m1178` |
| `h0124` | `m1279` |
| `h0125` | `g0122` |

Modding consequence: on PC, editing the `@FEF` chunk inside the `.cm` changes
nothing the effect binder sees — the companion `h<NNNN>.efx` is what gets
bound. Editing the effect of such a model means shipping the companion file.

## Myth-busting (in-game verified)

`@FEF` was once suspected of causing model-swap crashes. That was wrong:
stripping it changes nothing about the crash, which is the `@FOR`×`@FDM`
cross-model mismatch ([`fdm.md`](fdm.md)). Stripping `@FEF` from a
character-slot model is harmless, but it is a cleanup, not a fix.

## Practical guidance

- Copy verbatim when rebuilding a `.cm`, keep it last.
- The embedded image is a standalone `.efx`: an `.efx` tool can read the
  payload directly once that format is published.
