#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""教学件：CTC 折叠、流式前缀与对齐计数（CTC / 注意力 / RNN-T 的对齐直觉）。
对应概念：CTC 贪心解码 = 先合并相邻重复、再去 blank；blank 的作用是把
「同一个音拖长」与「真的发了两个」区分开；流式前缀只看已到帧、可能回改；
合法对齐数用 DFS 枚举（非 blank 按序、同字母相邻必须隔 blank）。
数字为合成示例，不是实测。纯标准库、确定性输出。"""

BLANK = "_"


def ctc_collapse(frames):
    """CTC 折叠：第一步合并相邻重复，第二步去 blank。"""
    merged, prev = [], None
    for f in frames:
        if f != prev:                     # 合并相邻重复（同一音拖长 = 一个符号）
            merged.append(f)
        prev = f
    return "".join(c for c in merged if c != BLANK)   # 去 blank


A = list("zzhh_h_aaa_o")                  # 12 帧，_ 为 blank
print("[1] CTC 折叠（先合并相邻重复，再去 blank）")
for name, fr in [("zzhh_h_aaa_o", A),     # blank 后又来 h -> 双 h 保留
                 ("zhhao", list("zhhao")),          # 无 blank，hh 被合并
                 ("zh_hao", list("zh_hao"))]:       # blank 分隔的双 h 保留
    print("  %-12s -> %s" % (name, ctc_collapse(fr)))
print("  说明：zzhh_h_aaa_o 的两个 h 之间恰有 blank，折叠后双 h 保留（zhhao）；")
print("  只有中间没有 blank 的 zhhao 才折叠成 zhao——blank 的作用就是区分")
print("  「拖长」与「重发」，让双 h 成为可表达的输出。")

print()
print("[2] 流式前缀：只看前 K 帧的折叠结果，前缀可能回改（<-- 标记变化）")
prev = None
for k in range(1, len(A) + 1):
    s = ctc_collapse(A[:k])
    print("  K=%2d   %-8s %s" % (k, s, "<-- 回改" if prev is not None and s != prev else ""))
    prev = s
print("  K=6 处 blank 后的 h 让前缀从 zh 变 zhh——流式输出不是单调追加，可能改写。")

print()
print("[3] 对齐数（DFS 枚举）")


def count_align(labels, T):
    """数长度 T 的帧序列 pi 使 B(pi)=labels：非 blank 帧必须按序给出 labels，
    且相邻同字母必须隔 blank（否则折叠时会被合并掉）。"""
    cnt = 0

    def dfs(t, li, prev):
        nonlocal cnt
        if t == T:
            cnt += (li == len(labels))
            return
        dfs(t + 1, li, BLANK)                        # 放 blank：随意补
        if li < len(labels) and labels[li] != prev:  # 放下一个标签
            dfs(t + 1, li + 1, labels[li])

    dfs(0, 0, None)
    return cnt


print("  标签 abc 于 5 帧：%d 条合法 CTC 对齐（选 3 帧放 a/b/c，其余补 blank）"
      % count_align("abc", 5))
print("  标签 aa  于 3 帧：%d 条（必须 a _ a——重复标签必须 blank 隔开）"
      % count_align("aa", 3))
print("  注意力式 seq2seq：解码器自回归直接吐 3 个 token，无 blank、无帧对齐")
print("  概念（1 条读出路径）；RNN-T：每帧可发 0..n 个 token，对齐自由度介于两者。")
