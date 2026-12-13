# to-perfection

**English** | [Русский](README.ru.md)

An OpenCode skill that turns "make it perfect" into an auditable loop: scan the whole
repository, fix by severity, prove every claim, and stop only after two consecutive clean
audits.

This is a prompt-level skill for an AI coding agent. It does not add a runtime, a service,
or a dependency. It changes how the agent works: what it scans, what it fixes, what evidence
it must produce, when it is allowed to say "done", and when it must say "Blocked".

## What it does

- Creates or updates `QUALITY-REPORT.md` before the first edit, with a measurable Definition
  of Done, the exact gate commands, baseline results, scope, and stop rule.
- Chooses a tier from T0 (typo) to T3 (security, auth, payments, data, public API, release,
  or an explicit "make it perfect" request). Every tier scans the whole repository; depth
  scales with risk.
- Runs the project's real gates: install from lockfile, build, typecheck, lint/format, unit,
  integration and e2e tests, dependency audit, and project-specific checks.
- Runs whole-repo quick scans every round: secrets, debug artifacts, disabled tests,
  dependency advisories, tracked build junk.
- Audits 14 domains: build/types/lint/format, tests, security, correctness and edge cases,
  error handling, UI/UX, accessibility (WCAG 2.2 AA), performance, API design, database and
  migrations, observability, documentation, i18n/SEO, dependencies and hygiene.
- Fixes blocker, critical, and high findings everywhere in the repository; medium findings
  in touched files; records the rest with `file:line`.
- Requires a reproduction or failing test before a fix, and a passing result after it. A
  closed finding without evidence is still open.
- Requires an independent fresh-context review of the full diff before the final rounds.
- Repeats audited rounds until two consecutive rounds are clean and all gates are green
  after the last change.
- Reports `Blocked` when a decision, credential, or environment is genuinely required.
  It never rounds Blocked up to Success.

## Why

Agents often stop at the boundary of the requested change. Green tests are treated as proof
that everything is fine, known critical issues are rationalized as "out of scope", and the
final answer says "should work" without a command behind it. The skill makes those failure
modes explicit and gives the agent a process that is harder to fake:

- the contract is written before the work;
- the whole repository is scanned, not only the diff;
- every claim has a command and output;
- a self-review is not accepted as an independent review;
- two clean rounds are required, not one;
- a real blocker makes the result `Blocked`, not "done".

## Requirements

- [OpenCode](https://opencode.ai) with skill support.
- `bash` for the installer.
- `git` to clone and update the repository.
- Python 3 (standard library only) for the optional structural validator. CI uses 3.12.

No runtime dependencies, services, telemetry, or network calls are added by the skill.

## Install

Clone the repository and run the installer:

```bash
mkdir -p ~/projects
git clone https://github.com/Vlad175cm/to-perfection.git ~/projects/to-perfection
cd ~/projects/to-perfection
bash install.sh
```

The default target is `${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills/to-perfection`.
With the usual configuration that is `~/.config/opencode/skills/to-perfection`.

The installer creates a symlink from the target to this repository. It never uses `sudo`,
never deletes a real directory or file, and refuses to overwrite a target that is not already
a symlink; it only replaces an existing symlink at the target. If a real directory is already
there, move it aside yourself, then run the installer again.

### Custom location

Use `XDG_CONFIG_HOME`:

```bash
XDG_CONFIG_HOME=/path/to/config bash install.sh
```

Or pass the full target path as the only argument:

```bash
bash install.sh /path/to/opencode/skills/to-perfection
```

`~` and `~/...` are expanded in the target argument.

### Verify

```bash
readlink ~/.config/opencode/skills/to-perfection
test -f ~/.config/opencode/skills/to-perfection/SKILL.md
```

When using `XDG_CONFIG_HOME`, check `$XDG_CONFIG_HOME/opencode/skills/to-perfection`
instead. Restart OpenCode if it does not pick up the new skill immediately, then confirm that
`to-perfection` appears in the available skills list.

### Update

```bash
cd ~/projects/to-perfection
git pull
```

The symlink points at the repository, so an update needs no reinstall. If you cloned
somewhere else, run `git pull` there.

### Uninstall

```bash
rm "${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills/to-perfection"
```

This removes only the symlink; the repository and its history remain. If you installed to a
custom target, remove that path instead. The installer itself never deletes a real directory
or file; it only replaces an existing symlink at the target.

## Usage

The skill is selected from its description when a task matches: any code change, especially
"make it perfect", "production-ready", "before merge", "before release", or work touching
security, auth, payments, data, or public APIs. You can also ask for it explicitly:

```text
Use the to-perfection skill. Bring this repository to a measurable ideal: scan the whole
repo, fix blocker/critical/high everywhere, add tests for changed behavior, and do not call
it done without two consecutive clean audits and evidence for every claim.
```

The first artifact is `QUALITY-REPORT.md` at the root of the repository being worked on. It
is a working document: baseline commands, gates, rubric, open and closed findings, iterations,
the independent review, deferred items, and the final status. It is committed with the code.

The skill is model-agnostic. It is written as instructions for an OpenCode agent and relies
on the model following them.

## What "done" means

"Done" is not a feeling and not "tests are green". The skill stops with **Success** only
when all of the following are true:

1. All gates are green after the last change, with the exact command output recorded.
2. There are zero actionable blocker, critical, and high findings in the whole repository.
3. Two consecutive audit rounds of the tier's full scope are clean. A round is clean only
   when every check ran after the last change, all gates are green, and no new
   blocker/critical/high was found.
4. Every closed finding has a reproducible proof: a test, an exploit, or a command with
   output showing before and after.
5. An independent fresh-context review of the full diff has approved the work, or the exact
   reason it could not run is recorded and the status stays `Blocked`.

If an item genuinely needs a user decision, credential, or destructive action, the final
status is **Blocked**. The report lists the exact unblock and the risk. A known blocker is
never called "known" and left in a clean round.

## Limitations

- **It is a prompt, not a program.** A model can ignore, partially follow, or misinterpret
  it. Better models and smaller scopes produce better results. The skill cannot guarantee
  that an agent will be honest; it makes dishonesty visible in the report.
- **Companion skills are optional and not bundled.** The skill references `security-review`,
  `accessibility-audit`, `perf-web`, `api-design`, `db-schema`, `frontend-design`,
  `systematic-debugging`, `test-driven-development`, `code-review`,
  `verification-before-completion`, and `ponytail` when they are installed. It also references
  the process skills `task-understanding`, `writing-plans`, `subagent-orchestration`, and
  `autodocs`. Without them the core loop still works, but domain audits are shallower. Their
  licenses are their own; this repository does not redistribute them.
- **No SLA and no compatibility promise.** This is a best-effort, single-maintainer project.
  Future OpenCode releases may change how skills are loaded.
- **CI validates structure, not behavior.** GitHub Actions checks the installer syntax and
  the skill files. It does not run OpenCode or prove that a model follows the instructions.
- **The marathon can be long.** T3 on a large repository is intentionally expensive. Tiers
  reduce effort for small changes, but they never lower the gates.
- **It may edit and commit locally.** The skill allows reversible local changes and atomic
  commits. Review the branch before pushing or deploying.
- **It does not replace product judgement.** Architecture changes, public API changes,
  dependency additions, migrations, secret rotation, and destructive actions require a human
  decision.

## Testing

Local checks:

```bash
bash -n install.sh
python3 scripts/validate_skill.py
```

Expected: both exit 0; the validator prints `OK`.

Install into a temporary config directory:

```bash
tmp=$(mktemp -d)
XDG_CONFIG_HOME="$tmp" bash install.sh
test -L "$tmp/opencode/skills/to-perfection"
readlink "$tmp/opencode/skills/to-perfection"
```

Run the same command again: it stays idempotent. To check the refusal path, create a real
directory at the target and run the installer; it must exit 1 and leave the directory
untouched:

```bash
tmp=$(mktemp -d)
mkdir -p "$tmp/opencode/skills/to-perfection"
XDG_CONFIG_HOME="$tmp" bash install.sh
echo "exit=$?"
```

Negative validator test on a throwaway copy:

```bash
tmp=$(mktemp -d)
mkdir -p "$tmp/repo"
cp -R SKILL.md references scripts "$tmp/repo/"
rm "$tmp/repo/references/audit-matrix.md"
python3 scripts/validate_skill.py --root "$tmp/repo"
echo "exit=$?"
```

Expected: exit 1 and a message that the referenced file is missing.

CI runs the same installer syntax check and validator on every push and pull request with
`permissions: contents: read`. See [`docs/testing.md`](docs/testing.md) for the sanitized
RED/GREEN/REFACTOR methodology and results from the skill's own test fixture.

## Project documentation

- [`docs/PROJECT.md`](docs/PROJECT.md) — goals, state, architecture, risks.
- [`docs/TASKS.md`](docs/TASKS.md) — current tasks.
- [`docs/CHANGELOG.md`](docs/CHANGELOG.md) — change history.
- [`docs/DECISIONS.md`](docs/DECISIONS.md) — decisions and trade-offs.
- [`docs/testing.md`](docs/testing.md) — sanitized test methodology and results.
- [`docs/plans/`](docs/plans/) — sanitized project plans.

## License

MIT. See [`LICENSE`](LICENSE). Copyright (c) 2026 Vlad175cm.

## Security

Do not open a public issue for a vulnerability. Use GitHub's private vulnerability reporting
from the repository's **Security** tab, or contact the maintainer privately through the
GitHub profile. Never include real credentials, tokens, or personal data in a report. See
[`SECURITY.md`](SECURITY.md).

The skill itself collects no telemetry and makes no network calls. It instructs an agent to
scan for secrets and to report only `file:line` and a short prefix, never a full secret
value.
