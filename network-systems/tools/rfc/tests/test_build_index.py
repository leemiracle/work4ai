# -*- coding: utf-8 -*-
"""build_index 单元测试：python tests/test_build_index.py 直接运行"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from build_index import parse_index

FIX = """~~~~
RFC INDEX
~~~~

0001 Host Software. S. Crocker. April 1969. (Format: TXT=...) (Status: UNKNOWN)

0016 Not Issued.

793 Transmission Control Protocol. J. Postel. September 1981. (Format:
     TXT, HTML) (Obsoletes RFC761) (Obsoleted by RFC9293) (Updated by
     RFC1122, RFC3168) (Status: INTERNET STANDARD)
     (DOI: 10.17487/RFC793)
"""


def test_parse():
    es = parse_index(FIX)
    assert len(es) == 3, f'expect 3 entries, got {len(es)}'
    e1, e2, e3 = es
    assert e1['num'] == 1 and e1['date'] == 'April 1969'
    assert e1['status'] == 'UNKNOWN'
    assert e2['num'] == 16 and e2['status'] == 'NOT ISSUED'
    assert e2['citation'].strip().endswith('Not Issued.')
    assert e3['num'] == 793 and e3['obsoletes'] == 'RFC761'
    assert e3['obsoleted_by'] == 'RFC9293'
    assert e3['updates'] == ''
    assert e3['updated_by'] == 'RFC1122, RFC3168'
    assert e3['status'] == 'INTERNET STANDARD'
    assert e3['doi'] == '10.17487/RFC793'
    assert 'Transmission Control Protocol' in e3['citation']
    assert 'September 1981' in e3['citation']
    print('test_parse OK')


if __name__ == '__main__':
    test_parse()
