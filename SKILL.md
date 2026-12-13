---
name: to-perfection
description: Use when changing code in any repository, including small fixes, and especially when asked to bring work to an ideal state ("до идеала", "вылижи", "production-ready", "доведи до ума"), before merging or releasing, or when a change touches security, auth, payments, data, or public APIs. Runs an autonomous whole-repo audit → fix → re-audit loop with measurable gates until two consecutive clean audits pass, leaving a QUALITY-REPORT.md and atomic commits.
---

# To Perfection

## The deal

The user authorizes a marathon: take as long as necessary, but claim done only when the
evidence says so. "Ideal" is not a feeling. It is the Definition of Done below.

**Core principle:** scan everything, fix by severity, prove every claim, repeat until two
consecutive clean audits pass.

Violating the letter of this rule is violating its spirit. Skipping an audit, lowering a
gate, or writing "should work" is a failure, not a shortcut.

## Contract: Definition of Done (write it first)

Before the first edit, create or refresh `QUALITY-REPORT.md` at the repo root using
`references/quality-report-template.md`. Record:

1. Task scope and tier (see Tiers).
2. Exact gate commands for this repo, with baseline results.
3. Domains in scope.
4. Stop rule: every gate green after the last change; zero actionable blocker/critical/high
   findings in the whole repo; two consecutive clean audit rounds of the tier's full scope;
   every closed finding has a reproducible proof.

A round is **clean** when every check in the tier's scope ran after the last change, all gates
are green, and no new blocker/critical/high was found. An item that genuinely needs a user
decision (secret rotation, contract change, credentials, destructive migration) goes under
"Needs decision"; it makes the final status Blocked, never Success, and it does not stop the
rest of the marathon. Never call a round clean while an autonomously fixable
blocker/critical/high is open.

If a report already exists, append an iteration. Never erase earlier evidence.

## Severity

| Level | Meaning | Examples |
|---|---|---|
| Blocker | Project cannot be trusted or shipped | build/tests broken; data loss; live secret in git; auth bypass; crash on the main path |
| Critical | Exploitable or wrong result | injection; IDOR on sensitive data; wrong money/data; a11y blocker; severe perf regression |
| High | Realistic failure or violated standard | bug on plausible input; swallowed error on a critical path; WCAG AA violation; >2x perf budget; changed behavior without a test |
| Medium | Degraded but not dangerous | edge case; stale docs; maintainability risk; missing non-critical test |
| Low | Cosmetic | style, naming, nits |

Fix **blocker, critical and high everywhere in the repository**. Fix medium inside files you
touch; record other mediums with `file:line`. Record lows and batch them only when trivial.
When unsure between two levels, choose the higher one. Never downgrade severity to avoid work.

## Tiers: the skill always applies, effort scales

| Tier | When | Minimum audit scope |
|---|---|---|
| T0 | Typo, copy, comment, formatting, config with no behavior change | gates + whole-repo quick scans + targeted review of the touched file |
| T1 | Local code change, no public contract change | T0 + deep checks for touched domains + one full audit round |
| T2 | Feature or behavior change | full audit matrix in touched subsystems + two clean rounds |
| T3 | Security, auth, payments, data, infra, public API, or explicit "до идеала" / "production-ready" / before release | full-repo deep matrix + two clean rounds + marathon |

Every tier scans the whole repository with quick scans. A quick scan that finds a
blocker/critical/high raises the tier. Never lower a tier to save time. Time pressure may
lower the tier, never the gates; deferred blocker/critical/high must be reported, not hidden.

## Autonomy: what you may do without asking

Allowed because it is reversible:

- Edit source, tests, docs and styles; add tests; fix bugs; refactor inside a file; format.
- Install from an existing lockfile (`npm ci`, `pip install -r requirements.txt`), run local
  servers, databases and containers, create temporary data, run browser tests.
- Commit atomically on a local branch.

Ask first, batched into one "Needs decision" list, for anything hard to reverse:

- Delete files, features or tests; change public APIs or contracts.
- Change architecture; add a dependency or do a major upgrade.
- Run DB migrations or destructive data operations.
- Change secrets, CI, deploy or infrastructure config.
- Rewrite git history, force-push, push to a shared branch, deploy.

Continue with everything else while decisions are pending. Do not block the marathon.
Never run destructive commands outside the repo or a temp directory, and never print a full
secret: report `file:line` and a short prefix, then flag rotation and history cleanup.

## The loop

0. **Recon.** `git status`, manifests, scripts, CI config, existing report. Detect the real
   gate commands and stack. Write the DoD. Choose the tier.
1. **Baseline.** Run every gate once and capture the exact output. Never assume a gate passes.
2. **Quick scans.** Whole repo: secrets, debug artifacts, skipped/only tests, TODO/FIXME,
   vulnerable dependencies, tracked build junk (see `references/audit-matrix.md`).
3. **Deep audit.** Run the tier's matrix. On large repos, dispatch one subagent per domain and
   require findings as `severity | file:line | evidence | smallest fix`. Record everything.
4. **Triage.** Blocker → critical → high. Small batches by domain. Confirmation-required items
   go to "Needs decision"; keep working.
5. **Fix.** Behavior bug: failing test first (TDD). Security: exploit or repro first.
   A11y/perf: measure or reproduce first. Make the minimal change; no drive-by rewrites and no
   new dependencies.
6. **Verify.** Affected tests plus the full gate suite. Copy the exact output into the report.
7. **Re-audit.** Re-run the same domain checks. Close a finding only with evidence. If the fix
   caused a regression, revert and rethink; do not paper over it.
8. **Independent review.** Before the final two rounds, run a fresh-context review of the full
   diff (`code-review` or a `reviewer` subagent) with the requirement and evidence in the brief.
   Fix Critical/Important findings and re-review until approved. Self-review alone is not enough.
   If a fresh-context reviewer cannot run (tooling, timeout, no access), record the exact
   limitation in the report and keep the status Blocked. Never call your own review independent
   and never claim APPROVE without a verdict.
9. **Repeat** until two consecutive clean rounds of the tier's full scope, with all gates green
   after the last change.
10. **Report and commit.** Final message with the evidence table. Never commit on red.

## Gates

Detect and run, in this order (skip only what the project truly does not have, and record it):

1. Lockfile/install integrity (`npm ci`, `pip install -r`, `go mod verify`).
2. Build.
3. Typecheck.
4. Lint and format check.
5. Unit, integration and e2e tests.
6. Dependency vulnerability audit.
7. Project-specific checks: migration dry-run, schema validation, bundle budget, etc.

A missing gate is recorded as "not configured" and evaluated as a medium finding — never
called green. A gate you did not run is not green.

## Audit matrix (summary)

Full checks, commands and proof requirements: `references/audit-matrix.md`.

| Domain | You must answer |
|---|---|
| Build / types / lint / format | Do all gates pass from a clean checkout? |
| Tests | Full suite green; changed behavior covered; no skips or `.only`; tests fail before the fix |
| Security | Secrets, authn/authz, injection, XSS/CSRF/SSRF, uploads, dependencies |
| Correctness / edge cases | Empty/null/broken input, boundaries, money, time, concurrency |
| Error handling | No swallowed errors, correct status codes, no stack traces or PII |
| UI/UX | Loading, empty and error states; responsive; no dead controls |
| Accessibility | WCAG 2.2 AA: semantics, keyboard, focus, contrast, announcements |
| Performance | Measured before/after: p95, Core Web Vitals, bundle, N+1 vs budget |
| API design | Schema, validation, error format, pagination, idempotency, versioning |
| DB and migrations | Constraints, indexes, N+1, forward and rollback migration |
| Observability | Structured logs, metrics, traces, no secrets/PII, actionable errors |
| Documentation | README commands work; API docs match; comments explain why |
| i18n / SEO | Localized strings, `lang`, metadata, semantics, crawlability |
| Dependencies / hygiene | Lockfile, audit, dead code, debug leftovers, `.gitignore` |

## Orchestration: call the existing skills

Do not re-derive what these already define:

- `systematic-debugging` — any non-obvious bug, before a fix.
- `test-driven-development` — every behavior change.
- `security-review`, `api-design`, `db-schema`, `accessibility-audit`, `perf-web`,
  `frontend-design` — domain audits.
- `task-understanding` / `writing-plans` — for genuinely ambiguous or multi-file work. Follow
  global/repo rules when they require them; they set the process, not the gates.
- `subagent-orchestration` — when global or repo rules require it, route non-trivial code
  changes through implementer → reviewer. The coordinator keeps the report, commits and the
  final verdict.
- `autodocs` — documentation gate when global or repo rules require it. Keep
  `docs/PROJECT.md`, `docs/TASKS.md`, `docs/CHANGELOG.md`, `docs/DECISIONS.md` current in
  addition to `QUALITY-REPORT.md`.
- `code-review` — independent pass over the full diff before the final rounds.
- `verification-before-completion` — immediately before any "done" claim.
- `ponytail` — quality means fewer defects, not more code. No speculative abstractions,
  dependencies or features.

Global and repo instructions win over this list. If `AGENTS.md` mandates a process skill,
load it; it does not replace the gates or evidence rules here.

## Evidence rules (anti-gaming)

A claim is valid only with a fresh command and its output in this session. Forbidden:

- Editing tests to pass, deleting or skipping tests, `.only`, lowering thresholds, `--no-verify`.
- `any`, `@ts-ignore`, empty `catch`, `except: pass`, lint-disable, or silencing logs to hide failures.
- Mocking the thing under test; asserting implementation details instead of behavior.
- Changing a gate definition without explicit user approval and a note in the report.
- "Should work", "probably", "I believe", "tested manually" without a command.
- Calling a domain clean without running its checks.
- Marking a known blocker/critical/high as "known" and calling the round clean. Known items
  stay open until fixed or moved to "Needs decision".
- Stopping because the diff is small, time passed, it is "good enough", or "not my change".

A fix without a proof is not closed; it is an open finding with a new commit.

## Report

Use `references/quality-report-template.md`. Write in the user's language. Keep it factual:
commands, outputs, `file:line`, before/after. Update it as you go and commit it with the code.
Final sections must state what is verified, what is deferred, and why.

## Stop conditions

Stop only when one is true:

1. **Success:** all gates green after the last change; two consecutive clean rounds of the
   tier's full scope; zero blocker/critical/high and no open "Needs decision" item; report
   complete.
2. **Blocked:** an item needs a decision, credential or environment. Report the exact unblock,
   what is already done, and the risk of every open item. This is the honest status when a
   blocker remains; never round it up to Success.
3. **No progress:** three consecutive rounds with no reduction in blocker/critical/high.
   Report the state and ask for direction.

Never stop because a round is "mostly clean", because time passed, or because the requested
change itself is done.

## Final message

Start with the status: **Success / Blocked / No progress**. Then include: gate / command /
result; finding counts before and after; evidence for the two clean rounds; commits; deferred
decisions; path to `QUALITY-REPORT.md`; the documentation line required by global rules (for
example `Документация: docs/CHANGELOG.md, docs/TASKS.md`). If something is not verified, say
so explicitly. Then run `verification-before-completion` and check every claim before sending.
