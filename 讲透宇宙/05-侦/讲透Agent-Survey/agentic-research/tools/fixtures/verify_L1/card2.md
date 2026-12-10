# 测试卡 rt2（主会话验收自造）：未登记仓名的各种写法

> 现版（登记 fakerepo 之后）各行的落点，用于 L3B5 任务书

| 写法 | 锚 |
|---|---|
| A1 两段式、仓未登记、带目录 | newrepo pkg/mod.py:3 |
| A2 斜杠式、首段未登记、带目录 | newrepo/pkg/mod.py:3 |
| A3 两段式、仓未登记、短名 | newrepo mod.py:4 |
| A4 斜杠式、首段未登记、短名 | newrepo/mod.py:4 |
| A5 两段式、仓未登记、README | newrepo README.md:3 |
| B1 两段式、仓已登记 | fakerepo mod.py:4 |
| B2 斜杠式、仓已登记 | fakerepo/pkg/mod.py:3 |
| C1 空格两词（仓 目录词 文件名） | fakerepo pkg mod.py:3 |
