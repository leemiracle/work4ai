"""build_bridge.py 单元测试——纯函数层 (解析 / 渲染 / 反向桥插入)。

运行: cd code领域/01-学习路线/csdiy && python -m pytest tools/test_build_bridge.py -q
"""
from pathlib import Path

import build_bridge as bb

SAMPLE = """# CS162: Operating System

## Descriptions

- Offered by: UC Berkeley
- Prerequisites: CS61A, CS61B, CS61C
- Programming Languages: C, x86 Assembly
- Difficulty: 🌟🌟🌟🌟🌟🌟
- Class Hour: 200 hours+

The course impressed me in two aspects: the textbook is profound, and the Pintos project is a great journey for system hackers who want to write and debug low-level code.

## Course Resources

- Course Website: [cs162.org](https://cs162.org/)
"""


def test_parse_page_full():
    c = bb.parse_page(SAMPLE, "操作系统/CS162")
    assert c["title"] == "CS162: Operating System"
    assert c["offered_by"] == "UC Berkeley"
    assert c["prerequisites"] == "CS61A, CS61B, CS61C"
    assert c["languages"] == "C, x86 Assembly"
    assert c["difficulty"] == "🌟🌟🌟🌟🌟🌟"
    assert c["class_hour"] == "200 hours+"
    assert c["url"] == "https://csdiy.wiki/%E6%93%8D%E4%BD%9C%E7%B3%BB%E7%BB%9F/CS162/"
    assert c["summary"].startswith("The course impressed me in two aspects")


ZH_SAMPLE = """# CS162: Operating System

## 课程简介

- 所属大学：UC Berkeley
- 先修要求：CS61A, CS61B, CS61C，扎实的C语言能力
- 编程语言：C, x86汇编
- 课程难度：🌟🌟🌟🌟🌟🌟
- 预计学时：200 小时+，上不封顶

这门课让我记忆犹新的有两个部分：首先是教材，这本书用到的教材一共四卷，写得非常深入浅出。

## 课程资源

- 课程网站：[cs162.org](https://cs162.org/)
"""


def test_parse_page_zh_labels_fullwidth_colon():
    c = bb.parse_page(ZH_SAMPLE, "操作系统/CS162")
    assert c["offered_by"] == "UC Berkeley"
    assert c["prerequisites"].startswith("CS61A, CS61B, CS61C")
    assert c["languages"] == "C, x86汇编"
    assert c["difficulty"] == "🌟🌟🌟🌟🌟🌟"
    assert c["class_hour"] == "200 小时+，上不封顶"
    assert c["summary"].startswith("这门课让我记忆犹新")


def test_parse_page_nested_id_keeps_subdir():
    c = bb.parse_page("# CS61A\n", "编程入门/Python/CS61A")
    assert c["id"] == "编程入门/Python/CS61A"
    assert c["url"].startswith("https://csdiy.wiki/%E7%BC%96%E7%A8%8B%E5%85%A5%E9%97%A8/Python/CS61A")


def test_parse_page_missing_descriptions_tolerant():
    c = bb.parse_page("# 只有个标题\n\n随便写几句散文作为评价，长度足够超过十个字了。\n", "Web开发/x")
    assert c["title"] == "只有个标题"
    assert c["offered_by"] == "" and c["difficulty"] == ""
    assert c["summary"].startswith("随便写几句")


def test_first_prose_truncates_and_strips_links():
    long = "## Descriptions\n\n" + ("很长的评价文字" * 30) + "[链接文字](https://x.y) 收尾\n"
    s = bb.first_prose(long, limit=60)
    assert len(s) <= 60 and s.endswith("…") and "[" not in s


def test_first_prose_skips_bullet_metadata():
    txt = "## Descriptions\n\n- Offered by: MIT\n\n这是真正的评价首段，足够长了。\n\n第二段不应被选。\n"
    assert bb.first_prose(txt).startswith("这是真正的评价首段")


def test_cell_escapes_pipe_and_newline():
    assert bb._cell("a|b\nc") == r"a\|b c"
    assert bb._cell("") == "—"


def test_rel_angle_form_when_space_or_paren(tmp_path: Path):
    a = tmp_path / "bridge"
    b = tmp_path / "讲透 数学 (上)" / "README.md"
    assert bb._rel(a, b).startswith("<") and bb._rel(a, b).endswith(">")
    c = tmp_path / "讲透数学" / "README.md"
    assert bb._rel(a, c) == "../讲透数学/README.md"


def test_display_family_and_school_topic():
    assert bb._display("讲透数学/讲透优化/README.md") == "讲透优化"
    assert bb._display("top-cs-projects/mit-cs-projects/topic7-os/README.md") == "mit topic7-os"
    assert bb._display("top-cs-projects/CSAPP_HARDWARE_TRUTHS.md") == "CSAPP_HARDWARE_TRUTHS"


FAM_WITH_ANCHOR = "## 教材锚\n\n- OSTEP\n\n## 上下游\n\n上游 X\n"
FAM_NO_ANCHOR = "## 核心问题\n\n内容\n\n## 上下游\n\n上游 X\n"
BLOCK = bb.REV_BEGIN + "\n- csdiy 对应课程：A · B → [bridge/操作系统](x.md)\n" + bb.REV_END


def test_upsert_into_anchor_before_next_heading():
    out = bb.upsert_block(FAM_WITH_ANCHOR, BLOCK)
    assert out.index("- OSTEP") < out.index(bb.REV_BEGIN) < out.index("## 上下游")
    assert out.count(bb.REV_BEGIN) == 1


def test_upsert_creates_anchor_section_before_upstream():
    out = bb.upsert_block(FAM_NO_ANCHOR, BLOCK)
    assert out.index("## 教材锚") < out.index(bb.REV_BEGIN) < out.index("## 上下游")


def test_upsert_idempotent():
    once = bb.upsert_block(FAM_WITH_ANCHOR, BLOCK)
    assert bb.upsert_block(once, BLOCK) == once
    twice = bb.upsert_block(once, BLOCK.replace("A · B", "C"))
    assert twice.count(bb.REV_BEGIN) == 1 and "C" in twice and "A · B" not in twice


def test_upsert_appends_when_no_sections():
    out = bb.upsert_block("只有正文", BLOCK)
    assert out.endswith(bb.REV_END + "\n") and out.startswith("只有正文")


def test_has_landing():
    assert not bb.has_landing("x", {"x": {"jiangtou": []}})
    assert bb.has_landing("x", {"x": {"csdiy_layer": ["labs/a.md"]}})
    assert not bb.has_landing("y", {"x": {}})


def test_first_prose_merges_colon_intro_with_next_paragraph():
    txt = "## 课程简介\n\n- 所属大学：MIT\n\n这门课让我记忆犹新的有两个部分：\n\n首先是教材，这本书一共四卷写得深入浅出，其次是 Pintos 项目让人受益匪浅。\n"
    s = bb.first_prose(txt, limit=60)
    assert s.startswith("这门课让我记忆犹新的有两个部分：首先是教材")


def test_render_section_warns_unmapped_and_links_mapped():
    u = "https://csdiy.wiki/x/"
    sec = {"name": "操作系统", "courses": [
        {"id": "操作系统/CS162", "title": "CS162", "url": u, "offered_by": "UCB", "prerequisites": "",
         "difficulty": "🌟🌟🌟", "summary": "评"},
        {"id": "操作系统/X", "title": "X", "url": u, "offered_by": "", "prerequisites": "",
         "difficulty": "", "summary": ""}]}
    m = {"操作系统/CS162": {"csdiy_layer": ["labs/xv6-6.S081-从零跑起来.md"]}}
    out = bb.render_section(sec, m)
    assert "| [CS162](https://csdiy.wiki/" in out
    assert "[labs/xv6-6.S081-从零跑起来](../labs/xv6-6.S081-从零跑起来.md)" in out
    assert out.count("⚠️ 待映射") == 1
