"""Tests for the plugin hooks: the trusted-project gate, formatting and the type check."""

import json
import os
import stat
import unittest

from helpers import HOOKS, TempDirTest

FORMAT = os.path.join(HOOKS, "format-edited-file.sh")
TYPES = os.path.join(HOOKS, "check-types-on-stop.sh")
TRUST = os.path.join(HOOKS, "trusted-project.sh")
UGLY = "const   a = {b:1}\n"


class HookTest(TempDirTest):
    def setUp(self):
        super().setUp()
        self.project = os.path.join(self.dir, "project")
        os.makedirs(self.project)
        # A stand-in formatter: it proves the hook ran it, without needing Node.js.
        bin_dir = os.path.join(self.project, "node_modules", ".bin")
        os.makedirs(bin_dir)
        fake = os.path.join(bin_dir, "prettier")
        with open(fake, "w") as handle:
            handle.write(
                '#!/bin/sh\nprintf "%s\\n" "$@" > "$(dirname "$0")/args.txt"\n'
                'for last; do :; done\nprintf "formatted\\n" > "$last"\n'
            )
        os.chmod(fake, os.stat(fake).st_mode | stat.S_IEXEC)
        self.file = os.path.join(self.project, "x.ts")
        with open(self.file, "w") as handle:
            handle.write(UGLY)

    def trust(self, *paths):
        folder = os.path.join(self.dir, ".claude", "dev-workflow")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "trusted-projects"), "a") as handle:
            for path in paths:
                handle.write(path + "\n")

    def format(self, project=None):
        return self.run_cmd(
            ["sh", FORMAT],
            stdin=json.dumps({"tool_input": {"file_path": self.file}}),
            env={"CLAUDE_PROJECT_DIR": project or self.project},
        )

    def content(self):
        with open(self.file) as handle:
            return handle.read()

    def test_does_nothing_in_an_untrusted_project(self):
        self.assertEqual(self.format().returncode, 0)
        self.assertEqual(self.content(), UGLY)

    def test_formats_in_a_trusted_project(self):
        self.trust(self.project)
        self.assertEqual(self.format().returncode, 0)
        self.assertEqual(self.content(), "formatted\n")

    def test_a_trusted_parent_does_not_trust_children(self):
        self.trust(self.dir)
        self.format()
        self.assertEqual(self.content(), UGLY)

    def test_a_similar_path_is_not_trusted(self):
        self.trust(self.project + "-other")
        self.format()
        self.assertEqual(self.content(), UGLY)

    def test_a_line_break_in_the_folder_name_is_refused(self):
        evil = os.path.join(self.dir, "x\n" + self.project)
        os.makedirs(evil)
        self.trust(self.project)
        result = self.run_cmd(
            ["sh", "-c", '. "$1"; trusted_root && echo trusted || echo refused', "sh", TRUST],
            env={"CLAUDE_PROJECT_DIR": evil},
        )
        self.assertEqual(result.stdout.strip(), "refused")

    def test_never_formats_files_outside_the_project(self):
        self.trust(self.project)
        outside = os.path.join(self.dir, "outside.ts")
        with open(outside, "w") as handle:
            handle.write(UGLY)
        self.run_cmd(
            ["sh", FORMAT],
            stdin=json.dumps({"tool_input": {"file_path": outside}}),
            env={"CLAUDE_PROJECT_DIR": self.project},
        )
        with open(outside) as handle:
            self.assertEqual(handle.read(), UGLY)

    def prettier_args(self):
        with open(os.path.join(self.project, "node_modules", ".bin", "args.txt")) as handle:
            return handle.read().splitlines()

    def test_without_a_root_config_prettier_loads_no_config_at_all(self):
        self.trust(self.project)
        nested = os.path.join(self.project, "vendor", "lib")
        os.makedirs(nested)
        with open(os.path.join(nested, "prettier.config.js"), "w") as handle:
            handle.write("throw new Error('must never load')\n")
        self.format()
        args = self.prettier_args()
        self.assertIn("--no-config", args)
        self.assertNotIn("--config", args)

    def test_a_root_config_is_passed_explicitly(self):
        self.trust(self.project)
        config = os.path.join(self.project, ".prettierrc.cjs")
        with open(config, "w") as handle:
            handle.write("module.exports = {}\n")
        self.format()
        args = self.prettier_args()
        self.assertEqual(args[args.index("--config") + 1], os.path.realpath(config))
        self.assertNotIn("--no-config", args)

    def test_type_check_does_nothing_without_package_json(self):
        self.trust(self.project)
        result = self.run_cmd(["sh", TYPES], stdin="{}", env={"CLAUDE_PROJECT_DIR": self.project})
        self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
