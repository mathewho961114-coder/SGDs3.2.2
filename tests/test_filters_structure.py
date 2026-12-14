import json
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Elements(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = {}
        self.ancestors = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.tags[attrs['id']] = (tag, attrs, tuple(self.ancestors))
        if tag not in {'input', 'br', 'meta', 'link', 'img', 'hr'}:
            self.ancestors.append(attrs.get('class', ''))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in {'input', 'br', 'meta', 'link', 'img', 'hr'}:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.ancestors:
            self.ancestors.pop()


class FilterStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dom = Elements()
        cls.dom.feed((ROOT/'static/index.html').read_text(encoding='utf-8'))

    def test_required_controls_and_valid_markup(self):
        for name in ('province-list', 'province', 'province-note', 'rec-metric-label', 'view', 'csv'):
            self.assertIn(name, self.dom.tags)

    def test_range_uses_shared_track(self):
        for name in ('from', 'to'):
            tag, attrs, parents = self.dom.tags[name]
            self.assertEqual(tag, 'input')
            self.assertEqual(attrs['type'], 'range')
            self.assertIn('dual-range', parents)

    def test_single_year_has_no_slider(self):
        self.assertNotIn('rec-year-slider', self.dom.tags)
        self.assertIn('rec-year-list', self.dom.tags)

    def test_traditional_province_names(self):
        names = json.loads((ROOT/'static/provinces.json').read_text(encoding='utf-8'))
        all_names = [item['name'] for rows in names.values() for item in rows]
        for old in ('爱知县', '广东省', '澳大利亚首都领地'):
            self.assertNotIn(old, all_names)
        for new in ('愛知縣', '廣東省'):
            self.assertIn(new, all_names)


if __name__ == '__main__':
    unittest.main()
