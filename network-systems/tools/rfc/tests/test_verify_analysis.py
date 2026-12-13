# -*- coding: utf-8 -*-
"""verify_analysis 单元测试：python tests/test_verify_analysis.py 直接运行"""
import sys
import pathlib
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from verify_analysis import parse_analysis, REQUIRED_SECTIONS

GOOD = """# RFC 0793 · Transmission Control Protocol

> T1 · 谱系正典 · 1981-09 · 状态：INTERNET STANDARD（Obsoletes RFC761）
> Obsoleted by: RFC9293 · DOI: 10.17487/RFC0793

---

## 一句话定位
{BODY}

## 历史坐标
{BODY}

## 核心机制解析
{BODY}

## 协议细节精读
```
此代码块内即使有汉字也不应计数：测试汉字测试汉字
```
{BODY}

## 设计权衡与批评
{BODY}

## 知识库锚点
{BODY}

## 实践速查
{BODY}
"""

BODY = '汉' * 350  # 每节 350 字，7 节共 2450（代码块内的不算）


def _write(tmp, name, text):
    p = pathlib.Path(tmp) / name
    p.write_text(text, encoding='utf-8')
    return p


def test_parse():
    with tempfile.TemporaryDirectory() as tmp:
        good = _write(tmp, 'rfc0793-tcp.md', GOOD.format(BODY=BODY))
        r = parse_analysis(good)
        assert r['num'] == 793 and r['t_tag'] == 'T1'
        assert r['hanzi'] == 2450, f'hanzi={r["hanzi"]}'
        assert r['missing_sections'] == [] and r['filename_ok']

        # 坏例 1：字数不足（每节 280 字 → 1960）
        bad1 = _write(tmp, 'rfc0768-udp.md',
                      GOOD.format(BODY='汉' * 280))
        r = parse_analysis(bad1)
        assert r['hanzi'] == 1960 and not r['ok']

        # 坏例 2：缺"实践速查"节
        bad2 = _write(tmp, 'rfc1035-dns.md',
                      GOOD.format(BODY=BODY).replace('## 实践速查', '## 附注'))
        r = parse_analysis(bad2)
        assert '实践速查' in r['missing_sections'] and not r['ok']

        # 坏例 3：文件名不规范
        bad3 = _write(tmp, 'rfc793TCP.md', GOOD.format(BODY=BODY))
        r = parse_analysis(bad3)
        assert not r['filename_ok'] and not r['ok']

        # 坏例 4：元信息缺 T 标签
        bad4 = _write(tmp, 'rfc0821-smtp.md',
                      GOOD.format(BODY=BODY).replace('> T1 ·', '> ·'))
        r = parse_analysis(bad4)
        assert r['t_tag'] == '' and not r['ok']
        print('test_parse OK')


if __name__ == '__main__':
    test_parse()
