#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""教学件：RTF（实时率）是吞吐指标，不是延迟指标。
对应概念：RTF = 处理耗时 / 音频时长，RTF >= 1 不可能实时跟得上；
宿主 -> 设备的折算系数 k（离线 1.6 / 流式 2.6）；
流式首字延迟 = 已到音频时长 + 块长 + 解码耗时，与整句总时长无关。
数字为合成示例，不是实测。纯标准库、确定性输出。"""

RTFS = [0.017, 0.05, 0.155, 0.9, 1.2]
DURS = [3, 10, 30]                                    # 音频时长（秒）

print("[1] 处理耗时(ms) = RTF x 音频时长；标 * 的格子 RTF>=1 不可实时")
head = "RTF \\ 时长(s) |" + "".join("%8d" % d for d in DURS)
print(head)
print("-" * len(head))
for r in RTFS:
    cells = "".join(("%7.0f*" if r >= 1 else "%8.0f") % (r * d * 1000) for d in DURS)
    print("%-14s|%s" % ("%.3f" % r, cells))

print()
print("[2] 宿主 -> 设备折算：RTF_dev = RTF_host x k（离线 k=1.6，流式 k=2.6）")
print("宿主RTF   离线x1.6   流式x2.6   能否实时(流式)")
for r in RTFS:
    print("  %.3f      %.3f      %.3f      %s" % (r, r * 1.6, r * 2.6,
          "可" if r * 2.6 < 1 else "不可"))

print()
print("[3] RTF 是吞吐，不是延迟")
print("RTF=0.05 的模型处理 10s 音频耗时 = 0.05 x 10s = 0.5s；")
print("但这 0.5s 是「整段算完」的账，不是用户从开口到看到首字要等的时间。")
print("流式首字延迟 = 已到音频时长 + 块长 + 解码耗时，与整句总时长无关：")
print("  块长 320ms，起说后第 3 块末出首字 -> 首字延迟 ~= 960ms；")
print("  这句话总长 3s 还是 30s，首字都在 ~960ms 出现，后续块继续流式吐字。")
