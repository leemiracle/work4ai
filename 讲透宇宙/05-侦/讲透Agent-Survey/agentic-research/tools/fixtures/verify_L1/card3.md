# 测试卡 rt3（验收方预注册，L3B6）：card2 的八种写法，锚全部放进反引号里

> 2026-11-28 预注册。真审计卡（codex／deepseek-harness／pi-mono／qda）的代码锚几乎全是这种形态：仓名词或中文在外面，「路径:行」在反引号里。
> 与 card2.md 第 7–14 行逐行对应：card2 把锚裸写，本卡把「路径:行」放进反引号，仓名词留在外面。
> 契约：加一层反引号，不改变每条锚的结论、落点与提示。

| 写法 | 锚 | 同一行再来一次 |
|---|---|---|
| D1 两段式、仓未登记、带目录 | newrepo `pkg/mod.py:3` | |
| D2 斜杠式、首段未登记、整体在反引号里 | `newrepo/pkg/mod.py:3` | |
| D3 两段式、仓未登记、短名 | newrepo `mod.py:4` | |
| D4 斜杠式短名、首段未登记 | `newrepo/mod.py:4` | |
| D5 两段式、仓未登记、README | newrepo `README.md:3` | |
| E1 两段式、仓已登记 | fakerepo `mod.py:4` | |
| E2 斜杠式、仓已登记 | `fakerepo/pkg/mod.py:3` | |
| E3 三词式、仓已登记 | fakerepo pkg `mod.py:3` | |
| E4 仓名词与中文紧贴、同一行两次 | 见newrepo `pkg/mod.py:3`的结论 | 见newrepo `pkg/mod.py:3`的结论 |
