"""Mine and validate SWE-bench style task instances from a local git clone.

A candidate is a non-merge commit that changes both test files and source
files. For each candidate we:
  1. check out its parent (the base commit) and reinstall the package,
  2. apply only the test changes and run the touched test files,
  3. apply the source changes (the gold patch) and run them again.
Tests that fail in (2) and pass in (3) are FAIL_TO_PASS; tests that pass in
both are PASS_TO_PASS. A candidate is kept only if FAIL_TO_PASS is non-empty
and nothing that passed before the fix fails after it.

Usage: mine.py REPO_DIR VENV_DIR OUT_JSONL GITHUB_SLUG [MAX_KEEP] [SINCE]
"""
import json
import os
import re
import subprocess
import sys

REPO, VENV, OUT, SLUG = sys.argv[1:5]
MAX_KEEP = int(sys.argv[5]) if len(sys.argv) > 5 else 10
SINCE = sys.argv[6] if len(sys.argv) > 6 else "2021-01-01"
PY = os.path.join(VENV, "bin", "python")
SKIP_SRC = re.compile(r"(^docs?/|CHANGE|NEWS|HISTORY|README|\.md$|\.rst$|\.txt$|\.toml$|\.cfg$|\.ini$|\.ya?ml$|^\.github/|uv\.lock|setup\.py$)", re.I)


def is_test(path):
    parts = path.split("/")
    return (parts[0] in ("tests", "test", "testing", "testsuite")
            or os.path.basename(path).startswith("test_") or path.endswith("_test.py"))


def sh(cmd, check=False, timeout=600):
    r = subprocess.run(cmd, cwd=REPO, shell=isinstance(cmd, str), capture_output=True,
                       text=True, timeout=timeout)
    if check and r.returncode != 0:
        raise RuntimeError(f"{cmd}: {r.stderr[-500:]}")
    return r


def run_tests(test_files):
    try:
        r = sh([PY, "-m", "pytest", "-p", "no:cacheprovider", "-rA", "--tb=no", "-q",
                "-o", "addopts=", *test_files], timeout=900)
    except subprocess.TimeoutExpired:
        return None
    res = {}
    for line in r.stdout.splitlines():
        m = re.match(r"^(PASSED|FAILED|ERROR|XFAIL|XPASS|SKIPPED)\s+(\S+::\S+)", line)
        if m:
            res[m.group(2)] = m.group(1)
    return res


def reinstall():
    sh(["uv", "pip", "install", "-q", "--python", PY, "--no-deps", "-e", "."], timeout=300)


def main():
    done = set()
    if os.path.exists(OUT):
        for line in open(OUT):
            done.add(json.loads(line)["instance_id"])
    log = sh(["git", "log", f"--since={SINCE}", "--no-merges", "--format=%H|%P|%cI|%s", "origin/HEAD"]).stdout
    kept = len(done)
    tried = 0
    for line in log.splitlines():
        if kept >= MAX_KEEP:
            break
        sha, parents, date, subject = line.split("|", 3)
        if " " in parents or not parents:
            continue
        files = sh(["git", "diff", "--name-only", parents, sha]).stdout.split()
        tests = [f for f in files if is_test(f)]
        src = [f for f in files if not is_test(f) and f.endswith(".py") and not SKIP_SRC.search(f)]
        if not tests or not src:
            continue
        test_py = [f for f in tests if f.endswith(".py") and (os.path.basename(f).startswith("test_") or f.endswith("_test.py"))]
        if not test_py:
            continue
        gold = sh(["git", "diff", parents, sha, "--", *src]).stdout
        if gold.count("\n") > 120:
            continue
        iid = f"{SLUG.replace('/', '__')}-{sha[:10]}"
        if iid in done:
            continue
        tried += 1
        test_patch = sh(["git", "diff", parents, sha, "--", *tests]).stdout
        try:
            sh(["git", "checkout", "-q", "-f", parents], check=True)
            sh(["git", "clean", "-qfdx", "-e", ".venv"])
            reinstall()
            p = subprocess.run(["git", "apply", "-"], cwd=REPO, input=test_patch, text=True, capture_output=True)
            if p.returncode != 0:
                continue
            existing = [f for f in test_py if os.path.exists(os.path.join(REPO, f))]
            before = run_tests(existing)
            p = subprocess.run(["git", "apply", "-"], cwd=REPO, input=gold, text=True, capture_output=True)
            if p.returncode != 0 or before is None:
                continue
            after = run_tests(existing)
            if after is None:
                continue
        finally:
            sh(["git", "checkout", "-q", "-f", "origin/HEAD"])
            sh(["git", "clean", "-qfdx", "-e", ".venv"])
        f2p = sorted(t for t, s in after.items() if s == "PASSED" and before.get(t, "MISSING") in ("FAILED", "ERROR", "MISSING"))
        p2p = sorted(t for t, s in after.items() if s == "PASSED" and before.get(t) == "PASSED")
        broke = [t for t in before if before[t] == "PASSED" and after.get(t) != "PASSED"]
        print(f"{sha[:10]} f2p={len(f2p)} p2p={len(p2p)} broke={len(broke)} {subject[:70]}", flush=True)
        if not f2p or broke:
            continue
        inst = {
            "instance_id": iid, "repo": SLUG, "base_commit": parents, "fix_commit": sha,
            "created_at": date, "commit_subject": subject,
            "commit_url": f"https://github.com/{SLUG}/commit/{sha}",
            "issue_refs": sorted(set(re.findall(r"#(\d+)", subject + sh(["git", "log", "-1", "--format=%b", sha]).stdout))),
            "patch": gold, "test_patch": test_patch, "test_files": existing,
            "FAIL_TO_PASS": f2p, "PASS_TO_PASS": p2p,
        }
        with open(OUT, "a") as f:
            f.write(json.dumps(inst) + "\n")
        kept += 1
    print(f"done: kept={kept} tried={tried}")


if __name__ == "__main__":
    main()
