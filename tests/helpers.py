"""Shared helpers for the tests. Standard library only."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(ROOT, "plugins", "dev-workflow")
TEMPLATE = os.path.join(PLUGIN, "skills", "new-project", "template")
GUARDRAILS = os.path.join(TEMPLATE, ".githooks", "guardrails.py")
HOOKS = os.path.join(PLUGIN, "hooks")

# Arabic-script and Devanagari sample text, built from code points so this file stays ASCII.
ARABIC = "".join(chr(c) for c in (0x0633, 0x0644, 0x0627, 0x0645))
DEVANAGARI = "".join(chr(c) for c in (0x0928, 0x092E, 0x0938, 0x094D, 0x0924, 0x0947))


class TempDirTest(unittest.TestCase):
    """Gives each test its own folder, removed afterwards."""

    def setUp(self):
        self.dir = os.path.realpath(tempfile.mkdtemp(prefix="dev-workflow-test-"))
        self.addCleanup(shutil.rmtree, self.dir, True)

    def run_cmd(self, args, stdin="", env=None, cwd=None):
        full_env = {"PATH": os.environ.get("PATH", ""), "HOME": self.dir}
        full_env.update(env or {})
        return subprocess.run(
            args, input=stdin, capture_output=True, text=True, env=full_env, cwd=cwd or self.dir
        )

    @staticmethod
    def tool_call(tool, path, **fields):
        return json.dumps({"tool_name": tool, "tool_input": {"file_path": path, **fields}})
