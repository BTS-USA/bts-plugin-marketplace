"""Exercise the downloadable installer against the real marketplace and isolated projects."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "plugins/bts-design/skills"
sys.path.insert(0, str(ROOT / "tools"))
import install_bts_design as installer  # noqa: E402
import vendor_skill  # noqa: E402


class PortableSkills(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name) / "test sim"
        self.project.mkdir()
        self.target = self.project / ".agents/skills"

    def run_install(self, *skills, agent="codex", source=ROOT):
        with redirect_stdout(io.StringIO()) as output:
            installer.install(source, self.project, agent, skills)
        return output.getvalue()

    def test_all_project_targets_keep_the_same_names_and_assets(self):
        expected = {}
        for folder in SKILLS.iterdir():
            name, _ = installer.portable_skill((folder / "SKILL.md").read_text(encoding="utf-8"))
            expected[name] = folder
        self.assertEqual(len(expected), 15)
        self.assertEqual(expected["design-taste-frontend"].name, "taste-skill")
        self.assertEqual(expected["image-to-code"].name, "image-to-code-skill")
        self.assertEqual(expected["redesign-existing-projects"].name, "redesign-skill")
        for agent, dirname in (("codex", ".agents"), ("claude", ".claude"), ("cursor", ".cursor")):
            with self.subTest(agent=agent):
                self.assertEqual(self.run_install(agent=agent).count("Installed  "), len(expected))
                target = self.project / dirname / "skills"
                self.assertEqual(set(expected), {p.name for p in target.iterdir()})
                for name, folder in expected.items():
                    dest = target / name
                    text = (dest / "SKILL.md").read_text(encoding="utf-8")
                    header = text.split("\n---\n", 1)[0].splitlines()
                    self.assertEqual(len(header), 3)
                    self.assertEqual(header[:2], ["---", "name: " + name])
                    self.assertTrue(json.loads(header[2].removeprefix("description: ")))
                    self.assertNotRegex(text, r"(?i)\bcodex\b|claude|open design|^hooks:")
                    self.assertEqual((folder / "LICENSE").read_bytes(), (dest / "LICENSE").read_bytes())
                    for part in folder.iterdir():
                        if part.name != "SKILL.md":
                            self.assertTrue(installer.identical(part, dest / part.name), part)
        taste = (self.target / "design-taste-frontend/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("manual gate", taste)
        self.assertIn("node <skill>/scripts/gate.mjs", taste)
        self.assertIn("image generation", (self.target / "image-to-code/SKILL.md").read_text(encoding="utf-8"))

    def test_brag_installs_as_one_skill_with_its_rendering_resources(self):
        folder = SKILLS / "brag"
        native = (folder / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("/bts-design:brag", native)
        self.assertIn("Installed  brag", self.run_install("brag"))
        self.assertEqual(list(self.target.iterdir()), [self.target / "brag"])
        brag = self.target / "brag"
        text = (brag / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("/bts-design:", text)
        self.assertIn("name: brag\n", text)
        self.assertIn("--full", text)
        self.assertIn("Hyperframes", text)
        self.assertIn("assets/music/README.md", text)
        for part in ("slim.md", "references/step-3-compose.md", "assets/music/README.md",
                     "scripts/analyze_music_cues.py", "assets/sfx/sfx-analysis.json"):
            self.assertTrue((brag / part).is_file(), part)
        self.assertTrue(any((brag / "assets/music").glob("*.mp3")))
        self.assertTrue(any((brag / "assets/sfx").rglob("*.ogg")))

    def test_onetake_uses_a_separate_installation_and_requires_opt_in_for_public_files(self):
        self.run_install("onetake")
        bridge = self.target / "onetake"
        self.assertFalse((bridge / "lib/motion.js").exists())
        self.assertFalse((bridge / "scripts/render.py").exists())

        def run(home, *args):
            return subprocess.run(
                [sys.executable, "-I", "-S", str(bridge / "scripts/resolve_onetake.py"), *args],
                env={**os.environ, "ONETAKE_HOME": str(home)}, cwd=self.project, text=True, capture_output=True,
            )

        self.assertNotEqual(run("").returncode, 0)
        self.assertNotEqual(run(bridge).returncode, 0)
        external = self.project.parent / "OneTake test installation"
        for name in ("SKILL.md", "lib/motion.js", "scripts/render.py", "scripts/verify_promo.py"):
            file = external / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("Test fixture only", encoding="utf-8")
        (external / "SKILL.md").write_text(
            "---\nname: onetake\n---\nThe free edition uses PolyForm Noncommercial.", encoding="utf-8",
        )
        self.assertEqual(run(external).stdout.strip(), str((external / "SKILL.md").resolve()))
        (external / "LICENSE").write_text("PolyForm Noncommercial License 1.0.0", encoding="utf-8")
        blocked = run(external)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("noncommercial", blocked.stderr)
        allowed = run("", "--noncommercial", "--home", str(external))
        self.assertEqual(allowed.returncode, 0, allowed.stderr)
        self.assertEqual(allowed.stdout.strip(), str((external / "SKILL.md").resolve()))

    def test_plugin_retains_hooks_manual_flags_and_skill_metadata(self):
        for folder in SKILLS.iterdir():
            native = (folder / "SKILL.md").read_text(encoding="utf-8")
            self.assertEqual(installer.portable_skill(native, native=True)[1], native, folder)
            self.assertNotRegex(native, r"(?i)\bcodex\b|open design")
            if folder.name == "taste-skill":
                self.assertIn("hooks:\n  Stop:", native)
                self.assertIn("--hook claude", native)
                self.assertIn("manual gate", native)
            if folder.name == "review-animations":
                self.assertIn("disable-model-invocation: true", native)
            if folder.name == "image-to-code-skill":
                self.assertIn("upstream:", native)
                self.assertIn("image generation", native)

    def test_refresh_and_standalone_install_agree_on_older_sources(self):
        legacy = ("---\nname: image-to-code\ndescription: |\n  Image workflow for Codex.\n"
                  "triggers:\n  - image to code\nod:\n  upstream: example\n---\n"
                  "## IMAGE-FIRST CODEX WEBSITE WORKFLOW\nInside Codex, prefer separate images.\n")
        file = self.project / "SKILL.md"
        file.write_text(legacy, encoding="utf-8")
        vendor_skill.adapt_design_skill(self.project)
        refreshed = file.read_text(encoding="utf-8")
        self.assertIn("upstream: example", refreshed)
        self.assertIn("Prefer separate images.", refreshed)
        self.assertNotIn("Codex", refreshed)
        self.assertEqual(installer.portable_skill(legacy), installer.portable_skill(refreshed))
        vendor_skill.adapt_design_skill(self.project)
        self.assertEqual(file.read_text(encoding="utf-8"), refreshed)

    def test_downloaded_installer_needs_only_a_checkout_and_python(self):
        path = self.project / "install_bts_design.py"
        shutil.copyfile(ROOT / "tools" / path.name, path)
        result = subprocess.run([sys.executable, "-I", "-S", str(path), "--source", str(ROOT),
                                 "--agent", "codex", "redesign-existing-projects", "review-animations"],
                                cwd=self.project, check=True, text=True, capture_output=True)
        self.assertIn("Skills directory: .agents/skills", result.stdout)
        self.assertEqual(len(list(self.target.iterdir())), 2)
        self.assertTrue((self.target / "review-animations/STANDARDS.md").is_file())
        self.assertIn("Unchanged", self.run_install("review-animations"))

    def test_preflight_leaves_local_edits_and_unrelated_files_alone(self):
        self.run_install("review-animations")
        edited = self.target / "review-animations/STANDARDS.md"
        edited.write_text("local edits", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "differ"):
            self.run_install("emil-design-eng", "review-animations")
        self.assertFalse((self.target / "emil-design-eng").exists())
        self.assertEqual(edited.read_text(encoding="utf-8"), "local edits")
        self.assertEqual(list(self.project.iterdir()), [self.target.parent])

    def test_names_are_validated_before_writing(self):
        with self.assertRaisesRegex(ValueError, "Unknown skill"):
            self.run_install("ui-animation", "../elsewhere")
        self.assertFalse(self.target.exists())
        for name in ("../../other", "x/y", "LPT", "con", "has spaces", "x--y"):
            with self.assertRaises(ValueError):
                installer.portable_skill(f"---\nname: {name}\ndescription: unsafe\n---\n# Test")

    def test_links_cannot_escape_source_or_project(self):
        outside = self.project.parent / "outside"
        outside.mkdir()
        try:
            self.target.parent.symlink_to(outside, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"Symlinks unavailable: {exc}")
        with self.assertRaisesRegex(ValueError, "link"):
            self.run_install("review-animations")
        self.assertEqual(list(outside.iterdir()), [])
        source = self.project.parent / "source"
        folder = source / "plugins/bts-design/skills/review-animations"
        shutil.copytree(SKILLS / folder.name, folder)
        (folder / "leak").symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "link"):
            self.run_install("review-animations", source=source, agent="cursor")
        self.assertFalse((self.project / ".cursor").exists())


if __name__ == "__main__":
    unittest.main()
