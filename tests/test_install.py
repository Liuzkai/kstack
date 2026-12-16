"""Offline tests. No test should contact a live marketplace or a real user profile."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import install


class InstallerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.bundle = Path(cls.tmp.name) / "k-mode"
        install.build(cls.bundle)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="kstack user ")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        home = patch.object(Path, "home", return_value=self.home)
        env = patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": "", "PI_CODING_AGENT_DIR": ""})
        home.start()
        env.start()
        self.addCleanup(home.stop)
        self.addCleanup(env.stop)

    def run_portable(self, target, action="install", dry=False):
        return install.portable(target, action, dry, self.bundle)

    def test_targets(self):
        for host, folder in {
            "claude": ".claude", "antigravity": ".gemini/config", "pi": ".pi/agent",
            "codebuddy": ".codebuddy", "workbuddy": ".workbuddy",
        }.items():
            with self.subTest(host=host):
                dest = self.home / folder / "skills/k-mode"
                self.run_portable(host, dry=True)
                self.assertFalse(dest.parent.exists())
                self.run_portable(host)
                self.assertEqual(list(dest.parent.rglob("SKILL.md")), [dest / "SKILL.md"])
                core = dest / "references/kstack"
                self.assertTrue((core / "skills/architect/GUIDE.md").is_file())
                self.assertTrue((core / "skills/k-mode/playbooks/feature.md").is_file())
                self.assertTrue((core / "agents/k-agent.md").is_file())
                self.assertFalse((core / "skills/statechart/scripts/test").exists())
                self.assertIn("up to date", self.run_portable(host))
                self.run_portable(host, "uninstall", dry=True)
                self.assertTrue(dest.is_dir())
                self.run_portable(host, "uninstall")
                self.assertFalse(dest.exists())
                self.assertIn("skipped", self.run_portable(host, "update"))

    def test_foreign_and_edited_directories(self):
        dest = install.destination("pi")
        dest.mkdir(parents=True)
        with self.assertRaises(ValueError):
            self.run_portable("pi")
        dest.rmdir()
        self.run_portable("pi")
        note = dest / "mine.txt"
        note.write_text("keep")
        for action in ("install", "update", "uninstall"):
            with self.assertRaises(ValueError):
                self.run_portable("pi", action)
            self.assertEqual(note.read_text(), "keep")

    def test_update_and_rollback(self):
        self.run_portable("claude")
        dest = install.destination("claude")
        prior = dest / "old-file"
        prior.write_text("old")
        receipt = dest / install.RECEIPT
        receipt.write_text(json.dumps({"owner": install.REPO, "sha256": install.digest(dest)}))
        rename = Path.rename

        def fail_publish(path, to):
            if path.name == "next":
                raise OSError("simulated failure")
            return rename(path, to)

        with patch.object(Path, "rename", fail_publish), self.assertRaises(OSError):
            self.run_portable("claude", "update")
        self.assertEqual(prior.read_text(), "old")
        self.run_portable("claude", "update")
        self.assertFalse(prior.exists())
        self.assertEqual(install.inspect_bundle(dest), install.inspect_bundle(self.bundle))

    @patch("install.shutil.which", return_value="codex")
    @patch("install.subprocess.run")
    @patch("install.subprocess.check_output")
    def test_codex(self, query, run, which):
        query.return_value = '{"marketplaces":[]}'
        install.codex("install", True)
        run.assert_not_called()
        install.codex("install", False)
        self.assertEqual([c.args[0] for c in run.call_args_list], [
            ["codex", "plugin", "marketplace", "add", "Liuzkai/kstack", "--ref", "main"],
            ["codex", "plugin", "add", "kstack@kind-local"],
        ])
        run.reset_mock()
        market = {"name": "kind-local", "marketplaceSource": {"source": "https://github.com/Liuzkai/kstack.git"}}
        plugin = {"pluginId": "kstack@kind-local", "enabled": True}
        def installed():
            return [json.dumps({"marketplaces": [market]}), json.dumps({"installed": [plugin]})]
        query.side_effect = installed()
        install.codex("install", False)
        run.assert_not_called()
        query.side_effect = installed()
        install.codex("update", False)
        self.assertEqual(run.call_args_list[0].args[0][-2:], ["upgrade", "kind-local"])
        query.side_effect = installed()
        install.codex("uninstall", False)
        run.assert_called_with(["codex", "plugin", "remove", "kstack@kind-local"], check=True)
        run.reset_mock()
        market["marketplaceSource"]["source"] = "https://example.com/someone/else"
        query.side_effect = installed()
        with self.assertRaises(ValueError):
            install.codex("install", False)
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
