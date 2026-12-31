"""Offline regression checks for the static site. Run with unittest discovery."""

from hashlib import sha256
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unittest
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://uncle-z.com"
HOMES = {"en": "/", "id": "/id/"}
APPS = ("aminly santura spliteasy zaditos hrdex kprku pakem knurl "
        "skoru toolzpad kota quay runa").split()


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.source = path.read_text(encoding="utf-8")
        self.tags = {}
        self.ids = []
        self.words = []
        self.graph = []
        self.visible = False
        self.feed(self.source)
        self.close()
        for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.source, re.S):
            data = json.loads(raw)
            self.graph.extend(data.get("@graph", [data]))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.setdefault(tag, []).append(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "body":
            self.visible = True
        if tag in ("script", "style"):
            self.visible = False

    def handle_data(self, data):
        if self.visible:
            self.words.extend(data.split())

    def links(self, rel):
        return [a for a in self.tags["link"] if a["rel"] == rel]

    def meta(self, key):
        return [m["content"] for m in self.tags["meta"]
                if m.get("name", m.get("property")) == key]


PAGES = {"/": Page(ROOT / "index.html"), "/id/": Page(ROOT / "id/index.html")}
PAGES.update({"/" + f.stem: Page(f) for f in ROOT.glob("*.html") if f.name != "index.html"})


class SiteTests(unittest.TestCase):
    def test_metadata(self):
        for path, page in PAGES.items():
            with self.subTest(path=path):
                self.assertEqual(len(page.tags.get("h1", [])), 1)
                self.assertEqual(len(page.ids), len(set(page.ids)))
                title, = re.findall(r"<title>(.*?)</title>", page.source, re.S)
                description, = page.meta("description")
                self.assertTrue(0 < len(title.strip()) <= 60)
                self.assertTrue(0 < len(description.strip()) <= 155)
                self.assertEqual([a["href"] for a in page.links("canonical")], [ORIGIN + path])
                self.assertEqual(page.meta("og:url"), [ORIGIN + path])
                self.assertEqual(page.meta("og:description"), [description])
                image, = page.meta("og:image")
                self.assertTrue(image.startswith(ORIGIN + "/assets/"))
                self.assertTrue((ROOT / image[len(ORIGIN) + 1:]).is_file())

    def test_languages(self):
        expected = {**HOMES, "x-default": "/"}
        for path, page in PAGES.items():
            pairs = {a["hreflang"]: a["href"] for a in page.links("alternate")}
            self.assertEqual(pairs, {k: ORIGIN + v for k, v in expected.items()}
                             if path in HOMES.values() else {})
        for lang, path in HOMES.items():
            page = PAGES[path]
            self.assertEqual(page.tags["html"][0]["lang"], lang)
            other = "id" if lang == "en" else "en"
            self.assertTrue(any(a.get("hreflang") == other and a["href"] == HOMES[other]
                                for a in page.tags["a"]))

    def test_sitemap(self):
        tree = ET.parse(ROOT / "sitemap.xml")
        urls = [node.text for node in tree.findall(".//{*}loc")]
        self.assertCountEqual(urls, [ORIGIN + path for path in PAGES])
        self.assertIn("Sitemap: " + ORIGIN + "/sitemap.xml", (ROOT / "robots.txt").read_text())
        self.assertTrue((ROOT / "Zaid-Yasyaf-Resume.pdf").read_bytes().startswith(b"%PDF"))

    def test_local_links_and_assets(self):
        for path, page in PAGES.items():
            refs = [a["href"] for tag in ("a", "link") for a in page.tags[tag]]
            for tag in ("img", "source", "script"):
                for item in page.tags.get(tag, []):
                    if "src" in item:
                        refs.append(item["src"])
                    if "srcset" in item:
                        refs.extend(x.split()[0] for x in item["srcset"].split(","))
            for ref in refs:
                target = urlsplit(urljoin(ORIGIN + path, ref))
                if target.netloc != "uncle-z.com":
                    continue
                dest = target.path.removesuffix(".html")
                dest = dest.removesuffix("index") if dest.endswith("/index") else dest
                with self.subTest(path=path, ref=ref):
                    if dest in PAGES:
                        if target.fragment:
                            self.assertIn(target.fragment, PAGES[dest].ids)
                    else:
                        self.assertTrue((ROOT / target.path.lstrip("/")).is_file())
        for css in ROOT.glob("*.css"):
            for asset in re.findall(r'url\("([^"]+)"\)', css.read_text()):
                self.assertTrue((ROOT / asset.lstrip("/")).is_file(), asset)

    def test_pictures(self):
        for page in PAGES.values():
            pictures = page.tags.get("img", [])
            if pictures:
                self.assertEqual(pictures[0]["fetchpriority"], "high")
                self.assertNotEqual(pictures[0].get("loading"), "lazy")
            for picture in pictures:
                self.assertTrue({"width", "height", "alt"} <= picture.keys())
                if not picture["src"].endswith(".svg"):
                    self.assertIn("srcset", picture)

    def test_no_faq(self):
        # The approved site has no FAQ, either in the page or in search results.
        for path, page in PAGES.items():
            self.assertNotIn("FAQPage", page.source, path)
            self.assertNotIn("summary", page.tags, path)
            self.assertNotIn("faq", page.ids, path)

    def test_policies_unchanged(self):
        # Body words in document order before the redesign, excluding markup.
        for path, digest in {
            "/privacy": "99be112b835b2f7aaf2c26712e72b56a2f1c6700c17100bb2990afc128fcb9ce",
            "/refund": "438738a92baea4de25aad836fcbaa6946ad01d67356abfe44fd145789b6d108b",
            "/terms": "e9c00fb7f953bd67d98e61aef09818f127a46c29ce5c2c93db13cf2060789b62",
        }.items():
            self.assertEqual(sha256(" ".join(PAGES[path].words).encode()).hexdigest(), digest, path)


class ProductTests(unittest.TestCase):
    def test_aminly_copy(self):
        home = PAGES["/"]
        play = PAGES["/play"].source
        products = next(node for node in home.graph if node["@type"] == "ItemList")
        aminly = next(item for item in products["itemListElement"] if item["name"] == "Aminly")
        self.assertIn("Prayer times and adhan", aminly["description"])
        self.assertIn(aminly["description"], " ".join(home.words))
        self.assertRegex(play, r"name: 'Aminly'.*prayer times and adhan")
        self.assertNotRegex(home.source + PAGES["/id/"].source + play,
                            r"(?i)accurate prayer times|(?:waktu|jadwal) s[ha]+lat (?:yang )?akurat")

    def test_shelf_and_structured_data(self):
        for path in HOMES.values():
            page = PAGES[path]
            items = next(n for n in page.graph if n["@type"] == "ItemList")["itemListElement"]
            self.assertEqual([a["href"][1:] for a in page.tags["a"] if a["href"].startswith("#") and a["href"][1:] in APPS], APPS)
            self.assertEqual([i["position"] for i in items], list(range(1, 14)))
            for slug, item in zip(APPS, items):
                with self.subTest(path=path, app=slug):
                    section = page.source.split(f'id="{slug}"', 1)[1]
                    section = re.split(r"</(?:article|li)>", section, maxsplit=1)[0]
                    product = section_text(section)
                    self.assertIn(item["name"], product)
                    self.assertIn(item["description"], product)
                    self.assertIn(f'href="{item["url"]}"', section)
                    if slug in APPS[5:]:
                        sentence = item["description"].removesuffix(".")
                        self.assertNotIn(".", sentence)
                        self.assertLessEqual(len(sentence), 60)
            self.assertEqual(items[5]["name"], "KPRKU by ArahTepat")

    def test_availability(self):
        for lang, labels in {
            "en": {
                "kota": "In closed testing on Android and iPhone",
                "quay": "macOS, Windows and Linux",
                "runa": "Just starting. In Indonesian.",
            },
            "id": {
                "kota": "Sedang uji tertutup di Android dan iPhone",
                "quay": "macOS, Windows, dan Linux",
                "runa": "Baru dimulai",
            },
        }.items():
            home = PAGES[HOMES[lang]]
            for slug, label in labels.items():
                row = home.source.split(f'id="{slug}"', 1)[1].split("</li>", 1)[0]
                self.assertIn(f'<p class="where">{label}</p>', row)
                self.assertNotRegex(row, r"apps\.apple|play\.google|appgallery")

    def test_directory(self):
        directory = (ROOT / "llms.txt").read_text()
        for section, entry in [
            ("For businesses", "[HRDex](https://hrdex.co/): Attendance and leave over WhatsApp for shift-run shops."),
            ("Apps for everyone", "[KPRKU by ArahTepat](https://kprku.arahtepat.com/): The net saving of moving your home loan to another bank."),
        ]:
            body = directory.split(f"## {section}\n", 1)[1].split("\n## ", 1)[0]
            self.assertIn("- " + entry, body)
            self.assertEqual(directory.count(entry.split("):")[0] + ")"), 1)
        items = next(n for n in PAGES["/"].graph if n["@type"] == "ItemList")["itemListElement"]
        for item in items:
            self.assertIn(f']({item["url"]}): {item["description"]}', directory)


def section_text(section):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", section)).split())


if __name__ == "__main__":
    unittest.main()
