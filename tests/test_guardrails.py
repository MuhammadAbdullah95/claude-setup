"""Tests for the starter kit's .githooks/guardrails.py."""

import os
import shutil
import subprocess
import unittest

from helpers import ARABIC, DEVANAGARI, GUARDRAILS, TEMPLATE, TempDirTest


class ClaudeHookTest(TempDirTest):
    def hook(self, tool, path, **fields):
        return self.run_cmd(
            ["python3", GUARDRAILS, "claude-hook"],
            stdin=self.tool_call(tool, os.path.join(self.dir, path), **fields),
            env={"CLAUDE_PROJECT_DIR": self.dir},
        )

    def test_allows_english(self):
        self.assertEqual(self.hook("Write", "notes.md", content="hello").returncode, 0)

    def test_blocks_arabic_script(self):
        result = self.hook("Write", "notes.md", content=ARABIC)
        self.assertEqual(result.returncode, 2)
        self.assertIn("non-English script", result.stderr)

    def test_blocks_devanagari_in_an_edit(self):
        self.assertEqual(self.hook("Edit", "a.ts", new_string=DEVANAGARI).returncode, 2)

    def test_blocks_non_english_file_name(self):
        self.assertEqual(self.hook("Write", ARABIC + ".md", content="hello").returncode, 2)

    def test_allows_translations_in_locales(self):
        self.assertEqual(self.hook("Write", "locales/ur.json", content=ARABIC).returncode, 0)

    def test_still_blocks_code_inside_an_i18n_folder(self):
        self.assertEqual(self.hook("Write", "i18n/strings.ts", content=ARABIC).returncode, 2)

    def test_ignores_files_outside_the_project(self):
        result = self.run_cmd(
            ["python3", GUARDRAILS, "claude-hook"],
            stdin=self.tool_call("Write", "/elsewhere/notes.md", content=ARABIC),
            env={"CLAUDE_PROJECT_DIR": self.dir},
        )
        self.assertEqual(result.returncode, 0)

    def test_never_breaks_on_bad_input(self):
        result = self.run_cmd(["python3", GUARDRAILS, "claude-hook"], stdin="not json")
        self.assertEqual(result.returncode, 0)


class GitHooksTest(TempDirTest):
    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.dir, "repo")
        shutil.copytree(TEMPLATE, self.repo)
        for args in (
            ["git", "init", "-q", "-b", "main"],
            ["git", "config", "user.name", "Test"],
            ["git", "config", "user.email", "test@example.com"],
            ["git", "config", "core.hooksPath", ".githooks"],
        ):
            subprocess.run(args, cwd=self.repo, check=True)

    def commit(self, message):
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True)
        return self.run_cmd(["git", "commit", "-q", "-m", message], cwd=self.repo)

    def test_accepts_a_conventional_subject(self):
        self.assertEqual(self.commit("chore(repo): Start the project").returncode, 0)

    def test_rejects_a_free_form_subject(self):
        result = self.commit("first commit")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("<type>(<module>)", result.stderr)

    def test_rejects_a_subject_over_100_characters(self):
        self.assertNotEqual(self.commit("chore(repo): " + "x" * 100).returncode, 0)

    def test_rejects_a_non_english_message(self):
        self.assertNotEqual(self.commit("chore(repo): " + ARABIC).returncode, 0)

    def test_rejects_a_secret_file(self):
        self.commit("chore(repo): Start the project")
        with open(os.path.join(self.repo, ".env.production"), "w") as handle:
            handle.write("TOKEN=placeholder\n")
        subprocess.run(["git", "add", "-f", ".env.production"], cwd=self.repo, check=True)
        result = self.run_cmd(["git", "commit", "-q", "-m", "chore(repo): Add settings"], cwd=self.repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("secret", result.stderr)
        self.assertNotIn("must be in English", result.stderr)

    def test_rejects_common_key_and_credential_files(self):
        self.commit("chore(repo): Start the project")
        for name in ("deploy/id_ed25519", "android/release.keystore", "gcp/service-account-prod.json"):
            with self.subTest(name=name):
                path = os.path.join(self.repo, name)
                os.makedirs(os.path.dirname(path) or self.repo, exist_ok=True)
                with open(path, "w") as handle:
                    handle.write("placeholder\n")
                subprocess.run(["git", "add", "-f", name], cwd=self.repo, check=True)
                result = self.run_cmd(["git", "commit", "-q", "-m", "chore(repo): Add a file"], cwd=self.repo)
                self.assertNotEqual(result.returncode, 0)
                subprocess.run(["git", "reset", "-q", name], cwd=self.repo, check=True)

    def test_rejects_an_npmrc_with_a_token(self):
        self.commit("chore(repo): Start the project")
        with open(os.path.join(self.repo, ".npmrc"), "w") as handle:
            handle.write("//registry.npmjs.org/:_authToken=placeholder\n")
        result = self.commit("chore(repo): Add registry settings")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("credential", result.stderr)

    def test_allows_an_npmrc_without_a_token(self):
        self.commit("chore(repo): Start the project")
        with open(os.path.join(self.repo, ".npmrc"), "w") as handle:
            handle.write("auto-install-peers=true\n")
        self.assertEqual(self.commit("chore(repo): Add pnpm settings").returncode, 0)

    def test_allows_a_public_key(self):
        self.commit("chore(repo): Start the project")
        with open(os.path.join(self.repo, "id_ed25519.pub"), "w") as handle:
            handle.write("ssh-ed25519 placeholder\n")
        self.assertEqual(self.commit("chore(repo): Add the deploy public key").returncode, 0)

    def test_allows_the_env_example(self):
        self.commit("chore(repo): Start the project")
        with open(os.path.join(self.repo, ".env.example"), "a") as handle:
            handle.write("TOKEN=change-me\n")
        self.assertEqual(self.commit("chore(repo): List the token setting").returncode, 0)


if __name__ == "__main__":
    unittest.main()
