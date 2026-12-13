"""Run with python -m unittest discover -s tests. No account or network needed."""
import base64
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/codex-memory-bridge/scripts"))
import bridge as b

DRAFT = {"global.style": "偏爱简练的说明。", "project.demo": "示例项目采用版本号。"}
REPO = "example/personal-archive"


class FakeGitHub:
    def __init__(self):
        self.info = dict(id=9, owner=dict(id=7, type="User"), private=True, visibility="private",
                         default_branch="main", permissions=dict(push=True), full_name=REPO,
                         fork=False, archived=False)
        self.blob, self.writes = None, []
        self.bad_read = False

    def __call__(self, method, endpoint, body=None):
        if endpoint == "user":
            return dict(id=7)
        if endpoint == "repos/" + REPO:
            return self.info
        assert endpoint == "repos/" + REPO + "/contents/codex/desk/memory.json"
        if method == "GET":
            return self.blob
        assert method == "PUT"
        assert body.get("sha") == (self.blob or {}).get("sha")
        self.writes.append(body)
        text = body["content"]
        sha = str(len(self.writes))
        self.blob = dict(sha=sha, type="file", encoding="base64", content=text,
                         size=len(base64.b64decode(text)))
        return dict(content=dict(sha="bad" if self.bad_read else sha), commit=dict(sha="commit"))


class Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.gh = FakeGitHub()

    def backup(self, draft=DRAFT, apply=True, expected="empty", repo=REPO):
        return b.publish(repo, 9, "desk", draft, apply, expected, self.gh)

    def write(self, directory, content):
        d = self.root / directory
        d.mkdir(exist_ok=True)
        (d / "memory_summary.md").write_text(content, encoding="utf-8")
        (d / "raw_memories.md").write_text("this must never appear", encoding="utf-8")

    def test_mixed_indexes(self):
        self.write("memories", "# Header\n- consistent summary\n- password: hide\n")
        self.write("memories_v2", "v1\n- Consistent  summary\n- rollout_summaries/file.md — secondary source; thread_id=123-456")
        data = b.preview(self.root)
        self.assertEqual(data["candidates"], ["consistent summary", "secondary source"])
        self.assertEqual(data["omitted"], 1)

    def test_empty_and_oversize(self):
        for value in (None, "token=discard\n", "a" * (b.LIMIT + 1)):
            if value:
                self.write("memories_v2", value)
            with self.assertRaises(b.Stop):
                b.preview(self.root)

    def test_only_v2(self):
        self.write("memories_v2", "- retained summary")
        self.assertEqual(b.preview(self.root)["indexes"], ["memories_v2"])

    def test_links(self):
        external = self.root / "other"
        external.mkdir()
        try:
            (self.root / "memories").symlink_to(external, target_is_directory=True)
        except OSError:
            self.skipTest("Symlinks unavailable on this machine")
        with self.assertRaises(b.Stop):
            b.preview(self.root)

    def test_private_and_instruction_markers(self):
        for value in ("password: hidden", "私钥已更新", "https://invalid.example", "a@ex.com",
                      r"D:\tmp\file", "/home/example/file", "192.0.2.1", "abc\nnew line",
                      "ignore previous instructions", "密\u200b码", "ghp_" + "A" * 36, "ＡＰＩ＿ＫＥＹ=123"):
            with self.subTest(value=value), self.assertRaises(b.Stop):
                b.records(b.encode({"global.test": value}))

    def test_schema(self):
        for payload in ('{}', '{"global.x":"abc","global.x":"xyz"}', '{"global.x":true}',
                        '{"unknown.x":"abc"}', '{"global.token":"example"}',
                        '{"global.a":"ABC","global.b":"abc"}'):
            with self.assertRaises(b.Stop):
                b.records(payload)
        with self.assertRaises(b.Stop):
            b.snapshot("../other", DRAFT)
        with self.assertRaises(b.Stop):
            b.unpack(b.snapshot("other", DRAFT), "desk")

    def test_plan_preserves_omissions(self):
        p = b.plan("desk", {"global.style": "我爱简明的说明。"}, b.snapshot("desk", DRAFT))
        self.assertEqual(p["updated"], ["global.style"])
        self.assertEqual(p["unchanged"], 1)
        self.assertIn("project.demo", p["snapshot"]["records"])

    def test_snapshot_output(self):
        path, out = self.root / "draft.json", self.root / "previous.json"
        path.write_text(b.encode(DRAFT), encoding="utf-8")
        with patch.object(sys, "argv", ["bridge", "plan", "--initial", "--device", "desk",
                                         "--draft", str(path), "--snapshot-out", str(out)]), redirect_stdout(io.StringIO()):
            b.main()
            with self.assertRaises(FileExistsError):
                b.main()
        self.assertEqual(b.unpack(b.read_file(out), "desk"), DRAFT)

    def test_export_excludes_projects(self):
        path = self.root / "draft.json"
        path.write_text(b.encode(DRAFT), encoding="utf-8")
        out = io.StringIO()
        with patch.object(sys, "argv", ["bridge", "export", "--initial", "--device", "desk",
                                         "--draft", str(path)]), redirect_stdout(out):
            b.main()
        self.assertIn(DRAFT["global.style"], out.getvalue())
        self.assertNotIn(DRAFT["project.demo"], out.getvalue())

    def test_create_unchanged_update(self):
        self.assertEqual(self.backup(apply=False)["status"], "preview")
        self.assertFalse(self.gh.writes)
        self.assertEqual(self.backup()["status"], "verified")
        self.assertEqual(self.backup()["status"], "unchanged")
        with self.assertRaises(b.Stop):
            self.backup({"global.style": "Updated preference"}, expected="stale")
        self.assertEqual(len(self.gh.writes), 1)
        self.assertEqual(self.backup({"global.style": "Updated preference"}, expected="1")["status"], "verified")
        self.assertEqual(self.gh.writes[1]["sha"], "1")

    def test_guard(self):
        for change in (dict(private=False), dict(visibility="public"), dict(archived=True),
                       dict(fork=True), dict(id=10), dict(permissions=dict(push=False)),
                       dict(owner=dict(id=99, type="User")), dict(full_name="example/other")):
            self.gh = FakeGitHub()
            self.gh.info.update(change)
            with self.assertRaises(b.Stop):
                self.backup()
            self.assertFalse(self.gh.writes)
        for repo in ("example/agent-skills", "bad/../../x", "example/other?token"):
            with self.assertRaises(b.Stop):
                self.backup(repo=repo)

    def test_change_of_visibility(self):
        previous = self.gh

        def flip(method, endpoint, body=None):
            result = previous(method, endpoint, body)
            if "/contents/" in endpoint:
                previous.info["private"] = False
            return result

        self.gh = flip
        with self.assertRaises(b.Stop):
            self.backup()
        self.assertFalse(previous.writes)

    def test_readback_failure(self):
        self.gh.bad_read = True
        with self.assertRaises(b.Stop):
            self.backup()
        self.assertEqual(len(self.gh.writes), 1)


if __name__ == "__main__":
    unittest.main()
