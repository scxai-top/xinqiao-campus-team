import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from xinqiao import store


class CampusWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.before = os.environ.get("DEEPTUTOR_HOME")
        os.environ["DEEPTUTOR_HOME"] = self.tmp.name
        self.brief = {k: "示例：" + label for k, label in store.FIELDS.items()}
        self.p = store.create(self.brief)

    def tearDown(self):
        if self.before is None:
            os.environ.pop("DEEPTUTOR_HOME", None)
        else:
            os.environ["DEEPTUTOR_HOME"] = self.before
        self.tmp.cleanup()

    def test_report_requires_student_confirmation(self):
        with self.assertRaisesRegex(ValueError, "尚未由学生确认"):
            store.export_report(self.p["id"])

    def test_incomplete_requirements_cannot_be_confirmed(self):
        p = store.update(self.p["id"], {"audience": ""})
        with self.assertRaisesRegex(ValueError, "为谁解决问题"):
            store.confirm(p["id"], p["revision"])

    def test_changed_and_stale_requirements_invalidate_confirmation(self):
        store.confirm(self.p["id"], 1)
        self.assertTrue(store.is_confirmed(store.load(self.p["id"])))
        p = store.update(self.p["id"], {"problem": "新的问题"}, 1)
        self.assertFalse(store.is_confirmed(p))
        with self.assertRaisesRegex(ValueError, "已变化"):
            store.confirm(p["id"], 1)
        with self.assertRaisesRegex(ValueError, "另一处更新"):
            store.update(p["id"], {"title": "覆盖"}, 1)

    def test_file_copy_dedup_and_compact_context(self):
        data = ("实际导入的材料\n" * 1000).encode()
        f = store.import_file(self.p["id"], "../../来源.md", data, "参考资料")
        self.assertEqual(f["filename"], "来源.md")
        self.assertTrue((store.project_dir(self.p["id"]) / "files" / (f["id"] + ".md")).exists())
        with self.assertRaisesRegex(ValueError, "已导入"):
            store.import_file(self.p["id"], "重复.md", data)
        summary = store.summary(store.load(self.p["id"]))
        self.assertLessEqual(len(summary["files"][0]["text"]), 3000)
        self.assertTrue(summary["files"][0]["text_truncated"])

    def test_source_is_not_claimed_verified(self):
        source = store.add_source(self.p["id"], "原始通知", "https://example.edu/notice", "待核验截止时间")
        self.assertEqual(source["status"], "待学生核验")
        with self.assertRaises(ValueError):
            store.add_source(self.p["id"], "非法链接", "javascript:alert(1)", "说明")

    def test_report_archive_contains_editable_docx_provenance_and_files(self):
        store.import_file(self.p["id"], "场景.md", "这是实际导入的示例材料".encode())
        store.confirm(self.p["id"], 1)
        report = store.export_report(self.p["id"])
        with ZipFile(store.project_dir(self.p["id"]) / "reports" / (report["id"] + ".zip")) as z:
            self.assertIn("02-思路报告.docx", z.namelist())
            self.assertIn("本地规则模板生成", z.read("01-思路报告.md").decode())
            from docx import Document
            doc = Document(io.BytesIO(z.read("02-思路报告.docx")))
            self.assertTrue(any("过程记录" in p.text for p in doc.paragraphs))
            self.assertEqual(json.loads(z.read("03-需求与过程记录.json"))["confirmed"]["by"], "student")
            self.assertFalse(any("../" in name for name in z.namelist()))

    def test_path_confinement(self):
        for pid in ("../", "/tmp", "0" * 17, "bad"):
            with self.assertRaises(ValueError):
                store.project_dir(pid)

    def test_model_report_rejects_unknown_citation(self):
        store.confirm(self.p["id"], 1)
        with self.assertRaisesRegex(ValueError, "未登记的来源"):
            store.export_report(self.p["id"], "文献证明了收益 [S999]", "模型草稿")


if __name__ == "__main__":
    unittest.main()
