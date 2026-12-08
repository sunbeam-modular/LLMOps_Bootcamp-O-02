# Prompt registry

Prompts are code. Every change goes through a pull request.

- File name: `<name>.<version>.yaml` (for example `rag_answer.v1.yaml`).
- Never edit a released version in place. Copy to `v2`, change it, and switch `prompt_versions` in `config/app.yaml`.
- Required fields: `name`, `version`, `owner`, `description`, `template`.
- Add a `changelog` line for every change, and run `make gate` before opening the PR.
