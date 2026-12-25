# Testing on a shared machine

Several agents and projects often run on one laptop at once. If every test worker of every agent starts its own database container, the machine slows to a crawl, and killed runs leave containers behind. This guide keeps tests fast and the machine responsive. The rules are in `.claude/rules/testing-resources.md`.

## The setup in one picture

```
one PostgreSQL server (scripts/test-db: data in memory, fsync off, port on 127.0.0.1)
├── test_<project>_template   migrated once per test run
├── test_<project>_1          worker 1, copied from the template
├── test_<project>_2          worker 2
└── ...                       other projects use their own names on the same server
```

- **One server for all your projects.** `scripts/test-db start` creates the `dev-testdb` container the first time, with a random password saved in `~/.cache/dev-workflow/test-db.password`, and reuses it after that.
- **One template per project,** migrated at the start of each run. Copying a template (`CREATE DATABASE ... TEMPLATE ...`) takes about a second, much less than starting a container and running migrations again.
- **One database per worker,** dropped at the end of the run. `scripts/test-db clean <project>` removes the ones a killed run left behind, and only that project's.
- **One heavy run at a time:** start test runs through `scripts/heavy-run`. It waits for any other heavy command of yours, runs at low priority and sets `TEST_WORKERS` (4, or 2 when the machine is busy) for the command.
- **Pick a unique project name** of lowercase letters and digits only (`myapp` below is a placeholder). Two projects with the same name would drop each other's databases, and the no-underscore rule keeps `clean myapp` from matching `myapp2`'s or `myapp_v2`'s databases.

## Daily commands

```sh
scripts/test-db start                                   # once per day, or after a restart
export TEST_DB_URL="$(scripts/test-db url)"             # the recipes below read it
scripts/heavy-run -- pnpm vitest run src/orders         # the Vitest config reads TEST_WORKERS
scripts/heavy-run --log "${TMPDIR:-/tmp}/tests.log" --stall 600 -- sh -c 'pytest tests/orders -n "$TEST_WORKERS"'
scripts/heavy-run -- scripts/test-db clean myapp        # after a killed run
scripts/test-db stop                                    # end of day; refused while another run is connected
```

- Run only the tests related to your change. CI runs the full suite.
- `$TEST_WORKERS` exists only inside `heavy-run`. Read it in the test runner's config, or wrap the command in `sh -c '...'` as above, so your own shell does not fill it in too early.
- **Local stacks:** start them with `scripts/heavy-run -- docker compose up -d --wait`, so the lock covers the image builds and start-up, and stop the stack right after the check. Do not run a foreground `compose up` through `heavy-run`: it would hold the lock until you stop it.

## Wiring it into the test runner

Both recipes refuse a server that is not on this machine and a database name with unexpected characters, because they drop databases with `FORCE`. Replace `myapp` and `runMigrations` / `run_migrations` with your own. The migration runner must close its connections before the copies start: PostgreSQL cannot copy a template that someone is still connected to.

### Vitest (TypeScript)

`vitest.config.ts`: `test: { globalSetup: ['./test/global-setup.ts'], maxWorkers: Number(process.env.TEST_WORKERS ?? 4) }`

`test/global-setup.ts` runs once, before any worker starts:

```ts
import { Client } from 'pg';

if (!process.env.TEST_DB_URL) throw new Error('run: export TEST_DB_URL="$(scripts/test-db url)"');
const SERVER = new URL(process.env.TEST_DB_URL);
const PROJECT = 'myapp';
const WORKERS = Number(process.env.TEST_WORKERS ?? 4);
const TEMPLATE = `test_${PROJECT}_template`;
export const dbName = (id: number) => `test_${PROJECT}_${id}`;

if (!['127.0.0.1', 'localhost'].includes(SERVER.hostname)) throw new Error('TEST_DB_URL must point to this machine');
if (!/^[a-z0-9]+$/.test(PROJECT)) throw new Error('project name: lowercase letters and digits only');

export const urlFor = (db: string) => Object.assign(new URL(SERVER), { pathname: `/${db}` }).toString();

async function admin(sql: string) {
  const client = new Client({ connectionString: SERVER.toString() });
  await client.connect();
  try { await client.query(sql); } finally { await client.end(); }
}

export default async function setup() {
  await admin(`DROP DATABASE IF EXISTS ${TEMPLATE} WITH (FORCE)`);
  await admin(`CREATE DATABASE ${TEMPLATE}`);
  await runMigrations(urlFor(TEMPLATE)); // must close its pool when done
  for (let id = 1; id <= WORKERS; id++) {
    await admin(`DROP DATABASE IF EXISTS ${dbName(id)} WITH (FORCE)`);
    await admin(`CREATE DATABASE ${dbName(id)} TEMPLATE ${TEMPLATE}`);
  }
  return async () => {
    for (let id = 1; id <= WORKERS; id++) await admin(`DROP DATABASE IF EXISTS ${dbName(id)} WITH (FORCE)`);
  };
}
```

In test code, import `urlFor` and `dbName` from this file and connect to `urlFor(dbName(Number(process.env.VITEST_POOL_ID)))`. `VITEST_POOL_ID` runs from 1 to the worker count. Jest works the same way with `JEST_WORKER_ID`, except that the cleanup goes in a separate `globalTeardown` file, because Jest ignores a function returned from `globalSetup`.

### pytest (Python, with pytest-xdist)

`conftest.py`:

```python
import os
import re
from urllib.parse import urlsplit

import psycopg
import pytest
from psycopg import sql

SERVER = os.environ.get("TEST_DB_URL") or pytest.exit('run: export TEST_DB_URL="$(scripts/test-db url)"', returncode=2)
PROJECT = "myapp"
TEMPLATE = f"test_{PROJECT}_template"

if urlsplit(SERVER).hostname not in ("127.0.0.1", "localhost"):
    raise RuntimeError("TEST_DB_URL must point to this machine")
if not re.fullmatch(r"[a-z0-9]+", PROJECT):
    raise RuntimeError("project name: lowercase letters and digits only")


def url_for(db):
    return urlsplit(SERVER)._replace(path=f"/{db}").geturl()


def admin(statement, *names):
    with psycopg.connect(SERVER, autocommit=True) as conn:
        conn.execute(sql.SQL(statement).format(*map(sql.Identifier, names)))


def pytest_sessionstart(session):
    if hasattr(session.config, "workerinput"):  # an xdist worker: the controller did this
        return
    admin("DROP DATABASE IF EXISTS {} WITH (FORCE)", TEMPLATE)
    admin("CREATE DATABASE {}", TEMPLATE)
    run_migrations(url_for(TEMPLATE))  # must close its connections when done


@pytest.fixture(scope="session")
def database_url():
    name = f"test_{PROJECT}_{os.environ.get('PYTEST_XDIST_WORKER', 'main')}"
    admin("DROP DATABASE IF EXISTS {} WITH (FORCE)", name)
    admin("CREATE DATABASE {} TEMPLATE {}", name, TEMPLATE)
    yield url_for(name)
    admin("DROP DATABASE IF EXISTS {} WITH (FORCE)", name)
```

### CI

CI has the machine to itself, so it may keep a service container per job. The shared server is for laptops.

## When a run looks stuck

1. Start long runs with `--log` and `--stall 600`; `heavy-run` warns when the output stops.
2. Look for lock waits: `docker exec dev-testdb psql -U postgres -c "SELECT pid, datname, wait_event_type, state, left(query, 80) FROM pg_stat_activity WHERE datname LIKE 'test_%'"`.
3. Check that no live `.env` sits in the folder. A test run that loads real settings can wait forever on a real service.

## Limits

- The server is protected by a password and a port published on 127.0.0.1, but anything running as your user (including other containers you start) can reach it. Keep only fake test data in it.
- The lock is per user account: two people on one machine each have their own.
- A command that leaves a process running in the background keeps the lock until that process exits. `heavy-run` turns off Nx's daemon; for Gradle, use `--no-daemon`. When a run waits for no clear reason, `lsof ~/.cache/dev-workflow/heavy.lock` shows who holds the lock.
- `heavy-run` is not for interactive commands (watch modes, debuggers): the command gets no terminal input.
