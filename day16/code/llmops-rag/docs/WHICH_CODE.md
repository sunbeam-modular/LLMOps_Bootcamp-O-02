# Which code do I use, and when?

The course uses **two** codebases. Everything else is the same app growing over time.

| Days | Code | Where it lives | Why |
|---|---|---|---|
| 1 | Environment only | (nothing to run yet) | Set up Git, Docker, Python, accounts |
| 2-3 | **Simple starter** | `rag-simple.zip` (one file, `main.py`) | Small enough to read in minutes, so the lesson stays on Docker |
| 4-30 | **Full course app** | this repository | Needs Qdrant and Langfuse (Day 4 lab) and is the base for every later module |

## The switch on Day 4
1. Finish Days 2-3 with `rag-simple`. Keep your Dockerfile and your before/after image sizes.
2. On Day 4, clone this repository. Its `Dockerfile` is the same multi-stage, non-root image you wrote on Day 3, with more code inside.
3. Compare the two: both expose `/health` and `/chat`. Your Day 3 Dockerfile skills transfer directly.
4. Do the Day 4 lab (Compose stack) in the full repo. This is Checkpoint 1.

## Staying in step: checkpoint tags
The instructor tags the repository at each checkpoint. If you fall behind, you can rejoin without redoing earlier work:

    git fetch --tags
    git checkout day-10      # the repo exactly as it stands at the end of Day 10
    git checkout main        # back to the latest

| Tag | State of the repository | Checkpoint |
|---|---|---|
| `day-04` | App, Dockerfile, Compose stack (app + Qdrant + Langfuse) | 1 |
| `day-10` | Gateway, MLflow, fine-tuning, vLLM serving, RAG as a workload | 2 |
| `day-13` | Evaluation suite and release gate | 3 |
| `day-20` | Kubernetes, Helm, KServe | 4 |
| `day-26` | Terraform and the Jenkins pipeline | 5 |
| `day-30` | Final: monitoring, guardrails, capstone | Final |

## Rules of thumb
- Never edit a tag. Work on your own branch (`git switch -c my-work`) and merge from `main` when you want updates.
- Your capstone is built in your own fork of the full repo, starting from `day-04`.
- If a command in the slides does not match the code you have, check which tag you are on (`git describe --tags`).
