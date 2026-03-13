#!/usr/bin/env python3
"""Preprocess .tex file: wrap CJK character runs in {\cjkfont ...} groups."""
import re, sys

# Match runs of CJK characters (Hiragana, Katakana, CJK Ideographs, CJK punct, fullwidth, Hangul)
CJK_RE = re.compile(
    r'([\u3000-\u303F\u3040-\u309F\u30A0-\u30FF\u4E00-\u9FFF\uAC00-\uD7AF\uFF00-\uFFEF]+)'
)

def wrap_cjk(line):
    """Wrap CJK runs with {\cjkfont ...}, but skip lines that are comments or in preamble."""
    return CJK_RE.sub(r'{\\cjkfont \1}', line)

def process(inpath, outpath):
    with open(inpath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    out = []

    for line in lines:
        stripped = line.strip()

        # Remove the interchartokenstate block
        if '\\XeTeXinterchartokenstate' in stripped or \
           '\\newXeTeXintercharclass' in stripped or \
           '\\XeTeXcharclass' in stripped or \
           '\\XeTeXinterchartoks' in stripped or \
           ('\\count255=' in stripped and '\\loop' in stripped):
            continue
        # Remove comment lines about interchartoken
        if stripped.startswith('%') and ('interchar' in stripped.lower() or
                                         'Class 1' in stripped or
                                         'Assign CJK' in stripped or
                                         'Transition' in stripped or
                                         'auto-switch CJK' in stripped):
            continue

        # Skip wrapping on lines that define the cjkfont itself
        if '\\cjkfont' in stripped and ('newfontfamily' in stripped or 'BoldFont' in stripped or 'ItalicFont' in stripped):
            out.append(line)
            continue

        # Wrap CJK on all non-comment lines (including preamble for \title etc.)
        if not stripped.startswith('%') and CJK_RE.search(line):
            line = wrap_cjk(line)

        out.append(line)

    with open(outpath, 'w', encoding='utf-8') as f:
        f.writelines(out)
    print(f"Processed {inpath} -> {outpath}")
    # Count CJK wraps
    total = sum(len(CJK_RE.findall(l)) for l in out)
    print(f"  {total} CJK segments wrapped")

if __name__ == '__main__':
    inp = sys.argv[1] if len(sys.argv) > 1 else 'tcmg_rev13_jp.tex'
    outp = sys.argv[2] if len(sys.argv) > 2 else 'tcmg_rev13_jp_proc.tex'
    process(inp, outp)
