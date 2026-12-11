"""
tune_llmQ4.py -- tune Qwen4-35B-A3B on the 8 GB card for the LARGEST context that stays close to today's speed (the earlier -ncmoe sweep is kept
as tune_llmQ4.py.bak). Standard library only.

What it does, in order
  1. FLAGS at the baseline context (16384), one change at a time against the baseline (which is run twice, so the noise between runs is known):
       KV-cache quantization  q8_0 (baseline) | q4_0 | K q8_0 + V q4_0 | iq4_nl
       other flags            threads 8/16 | -ub 1024 | -ub 2048 -b 4096 | multi-token-prediction speculative decoding (--spec-type draft-mtp) |
                              --fit-target 512 | --poll 100 --prio 2
     A change counts as a gain only if it beats the baseline by more than the noise (at least NOISE_FLOOR) on one measure without losing on another.
  2. COMBO: every gaining flag together, run once; if it is worse than the baseline on anything, the best single gain (or none) is used instead.
  3. CONTEXT SWEEP with that combination, once with KV q8_0 and once with the leanest KV type that kept quality: CTX_STEPS, each started with the
     context pinned (-fitc), so --fit cannot quietly shrink it; the context the server really got is read back from /props. A context PASSES when it loads
     at the size asked, VRAM stays under the cap, the hidden needle is found, generation is at least GEN_RATIO_MIN of the baseline on the short and the
     long prompt and prompt speed at least PP_RATIO_MIN. The sweep stops at the first failure.
  4. MAXIMUM: the model's trained context (from its own log), whatever the rule says, with a 4096-token prompt and then a deep prompt of DEEP_FILL tokens;
     the slowdown against the baseline is reported.
  Every run hides "the access code of the archive room is NNNN" in the middle of a long prompt and asks for it, so a quantization that breaks long-context
  recall cannot pass on speed alone. The baseline is "how it runs now": KV q8_0, --fit on, 16384.

    python tune_llmQ4.py                       # everything (about an hour)
    python tune_llmQ4.py --only 65536 [--kv q4_0] [--variant mtp]   # one run
    python tune_llmQ4.py --serve [--ctx N] [--port 8080]            # start the best configuration detached and wait until it is ready
Writes tune_llmQ4_results.json, tune_llmQ4_best.json and tune_llmQ4_logs/ next to this file.
"""
import argparse
import glob
import json
import os
import random
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERVER_EXE = r"C:\Users\bartl\models\llama-server\llama-server.exe"
MODEL_GLOB = r"C:\Users\bartl\models\gguf\Qwen4-35B-A3B*.gguf"
HOST, SWEEP_PORT, SERVE_PORT = "127.0.0.1", 8089, 8080
BASE_CTX = 16384
CTX_STEPS = [16384, 32768, 65536, 131072, 262144]
KV_CHOICES = {
    "q8_0": ["-ctk", "q8_0", "-ctv", "q8_0"],           # the baseline (the designer's first script)
    "q4_0": ["-ctk", "q4_0", "-ctv", "q4_0"],
    "k8_v4": ["-ctk", "q8_0", "-ctv", "q4_0"],
    "iq4_nl": ["-ctk", "iq4_nl", "-ctv", "iq4_nl"],
}
LEAN_ORDER = ["q4_0", "iq4_nl", "k8_v4"]                 # preference when more than one keeps quality: the smallest cache first
FLAG_VARIANTS = {
    "threads8_16": ["-t", "8", "-tb", "16"],
    "ub1024": ["-ub", "1024"],
    "ub2048": ["-ub", "2048", "-b", "4096"],
    "mtp": ["--spec-type", "draft-mtp"],
    "fitt512": ["-fitt", "512"],
    "poll_prio": ["--poll", "100", "--prio", "2", "--prio-batch", "2"],
}
NOISE_FLOOR = 0.03       # a difference under 3 percent is never called a gain
GEN_RATIO_MIN = 0.85     # guess: "not too much slower than it runs now"
PP_RATIO_MIN = 0.70      # guess
VRAM_MARGIN_GB = 0.20    # allowed above the baseline's own video memory (it sits at about 7.6 GB with --fit's default 1 GiB margin)
VRAM_CAP_GB = 7.90       # never above this (the card has 8.0 GiB; the designer's first script stopped at 7.45)
CHARS_PER_TOKEN = 5.0    # measured 2026-12-10: the filler below gives about 5 characters a token (16384 characters were 3289 tokens); the server reports the real count
FILL_TOKENS = 4096
DEEP_FILL = 32768
STRESS_CAP = 32768
MAX_TOKENS_SHORT = 150
MAX_TOKENS_SUMMARY = 100
START_TIMEOUT = 360
RESULTS = HERE / "tune_llmQ4_results.json"
BEST = HERE / "tune_llmQ4_best.json"
LOGDIR = HERE / "tune_llmQ4_logs"

SHORT_PROMPT = ("Explain the architecture of Mixture-of-Experts (MoE) language models, specifically how router networks, active parameters, and "
                "KV cache offloading affect memory bandwidth and token generation speed on consumer GPUs.")
PARA = ("The cloth simulation pins the top edge, sews the two side seams with springs of limited force, and settles for fifty frames; the shell "
        "garment is then offset from the body by a fixed clearance, cut by designed curves, and exported with weights transferred from the nearest "
        "body vertices. Each stage reports numbers and pictures, and a stage that fails its check stops the run so the fault is read before the next "
        "step. ")
NEEDLE_Q = "\n\nWhat is the access code of the archive room? Answer with the number only."
SUMMARY_Q = "\n\nNow write a summary of the text above in about 80 words."


def find_model():
    found = sorted(glob.glob(MODEL_GLOB))
    if not found:
        sys.exit(f"no model matches {MODEL_GLOB}")
    return found[0]


def server_cmd(model, ctx, port, kv="q8_0", extra=()):
    return [SERVER_EXE, "-m", model, "--host", HOST, "--port", str(port), "-c", str(ctx), "-ngl", "999", "-fa", "on",
            *KV_CHOICES[kv], "--parallel", "1", "--load-mode", "mmap", "--lazy-mode", "on", "-ot", "per_layer_token_embd=CPU",
            "--fit", "on", "-fitc", str(ctx), *extra]


def vram_gb():
    try:
        out = subprocess.check_output(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], encoding="utf-8", stderr=subprocess.DEVNULL)
        return round(float(out.strip().splitlines()[0]) / 1024.0, 2)
    except Exception:
        return None


def process_ram_gb(pid):
    try:
        out = subprocess.check_output(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"], encoding="utf-8", stderr=subprocess.DEVNULL)
        m = re.search(r'"([\d,]+)\s*K"', out)
        return round(float(m.group(1).replace(",", "")) / (1024.0 * 1024.0), 2) if m else None
    except Exception:
        return None


def http_json(url, timeout=5):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode())


def wait_ready(proc, port, timeout=START_TIMEOUT):
    start = time.time()
    while time.time() - start < timeout:
        if proc.poll() is not None:
            return False, "server exited early (see its log)"
        try:
            if http_json(f"http://{HOST}:{port}/health", 3).get("status") == "ok":
                return True, f"ready in {time.time() - start:.0f} s"
        except Exception:
            pass
        time.sleep(2.0)
    return False, "timed out waiting for the server"


def actual_ctx(port, errlog):
    try:
        props = http_json(f"http://{HOST}:{port}/props", 5)
        n = props.get("default_generation_settings", {}).get("n_ctx")
        if n:
            return int(n)
    except Exception:
        pass
    m = re.findall(r"n_ctx_slot\s*=\s*(\d+)", errlog.read_text(encoding="utf-8", errors="replace"))
    return int(m[-1]) if m else None


def chat(port, prompt, max_tokens, cache=False, timeout=None):
    timeout = timeout or (600 + len(prompt) / CHARS_PER_TOKEN / 25)          # seconds: a prompt is expected at 25 tokens/s or better, else the request is abandoned
    body = json.dumps({"messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens, "temperature": 0.0, "stream": False,
                       "cache_prompt": cache, "chat_template_kwargs": {"enable_thinking": False}}).encode()
    req = urllib.request.Request(f"http://{HOST}:{port}/v1/chat/completions", body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def fill_text(tokens, code, depth=0.5):
    """About `tokens` tokens of technical filler with the needle sentence hidden at `depth` (a fraction of the way in)."""
    chars = int(tokens * CHARS_PER_TOKEN)
    body = (PARA * (chars // len(PARA) + 1))[:chars]
    cut = body.find(". ", int(len(body) * depth)) + 2
    return body[:cut] + f"Note for the record: the access code of the archive room is {code}. " + body[cut:]


def tm(resp):
    t = resp.get("timings", {})
    out = dict(prompt_n=t.get("prompt_n"), pp=round(float(t.get("prompt_per_second", 0.0)), 1), gen_n=t.get("predicted_n"),
               gen=round(float(t.get("predicted_per_second", 0.0)), 2))
    if t.get("draft_n"):
        out["draft_n"], out["draft_accepted"] = t.get("draft_n"), t.get("draft_n_accepted")
    return out


def measure(label, ctx, model, port, kv, extra, fill, log, depth=0.5):
    LOGDIR.mkdir(exist_ok=True)
    errlog = LOGDIR / f"{re.sub(r'[^A-Za-z0-9_.-]', '_', label)}_{ctx}.err.log"
    cmd = server_cmd(model, ctx, port, kv, extra)
    code = str(random.Random(f"{label}{ctx}{fill}").randint(1000, 9999))
    res = dict(label=label, ctx=ctx, kv=kv, extra=list(extra), fill=fill, loaded=False)
    with open(errlog, "w", encoding="utf-8") as ef:
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=ef, text=True)
        try:
            ok, msg = wait_ready(proc, port)
            if not ok:
                tail = errlog.read_text(encoding="utf-8", errors="replace")[-300:].strip().replace("\n", " | ")
                res["note"] = f"{msg} {tail}"
                log(f"    [!] {res['note']}")
                return res
            res["start"], res["actual_ctx"] = msg, actual_ctx(port, errlog)
            m = re.search(r"n_ctx_train\s*=\s*(\d+)", errlog.read_text(encoding="utf-8", errors="replace"))
            res["n_ctx_train"] = int(m.group(1)) if m else None
            chat(port, "Hi", 8)                                                                      # warm-up
            res["short"] = tm(chat(port, SHORT_PROMPT, MAX_TOKENS_SHORT))
            text = fill_text(fill, code, depth)
            r1 = chat(port, text + NEEDLE_Q, 16, cache=False)                                       # prompt speed and the needle
            res["long"] = tm(r1)
            ans = (r1["choices"][0]["message"].get("content") or "").strip()
            res["needle_answer"], res["needle_ok"] = ans[:40], code in ans
            r2 = chat(port, text + SUMMARY_Q, MAX_TOKENS_SUMMARY, cache=True)                      # generation speed with the context in use
            res["long_gen"] = tm(r2)["gen"]
            res["vram_gb"], res["ram_gb"] = vram_gb(), process_ram_gb(proc.pid)
            res["loaded"] = True
            log(f"    -> short gen {res['short']['gen']} | {res['long']['prompt_n']} tok prompt at {res['long']['pp']} tok/s, gen {res['long_gen']} | "
                f"needle {'ok' if res['needle_ok'] else 'MISSED (' + res['needle_answer'] + ')'} | ctx {res['actual_ctx']} | VRAM {res['vram_gb']} GB | RAM {res['ram_gb']} GB"
                + (f" | draft accepted {res['short'].get('draft_accepted')}/{res['short'].get('draft_n')}" if res['short'].get('draft_n') else ""))
            return res
        except Exception as e:                                                                        # noqa: BLE001
            res["note"] = f"error during inference: {e}"
            log(f"    [!] {res['note']}")
            return res
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=20)
            except subprocess.TimeoutExpired:
                proc.kill()
            time.sleep(3.0)


def rel(r, base):
    return dict(short=r["short"]["gen"] / base["short"]["gen"], pp=r["long"]["pp"] / base["long"]["pp"], long=r["long_gen"] / base["long_gen"])


def gain_or_loss(r, base, th):
    """'gain' if one measure is above the baseline by more than th and none below it by more than th; 'loss' if any is below by more than th; else 'same'."""
    if not r.get("loaded") or not r.get("needle_ok"):
        return "fail"
    x = rel(r, base)
    if min(x.values()) < 1 - th:
        return "loss"
    return "gain" if max(x.values()) > 1 + th else "same"


def passes(r, ref, vram_cap):
    if not r.get("loaded"):
        return False, "did not load"
    why = []
    if r.get("actual_ctx") and r["actual_ctx"] < r["ctx"]:
        why.append(f"the server gave only {r['actual_ctx']}")
    if not r.get("needle_ok"):
        why.append("needle missed")
    if r["vram_gb"] is not None and r["vram_gb"] > vram_cap:
        why.append(f"VRAM {r['vram_gb']} > {vram_cap}")
    x = rel(r, ref)
    if x["short"] < GEN_RATIO_MIN:
        why.append(f"short gen x{x['short']:.2f}")
    if x["long"] < GEN_RATIO_MIN:
        why.append(f"long gen x{x['long']:.2f}")
    if x["pp"] < PP_RATIO_MIN:
        why.append(f"prompt speed x{x['pp']:.2f}")
    return (not why), "; ".join(why) or "ok"


def row(r):
    if not r.get("loaded"):
        return f"  {r['label']:<22}{r['ctx']:>8}  did not load: {r.get('note', '')[:60]}"
    return (f"  {r['label']:<22}{r['ctx']:>8} {r['short']['gen']:>9} {r['long']['pp']:>9} {r['long_gen']:>9} {r['vram_gb']!s:>8} {r['ram_gb']!s:>7}"
            f"  needle {'ok' if r.get('needle_ok') else 'MISSED'}")


def sweep_context(tag, model, ref, kv, extra, vram_cap, log):
    out, best = [], None
    for ctx in CTX_STEPS:
        if ctx == BASE_CTX and kv == "q8_0" and not extra:
            continue
        log(f"\n[*] {tag}: context {ctx}, KV {kv} ...")
        r = measure(f"{tag}", ctx, model, SWEEP_PORT, kv, extra, FILL_TOKENS, log)
        ok, why = passes(r, ref, vram_cap)
        r["verdict"] = "pass" if ok else f"FAIL: {why}"
        log(f"    verdict: {r['verdict']}" + (f"  (x{rel(r, ref)['short']:.2f} short gen, x{rel(r, ref)['long']:.2f} long gen, x{rel(r, ref)['pp']:.2f} prompt speed)" if r.get("loaded") else ""))
        out.append(r)
        if not ok:
            break
        best = r
    return out, best


def measure_max(model, train, ref, kv, extra, log):
    out = dict(trained=train, kv=kv, tried=[])
    for div in (1, 2, 4):
        ctx = (train // div) // 1024 * 1024
        log(f"\n[*] MAXIMUM context attempt: {ctx} (trained maximum {train}{'' if div == 1 else f' / {div}'}), KV {kv} ...")
        r = measure("max", ctx, model, SWEEP_PORT, kv, extra, FILL_TOKENS, log)
        out["tried"].append(dict(ctx=ctx, loaded=r.get("loaded"), actual_ctx=r.get("actual_ctx"), note=r.get("note")))
        if r.get("loaded") and (r.get("actual_ctx") or ctx) >= ctx:
            out["result"], out["ratios"] = r, {k: round(v, 3) for k, v in rel(r, ref).items()}
            log(f"    slowdown against the baseline: short gen x{out['ratios']['short']}, long gen x{out['ratios']['long']}, prompt speed x{out['ratios']['pp']}")
            log(f"\n[*] DEEP prompt at {ctx}: about {DEEP_FILL} tokens ...")
            d = measure("max_deep", ctx, model, SWEEP_PORT, kv, extra, DEEP_FILL, log)
            if d.get("loaded"):
                out["deep"] = dict(prompt_n=d["long"]["prompt_n"], pp=d["long"]["pp"], gen=d["long_gen"], needle_ok=d["needle_ok"], vram_gb=d["vram_gb"],
                                   ratios={k: round(v, 3) for k, v in rel(d, ref).items()})
                if d["long"].get("pp"):
                    out["minutes_to_fill_whole_context_at_that_prompt_speed"] = round(ctx / d["long"]["pp"] / 60.0, 1)
            break
    return out


def tune(only=None, kv_only=None, variant_only=None, log=print):
    model = find_model()
    log(f"=== Qwen4 flag, context and speed tuner | model {Path(model).name} | baseline: KV q8_0, --fit on, context {BASE_CTX} ===")
    log(f"limits: VRAM <= baseline + {VRAM_MARGIN_GB} GB (cap {VRAM_CAP_GB}); generation >= {GEN_RATIO_MIN} and prompt speed >= {PP_RATIO_MIN} of the baseline; "
        f"a gain must beat the noise (at least {NOISE_FLOOR:.0%}); long prompt about {FILL_TOKENS} tokens, deep {DEEP_FILL}")
    if only:
        r = measure(f"only_{kv_only or 'q8_0'}_{variant_only or 'base'}", only, model, SWEEP_PORT, kv_only or "q8_0",
                    FLAG_VARIANTS.get(variant_only, []), FILL_TOKENS, log)
        print(row(r))
        return
    results = dict(model=model, phase1=[], phase2={}, maximum=None)
    # ---- phase 1: flags at the baseline context
    log("\n##### PHASE 1: flags at the baseline context #####")
    log("\n[*] baseline (first run) ...")
    base = measure("base", BASE_CTX, model, SWEEP_PORT, "q8_0", [], FILL_TOKENS, log)
    if not base.get("loaded"):
        log("the baseline did not load: stop")
        RESULTS.write_text(json.dumps(dict(results, phase1=[base]), indent=1), encoding="utf-8")
        return
    log("\n[*] baseline (second run, to see the noise) ...")
    base2 = measure("base_again", BASE_CTX, model, SWEEP_PORT, "q8_0", [], FILL_TOKENS, log)
    x2 = rel(base2, base) if base2.get("loaded") else dict(short=1, pp=1, long=1)
    noise = max(abs(1 - v) for v in x2.values())
    th = max(NOISE_FLOOR, 2 * noise)
    log(f"    noise between the two baseline runs: {noise:.1%}; a gain or loss has to exceed {th:.1%}")
    ref = base
    vram_cap = min(VRAM_CAP_GB, (base["vram_gb"] or VRAM_CAP_GB) + VRAM_MARGIN_GB)
    runs = [base, base2]
    verdicts = {}
    for kv in ("q4_0", "k8_v4", "iq4_nl"):
        log(f"\n[*] KV {kv} ...")
        r = measure(f"kv_{kv}", BASE_CTX, model, SWEEP_PORT, kv, [], FILL_TOKENS, log)
        runs.append(r)
        verdicts[f"kv_{kv}"] = gain_or_loss(r, ref, th)
        log(f"    {verdicts[f'kv_{kv}']}")
    for name, extra in FLAG_VARIANTS.items():
        log(f"\n[*] {name}: {' '.join(extra)} ...")
        r = measure(name, BASE_CTX, model, SWEEP_PORT, "q8_0", extra, FILL_TOKENS, log)
        runs.append(r)
        verdicts[name] = gain_or_loss(r, ref, th)
        log(f"    {verdicts[name]}")
    results["phase1"], results["noise"], results["threshold"], results["verdicts"] = runs, noise, th, verdicts
    gains = [n for n in FLAG_VARIANTS if verdicts.get(n) == "gain"]
    lean = next((k for k in LEAN_ORDER if verdicts.get(f"kv_{k}") in ("gain", "same")), None)
    log(f"\nflags that gained: {gains or 'none'}; leanest KV type that kept quality and speed: {lean or 'none'}")
    if "ub1024" in gains and "ub2048" in gains:
        gains.remove("ub1024")  # same flag, two sizes: keep the larger, never pass -ub twice
    combo_extra = [a for n in gains for a in FLAG_VARIANTS[n]]
    if len(gains) > 1:
        log("\n[*] COMBO of every gaining flag ...")
        c = measure("combo", BASE_CTX, model, SWEEP_PORT, "q8_0", combo_extra, FILL_TOKENS, log)
        runs.append(c)
        v = gain_or_loss(c, ref, th)
        log(f"    {v}")
        if v not in ("gain",):
            single = max((r for r in runs if r["label"] in gains and r.get("loaded")), key=lambda r: rel(r, ref)["short"], default=None)
            gains = [single["label"]] if single else []
            combo_extra = [a for n in gains for a in FLAG_VARIANTS[n]]
            log(f"    the combination did not beat the singles: using {gains or 'no extra flags'}")
    results["chosen_flags"], results["chosen_extra"], results["lean_kv"] = gains, combo_extra, lean
    # ---- phase 2: context sweeps
    log("\n##### PHASE 2: context sweeps #####")
    best_overall = None
    for kv in ["q8_0"] + ([lean] if lean else []):
        sw, best = sweep_context(f"ctx_{kv}", model, ref, kv, combo_extra, vram_cap, log)
        results["phase2"][kv] = sw
        if best and (best_overall is None or best["ctx"] > best_overall["ctx"]):
            best_overall = best
    if best_overall is None:
        best_overall = dict(ctx=BASE_CTX, kv="q8_0", extra=combo_extra, short=ref["short"], long=ref["long"], long_gen=ref["long_gen"])
    # ---- phase 3: the model's maximum context
    train = ref.get("n_ctx_train") or next((r.get("n_ctx_train") for r in runs if r.get("n_ctx_train")), None)
    log(f"\n##### PHASE 3: the model's maximum context (trained: {train}) #####")
    if train:
        results["maximum"] = measure_max(model, train, ref, best_overall["kv"], combo_extra, log)
    # ---- report
    print("\n" + "=" * 104)
    print(f"  {'run':<22}{'context':>8} {'short gen':>9} {'pp tok/s':>9} {'long gen':>9} {'VRAM GB':>8} {'RAM GB':>7}  quality")
    for r in runs:
        print(row(r))
    for kv, sw in results["phase2"].items():
        for r in sw:
            print(row(r) + f"   {r.get('verdict', '')}")
    print("=" * 104)
    mx = results["maximum"]
    if mx and mx.get("result"):
        rr = mx["result"]
        print(f"MAXIMUM context that loads: {rr['ctx']} (trained {mx['trained']}), KV {mx['kv']}: short gen x{mx['ratios']['short']}, long gen x{mx['ratios']['long']}, "
              f"prompt speed x{mx['ratios']['pp']} of the baseline; VRAM {rr['vram_gb']} GB, RAM {rr['ram_gb']} GB")
        if mx.get("deep"):
            d = mx["deep"]
            print(f"  with a {d['prompt_n']}-token prompt: gen {d['gen']} tok/s (x{d['ratios']['long']}), prompt {d['pp']} tok/s (x{d['ratios']['pp']}), needle {'ok' if d['needle_ok'] else 'MISSED'}; "
                  f"filling the whole context at that prompt speed would take about {mx.get('minutes_to_fill_whole_context_at_that_prompt_speed')} minutes")
    elif mx:
        print(f"MAXIMUM context: none of {[t['ctx'] for t in mx['tried']]} loaded at the size asked")
    cmd = server_cmd(model, best_overall["ctx"], SERVE_PORT, best_overall["kv"], combo_extra)
    BEST.write_text(json.dumps(dict(ctx=best_overall["ctx"], kv=best_overall["kv"], extra=combo_extra, cmd=cmd, baseline=dict(short=ref["short"], long=ref["long"],
                                                                                                                     long_gen=ref["long_gen"])), indent=1), encoding="utf-8")
    print(f"BEST under the rule: context {best_overall['ctx']}, KV {best_overall['kv']}, extra flags {combo_extra or 'none'}  (written to {BEST.name})")
    RESULTS.write_text(json.dumps(results, indent=1), encoding="utf-8")


def serve(ctx, port):
    model = find_model()
    kv, extra = "q8_0", []
    if BEST.exists():
        b = json.loads(BEST.read_text(encoding="utf-8"))
        kv, extra = b.get("kv", "q8_0"), b.get("extra", [])
        ctx = ctx or b["ctx"]
    if ctx is None:
        sys.exit(f"no {BEST.name}: run the tuner first or pass --ctx")
    LOGDIR.mkdir(exist_ok=True)
    ef = open(LOGDIR / f"serve_{ctx}.err.log", "w", encoding="utf-8")
    proc = subprocess.Popen(server_cmd(model, ctx, port, kv, extra), stdout=subprocess.DEVNULL, stderr=ef, creationflags=0x00000008 | 0x00000200)
    ok, msg = wait_ready(proc, port)
    print(f"Qwen4 context {ctx}, KV {kv}, extra {extra or 'none'} on port {port}: {msg} (pid {proc.pid})")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", type=int, help="measure one context only")
    ap.add_argument("--kv", choices=sorted(KV_CHOICES))
    ap.add_argument("--variant", choices=sorted(FLAG_VARIANTS))
    ap.add_argument("--serve", action="store_true")
    ap.add_argument("--ctx", type=int)
    ap.add_argument("--port", type=int, default=SERVE_PORT)
    a = ap.parse_args()
    if not os.path.exists(SERVER_EXE):
        sys.exit(f"llama-server not found at {SERVER_EXE}")
    if a.serve:
        return serve(a.ctx, a.port)
    tune(a.only, a.kv, a.variant)
    return 0


if __name__ == "__main__":
    sys.exit(main())
