#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""教学件：CER / WER 是怎么算出来的，「口径」为什么重要。
对应概念：Levenshtein 编辑距离 DP；中文按字算 CER、英文按词算 WER；
语料级法定口径 sum(dist)/sum(len(ref)) 不等于「句级错误率的平均」；
归一化（标点/空格/繁简）与去括注改变的是「比较用的尺子」本身。
数字为合成示例，不是实测。纯标准库、确定性输出。"""


def dist(a, b):
    """编辑距离：dp[i][j]=a[:i] vs b[:j]，删除/插入/替换各代价 1。"""
    prev = list(range(len(b) + 1))                            # dp[0][j]=j
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)                              # dp[i][0]=i
        for j in range(1, len(b) + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1]))
        prev = cur
    return prev[len(b)]


def pad(s, w):   # 按显示宽度右补空（CJK 算 2 列），等宽字体下表格对齐
    return s + " " * max(0, w - sum(2 if ord(c) > 0x2E7F else 1 for c in s))


zh = [("今天天气真好", "今天天气不错", "替换x2"),      # 中文按字（CER）
      ("我想去北京看看", "我想去看看", "删除x2"),
      ("明天开会", "明天下午开会", "插入x2")]
en = [("turn it on", "turn it off", "替换x1"),          # 英文按词（WER）
      ("look at this", "look at this now", "插入x1")]

print("[1] 句级明细（中文按字=CER，英文按词=WER）")
print("参考 => 假设                          错误型  距离  参考长  句级错误率")
rows = [(r, h, k, dist(list(r), list(h)), len(r)) for r, h, k in zh] + \
       [(r, h, k, dist(r.split(), h.split()), len(r.split())) for r, h, k in en]
for r, h, k, d, n in rows:
    print("%s %s %3d  %5d  %.3f" % (pad(r + " => " + h, 36), pad(k, 6), d, n, d / n))

long_ok = "明天早上八点我们在公司门口集合一起坐车去机场接客户然后中午吃饭下午开会讨论合作细节"
corpus = [("三点开会", "四点开会"), ("好", "好了"),
          ("今天下午我们在会议室讨论新版本上线计划", "今天下午我们在会议室讨论旧版本上线计划"),
          (long_ok, long_ok)]                                # 第 4 句完全正确
sd = sl = 0; sent = []
for r, h in corpus:
    sd += dist(list(r), list(h)); sl += len(r); sent.append(dist(list(r), list(h)) / len(r))
print()
print("[2] 语料级口径：参考长度悬殊(1/4/19/41 字)时，两种口径差异巨大")
print("句级错误率依次: " + " ".join("%.3f" % x for x in sent))
print("语料级(法定) sum(dist)/sum(len(ref)) = %d/%d = %.3f" % (sd, sl, sd / sl))
print("错误口径     mean(句级错误率)        =          %.3f  (短句的小错被平均放大)" % (sum(sent) / len(sent)))
TS = {"現": "现", "幾": "几", "點": "点", "來": "来", "說": "说", "這": "这"}
PUNCT = " !.,、，。?？；;：:"


def norm(s):   # 归一化：去标点/空格 + 繁简小映射——先统一尺子再比
    return "".join(TS.get(c, c) for c in s if c not in PUNCT)

def strip_note(s):   # 去括注：剥掉「 (英文)」——括注在录音里通常不读
    i = s.find(" (")
    return s if i < 0 else s[:i] + s[s.find(")", i) + 1:]

print()
print("[3] 归一化与去括注：改的是尺子，不是识别质量")
print("口径      假设            距离  参考长  CER")
cases = [("不归一化", "現在 幾點了!", "现在几点了", ""),
         ("归一化后", norm("現在 幾點了!"), "现在几点了", ""),
         ("不去括注", "马尔泰利", "马尔泰利 (Martelly)", " <- 括注被当成漏读，多算删除"),
         ("去括注后", "马尔泰利", strip_note("马尔泰利 (Martelly)"), "")]
for k, h, r, note in cases:
    d, n = dist(list(r), list(h)), len(r)
    print("%s%s %3d  %5d  %.3f%s" % (pad(k, 10), pad(h, 16), d, n, d / n, note))
