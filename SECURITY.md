# Security Policy

## Reporting a vulnerability

Please do not open a public issue for a security problem.

Use GitHub's private vulnerability reporting: open the repository's **Security** tab and
choose **Report a vulnerability**. If that channel is unavailable, contact the maintainer
privately through the GitHub profile linked from this repository.

Include the affected version or commit, a minimal reproduction, and the impact you expect.
Redact real credentials, tokens, and personal data from screenshots and logs.

## Scope and expectations

This project is a Markdown skill plus small Bash and Python utilities, not a hosted service.
The most relevant risks are unsafe installation behavior, accidental publication of
secrets, and prompt-injection text in skill instructions.

Reports are handled on a best-effort basis. There is no SLA and no bug bounty.
