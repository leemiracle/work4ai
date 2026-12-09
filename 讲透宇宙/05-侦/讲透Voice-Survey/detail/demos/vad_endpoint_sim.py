#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""教学件：滞回 VAD、出段时序与三态端点状态机。
对应概念：双阈值滞回（进 0.5 / 出 0.35，中间带保持原状态）；
min_speech=250ms 起段、min_silence=S 判停；出段窗 W（判停后第一个无语音
100ms 块末的参数化合计）；三态 IDLE/SPEAKING/PENDING + 单 deadline；
事件时间线：文本就绪 = 判停 + RTF(0.155) x 段时长，deadline = 停嘴 +
max(S, W)，提交时刻 = max(deadline, 文本就绪)——S 与 W 不相加。
仿真口径：假设能回溯到真实停嘴时刻；真实系统的回溯锚是 VAD 自己的
静音累计起点，会比真实停嘴晚一个检测滞后。数字为合成示例，非实测。"""

FRAME = 32                                              # ms/帧
ENTER, EXIT, MIN_SPU, RTF = 0.5, 0.35, 250, 0.155


def build_probs():
    """2.0s 说话 -> 0.4s 停顿 -> 1.6s 说话 -> 3.0s 静音；段尾 3 帧线性衰减。
    返回逐帧概率表 + 真实停嘴表（最后一个 p=0.9 帧的结束时刻 ms）。"""
    def decay():   # 检测器滞后：0.9 -> 0.617 -> 0.333 -> 0.05
        return [0.9 - (0.9 - 0.05) * i / 3 for i in (1, 2, 3)]
    frames = [0.9] * 62 + decay() + [0.05] * 9 + [0.9] * 50 + decay() + [0.05] * 93
    mouth, in_spk = [], False
    for i, p in enumerate(frames):
        if p >= 0.9:
            in_spk = True
        elif in_spk:                                     # 首个非 0.9 帧的起点 = 停嘴
            mouth.append(i * FRAME)
            in_spk = False
    return frames, mouth


def hysteresis(frames):
    """滞回判定：p>=0.5 置语音，p<0.35 置静音，[0.35,0.5) 保持——防抖。"""
    out, cur = [], False
    for p in frames:
        if p >= ENTER:
            cur = True
        elif p < EXIT:
            cur = False
        out.append(cur)
    return out


def runs_of(bits):
    """布尔序列 -> 游程表 [(起始帧, 长度帧, 值)]。"""
    out, s = [], 0
    for i in range(1, len(bits) + 1):
        if i == len(bits) or bits[i] != bits[s]:
            out.append((s, i - s, bits[s]))
            s = i
    return out


def simulate(S, W):
    """游程级三态状态机。返回提交事件 [(起段ms, 判停ms, 停嘴ms, deadlinems)]。"""
    frames, mouths = build_probs()
    state, seg_from, judge, mouth, deadline = "IDLE", None, None, None, None
    evs = []
    for start, ln, val in runs_of(hysteresis(frames)):
        t0 = start * FRAME
        if not val:                                      # 静音游程
            if state == "SPEAKING" and ln * FRAME >= S:  # 静音 >= S -> 判停
                judge = t0 + S                           # 判停时刻 = 静音起点 + S
                mouth = max(m for m in mouths if m < judge)   # 本段真实停嘴
                state = "PENDING"
                deadline = mouth + max(S, W)             # deadline 锚回溯到停嘴
            continue
        if ln * FRAME < MIN_SPU:                         # 不足 min_speech，丢弃
            continue
        confirm = t0 + MIN_SPU                           # 新语音的起段确认时刻
        if state == "PENDING":
            if confirm <= deadline:                      # 又起段 -> 取消 deadline 回 SPEAKING
                state = "SPEAKING"                       # (段续上；本例三组未触发)
            else:                                        # deadline 先到 -> 提交，半句定格
                evs.append((seg_from, judge, mouth, deadline))
                state = "IDLE"
        if state == "IDLE":                              # 起段：回溯到语音首帧
            state, seg_from = "SPEAKING", t0
    if state == "PENDING":                               # 收尾：到点提交
        evs.append((seg_from, judge, mouth, deadline))
    return evs


def report(S, W, note):
    evs = simulate(S, W)
    print("== S=%dms, W=%dms ==" % (S, W))
    print("VAD段   起段ms   判停ms   停嘴ms   判停滞后ms(=判停-停嘴)")
    for i, (sf, j, m, dl) in enumerate(evs, 1):
        print("%5d%9d%9d%9d%25d" % (i, sf, j, m, j - m))
    print("提交#  起段ms  判停ms  停嘴ms  段时长ms  t(ms)  文本就绪ms  deadline  "
          "提交ms  延迟ms  相加式(S+W)")
    for i, (sf, j, m, dl) in enumerate(evs, 1):
        dur = j - sf
        t = (dur * 155 + 500) // 1000                    # 识别耗时 = RTF(0.155) x 段时长
        ready = j + t                                    # 文本就绪 = 判停 + 识别耗时
        sub = max(dl, ready)                             # 提交 = max(deadline, 文本就绪)
        print("%5d%8d%8d%8d%10d%7d%12d%10d%8d%8d%13d"
              % (i, sf, j, m, dur, t, ready, dl, sub, sub - m, S + W))
    print("提交 %d 次；%s" % (len(evs), note))
    print()


for cfg in [(300, 500, "句中静音 352ms>S 提前判停，deadline 2484<新语音确认 2618，"
                     "半句被切、提交由文本就绪主导"),
            (500, 500, "句中静音 352ms<S 不判停，整句 1 段；文本就绪 5198>"
                     "deadline 4468，提交由识别耗时主导"),
            (500, 800, "deadline 4468->4768 均<文本就绪 5198，提交时刻不变——"
                     "W 不改段，S+t 主导时连提交时刻也不动")]:
    report(cfg[0], cfg[1], cfg[2])
print("结论：W 调大不改送识别的段，只可能推迟提交（S+t 主导时连提交时刻都不动）；"
      "S 调大改切段边界。")
