"""Regression checks for the distributed snapshot. No target sources needed."""
import json
from pathlib import Path
import unittest
from tempfile import TemporaryDirectory
from build_index import folder_index

from uypocessor.uypo_loader import UypoLoader, UypoStall

CATALOG = Path(__file__).resolve().with_name("Dictionary_of_Dictionaries.uypo")


def plain(value):
    if hasattr(value, "fields"):
        return {k: plain(v) for k, v in value.fields.items()}
    if isinstance(value, list):
        return [plain(v) for v in value]
    return value


class CatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(CATALOG.with_suffix(".json").read_text(encoding="utf-8"))
        cls.host = UypoLoader([CATALOG])
        cls.host.scan()
        result = cls.host.evaluator.eval_source('Import Dictionary_of_Dictionaries@"0.2.0" as D', mode="Strict")
        if isinstance(result, UypoStall):
            raise AssertionError(result)

    def query(self, expr, reason=None):
        result = self.host.evaluator.eval_source("D." + expr, mode="Strict")
        if reason:
            self.assertIsInstance(result, UypoStall)
            self.assertEqual(result.reason, reason)
        else:
            self.assertNotIsInstance(result, UypoStall)
        return plain(result)

    def tearDown(self):
        self.assertEqual(set(self.host.workspace.modules), {"Dictionary_of_Dictionaries"})
        self.assertEqual(list(self.host.index), [("Dictionary_of_Dictionaries", "0.2.0")])

    def test_folder(self):
        cards = self.query("Folder()")
        self.assertEqual(cards, [r for r in self.data["References"] if r["Root"] == "Folder"])
        for card in cards:
            self.assertNotIn("Exports", card)
        for name in ("AI_Mind", "Systems_Spec", "Ted", "NVP"):
            self.assertIn(name, [r["Name"] for r in cards])
            self.query(f'Preview("{name}")', "Missing_Module")
        self.assertEqual(self.query('Providers("NVP_Same_Target")'), [])

    def test_locators(self):
        sections = self.data["Section_Index"]
        for doc in sections:
            lines = (CATALOG.parent / "references" / doc["Path"]).read_text(encoding="utf-8-sig").splitlines()
            for section in doc["Sections"]:
                self.assertIn(section["Title"], lines[section["Line"]-1].replace(chr(96), ""))
        for term, name in [("virtual shadow", "Ted"), ("balancing loop", "Systems_Spec"),
                           ("NVP_Same_Target", "NVP"), ("working memory", "AI_Mind")]:
            hits = self.query(f'Locate("{term}", "{name}")')
            self.assertTrue(hits)
            self.assertTrue(all(h["Name"] == name for h in hits))

    def test_operation_candidates(self):
        hits = self.query('Operations("Stock", "Systems@0.1.0")')
        self.assertEqual([r["Signature"] for r in hits],
                         ["Relation Stock.Project(Change: Flow) -> Number : Read",
                          "Relation Stock.Advance(Change: Flow) -> Number : Write"])
        self.assertEqual(self.query('Operations("Stock.Project")'), hits[:1])
        self.assertEqual(self.query('Operations("Validate_Stock")'), [])
        self.assertEqual(self.query('Operations("NVP_Same_Target")'), [])
        self.assertEqual(self.query('Operations("Stock", "Systems@0.1.1")'), [])

    def test_added_and_revised_documents(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "Example.md"
            path.write_text("# First edition\n## Old topic\n", encoding="utf-8")
            initial, _ = folder_index(Path(tmp), {})
            self.assertEqual(initial[0]["Review"], "Needs_Review")
            notes = {path.name: {"Name": "Example", "Reviewed_SHA256": initial[0]["SHA256"],
                                 "Summary": "Original interpretation."}}
            self.assertEqual(folder_index(Path(tmp), notes)[0][0]["Review"], "Reviewed")
            path.write_text("# Second edition\n## Updated topic\n", encoding="utf-8")
            revised, locations = folder_index(Path(tmp), notes)
            self.assertEqual(revised[0]["Review"], "Needs_Review")
            self.assertEqual(revised[0]["Summary"], "Second edition")
            self.assertEqual(locations[0]["Sections"][1]["Title"], "Updated topic")

    def test_mirror(self):
        self.assertEqual(self.query("Modules()"), self.data["Modules"])
        self.assertEqual(self.query("References()"), self.data["References"])

    def test_search(self):
        rows = self.query('Search("  GEOMETRY ")')
        self.assertIn("Spatial_Dictionary", [r["Name"] for r in rows])
        self.assertIn("Reference", [r["Kind"] for r in rows])
        self.assertEqual(self.query('Search("  ")'), [])
        self.query('Preview("Spatial_Simulation")', "Missing_Module")

    def test_names(self):
        self.assertEqual([r["Name"] for r in self.query('Providers("Clamp")')],
                         ["Computer_Basics", "Emotions"])
        self.assertEqual(self.query('Providers("clamp")'), [])
        self.assertEqual([r["Name"] for r in self.query('Providers("Create_Room")')], ["Room_Dictionary"])

    def test_versions(self):
        self.query('Preview("Master_Dictionary")', "Ambiguous_Version")
        self.query('Preview("Master_Dictionary", "9.0.0")', "Version_Mismatch")
        self.query('Preview("Master_Dictionary", "7.0.1", [], ["Master_Dictionary@7.0.0"])', "Version_Conflict")
        self.query('Preview("Room_Generator", Null, [], ["Spatial_Dictionary@9"])', "Version_Conflict")
        self.query('Preview("Room_Generator", Null, [], ["Spatial_Dictionary"])', "Invalid_Active_Pin")

    def test_grants_and_active_modules(self):
        self.assertEqual(self.query('Preview("Character_Suit").Missing_Grants'), ["Semantic_Provider"])
        plan = self.query('Preview("Character_Suit", Null, ["Semantic_Provider"], ["Emotions@1.0.0"])')
        self.assertEqual(plan["Missing_Grants"], [])
        self.assertEqual(plan["Pending"], ["Character_Suit@1.0.0"])

    def test_every_plan(self):
        entries = {m["Name"] + "@" + m["Version"]: m for m in self.data["Modules"]}
        self.assertEqual(len(entries), len(self.data["Modules"]))
        for key, m in entries.items():
            with self.subTest(key=key):
                plan = self.query('Preview(' + json.dumps(m["Name"]) + ', ' + json.dumps(m["Version"]) + ')')
                self.assertFalse(plan["Committed"])
                self.assertEqual(plan["Target"], m)
                self.assertEqual(plan["Pending"][-1], key)
                seen, grants = set(), set()
                for step in plan["Pending"]:
                    self.assertNotIn(step, seen)
                    self.assertTrue(set(entries[step]["Depends"]) <= seen)
                    seen.add(step)
                    grants.update(entries[step]["Requires"])
                self.assertEqual(set(plan["Missing_Grants"]), grants)


if __name__ == "__main__":
    unittest.main()
