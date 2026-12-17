"""The emitted manifest must not contain a repository's remote configuration."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HELPER = Path(__file__).resolve().parents[1] / "scripts" / "inventory_sources.py"


class ManifestPrivacyTests(unittest.TestCase):
    def test_inventory_pins_commit_without_copying_remote(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "corpus"
            root.mkdir()
            repo = root / "demo"
            repo.mkdir()

            def git(*args):
                return subprocess.check_output(
                    ["git", "-C", str(repo), *args], text=True, stderr=subprocess.PIPE
                ).strip()

            git("init", "--template=", "-q")
            git(
                "-c", "user.name=Fixture", "-c", "user.email=fixture@example.org",
                "commit", "--allow-empty", "-m", "Synthetic source",
            )
            pin = git("rev-parse", "HEAD")
            git(
                "remote", "add", "origin",
                "https://fixture-user:synthetic-marker@example.org/source?private=fixture-only",
            )
            out = Path(tmp) / "manifests"
            out.mkdir()
            result = subprocess.run(
                [sys.executable, "-B", str(HELPER), "--root", str(root), "--out", str(out)],
                capture_output=True, text=True, check=True,
            )
            manifests = [f.read_text(encoding="utf-8") for f in out.glob("*.yaml")]
            self.assertTrue(manifests)
            self.assertTrue(any(pin in m and "repo_url: null" in m for m in manifests))
            outputs = result.stdout + result.stderr + "".join(manifests)
            for marker in ("synthetic-marker", "fixture-only", "example.org/source"):
                self.assertNotIn(marker, outputs)


if __name__ == "__main__":
    unittest.main()
