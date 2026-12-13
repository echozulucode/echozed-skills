from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import okf03_authoring as bridge


EVIDENCE = b'An approved local source.\n\nA second observation.\n'


def plan():
    return {
        "slug": "motor",
        "type": "Procedure",
        "title": "on",
        "description": "Synthetic plan.",
        "generated_by": "codex/test-model",
        "generated_at": "2026-11-20T12:00:00Z",
        "sources": [{"id": "spec", "resource": "/evidence/source.txt"}],
        "claims": [{"text": "The documented case is intentionally synthetic.", "source_id": "spec",
                    "source_ref": f"doc:{sha256(EVIDENCE).hexdigest()}#L1", "authority_scope": "intent"}],
    }


class AuthoringTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "knowledge"

    def init_bundle(self):
        bridge.new_bundle(self.root, {"title": "Synthetic", "description": "Test", "license": "CC0-1.0"})
        evidence = self.root / "evidence" / "source.txt"
        evidence.parent.mkdir()
        evidence.write_bytes(EVIDENCE)

    def test_draft_and_root_metadata_round_trip(self):
        self.init_bundle()
        index = self.root / "index.md"
        original = index.read_bytes().replace(b'license: "CC0-1.0"\n', b'license: "CC0-1.0"\nx-fixture: retained\n')
        index.write_bytes(original)
        draft = bridge.write_draft(self.root, plan())
        self.assertEqual(index.read_bytes(), original)
        fm = bridge.read_frontmatter(draft)
        self.assertEqual(fm["title"], "on")
        self.assertEqual(fm["status"], "draft")
        self.assertEqual(fm["x-citations"][0]["source_id"], "spec")
        self.assertNotIn("verified", fm)
        self.assertNotIn("okf_version", fm)
        self.assertIn("[^spec]", draft.read_text(encoding="utf-8"))
        self.assertIsNone(bridge.read_frontmatter(self.root / "log.md"))
        with self.assertRaises(FileExistsError):
            bridge.write_draft(self.root, plan())

    def test_no_silent_upgrade_or_overwrite(self):
        self.root.mkdir()
        index = self.root / "index.md"
        for version in ('okf_version: "0.2"', "title: Undeclared"):
            prior = f"---\n{version}\n---\n# Bundle\n"
            index.write_text(prior, encoding="utf-8")
            with self.assertRaises(ValueError):
                bridge.write_draft(self.root, plan())
            with self.assertRaises(ValueError):
                self.init_bundle()
            self.assertEqual(index.read_text(encoding="utf-8"), prior)
            self.assertFalse((self.root / "concepts").exists())

    def test_unsafe_or_unbacked_claim_inputs_fail_closed(self):
        self.init_bundle()
        for key, value in (("generated_by", "human:pretend"), ("generated_at", "2026-11-20T12:00:00"),
                           ("type", "Attested Computation"), ("slug", "index"), ("directory", "../elsewhere"),
                           ("sources", []), ("verified", [{"by": "human:pretend"}])):
            p = plan()
            p[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                bridge.write_draft(self.root, p)
        p = plan()
        p["claims"][0]["source_id"] = "other"
        with self.assertRaises(ValueError):
            bridge.write_draft(self.root, p)
        for resource in ("file:///C:/private.txt", "//private/share", "../../private", "%2e%2e/%2E%2E/private", "https://user:secret@example.org/data"):
            p = plan()
            p["sources"][0]["resource"] = resource
            with self.subTest(resource=resource), self.assertRaises(ValueError):
                bridge.write_draft(self.root, p)
        self.assertFalse((self.root / "concepts").exists())

    def test_checks_pinned_evidence_before_writing(self):
        self.init_bundle()
        valid = plan()["claims"][0]["source_ref"]
        for resource, ref, reason in (
            ("/evidence/missing.txt", valid, "unavailable"),
            ("/evidence/source.txt", "doc:"+"0"*64+"#L1", "hash mismatch"),
            ("/evidence/source.txt", valid+"99", "absent or empty"),
            ("/evidence/source.txt", valid[:-1]+"2", "absent or empty"),
            ("/evidence/source.txt", valid[:-1]+"3-L1", "absent or empty"),
            ("/evidence/source.txt", "doc:fake#section=1", "draft evidence requires"),
            ("https://example.org/source.txt", valid, "draft evidence requires"),
        ):
            with self.subTest(resource=resource, ref=ref), self.assertRaisesRegex(ValueError, reason):
                p = plan()
                p["sources"][0]["resource"] = resource
                p["claims"][0]["source_ref"] = ref
                bridge.write_draft(self.root, p)
            self.assertFalse((self.root / "concepts").exists())

    def test_consumer_projection_leaves_history_untouched(self):
        self.init_bundle()
        path = self.root / "old.md"
        fm = {"type": "Procedure", "status": "deprecated", "superseded_by": "./next.md",
              "stale_after": "bad", "generated": {"by": "codex/test", "at": "2026-11-20"},
              "verified": [{"by": "human:historical", "at": "2026-11-19T23:59:59Z"},
                           {"by": "process:proof", "at": "2026-11-19T18:00:00-06:00"}]}
        text = bridge.frontmatter(fm) + "\n# Synthetic\n"
        path.write_text(text, encoding="utf-8")
        result = bridge.inspect_concept(self.root, "old.md")
        self.assertEqual(result["trust"], "machine-confirmed")
        self.assertEqual(result["superseded_by"], "./next.md")
        self.assertFalse(result["current"])
        self.assertTrue(result["stale"])
        self.assertEqual(path.read_text(encoding="utf-8"), text)
        fm["verified"] = {"by": "human:current", "at": "2026-11-19T18:00:00-06:00"}
        self.assertEqual(bridge.current_trust(fm), "human-reviewed")

    def test_untyped_reserved_and_duplicate_key(self):
        self.init_bundle()
        source = self.root / "README.md"
        source.write_text("# Ordinary docs\n", encoding="utf-8")
        self.assertEqual(bridge.inspect_concept(self.root, "README.md"), {"concept": False})
        with self.assertRaises(ValueError):
            bridge.inspect_concept(self.root, "index.md")
        source.write_text("---\ntype: A\ntype: B\n---\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            bridge.inspect_concept(self.root, "README.md")
