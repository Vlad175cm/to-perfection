# Audit Matrix

Use with `SKILL.md`. For every domain: what to check, how to check, what counts as
blocker/critical/high, and what proof closes a finding. Commands are examples — detect the
project's real commands and record the exact ones in `QUALITY-REPORT.md`.

Rules that apply to every domain:

- A finding is `severity | file:line | evidence | smallest fix`.
- A closed finding has a "before fails / after passes" artifact: a test, an exploit, or a
  reproducible command with output.
- "No issues" is valid only after running the checks, not after eyeballing the diff.
- Whole-repo quick scans run at every tier; deep checks scale with the tier.

## Whole-repo quick scans (every tier)

### 1. Secrets

```bash
git grep -nEI '(api[_-]?key|secret|token|password|passwd|private[_-]?key)[[:space:]]*[:=]' -- . ':!*.lock'
git ls-files | grep -E '(^|/)\.env|\.pem$|\.key$|id_rsa|credentials'
git log --all --oneline -- .env
```

Tracked live secret = blocker. Secret in history = blocker for rotation, and a "Needs
decision" item for history rewrite. Never print the full value; report `file:line`, a short
prefix, and the rotation requirement.

### 2. Debug artifacts and dead code

```bash
git grep -nE 'console\.log|debugger|pdb\.set_trace|binding\.pry|fmt\.Println' -- '*.js' '*.ts' '*.tsx' '*.jsx' '*.py' '*.go'
git grep -nE 'TODO|FIXME|HACK|XXX'
git grep -nE '^\s*(//|#)\s*(const|let|var|function|def|class|import)'
```

Debug output on a production path = medium/high. Security-related TODO = high. Commented-out
code = low/medium.

### 3. Disabled tests

```bash
git grep -nE '\.(only|skip)\(|@pytest\.mark\.(skip|xfail)|t\.Skip|f(it|describe)\('
```

Any `.only` = blocker for the suite. Unexplained skip of security/critical behavior = high.

### 4. Dependency vulnerabilities

```bash
npm audit --omit=dev        # Node
pip-audit                  # Python
cargo audit                # Rust
govulncheck ./...          # Go
```

A reachable critical/high CVE = blocker/critical. A dev-only advisory = medium unless it
affects the build pipeline.

### 5. Repo hygiene

```bash
git ls-files | grep -E 'node_modules/|dist/|build/|\.DS_Store|\.log$|\.sqlite$|\.dump$'
git status --short
```

Tracked build output, dumps, databases and editor junk = medium. Missing `.gitignore` for
secrets/build artifacts = high if secrets are exposed, otherwise medium.

---

## Deep domains

### 6. Build, types, lint, format

Check: install from the lockfile, build, typecheck, lint, format check, on a clean checkout.
Warnings count when they signal bugs; a wall of new warnings is high, cosmetic ones are low.

Proof: command, exit code, and the tail of the output in the report.

### 7. Tests

Check: full suite green; no skips/only; flaky tests run twice; changed behavior has a test
that failed before the fix; tests assert behavior, not implementation; no mocked subject.
Missing regression test for changed behavior = high. A test that cannot fail = high.

Proof: failing test output before the fix, passing after, and the command used.

### 8. Security

Load `security-review`. Check:

- Authn/authz on every route, enforced server-side; IDOR; role checks; tenant isolation.
- Input validation at the boundary: type, length, range, allowlist, encoding.
- Injection: SQL/NoSQL/OS/command/template; parameterized queries only.
- XSS: context-aware escaping; `innerHTML`/`dangerouslySetInnerHTML`; CSP.
- CSRF for cookie auth; `SameSite`; origin checks.
- SSRF: URL allowlist; block metadata IPs and internal ranges.
- Uploads: type, size, filename, path traversal, storage outside webroot.
- Crypto: bcrypt/argon2 for passwords; CSPRNG for tokens; timing-safe comparison; no MD5/SHA1.
- Sessions/JWT: expiry, revocation, algorithm confusion, storage, rotation.
- Headers: HSTS, CSP, `X-Content-Type-Options`, frame ancestors.
- Rate limits on auth, payment, password reset and expensive endpoints.
- Errors: no stack traces, secrets or PII to the client.
- Dependencies: audit results with reachability judgement.

Blocker: auth bypass, RCE, SQLi, live secret, sensitive IDOR.
Proof: exploit or failing security test before, passing after; for config fixes, a command
that shows the old and new behavior.

### 9. Correctness and edge cases

Check the input matrix: empty, null, missing, wrong type, negative, zero, huge, unicode,
whitespace, duplicate. Boundaries: 0, 1, threshold−1, threshold, threshold+1, max.
Money as integer minor units with currency; time in UTC with timezone/DST tests.
Concurrency: double submit, race, idempotency keys, locks. State: loading, empty, error,
partial, retry.

Proof: a table of cases mapped to tests, including at least one case that failed before the
fix.

### 10. Error handling

Check: no empty catch, no swallowed exceptions, no `except: pass`; errors carry context;
correct status codes (400/401/403/404/409/422/429/5xx); timeouts, retries and backoff for
network calls; no infinite retry; user-facing messages are actionable; no stack traces or
PII. A swallowed error on a critical path = high. An error that hides data loss = blocker.

Proof: test with a failing dependency or invalid input showing the intended error path.

### 11. UI/UX frontend

Load `frontend-design`. Check: loading, empty, error and partial states; disabled and pending
states; responsive at ~360, ~768, ~1280 px; overflow; destructive confirmations; form
validation and error placement; no dead buttons or broken links; no layout shift.

Proof: Playwright screenshots or recordings for each state and width, or equivalent evidence.

### 12. Accessibility (WCAG 2.2 AA)

Load `accessibility-audit`. Automated axe (if available) plus manual checks:

- Keyboard: tab order, visible focus, no traps, Esc/Enter/Space work.
- Names and roles: labels, landmarks, heading order, alt text.
- Contrast: 4.5:1 text, 3:1 large text and UI; focus indicator visible.
- Forms: errors linked to fields, status messages announced.
- Zoom 200%, reflow at 320 px, reduced motion respected.
- `div` with `onClick` = high; missing label = high; contrast failure = high.

Proof: axe output plus a keyboard checklist and screenshots. Automated-only is not enough.

### 13. Performance

Load `perf-web`. Measure before changing; define a budget from the current baseline or the
project's stated target. Web: p75 LCP/INP/CLS, bundle size, images, fonts, code splitting,
long tasks. Backend: p95 latency, query count, N+1, indexes, payload size, caching. A >2x
regression is high; an unbounded query on a hot path is high.

Proof: numbers before/after with the tool and command; Lighthouse, profiler, `EXPLAIN`, or
query log.

### 14. API design

Load `api-design`. Check: schema/contract, validation, error envelope, status codes,
pagination, filtering/sorting, idempotency, versioning, auth, rate limits, CORS. Client-
trusted prices, roles or totals = critical. Breaking change without versioning = high.
Unbounded list = high.

Proof: schema validation and contract tests; a diff of the contract if it changed.

### 15. Database and migrations

Load `db-schema`. Check: primary keys, FKs, unique constraints, indexes on real query paths,
money/time types, timestamps, soft delete. Migrations: forward, rollback, lock time,
backfill, destructive steps. N+1 through the query log or `EXPLAIN`.

A destructive migration without backup/rollback = blocker. Missing FK/index on a hot path =
high. Proof: migration up/down on a copy, `EXPLAIN` before/after.

### 16. Observability

Check: structured logs with request id and level; no secrets/PII; server-side stack traces
only; metrics for critical paths; health endpoint; traces across boundaries; actionable
alerts if infra is in scope. A critical path with no error visibility = high.

Proof: a redacted sample log line, a metric or health endpoint output.

### 17. Documentation

Check: README setup/run/test commands work from a clean environment; env vars documented;
public API docs match the schema; architecture notes current; comments explain why, not what;
no commented-out code; no stale instructions.

Proof: run the README commands; diff documented behavior against actual behavior.

### 18. i18n and SEO

Check: no hardcoded user-facing strings when i18n exists; pluralization; locale dates and
numbers; `<html lang>`; title and meta description; canonical; robots; sitemap; semantic
headings; content visible to crawlers; hreflang when localized.

Proof: grep for hardcoded strings plus rendered HTML inspection.

### 19. Dependencies and repo hygiene

Check: lockfile committed and consistent; no unused or duplicate dependencies; audit clean or
documented; no dead exports; no large binaries; `.gitignore` covers env and build artifacts.
A new dependency requires a decision; prefer standard library or native platform features
(`ponytail`).

Proof: `npm ls`, `depcheck`/`knip`/`ruff` if configured, audit output, `git ls-files`.
