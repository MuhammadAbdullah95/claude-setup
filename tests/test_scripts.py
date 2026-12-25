"""Tests for the starter kit's heavy-run and test-db scripts."""

import fcntl
import os
import signal
import subprocess
import sys
import time

from helpers import TEMPLATE, TempDirTest

HEAVY_RUN = os.path.join(TEMPLATE, "scripts", "heavy-run")
TEST_DB = os.path.join(TEMPLATE, "scripts", "test-db")


class HeavyRunTest(TempDirTest):
    def setUp(self):
        super().setUp()
        self.lock = os.path.join(self.dir, "locks", "heavy.lock")

    def heavy(self, *args):
        return self.run_cmd([sys.executable, HEAVY_RUN, *args], env={"HEAVY_RUN_LOCK": self.lock})

    def test_runs_the_command_and_returns_its_exit_code(self):
        result = self.heavy("--", "sh", "-c", "echo hello; exit 3")
        self.assertEqual(result.returncode, 3)
        self.assertIn("hello", result.stdout)

    def test_gives_the_command_a_worker_count_of_2_or_4(self):
        result = self.heavy("--", "sh", "-c", 'echo "workers=$TEST_WORKERS"')
        self.assertEqual(result.returncode, 0)
        self.assertRegex(result.stdout, r"workers=(2|4)\b")

    def test_runs_the_command_at_low_priority(self):
        result = self.heavy("--", sys.executable, "-c", "import os; print(os.nice(0))")
        self.assertEqual(result.returncode, 0)
        self.assertGreaterEqual(int(result.stdout.strip()), 10)

    def test_waits_while_another_heavy_job_holds_the_lock(self):
        os.makedirs(os.path.dirname(self.lock))
        with open(self.lock, "a+") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            held.write("pid 1 in /elsewhere\n")
            held.flush()
            start = time.monotonic()
            result = self.heavy("--wait", "1", "--", "echo", "should not run")
        self.assertEqual(result.returncode, 75)
        self.assertIn("waiting for pid 1 in /elsewhere", result.stderr)
        self.assertNotIn("should not run", result.stdout)
        self.assertGreaterEqual(time.monotonic() - start, 1)

    def test_takes_the_lock_once_it_is_free_and_releases_it(self):
        self.assertEqual(self.heavy("--", "true").returncode, 0)
        with open(self.lock, "a+") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)  # raises if still held
            handle.seek(0)
            self.assertEqual(handle.read(), "")

    def test_writes_the_output_to_a_log_file(self):
        log = os.path.join(self.dir, "run.log")
        result = self.heavy("--log", log, "--", "sh", "-c", "echo one; echo two >&2")
        self.assertEqual(result.returncode, 0)
        with open(log, encoding="utf-8") as handle:
            self.assertEqual(handle.read().split(), ["one", "two"])

    def test_warns_when_the_command_goes_quiet(self):
        result = self.heavy("--stall", "1", "--", "sh", "-c", "sleep 2.5; echo done")
        self.assertEqual(result.returncode, 0)
        self.assertIn("no output for", result.stderr)
        self.assertIn("done", result.stdout)

    def test_no_warning_when_the_command_keeps_printing(self):
        result = self.heavy("--stall", "2", "--", "sh", "-c", "for i in 1 2 3; do echo $i; sleep 0.5; done")
        self.assertEqual(result.returncode, 0)
        self.assertNotIn("no output for", result.stderr)

    def test_refuses_a_log_file_that_is_a_symlink(self):
        target = os.path.join(self.dir, "victim.txt")
        open(target, "w").close()
        link = os.path.join(self.dir, "run.log")
        os.symlink(target, link)
        result = self.heavy("--log", link, "--", "echo", "secret output")
        self.assertEqual(result.returncode, 77)
        self.assertNotIn("secret output", result.stdout)
        with open(target, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "")

    def test_refuses_a_log_file_that_is_a_hard_link(self):
        target = os.path.join(self.dir, "victim.txt")
        with open(target, "w", encoding="utf-8") as handle:
            handle.write("keep me")
        link = os.path.join(self.dir, "run.log")
        os.link(target, link)
        result = self.heavy("--log", link, "--", "echo", "secret output")
        self.assertEqual(result.returncode, 77)
        with open(target, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "keep me")

    def test_refuses_a_lock_file_that_is_a_symlink(self):
        target = os.path.join(self.dir, "victim.txt")
        with open(target, "w", encoding="utf-8") as handle:
            handle.write("keep me")
        os.makedirs(os.path.dirname(self.lock))
        os.symlink(target, self.lock)
        result = self.heavy("--", "echo", "hi")
        self.assertEqual(result.returncode, 77)
        with open(target, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "keep me")

    def test_shows_only_printable_text_from_the_lock_file(self):
        os.makedirs(os.path.dirname(self.lock))
        with open(self.lock, "a+") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            held.write("pid 1 \x1b[31mred\n")
            held.flush()
            result = self.heavy("--wait", "1", "--", "true")
        self.assertNotIn("\x1b", result.stderr)
        self.assertIn("pid 1 ?[31mred", result.stderr)

    def test_reports_a_killed_command_like_a_shell_does(self):
        result = self.heavy("--", "sh", "-c", "kill -9 $$")
        self.assertEqual(result.returncode, 137)

    def test_worker_count_can_be_overridden(self):
        result = self.heavy("--", "sh", "-c", 'echo "workers=$TEST_WORKERS"')
        self.assertRegex(result.stdout, r"workers=(2|4)")
        result = self.run_cmd(
            [sys.executable, HEAVY_RUN, "--", "sh", "-c", 'echo "workers=$TEST_WORKERS"'],
            env={"HEAVY_RUN_LOCK": self.lock, "HEAVY_RUN_WORKERS": "1"},
        )
        self.assertIn("workers=1", result.stdout)

    def test_a_nested_call_runs_without_waiting_for_itself(self):
        inner = f"{sys.executable} {HEAVY_RUN} --wait 1 -- echo inner-ran"
        result = self.heavy("--", "sh", "-c", inner)
        self.assertEqual(result.returncode, 0)
        self.assertIn("inner-ran", result.stdout)

    def test_the_lock_stays_taken_while_the_command_outlives_a_killed_heavy_run(self):
        env = {"PATH": os.environ.get("PATH", ""), "HOME": self.dir, "HEAVY_RUN_LOCK": self.lock}
        outer = subprocess.Popen(
            [sys.executable, HEAVY_RUN, "--", "sh", "-c", "echo started; sleep 3"],
            env=env, stdout=subprocess.PIPE, text=True,
        )
        self.assertEqual(outer.stdout.readline().strip(), "started")
        outer.send_signal(signal.SIGKILL)
        outer.wait()
        result = self.heavy("--wait", "1", "--", "true")
        self.assertEqual(result.returncode, 75)
        time.sleep(3)
        self.assertEqual(self.heavy("--wait", "2", "--", "true").returncode, 0)

    def test_refuses_a_call_without_a_command(self):
        self.assertEqual(self.heavy("echo", "hi").returncode, 64)
        self.assertEqual(self.heavy("--").returncode, 64)

    def test_reports_a_missing_command(self):
        result = self.heavy("--", "no-such-command-xyz")
        self.assertEqual(result.returncode, 127)
        self.assertIn("command not found", result.stderr)


class TestDbTest(TempDirTest):
    def test_prints_usage_for_an_unknown_command(self):
        result = self.run_cmd(["sh", TEST_DB, "nonsense"])
        self.assertEqual(result.returncode, 64)
        self.assertIn("scripts/test-db start", result.stdout)

    def test_url_needs_the_password_file_from_start(self):
        result = self.run_cmd(["sh", TEST_DB, "url"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("scripts/test-db start", result.stderr)

    def test_url_uses_the_local_port_and_the_saved_password(self):
        cache = os.path.join(self.dir, ".cache", "dev-workflow")
        os.makedirs(cache)
        with open(os.path.join(cache, "test-db.password"), "w", encoding="utf-8") as handle:
            handle.write("Abc123")
        result = self.run_cmd(["sh", TEST_DB, "url"], env={"TEST_DB_PORT": "56000"})
        self.assertEqual(result.stdout.strip(), "postgres://postgres:Abc123@127.0.0.1:56000/postgres")

    def test_clean_needs_a_safe_project_name(self):
        for args in (["clean"], ["clean", "My App"], ["clean", "x'; DROP"], ["clean", "a*"], ["clean", "my_app"]):
            result = self.run_cmd(["sh", TEST_DB, *args])
            self.assertEqual(result.returncode, 1, args)
            self.assertIn("give the project name", result.stderr)

    def test_scripts_are_executable(self):
        for path in (HEAVY_RUN, TEST_DB):
            self.assertTrue(os.access(path, os.X_OK), path)
