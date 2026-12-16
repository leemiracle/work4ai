# ROFL v2 解析器技术说明

本文记录当前解析器已经确认的格式、语义逆向思路、验证证据和安全边界。它既是维护文档，
也是后续继续研究伤害、技能、Buff 等 packet 时的操作手册。

## 1. 目标与可信度分层

解析器把结果分成三个层级：

1. `decoded`：结构和字段已在完全匹配的客户端二进制上离线解码，并经过多场回放验证。
2. `candidate`：有 opcode 或结构证据，但字段含义尚未达到验证门槛。
3. `unknown`：只保留 transport 元信息和可选原始 payload，不赋予业务名称。

核心原则是：容器能打开不代表 packet 语义已知；一次成功解码也不代表字段含义已确认。
客户端更新后，只要 SHA-256、协议 digest 或完整版本任一不匹配，语义层就降级为
transport-only。

当前状态：

| 层级 | 状态 | 范围 |
| --- | --- | --- |
| ROFL v2 容器 | 已完成 | header、chunk、signature/metadata 边界、Zstandard |
| 网络 framing | 已完成 | 时间、长度、opcode 复用、param 增量、payload |
| metadata | 已完成 | 比赛长度、chunk/keyframe ID、10 名玩家结算数据 |
| 动画状态 | 16.14 已验证 | `0x0023`、`0x0193`、`0x03a0` |
| 命名通道状态 | 16.14 已验证 | `0x015c` |
| 英雄死亡 | 16.14 已验证 | `0x036f`，击杀者、受害者、名称和上下文实体 |
| Missile 轨迹 | 16.14 已验证 | `0x02ef`，来源/owner、hash、速度、位置、方向和对象 ID |
| 对象生命周期边界 | 16.14 已验证 | `0x03c3` start、`0x019b` end，可与 missile ID 关联 |
| 对象/坐标 vector | 16.14 结构候选 | `0x0357`，可恢复 1–4 条对象 ID 和 3D 坐标，业务角色未确认 |
| 对象阵营/可见性类别 | 16.14 结构候选 | `0x0318`，玩家值可映射 TEAM，非玩家对象角色未确认 |
| 对象复制/路由队伍类别 | 16.14 结构候选 | `0x0035`，与 `0x0318` 共用 decoder，高频重复组的精确职责未确认 |
| 强制创建飞弹 | 16.14 已验证 | `0x035d`，RTTI/注册表确认 `PKT_S2C_ForceCreateMissile_s`；payload 为 missile object ID，外层 source/owner/routing 角色仍未决 |
| flag + value 结构 | 16.14 结构候选 | `0x0314`，恢复 1-bit flag 和 32-bit value/sentinel，业务角色未确认 |
| Buff 移除 | 16.14 已验证 | `0x018e`，RTTI/consumer 确认 `PKT_NPC_BuffRemove2_s`、名称 hash、slot 和可选 remove runtime |
| Buff 数量更新 | 16.14 核心字段候选 | `0x015f`，RTTI 确认 packet；consumer 确认 signed counter 和 slot，名称 hash 标签及 update flag 未完全确认 |
| Buff count 状态更新 | 16.14 核心字段候选 | `0x0103`，RTTI/consumer 确认 packet、对象查找、slot 和 count；两个 float 的分支语义未完全确认 |
| Buff 添加 | 16.14 核心字段候选 | `0x0399`，RTTI 确认 packet；subject、slot、type、count、hash、时间和 caster 已恢复，辅助 flag 未决 |
| 周期二维状态网格 | 16.14 结构候选 | `0x00f6`，每 tick 完整覆盖 2 × 6 cell；各维度业务含义未确认 |
| 玩家金币增量 | 16.14 已验证 | `0x0048`，signed 金币 delta、玩家对象 ID；与 50 名玩家 `GOLD_EARNED` 闭环 |
| 属性公式输出 | 16.14 已验证 | `0x006d`，客户端 RTTI/注册表确认包名；对象 ID、selector 和四项公式向量已解码，selector `3` 的具体属性名未确认 |
| 玩家物品组 keyframe | 16.14 结构候选 | `0x01eb`，366 个 FNV-1a item-group key 全匹配；运行时 byte 角色未完全确认 |
| 玩家符文槽状态 | 16.14 已验证/结构候选 | `0x0214` type 2 selector `0..5` 与同一玩家 metadata `PERK0..5` 的位置闭环；selector `63` 已收窄为玩家冠军/脚本专用槽候选，具体职责未决 |
| 玩家物品槽状态 | 16.14 已验证 | `0x0214` type 3，inventory slot `0..6/8` 与 implicit-true mask；各物品 index 含义未完全确认 |
| 玩家符文状态 | 16.14 已验证 | `0x0214` type 5，玩家、perk ID 和结算运行值已与 metadata/Data Dragon 闭环 |
| 对象生命周期分支 marker | 16.14 结构候选 | `0x02ab`，确认空 payload 和强 lifecycle 相关性，精确职责未确认 |
| 移动路径 | 16.14 已验证 | `0x022c` |
| 对象/眼位 | 16.14 已验证 | `0x0226` |
| 技能释放 | 16.14 核心字段已验证/位置候选 | `0x00c5`，施法者、owner、hash、slot/level、cast/missile ID、目标结构、时间和运行时 cooldown/cost；位置标签未决 |
| 逐次伤害 | 16.14 已验证/语义候选 | `0x0278` packet、damage type/amount、target/source 已确认；代理来源归属和部分枚举未决 |
| 其他战斗语义 | 未完成 | 技能命中结果、治疗、护盾语义、购买/出售等 |

## 2. 只读架构

```text
.rofl file
  -> ReplayReader / mmap
  -> 17-byte chunk headers
  -> raw or Zstandard chunk body
  -> marker-framed NetworkBlock stream
  -> opcode histogram / raw JSONL
  -> exact-hash semantic profile
  -> Unicorn offline decoder
  -> animation_state / channel_state / movement_paths / object_spawn
  -> champion_death / killer + victim + context entities
  -> missile_trajectory / source + hashes + geometry
  -> object_lifecycle_start / object_lifecycle_end
  -> spell_cast / caster + owner + hashes + slot + targets + timing
  -> SpellEventTracker / deduplication + participant attribution
  -> unit_apply_damage / damage type + amount + target/source
  -> opcode_0318_candidate / team-or-visibility category
  -> opcode_0035_candidate / replication team category
  -> force_create_missile / missile object ID
  -> opcode_0314_candidate / unresolved flag + value
  -> buff_remove / subject + name hash + slot + optional runtime
  -> buff_update_num_counter / subject + hash candidate + counter + slot
  -> buff_update_count / subject + related object + slot + count + raw timing fields
  -> buff_add / subject + type + slot + hashes + timing + caster
  -> gold_delta / signed amount + player object ID
  -> stat_formula_outputs / object ID + selector + four formula values
  -> opcode_01eb_candidate / player item-group keyframe record
  -> opcode_0357_candidate / object-id + 3D-coordinate vector
  -> opcode_02ab_candidate / empty lifecycle-branch marker
  -> VisionLifecycleTracker
  -> ward placed / removed / active / unmatched marker
```

解析器不会启动客户端、读取运行中进程内存、注入代码或修改 `.rofl`。Unicorn 只映射
缓存的客户端 section、私有输入区、私有 heap 和私有 stack。

## 3. ROFL v2 容器

### 3.1 Header

当前样本的固定开头：

| 偏移 | 类型 | 含义 |
| --- | --- | --- |
| `0x00` | 4 bytes | ASCII `RIOT` |
| `0x04` | u16 LE | format version，当前仅接受 `2` |
| `0x06` | u16 LE | protocol digest 的前 2 字节 |
| `0x08` | 6 bytes | protocol digest 的后 6 字节 |
| `0x0e` | u8 | 客户端版本字符串长度 |
| `0x0f` | ASCII | 完整客户端版本，例如 `16.14.794.5912` |

`protocolDigest` 是 `0x06` 的小端字节与 `0x08` 六字节拼接后的 16 位十六进制字符串。
语义 profile 使用完整客户端版本、protocol digest 和客户端 SHA-256 三重匹配。

### 3.2 文件尾和 metadata

文件尾布局：

```text
[header][chunks...][256-byte signature][metadata JSON][metadata length: u32 LE]
```

读取最后 4 字节得到 metadata 长度，再向前定位 metadata 和 256 字节 signature。任何边界
越过 header 或文件末尾都会返回稳定错误，不继续猜测。

metadata 中的 `statsJson` 本身是 JSON 字符串，解析后应为玩家对象数组。当前提取：

- `gameLength`
- `lastGameChunkId`
- `lastKeyFrameId`
- 参与者结算字段

完整巨大 `statsJson` 不会复制到每一个网络事件。

### 3.3 Chunk header

chunk header 为 17 字节，Python struct 为 `<IBIII`：

| 字段 | 大小 | 含义 |
| --- | --- | --- |
| `chunk_id` | 4 | chunk 编号 |
| `slot` | 1 | slot |
| `stream_raw` | 4 | 高 8 位为 stream ID |
| `uncompressed_size` | 4 | 解压后大小 |
| `compressed_size` | 4 | 存储压缩大小，0 表示 raw |

已知 stream：

| ID | 名称 |
| --- | --- |
| 1 | `gameChunk` |
| 2 | `keyframe` |
| 3 | `startKeyframe` |
| 4 | `startSentinel` |

未知 stream 仍保留数字 ID。压缩 chunk 用 Zstandard 解压，并强制验证实际大小与
`uncompressed_size` 完全一致。

## 4. 网络 block framing

每个 block 从 1 字节 marker 开始。当前已确认的位：

| marker bit | 置位 | 未置位 |
| --- | --- | --- |
| `0x80` | u8 相对时间，单位 1 ms | f32 绝对时间 |
| `0x10` | u8 payload 长度 | u32 payload 长度 |
| `0x40` | 复用上一个 packet ID | 读取 u16 packet ID |
| `0x20` | u8 param 增量 | 读取 u32 param |

输出 `NetworkBlock`：

```json
{
  "stream": "gameChunk",
  "chunkId": 4,
  "blockOffset": 1234,
  "timestamp": 30.0408,
  "packetId": 556,
  "param": 1073742438,
  "payloadLength": 13
}
```

负数、NaN 或 Infinity 时间戳会被拒绝。payload 只有在显式请求或语义解码需要时才复制；
opcode 过滤在 `bytes(payload)` 之前执行，避免研究单一 opcode 时复制整场数百万个 payload。

## 5. Profile 和离线模拟

profile 位于：

```text
%LOCALAPPDATA%\RoflLens\profiles\
  <client-version>-<sha256-prefix>\
    profile.json
    text.bin
    rdata.bin
    data.bin
```

profile 缓存 section 的 SHA-256。加载时还会验证：

- section 文件必须位于 profile 目录内，禁止 `..` 或绝对路径逃逸；
- section RVA 和长度不能超过 `SizeOfImage`；
- patch 和 stub RVA 必须落在客户端 image 内；
- decoder 的 entry/end RVA 必须是有效递增范围；
- decoder 输出指针只能落在私有模拟内存中；
- 客户端程序 SHA-256 必须与 profile 完全一致。

当前 `16.14.794.5912` 指纹：

```text
Protocol digest: 509c49fd988fca11
Client SHA-256:  34de26710352fcf4360b27691cecf77843a0ea338cd455be4fabb63fb467984f
Player ID start: 0x400000ae
```

模拟器使用四类最小 stub：

| 类型 | 当前 RVA | 用途 |
| --- | --- | --- |
| return true | `0x1232060` | 绕过依赖运行时状态的布尔检查 |
| packet allocator | `0x230c00` | 向私有 heap 分配 decoder payload |
| malloc | `0x1196540` | 替代客户端字符串分配器 |
| free | `0x1196570` | 私有 heap 的 no-op free |

这些 stub 不调用 Windows API，不访问 LoL 安装目录之外的文件，也不连接网络。

## 6. opcode 和 decoder 定位方法

当前采用的逆向流程：

1. 对多场回放建立按 stream 的 opcode 次数、时间范围和 payload 大小直方图。
2. 在客户端构造函数中搜索写入 u16 net ID 的结构。
3. 从构造函数解析具体 vtable，再读取 `vtable + 8` 指向的 decoder。
4. 用已知 movement 映射反向验证 `opcode -> constructor -> vtable -> decoder` 链路。
5. 用 PE exception/runtime function 表取得 decoder 的精确 entry/end RVA，避免把相邻函数当成
   decoder 的一部分。
6. 用旧版 decoder 的指令结构和输出字段作为线索，但不直接继承旧字段结论。
7. 在 Unicorn 中对真实 payload 离线执行，记录 output object 的每次内存写入和私有 heap。
8. 通过字符串、值域、玩家 ID 区间、地图坐标、时间关系和跨回放稳定性识别字段。
9. 至少多场同补丁验证成功后，才把 profile 状态从 `candidate` 提升为 `verified`。

研究时把三条证据链分开记录，不能互相替代：

| 证据链 | 要回答的问题 | 最低验证方式 |
| --- | --- | --- |
| transport | payload 是否被无损、稳定地还原 | wire decoder 与客户端 decoder 多样本逐字段对照，截断和越界必须失败 |
| packet identity | 这个 opcode 对应哪个客户端 packet | RTTI TypeDescriptor、dispatcher 注册链和 factory/constructor 至少形成可重复静态闭环 |
| field semantics | 每个字段在游戏逻辑中表示什么 | consumer 数据流、跨回放值域、对象/时间关系和 metadata 或目录数据的独立交叉验证 |

因此 packet identity 可以是 `verified`，而事件整体仍是 `candidate`。`0x0278` 就是这个边界的
典型例子：名字和核心伤害字段已经闭环，但 result/source 枚举标签与代理 owner 尚未闭环。

同一 decoder 可能服务多个 net ID，因此不能只靠函数地址给所有 opcode 相同语义。正式
profile 仍逐个登记已验证 opcode。

当前模拟器保留 `0x400` 字节 output object。这个容量不是随意放大：`0x02ef` 的 decoder
会写到 `output + 0x277`，旧的 `0x200` 窗口会静默丢失尾部轨迹状态。清零范围、写入 hook
和最终快照统一使用同一个 `OUTPUT_SIZE` 常量，并用实际 Unicorn 指令写入
`output + 0x278` 的回归测试覆盖边界。

还要特别区分“最后一次非 byte 写入”和“最终内存”。Riot 生成的 decoder 会先通过多次
u32 写入逐字节组装明文，再用 byte 写入覆盖为混淆表示。坐标、ID、hash 和 float 因此从
write trace 的最后一次非 byte 写入提取；直接读取最终 snapshot 会得到稳定但错误的密文。

## 7. 命名通道状态 `0x015c`

当前 profile：

```text
Opcode:                 0x015c / 348
Decoder entry RVA:      0xf0f6d0
Decoder end RVA:        0xf0fa7a
State byte:             output + 0x10, expected 0xc6
Internal name ptr/len:  output + 0x18 / 0x20
Display name ptr/len:   output + 0x28 / 0x30
End marker payload:     eb
Subject/entity ID:      NetworkBlock.param
```

长度大于 1 的开始包经客户端 decoder 还原两个字符串。当前五场样本出现：

| internal name | display name | 分类 |
| --- | --- | --- |
| `recall` | `Recall` | recall |
| `SuperRecall` | `Recall` | recall |
| `SummonerTeleport` | `Teleport` | teleport caster |
| `S12_SummonerTeleportUpgrade` | `Teleport` | teleport caster |
| `teleport_target` | `Teleport` | teleport target |
| `shenrtargettracker` | `Shen` | Shen R target |
| `shenrchannelmanager` | `Shen` | Shen R caster |

一字节 payload 在五场中全部为 `eb`，会输出 `action = "end_marker"`。它不包含状态名，
因此底层 decoder 不自行声称通道成功、取消或被打断；这些结论需要结合相同 subject ID、
持续时间和其他战斗事件进一步推导。

验证总量：五场 16.14 回放共有 850 个命名开始包，输出 state byte 全为 `c6`；806 个结束
marker 全为 `eb`；共 1,656 个事件，零解码错误。

## 8. 动画状态 `0x0023 / 0x0193 / 0x03a0`

三个 opcode 指向同一个 decoder 和同一种输出结构：

```text
Opcodes:               0x0023 / 0x0193 / 0x03a0
Decoder entry RVA:     0xf0cb30
Decoder end RVA:       0xf0d3e4
State byte:            output + 0x10, expected 0x99
Raw float:             output + 0x14, first non-byte write
Animation ptr/len:     output + 0x20 / 0x28
Subject/entity ID:     NetworkBlock.param
```

已解出的名称包括 `Spawn`、`Idle`、`Run`、`Death`、`Hit`、`Spell1-4`、`DashAttack`、
`JumpLong` 以及各英雄和野怪的专用动画名。三个 opcode 的分工在当前样本中表现为：

| opcode | 五场事件数 | 观察到的主要类型 |
| --- | ---: | --- |
| `0x0023` | 20,362 | 通用技能、命中、移动和状态动画 |
| `0x0193` | 50 | 十名英雄的 `Spawn` |
| `0x03a0` | 762 | `Trigger`、`Death` 和方向/阶段动画 |

五场共 21,174 条，state byte 全为 `0x99`，零解码错误。`output + 0x14` 的原始 float
只出现 `0.0`、`1.0`、`2.0`，形态类似动画速率，但没有足够证据证明其精确定义，所以字段
保守命名为 `rawRate`。同理，动画名 `Spell3` 不能直接等价为一次技能命中；伤害与命中仍需
独立 packet 证据。

## 9. 英雄死亡 `0x036f`

当前 profile：

```text
Opcode:                  0x036f / 879
Packet constructor:      0xe8c6e0 - 0xe8c890
Decoder:                 0xf06a80 - 0xf07441
Killer ID:               output + 0x14, last u32 write
Context vector:          output + 0x20 / 0x28
Victim record:           output + 0x38
Victim ID:               victim + 0x08, last u32 write
Victim name ptr/len:     victim + 0x20 / 0x28
Entity record size:      0x30
Nested detail size:      0x24
```

这个 packet 不能像前几个 decoder 一样从全零 output 开始运行。真实 packet 构造函数会先在
`output + 0x38` 构造一个嵌套战斗实体对象并写入 vtable；跳过构造函数时，decoder 尾部的
`call [rax + 8]` 会因该 vtable 为空而读取地址 `0x8`。模拟器现在支持 profile 指定
`constructorRva/constructorEndRva`，先完整执行精确哈希客户端的构造函数，再清空构造阶段
写入轨迹并执行 decoder。构造默认值不会污染 packet 字段的 write index。

正式事件输出：

```json
{
  "kind": "champion_death",
  "killerId": 1073742004,
  "killerIsPlayer": true,
  "victimId": 1073741999,
  "victimName": "LeeSin",
  "victimIsPlayer": true,
  "victimDetailRecordCount": 0,
  "contextEntities": [
    {
      "entityId": 1073742005,
      "name": "Sejuani",
      "detailRecordCount": 4,
      "isPlayer": true
    }
  ]
}
```

上下文 vector 中每个 `0x30` 字节实体记录已经稳定恢复 entity ID、名称和嵌套 detail 数量；
这些实体包含英雄、野怪和小兵，但它们在死亡结算中的精确角色尚未全部证明，所以字段保守
命名为 `contextEntities`，没有强行称为助攻者或伤害来源。四个已解密但尚未命名的顶层
`f32` 以 `unresolvedTopLevel.offset0x10/0x18/0x30/0x34` 输出，同时保留 `rawU32`，避免
把奖励金币、赏金或计时器等猜测写成正式语义。

五场交叉验证：

| Game ID | `0x036f` blocks | 有玩家 killer | `kills` 精确匹配 | `deaths` 精确匹配 | 解码错误 |
| --- | ---: | ---: | --- | --- | ---: |
| `KR_8306192899` | 71 | 61 | 是 | 是 | 0 |
| `KR_8301706226` | 72 | 72 | 是 | 是 | 0 |
| `KR_8301824424` | 45 | 45 | 是 | 是 | 0 |
| `KR_8306239966` | 84 | 84 | 是 | 是 | 0 |
| `KR_8305643709` | 34 | 34 | 是 | 是 | 0 |
| 合计 | 306 | 296 | 是 | 是 | 0 |

这里的“精确匹配”不是只比较总数：以 `playerIdStart + participant index` 建立玩家实体 ID，
逐玩家比较带玩家 killer 的事件数与 metadata `CHAMPIONS_KILLED`，再逐玩家比较这些事件的
victim 数与 `NUM_DEATHS`，五场全部相等。

`KR_8306192899` 的 Karthus 每次死亡还会在约 7 秒后出现一条相同 victim、
`killerId = 0` 的记录，共 10 条。它与 Karthus 死亡被动的时序一致，但底层事件不把它
强行标记为“被动结束”或新的击杀；它仍作为 `champion_death` 原样保留，且
`killerIsPlayer = false`。这也是事件命名为“死亡”而不是把每个 block 都称为“击杀”的原因。

## 10. Missile 轨迹 `0x02ef`

当前 profile：

```text
Opcode:                   0x02ef / 751
Packet constructor:       0xe7bf50 - 0xe7cc2b
Decoder:                  0x10aab10 - 0x10afba8
Speed:                    output + 0x48
Source position:          output + 0x68 / 0x6c / 0x70
Source object ID:         output + 0xa8
Auxiliary position:       output + 0xb0 / 0xb4 / 0xb8
Start position:           output + 0xc0 / 0xc4 / 0xc8
Owner ID:                 output + 0xd0
End position:             output + 0xd4 / 0xd8 / 0xdc
Missile name ELF hash:    output + 0xe4
Spell name ELF hash:      output + 0x11c
Source name ptr/len:      output + 0x128 / 0x130
Unresolved type hash:     output + 0x160
Missile ID:               output + 0x168
Companion object ID:      output + 0x1a0
Embedded timestamp:       output + 0x1b8
Direction:                output + 0x240 / 0x244 / 0x248
```

客户端构造函数必须先执行；它会初始化一个至少延伸到 `0x278` 的混淆对象。正式输出采用
`missile_trajectory`，而不是声称它已经造成命中或伤害：该 packet 描述 missile 的来源、
名称 hash、速度和几何轨迹，没有已确认的伤害值或目标英雄外键。

`missileNameHash` 和 `spellNameHash` 使用小写字符串的 32 位 ELF hash。用相同 16.14 版本
的 CommunityDragon bin 原始数据交叉验证，已直接还原出以下组合：

| missile hash 对应名称 | spell hash 对应名称 |
| --- | --- |
| `LucianRMissile` / `LucianRMissileOffhand` | `LucianR` |
| `LucianWMissile` | `LucianW` |
| `LucianPassiveShot` | `LucianPassiveAttack` |
| `PantheonQMissile` | `PantheonQ` |
| `CaitlynEMissile` | `CaitlynE` |
| `PoppyPassiveBounce` | `PoppyPassive` |
| `SejuaniRMissile` | `SejuaniR` |

在 `KR_8306239966` 的 2,588 条英雄来源记录中，单靠各英雄自己的 bin 文件即可还原
1,292 条 missile hash 和 1,575 条 spell hash。其余 hash 主要来自共享系统、装备、符文或
地图定义；解析器保留原始 u32，不依赖网络字典，也不会把未命中的 hash 伪造成名称。

几何字段的当前边界：

- `sourcePosition`、`startPosition` 和 `endPosition` 已跨场验证为有限 3D 地图坐标；
- `direction` 通常与 `startPosition - endPosition` 的归一化方向一致；
- 零长度/近零长度轨迹可能出现未归一化方向，例如 Sett 样本的 `y = 100.00013`，因此
  parser 只校验有限值和防御性上界，不强制单位长度；
- `auxiliaryPosition` 在部分 missile 中为零，在另一些记录中接近来源位置，精确职责尚未命名；
- 事件只有终点坐标，没有已经确认的目标实体 ID，不能据此声称“命中某英雄”。

五场交叉验证：

| Game ID | `0x02ef` blocks | 必需字段缺失 | 构造/解码错误 |
| --- | ---: | ---: | ---: |
| `KR_8306192899` | 4,587 | 0 | 0 |
| `KR_8301706226` | 6,335 | 0 | 0 |
| `KR_8301824424` | 3,510 | 0 | 0 |
| `KR_8306239966` | 2,672 | 0 | 0 |
| `KR_8305643709` | 2,416 | 0 | 0 |
| 合计 | 19,520 | 0 | 0 |

19,520 条记录中 `companionObjectId == missileId + 1` 全部成立，但 companion 的业务角色
尚未证明，所以它位于 `unresolvedTopLevel`。`KR_8306239966` 中 `0x03c3` 与 `0x02ef`
按时间和 block param 2,672/2,672 一一配对；同一 param 后续有 2,053 条已确认 object ID 的
`0x019b`，形成完整的 missile 生命周期证据。两个生命周期 opcode 现已正式解码，不能再把
它们仅描述为 transport 关联。

已覆盖的特殊分支：

- Pantheon 30 条和 Lee Sin 1 条代理对象记录中，包内 missile ID 不等于 block param；因此
  两者都保留，并输出 `blockParamMatchesMissileId=false`；
- Pantheon Q 的 37 条记录中 embedded timestamp 比 block 时间早约 0.267 秒，两个时间值
  分开输出；
- Akali 某些近瞬时 missile 的 speed 为 `99999`，且 spell hash 可为 `0`，两者均为合法值；
- source name 可以为空，原样输出空字符串；
- Aurora 样本存在同一时间、同一 ID、字段完全相同的重复 transport block，底层不会静默
  去重，避免破坏可复现性。

## 11. 对象生命周期 `0x03c3 / 0x019b`

这两个 packet 为临时网络对象提供可关联的生命周期边界：

```text
Start opcode:             0x03c3 / 963
Start constructor:        0xeabce0 - 0xeabd7c
Start decoder:            0x10f7ec0 - 0x10f82c9
Decoded object ID:        output + 0x10, last non-byte write
Unresolved byte:          output + 0x14, first byte write

End opcode:               0x019b / 411
End marker payload:       e8
End object ID:            NetworkBlock.param
```

`0x03c3` 的 3/4/5 字节 payload 会解出完整 object ID。block param 并不总等于这个 ID：
例如一个 start block 的 param 可以是 `0x400003cf`，decoder 输出 `0x400002cf`，后续
`0x019b` 正是以 `0x400002cf` 结束该对象。因此正式事件同时保留 transport param，语义层
输出 `objectId` 和 `blockParamMatchesObjectId`，不能用 param 替代 decoder 字段。

与 missile 的强关联证据：`KR_8306239966` 中 2,672 条 `0x02ef` 都在相同时间和 envelope
param 上存在 `0x03c3`；逐条执行 start decoder 后，2,672 个 `objectId` 与
`missile_trajectory.missileId` 全部一致，包括 31 个 envelope param 不一致的代理分支。
其中 2,053 个对象在随后观察到相同 ID 的 end marker，时长范围约 `0..2.278` 秒。缺少 end
不表示 decoder 失败，可能是对象活到回放边界或由尚未解析的其他路径结束。

五场 transport 总量：

| Game ID | lifecycle start | lifecycle end |
| --- | ---: | ---: |
| `KR_8306192899` | 19,844 | 18,315 |
| `KR_8301706226` | 24,954 | 24,412 |
| `KR_8301824424` | 16,084 | 15,270 |
| `KR_8306239966` | 23,311 | 22,481 |
| `KR_8305643709` | 13,676 | 13,304 |
| 合计 | 97,869 | 93,782 |

所有 93,782 个 end payload 都是 `e8`。五场分别对 start 的三种长度各执行 20 条客户端
decoder，共 300 条；另执行 100 条 end，零异常、零 object ID 错误。`output + 0x14` 在
3 字节结构中为 0，在 4/5 字节结构中为 6，其精确含义尚未证明，所以只放在
`unresolvedTopLevel.offset0x14`。

事件名刻意采用 `object_lifecycle_start/end`：它们不能单独证明对象何时进入视野、何时在
服务器销毁，也不代表 missile 命中。分析层可以按 `objectId` 将它们与
`missile_trajectory` 连接，并自行保留重复或未闭合记录。

## 12. 对象/坐标 vector 候选 `0x0357`

`0x0357` 已完成结构恢复，但尚未确认 gameplay 角色，因此有意输出
`decodeStatus = "candidate"`：

```text
Opcode:                    0x0357 / 855
Packet constructor:        0xe8d660 - 0xe8d69c
Decoder:                   0x10c7f30 - 0x10c8031
Vector pointer/count/cap:  output +0x18 / +0x20 / +0x24
Record size:               0x18
Record vtable:             0x141b07068
Object ID:                 record +0x08, last non-byte heap write
3D coordinates:            record +0x0c / +0x10 / +0x14
```

decoder 返回一个变长 vector。每条记录的最终 heap 内存已经被逐字节混淆覆盖，解析器必须
从 `heap_writes` 取相应偏移最后一次非 byte 写入；这与 missile 顶层字段的 output write
处理相同，但地址基准改为 vector pointer 对应的私有 heap 偏移。解析器还会验证 count 不
超过 capacity、vector 完整位于私有 heap、每条 vtable 与精确 profile 一致、对象 ID 非零，
且三个坐标都是有限值。任何条件失败都会回退为 `unknown` 并保留原 payload。

输出示例：

```json
{
  "decodeStatus": "candidate",
  "kind": "opcode_0357_candidate",
  "fields": {
    "candidateKind": "objectPositionVector",
    "blockParam": 1073751470,
    "recordCount": 2,
    "records": [
      {
        "objectId": 1073750753,
        "position": {"x": 3551.1816, "y": 52.4672, "z": 6477.625},
        "isPlayer": false
      }
    ],
    "semanticRole": "unresolved"
  }
}
```

验证口径：

| Game ID | transport blocks | 实际执行 decoder | 记录数分布 | 错误 |
| --- | ---: | ---: | --- | ---: |
| `KR_8306239966` | 1,007 | 1,007，全量 | 966 x 1；38 x 2；3 x 3 | 0 |
| `KR_8306192899` | 3,414 | 150，固定种子样本 | 117 x 1；28 x 2；3 x 3；2 x 4 | 0 |
| `KR_8301706226` | 4,790 | 150，固定种子样本 | 124 x 1；22 x 2；3 x 3；1 x 4 | 0 |
| `KR_8301824424` | 2,646 | 150，固定种子样本 | 131 x 1；17 x 2；2 x 3 | 0 |
| `KR_8305643709` | 1,270 | 150，固定种子样本 | 132 x 1；15 x 2；1 x 3；2 x 4 | 0 |

五场共有 13,127 个 transport block；目前真正执行过 1,607 个，不能写成“13,127 条全部
语义验证”。目标场中 678/1,007 个 block 可在此前找到相同 block param 的 missile，另有
329 个不能；记录对象既可能是玩家，也可能是其他对象，坐标也不总等于 missile 终点。
这些反例排除了“直接把它命名为 missile hit/target”的做法。当前只确认数据结构，不确认
vector 表示碰撞候选、目标、位置同步还是其他内部用途。

## 13. `UnitApplyDamage` 包 `0x0278`

`0x0278` 的 packet 身份已经由精确 16.14 客户端 RTTI 和注册链确认，不再只是“战斗数值
候选”。事件输出为 `kind = unit_apply_damage`。由于当前枚举标签、辅助 float 和代理来源归属
尚未全部闭环，事件整体仍保留 `decodeStatus = candidate`，不能直接当作最终结算统计。

静态证据链：

```text
RTTI TypeDescriptor:       0x1e6a7a0 -> PKT_UnitApplyDamage_s
_Target_type:              0x2c4c00
std::function vtable:      0x1a1e120
dispatcher registration:  0x258317 -> 0x6f78b0, opcode 0x0278
handler:                   0x29a630
factory branch:            0xee347e
packet constructor:        0xeaddf0 - 0xeae09d
packet vtable:             0x1b00768
decoder:                   0xf169f0 - 0xf18101
packet size:               0x34
```

handler `0x29a630` 分别解混淆 `+0x20/+0x30` 并通过相同对象表解析 target/source；它把
`+0x2c` 的 f32 直接传给 target 对象的 `vtable +0x720` 方法，同时把全部分类、hash 和数值
传给 `0x264770`。这条消费链确认了 packet 身份、target/source、damage type 和 damage
amount；它也说明 `+0x24` 只是条件性加到另一条通知路径，不能冒充最终伤害值。

当前输出结构：

| output 偏移 | 输出字段 | 状态 |
| ---: | --- | --- |
| `+0x10` | `damageTypeCode` / `damageType` | 已确认；`0/1/2 = physical/magic/true` |
| `+0x14` | `sourceNameHash` | 已确认；小写 ELF32 |
| `+0x18` | `rawField0x18` | 未决；玩家目标样本全部为 0 |
| `+0x1c` | `damageResultCode` | 字段角色已确认；当前枚举标签未确认 |
| `+0x1d` | `rawFlag0x1d` | 未决布尔标志 |
| `+0x20` | `targetObjectId` | 已确认 |
| `+0x24` | `rawValueA` | 未决辅助 f32 |
| `+0x28` | `damageSourceCode` | 字段角色已确认；名称只提供历史 candidate |
| `+0x2c` | `damageAmount` | 已确认 |
| `+0x30` | `sourceObjectId` | 已确认 |

构造函数先建立混淆对象，decoder 随后会把字段逐字节覆盖为混淆值。三个 byte 字段必须取
decoder 的第一次 byte write，u32/f32 则取最后一次非 byte write，不能读最终 output
snapshot。`sourceNameHash` 已用同补丁 CommunityDragon 数据反查到 `SylasQ`、
`CaitlynBasicAttack`、`PoppyPassiveAttack`、`SummonerDot`、双方近战兵基础攻击和
`TurretBasicAttack`。

[LeaguePackets 的历史 `UnitApplyDamage`](https://github.com/LeagueSandbox/LeaguePackets/blob/762863adc8b359fc2f78e166b97802b8991a196b/LeaguePackets/GamePackets/101_UnitApplyDamage.cs)
同样包含 `DamageResultType/DamageType/Damage/Target/Source`。历史 `DamageType` 的
`0/1/2 = Physical/Magic/True` 与五场 50 名玩家的分项相关性一致，因此当前解析器正式输出
`damageType`。历史 `DamageResultType` 标签不能直接复用：当前 code `5` 覆盖绝大多数非零
事件，而旧枚举的 `5` 是 `Miss`，已经存在明确版本反例。

五场全量 transport 与玩家目标子集：

| Game ID | `0x0278` transport | block param 为玩家 | decoder 成功 | 失败 |
| --- | ---: | ---: | ---: | ---: |
| `KR_8306192899` | 63,548 | 6,306 | 6,306 | 0 |
| `KR_8301706226` | 71,481 | 4,877 | 4,877 | 0 |
| `KR_8301824424` | 54,730 | 3,873 | 3,873 | 0 |
| `KR_8306239966` | 69,424 | 6,165 | 6,165 | 0 |
| `KR_8305643709` | 43,107 | 3,859 | 3,859 | 0 |
| 合计 | 302,290 | 25,080 | 25,080 | 0 |

25,080 条中 target 全部与 block param 一致。`damageTypeCode 0/1/2` 分别有
15,980 / 5,457 / 3,643 条；`damageResultCode` 分布为
`0:106, 1:50, 3:401, 4:99, 5:24,424`，其中 code `0/1` 的 156 条 `damageAmount` 全为 0；
`rawFlag0x1d` 为 `0:14,079, 1:11,001`。`damageSourceCode` 出现
`0/1/4/5/6/8/9/10/13`；旧版 `DamageSource` 名称只作为 `damageSourceCandidate` 输出，code
`13` 始终为 `unknown`。

剩余限制不是 packet 身份问题，而是统计归属问题：25,080 条中只有 11,647 条 source ID
直接属于十名玩家，其他来源包含宠物、召唤物和代理对象；`damageAmount` 流也不会逐人精确
等于赛后 metadata。目标场的 966 个非玩家 source 与已验证 missile/companion ID 交集为 0，
因此不能按最近 missile 或相同 ID 猜 owner。解析器保留每条 `unit_apply_damage`，后续分析层
必须先建立 owner/causer 关系，再聚合到英雄。

研究报告可重复生成：

```powershell
python -m tools.research_combat_0278 replay.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\unit-apply-damage-audit.json" `
  --workers 8
```

工具先按精确 profile 的玩家 ID 范围选择 block，再由独立 `spawn` worker 执行只读 Unicorn
decoder。实时 exe hash 不匹配时，研究工具只回退到逐 section SHA-256 校验的缓存；普通
CLI 语义导出仍要求实时 exe 总 hash 匹配。JSON 保留 transport 总数、packet 身份、字段状态、
玩家 incoming/outgoing、代码分布、hash、样例和 metadata 差值；可用 `--limit 200` 冒烟。

正式 profile 键为 `unitApplyDamage`；解析器仍只读兼容早期 `combatAmountCandidate` 键。研究报告
schema v3 使用 `decoder`、`damageTypes`、`damageSources`、`damageTypeSourcePairs` 和
`damageAmountSum`，不再把已经确认的字段写成 `categoryA/categoryB/amountCandidate`。事件 JSON
本身暂时保留这些旧字段作为兼容别名，但所有新代码应读取正式字段。

本机五场 v3 复验产物位于：

```text
%LOCALAPPDATA%\RoflLens\rofl-research\KR_<gameId>-opcode-0278-audit-v3.json
```

五份文件均为 schema 3，合计 `302,290` 个 transport block、`25,080` 个玩家目标 block、
`25,080` 次成功和 `0` 次失败。报告是可重生成的本机研究产物，不提交客户端 section 或回放。

## 14. 对象阵营/可见性类别候选 `0x0318`

`0x0318` 是固定 2-byte payload、单字节输出对象。当前精确 profile：

```text
Opcode:                  0x0318 / 792
Packet constructor:      0xe93f10 - 0xe93f7b
Decoder:                 0xf5ceb0 - 0xf5cf94
Output category:         output +0x10, first byte write
Runtime table pointer:   image RVA 0x1ed6c78
```

decoder 先读 payload bit 0 判断字段是否存在，再调用 `0xf428b0` 解开第二字节。该 helper
依赖客户端启动时构造的全局表；PE 文件中的指针尚未初始化，因此早期离线观测只留下默认
混淆字节 `0xcf`。反汇编确认 helper 只要求：表指针非零、`+0x70` 为启用状态、`+0x08`
大于解出的索引，随后 `0x6d3380` 原样返回该索引。profile 的 `runtimeObjects` 因此在映射的
客户端镜像末端建立 128-byte 私有对象，并把精确全局 RVA 指向它。整个过程仍在 Unicorn
私有地址空间内，不读取运行中客户端内存。

恢复运行时对象后，两种 payload 的客户端执行结果为：

| raw payload | 首次明文 write | 随后的混淆 write | 五场数量 |
| --- | ---: | ---: | ---: |
| `6d23` | `2` | `0x23` | 24,170 |
| `6d2b` | `1` | `0x2b` | 23,897 |

最终 snapshot 是 `0x23/0x2b`，因此必须读取第一次 byte write；直接读 snapshot 会把原始
混淆字节误当成业务值。

玩家实体给出了可靠但有限的语义证据。按 `playerIdStart + participant index` 连接
metadata，五场 50 名玩家结果全部一致：

```text
metadata TEAM 100 -> categoryValue 2
metadata TEAM 200 -> categoryValue 1
```

5,006 个玩家 block 中，每名玩家整场只出现一个 category，4,956 个相邻重复记录、0 次
类别切换。因此玩家事件额外输出 `playerTeamCandidate = 100/200`。

这个映射不能无条件推广到其他对象。五场 48,067 个 block 覆盖 13,818 个 param，其中
2,348 个 param 同时出现过 1 和 2；全体对象有 24,609 个相邻同值、9,640 个相邻异值。
例如 `TestCubeRender`、ward corpse、植物和部分眼位对象都可能出现双值。它可能表示对象
阵营、接收/可见队伍或两者共同参与的网络分类，目前没有足够证据区分。因此输出保持：

```json
{
  "decodeStatus": "candidate",
  "kind": "opcode_0318_candidate",
  "fields": {
    "candidateKind": "objectTeamOrVisibilityCategory",
    "blockParam": 1073742000,
    "categoryValue": 2,
    "categoryValueMeaning": "team100_candidate",
    "playerTeamCandidate": 100,
    "rawPayloadHex": "6d23",
    "semanticRole": "unresolved"
  }
}
```

五场审计：

| Game ID | blocks | params | 出现双值的 params |
| --- | ---: | ---: | ---: |
| `KR_8306192899` | 11,721 | 3,149 | 552 |
| `KR_8301706226` | 11,666 | 3,549 | 577 |
| `KR_8301824424` | 8,638 | 2,546 | 448 |
| `KR_8306239966` | 10,856 | 2,930 | 503 |
| `KR_8305643709` | 5,186 | 1,644 | 268 |
| 合计 | 48,067 | 13,818 | 2,348 |

可重复生成审计报告：

```powershell
python -m tools.research_opcode0318 replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-0318-audit.json"
```

## 15. 对象复制/路由队伍类别候选 `0x0035`

`0x0035` 与 `0x0318` 使用不同 net ID 和构造函数，但构造对象布局、vtable、decoder 和
输出偏移完全相同：

```text
Opcode:                  0x0035 / 53
Constructor:             0xe93e20 - 0xe93e87
Reference opcode:        0x0318 / 792
Reference constructor:   0xe93f10 - 0xe93f7b
Shared decoder:          0xf5ceb0 - 0xf5cf94
Output category:         output +0x10, first byte write
```

五场 `0x0035` 的 2,682,983 个 payload 只有两种，离线 decoder 输出与 `0x0318` 一致：

```text
6d23 -> categoryValue 2 -> routingTeamCandidate 100
6d2b -> categoryValue 1 -> routingTeamCandidate 200
```

但同一 decoder 不代表两个 opcode 的业务角色相同。跨场对照如下：

| 观测 | `0x0035` | `0x0318` |
| --- | ---: | ---: |
| 总 block | 2,682,983 | 48,067 |
| stream | gameChunk + keyframe | gameChunk |
| gameChunk 玩家 block | 5,020 | 5,006 |
| 玩家类别与 metadata TEAM 不一致 | 0 | 0 |
| keyframe 玩家 block | 2,317 | 0 |
| 同一玩家整场类别固定 | 仅 gameChunk 固定 | 是 |
| 同时间同 param 高频重复 | 是 | 否 |

`0x0035` 的重复结构是决定命名边界的核心证据：

| 指标 | 五场数量 |
| --- | ---: |
| timestamp/param group | 207,047 |
| 多 block group | 116,778 |
| 位于多 block group 的 block | 2,592,714 |
| 严格按 value 1/2 交替的 group | 109,270 |
| 最常见 group 长度 | 1、24、2、46 |

玩家在 gameChunk 中稳定满足 `TEAM 100 -> 2`、`TEAM 200 -> 1`，但 keyframe 中同一玩家可
同时出现 1 和 2；大量非玩家 param 还会在同一时间按 `1,2` 重复 24 或 46 次。因此该值
很可能参与按队伍展开的复制或路由，而不是对象自身永久不变的 team 字段。当前输出：

```json
{
  "decodeStatus": "candidate",
  "kind": "opcode_0035_candidate",
  "fields": {
    "candidateKind": "objectReplicationTeamCategory",
    "blockParam": 1073742007,
    "categoryValue": 1,
    "routingTeamCandidate": 200,
    "playerTeamCandidate": 200,
    "rawPayloadHex": "6d2b",
    "semanticRole": "unresolved"
  }
}
```

`playerTeamCandidate` 只在 gameChunk 且 param 落在十名玩家 ID 范围时输出；keyframe 不输出
该字段。`routingTeamCandidate` 仍是候选，不能直接当作“对象属于该队”或“对象正被该队
看见”。正式 visibility 语义还需要找到客户端消费方并与战争迷雾状态逐帧验证。

重跑五场审计：

```powershell
python -m tools.research_opcode0035 replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-0035-audit.json"
```

导出候选事件：

```powershell
python -m rofllens export-blocks replay.rofl `
  --output opcode-0035-candidate.jsonl --streams gameChunk --opcodes 0x0035 `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"
```

## 16. 强制创建飞弹 `0x035d`

`0x035d` 只有一个 32 位 payload 字段。精确客户端 RTTI、普通事件注册、packet factory 和
消费函数现已形成闭环：真实类型是 `PKT_S2C_ForceCreateMissile_s`，payload 字段是客户端
用于确认待创建 missile 对象的 ID。事件和该字段升级为 decoded；网络 block 的外层 param
仍存在 source/owner/routing namespace 差异，继续明确标记为 unresolved。

### 16.1 客户端结构和 wire 解码

精确匹配 `16.14.794.5912` 客户端后的静态位置：

```text
Opcode:                  0x035d / 861
RTTI type descriptor:    0x1e68520
_Target_type:            0x2c4630
std::function vtable:    0x1a1e780
registration:            0x2509d7 -> dispatcher 0x6f78b0
factory branch:          0xee6250
Constructor:             0xe8c890 - 0xe8c8fe
packet vtable:           0x1b06ec8
Decoder:                 0x10c7380 - 0x10c752f
consumer:                0x294830
Output:                  u32 at output +0x10
Payload:                 3 or 4 bytes
Wire table RVA:          0x1b0b9d0
Wire table section:      .rdata +0x10d9d0
Wire table SHA-256:      328528d693ab5d96a815b6706694025a980e609019304aeb2e5e32797011c04b
```

constructor 先把 `0x035d` 写到对象头，再使用同一张 256-byte table 初始化 `+0x10`。
decoder 读取首字节 tag：

- tag `0` 输出 `0`；
- tag `5` 输出 `0xffffffff`；
- 其他 tag 调用对象 ID wire decoder，并从剩余 2–3 字节读取 7-bit varint。

快速解码器逐字节执行以下 profile-bound 变换：

```python
value = (raw_byte - 0x64) & 0xff
value = table[value]
value = table[value]
value = (~value) & 0xff
value = table[value]
value = (value - 0x6e) & 0xff
accumulator |= (value & 0x7f) << shift
```

遇到最高位为 0 的 byte 后，通常再执行 `accumulator ^ (1 << 30)`；低 24 位全零的特殊值
不执行该异或。实际样本 `4e89898d` 因此解出 `0x40013366`。线表的 RVA、所在 section、
section hash 和客户端总 SHA-256 都必须匹配 profile；客户端更新后不能继续沿用旧表。

单元测试使用 identity table 构造可逆 varint，不依赖本机私有 profile；真实审计再从缓存的
`.rdata` 提取表。五场 54,867 个唯一 payload 中均匀抽取 128 个与 Unicorn 客户端 decoder
逐个对比，结果为 0 mismatch。

consumer `0x294830` 从 packet `+0x10` 解出 ID，取当前待处理对象并将该 ID 与对象 `+0xac`
比较；只有相等时才调用 `0x974060` 执行 force-create 动作。这不仅给 packet 命名，也把
`+0x10` 的对象角色闭环为 `missileObjectId`。

### 16.2 正式事件输出

专用 decoder 输出 packet 名、missile object ID、外层 block param、两者是否相等和原始
payload。正式字段与仍未决的 envelope 字段分开表达：

```json
{
  "decodeStatus": "decoded",
  "kind": "force_create_missile",
  "fields": {
    "packetName": "PKT_S2C_ForceCreateMissile_s",
    "blockParam": 1073812156,
    "blockParamHex": "0x400112bc",
    "blockParamSemanticRole": "sourceOwnerOrRoutingIdUnresolved",
    "missileObjectId": 1073812326,
    "missileObjectIdHex": "0x40011366",
    "blockParamMatchesMissileObjectId": false,
    "blockParamIsPlayer": false,
    "missileObjectIdIsPlayer": false,
    "rawPayloadHex": "4e89898d"
  }
}
```

`blockParamIsPlayer` 和 `missileObjectIdIsPlayer` 只表示 ID 是否落入当前 profile 的十名玩家
范围。`missileObjectId` 的对象类别已经由 packet/consumer 证明，但外层 param 仍不能机械
命名为 source 或 owner。

### 16.3 五场关联证据

完整审计扫描五场 8,298,172 个 transport block，并对 lifecycle、missile 和对象生成使用已
验证 decoder：

| 观测 | 数量 |
| --- | ---: |
| `0x035d` block | 95,714 |
| 3-byte / 4-byte payload | 25,510 / 70,204 |
| 唯一 payload / 唯一解码值 | 54,867 / 30,576 |
| 外层 param 是玩家 | 22,732 |
| missile object ID 是玩家 | 0 |
| missile object ID 也出现在任意 transport param | 95,713 |
| missile object ID 随后出现 lifecycle end | 91,491 |
| lifecycle end 时间差中位数 | 约 0.62 秒 |
| 解码值匹配同 tick missile 内部 ID | 17,869 |
| 解码值匹配 `0x0226` object-spawn ID | 0 |
| 辅助 decoder 错误 | 0 |

这些动态证据与静态 consumer 相互独立地支持 missile object ID：它强烈参与临时对象生命
周期，但不等价于通用 `0x0226` object spawn。

同 tick missile 关系又分为三种：

| 模式 | 数量 | 关系 |
| --- | ---: | --- |
| 外层 ID 直接一致 | 17,740 | `035d.param == source` 且 `035d.linked == missile outer param` |
| 两侧共享 namespace delta | 79 | `035d.param-source == missile outer-linked` |
| 仅 missile 外层 ID 有偏移 | 50 | `035d.param == source`，但 `missile outer-linked != 0` |
| 真正 namespace 关系不一致 | 0 | 已排除 low-byte 偶然候选 |

共享偏移样本：

```text
0x035d blockParam:       0x4001277a
missile source ID:       0x4001267a
0x035d missileObjectId:  0x400126ec
missile outer param:     0x400127ec
两侧 delta:              0x100
```

仅 missile 侧偏移样本：

```text
0x035d blockParam:       0x400000b5
missile source ID:       0x400000b5
0x035d missileObjectId:  0x40000872
missile outer param:     0x40000972
source delta / linked:   0 / 0x100
```

因此不能把外层 `blockParam` 和 `missileObjectId` 机械地替换或归一化。payload 字段和 packet
动作已经闭环；仍未决的是 envelope param 究竟表示 source、owner 还是复制/路由 ID。

### 16.4 重现审计

完整关系审计较慢，因为它会仿真所有相关的 object-spawn 和 missile packet：

```powershell
python -m tools.research_opcode035d replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\force-create-missile-audit.json"
```

只复验全部 `0x035d` transport 和 Unicorn 样本、跳过昂贵的辅助关系仿真：

```powershell
python -m tools.research_opcode035d replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --unicorn-samples 128 --transport-only `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\force-create-missile-transport.json"
```

研究 CLI 在实时客户端已更新时可退回逐 section SHA-256 校验的旧 profile 缓存；普通语义
导出仍要求实时客户端总 SHA-256 匹配，不会使用旧 RVA。

namespace 专项审计只仿真偏移候选，并对普通关系做均匀抽样，适合快速复核：

```powershell
python -m tools.research_opcode035d_namespace replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-035d-namespace.json"
```

正式事件导出：

```powershell
python -m rofllens export-blocks replay.rofl `
  --output force-create-missile.jsonl --streams gameChunk --opcodes 0x035d `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"
```

## 17. flag + value 候选 `0x0314`

`0x0314` 可以稳定恢复两个传输字段，但目前找不到足够证据给 packet 或 value 赋予游戏业务
含义。专用 decoder 因此固定输出 `candidateKind = "flagAndValue"` 和
`semanticRole = "unresolved"`；对象生成、source、owner、target、Buff、伤害等名称都不在
当前证据范围内。

### 17.1 客户端结构和 wire 解码

精确匹配 `16.14.794.5912` 客户端后的静态位置：

```text
Opcode:                  0x0314 / 788
Constructor:             0xe7b810 - 0xe7b8c1
Decoder:                 0xf51180 - 0xf513a5
Output flag:             u8 at output +0x10
Output value:            u32 at output +0x14
Payload:                 1, 3, or 4 bytes
Wire table RVA:          0x1b0b420
Wire table section:      .rdata
```

首字节同时携带两个 tag：bit 3 的反值是 `flagCandidate`，低 3 bit 决定 value 分支。
tag `4` 直接输出 `0xffffffff`，tag `6` 输出 `0`；其他 tag 从 `payload[1:]` 读取
7-bit varint。这里刻意不把首字节送进 varint decoder，早期研究中的整段输入会产生错误值。

普通 varint byte 通过 profile 绑定的 256-byte table 做以下变换：

```python
value = table[(raw_byte - 0x53) & 0xff]
value = table[value ^ 3]
value = (~value) & 0xff
value = ror8(value, 3)
value = (value + 0x7b) & 0xff
value = ror8(value, 5)
accumulator |= (value & 0x7f) << shift
```

最高位为 0 时结束；结果通常再执行 `accumulator ^ (1 << 30)`，低 24 位全零时保留原值。
wire table 的 RVA、section hash 和客户端 SHA-256 都由精确 profile 约束，补丁更新后自动
降级为 transport-only。

验证分两层进行：目标场 512 个唯一 payload 与 Unicorn decoder 逐个对比，五场再均匀抽样
256 个唯一 payload，两个集合均为 0 mismatch。对象 lifecycle start 的快速研究 decoder
也使用同一套对象 ID varint helper；目标场 512 个唯一 `0x03c3` payload 与 Unicorn 对比同样
为 0 mismatch。该 helper 只用于批量关联研究，正式 lifecycle semantic decoder 仍遵守
精确 profile 和现有 verified 路径。

### 17.2 候选事件输出

```json
{
  "decodeStatus": "candidate",
  "kind": "opcode_0314_candidate",
  "fields": {
    "candidateKind": "flagAndValue",
    "blockParam": 0,
    "flagCandidate": 0,
    "valueCandidate": 1073742322,
    "valueIsSentinel": false,
    "blockParamIsPlayer": false,
    "valueIsPlayerObject": false,
    "rawPayloadHex": "aa971d",
    "semanticRole": "unresolved"
  }
}
```

`blockParamIsPlayer` 和 `valueIsPlayerObject` 只按 profile 中连续十个玩家 ID 的范围判断，不表示
对象归属。`valueIsSentinel` 只区分 `0` 和 `0xffffffff` 两种 wire 特殊值。

### 17.3 五场关联证据

| 观测 | 数量 |
| --- | ---: |
| `0x0314` block | 243,414 |
| 1-byte / 3-byte / 4-byte payload | 900 / 42,097 / 200,417 |
| 唯一 payload / 唯一解码值 | 123,473 / 69,487 |
| 对象 ID 形态 value | 242,514 |
| `0` / `0xffffffff` sentinel | 900 |
| `flagCandidate = 1` | 26 |
| value 出现在任意 transport param | 12,885 |
| value 出现在 lifecycle end | 793 |
| value 出现在 lifecycle start | 0 |
| value 出现在 `0x035d` missileObjectId | 0 |
| value 出现在 `0x035d` 外层 param | 90 |
| 同 tick `0x035d` 外层 param | 0 |

非 sentinel value 全部大于当前 block param，但共有 17,239 种 signed delta，没有稳定的固定
偏移。value 看起来属于另一个对象 ID 分配空间，却不能与已解码 lifecycle start、035d missile
ID 或同 tick 外层 param 闭环；这正是它仍为 `flagAndValue` 而非对象生成事件的原因。

### 17.4 重现审计

```powershell
python -m tools.research_opcode0314 replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-0314-audit.json"
```

候选事件导出：

```powershell
python -m rofllens export-blocks replay.rofl `
  --output opcode-0314-candidate.jsonl --streams gameChunk --opcodes 0x0314 `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"
```

## 18. Buff 移除 `0x018e`

`0x018e` 已从“名称 hash 候选”升级为正式 `buff_remove`。升级依据不是名称猜测，而是精确
客户端上的完整静态消费链：RTTI 给出 packet 类型，dispatcher 把类型绑定到 opcode，handler
读取固定偏移，最终 consumer 用这些值查找 Buff manager 并执行移除。

### 18.1 RTTI、dispatcher 和 consumer 闭环

精确匹配 `16.14.794.5912` 的位置：

```text
Packet:                  PKT_NPC_BuffRemove2_s
Opcode:                  0x018e / 398
TypeDescriptor RVA:      0x1eb9420
_Target_type function:   0x9555a0
Function vtable RVA:     0x1aa7b90
Registration RVA:        0x9301f4
Handler RVA:             0x930bd0
Consumer RVA:            0x92f8d0
Constructor RVA:         0xe7dc80
Decoder RVA:             0x10b2eb0
Packet object size:      0x1c
```

handler 到 consumer 的字段映射：

| packet 偏移 | 输出字段 | 置信度 | 证据 |
| --- | --- | --- | --- |
| `+0x10` | `buffNameHash` | 已验证 | consumer 用作 Buff 名称 ELF32 hash |
| `+0x14` | `buffSlot` | 已验证 | consumer 用作 Buff manager slot 索引 |
| `+0x18` | `removeRuntime` | 已验证、可省略 | consumer 接收 runtime；非零样本与 block 时间一致 |
| block `param` | `subjectObjectId` | 已验证 | handler 以该对象查找目标 Buff manager |

历史 LeaguePackets 的 `NPC_BuffRemove2(BuffSlot, BuffNameHash, RunTimeRemove)` 与当前消费顺序
一致，但只作为交叉参考；正式命名来自当前 16.14 二进制，不依赖旧版本源码。

### 18.2 wire 恢复和正式输出

payload 长 5–11 字节。首 2 字节是 tag header，随后按需读取 table-driven u32 varint、单
byte 逆变换和 f32 bits。解析器要求 cursor 精确落在 payload 尾部；截断、溢出或 trailing
byte 均报错并回退为 `unknown`。快速 wire decoder 的 256 个均匀唯一 payload 与 Unicorn
逐字段比较为 0 mismatch。

```json
{
  "decodeStatus": "decoded",
  "kind": "buff_remove",
  "fields": {
    "packetName": "PKT_NPC_BuffRemove2_s",
    "packetIdentityStatus": "verified",
    "subjectObjectId": 1073742260,
    "buffNameHash": 204413762,
    "buffNameHashHex": "0x0c2f1b42",
    "buffSlot": 33,
    "removeRuntime": 0.0,
    "removeRuntimePresent": false,
    "removeRuntimeMatchesBlock": false,
    "semanticRole": "buffRemove"
  }
}
```

为兼容早期 JSON，decoder 暂时还输出 `valueCandidate/byteCandidate/floatCandidate` 别名；新
消费者必须使用正式字段。旧 profile 键 `opcode018eCandidate` 也仍可读取，新键为
`buffRemove`。

### 18.3 五场验证

| 观测 | 数量 |
| --- | ---: |
| block / 唯一 payload | 63,539 / 32,278 |
| payload 长度 5 / 6 / 7 / 9 / 10 / 11 | 1,827 / 24,003 / 37,674 / 1 / 8 / 26 |
| 唯一名称 hash / 全部符合 ELF32 范围 | 671 / 63,539 |
| slot 范围 | `0..88` |
| runtime 为 0 | 63,504 |
| 非零有限 runtime | 35 |
| 非零 runtime 在 1ms 内匹配 block timestamp | 35 / 35 |
| fast wire 对 Unicorn | 256 / 0 mismatch |

### 18.4 重现

```powershell
python -m tools.research_opcode018e replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-018e-audit.json"
```

研究工具优先校验实时 exe；哈希不匹配时可只为离线研究回退到逐 section SHA-256 校验的缓存。
普通语义 CLI 不走该回退，客户端更新后仍会安全降级为 transport-only。

## 19. Buff 数量更新候选 `0x015f`

`0x015f` 的 packet 身份已确认，但事件整体保持 `candidate`。这里刻意区分“packet 叫什么”
和“每个字段是否都能安全解释”：consumer 已确认 signed counter 与 slot，名称 hash 的原始
标签和 `updateFlag` 的精确职责仍未闭环。

### 19.1 静态链和字段映射

```text
Packet:                  PKT_NPC_BuffUpdateNumCounter_s
Opcode:                  0x015f / 351
TypeDescriptor RVA:      0x1eb9040
_Target_type function:   0x9555d0
Function vtable RVA:     0x1aa7c50
Registration RVA:        0x9303e0
Handler RVA:             0x930ee0
Consumer RVA:            0x92ffc0
Constructor RVA:         0xe7e2b0
Decoder RVA:             0x10b5f30
Packet object size:      0x1c
```

| packet 偏移 | 输出字段 | 置信度 | 当前结论 |
| --- | --- | --- | --- |
| `+0x10` | `buffNameHashCandidate` | 核心候选 | ELF32 空间且与 BuffRemove hash 强重合，原始标签未还原 |
| `+0x14` | `counter` | 已验证 | consumer 以 signed int32 使用 |
| `+0x18` | `buffSlot` | 已验证 | consumer 以该值索引 Buff manager |
| `+0x19` | `updateFlag` | 未决 | consumer 会读取；五场均为 1，但协议允许 0 |
| block `param` | `subjectObjectId` | 已验证 | 目标对象 |

历史 `NPC_BuffUpdateNumCounter(BuffSlot, Counter)` 支持 slot/counter 解释；当前额外 hash 与 flag
仍按本版本实际 packet 保存，不套用旧结构的省略字段。

### 19.2 wire 和候选输出

payload 长 6–9 字节，2-byte header 提供两个 u32、一个 u8 和一个 bool 的 tag。u32 varint、
byte 逆变换与 `0x018e` 共享部分 wire primitive。客户端随后会原地混淆 output storage，因此
Unicorn 观察层读取“最后一个非 byte write”或“第一个 byte write”，不能直接相信最终
snapshot。快速 wire decoder 仍严格检查 varint、table 长度、溢出和尾部 cursor。

```json
{
  "decodeStatus": "candidate",
  "kind": "buff_update_num_counter",
  "fields": {
    "packetName": "PKT_NPC_BuffUpdateNumCounter_s",
    "packetIdentityStatus": "verified",
    "subjectObjectId": 1073741998,
    "buffNameHashCandidate": 95298804,
    "buffNameHashHex": "0x05ae24f4",
    "counter": 0,
    "buffSlot": 11,
    "updateFlag": true,
    "unresolvedFields": ["buffNameHashLabel", "updateFlag"],
    "semanticRole": "buffUpdateNumCounter"
  }
}
```

兼容字段 `fieldAValue..fieldDFlag` 仍存在；新消费者应使用上面的语义字段。旧 profile 键
`opcode015fCandidate` 仍可读取，新键为 `buffUpdateNumCounter`。

### 19.3 五场验证

| 观测 | 数量 |
| --- | ---: |
| block / 唯一 payload | 61,607 / 51,111 |
| payload 长度 6 / 7 / 8 / 9 | 4,879 / 10,211 / 20,580 / 25,937 |
| 唯一 hash candidate / ELF32 范围内事件 | 62 / 61,607 |
| 与 BuffRemove hash 重合 | 41 个值 / 55,411 条事件 |
| signed counter 范围 | `0..1719` |
| slot 范围 | `0..82` |
| update flag | 61,607 条均为 `1` |
| fast wire 对 Unicorn | 256 / 0 mismatch |

`updateFlag` 的样本恒定不能证明它是常量：header 明确有 0/1 分支，可能只是在五场游戏没有
触发另一条业务路径。因此 decoder 输出 bool 和 raw value，但不命名为 refresh、replace 或
visibility。

### 19.4 重现

```powershell
python -m tools.research_opcode015f replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-015f-audit.json"
```

## 19.5 Buff count 状态更新候选 `0x0103`

`0x0103` 的 packet 身份、输出布局和 consumer 中的对象查找已经闭环，但两个浮点字段在
不同 Buff 分支中的精确职责还没有完全解释。因此 decoder 输出
`buff_update_count / candidate`：对象、slot 和 count 使用稳定字段名，两个浮点数同时保留
原始值与候选别名。

### 19.5.1 从 RTTI 到 consumer 的静态链

```text
Packet:                  PKT_NPC_BuffUpdateCount_s
Opcode:                  0x0103 / 259
TypeDescriptor RVA:      0x1eb9150
_Target_type function:   0x9555c0
Function vtable RVA:     0x1aa7c20
Registration RVA:        0x930363
Handler RVA:             0x930d90
Consumer RVA:            0x92fe10
Constructor RVA:         0xe7e0d0 - 0xe7e240
Decoder RVA:             0x10b5240 - 0x10b5c37
Packet object size:      0x24
```

这条结论按以下顺序建立，任何单一步骤都不单独承担 packet 身份证明：

1. 从 `PKT_NPC_BuffUpdateCount_s` 的 MSVC RTTI TypeDescriptor 找到返回它的
   `_Target_type` 短函数，再反查对应 function vtable。
2. 沿 dispatcher 注册代码确认该 vtable、handler 与 net ID `0x0103` 的对应关系。
3. 从 handler 回溯 packet constructor，并由 packet vtable 定位真正 decoder。
4. 使用 PE runtime-function 边界和 Capstone 反汇编确认 decoder 的自然 `ret` 在
   `0x10b5c36`，因此 profile 的排他结束 RVA 是 `0x10b5c37`。
5. 跟入 consumer，确认 `+0x10` 被送入全局对象管理器查找；查到的对象指针与 `+0x18`
   slot、`+0x20` count 及两个 float 一起传给后续 Buff update 逻辑。

第 5 步排除了早期的“`+0x10` 可能是 Buff 名称 hash”猜测。consumer 把它当网络对象 ID
解析，不是用作名称键。至于对象在所有分支中是否都代表 caster，静态数据流和动态关联只
支持候选命名，还不足以升级成无条件结论。

### 19.5.2 输出布局与候选边界

| packet 偏移 | 输出字段 | 置信度 | 当前结论 |
| --- | --- | --- | --- |
| block `param` | `subjectObjectId` | 已验证 | 接收 Buff 状态更新的目标对象 |
| `+0x10` | `relatedObjectId` | 结构已验证 | consumer 通过对象管理器解析；常与最近 BuffAdd caster 相同 |
| `+0x14` | `rawFloatA` | 数值已恢复 | `durationCandidate`；不同更新分支仍未统一解释 |
| `+0x18` | `buffSlot` | 已验证 | consumer 的 Buff slot |
| `+0x1c` | `rawFloatB` | 数值已恢复 | `runningTimeCandidate`；与 BuffAdd running time 高度一致 |
| `+0x20` | `count` | 已验证 | consumer 使用的 Buff count |

真实 payload 长度为 4–15 字节；Unicorn 从客户端 decoder 的 output write trace 恢复上述
字段。和其他生成式 decoder 一样，u32/float 取最后一次非 byte write，slot/count 取第一次
byte write，避免把随后写回 output object 的混淆字节当作明文。两个 float 必须有限且绝对值
不超过当前防御上限，否则该 block 降级为 `unknown`。

```json
{
  "decodeStatus": "candidate",
  "kind": "buff_update_count",
  "fields": {
    "packetName": "PKT_NPC_BuffUpdateCount_s",
    "packetIdentityStatus": "verified",
    "subjectObjectId": 1073741998,
    "relatedObjectId": 1073741999,
    "relatedObjectRoleCandidate": "caster",
    "casterObjectIdCandidate": 1073741999,
    "rawFloatA": 4.0,
    "durationCandidate": 4.0,
    "buffSlot": 26,
    "rawFloatB": 0.25,
    "runningTimeCandidate": 0.25,
    "count": 3,
    "unresolvedFields": [
      "relatedObjectRole",
      "rawFloatA",
      "rawFloatB"
    ],
    "semanticRole": "buffUpdateCount"
  }
}
```

候选别名是为了支持继续研究，不是正式业务契约。下游统计若需要严格可复现数据，应优先
使用 `relatedObjectId/rawFloatA/rawFloatB`，并检查事件的 `decodeStatus`。

### 19.5.3 五场验证与 BuffAdd 时序关联

五场同补丁回放先完整遍历 transport，再按 payload hex 去重并均匀抽取 512 个唯一样本执行
Unicorn。字段恢复结果：

| 观测 | 数量或范围 |
| --- | ---: |
| block / 唯一 payload | 75,860 / 48,347 |
| stream | 75,860 条全部为 `gameChunk` |
| payload 长度 | `4..15` 字节，样本中没有 7 字节记录 |
| Unicorn 样本 / 失败 | 512 / 0 |
| 唯一 `relatedObjectId` | 63 |
| `relatedObjectId` 落在 `0x40000000..0x4fffffff` | 512 / 512 |
| `relatedObjectId == subjectObjectId` | 286 / 512 |
| `rawFloatA` 范围 | `0.03271484375..25000.0` |
| `rawFloatB` 范围 | `0.0..42.766082763671875` |

动态关联只使用 `gameChunk`，避免把 keyframe 快照当作时序事件。每场从 `0x0103` 均匀抽取
64 条，在其之前 60 秒内最多反查 32 条同 `subjectObjectId` 的 `BuffAdd2`，选择最近的同
`buffSlot` 记录。320 条更新样本的结果：

| 关联条件 | 数量 |
| --- | ---: |
| 找到最近的同 subject + slot BuffAdd | 259 / 320 |
| `relatedObjectId == BuffAdd.casterObjectId` | 247 / 259 |
| `count == BuffAdd.count` | 216 / 259 |
| `rawFloatA == BuffAdd.duration`，误差不超过 1ms | 207 / 259 |
| `rawFloatB == BuffAdd.runningTime`，误差不超过 1ms | 250 / 259 |
| `rawFloatA + rawFloatB == BuffAdd.duration`，误差不超过 1ms | 215 / 259 |

这些分母必须保留：247 条 caster 命中是“259 条已找到最近 add 的样本”中的结果，不能外推
成全部 75,860 条事件均已证明 caster。刷新、替换、永久 Buff 和关联窗口内多个同 slot add
都可能影响最近邻匹配。两个 float 的三种等式同时在不同样本成立，也说明协议可能按分支
传递总 duration、剩余 duration 或当前运行时间；在 consumer 分支完全还原前继续保留 raw。

### 19.5.4 重现审计

```powershell
python -m tools.research_opcode0103 replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --unicorn-samples 512 `
  --correlation-samples-per-game 64 `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-0103-audit.json"
```

报告记录每场分母、确定性抽样参数、静态 RVA、字段范围、失败样本和有限数量的关联示例。
研究工具在实时 exe 哈希不匹配时，可以回退到逐 section SHA-256 校验的缓存；普通语义 CLI
仍要求所选客户端的完整 SHA-256 与 profile 一致，避免把旧 decoder 用到新补丁。

## 19.6 Buff 添加核心字段候选 `0x0399`

`0x0399` 由精确 RTTI 映射为 `PKT_NPC_BuffAdd2_s`。packet 身份没有歧义，但 handler 会把
较大的 packet 归一化为另一个 consumer 结构，且若干辅助 flag 尚未解释，所以事件保持
`buff_add / candidate`。

### 19.6.1 静态链

```text
Packet:                  PKT_NPC_BuffAdd2_s
Opcode:                  0x0399 / 921
TypeDescriptor RVA:      0x1eb9250
_Target_type function:   0x955580
Function vtable RVA:     0x1aa7bf0
Registration RVA:        0x9302e9
Handler RVA:             0x930890
Consumer RVA:            0x92f290
Constructor RVA:         0xe7d650 - 0xe7da2e
Decoder RVA:             0x10afe30 - 0x10b2046
Packet object size:      0x70
```

### 19.6.2 字段恢复与置信度

| packet 偏移 | 输出字段 | 置信度 |
| --- | --- | --- |
| block `param` | `subjectObjectId` | 已验证 |
| `+0x38` | `buffSlot` | 核心候选，和 add/remove 生命周期键一致 |
| `+0x10` | `buffTypeCode` | 数值已恢复，枚举标签未还原 |
| `+0x68` | `count` | 核心候选 |
| `+0x54` | `buffNameHash` | ELF32 名称 hash 候选，与 remove 大量重合 |
| `+0x60` | `packageHash` | hash 数值已恢复，原始包名未还原 |
| `+0x5c` | `runningTime` | f32 已恢复，具体时基仍需更多 consumer 证据 |
| `+0x44` | `duration` | f32 已恢复，刷新/永久 Buff 等分支仍需区分 |
| `+0x40` | `casterObjectId` | 核心候选；多数样本落在玩家对象范围 |
| `+0x58` | `visibilityCode` | 未决，实际出现 0/3，不能按旧结构命名为 bool `IsHidden` |
| `+0x3c/+0x48/+0x4c/+0x50/+0x51/+0x64` | `rawField*` | 未决，原值保留 |
| `+0x18/+0x28` | 内部结构 | 尚未导出语义 |

真实候选事件的核心形态：

```json
{
  "decodeStatus": "candidate",
  "kind": "buff_add",
  "fields": {
    "packetName": "PKT_NPC_BuffAdd2_s",
    "subjectObjectId": 1073742438,
    "buffSlot": 1,
    "buffTypeCode": 2,
    "count": 1,
    "buffNameHashHex": "0x06022786",
    "packageHashHex": "0xd553ffbd",
    "runningTime": 0.0,
    "duration": 90.0,
    "casterObjectId": 1073742006,
    "visibilityCode": 0,
    "unresolvedFields": [
      "visibilityCode",
      "rawField0x3c",
      "rawField0x48",
      "rawField0x4c",
      "rawField0x50",
      "rawFlag0x51",
      "rawField0x64"
    ]
  }
}
```

### 19.6.3 边界样本和生命周期验证

五场 `0x0399` 共 167,530 条，其中 `gameChunk` 65,129、`keyframe` 102,401。完整 payload
长度分布是：

| 长度 | 12 | 13 | 14 | 15 | 17–24 | 25–32 | 38 | 41 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 数量 | 9 | 336 | 8 | 176 | 72,908 | 94,066 | 12 | 15 |

验证器对每场、每个 stream 做 256 条确定性 reservoir，并额外强制加入全部 529 条 12–15
字节边界 payload；去重后 3,080 条全部成功执行 Unicorn，0 失败。这个过程发现并修复了最初
错误的 16-byte 下限，decoder 现在接受实证范围外留有余量的 12–64 字节，并继续拒绝更短或
异常大的输入。

生命周期关联只对 `gameChunk` 做状态顺序判断；`keyframe` 是快照，单独统计，不能当作新增：

```text
key = subjectObjectId + buffSlot + buffNameHash

BuffAdd2 sample
  -> optional BuffUpdateNumCounter with same key
  -> later BuffRemove2 with same key
```

| 五场抽样关联 | 数量 |
| --- | ---: |
| 已解码 add 样本，gameChunk / keyframe | 1,800 / 1,280 |
| gameChunk 唯一 add key | 1,585 |
| add key 在 update 中出现 | 125 |
| add key 在 remove 中出现 | 1,312 |
| add 事件存在更晚的精确 remove | 1,486 / 1,800 |
| duration 与 add→remove 时间差在 250ms 内一致 | 489 |
| BuffRemove 非零 runtime 与 block 时间在 1ms 内一致 | 35 / 35 |

这证明 slot/hash/subject 三元键能描述大量真实生命周期，但不意味着每个 add 都必须经
`0x018e` 结束：永久状态、刷新/替换、回放边界和其他 remove packet 都可能形成缺口。
`duration` 的 489 个吻合样本是支持证据，不足以把所有分支都解释成固定到期时间。

### 19.6.4 重现

```powershell
python -m tools.research_buff_lifecycle replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --buff-add-samples-per-stream 256 `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\buff-lifecycle.json"
```

工具报告明确记录 sampling 方法、每个 stream 的分母、边界样本数、离线引擎来源和 decode
status，不把抽样关联率伪装成 167,530 条 add 的全量语义结论。

## 20. 周期二维状态网格候选 `0x00f6`

`0x00f6` 是五场样本中第二高频的未解析 opcode。它不是 398,016 个互不相关的小事件：按
transport timestamp 分组后，每组严格包含 12 个 cell，覆盖两个 group 与六个 slot 的笛卡尔
积。客户端字段和网格结构均已确认，但这些维度的业务名称尚无独立证据，所以事件保持
`opcode_00f6_candidate / periodicTwoBySixStateGrid`。

### 20.1 客户端结构

精确匹配 `16.14.794.5912` 客户端后的静态位置：

```text
Opcode:                  0x00f6 / 246
Constructor:             0xe7df20 - 0xe7e00b
Decoder:                 0x10b4680 - 0x10b4d77
Output field A:          u32 at output +0x10
Output field B:          u8 at output +0x14
Output field C:          u32 at output +0x18
Observed payload:        2 or 3 bytes
Wire table RVA:          0x1b0b9d0
Wire table section:      .rdata
```

第一个 byte 是 7-bit header，cursor 从 `payload[1]` 开始：

| bits | 字段 | 特殊 tag / 值 |
| --- | --- | --- |
| `1..3` | field A u32 | `5 -> 1`、`0 -> 0xffffffff`、`7 -> 0`、`4 -> 2` |
| `0` | field B present | `0` 使用 profile 默认值 `0`；`1` 消费一个 byte |
| `4..6` | field C u32 | `7 -> 0xffffffff`、`4 -> 2`、`0 -> 1`、`2 -> 0` |

其他 tag 的 helper：

1. field A 的 `0x1079610` 先 rotate wire byte、查 `0x1b0b9d0` table，再做 rotate、NOT、
   bit shuffle，最后按 7-bit varint 累积。
2. field B 的 `0x1089a00` 消费一个 byte，经 `xor 0xe7`、bit shuffle、加法和 XOR 得到值；
   精确 profile 中 runtime object 把有效索引上界设为 255，helper 本身返回该索引。
3. field C 的 `0x1077440` 先做减法和 rotate，再查同一 table，最后按 7-bit varint 累积。

解析器会检查 table 长度、u32 varint 溢出/截断、field B 有效索引和最终 cursor。客户端会
继续把 output object 原地混淆，所以 Unicorn 观察层对 A/C 取最后一次非 byte write，对 B
取第一次 byte write；快速 wire decoder 则直接恢复明文。

### 20.2 候选事件输出

目标场第一条真实事件：

```json
{
  "decodeStatus": "candidate",
  "kind": "opcode_00f6_candidate",
  "fields": {
    "candidateKind": "periodicTwoBySixStateGrid",
    "blockParam": 0,
    "fieldAValue": 0,
    "stateCandidate": 0,
    "fieldASemanticRole": "unresolved",
    "fieldBValue": 1,
    "gridGroupCandidate": 1,
    "fieldBSemanticRole": "unresolved",
    "fieldCValue": 0,
    "gridSlotCandidate": 0,
    "fieldCSemanticRole": "unresolved",
    "observedGridCell": true,
    "rawPayloadHex": "2f01",
    "semanticRole": "unresolved"
  }
}
```

`stateCandidate/gridGroupCandidate/gridSlotCandidate` 描述的是跨时间重复出现的数据形状，不是已确认
的游戏名词。特别是 group 恰有两个值、slot 恰有六个值，仍不能仅凭基数把它们称为队伍、
玩家、野怪营地、建筑或目标类型。

### 20.3 五场网格证据

| 观测 | 数量 |
| --- | ---: |
| `0x00f6` block | 398,016 |
| payload 长度 2 / 3 | 199,008 / 199,008 |
| 唯一 wire payload / 解码后三元组 | 52 / 19 |
| transport timestamp 组 | 33,168 |
| 每组记录数 | 全部为 12 |
| 完整 `2 × 6` 网格组 | 33,168 |
| 缺格 / 重复格 / 额外格 | 0 / 0 / 0 |
| block param | 398,016 条全部为 `0` |
| group 1 / 2 | 各 199,008 条 |
| slot `0..5` | 每个各 66,336 条 |
| state `0 / 1 / 2` | 374,239 / 23,524 / 253 |
| 五场 cell 状态转换 | 9 |
| 全部唯一 payload 对 Unicorn | 52 / 0 mismatch |

每场相邻发送组的 median 都约为 `0.267s`。同一个 `(group, slot)` 的 state 通常长期保持，
五场只有 9 次变化，其中一次是 `0 -> 1 -> 2`。因此 `stateCandidate` 比无方向的 raw value
更贴近数据行为，但还没有足够的已解码事件或客户端消费点证明状态代表什么。

### 20.4 重现审计

```powershell
python -m tools.research_opcode00f6 replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-00f6-audit.json"
```

候选事件导出：

```powershell
python -m rofllens export-blocks replay.rofl `
  --output opcode-00f6-candidate.jsonl --streams gameChunk --opcodes 0x00f6 `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"
```

## 21. 玩家金币增量 `0x0048`

`0x0048` 最初只能确认是“一个 finite f32 + 一个玩家对象 ID”。五场数据给出了可以升级为正式
语义的独立闭环：对每名玩家累加所有 f32，再加召唤师峡谷初始 `500` 金币，重建结果与 ROFL
metadata 的 `GOLD_EARNED` 对齐。因此精确 `16.14.794.5912` profile 现在输出已解码事件
`gold_delta`，不再使用 `playerScalarSnapshot` 候选名。

这里使用 `delta` 而不是 `gain`：185,592 条中有 105 条负数，范围最低到 `-57`，说明 wire
字段是 signed 变化量，也会携带校正或扣减。它不是某一时刻的账户余额；余额必须按时间顺序
从初始金币累加。

### 21.1 客户端结构和 wire 解码

精确匹配客户端后的静态位置：

```text
Opcode:                  0x0048 / 72
Constructor:             0xe7fc50 - 0xe7fcf6
Decoder:                 0xfdca20 - 0xfdcd94
Output amount:           f32 at output +0x10
Output player object ID: u32 at output +0x14
Observed payload:        3 or 7 bytes
Float table RVA:         0x1b0b6d0
Float table section:     .rdata
```

第一个 byte 是 header：

| bits | 字段 | 特殊 tag / 值 |
| --- | --- | --- |
| `3..5` | amount f32 | `6 -> -1.0`、`4 -> 2.0`、`5 -> 1.0`、`0 -> 0.0` |
| `0..2` | player object ID | `3 -> 0`、`7 -> 0xffffffff` |

非特殊 amount tag 消费 4 bytes。每个 byte 先做 bit shuffle，再查 `0x1b0b6d0`，对结果
执行 `(~value + 0x0e) & 0xff` 后再次查同一 table；四个明文 byte 以 little-endian
IEEE-754 bits 解释为 f32。

非特殊对象 ID tag 使用 `0xf9a2b0 -> 0xf95930` 路径：每个 wire byte 依次经过 rotate、
bit shuffle、`+0x55` 和 rotate，然后按 7-bit varint 累积。客户端最后把普通对象 ID 映射到
对象 namespace：

```python
decoded = accumulator ^ (1 << 30)
if (accumulator & 0xFFFFFF) == 0:
    decoded = accumulator
```

因此 wire 整数 `174..183` 对应本补丁十名玩家的
`0x400000ae..0x400000b7`，而不是裸的 participant index。快速 wire decoder 会拒绝 table
长度错误、字段截断、u32 varint 溢出和 trailing bytes；正式语义 decoder 还要求 amount
有限、对象 ID 落在 profile 的十名玩家范围内。

### 21.2 已解码事件

目标场第一条真实导出：

```json
{
  "stream": "gameChunk",
  "timestamp": 34.91782489013676,
  "packetId": 72,
  "param": 0,
  "payloadLength": 7,
  "semantic": {
    "decodeStatus": "decoded",
    "kind": "gold_delta",
    "timestamp": 34.91782489013676,
    "opcode": 72,
    "fields": {
      "blockParam": 0,
      "playerObjectId": 1073742005,
      "playerIndex": 7,
      "amount": 5.0,
      "amountBitsHex": "0x40a00000",
      "rawPayloadHex": "f9323249ef258b"
    }
  }
}
```

`playerIndex` 只在精确 profile 的 `playerIdStart` 基础上计算。解析器不把 participant 名称
重复写入每个事件；调用方可以用 metadata participant 数组按 index 关联英雄和玩家。

### 21.3 五场语义闭环

| 观测 | 数量 / 结果 |
| --- | ---: |
| `0x0048` block | 185,592 |
| payload 长度 3 / 7 | 2,444 / 183,148 |
| 唯一 wire payload / amount bits | 4,039 / 389 |
| finite amount | 185,592 / 185,592 |
| 正数 / 0 / 负数 | 184,455 / 1,032 / 105 |
| 对象 ID | 仅十名玩家 `0x400000ae..0x400000b7` |
| 非玩家对象 | 0 |
| block param | 全部为 `0` |
| transport timestamp 组 | 26,622 |
| 严格完整十玩家组 | 16,398 |
| 十条记录但玩家覆盖错误 | 9 |
| 完整组相邻间隔 median | 五场均约 `0.501s` |
| 均匀 payload 对 Unicorn | 256 / 0 mismatch |

最常见 amount 是 `1.02`，共 136,736 条；其他高频值包括 `1.47`、`1.17`、`1.27`、
`14` 和 `20`。周期十玩家组与零散增量共用同一个 packet，因此不能把“每个 timestamp 都是
完整快照”写成结构约束。

最终语义验证不依赖这些数值看起来像金币，而是依赖 metadata 守恒：

```text
reconstructedGoldEarned(player)
  = 500 starting gold + sum(all decoded 0x0048 amounts for that player)
```

五场共 50 名玩家全部在 `2.0` 金币容差内命中 `GOLD_EARNED`：

```text
matches within tolerance: 50 / 50
metadata - reconstructed: -1.8984479904 .. +0.1957534552
mean difference:          -0.8636505079
max absolute difference:   1.8984479904
```

metadata 是整数结算值，而 transport 含 `1.02` 一类 fractional delta，末尾采样边界也可能
相差一个增量，因此小于 2 金币的尾差符合预期。对象范围、周期行为、数值守恒和本机 decoder
四类证据彼此独立，足以把字段升级为已验证金币 delta。

### 21.4 重现审计

```powershell
python -m tools.research_opcode0048 replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-0048-audit.json"
```

审计报告包含每名玩家的 delta 总和、metadata 差值、时间组覆盖、amount 分布，以及均匀抽样
的 fast wire / Unicorn 对照。正式事件导出：

```powershell
python -m rofllens export-blocks replay.rofl `
  --output gold-deltas.jsonl --streams gameChunk --opcodes 0x0048 `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"
```

没有精确匹配 profile/client hash 时，registry 不会运行该 decoder；transport payload 仍按
candidate/unknown 保留。

## 22. 玩家物品组 keyframe 候选 `0x01eb`

`0x01eb` 只出现在 `keyframe`。它不是零散的 gameplay event：每一个 keyframe 都为每名玩家
发送一份完整、排序稳定的 366 条 item-group 表。field A 已经通过官方 Data Dragon 目录闭环
为小写 item-group ID 的 FNV-1a32；field D 在 time-zero 与 `MaxGroupOwnable` 完全一致，但
六个 group 会在运行中按玩家状态变化。因此当前事件名保持
`opcode_01eb_candidate / playerItemGroupStateRecord`，不会把每条记录误报成购买、出售或
背包变化。

### 22.1 定位真实 class vtable

早期自动映射只抓到基类 vtable `0x1a14380` 的 index 1：

```text
0x001e3f70: xor al, al
0x001e3f72: ret
```

这个两条指令的 stub 不是 payload decoder。构造器先写基类 vtable，随后在
`0xe9cfa2` 写入最终 class vtable `0x1b03a68`；最终 vtable 的 index 1 才指向真实 outer
decoder `0x101d240`。这类“构造期间多次写 vtable”是继续做 opcode 自动映射时必须保留的
修正规则。

```text
Opcode:                  0x01eb / 491
Constructor:             0xe9cf80 - 0xe9cfbe
Outer decoder:           0x101d240 - 0x101d366
Inner record decoder:    0x101c770 - 0x101d23a
Output field A:          u32 at output +0x18
Output field B:          u32 at output +0x1c
Output field C:          f32 at output +0x20
Output field D:          u8  at output +0x24
Observed payload:        7, 8, or 9 bytes
Wire table RVA:          0x1b0b6d0
Wire table section:      .rdata
```

### 22.2 Header 与 wire 解码

outer decoder 消费第一个 byte 的 bit 0；五场 559,980 条全部为 `0`，进入 inner decoder。
bit 0 为 `1` 的 shared-default 分支在当前样本没有出现，候选语义层主动拒绝该分支，快速
wire decoder 只把严格单 byte `01` 结构保留为四个默认零值。

inner decoder 使用后续两个 byte 的 12-bit header：

| bits | 字段 | 已确认的特殊 tag |
| --- | --- | --- |
| `0..2` | field A u32 | `7 -> 2`、`4 -> 1`、`2 -> 0xffffffff`、`3 -> 0` |
| `6..8` | field B u32 | `3 -> 1`、`6 -> 0xffffffff`、`1 -> 2`、`0 -> 0` |
| `3..5` | field C f32 | `1 -> 2.0`、`2 -> -1.0`、`4 -> 1.0`、`5 -> 0.0` |
| `9..11` | field D u8 | `2 -> 1`、`0 -> 2`、`5 -> 0`、`3 -> 255` |

非特殊 A/B 是最多 5 bytes 的 7-bit varint；A 使用 rotate、XOR `0x75`、bit shuffle、
`+0x19` 和 rotate，B 使用 `0x1b0b6d0` table、rotate、XOR 和加法。非特殊 C 固定消费
4 bytes，经两次 table lookup、bit shuffle 后按 big-endian byte accumulation 形成最终
IEEE-754 bits。非特殊 D 消费一个 byte，经 NOT、两次 table lookup、rotate 和减法恢复。
解析器检查 header、字段截断、varint u32 溢出和 trailing bytes。

### 22.3 候选事件输出

目标场第一条真实记录：

```json
{
  "stream": "keyframe",
  "timestamp": 0.0,
  "packetId": 491,
  "param": 1073741998,
  "payloadLength": 7,
  "semantic": {
    "decodeStatus": "candidate",
    "kind": "opcode_01eb_candidate",
    "fields": {
      "candidateKind": "playerItemGroupStateRecord",
      "blockParam": 1073741998,
      "fieldAValue": 5247418,
      "itemGroupHash": 5247418,
      "itemGroupHashAlgorithm": "fnv1a32-lowercase",
      "fieldASemanticRole": "itemGroupKeyHash",
      "fieldBValue": 0,
      "fieldBSemanticRole": "unresolved",
      "fieldCValue": 0.0,
      "fieldCBitsHex": "0x00000000",
      "fieldCSemanticRole": "unresolved",
      "fieldDValue": 1,
      "fieldDSemanticRole": "itemGroupRuntimeValueOrLimit",
      "blockParamIsPlayer": true,
      "playerIndex": 0,
      "semanticRole": "unresolved"
    }
  }
}
```

这个 `itemGroupHash` 是已确认映射，不是基于数值范围的猜测；整个 record 的候选状态来自
field D 的运行时职责和 B/C 的未使用通用字段尚未完全命名。

### 22.4 五场结构证据

| 观测 | 数量 / 结果 |
| --- | ---: |
| `0x01eb` block | 559,980 |
| stream | 559,980 条全部为 `keyframe` |
| payload 长度 7 / 8 / 9 | 50,490 / 503,370 / 6,120 |
| 玩家 param / 非玩家 param | 559,980 / 0 |
| 玩家 × keyframe 组 | 1,530 |
| 每组记录数 | 1,530 / 1,530 组都严格为 366 |
| 每组唯一 field A | 1,530 / 1,530 组都严格为 366 |
| field A 顺序 signature | 全部只有 1 种 |
| 唯一 wire payload | 1,552 |
| field B | 559,980 条全部为 `0` |
| field C | 559,980 条全部为 `0.0` |
| field D 唯一值 | `0 / 1 / 2 / 99 / 255` |
| 均匀 payload 对 Unicorn | 256 / 0 mismatch |

field D 总分布为：`1 = 459,834`、`255 = 82,670`、`0 = 8,296`、`99 = 7,650`、
`2 = 1,530`。这个分布本身不足以命名，但 Data Dragon 给出了独立的目录证据。

### 22.5 Data Dragon 目录闭环

使用与客户端相同补丁的
[Data Dragon 16.14.1 item.json](https://ddragon.leagueoflegends.com/cdn/16.14.1/data/en_US/item.json)：

```text
catalog group records:                 368
case-insensitive duplicate IDs:          2
unique lowercase group IDs:            366
unique FNV-1a32 hashes:                 366
hash collisions:                         0
observed field-A keys matched:      366 / 366
time-zero D vs MaxGroupOwnable: 18,300 / 18,300
```

算法是对 item group `id.lower()` 的 UTF-8 bytes 做标准 32-bit FNV-1a。366 个目录 ID 中
251 个是数字 item group，例如 `3072 -> 0x9ecc63b3`；115 个是命名组，例如：

```text
Boots             -> 0xfffa7852
Consumable        -> 0x02127692
Trinket           -> 0x7510a868
SupportItems      -> 0x86e9a5ac
ControlWardItems  -> 0x77fe7534
StopwatchGroup    -> 0x9372d7eb
```

time-zero 的 field D 与 `MaxGroupOwnable` 完全一致，包括 `-1` 按 u8 表示为 `255`。运行中
只有六个 key 出现与目录默认值不同的记录：

| group | hash | time-zero | 运行期值 |
| --- | --- | ---: | --- |
| `WardPink` | `0x056b5c43` | 1 | 0 / 1 |
| `GoldItems` | `0x38fa74a5` | 1 | 0 / 1 |
| `ControlWardItems` | `0x77fe7534` | 1 | 0 / 1 |
| `SupportItems` | `0x86e9a5ac` | 255 | 0 / 1 / 255 |
| `StopwatchGroup` | `0x9372d7eb` | 1 | 0 / 1 |
| `Boots` | `0xfffa7852` | 1 | 0 / 1 |

目标场最终 keyframe 中，`Boots` 值与十名玩家最终背包是否包含 Boots tag 对齐，
`SupportItems` 也只在两名辅助位的 support item 上为 1；Control Ward 相关值随 keyframe
多次切换。这证明它不是静态目录副本，但仅靠 keyframe 与结算背包仍不足以区分“当前占用数”、
“剩余限制”或内部购买约束状态，所以 field D 保持
`itemGroupRuntimeValueOrLimit`，不升级为正式 inventory count。

### 22.6 重现审计

```powershell
python -m tools.research_opcode01eb replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --item-json "$env:LOCALAPPDATA\RoflLens\rofl-research\ddragon-16.14.1-item-en_US.json" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-01eb-audit.json"
```

候选事件导出：

```powershell
python -m rofllens export-blocks replay.rofl `
  --output item-group-snapshots.jsonl --streams keyframe --opcodes 0x01eb `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"
```

## 23. 玩家物品槽、角色任务与符文状态批次 `0x0214`

`0x0214` 是一个混合类型的玩家状态批次。transport 层已完整恢复 outer vector、嵌套 record、
record 内的 indexed-float vector 和三个尾字段；`recordTypeCode = 5` 已通过 replay metadata
和 Data Dragon 闭环为玩家符文状态；`recordTypeCode = 3` 的 field C 又通过 metadata、
Data Dragon 和五场完整值域审计闭环为物品槽 `0..6 / 8`，field E 闭环为隐式 true 状态
index 的 bitmask，其中槽 8 通过 50 名玩家的 `TEAM_POSITION` 闭环为 2026 峡谷角色任务
状态；`recordTypeCode = 2` 的 selector `0..5` 也通过同一玩家有序 `PERK0..5` metadata 和
Data Dragon 闭环为符文槽状态。selector `63` 又通过五场审计收窄为玩家冠军/脚本专用槽
候选，但不能命名为具体被动、技能或角色任务。由于 type 1、type 2 selector `63`、type 4
和各 index 的专用业务含义仍未知，顶层事件保持
`opcode_0214_candidate / indexedFloatVectorState`；只有验证通过的 type 2 selector `0..5`、
type 3 和 type 5 局部子类型升级为 decoded。

### 23.1 从三层 vtable 恢复结构

外层构造器只初始化 vector wrapper，真正工作分三层：

```text
Opcode:                       0x0214 / 532
Outer constructor:            0xea8750 - 0xea8781
Outer decoder:                0x10f5830 - 0x10f58cb
Outer vector helper:          0x10927c0 - 0x1092907
Outer vector resize:          0x1118da0 - 0x111901c
Nested record decoder:        0x10a54b0 - 0x10a5fe9
Nested entry decoder:         0x10a5110 - 0x10a54af
Nested entry vector resize:   0x1118ba0 - 0x1118d99
Wire table RVA:               0x1b0b9d0
Wire table section:           .rdata
```

外层 output 在 `+0x10` 保存 pointer、`+0x18` 保存 count、`+0x1c` 保存 capacity。outer
record 固定 48 bytes，最终 vtable 为 `0x141b08660`：

| record offset | 类型 | 已确认职责 |
| --- | --- | --- |
| `+0x00` | `u64` | vtable `0x141b08660` |
| `+0x08` | `u32` | record type code，五场只见 `1..5` |
| `+0x10` | pointer | nested entry vector |
| `+0x18` | `u32` | entry count |
| `+0x1c` | `u32` | entry capacity |
| `+0x20` | `u32` | field C；type 2 的 `0..5` 是 perk slot index、`63` 是未映射槽 selector，type 3 时是 inventory slot，type 5 时是 perk ID |
| `+0x24` | `u32` | field D；已验证的 type 2 / 3 / 5 时是玩家对象 ID |
| `+0x28` | `u16` | field E；type 3 时是隐式 true 状态 index mask |

entry 固定 16 bytes，vtable 为 `0x141b08638`：

| entry offset | 类型 | 已确认职责 |
| --- | --- | --- |
| `+0x00` | `u64` | vtable |
| `+0x08` | `u8` | index，五场为 `0..15` |
| `+0x0c` | `f32` | 与 index 对应的运行时值 |

不能直接读取最终 heap snapshot 中的 `+0x20 / +0x24 / +0x28`、entry index 和 float。
客户端 decoder 在写入明文后会逐 byte 原地混淆；例如目标场第一条 record 的最终尾部是：

```text
d7 18 18 18 8c f4 f4 54 3d 3d
```

但 heap write trace 在原地混淆前明确写过：

```text
record type:       3
field C:           8
field D:           0x400000ae
field E:           0
entry count:       16
entry 1 f32 bits:  0x44960000 / 1200.0
```

正式 candidate parser 因此从 write trace 捕获最后一次非 byte 明文写入；entry index 则取
“decoder 明文写入、最终混淆写入”这对 byte writes 中的前一个。vtable、pointer、count、
capacity 和所有 heap 边界仍从最终 snapshot 验证，任意错位都会回退为 unknown。

### 23.2 wire framing 和交错 vector 顺序

outer decoder 先读 1-byte header 的 bit 0。置位时用 table 驱动的 7-bit varint 读取 record
count；每个 record 再读 2-byte header：

| header bits | 字段 |
| --- | --- |
| `3` | field A / record type 是否走 varint |
| `7` | nested entry vector 是否存在 |
| `0..2` | field C tag |
| `8..10` | field D tag |
| `4..6` | field E tag |

entry 使用 1-byte header：bits `0..2` 选择 u8 index 的常量/显式分支，bits `3..5` 选择
f32 的 `-1 / 0 / 1 / 2` 常量或显式 4-byte 分支。显式字段分别经过 rotate、XOR、bit
shuffle 和 `0x1b0b9d0` lookup；field D 还恢复客户端压缩对象 ID 的 bit-30 形式。快速
decoder 检查空 payload、header/字段截断、u16/u32 varint 溢出、vector 数量上限和 trailing
bytes。

最容易写错的是 outer vector 的顺序。`0x10927c0` 不是依次填充 `0..N-1`，而是：

```text
wire record 0 -> vector[0]
wire record 1 -> vector[N-1]
wire record 2 -> vector[1]
wire record 3 -> vector[N-2]
...
```

也就是“首、尾、次首、次尾”向中间收缩。wire decoder 会先按这个规则重排，再输出客户端
vector 的逻辑顺序。一个 3-record 实例在 wire 顺序中对应 field C `1 / 6 / 3`，最终 API
输出必须是 `1 / 3 / 6`。忽略这一步不会造成 parse error，却会静默关联错玩家状态，因此
它有专门的回归测试。

### 23.3 candidate 和已解码子记录

顶层仍为混合 candidate；type 2 的 selector `0..5`、type 3 与 type 5 record 则有局部、
明确的 decoded 状态。type 5 示例：

```json
{
  "decodeStatus": "candidate",
  "kind": "opcode_0214_candidate",
  "fields": {
    "candidateKind": "indexedFloatVectorState",
    "blockParam": 1073741998,
    "recordCount": 1,
    "records": [
      {
        "recordTypeCode": 5,
        "recordKind": "playerPerkState",
        "recordDecodeStatus": "decoded",
        "fieldAValue": 5,
        "fieldASemanticRole": "recordTypeCode",
        "entryCount": 1,
        "entries": [
          {
            "index": 0,
            "value": 887.1428833007812,
            "valueBitsHex": "0x445dc925",
            "valueIsFinite": true
          }
        ],
        "fieldCValue": 8010,
        "fieldCSemanticRole": "perkId",
        "perkId": 8010,
        "fieldDValue": 1073741999,
        "fieldDSemanticRole": "playerObjectId",
        "playerId": 1073741999,
        "playerIndex": 1,
        "fieldEValue": 0,
        "fieldESemanticRole": "unresolved"
      }
    ],
    "semanticRole": "unresolved"
  }
}
```

type 3 / field C `0..6` 输出 `recordKind = "playerItemSlotState"` 和 `inventorySlot`；field C
`8` 保留更具体的 `playerRoleQuestState`，同时输出 `roleQuestInventorySlot = 8`。type 2 / field C
`0..5` 输出 `recordKind = "playerPerkSlotState"` 和 `perkSlotIndex`，但不在 decoder 内复制只有
metadata 才知道的 perk ID。type 1、type 2 / selector `63` 和 type 4 仍输出相同原始字段和
indexed-float entries，但 `recordKind = "unknown"`、`recordDecodeStatus = "candidate"`。这使
AI/研究工具可以使用完整 transport 数据，又不会把尚未闭环的 record 猜成技能、Buff 或属性状态。

### 23.4 五场 transport 证据

| 观测 | 数量 / 结果 |
| --- | ---: |
| `0x0214` block | 261,580 |
| stream | 261,580 条全部为 `gameChunk` |
| 唯一 payload | 256,868 |
| payload 最大长度 | 7,626 bytes |
| nested record | 977,236 |
| 每 block record 数 | `1..177` |
| indexed-float entry | 4,224,953 |
| 每 record entry 数 | `0..5 / 13..16`；最大 16 |
| entry index | 只出现 `0..15` |
| field A / record type | `1 / 2 / 3 / 4 / 5` |
| field D 落在十名玩家 ID | 976,806 / 977,236 |
| field E 唯一值 | 9 个 |
| 确定性 payload 对 Unicorn | 256 / 0 mismatch |

record type 分布：

```text
type 1:   40,769
type 2:   15,198
type 3:  383,579
type 4:      550
type 5:  537,140
```

entry count 主要为 `1`（680,718 条）和 `16`（209,317 条），另有 `0 / 2 / 3 / 4 / 5 /
13 / 14 / 15`。这解释了为什么只看前十个 time-zero payload 会误以为每个 block 只有一条、
每条固定 16 entries；整场样本会出现最多 177 条 record 的大批次。

### 23.5 type 2 符文槽闭环

type 2 的命名关键不是 float 值像不像某个符文，而是 selector 是否能在同一玩家的有序
metadata 中稳定寻址。审计按以下顺序进行：

1. 用 field D 和精确 profile 的 `playerIdStart` 定位十名玩家；
2. 为每名玩家按原顺序保存 `PERK0..5`，不转成 set，避免丢失槽位；
3. 对每条 type 2 record，用 field C 读取同一玩家的 `PERK{fieldC}`；
4. 跨五场统计同一 perk 在不同 metadata 位置出现时，record selector 是否同步移动；
5. 最后才用同补丁 Data Dragon 检查映射出的 ID，不用目录名称反推 wire 字段。

结构和 selector 分布如下：

| type 2 证据 | 数量 / 结果 |
| --- | ---: |
| record | 15,198 |
| field D 是玩家对象 ID | 15,198 / 15,198 |
| field E 为 0 | 15,198 / 15,198 |
| entry index 位于 `0..15` | 15,198 / 15,198 |
| selector `0` | 2,889 |
| selector `1` | 6,975 |
| selector `2` | 3,113 |
| selector `4` | 1,166 |
| selector `5` | 91 |
| selector `63` | 964 |
| selector `0..5` 映射到同玩家 `PERK0..5` | 14,234 / 14,234 |

样本没有出现 selector `3`，但 `0..5` 是 metadata 的完整六槽域。更强的反证测试来自“同一
perk 跨槽”：如果 field C 是固定的 perk 类别或内部状态码，同一个 ID 不应随玩家配置改变；
实际结果恰好相反：

| perk | metadata/field C 位置 | record 数 |
| --- | --- | ---: |
| Manaflow Band `8226` | `1 / 4` | `168 / 119` |
| Triple Tonic `8313` | `2 / 4` | `157 / 46` |
| Biscuit Delivery `8345` | `2 / 4 / 5` | `635 / 88 / 30` |
| Second Wind `8444` | `2 / 4` | `544 / 42` |

映射得到 22 个唯一 perk ID；22/22 都存在于 Data Dragon，覆盖 14,234/14,234 条 record，
目录外 ID 为零。float 内容也提供了独立的机制一致性检查，例如 Legend: Alacrity `9104`
出现 6–10 的 stack 值，Magical Footwear `8304` 出现 `600 / 1000 / 1400`，Manaflow Band
`8226` 出现 `240 / 250 / 260`。这些值只作为交叉证据；各 perk 的 entry index 仍没有统一
命名。

因此 selector `0..5` 的 record 输出：

```json
{
  "recordTypeCode": 2,
  "recordKind": "playerPerkSlotState",
  "recordDecodeStatus": "decoded",
  "fieldCValue": 4,
  "fieldCSemanticRole": "perkSlotIndex",
  "perkSlotIndex": 4,
  "fieldDValue": 1073741998,
  "fieldDSemanticRole": "playerObjectId",
  "playerIndex": 0
}
```

964 条 selector `63` 只出现在 Bel'Veth、Sejuani、Jarvan IV、Elise 和 Taliyah 样本中，
但它不对应 `PERK0..5` 的任何位置。它可能是英雄或系统专用状态，也可能复用同一 record
容器；在没有独立目录或 gameplay 关联前，decoder 保持 `unknown / candidate`。此外，type 2
与同 block 的 type 5 状态通常不逐字段相同，二者不能合并成一份状态：type 2 已确认的是
“符文槽位置”，type 5 已确认的是“具体 perk ID”。

### 23.6 type 3 物品槽与 field E bitmask 闭环

这一步没有把 `0..6` 仅凭数值外形命名为槽位，而是使用三条相互独立的证据链：

1. 383,579 条 type 3 record 全部指向十名玩家，field C 的完整值域严格为
   `0 / 1 / 2 / 3 / 4 / 5 / 6 / 8`，不存在其他 selector；
2. 五场 50 名玩家全部存在 field C `6` 状态；同一批玩家的 metadata `ITEM6` 只出现
   `3340 / 3363 / 3364`，与 Data Dragon 的 `Stealth Ward / Farsight Alteration / Oracle Lens`
   一一对应，50/50 全部带 `Trinket` tag；
3. 五场 50 名玩家也全部存在 field C `8`，且它的初始化状态严格按角色任务分组；metadata
   同时给出 `ROLE_BOUND_ITEM`，50/50 都能在同补丁 item.json 中找到。

最终统计如下：

| type 3 证据 | 数量 / 结果 |
| --- | ---: |
| record | 383,579 |
| field D 是玩家对象 ID | 383,579 / 383,579 |
| selector 属于 `0..6 / 8` | 383,579 / 383,579 |
| 可见槽 `0..6` record | 159,010 |
| 隐藏角色任务槽 `8` record | 224,569 |
| 具有槽 6 状态的玩家 | 50 / 50 |
| 具有槽 8 状态的玩家 | 50 / 50 |
| metadata `ITEM6` 是 Data Dragon Trinket | 50 / 50 |
| metadata 可见槽 / 非空终局槽 | 350 / 315 |

状态 entry 还有一层容易漏掉的编码。type 3 的 field E 只出现：

```text
0, 1, 17, 32, 48, 49, 64, 65, 97
```

把非零值视作 bitmask 后，置位 bit 的编号在 383,579 条记录中从不与显式 float entry 的
index 重叠。例如 `97 = 0b1100001` 表示 index `0 / 5 / 6` 为隐式 true，同一 record 的
13 个显式 entry 正好是 `1 / 2 / 3 / 4 / 7..15`。五场完整审计为：

| field E 审计 | 数量 / 结果 |
| --- | ---: |
| 非零 mask record | 13,022 |
| 隐式 true index 总数 | 17,212 |
| 与显式 entry index 重叠 | 0 |
| 显式 index 超出 `0..15` | 0 |
| 合并后严格覆盖 `0..15` 的完整快照 | 20,344 |

因此 type 3 record 输出 `fieldESemanticRole = "implicitTrueStateMask"` 和
`implicitTrueStateIndexes`。显式 entry 继续原样保留；`logicalStateEntryCount` 只给出二者合并
后的条数，不复制一份巨大的合并数组。若未来精确 profile 中出现 bit/index 重叠或 index
越界，该条 record 会保留 raw 字段并降级为 candidate，不会静默套用 16.14 结论。

一条完整的槽 6 状态可表示为：

```json
{
  "recordTypeCode": 3,
  "recordKind": "playerItemSlotState",
  "recordDecodeStatus": "decoded",
  "fieldCValue": 6,
  "fieldCSemanticRole": "inventorySlot",
  "inventorySlot": 6,
  "fieldEValue": 97,
  "fieldESemanticRole": "implicitTrueStateMask",
  "implicitTrueStateIndexes": [0, 5, 6],
  "entryCount": 13,
  "logicalStateEntryCount": 16
}
```

这里仍有一个重要边界：opcode 给出的是“槽内物品的运行状态”，不是物品 ID 或购买事件。
没有主动状态的普通装备可能完全没有 type 3 record；物品卖出或换槽后，旧状态也可能留在
最后一次快照中。因此 parser 不把 record 出现/消失翻译成 `purchase`、`sale` 或 `move`。

### 23.7 type 3 / inventory slot 8 的角色任务语义闭环

解析没有从数值外形直接猜名称，而是按以下顺序做跨数据源关联：

1. 用 field D 与 `playerIdStart` 把 record 归到十名玩家；
2. 只选择 `recordTypeCode = 3 / inventorySlot = 8` 的第一份 `0..15` 完整向量，避免把后续 delta
   当成初始化状态；
3. 用同一玩家 metadata 的 `TEAM_POSITION` 分组，不使用英雄名称、队伍或对局顺序；
4. 在五场 50 名玩家上检查每个位置是否得到唯一且完全一致的向量；
5. 再检查 metadata 的 `2026_S1A1_SR_RoleQuestComplete`，并沿时间观察 index 0 向位置对应
   阈值增长及完成后的状态切换。

结果为 224,569 条该子类型 record，field D 224,569/224,569 全部是玩家对象 ID，field E
224,569/224,569 全部为零。50 名玩家均存在完整初始化向量，并与 `TEAM_POSITION` 50/50
精确匹配：

| `TEAM_POSITION` | 初始 entries `0..6` | 玩家数 |
| --- | --- | ---: |
| `TOP` | `0, 1200, 0.5, 15, 12.5, 30, 10` | 10 |
| `JUNGLE` | `0, 35, 0, 0, 0, 0, 0` | 10 |
| `MIDDLE` | `0, 1350, 0.5, 25, 12.5, 30, 10` | 10 |
| `BOTTOM` | `0, 1350, 0.75, 15, 12.5, 30, 10` | 10 |
| `UTILITY` | `0, 400, 0, 0, 0, 0, 0` | 10 |

entries `7..15` 在这 50 份初始化向量中全部为零；50/50 metadata 玩家同时记录角色任务已
完成。这一结果跨英雄、队伍和五场对局保持一致，足以把该子类型升级为
`playerRoleQuestState / decoded`。但它不等于已经命名每个 float：完成任务后同一个 16 槽
状态会切换或复用，例如 TOP、MIDDLE 和 UTILITY 的最终向量不再保持初始化模板。因此 API
保留全部 index/value，只确认 record 级语义和 `roleQuestInventorySlot = 8`，不把 index 0/1 永久
命名为 progress/target。

局部 decoded 输出仍保留每个原始 float：

```json
{
  "recordTypeCode": 3,
  "recordKind": "playerRoleQuestState",
  "recordDecodeStatus": "decoded",
  "fieldCValue": 8,
  "fieldCSemanticRole": "inventorySlot",
  "inventorySlot": 8,
  "roleQuestInventorySlot": 8,
  "fieldDValue": 1073741998,
  "fieldDSemanticRole": "playerObjectId",
  "playerIndex": 0,
  "entryCount": 1,
  "entries": [
    {"index": 0, "value": 1.9260520935058594, "valueBitsHex": "0x3ff688e0"}
  ]
}
```

### 23.8 type 5 的符文语义闭环

对每条 type 5 record，用 field D 定位十名玩家，再把 field C 与该玩家 metadata 比较：

| type 5 证据 | 数量 |
| --- | ---: |
| type 5 record | 537,140 |
| field D 是玩家对象 ID | 537,140 / 537,140 |
| 命中该玩家 `PERK0..5` | 468,995 |
| 命中该玩家 `STAT_PERK_0..2` | 51,620 |
| metadata 直接命中合计 | 520,615 / 537,140（96.9235%） |
| 客户端内部/兼容 perk ID | 16,525 |

使用官方
[Data Dragon 16.14.1 runesReforged.json](https://ddragon.leagueoflegends.com/cdn/16.14.1/data/en_US/runesReforged.json)
进一步得到：62 个目录 rune 中，本次样本观察到 52 个；这 52 个 ID 覆盖的 468,995 条记录
与 `PERK0..5` 命中数完全一致。Data Dragon 不包含 stat shards，因此 `5001 / 5005 /
5008 / 5011` 等由 metadata 的 `STAT_PERK_0..2` 独立确认。目录文件 SHA-256 为：

```text
9dfbb7a6ef1859e14786a217d9506d43019c8ba5dab725a42c196750e9debf9b
```

其余 13 个 ID 为 `8004 / 8006 / 8007 / 8109 / 8114 / 8115 / 8127 / 8205 / 8207 /
8208 / 8318 / 8415 / 8416`。它们与已选符文 record 使用相同 type、玩家 ID、entry 结构和
更新节奏，但不在当前 Data Dragon 公开目录中，因此文档称其为“客户端内部或兼容 perk
ID”，不强行附会旧符文名称。

五场共有 `5 × 10 × 6 = 300` 个最终已选普通符文。解析器为 300/300 全部找到最终 type 5
状态；377 个非零 `PERK*_VAR1..3` 中有 316 个能直接在最终 entries 中找到截断到整数后相同
的运行值。剩余值不是 transport 失败，而是符文特定的换算，例如某些 metadata 以百分比、
累积/结算值或多个 entry 的组合表示。几个可人工核对的例子：

```text
Aftershock 8437:
  metadata VAR1 / VAR2 = 1299 / 941
  final entry 0 / 1   = 1299.0815 / 941.8475

Triumph 9111:
  metadata VAR1 / VAR2 = 2233 / 360
  final entry 0 / 1   = 2233.6282 / 360.0

Cut Down 8017:
  metadata VAR1        = 2748
  final entry 0        = 2748.0
```

这些是独立于 opcode 数值范围的闭环：玩家归属、perk ID 和运行值同时与结算 metadata 对齐，
足以把 type 5 升级为 `playerPerkState`。

### 23.9 type 1、type 2 selector 63 和 type 4 的去重审计

- type 1 共 40,769 条，field E 全为 0，40,339 条指向玩家、430 条指向非玩家对象；按时间、
  field C/D/E 和完整 entries 去除完全相同的网络广播后，只剩 7,043 条逻辑记录。field C
  出现 74 个值，不能把它当成固定 perk ID。
- 九名选择 Manaflow Band `8226` 的玩家全部出现 entry 0 为 `25.0` 的 type 1 记录，共
  1,022 条，且没有未选择玩家命中；但这些记录横跨 24 个 field C selector。这证明 type 1
  能承载符文公式常量，也同时证明 field C 是动态槽，不是 Manaflow 的固定编号。
- Magical Footwear `8304` 的 `600.0` 关联不闭环：17 名选择玩家只有 9 名出现，另有一名
  未选择玩家也出现，共 178 条。因此 `600` 只能保留为相关常量，不能拿来解码 perk。
- type 2 selector `63` 共 964 条，全部指向玩家、field E 全为零，所有 entry index 都在
  `0..15`；entry count 只出现 `1 / 2 / 16`。按 timestamp、完整 record 和所有 entry 的
  float bits 精确去除网络广播后，得到 263 条逻辑记录，multiplicity 为
  `1 / 5 / 6 / 11`。
- 五场各只有一名玩家出现 selector `63`：`JarvanIV/JUNGLE` 79 条、
  `Taliyah/BOTTOM` 39 条、`Belveth/JUNGLE` 658 条、`Elise/UTILITY` 64 条、
  `Sejuani/MIDDLE` 124 条。它跨四种位置，直接反证“打野角色任务”；它也没有
  `PERK0..5` 槽位，反证“第七个普通符文槽”。
- 各英雄的向量和值域显著不同：Taliyah 的 index 0 恒为 `0.1`，Elise 主要为
  `2 / 3 / 4`，Belveth 有 88 个唯一向量并持续增长。现有证据只允许输出 candidate 级
  `playerUnmappedSlotState / playerChampionOrScriptSpecificState`，不能进一步命名为
  passive、spell、stack 或某个冠军机制。
- type 4 共 550 条，全部指向玩家、field C/E 为 0，entries 严格为 index `0..15` 的 16 个
  零值，且每条前一 record 都是 type 3、后一 record 都是 type 5。
- “每场每玩家 11 条”不是 11 个业务状态。每场最早时间点有 11 个 block：蓝方五人列表
  重复 5 次、红方五人列表重复 5 次、全体十人列表 1 次，因此每名玩家同一逻辑快照出现
  6 次。之后每名玩家还有 1 次逻辑快照，各被复制为 5 个 block。五场 550 条原始记录精确
  折叠为 100 个逻辑快照，即每场每玩家 2 个；multiplicity 严格为 50 个 `6` 和 50 个 `5`。
- decoder 因此只输出 candidate 级 `playerZeroIndexedStateSnapshot`，不会把广播副本当作状态
  变化，也不会猜 type 4 的业务分类。
- type 3 的 selector 和 implicit-true mask 已确认，但 index `0..15` 的具体职责随物品变化；
  不能统一命名为 charges、cooldown、damage 或 duration。
- entries 的 index 和 float 是已确认 transport 字段；不同 perk 对各 index 的业务定义不同，
  不提供一套虚假的通用 `damage / stacks / duration` 名称。
- 顶层 block param 在五场只与 81 条 record 的 player ID 相同，不能代替 record field D。

### 23.10 重现审计

```powershell
python -m tools.research_opcode0214 replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --runes-json "$env:LOCALAPPDATA\RoflLens\rofl-research\ddragon-16.14.1-runesReforged-en_US.json" `
  --item-json "$env:LOCALAPPDATA\RoflLens\rofl-research\ddragon-16.14.1-item-en_US.json" `
  --unicorn-samples 256 `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-0214-audit.json"
```

只重跑 type 1、type 2 selector `63`、type 4 去重和常量关联，不需要客户端 exe：

```powershell
python -m tools.research_opcode0214_unknowns replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-0214-unknowns-five-games.json"
```

候选批次导出：

```powershell
python -m rofllens export-blocks replay.rofl `
  --output perk-state-batches.jsonl --streams gameChunk --opcodes 0x0214 `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"
```

当前五场报告：

```text
%LOCALAPPDATA%\RoflLens\rofl-research\opcode-0214-audit-five-games.json
%LOCALAPPDATA%\RoflLens\rofl-research\opcode-0214-unknowns-five-games.json
```

selector `63` 的 record 级输出约定：

```json
{
  "recordKind": "playerUnmappedSlotState",
  "recordDecodeStatus": "candidate",
  "candidateKind": "playerChampionOrScriptSpecificState",
  "unmappedSlotSelector": 63,
  "fieldCSemanticRole": "unmappedSlotSelector"
}
```

只有 `recordTypeCode == 2`、field D 是玩家、selector 为 `63`、field E 为零且所有 index
位于 `0..15` 时才增加上述标注；越界样本会保留原始字段并增加 `semanticIssue`，不会升级
候选类型。

## 24. 对象生命周期分支 marker 候选 `0x02ab`

`0x02ab` 的客户端构造和 decoder 很短，没有可恢复的业务字段：

```text
Opcode:                  0x02ab / 683
Constructor:             0xe7f720 - 0xe7f747
Decoder:                 0xef3e10 - 0xef3e23
Payload:                 empty
```

专用 decoder 只验证 payload 必须严格为空，并保留 block param：

```json
{
  "decodeStatus": "candidate",
  "kind": "opcode_02ab_candidate",
  "fields": {
    "candidateKind": "objectLifecycleBranchMarker",
    "blockParam": 1073743408,
    "payloadLength": 0,
    "rawPayloadHex": "",
    "semanticRole": "unresolved"
  }
}
```

### 24.1 两遍关联审计

`tools/research_opcode02ab.py` 先单独扫描 marker，再只解码同 param 或邻近时间窗口中的
`0x019b / 0x03c3 / 0x02ef / 0x0357 / 0x0278`。这样既能重现跨 opcode 关系，也避免把
五场全部 302,290 条 combat candidate 一次性加载并执行 Unicorn。

五场 `16.14.794.5912` 固定样本结果：

| 观测 | 数量 | 可得结论 |
| --- | ---: | --- |
| `0x02ab` marker | 973 | 样本总量 |
| 非空 payload | 0 | 空 payload 是稳定结构约束 |
| 同 param、同时间 `0x019b` end | 703 | 与对象生命周期结束分支强相关 |
| 前 500ms 内同 param `0x03c3` start | 725 | 多数可追溯到近期对象创建 |
| 全场曾出现同 missileId | 786 | 只能说明 ID 集合重叠，不能单独证明因果 |
| 前 10s 已有同 ID missile | 782 | 大多数 marker 可追溯到既有 missile |
| 前 500ms 创建同 ID missile | 635 | 最强的 missile 时间关联 |
| 同 param、同时间 `0x0357` block | 269 | block param 层面相关 |
| 同时间 vector 记录 objectId 等于 marker param | 0 | 反证：不能把 vector 坐标当作 marker 目标坐标 |
| 前后 50ms 内 combat block | 4,066 | 战斗密集时背景事件很多 |
| 有同时间 combat 的 marker | 611 | 时间重合本身不足以证明命中 |
| 有 missile hash 匹配 combat source hash 的 marker | 112 | 只有部分样本支持 spell/result 关联 |
| 同时间且 hash 匹配的 marker | 83 | 不足以把全部 marker 命名为 hit/impact |
| combat source ID 匹配 missile source/owner 的 marker | 194 | 仍是部分覆盖，不是稳定语义 |

审计还发现目标场有一个 param 只在 marker **之后**约 `2.605s` 才作为 missileId 出现。
因此报告把 `paramSeenAsMissileId`、`priorMissileWithin10s` 和
`missileCreatedWithin500ms` 分开，防止把对象 ID 后续复用误判成当前 marker 的来源。

结论：`objectLifecycleBranchMarker` 是当前证据允许的最窄候选名。它不能升级为
`missile_impact`、`hit` 或 `damage`；这些语义必须等到分支函数、目标对象和结果 packet
能在多种英雄/技能上稳定闭环后再确认。

重跑完整审计：

```powershell
python -m tools.research_opcode02ab replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-02ab-audit.json"
```

导出候选事件：

```powershell
python -m rofllens export-blocks replay.rofl `
  --output opcode-02ab-candidate.jsonl --streams gameChunk --opcodes 0x02ab `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"
```

## 25. 移动路径 `0x022c`

当前 profile：

```text
Opcode:              0x022c / 556
Decoder entry RVA:   0x1039ba0
Decoder end RVA:     0x1039fab
Payload pointer:     output + 0x18
Payload size:        output + 0x20
```

decoder 输出可能串联多条路径，每条记录开头：

```text
u16 parsing_type
u32 entity_id
f32 speed
[optional byte when parsing_type bit 0 is set]
delta bitmap
encoded coordinates
```

路径点数量来自 `(parsing_type & 0xff) >> 1`。第一个坐标为 u16，后续坐标由 bitmap 决定
使用 u8 delta 还是新的 u16。地图坐标转换：

```text
x = signed16(encoded_x) * 2 + 7358
y = signed16(encoded_y) * 2 + 7412
```

防御性校验：

- speed 必须有限且位于 `0..5000`；
- 路径点数不能为 0；
- bitmap 和坐标不能截断；
- decoder 返回的全部字节必须恰好组成一条或多条完整路径；
- entity ID 落在 `playerIdStart..playerIdStart+9` 时才标记 `isPlayer=true`。

验证：五场 16.14 回放，每场抽取 20 个 movement block，共得到 252 条路径，零字段错误。

## 26. 对象和眼位 `0x0226`

当前 profile：

```text
Opcode:                 0x0226 / 550
Decoder entry RVA:      0x10352e0
Decoder end RVA:        0x1037cdb
Internal name ptr/len:  output + 0x38 / 0x40
Display name ptr/len:   output + 0x50 / 0x58
Owner ID:               output + 0x6c, first non-byte write
Entity ID:              output + 0x84, first non-byte write
X:                      output + 0x28, write count 4
Y:                      output + 0x30, write count 4
```

字段经过客户端的逐字节混淆写入，最终 output 内存并不总是明文。因此坐标、ID 和 owner
不是读取最终 bytes，而是记录写入序列。write count 与参考实现保持一致：1 字节写入不计数，
`write count 4` 表示目标偏移的第 5 次非 byte 写入。

名称由 decoder 复制到私有 heap，再通过 output 中的 pointer/length 读取。字符串最大 256
字节，必须完整落在私有 heap 且是合法 UTF-8。

已确认的视野对象：

| internal name | 语义 |
| --- | --- |
| `YellowTrinket` | stealth ward spawn |
| `SightWard` | sight ward spawn |
| `JammerDevice` | control ward spawn |
| `BlueTrinket` | farsight ward spawn |
| `S5Test_WardCorpse` | ward destroy marker |

`S5Test_WardCorpse` 是新的对象生成，不携带被移除眼位的直接 entity ID。因此底层事件只写
`destroy_marker`，不会声称它就是原眼位的 destroy packet。

多回放验证：

| Game ID | `0x0226` blocks | 视野生成对象 | 尸体标记 | 解码错误 |
| --- | ---: | ---: | ---: | ---: |
| `KR_8306192899` | 2,361 | 189 | 364 | 0 |
| `KR_8301706226` | 3,154 | 273 | 514 | 0 |
| `KR_8301824424` | 2,932 | 197 | 370 | 0 |
| `KR_8306239966` | 1,474 | 211 | 400 | 0 |
| `KR_8305643709` | 1,206 | 90 | 156 | 0 |
| 合计 | 11,127 | 960 | 1,804 | 0 |

## 27. 眼位生命周期

`VisionLifecycleTracker` 在已验证的对象事件之上做显式的派生分析：

1. 眼位生成时按三位小数坐标加入活动集合。
2. 收到尸体标记时，先在相同坐标寻找活动眼位。
3. marker owner 非 0 时优先匹配相同 owner，否则选择该坐标最新的活动眼位。
4. 输出 `vision_ward_removed`，同时保留原眼位 ID 和尸体 marker ID。
5. 重复尸体 marker 不丢弃，输出 `vision_destroy_marker_unmatched`。
6. 文件结束后仍未匹配的眼位输出 `vision_ward_active_at_end`。

配对输出明确包含：

```json
{
  "kind": "vision_ward_removed",
  "entityId": 1073742438,
  "destroyMarkerEntityId": 1073742531,
  "ownerId": 1073742006,
  "placedAt": 32.2118,
  "removedAt": 46.5418,
  "duration": 14.33,
  "x": 13108.0,
  "y": 2036.0,
  "association": {
    "method": "coordinate_latest_active",
    "coordinatePrecision": 3,
    "directIdMatch": false
  }
}
```

这是经过样本验证的关联规则，不是 packet 中存在的直接外键。AI 或统计模型可以根据需要
保留、重新匹配或排除 `unmatched` 记录。

## 28. 属性公式输出 `0x006d`

### 28.1 真实包名和 opcode 证据

客户端 RTTI 包含 `PKT_S2C_StatFormulaOutputs_s`。静态注册链为：

```text
RTTI type descriptor:       0x1e625d0
_Target_type:               0x2c4930
std::function constructor:  0x240a70
registration callsite:      0x253471
registration helper:        0x2435d0, mov r8d, 0x6d
dispatcher registration:    0x6f78b0
factory jump table:         0xeeab44
factory[0x006d]:            0xedc5d5 -> constructor 0xea2170
packet decoder:             0xf11ad0
consumer:                   0x2981b0 -> formula store 0x9ba4f0
```

这是一次重要的纠错：`0x0214` 虽然也携带大量 indexed float，但它的 nested record 是
`0x30` 字节并包含最多 16 个 indexed float；真实 `StatFormulaOutputs` handler 消费的是
`0x20` 字节 record 和四项 float。两者不是同一个 packet。

### 28.2 wire 和事件结构

`0x006d` 外层是 record vector 加一个 object ID；每条 record 包含 selector 和 float vector：

```text
packet + 0x10: record pointer
packet + 0x18: record count
record size:   0x20
record + 0x08: float pointer
record + 0x10: float count
record + 0x18: selector
packet + 0x20: object ID
```

纯 Python decoder 会恢复为：

```json
{
  "kind": "stat_formula_outputs",
  "decodeStatus": "decoded",
  "fields": {
    "packetName": "PKT_S2C_StatFormulaOutputs_s",
    "blockParam": 1073741998,
    "objectId": 1073741998,
    "matchesBlockParam": true,
    "formulaCount": 1,
    "formulas": [
      {
        "statSelector": 3,
        "statSemanticRole": "unresolved",
        "values": [1.06, 1.0, 0.06, 0.0]
      }
    ]
  }
}
```

`objectId` 有 67,021/68,807 条与 block param 完全相同；其余只相差 `0x100` 的整数倍，
68,807/68,807 条低字节相同，说明 envelope 可能携带更新后的 generation。解析器同时保留
两个值，不用 block param 覆盖 payload 字段。

### 28.3 五场验证和语义边界

- 五场共 68,807 个 block，68,807/68,807 各含一条 record；
- 68,807/68,807 条 record 都含四个有限 float，selector 全为 `3`；
- SHA-256 确定性抽取 256 个 payload，与精确 16.14 profile 缓存 section 的 Unicorn 输出
  逐字段零差异；缓存 section 自身也逐个校验 SHA-256；
- 57,430 条向量为 `[1, 1, 0, 0]`，11,057 条为全零；其余 320 条全部属于四名玩家，
  增量只出现 `0.02 / 0.04 / 0.06 / 0.08 / 0.12`，且始终满足第一项约等于第二项加第三项、
  第四项为零。

这些证据足以确认 packet 和四项公式结构，但还不足以把 selector `3` 命名为某个具体属性，
也不足以给四个槽强行命名 `base/flat/percent/final`。字段因此是 decoded transport/packet
语义，内部 stat 名仍明确标记 `unresolved`。

重现审计：

```powershell
python -m tools.research_opcode006d replay1.rofl replay2.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe" `
  --unicorn-samples 256 `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\opcode-006d-audit-five-games.json"
```

如果实时客户端已经更新，研究脚本只会离线执行 profile 内按 hash 校验的旧 section；普通
CLI/网页语义解码仍要求实时 exe SHA-256 与 profile 完全匹配，不会把旧 RVA 用到新客户端。

### 28.4 RTTI 到 opcode 的可重复静态映射

`tools/research_packet_rtti.py` 把此前的手工身份追踪固化为只读工具。它按以下顺序恢复：

1. 校验 profile 中 `.text/.rdata/.data` 每个缓存 section 的 SHA-256；
2. 从 MSVC RTTI TypeDescriptor 字符串中找出 `PKT_*` 类型，不假设都有 `S2C_` 前缀；
3. 找到返回该 TypeDescriptor 的短 `_Target_type` 函数；
4. 由 `_Target_type` 指针在 `std::function` vtable 的 `+0x18` 位置反推出 vtable；
5. 同时处理独立 wrapper 和内联 wrapper，定位 `mov r8d, opcode` 后对
   `0x6f78b0` dispatcher 的调用；
6. 独立读取 `0xeeab44` factory 表，恢复分支、分配大小、构造器、packet vtable、decoder、
   packet size 和 category。

当前精确 16.14 缓存含 327 个带 packet 名的 RTTI descriptor，其中 254 个以
`PKT_S2C_*` 命名。工具恢复出 320 个注册 descriptor：247 个 `S2C` 和 73 个没有方向前缀的
generic packet，折叠为 316 个 opcode bucket。同一 opcode 可以有多个组件 handler，输出会
保留每个 RTTI 名和链路，而不是覆盖。关键结果为：

```text
0x006d -> PKT_S2C_StatFormulaOutputs_s
0x0081 -> PKT_S2C_SetInventory_Broadcast_s
0x0091 -> PKT_S2C_SetItemDataValueValue_s
0x01eb -> PKT_S2C_SetItemGroupData_Broadcast_s
0x0278 -> PKT_UnitApplyDamage_s
0x0214 -> ordinary registration not found
```

因此不能把前三个 inventory/stat 名借给 `0x0214`。factory 仍独立确认 `0x0214` 存在：

```text
factory entry:    0xeeb394 -> branch 0xee1fd5
allocation size:  0x20
constructor:      0xea8750
packet vtable:    0x1b08688
decoder:          0x10f5830
packet size:      0x20
category:         3
```

“普通注册未发现”只说明它没有进入本工具扫描的 `0x6f78b0` event bus；它很可能走 replay、
replication 或其他专用消费路径，不能写成“客户端不消费”。重现命令：

```powershell
python -m tools.research_packet_rtti `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --opcode 0x006d --opcode 0x0081 --opcode 0x0091 --opcode 0x01eb `
  --opcode 0x0278 --opcode 0x0214 `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\packet-rtti-16.14.json"
```

## 29. 技能释放 `0x00c5`

### 29.1 包身份和调用链

精确客户端 `16.14.794.5912` 的 RTTI、dispatcher 和两个独立 consumer 已确认：

```text
Opcode:                 0x00c5 / 197
Packet:                 PKT_NPC_CastSpellAns_s
Packet object size:     0x148 / 328
Constructor:            0xe7e460 - 0xe7e527
Wire decoder:           0x10b6980 - 0x10b6cd0
CastInfo normalizer:    0x91f080 - 0x92043f
AI consumer:            0x2923e0
Spellbook consumer:     0x984610
```

Spellbook consumer 使用 normalized `+0xa0` 查找施法对象，并用 normalized `+0x154`
选择技能槽。因此 caster object ID 和 spell slot 不是依据样本频率猜出的字段。

### 29.2 已恢复字段和候选边界

离线执行 exact-profile decoder 后恢复：

| 字段 | 状态 | 说明 |
| --- | --- | --- |
| `casterObjectId` | 已确认 | Spellbook consumer 的对象查找键 |
| `spellChainOwnerObjectId` | 已确认 | 召唤物、代理和多阶段技能的玩家归属 |
| `spellNameHash` | 已确认 | 当前实际技能名称的 lowercase ELF32 hash |
| `sourceName` | 已确认 | 客户端复制出的来源脚本/英雄名称 |
| `spellSlot / spellLevel` | 已确认 | Q/W/E/R、召唤师槽或内部 spellbook 槽，以及当前等级 |
| `castNetId / missileNetId` | 已确认数值 | 可用于稳定去重和后续对象关联 |
| `cooldown / manaCost` | 已确认数值 | 运行时值，不应强行等同 Data Dragon 基础值 |
| `startCastTime` | 已确认 | 与 block timestamp 在样本中亚毫秒对齐 |
| `targets` | 结构已确认 | 目标对象 ID 已恢复；hit-result 枚举标签仍为 candidate |
| `secondarySpellHashCandidate` | candidate | 普通主技能常等于主 hash，重施法和代理分支会不同 |
| `rawPositions[3]` | candidate | 三个 3D vector 均可稳定恢复，但 source/target/end 标签未闭环 |
| `directionCandidate` | candidate | 数值稳定，业务角色尚未独立验证 |
| designer timing / flags | candidate | 保留原值和候选标签，不参与正式统计 |

一次重要纠错是 `+0x9c` 不能叫“spell hash 重复副本”。Twitch Q 等普通分支中它与
`spellNameHash` 相同，但 LeBlanc W return、Lee Sin 二段技能、Pantheon 代理对象等合法
分支会不同。解析器现在同时输出两个值和相等标记，不再因不相等丢弃事件。

示例，Twitch Q：

```json
{
  "sourceName": "Twitch",
  "casterObjectId": 1073742007,
  "spellChainOwnerObjectId": 1073742007,
  "spellNameHash": 217956643,
  "spellSlot": 0,
  "spellSlotName": "Q",
  "spellLevel": 1,
  "cooldown": 16.0,
  "manaCost": 40.0,
  "startCastTime": 29.439634,
  "castNetId": 1073742409,
  "missileNetId": 1073742408
}
```

`ELF32-lowercase("TwitchHideInShadows") = 0x0cfdc123`，Data Dragon 16.14.1 同时给出
Twitch Q 的 cooldown `16` 和 cost `40`，与该事件完全一致。

### 29.3 五场全量验证

五场 `16.14.794.5912` 回放的所有 gameChunk `0x00c5` 均经过客户端 decoder：

| 指标 | 数量 |
| --- | ---: |
| transport blocks | 28,173 |
| 解码成功 | 28,173 |
| 解码失败 | 0 |
| 去重后逻辑事件 | 27,207 |
| 语义重复广播 | 966 |
| 可归属到十名玩家的事件 | 28,035 |
| caster 本身是玩家 | 22,713 |
| `block param == caster` | 26,755 |
| secondary hash 等于主 hash | 19,469 |
| 未归属内部对象事件 | 138 |

每场前 12 个玩家归属事件组成的 600 条时间样本中，`block timestamp - startCastTime`
全部位于 `-0.000495..0.000506` 秒。15,452 个 QWER slot 事件中，12,818 个至少由主 hash
或 secondary hash 命中同英雄、同槽 Data Dragon spell ID。剩余主要覆盖重施法、变身、
复制技能和内部技能，不会被强制改写为基础 spell ID。

QWER 逻辑事件与结算 `SPELL1_CAST..SPELL4_CAST` 在 50 名玩家中有 11 名四槽完全一致，
其他玩家通常接近但并非全部相等；Aurora、Elise、Ryze、Sylas 等多阶段或变身技能差异更大。
因此 `CastSpellAns` 可以称为服务器确认的技能事件，但不能称为完整的客户端按键计数。

### 29.4 分析就绪导出

`SpellEventTracker` 使用
`casterObjectId + castNetId + spellSlot + spellNameHash` 去除重复广播；只有 `castNetId=0` 时
才使用 missile ID 和 start time 兜底。它优先按
`spellChainOwnerObjectId`、其次按 caster 关联 ROFL metadata participant。输出包含 Riot ID、
英雄、队伍、归属方法和完整 decoder 字段：

```powershell
python -m rofllens export-spells replay.rofl `
  --output spells.jsonl --players-only --qwer-only `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"
```

不加 `--qwer-only` 会保留召唤师槽、自动攻击、被动、召唤物和内部 spellbook slot；不加
`--players-only` 会保留 138 个当前无法归属到玩家的内部对象事件。默认保留这些事件，是为了
后续关联 missile、伤害和 Buff 时不丢证据。

多回放审计可重现为：

```powershell
python -m tools.research_spell_cast replay1.rofl replay2.rofl replay3.rofl `
  --profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --champion-json "$env:LOCALAPPDATA\RoflLens\rofl-research\ddragon-16.14.1-championFull-en_US.json" `
  --output "$env:LOCALAPPDATA\RoflLens\rofl-research\spell-cast-report.json" `
  --workers 4
```

研究工具只使用逐 section SHA-256 校验的缓存客户端代码；普通 `export-spells` 仍要求所选
客户端 EXE 的 SHA-256 与 profile 完全一致。

## 30. `0x0214` 未决类型的当前结论

type 1 的结构和网络去重已经稳定，但 field C 是随英雄/来源动态分配的槽，不能由单个常量
反推成固定技能或符文。type 2 selector `63` 已收窄为玩家冠军/脚本专用槽候选，但五名玩家
跨四种位置且每个英雄值域不同，不能命名为打野任务、普通符文槽或某项具体技能。type 4 已
收窄为玩家零值 indexed-state snapshot candidate；五场中每玩家恰好两次逻辑快照。后续研究
应先定位 record type enum 或其消费函数，再命名 type 1、selector `63` 和 type 4，而不是
继续从某个 float 的表面数值猜语义。

## 31. Python API

Transport-only：

```python
from rofllens import ReplayReader

with ReplayReader.open("KR_8306239966.rofl") as replay:
    print(replay.summary(verify=True, analyze_blocks=True).as_dict())
    for block in replay.iter_blocks(
        streams={"gameChunk"},
        opcodes={0x022C},
        include_payload=False,
    ):
        print(block.timestamp, block.packet_id, block.payload_length)
```

眼位生命周期聚合器可接受 `TypedEvent | UnknownEvent` 流：

```python
from rofllens import VisionLifecycleTracker

tracker = VisionLifecycleTracker()
for event in semantic_events:
    for record in tracker.feed(event):
        consume(record)
for record in tracker.finish(end_timestamp=game_length_seconds):
    consume(record)
```

技能事件去重和 participant 归属：

```python
from rofllens import SpellEventTracker

tracker = SpellEventTracker(
    replay.metadata.participants,
    player_id_start=profile.player_id_start,
    players_only=True,
    qwer_only=True,
)
for event in semantic_events:
    for record in tracker.feed(event):
        consume(record)
```

## 32. CLI

```powershell
# 完整容器和 block 校验
python -m rofllens inspect replay.rofl --verify

# opcode 分布
python -m rofllens histogram replay.rofl

# 客户端已命名的属性公式输出
python -m rofllens export-blocks replay.rofl `
  --output stat-formulas.jsonl --streams gameChunk,keyframe --opcodes 0x006d `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"

# 动画状态
python -m rofllens export-blocks replay.rofl `
  --output animations.jsonl --streams gameChunk `
  --opcodes 0x0023,0x0193,0x03a0 `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"

# 命名通道开始和结束 marker
python -m rofllens export-blocks replay.rofl `
  --output channels.jsonl --streams gameChunk --opcodes 0x015c `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"

# 英雄死亡、击杀者、受害者和上下文实体
python -m rofllens export-blocks replay.rofl `
  --output champion-deaths.jsonl --streams gameChunk --opcodes 0x036f `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"

# Missile 轨迹、来源、名称 hash、速度和几何数据
python -m rofllens export-blocks replay.rofl `
  --output missiles.jsonl --streams gameChunk --opcodes 0x02ef `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"

# 对象生命周期边界，可按 objectId 与 missile 轨迹关联
python -m rofllens export-blocks replay.rofl `
  --output object-lifecycle.jsonl --streams gameChunk --opcodes 0x03c3,0x019b `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"

# 结构化候选：对象 ID + 3D 坐标 vector；不会标记为命中或伤害
python -m rofllens export-blocks replay.rofl `
  --output opcode-0357-candidate.jsonl --streams gameChunk --opcodes 0x0357 `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"

# 只导出 movement，过滤发生在 payload 复制前
python -m rofllens export-blocks replay.rofl `
  --output movement.jsonl --streams gameChunk --opcodes 0x022c `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"

# 导出分析就绪的眼位生命周期
python -m rofllens export-vision replay.rofl `
  --output vision.jsonl `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"

# 去重并关联玩家的 QWER 技能事件
python -m rofllens export-spells replay.rofl `
  --output spells.jsonl --players-only --qwer-only `
  --semantic-profile "$env:LOCALAPPDATA\RoflLens\profiles\16.14.794.5912-34de26710352\profile.json" `
  --client-exe "path\to\League of Legends.exe"
```

所有 JSONL 都先写同目录 `.part`，flush、`fsync` 后再原子替换正式输出。失败不会留下看似
完整的结果文件。

## 33. 已知限制和继续研究顺序

- 语义 profile 当前只完成 `16.14.794.5912`；16.13 仍是 transport-only。
- opcode 和 decoder RVA 会随补丁变化，不能按“相近版本”复用。
- 眼位移除是坐标/时间关联，不是直接 ID 关系。
- keyframe 包含状态快照；眼位生命周期默认只使用 `gameChunk`，避免快照重复计数。
- 已有英雄死亡、missile 轨迹、属性公式输出、已验证金币增量、逐条 `UnitApplyDamage`、Buff remove 与 add/update 核心字段、type-2 玩家符文槽状态、type-3 玩家物品槽状态、type-5 玩家符文状态和物品组 keyframe，但还没有完整的伤害 owner/causer 归因、治疗、护盾、Buff replace/fake-buff 分支、购买/出售和经验事件。

仍在研究、不能升级为正式事件的 packet：

| opcode | 五场数量 | 已确认 | 尚未确认 |
| --- | ---: | --- | --- |
| `0x00c5` | 28,173 | RTTI 确认 `PKT_NPC_CastSpellAns_s`；施法者、技能链 owner、当前 hash、slot/level、cast/missile ID、目标结构、时间和运行时 cooldown/cost | 三个位置 vector 标签、secondary hash 的统一角色、部分 flag 和 hit-result 枚举；不等同完整按键计数 |
| `0x0278` | 302,290 | RTTI 确认 `PKT_UnitApplyDamage_s`；damage type/amount、target/source、source hash 和 result/source code | 代理 source owner、当前 result/source 枚举标签、`rawFlag0x1d/rawValueA`、完整统计归因 |
| `0x0357` | 13,127 | 对象 ID + 3D 坐标 vector | vector 的业务角色、是否与碰撞/目标有关 |
| `0x0318` | 48,067 | 2-byte payload 解出 1/2；玩家与 TEAM 100/200 映射 50/50 一致 | 非玩家对象中该字段究竟表示阵营、可见队伍还是网络分类 |
| `0x0035` | 2,682,983 | 与 `0x0318` 共用 decoder；gameChunk 玩家队伍映射 5,020/5,020 一致 | 重复组的接收方/复制语义；不能直接称为对象 team 或 visibility |
| `0x0314` | 243,414 | flag、32-bit value/sentinel 和精确 wire decoder | value 的对象角色、flag 含义；与 lifecycle/035d 未闭环 |
| `0x015f` | 61,607 | RTTI 确认 `PKT_NPC_BuffUpdateNumCounter_s`；consumer 确认 signed counter 与 slot；256 个 wire/Unicorn 样本零差异 | hash 原名、update flag 的分支职责 |
| `0x0103` | 75,860 | RTTI 确认 `PKT_NPC_BuffUpdateCount_s`；consumer 确认对象查找、slot/count；512 个 Unicorn 样本零失败 | 关联对象是否始终为 caster、两个 float 在各更新分支中的精确职责 |
| `0x0399` | 167,530 | RTTI 确认 `PKT_NPC_BuffAdd2_s`；3,080 个跨 stream/边界样本恢复 slot/type/count/hashes/time/caster，0 失败 | visibility code、辅助字段、duration/running-time 的完整分支语义 |
| `0x01eb` | 559,980 | 每玩家/keyframe 固定 366 条；366 个 item-group FNV key 全匹配，time-zero 默认值 18,300/18,300 匹配 | 六个动态 group 的 byte 究竟是占用数、余量还是内部约束状态 |
| `0x0214` | 261,580 | 三层 vector/record wire；type 2 的 14,234 条 selector `0..5` 与同玩家 `PERK0..5` 槽位及 Data Dragon 全匹配；selector `63` 的 964 条已收窄为五个玩家的冠军/脚本专用槽候选并折叠为 263 条逻辑记录；383,579 条 type 3 的 inventory slot `0..6/8` 与 implicit-true mask 已闭环；type 5 的玩家 ID、perk ID 和运行值已闭环；type 4 的 550 条广播已折叠为每玩家两次逻辑零快照 | type 1 的动态槽业务名、selector `63` 的具体冠军机制、type 4 的状态类别、购买/出售转换、每种物品/符文各 index 的专用含义 |
| `0x02ab` | 973 | 全部为空 payload；703 条同 param/time lifecycle end；635 条在 500ms 内有既有同 ID missile | marker 的精确分支职责；不能直接称为 impact/hit |

后续优先级：

1. 将 `0x0278` source 代理对象关联到 owner/causer，并定位缺失的伤害统计通道；
2. Missile 命中与关联的攻击/技能结果；
3. 治疗、护盾及缺失的伤害统计结果通道；
4. BuffReplace、fake-buff、护盾和控制状态的完整生命周期；
5. 装备、经验和金币来源分类（金币增量本身已恢复）；
6. 野怪、建筑和地图目标。

每个新 decoder 都沿用本文的验证门槛：精确客户端指纹、离线执行、原始 payload 保留、
多场同补丁交叉验证、失败自动降级为 `unknown`。

## 34. 来源说明

ROFL 容器和 marker framing 的早期线索来自 Mowokuma 的公开逆向工作，以及 MIT 许可项目
[ROFL-X](https://github.com/Toastaspiring/ROFL-X)。本项目的 16.14 opcode 映射、decoder
RVA、输出字段、stubs 和多回放验证是在本机对应客户端二进制与本地回放上独立完成的。
