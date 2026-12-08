import unittest
from pathlib import Path

from nexus_theme.brand import ASSETS

PUBLIC = Path(__file__).resolve().parent.parent / "public"


class TestBrandAssets(unittest.TestCase):
	def test_every_asset_exists(self):
		missing = [p for p in ASSETS.values() if not (PUBLIC / p).is_file()]
		self.assertEqual(missing, [])
