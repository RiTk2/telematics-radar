import json, shutil, sys, unittest, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "agent"))
import update as U

DATA = json.loads(U.DATA.read_text(encoding="utf-8"))
SRC = "https://example.com/x"

def good_add():
    return {"op": "add", "collection": "competitors", "reason": "r", "source_url": SRC, "item": {
        "id": "newco", "name": "NewCo", "kind": "direct", "threat": "low", "tga": "claim", "tgaNote": "n", "gov": "g",
        "price": "p", "scale": "s", "strengths": ["a"], "why": "w", "links": [["t", SRC]], "isNew": True, "newNote": "x"}}

class T(unittest.TestCase):
    def test_add_and_update(self):
        patch = {"summary": "s", "ops": [good_add(),
                 {"op": "update", "collection": "competitors", "id": "zard", "fields": {"threat": "high"}, "reason": "r", "source_url": SRC}],
                 "sources": [["s", SRC]]}
        clean, src = U.validate_patch(patch, DATA)
        new, ch = U.apply_patch(DATA, clean, src, "s", "t", "2027-01-01")
        self.assertEqual(len(new["competitors"]), len(DATA["competitors"]) + 1)
        z = next(c for c in new["competitors"] if c["id"] == "zard")
        self.assertEqual(z["threat"], "high")
        self.assertEqual(ch[1]["old"]["threat"], "med")           # القيمة القديمة محفوظة
        old_z = next(c for c in DATA["competitors"] if c["id"] == "zard")
        self.assertEqual(old_z["threat"], "med")                  # الأصل لم يتغير
        self.assertIn(["s", SRC], new["sources"])

    def rejects(self, op, msg=None):
        with self.assertRaises(U.PatchError):
            U.validate_patch({"summary": "s", "ops": [op]}, DATA)

    def test_rejections(self):
        self.rejects({"op": "delete", "collection": "clients", "id": "lumi", "reason": "r", "source_url": SRC})
        a = good_add(); a["source_url"] = "javascript:alert(1)"; self.rejects(a)
        a = good_add(); a["item"]["id"] = "zard"; self.rejects(a)                 # معرّف مكرر
        a = good_add(); a["item"]["threat"] = "huge"; self.rejects(a)
        a = good_add(); a["item"]["tga"] = "listed"; self.rejects(a)               # اعتماد بلا مصدر رسمي
        a = good_add(); a["item"]["evil"] = "x"; self.rejects(a)
        a = good_add(); a["item"]["links"] = [["t", "javascript:x"]]; self.rejects(a)
        a = good_add(); del a["reason"]; self.rejects(a)
        self.rejects({"op": "update", "collection": "competitors", "id": "nope", "fields": {"threat": "low"}, "reason": "r", "source_url": SRC})
        self.rejects({"op": "update", "collection": "competitors", "id": "zard", "fields": {"id": "x"}, "reason": "r", "source_url": SRC})

    def test_official_listed_ok(self):
        a = good_add(); a["item"]["tga"] = "listed"; a["source_url"] = "https://www.tga.gov.sa/LicensedCompanies/LicensedCompany/7"
        U.validate_patch({"summary": "s", "ops": [a]}, DATA)

    def test_client_vendor_and_duplicates(self):
        c = {"op": "add", "collection": "clients", "reason": "r", "source_url": SRC, "item": {
            "id": "c-abc", "name": "عميل جديد", "vendor": "none", "sector": "s", "note": "n", "fleet": 12}}
        U.validate_patch({"summary": "s", "ops": [c]}, DATA)
        bad = json.loads(json.dumps(c)); bad["item"]["vendor"] = "ghost"; self.rejects(bad)
        dup = json.loads(json.dumps(c)); dup["item"]["name"] = "  بدجت السعودية (Budget Saudi) "; self.rejects(dup)
        dupc = good_add(); dupc["item"]["name"] = "zard — زارد".upper(); dupc["item"]["name"] = "ZARD — زارد"; self.rejects(dupc)
        # عميل يستخدم منافسًا يُضاف في نفس الملف
        c2 = json.loads(json.dumps(c)); c2["item"]["vendor"] = "newco"
        U.validate_patch({"summary": "s", "ops": [good_add(), c2]}, DATA)

    def test_english_merge(self):
        op = {"op": "update", "collection": "competitors", "id": "zard", "fields": {"why": "جديد", "en": {"why": "New text"}},
              "reason": "r", "reason_en": "r en", "source_url": SRC}
        clean, _ = U.validate_patch({"summary": "s", "ops": [op]}, DATA)
        new, ch = U.apply_patch(DATA, clean, [], "s", "t", "2027-01-01")
        z = next(c for c in new["competitors"] if c["id"] == "zard")
        self.assertEqual(z["en"]["why"], "New text")
        self.assertIn("strengths", z["en"])                      # بقية الترجمة محفوظة
        self.assertEqual(ch[0]["reason_en"], "r en")
        bad = json.loads(json.dumps(op)); bad["fields"]["en"] = {"evil": "x"}; self.rejects(bad)
        a = good_add(); a["item"]["links"] = [["ع", SRC, "en label"]]; U.validate_patch({"summary": "s", "ops": [a]}, DATA)
        a = good_add(); a["item"]["links"] = [["ع", "javascript:x", "en"]]; self.rejects(a)

    def test_host_spoof(self):
        a = good_add(); a["item"]["tga"] = "listed"; a["source_url"] = "https://evil.com/?x=tga.gov.sa"; self.rejects(a)
        a["source_url"] = "https://nottga.gov.sa.evil.com/"; self.rejects(a)

    def test_noop_update_dropped(self):
        same = next(c for c in DATA["competitors"] if c["id"] == "zard")["threat"]
        clean, _ = U.validate_patch({"summary": "s", "ops": [{"op": "update", "collection": "competitors", "id": "zard", "fields": {"threat": same}, "reason": "r", "source_url": SRC}]}, DATA)
        self.assertEqual(clean, [])

    def test_run_patch_writes_snapshot(self):
        tmp = Path(tempfile.mkdtemp())
        (tmp / "site" / "history").mkdir(parents=True)
        shutil.copy(U.DATA, tmp / "site" / "data.json")
        U.ROOT, U.DATA, U.HIST, U.SUMMARY = tmp, tmp / "site" / "data.json", tmp / "site" / "history", tmp / "last.md"
        before = U.DATA.read_text(encoding="utf-8")
        U.run_patch({"summary": "اختبار", "ops": [good_add()]}, by="patch", stamp="T1")
        self.assertEqual((tmp / "site" / "history" / "T1.json").read_text(encoding="utf-8"), before)   # النسخة القديمة كاملة
        after = json.loads(U.DATA.read_text(encoding="utf-8"))
        self.assertEqual(after["meta"]["version"], 2)
        self.assertEqual(after["changelog"][-1]["snapshot"], "history/T1.json")
        self.assertEqual(len(after["changelog"]), len(DATA["changelog"]) + 1)

if __name__ == "__main__":
    unittest.main()
