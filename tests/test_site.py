"""Regression checks for the static product cards and directory."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ProductTests(unittest.TestCase):
    def test_aminly_copy(self):
        home = (ROOT / "index.html").read_text()
        play = (ROOT / "play.html").read_text()
        schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', home, re.S)[1])
        products = next(node for node in schema["@graph"] if node["@type"] == "ItemList")
        aminly = next(item for item in products["itemListElement"] if item["name"] == "Aminly")
        self.assertIn("prayer times and adhan", aminly["description"])
        self.assertIn(f'<div class="project-desc">{aminly["description"]}</div>', home)
        self.assertRegex(play, r"name: 'Aminly'.*prayer times and adhan")
        self.assertNotRegex(home + play, r"(?i)accurate prayer times|(?:waktu|jadwal) s[ha]+lat (?:yang )?akurat")

    def test_directory(self):
        directory = (ROOT / "llms.txt").read_text()
        for section, entry in [
            ("For businesses", "[HRDex](https://hrdex.co/): attendance, leave and payslips for small businesses."),
            ("Apps for everyone", "[KPRKU by ArahTepat](https://kprku.arahtepat.com/): compares moving a home loan to another bank with staying."),
        ]:
            body = directory.split(f"## {section}\n", 1)[1].split("\n## ", 1)[0]
            self.assertIn("- " + entry, body.splitlines())
            self.assertEqual(directory.count(entry.split("):")[0] + ")"), 1)


if __name__ == "__main__":
    unittest.main()
