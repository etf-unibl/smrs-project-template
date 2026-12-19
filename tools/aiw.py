#!/usr/bin/env python3
"""aiw - AI workbench: a minimal, auditable gateway for AI-assisted embedded development.

Course: Specialized Microcomputer Systems (ETF Banja Luka), Session 8.

Every call to a language model goes through this tool, which
  * uses only the model pinned in models.lock (SHA-256 verified),
  * renders a versioned prompt template from prompts/,
  * sends a deterministic request (greedy decoding, fixed seed) to an
    OpenAI-compatible inference server (llama.cpp, vLLM, Ollama, ...),
  * archives the raw output and writes an audit record (JSON) to ai-log/,
  * prints the commit trailers that link the commit to the audit record.

Sub-commands
  model fetch|verify      download the pinned model and lock / verify its SHA-256
  run PROMPT              one generation, logged
  repeat PROMPT -n N      N generations, compare output hashes (determinism experiment)
  eval                    evaluation harness over golden tasks
  verify                  check provenance trailers and audit records of git commits
  replay                  re-verify archived outputs (L2); optionally regenerate (L3)

Only the Python standard library is used (Python >= 3.11).
"""
from __future__ import annotations

import argparse
import datetime as _dt
import glob
import hashlib
import json
import os
import platform
import random
import re
import shutil
import string
import subprocess
import sys
import tomllib
import urllib.error
import urllib.request
from pathlib import Path

VERSION = "1.0.0"
ROOT = Path(os.environ.get("AIW_ROOT", Path.cwd()))


# --------------------------------------------------------------------------- helpers
def die(msg: str, code: int = 1) -> None:
    print(f"aiw: error: {msg}", file=sys.stderr)
    sys.exit(code)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def now_id() -> str:
    t = _dt.datetime.now(_dt.timezone.utc)
    rnd = "".join(random.choice(string.hexdigits.lower()[:16]) for _ in range(4))
    return t.strftime("%Y-%m-%dT%H%M%SZ") + "-" + rnd


def git(*args: str, check: bool = True) -> str:
    try:
        out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=check)
        return out.stdout.strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        if check:
            raise
        return ""


def load_config() -> dict:
    cfg_path = ROOT / "aiw.toml"
    if not cfg_path.exists():
        die(f"configuration file not found: {cfg_path}")
    with open(cfg_path, "rb") as f:
        return tomllib.load(f)


def rel(p: Path) -> str:
    try:
        return p.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return p.as_posix()


# --------------------------------------------------------------------------- model lock
def cmd_model(args, cfg) -> None:
    m = cfg["model"]
    file = ROOT / m["file"]
    lock_path = ROOT / m.get("lock", "models.lock")
    lock = json.loads(lock_path.read_text()) if lock_path.exists() else {}

    if args.action == "fetch":
        if file.exists() and not args.force:
            print(f"model file already present: {rel(file)}")
        else:
            file.parent.mkdir(parents=True, exist_ok=True)
            tmp = file.with_suffix(file.suffix + ".part")
            print(f"downloading {m['url']}\n         -> {rel(file)}")
            with urllib.request.urlopen(m["url"]) as r, open(tmp, "wb") as f:
                total = int(r.headers.get("Content-Length") or 0)
                done = 0
                while True:
                    block = r.read(1 << 20)
                    if not block:
                        break
                    f.write(block)
                    done += len(block)
                    if total:
                        print(f"\r  {done * 100 // total:3d}%  {done >> 20} / {total >> 20} MiB", end="", flush=True)
            print()
            tmp.replace(file)
        digest = sha256_file(file)
        if lock.get("sha256") and lock["sha256"] != digest:
            die(f"downloaded file does NOT match models.lock\n  lock: {lock['sha256']}\n  file: {digest}\n"
                "Refusing to continue. Delete the file or update the lock deliberately (and review that change).")
        lock = {"name": m["name"], "file": m["file"], "url": m["url"], "sha256": digest,
                "size": file.stat().st_size, "locked_at": lock.get("locked_at") or _dt.datetime.now(_dt.timezone.utc).isoformat()}
        lock_path.write_text(json.dumps(lock, indent=2) + "\n")
        print(f"locked {m['name']}  sha256:{digest}")
    elif args.action == "verify":
        if not lock:
            die("models.lock missing - run 'aiw model fetch' first")
        if not file.exists():
            die(f"model file missing: {rel(file)}")
        digest = sha256_file(file)
        if digest != lock["sha256"]:
            die(f"SHA-256 mismatch for {rel(file)}\n  lock: {lock['sha256']}\n  file: {digest}")
        print(f"OK  {lock['name']}  sha256:{digest}")


def locked_model(cfg) -> dict:
    lock_path = ROOT / cfg["model"].get("lock", "models.lock")
    if not lock_path.exists():
        return {"name": cfg["model"]["name"], "sha256": None}
    return json.loads(lock_path.read_text())


# --------------------------------------------------------------------------- prompts
FM_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.S)


def load_prompt(cfg, prompt_id: str) -> tuple[dict, str, Path]:
    pdir = ROOT / cfg["paths"].get("prompts", "prompts")
    path = pdir / f"{prompt_id}.md"
    if not path.exists():
        die(f"prompt template not found: {rel(path)}")
    m = FM_RE.match(path.read_text(encoding="utf-8"))
    if not m:
        die(f"{rel(path)}: missing front-matter (--- ... ---)")
    meta: dict = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, _, val = line.partition(":")
        val = val.strip()
        if val.startswith("{") or val.startswith("["):
            meta[key.strip()] = json.loads(val)
        else:
            meta[key.strip()] = val
    for k in ("id", "version"):
        if k not in meta:
            die(f"{rel(path)}: front-matter needs '{k}'")
    return meta, m.group(2), path


def find_requirement(cfg, req_id: str) -> str:
    pattern = cfg["paths"].get("requirements_glob", "**/requirements/*.md")
    # list form:  "- REQ-X-001: text"      table form: "| REQ-X-001 | text | ..."
    rx_list = re.compile(r"^\s*[-*]?\s*\**\[?" + re.escape(req_id) + r"\]?\**\s*[:\-–]\s*(.+)$")
    rx_table = re.compile(r"^\s*\|\s*\**" + re.escape(req_id) + r"\**\s*\|\s*([^|]+)\|")
    for f in sorted(glob.glob(str(ROOT / pattern), recursive=True)):
        for line in Path(f).read_text(encoding="utf-8").splitlines():
            mm = rx_list.match(line) or rx_table.match(line)
            if mm:
                return mm.group(1).strip()
    die(f"requirement {req_id} not found in {pattern}")
    return ""


def render(template: str, values: dict) -> str:
    def repl(m):
        key = m.group(1).strip()
        if key not in values:
            die(f"template variable '{{{{{key}}}}}' has no value")
        return values[key]
    return re.sub(r"\{\{\s*([\w.]+)\s*\}\}", repl, template)


# --------------------------------------------------------------------------- inference
def base_url(cfg) -> str:
    """AIW_BASE_URL overrides the config (e.g. host.docker.internal from inside the dev container)."""
    return os.environ.get("AIW_BASE_URL", cfg["server"]["base_url"]).rstrip("/")


def engine_info(cfg) -> dict:
    eng = dict(cfg.get("engine", {}))
    base = base_url(cfg)
    root = base[:-3] if base.endswith("/v1") else base
    for url in (root + "/props", base + "/models"):
        try:
            with urllib.request.urlopen(url, timeout=5) as r:
                data = json.loads(r.read())
            if "build_info" in data:
                eng["server_build"] = data["build_info"]
            if "model_path" in data:
                eng["server_model_path"] = data["model_path"]
            if "data" in data and data["data"]:
                eng["server_model_id"] = data["data"][0].get("id")
        except Exception:
            pass
    eng["image"] = os.environ.get("AIW_ENGINE_IMAGE", eng.get("image", "unknown"))
    return eng


def chat(cfg, prompt: str, params: dict) -> str:
    base = base_url(cfg)
    body = {"model": cfg["model"]["name"], "messages": [{"role": "user", "content": prompt}], "stream": False}
    body.update(params)
    req = urllib.request.Request(base + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    key_env = cfg["server"].get("api_key_env")
    if key_env and os.environ.get(key_env):
        req.add_header("Authorization", "Bearer " + os.environ[key_env])
    try:
        with urllib.request.urlopen(req, timeout=float(cfg["server"].get("timeout_s", 600))) as r:
            data = json.loads(r.read())
    except urllib.error.URLError as e:
        die(f"inference server not reachable at {base}: {e}\n"
            "Start it (docker compose up -d) or use --backend offline for the archived lab outputs.")
    return data["choices"][0]["message"]["content"]


def offline_output(cfg, prompt_id: str, req_id: str) -> str:
    """Instructor-provided archived outputs for students without inference hardware."""
    d = ROOT / cfg["paths"].get("offline", "offline")
    f = d / f"{prompt_id}__{req_id}.out.md"
    if not f.exists():
        die(f"no offline output for {prompt_id} / {req_id} ({rel(f)})")
    return f.read_text(encoding="utf-8")


CODE_RE = re.compile(r"```[a-zA-Z0-9_+-]*\n(.*?)```", re.S)


def extract_code(text: str) -> str:
    blocks = CODE_RE.findall(text)
    return ("\n".join(blocks) if blocks else text).rstrip() + "\n"


# --------------------------------------------------------------------------- run
def generate(cfg, args, prompt_id: str, req_id: str | None, context: list[str], overrides: dict,
             out: str | None, log_dir: Path, quiet: bool = False, scaffold: str | None = None) -> dict:
    meta, template, ppath = load_prompt(cfg, prompt_id)
    values = {}
    if req_id:
        values["requirement.id"] = req_id
        values["requirement.text"] = find_requirement(cfg, req_id)
    ctx_hashes = {}
    ctx_text = []
    for c in context:
        p = ROOT / c
        if not p.exists():
            die(f"context file not found: {c}")
        data = p.read_text(encoding="utf-8")
        ctx_hashes[rel(p)] = "sha256:" + sha256_bytes(data.encode())
        ctx_text.append(f"/* ---- {rel(p)} ---- */\n{data}")
    values["context"] = "\n".join(ctx_text)
    values["header_file"] = values["context"]
    rules = ROOT / cfg["paths"].get("coding_rules", "prompts/coding-rules.md")
    values["coding_rules"] = rules.read_text(encoding="utf-8") if rules.exists() else "(none)"
    prompt = render(template, values)

    params = dict(meta.get("params", {}))
    params.update({k: v for k, v in overrides.items() if v is not None})

    model = locked_model(cfg)
    backend = getattr(args, "backend", "server")
    if backend == "server" and cfg["model"].get("require_lock", True):
        mfile = ROOT / cfg["model"]["file"]
        if not model.get("sha256"):
            die("no models.lock - run 'aiw model fetch' (refusing to use an unpinned model)")
        if mfile.exists() and getattr(args, "verify_model", False) and sha256_file(mfile) != model["sha256"]:
            die("model file does not match models.lock")

    engine = engine_info(cfg) if backend == "server" else {"name": "offline archive"}
    served = engine.get("server_model_path")
    if served and Path(served).name != Path(cfg["model"]["file"]).name:
        die(f"the server runs '{Path(served).name}', but the pinned model is '{Path(cfg['model']['file']).name}'")

    raw = offline_output(cfg, prompt_id, req_id or "none") if backend == "offline" else chat(cfg, prompt, params)

    rid = now_id()
    log_dir.mkdir(parents=True, exist_ok=True)
    out_file = log_dir / f"{rid}.out.md"
    out_file.write_bytes(raw.encode("utf-8"))  # byte-exact, no newline translation
    code = extract_code(raw)
    if scaffold:
        # fixed, human-written part of the file (includes, test doubles, setUp/tearDown)
        head = (ROOT / scaffold).read_text(encoding="utf-8").rstrip()
        code = head + "\n\n/* ---- AI-generated part (see AI-Log) ---- */\n" + code
    if out:
        op = ROOT / out
        op.parent.mkdir(parents=True, exist_ok=True)
        op.write_bytes(code.encode("utf-8"))

    record = {
        "aiw_version": VERSION,
        "id": rid,
        "timestamp": _dt.datetime.now(_dt.timezone.utc).isoformat(),
        "user": os.environ.get("GIT_AUTHOR_NAME") or git("config", "user.name", check=False) or os.environ.get("USER", "unknown"),
        "repo_commit": git("rev-parse", "--short", "HEAD", check=False) or None,
        "repo_dirty": bool(git("status", "--porcelain", check=False)),
        "task": req_id,
        "prompt_id": f"{meta['id']}@{meta['version']}",
        "prompt_file": rel(ppath),
        "prompt_sha256": sha256_bytes(prompt.encode()),
        "context_files": ctx_hashes,
        "model": model.get("name"),
        "model_sha256": model.get("sha256"),
        "backend": backend,
        "engine": engine,
        "params": params,
        "output_file": rel(out_file),
        "output_sha256": sha256_bytes(raw.encode()),
        "artefact": {"path": out, "sha256": sha256_bytes(code.encode())} if out else None,
        "hardware": f"{platform.system()} {platform.machine()} / {os.environ.get('AIW_ACCELERATOR', 'unspecified accelerator')}",
    }
    (log_dir / f"{rid}.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    if not quiet:
        print(f"audit record: {rel(log_dir / (rid + '.json'))}")
        if out:
            print(f"artefact:     {out}  (review it before committing!)")
        print("\nAdd these trailers to the commit message:\n")
        print("AI-Assisted: yes")
        print(f"AI-Model: {record['model']} (sha256:{(record['model_sha256'] or 'unpinned')[:12]})")
        print(f"AI-Prompt: {record['prompt_id']}")
        print(f"AI-Log: {rel(log_dir / (rid + '.json'))}")
    return record


def overrides_from(args) -> dict:
    return {"temperature": args.temperature, "seed": args.seed, "max_tokens": args.max_tokens}


def cmd_run(args, cfg) -> None:
    generate(cfg, args, args.prompt, args.req, args.context, overrides_from(args), args.out,
             ROOT / cfg["paths"].get("log", "ai-log"), scaffold=args.scaffold)


def cmd_repeat(args, cfg) -> None:
    log_dir = ROOT / cfg["paths"].get("log", "ai-log") / "experiments"
    hashes = []
    for i in range(args.n):
        r = generate(cfg, args, args.prompt, args.req, args.context, overrides_from(args), None, log_dir, quiet=True)
        hashes.append(r["output_sha256"])
        print(f"run {i + 1}/{args.n}: {r['output_sha256'][:16]}  ({r['output_file']})")
    distinct = len(set(hashes))
    most = max(hashes.count(h) for h in set(hashes))
    print(f"\ntemperature={args.temperature}  runs={args.n}  distinct outputs={distinct}  identical to mode={most}/{args.n}")


# --------------------------------------------------------------------------- eval harness
def cmd_eval(args, cfg) -> None:
    tasks = sorted(Path(ROOT / args.tasks).glob("*/task.toml"))
    if not tasks:
        die(f"no tasks found in {args.tasks}/*/task.toml")
    log_dir = ROOT / cfg["paths"].get("log", "ai-log") / "eval"
    rows = []
    for t in tasks:
        with open(t, "rb") as f:
            task = tomllib.load(f)
        out = task["output"]
        op = ROOT / out
        backup = op.read_bytes() if op.exists() else None
        results, hashes = [], []
        try:
            for i in range(args.runs):
                r = generate(cfg, args, task["prompt"], task.get("requirement"), task.get("context", []),
                             task.get("params", {}), out, log_dir, quiet=True, scaffold=task.get("scaffold"))
                hashes.append(r["output_sha256"])
                ok = True
                for oracle in task["oracles"]:
                    res = subprocess.run(oracle, shell=True, cwd=ROOT, capture_output=True, text=True)
                    if res.returncode != 0:
                        ok = False
                        break
                results.append(ok)
                print(f"{t.parent.name}  run {i + 1}: {'PASS' if ok else 'FAIL'}")
        finally:
            if backup is None:
                op.unlink(missing_ok=True)
            else:
                op.write_bytes(backup)
        stab = max(hashes.count(h) for h in set(hashes)) / len(hashes)
        rows.append((t.parent.name, task.get("requirement", "-"), sum(results), len(results), stab))

    model = locked_model(cfg)
    lines = [f"# Evaluation report", "",
             f"- date: {_dt.datetime.now(_dt.timezone.utc).isoformat()}",
             f"- model: {model.get('name')} (sha256:{model.get('sha256')})",
             f"- aiw: {VERSION}, backend: {args.backend}, runs per task: {args.runs}", "",
             "| Task | Requirement | pass@1 | Stability |", "|---|---|---|---|"]
    tp = tn = 0
    for name, req, p, n, stab in rows:
        lines.append(f"| {name} | {req} | {p}/{n} ({p / n:.0%}) | {stab:.0%} |")
        tp, tn = tp + p, tn + n
    lines += ["", f"**Overall pass@1: {tp}/{tn} ({tp / tn:.0%})**", ""]
    Path(ROOT / args.report).parent.mkdir(parents=True, exist_ok=True)
    Path(ROOT / args.report).write_text("\n".join(lines), encoding="utf-8")
    print(f"\nreport written to {args.report}")


# --------------------------------------------------------------------------- provenance verify
TRAILER_RE = re.compile(r"^(AI-[A-Za-z]+):\s*(.+)$", re.M)


def check_record(rec_path: str, at: str | None = None) -> list[str]:
    errs = []
    def read_bytes(path) -> bytes:
        # byte-exact: archived outputs are hashed as written (see .gitattributes: ai-log/** -text)
        if not path:
            return b""
        if at:
            res = subprocess.run(["git", "show", f"{at}:{path}"], cwd=ROOT, capture_output=True)
            return res.stdout if res.returncode == 0 else b""
        p = ROOT / path
        return p.read_bytes() if p.exists() else b""
    txt = read_bytes(rec_path).decode("utf-8", errors="replace")
    if not txt:
        return [f"audit record {rec_path} not found"]
    try:
        rec = json.loads(txt)
    except json.JSONDecodeError:
        return [f"audit record {rec_path} is not valid JSON"]
    for k in ("prompt_id", "prompt_sha256", "model", "output_file", "output_sha256", "params"):
        if k not in rec:
            errs.append(f"{rec_path}: missing field '{k}'")
    if rec.get("backend") == "server" and not rec.get("model_sha256"):
        errs.append(f"{rec_path}: model not pinned (no model_sha256)")
    out = read_bytes(rec.get("output_file", ""))
    if not out:
        errs.append(f"{rec_path}: archived output {rec.get('output_file')} missing")
    elif sha256_bytes(out) != rec.get("output_sha256"):
        errs.append(f"{rec_path}: archived output hash mismatch (tampered or re-encoded)")
    return errs


EXTERNAL_FIELDS = ("Tool", "Model", "Task", "Accepted", "Changed", "Checked")


def external_fields(text: str) -> dict:
    """'- Field: text' lines of an external AI record; a field may continue on indented lines."""
    fields, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"- (\w+):\s*(.*)$", line)
        if m:
            cur = m.group(1)
            fields.setdefault(cur, m.group(2).strip())
        elif cur and line.startswith((" ", "\t")) and line.strip():
            fields[cur] = f"{fields[cur]} {line.strip()}".strip()
        else:
            cur = None
    return fields


def check_external(rec_path: str, at: str, tool: str | None = None) -> list[str]:
    """Record of an external AI tool (written by the student): it exists and every field is filled in."""
    res = subprocess.run(["git", "show", f"{at}:{rec_path}"], cwd=ROOT, capture_output=True)
    if res.returncode != 0:
        return [f"external AI record {rec_path} not found"]
    fields = external_fields(res.stdout.decode("utf-8", errors="replace"))
    errs = [f"{rec_path}: '{k}' is empty or missing" for k in EXTERNAL_FIELDS if not fields.get(k)]
    if tool and fields.get("Tool") and tool.lower() != fields["Tool"].lower():
        errs.append(f"{rec_path}: Tool is '{fields['Tool']}', but the commit says AI-Tool '{tool}'")
    return errs


def load_record(rec_path: str, at: str) -> dict | None:
    res = subprocess.run(["git", "show", f"{at}:{rec_path}"], cwd=ROOT, capture_output=True)
    try:
        return json.loads(res.stdout.decode("utf-8", errors="replace")) if res.returncode == 0 else None
    except json.JSONDecodeError:
        return None


def cmd_verify(args, cfg) -> None:
    shas = git("rev-list", "--no-merges", args.range).split()
    errors, ai_commits, referenced = [], 0, set()
    external_ok = cfg.get("policy", {}).get("external_tools", False)
    external_commits, external_logs = 0, set()
    for sha in shas:
        msg = git("log", "-1", "--format=%B", sha)
        tr = {k: v.strip() for k, v in TRAILER_RE.findall(msg)}
        subject = msg.splitlines()[0] if msg else ""
        if tr.get("AI-Assisted", "").lower() in ("yes", "true"):
            ai_commits += 1
            logs = [x for x in re.split(r"[,\s]+", tr.get("AI-Log", "")) if x]
            if "AI-Tool" in tr or any(x.endswith(".md") for x in logs):
                # external tool (Claude Code, Copilot, ...): declared by the student, not replayable
                external_commits += 1
                if not external_ok:
                    errors.append(f"{sha[:8]} '{subject}': external AI tools are not allowed in this repository, use aiw")
                for k in ("AI-Tool", "AI-Model", "AI-Log"):
                    if k not in tr:
                        errors.append(f"{sha[:8]} '{subject}': missing trailer {k}")
                for log in logs:
                    if log.endswith(".json"):
                        errors.append(f"{sha[:8]} '{subject}': aiw and an external tool in one commit - use separate commits")
                    else:
                        external_logs.add(log)
                        errors += [f"{sha[:8]}: {e}" for e in check_external(log, sha, tr.get("AI-Tool"))]
                continue
            for k in ("AI-Model", "AI-Prompt", "AI-Log"):
                if k not in tr:
                    errors.append(f"{sha[:8]} '{subject}': missing trailer {k}")
            recs = []
            for log in logs:
                referenced.add(log)
                errors += [f"{sha[:8]}: {e}" for e in check_record(log, at=sha)]
                rec = load_record(log, at=sha)
                if rec:
                    recs.append(rec)
            # the trailers must describe the recorded generation(s), not just be present
            if recs and "AI-Prompt" in tr and tr["AI-Prompt"] not in {r.get("prompt_id") for r in recs}:
                errors.append(f"{sha[:8]} '{subject}': AI-Prompt '{tr['AI-Prompt']}' does not match the audit record(s)")
            if recs and "AI-Model" in tr and not any(tr["AI-Model"].split(" (")[0] == r.get("model") for r in recs):
                errors.append(f"{sha[:8]} '{subject}': AI-Model '{tr['AI-Model']}' does not match the audit record(s)")
        elif args.strict and "AI-Assisted" not in tr:
            errors.append(f"{sha[:8]} '{subject}': missing 'AI-Assisted: yes|no' trailer (strict mode)")
    # evidence must still be intact at HEAD (catches later edits of archived outputs)
    for log in sorted(referenced):
        errors += [f"HEAD: {e}" for e in check_record(log, at="HEAD")]
    for log in sorted(external_logs):
        errors += [f"HEAD: {e}" for e in check_external(log, "HEAD")]
    detail = f" ({ai_commits - external_commits} aiw, {external_commits} external)" if external_commits else ""
    print(f"checked {len(shas)} commits, {ai_commits} AI-assisted{detail}")
    if errors:
        print("\n".join("  FAIL " + e for e in errors))
        sys.exit(1)
    print("provenance OK")


# --------------------------------------------------------------------------- replay
def cmd_replay(args, cfg) -> None:
    log_dir = ROOT / cfg["paths"].get("log", "ai-log")
    recs = sorted(p for p in log_dir.glob("*.json"))
    if not recs:
        print("no audit records")
        return
    bad = 0
    for p in recs:
        errs = check_record(rel(p))
        bad += bool(errs)
        for e in errs:
            print("  FAIL " + e)
    print(f"L2 replay: {len(recs) - bad}/{len(recs)} records verified (archived outputs intact)")
    if args.regenerate:
        sample = random.Random(0).sample(recs, min(args.sample, len(recs)))
        same = 0
        for p in sample:
            rec = json.loads(p.read_text())
            meta, template, _ = load_prompt(cfg, rec["prompt_id"].split("@")[0])
            if f"{meta['id']}@{meta['version']}" != rec["prompt_id"]:
                print(f"  SKIP {p.name}: prompt version changed since recording")
                continue
            ns = argparse.Namespace(backend="server", verify_model=False)
            r = generate(cfg, ns, meta["id"], rec.get("task"), list(rec.get("context_files", {}).keys()),
                         rec.get("params", {}), None, log_dir / "regenerate", quiet=True)
            ident = r["output_sha256"] == rec["output_sha256"]
            same += ident
            print(f"  {'SAME' if ident else 'DIFF'} {p.name}")
        print(f"L3 regenerate: {same}/{len(sample)} bit-identical")
    if bad:
        sys.exit(1)


# --------------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser(prog="aiw", description=__doc__.split("\n")[0])
    ap.add_argument("--version", action="version", version=VERSION)
    sub = ap.add_subparsers(dest="cmd", required=True)

    m = sub.add_parser("model", help="fetch / verify the pinned model")
    m.add_argument("action", choices=["fetch", "verify"])
    m.add_argument("--force", action="store_true")

    def gen_opts(p):
        p.add_argument("prompt", help="prompt template id (file name in prompts/)")
        p.add_argument("--req", help="requirement ID, e.g. REQ-LED-003")
        p.add_argument("--context", nargs="*", default=[], help="context files given to the model")
        p.add_argument("--temperature", type=float)
        p.add_argument("--seed", type=int)
        p.add_argument("--max-tokens", type=int)
        p.add_argument("--backend", choices=["server", "offline"], default="server")
        p.add_argument("--verify-model", action="store_true", help="re-hash the model file before the call")

    r = sub.add_parser("run", help="one logged generation")
    gen_opts(r)
    r.add_argument("--out", help="write extracted code to this file")
    r.add_argument("--scaffold", help="fixed file content placed before the generated code")

    rp = sub.add_parser("repeat", help="determinism experiment")
    gen_opts(rp)
    rp.add_argument("-n", type=int, default=5)

    e = sub.add_parser("eval", help="evaluation harness")
    e.add_argument("--tasks", default="eval/tasks")
    e.add_argument("--runs", type=int, default=3)
    e.add_argument("--report", default="eval/report.md")
    e.add_argument("--backend", choices=["server", "offline"], default="server")
    e.add_argument("--verify-model", action="store_true")

    v = sub.add_parser("verify", help="check provenance of commits")
    v.add_argument("--range", default="origin/main..HEAD")
    v.add_argument("--strict", action="store_true", help="require an AI-Assisted trailer on every commit")

    rl = sub.add_parser("replay", help="verify archived outputs (L2), optionally regenerate (L3)")
    rl.add_argument("--regenerate", action="store_true")
    rl.add_argument("--sample", type=int, default=10)

    args = ap.parse_args()
    cfg = load_config()
    {"model": cmd_model, "run": cmd_run, "repeat": cmd_repeat, "eval": cmd_eval,
     "verify": cmd_verify, "replay": cmd_replay}[args.cmd](args, cfg)


if __name__ == "__main__":
    main()
