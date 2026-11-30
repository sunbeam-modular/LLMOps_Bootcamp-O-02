"""Update traces, issues, judges and reviews on a running MLflow server. Safe to re-run.

    python update_mlflow_server.py                       # all four steps
    python update_mlflow_server.py --only traces,issues
    python update_mlflow_server.py --dry-run             # show what would change, change nothing
    python update_mlflow_server.py --uri http://172.16.140.130:5000 --experiment llmops-rag

Each step runs on its own: if one fails (for example a feature your server version lacks), the others still run.
"""
import argparse
import os
import sys

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("OPENAI_API_KEY", "dummy")          # only used if you actually run the judge

import mlflow
from mlflow import MlflowClient
from mlflow.entities import AssessmentSource
from mlflow.entities.issue import IssueSeverity, IssueStatus
from mlflow.genai.judges import make_judge

ap = argparse.ArgumentParser()
ap.add_argument("--uri", default=os.getenv("MLFLOW_TRACKING_URI", "http://172.16.140.130:5000"))
ap.add_argument("--experiment", default="llmops-rag")
ap.add_argument("--only", default="traces,issues,judges,reviews")
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--reviewer", default="amit")
ap.add_argument("--app-version", default="app_v2", help="tag value written on traces")
ap.add_argument("--review-verdict", default="approved", help="value of the human_review feedback")
ap.add_argument("--review-note", default="Reviewed by script")
ap.add_argument("--judge-model", default="openai:/chat-default", help="model alias the judge calls")
ap.add_argument("--judge-base-url", default="http://172.16.140.130:4000/v1", help="your LiteLLM gateway")
args = ap.parse_args()

mlflow.set_tracking_uri(args.uri)
exp = mlflow.set_experiment(args.experiment)
client = MlflowClient()
print(f"server {args.uri} | experiment {exp.name} (id {exp.experiment_id}){' | DRY RUN' if args.dry_run else ''}")


def traces():
    """Tag recent traces so they are easy to filter (idempotent: skips traces that are already tagged)."""
    found = mlflow.search_traces(locations=[exp.experiment_id], max_results=20, return_type="list")
    todo = [t for t in found if t.info.tags.get("triaged") != "true"]
    print(f"  {len(found)} trace(s), {len(todo)} not yet triaged")
    for t in todo:
        if not args.dry_run:
            client.set_trace_tag(t.info.trace_id, "triaged", "true")
            client.set_trace_tag(t.info.trace_id, "app_version", args.app_version)
        print(f"  {'would tag' if args.dry_run else 'tagged'} {t.info.trace_id}")


def issues():
    """Create the tracking issue if it is missing; otherwise move it forward."""
    name = "Answers dodge questions about Compose"
    existing = mlflow.genai.search_issues(experiment_id=exp.experiment_id, name=name)
    if not existing:
        print(f"  creating issue: {name}")
        if not args.dry_run:
            mlflow.genai.create_issue(name=name, severity=IssueSeverity.MEDIUM, categories=["relevance"],
                                      description="The app says it is unsure on Docker Compose questions.",
                                      experiment_id=exp.experiment_id)
    else:
        issue = existing[0]
        if str(issue.status).endswith("resolved"):
            print("  issue already resolved; nothing to do")
            return
        print(f"  issue exists ({issue.status}); marking resolved")
        if not args.dry_run:
            mlflow.genai.update_issue(issue.issue_id, status=IssueStatus.RESOLVED,
                                      metadata={"fixed_in": "app_v2"}, experiment_id=exp.experiment_id)


def judges():
    """Register (or refresh) the judge on the server so everyone uses the same rubric."""
    judge = make_judge(
        name="helpfulness",
        instructions=("Decide whether the answer in {{ outputs }} gives a clear, relevant answer to the "
                      "question in {{ inputs }}. Fail answers that dodge or say they are unsure."),
        model=args.judge_model, base_url=args.judge_base_url, feedback_value_type=bool)
    print("  registered judges before:", [s.name for s in mlflow.genai.list_scorers(experiment_id=exp.experiment_id)])
    if not args.dry_run:
        judge.register(name="helpfulness", experiment_id=exp.experiment_id)
    print("  registered judges now   :", [s.name for s in mlflow.genai.list_scorers(experiment_id=exp.experiment_id)])


def reviews():
    """Record a human review on traces that have none. (Labeling sessions and the review app only work
    on Databricks in MLflow 3.18, so on an open-source server a review is feedback on the trace.)"""
    found = mlflow.search_traces(locations=[exp.experiment_id], max_results=20, return_type="list")
    todo = [t for t in found if not any(a.name == "human_review" for a in (t.info.assessments or []))]
    print(f"  {len(found)} trace(s), {len(todo)} without a human review")
    for t in todo:
        if not args.dry_run:
            mlflow.log_feedback(trace_id=t.info.trace_id, name="human_review", value=args.review_verdict,
                                rationale=args.review_note,
                                source=AssessmentSource(source_type="HUMAN", source_id=args.reviewer))
        print(f"  {'would review' if args.dry_run else 'reviewed'} {t.info.trace_id} -> {args.review_verdict}")


STEPS = {"traces": traces, "issues": issues, "judges": judges, "reviews": reviews}
failed = []
for step in [s.strip() for s in args.only.split(",")]:
    print(f"[{step}]")
    try:
        STEPS[step]()
    except Exception as e:                                  # keep going: report at the end
        failed.append(step)
        print(f"  FAILED: {type(e).__name__}: {str(e)[:200]}")
print("done" if not failed else f"done, but these steps failed: {failed}")
sys.exit(1 if failed else 0)