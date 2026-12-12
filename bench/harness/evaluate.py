"""Score predictions on xQc-Bench Lite, SWE-bench style.

For each instance: check out base_commit in a scratch worktree, apply the
predicted patch, then apply the hidden test patch, reinstall, and run the
instance's test files. Resolved = predicted patch applies cleanly and every
FAIL_TO_PASS and PASS_TO_PASS test passes.

Usage: evaluate.py DATASET_JSONL PREDICTIONS_JSONL OUT_JSON
  predictions: {"instance_id": ..., "model_patch": "<unified diff>"} per line
  model_patch "GOLD" means use the instance's own fix (harness self-check).
Repos are expected at $XQC_REPOS/<name> (default ./repos) and venvs at
$XQC_VENVS/<name> (default ./venvs), one per upstream repository.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPOS = os.environ.get("XQC_REPOS", os.path.abspath("repos"))
VENVS = os.environ.get("XQC_VENVS", os.path.abspath("venvs"))


def name_of(slug):
    return slug.split("/")[1]


def run(cmd, cwd, inp=None, timeout=900):
    return subprocess.run(cmd, cwd=cwd, input=inp, text=True, capture_output=True, timeout=timeout)


def evaluate(inst, patch):
    repo = os.path.join(REPOS, name_of(inst["repo"]))
    py = os.path.join(VENVS, name_of(inst["repo"]), "bin", "python")
    wt = tempfile.mkdtemp(prefix="xqcb-")
    shutil.rmtree(wt)
    out = {"instance_id": inst["instance_id"], "applied": False, "resolved": False}
    try:
        run(["git", "worktree", "add", "-q", "--detach", wt, inst["base_commit"]], repo)
        if patch.strip():
            r = run(["git", "apply", "--whitespace=nowarn", "-"], wt, inp=patch)
            if r.returncode != 0:
                out["error"] = "patch did not apply: " + r.stderr[-300:]
                return out
        out["applied"] = True
        r = run(["git", "apply", "-"], wt, inp=inst["test_patch"])
        if r.returncode != 0:
            out["error"] = "test patch conflict"
            return out
        run(["uv", "pip", "install", "-q", "--python", py, "--no-deps", "-e", "."], wt, timeout=300)
        r = run([py, "-m", "pytest", "-p", "no:cacheprovider", "-rA", "--tb=no", "-q",
                 "-o", "addopts=", *inst["test_files"]], wt)
        res = {}
        for line in r.stdout.splitlines():
            m = re.match(r"^(PASSED|FAILED|ERROR|XFAIL|XPASS|SKIPPED)\s+(\S+::\S+)", line)
            if m:
                res[m.group(2)] = m.group(1)
        f2p_ok = [t for t in inst["FAIL_TO_PASS"] if res.get(t) == "PASSED"]
        p2p_ok = [t for t in inst["PASS_TO_PASS"] if res.get(t) == "PASSED"]
        out.update({
            "f2p_passed": len(f2p_ok), "f2p_total": len(inst["FAIL_TO_PASS"]),
            "p2p_passed": len(p2p_ok), "p2p_total": len(inst["PASS_TO_PASS"]),
        })
        out["resolved"] = (len(f2p_ok) == len(inst["FAIL_TO_PASS"]) and len(p2p_ok) == len(inst["PASS_TO_PASS"]))
        return out
    finally:
        run(["git", "worktree", "remove", "--force", wt], repo)
        # put the shared venv back on the repo's default checkout
        run(["uv", "pip", "install", "-q", "--python", py, "--no-deps", "-e", "."], repo, timeout=300)


def main():
    data = {json.loads(l)["instance_id"]: json.loads(l) for l in open(sys.argv[1])}
    preds = [json.loads(l) for l in open(sys.argv[2])]
    results = []
    for p in preds:
        inst = data[p["instance_id"]]
        patch = inst["patch"] if p["model_patch"] == "GOLD" else p["model_patch"]
        r = evaluate(inst, patch)
        results.append(r)
        print(json.dumps(r), flush=True)
    n = len(results)
    k = sum(r["resolved"] for r in results)
    summary = {"n": n, "resolved": k, "pct_resolved": round(100 * k / n, 1) if n else 0,
               "applied": sum(r["applied"] for r in results), "results": results}
    json.dump(summary, open(sys.argv[3], "w"), indent=1)
    print(f"resolved {k}/{n}")


if __name__ == "__main__":
    main()
