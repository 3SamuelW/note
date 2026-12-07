"""Audit generated HTML without dumping entire notes into the conversation.

Run after `mkdocs build`: python scripts/audit_rendering.py
The JSON output can also be passed to a MathJax TeX validator.
"""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]


class Audit(HTMLParser):
    def __init__(self, page):
        super().__init__(convert_charrefs=True)
        self.page = page
        self.stack = []
        self.math = []
        self.formulas = []
        self.errors = []
        self.paragraph = None
        self.headings = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}:
            return
        is_math = 'arithmatex' in attrs.get('class', '').split()
        self.stack.append((tag, is_math))
        if 'article' not in [t for t, _ in self.stack]:
            return
        if is_math:
            if self.math:
                self.errors.append('Nested arithmatex wrappers')
            self.math.append({'page': str(self.page.relative_to(ROOT)), 'tex': '', 'display': tag == 'div'})
        if tag == 'p':
            self.paragraph = ''
        if re.fullmatch(r'h[1-6]', tag):
            level = int(tag[1])
            if self.headings and level > self.headings[-1] + 1:
                self.errors.append(f'Heading jumps from H{self.headings[-1]} to H{level}')
            self.headings.append(level)

    def handle_data(self, data):
        for formula in self.math:
            formula['tex'] += data
        if self.paragraph is not None:
            self.paragraph += data

    def handle_endtag(self, tag):
        if not any(t == tag for t, _ in self.stack):
            return
        while self.stack:
            name, is_math = self.stack.pop()
            if is_math and self.math:
                formula = self.math.pop()
                formula['tex'] = formula['tex'][2:-2]
                self.formulas.append(formula)
            if name == tag:
                break
        if tag == 'p' and self.paragraph is not None:
            if re.search(r'(?:^|\n)\s*(?:[-+] |#{1,6} |> )', self.paragraph.strip()):
                self.errors.append('Unrendered list, heading or block quote in paragraph')
            if '\u7b54\u6848' in self.paragraph and '\u89e3\u6790' in self.paragraph:
                if re.match(r'^\s*\u7b54\u6848[\uff1a:]', self.paragraph):
                    self.errors.append('Answer and explanation share a paragraph')
            self.paragraph = None


def main():
    errors, formulas = [], []
    pages = list((ROOT / 'site').rglob('*.html'))
    for source in (ROOT / 'docs').rglob('*.md'):
        text = source.read_text(encoding='utf-8')
        if '\ufffd' in text:
            errors.append(f'{source}: replacement character')
    for page in pages:
        parser = Audit(page)
        parser.feed(page.read_text(encoding='utf-8'))
        errors.extend(f'{page.relative_to(ROOT)}: {error}' for error in parser.errors)
        if parser.headings and parser.headings.count(1) != 1:
            errors.append(f'{page.relative_to(ROOT)}: expected one H1')
        formulas.extend(parser.formulas)
    output = ROOT / 'temp' / 'formulas.json'
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(formulas, ensure_ascii=False), encoding='utf-8')
    print(json.dumps({'pages': len(pages), 'formulas': len(formulas), 'errors': dict(Counter(errors))}, ensure_ascii=False, indent=2))
    raise SystemExit(bool(errors) or not pages)


if __name__ == '__main__':
    main()
