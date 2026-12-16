# RoflLens

[English](README.md)

RoflLens 是一个只读的 Python 库和命令行工具，用于解析《英雄联盟》`.rofl`
回放。它无需启动或修改游戏客户端，即可读取 ROFL v2 容器、metadata、chunk、
network block 和 opcode。补丁相关语义 decoder 必须同时匹配客户端版本、协议摘要和
`League of Legends.exe` SHA-256。

解析器不会把未经验证的猜测包装成正式事件。未知 opcode 和字段会保留原始传输值，
方便后续研究。

## 安装

支持 Python 3.11–3.13：

```powershell
python -m pip install .
```

需要补丁语义解码或逆向研究时，再安装可选依赖：

```powershell
python -m pip install ".[semantic]"
```

## 快速使用

```powershell
rofllens inspect replay.rofl --verify
rofllens histogram replay.rofl
rofllens export-blocks replay.rofl --output blocks.jsonl
rofllens export-blocks replay.rofl --output payloads.jsonl --include-payload
rofllens capabilities
rofllens capabilities --json
```

大型回放可以在复制 payload 前过滤 stream 和 opcode：

```powershell
rofllens export-blocks replay.rofl --output movement.jsonl `
  --streams gameChunk --opcodes 0x022c --limit 100
```

所有 JSON/JSONL 输出都带 `schemaVersion: 1`。文件先写入 `.part`，完成并刷新到
磁盘后才原子替换正式文件。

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

默认只返回 block 元信息，不复制 payload；只有显式指定 `include_payload=True` 才返回
原始字节。

## 能力范围

- 通用 ROFL v2：header、客户端版本、协议摘要、signature/metadata 边界、
  Zstandard/raw chunk、stream 和完整 network block framing。
- Metadata：比赛时长、玩家 Riot ID、PUUID、Summoner ID、英雄、队伍、分路和结算统计。
- 已验证语义：玩家/object 映射、动画、通道状态、移动、对象与眼位、技能释放、英雄死亡、
  missile、对象生命周期、金币增量、Buff remove 和属性公式输出。
- 部分确认或 candidate：伤害辅助枚举与 owner、符文/物品批次、Buff add/update、坐标
  vector、路由和若干结构 marker。
- 尚未解析：治疗、护盾、完整伤害归因、购买/出售、经验来源、完整 Buff 分支和地图目标。

完整、可机器读取的清单以 `rofllens capabilities --json` 为准。字段证据见
[语义 decoder 文档](docs/semantic-decoders.md)和
[完整中文研究记录](docs/research-notes.zh-CN.md)。

## 语义 profile

仓库附带的 `16.14.794.5912` profile 只包含派生配置、RVA 和 hash，不包含 Riot
客户端代码或 PE section。使用语义 decoder 时，用户必须提供自己持有且 SHA-256
完全匹配的 `League of Legends.exe`：

```powershell
rofllens export-spells replay.rofl `
  --output spells.jsonl --players-only --qwer-only `
  --semantic-profile "path\to\profile.json" `
  --client-exe "path\to\League of Legends.exe"
```

RoflLens 会从该可执行文件内存读取需要的 section，并校验客户端 hash、section hash 和
RVA。任何版本或 hash 不匹配都会降级为 transport-only 或返回固定错误，绝不会静默套用
旧 decoder。

## 五场样例

五个未经修改的 `16.14.794.5912` 韩服回放会作为
[`v0.1.0` Release](https://github.com/ss26367098/rofllens/releases/tag/v0.1.0)
资产发布，并附带 `samples-manifest.json`，不写入 Git 历史。

这些文件包含 50 名真实玩家的 Riot ID、PUUID、Summoner ID 和比赛数据。下载或再分发前
请阅读 [SAMPLE_DATA_NOTICE.md](SAMPLE_DATA_NOTICE.md)。

## 开发与许可

```powershell
python -m unittest discover -s tests -v
python tools/render_capabilities.py --check
python -m build
```

RoflLens 是非官方独立项目，与 Riot Games 无隶属或背书关系。MIT 许可证只覆盖本项目
代码和文档，不覆盖 Riot 软件、回放内容、商标、Data Dragon 资产或客户端 section。
详见 [NOTICE.md](NOTICE.md) 和 [CONTRIBUTING.md](CONTRIBUTING.md)。
