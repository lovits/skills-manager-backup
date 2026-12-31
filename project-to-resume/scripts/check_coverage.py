#!/usr/bin/env python3
"""Read a project analysis ledger and check local article links, without network I/O."""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

HEADER = '维度 对象 状态 文章 依据 说明'.split()
DIMS = '工程 业务 技术 关系 证据'.split()
STATES = '已核实 部分 待查 排除'.split()
LINK = re.compile(r'\[[^\]\n]*\]\((?:<([^>]+)>|([^\s)]+))(?:\s+"[^"]*")?\)')


def check(root):
    errors, gaps, visited, seen = [], [], set(), set()
    totals = {dim: Counter() for dim in DIMS}
    pending = []

    def article(path, where):
        resolved = path.resolve()
        if root not in resolved.parents or resolved.suffix.lower() != '.md' or not resolved.is_file():
            errors.append(f'{where} 文章不存在或超出目录 {path.name}')
        elif resolved not in visited:
            pending.append(resolved)
            visited.add(resolved)

    article(root / 'README.md', '导航')
    ledger = root / '覆盖.tsv'
    if not ledger.is_file() or ledger.is_symlink():
        raise ValueError('缺少目录内的常规文件 覆盖.tsv')
    with ledger.open(encoding='utf-8-sig', newline='') as fp:
        rows = csv.reader(fp, delimiter='\t')
        if next(rows, None) != HEADER:
            raise ValueError('表头应以制表符分隔 ' + ' '.join(HEADER))
        for row in rows:
            if not row:
                continue
            where = f'覆盖.tsv 第{rows.line_num}行'
            if len(row) != len(HEADER):
                errors.append(where + ' 需要六列')
                continue
            dim, name, status, docs, source, note = [v.strip() for v in row]
            if dim not in DIMS or status not in STATES or name in ('', '-'):
                errors.append(where + ' 维度、对象或状态无效')
                continue
            if (dim, name) in seen:
                errors.append(where + ' 同维度对象重复 ' + name)
            seen.add((dim, name))
            totals[dim][status] += 1
            if status == '已核实' and (source in ('', '-') or docs in ('', '-')):
                errors.append(where + ' 已核实项缺文章或依据')
            if status != '已核实' and note in ('', '-'):
                errors.append(where + ' 缺待查或排除原因')
            if status in ('待查', '部分'):
                gaps.append(f'{dim} / {name}（{status}） {note}')
            if docs not in ('', '-'):
                for target in docs.split('|'):
                    article(root / target.strip(), where)
    for dim, counts in totals.items():
        if not counts:
            errors.append('未登记维度 ' + dim)
        print(dim, ' '.join(f'{s} {counts[s]}' for s in STATES))
    while pending:
        path = pending.pop()
        fence = None
        for line_no, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
            marker = re.match(r'^\s*(`{3,}|~{3,})', line)
            if marker:
                if not fence:
                    fence = marker[1]
                elif marker[1].startswith(fence):
                    fence = None
                continue
            if fence:
                continue
            for m in LINK.finditer(re.sub(r'`[^`]*`', '', line)):
                raw = m[1] or m[2]
                if re.match(r'^(?:[a-zA-Z][\w+.-]*:|//)', raw):
                    continue
                target = unquote(re.split(r'[?#]', raw, maxsplit=1)[0])
                if target.lower().endswith('.md'):
                    article(path.parent / target, f'{path.relative_to(root)} 第{line_no}行')
    for item in errors:
        print('错误', item)
    for item in gaps:
        print('未闭合', item)
    print(f'检查 {len(visited)} 篇文档，{len(errors)} 个格式或路径问题，{len(gaps)} 项待补证。仍需回查原始清单和事实。')
    return 2 if errors else int(bool(gaps))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    try:
        raise SystemExit(check(args.root.resolve()))
    except (OSError, ValueError, csv.Error, RuntimeError) as exc:
        parser.error(str(exc))
