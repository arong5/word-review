# -*- coding: utf-8 -*-
"""把新词单装进网页（每天用一次）
用法:  python 更新词单.py 新词.txt
新词.txt 每行一个：  benefit 利益，好处；有益于
会做三件事：① 写 today-words.txt ② 更新 index.html 里内置的 DEFAULT_WORDS ③ 归档到 词单/日期.txt
"""
import os, re, sys, shutil, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(ROOT, 'index.html')
TODAY = os.path.join(ROOT, 'today-words.txt')
ARCHIVE = os.path.join(ROOT, '词单')


def main(path):
    if not path or not os.path.exists(path):
        print('用法: python 更新词单.py 新词.txt')
        return 1
    with open(path, encoding='utf-8-sig') as f:
        raw = [l.strip() for l in f if l.strip()]

    pairs, seen, out_lines, group = [], set(), [], 1
    for line in raw:
        gm = re.match(r'^#*\s*group\s*([1-9])\s*$', line, re.I)
        if gm:
            group = int(gm.group(1))
            out_lines.append('## Group ' + gm.group(1))   # 分组标题原样保留
            continue
        parts = line.split(None, 1)
        word = parts[0].strip()
        meaning = parts[1].strip() if len(parts) > 1 else ''
        if not re.match(r"^[A-Za-z][A-Za-z'\u2019\- ]*$", word):
            continue
        key = word.lower()
        if key in seen:
            continue
        seen.add(key)
        pairs.append((word, meaning, group))
        out_lines.append(word + (' ' + meaning if meaning else ''))
    if not pairs:
        print('没有解析到单词，检查一下文件格式（每行：单词 中文）')
        return 1

    with open(TODAY, 'w', encoding='utf-8') as f:
        for line in out_lines:
            f.write(line + '\n')

    with open(INDEX, encoding='utf-8') as f:
        html = f.read()
    items = ',\n'.join("  {word:'%s', meaning:'%s', group:%d}"
                       % (w.replace("'", "\\'"), m.replace("'", "\\'"), g) for w, m, g in pairs)
    block = 'const DEFAULT_WORDS = [\n' + items + '\n];'
    new_html, n = re.subn(r'const DEFAULT_WORDS = \[.*?\n\];', block, html, count=1, flags=re.S)
    if n != 1:
        print('!! 没能在 index.html 里找到 DEFAULT_WORDS，未修改网页')
        return 1
    with open(INDEX, 'w', encoding='utf-8') as f:
        f.write(new_html)

    os.makedirs(ARCHIVE, exist_ok=True)
    day = datetime.date.today().isoformat()
    shutil.copyfile(TODAY, os.path.join(ARCHIVE, day + '.txt'))
    print('%s：已装入 %d 个单词（today-words.txt + index.html + 词单/%s.txt）' % (day, len(pairs), day))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))
