import unittest

from nexus_theme.variables.catalog import load_daftra, load_mappings


class TestVariableCatalog(unittest.TestCase):
    def test_complete_daftra_catalog(self):
        rows = load_daftra()
        self.assertEqual(len(rows), 331)
        self.assertEqual(len({row["section"] for row in rows}), 9)
        self.assertEqual(len({row["code"] for row in rows}), 288)

    def test_mapping_registry_starts_without_guessed_matches(self):
        self.assertEqual(load_mappings(), [])
