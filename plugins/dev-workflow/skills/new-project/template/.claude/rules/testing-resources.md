# Testing and machine resources

The machine often runs several projects and agents at once. Keep it responsive. The how-to is in `docs/testing.md`.

This file has no `paths` on purpose: it applies to every session, not only when test files change.

- **Never run the full test suite locally.** Run only the tests related to the changed files. CI runs the full suite before merge.
- **One heavy job at a time across all your projects** (test runs, Docker builds, starting local stacks): start it with `scripts/heavy-run -- <command>`, which waits for any other heavy job and runs at low priority.
- **At most 4 test workers, 2 when the machine is busy:** `heavy-run` sets `TEST_WORKERS` for the command. Read it in the test runner's config, or use `sh -c '... "$TEST_WORKERS"'`, because your own shell would fill it in before `heavy-run` sets it.
- **One shared test database server, one database per worker.** Start it with `scripts/test-db start`. Never start a new database container per worker or per agent.
- **Long runs write to a log and get a stall check:** `scripts/heavy-run --log <file> --stall 600 -- ...`. Never pipe a long run only to `tail`.
- **No live `.env` during tests.** Move it aside first; tests must not load real settings.
- **Clean up after yourself:** stop local servers and stacks right after a live check, run `scripts/heavy-run -- scripts/test-db clean <project>` after a killed run, never `test-db stop --force` while another run may be using the server, and remove only this project's leftover containers, never another project's.
- **Push only after the related tests pass locally.** CI is the final gate, not a debugging tool.
- **Parallel agents:** before running tasks side by side, list the shared files each will touch (registries, route or module lists, shared API clients). Run tasks that touch the same files one after the other. Do not stack pull requests on unmerged ones; merge each as soon as it is green.
