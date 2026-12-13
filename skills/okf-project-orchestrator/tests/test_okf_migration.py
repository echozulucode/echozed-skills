import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import okf_migrate as m
import okf03_release_policy as gate

ROOT=Path(__file__).parent/"fixtures"


class Migration(unittest.TestCase):
    def test_routes(self):
        for old,new in sorted(m.ROUTES):
            with self.subTest(old=old,new=new), tempfile.TemporaryDirectory() as tmp:
                src=ROOT/old
                original=m.snapshot(src)
                receipt,expected=m.plan_files(original,new)
                assert receipt["changed"]
                one=Path(tmp)/"one"
                two=Path(tmp)/"two"
                self.assertEqual(m.stage(src,one,receipt),m.stage(src,two,receipt))
                self.assertEqual(m.snapshot(one),expected)
                self.assertEqual(m.snapshot(src),original)
                self.assertEqual(expected["evidence/receipt.txt"],original["evidence/receipt.txt"])
                after,body,_=m.split_md(expected["concepts/item.md"])
                before,original_body,_=m.split_md(original["concepts/item.md"])
                self.assertEqual(body,original_body)
                self.assertEqual(after["x-fixture"],before["x-fixture"])
                self.assertEqual(after["verified"],before["verified"])
                self.assertEqual(receipt["structured_targets"][0]["target"],"evidence/receipt.txt")
                self.assertEqual(after["sources"][0]["resource"],"/evidence/receipt.txt" if new=="0.3" else "evidence/receipt.txt")
                self.assertEqual(bool(receipt["trust_changes"]),new=="0.3")
                if old=="0.1":
                    self.assertNotIn("timestamp",after)
                    self.assertEqual(after["x-legacy-timestamp"],before["timestamp"])
                checker=os.environ.get("OKF03_CHECKER")
                if checker and new=="0.3":
                    subprocess.run([sys.executable,"-B",checker,str(one),"--strict"],check=True,capture_output=True)
                checker02=os.environ.get("OKF02_CHECKER")
                if checker02 and new=="0.2":
                    subprocess.run([sys.executable,"-B",checker02,"--bundle",str(one),"--base-only"],check=True,capture_output=True)

    def test_fail_closed_for_legacy_citations_ambiguity_and_unknown_routes(self):
        files=m.snapshot(ROOT/"0.1")
        for name,content,reason in (
            ("concepts/item.md", files["concepts/item.md"]+b"\n# Citations\n- Historical source\n","manual claim"),
            ("concepts/evidence/receipt.txt",b"Alternate evidence\n","ambiguous"),
            ("index.md",b"# Unversioned\n","unsupported migration"),
            ("index.md",b'---\nokf_version: "0.3"\n---\n',"unsupported migration"),
            ("index.md",b'---\nokf_version: "0.4"\n---\n',"unsupported migration"),
            ("log.md",b'---\nrecord: historic\n---\n',"reserved-file"),
        ):
            with self.subTest(reason=reason,name=name),self.assertRaisesRegex(ValueError,reason):
                m.plan_files(files|{name:content},"0.3")

    @unittest.skipUnless(os.name == "nt", "Windows short path")
    def test_windows_short_parent_stages_to_the_same_directory(self):
        import ctypes

        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp) / "OKF long destination parent"
            parent.mkdir()
            buf = ctypes.create_unicode_buffer(32768)
            size = ctypes.windll.kernel32.GetShortPathNameW(str(parent), buf, len(buf))
            if not 0 < size < len(buf):
                self.skipTest("short path not available")
            alias = Path(buf.value)
            if alias == alias.resolve():
                self.skipTest("8.3 short names are unavailable on this volume")
            self.assertTrue(alias.samefile(parent))
            src = ROOT / "0.2"
            receipt, expected = m.plan_files(m.snapshot(src), "0.3")
            m.stage(src, alias / "staged", receipt)
            self.assertEqual(m.snapshot(parent / "staged"), expected)

    def test_rejects_overlapping_and_parent_traversal_destinations(self):
        import shutil

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "source"
            shutil.copytree(ROOT / "0.2", src)
            receipt, _ = m.plan_files(m.snapshot(src), "0.3")
            for dest in (src / "staged", src / ".." / "staged"):
                with self.subTest(dest=dest), self.assertRaises(ValueError):
                    m.stage(src, dest, receipt)
                self.assertFalse(dest.exists())

    def test_rejects_redirected_destination_ancestors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parent = root / "actual"
            parent.mkdir()
            alias = root / "redirect"
            try:
                alias.symlink_to(parent, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("directory symlinks unavailable")
            src = ROOT / "0.2"
            receipt, _ = m.plan_files(m.snapshot(src), "0.3")
            with self.assertRaises(ValueError):
                m.stage(src, alias / "staged", receipt)
            self.assertFalse((parent / "staged").exists())

    def test_stale_plan_and_overwrite_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            import shutil
            src=Path(tmp)/"original"
            shutil.copytree(ROOT/"0.2",src)
            dst=Path(tmp)/"staged"
            receipt,_=m.plan_files(m.snapshot(src),"0.3")
            (src/"evidence/receipt.txt").write_bytes(b"new evidence")
            with self.assertRaisesRegex(ValueError,"plan changed"):
                m.stage(src,dst,receipt)
            self.assertFalse(dst.exists())
            receipt,_=m.plan_files(m.snapshot(src),"0.3")
            dst.mkdir()
            (dst/"keep").write_bytes(b"unchanged")
            with self.assertRaisesRegex(ValueError,"new independent"):
                m.stage(src,dst,receipt)
            self.assertEqual((dst/"keep").read_bytes(),b"unchanged")


class ReleasePolicy(unittest.TestCase):
    def setUp(self):
        self.files=m.snapshot(ROOT/"0.3")
        self.policy=json.dumps({"version":"okf-release-policy/1","destinations":{"internal":"internal-machine","public":"human-required"}}).encode()
        self.receipt=dict(bundle_sha256=gate.bundle_digest(self.files),policy_sha256=m.digest(self.policy),
                          destination="internal",classification="internal",risk="low",
                          maintainer="agent:okf",checker="process:independent-ci",
                          checks={k:"pass" for k in gate.CHECKS},approval=None)

    def verdict(self,changes=None,*,dest="internal",trusted=True,files=None):
        receipt=copy.deepcopy(self.receipt)
        receipt.update(changes or {})
        data=json.dumps(receipt).encode()
        return gate.evaluate(files or self.files,dest,self.policy,data,m.digest(self.policy),
                             m.digest(data) if trusted else "0"*64)["eligible"]

    def test_policy_subcases(self):
        self.assertTrue(self.verdict())
        public={"destination":"public","classification":"public","approval":{"by":"human:reviewer","decision":"approve"}}
        self.assertTrue(self.verdict(public,dest="public"))
        for changes, dest in (
            ({"risk":"high"},"internal"),
            ({"classification":"sensitive"},"internal"),
            ({"checker":"agent:okf"},"internal"),
            ({"checks":{k:"pass" for k in gate.CHECKS if k!="evidence"}},"internal"),
            ({"checks":{k:("unknown" if k=="ledger" else "pass") for k in gate.CHECKS}},"internal"),
            (public|{"approval":None},"public"),
            (public|{"approval":{"by":"agent:okf","decision":"approve"}},"public"),
            (public,"internal"),
            ({},"unlisted"),
        ):
            with self.subTest(changes=changes,dest=dest):
                self.assertFalse(self.verdict(changes,dest=dest))
        self.assertFalse(self.verdict(trusted=False))
        self.assertFalse(self.verdict(files=self.files|{"evidence/receipt.txt":b"changed"}))
        draft=self.files|{"concepts/item.md":self.files["concepts/item.md"].replace(b"status: stable",b"status: draft")}
        self.assertFalse(self.verdict({"bundle_sha256":gate.bundle_digest(draft)},files=draft))


if __name__=="__main__":
    unittest.main()
