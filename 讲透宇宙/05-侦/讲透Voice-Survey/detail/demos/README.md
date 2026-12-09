# demos —— 语音线概念卡配套最小实验（纯标准库、确定性）

教学件：四个脚本各教一个概念，stdout 为纯文本表，可直接贴进文档。
**所有数字均为合成示例，不是实测**；不读外部文件、不联网、不用随机数，
Python 3.8 与 3.12 输出逐字节一致（`expected/` 为系统 python3 的 stdout）。

| 脚本 | 教什么 | 怎么跑 | 输出在哪看 |
|---|---|---|---|
| `cer_edit_distance.py` | CER/WER 怎么算：编辑距离 DP、中文按字/英文按词、语料级 `sum(dist)/sum(len(ref))` 与句均不等价、归一化与去括注改变尺子 | `python3 cer_edit_distance.py` | 三段表：句级明细 / 两种语料口径对比 / 归一化与去括注 |
| `rtf_realtime.py` | RTF 是吞吐不是延迟：耗时表、RTF>=1 不可实时、宿主→设备折算 k、流式首字延迟与整句时长无关 | `python3 rtf_realtime.py` | 三段表：耗时矩阵 / 折算表 / 首字延迟说明 |
| `vad_endpoint_sim.py` | 滞回 VAD（进 0.5/出 0.35）、min_speech/min_silence、出段时序与三态端点状态机；提交 = max(deadline, 文本就绪)（不相加） | `python3 vad_endpoint_sim.py` | 三组 (S,W) 配置对照：S=300 提前切断半句，S=500 续上；W 500→800 段与提交时刻均不变 |
| `ctc_collapse.py` | CTC 折叠（合并重复→去 blank）、blank 区分拖长与重发、流式前缀可回改、DFS 数对齐 | `python3 ctc_collapse.py` | 三段：折叠正反例 / K=1..12 前缀表 / 对齐计数 |

## 关键口径（与 speech-asr 线结论一致）

- CER/WER：语料级 = `Σdist / Σlen(ref)`；比较前先统一尺子（标点/空格/繁简/括注）。
- 端点：判停 = 静音起点 + S；文本就绪 = 判停 + RTF×段时长（识别从判停才开始）；
  deadline = 停嘴 + max(S, W)；提交 = max(deadline, 文本就绪)。S 与 W 不相加。
  仿真假设能回溯到真实停嘴；真实系统的回溯锚是 VAD 自己的静音累计起点，
  会比真实停嘴晚一个检测滞后。
- W 调大不改送识别的段，只可能推迟提交（S+t 主导时连提交时刻都不动）；
  S 调大改切段边界。
