import subprocess
import time
import urllib.request
import urllib.error
import json
import os
import re

# --- YOUR PATHS & SETTINGS ---
SERVER_EXE = r"C:\Users\bartl\models\llama-server\llama-server.exe"
MODEL_PATH = r"C:\Users\bartl\models\gguf\Qwen3.6-35B-A3B-MTP-IMAT-IQ4_XS-Q8nextn.gguf"

HOST = "127.0.0.1"
PORT = 8089
CONTEXT_SIZE = 65536  # 64k context

# Sweep values for -ncmoe (None = baseline without flag).
# IQ4_XS is larger than IQ3_XXS, so start higher and step down to find the ~7.0-7.2GB VRAM limit.
NCMOE_VALUES = [None, 33, 32, 31, 30, 29, 28]

PROMPT = (
    "Explain the architecture of Mixture-of-Experts (MoE) language models, "
    "specifically how router networks, active parameters, and KV cache offloading "
    "affect memory bandwidth and token generation speed on consumer GPUs."
)
MAX_TOKENS = 150


def get_vram_gb():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            encoding="utf-8",
            stderr=subprocess.DEVNULL,
        )
        mb = float(out.strip().splitlines()[0])
        return round(mb / 1024.0, 2)
    except Exception:
        return None


def get_process_ram_gb(pid):
    try:
        out = subprocess.check_output(
            ["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"],
            encoding="utf-8",
            stderr=subprocess.DEVNULL,
        )
        # Format: "llama-server.exe","1234","Console","1","12,345,678 K"
        match = re.search(r'"([\d,]+)\s*K"', out)
        if match:
            kb = float(match.group(1).replace(",", ""))
            return round(kb / (1024.0 * 1024.0), 2)
    except Exception:
        pass
    return None


def wait_for_server(proc, timeout=180):
    url = f"http://{HOST}:{PORT}/health"
    start = time.time()
    while time.time() - start < timeout:
        if proc.poll() is not None:
            return False, "Server exited early (likely OOM or invalid flag)."
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    if data.get("status") == "ok":
                        return True, "Ready"
        except Exception:
            pass
        time.sleep(1.0)
    return False, "Timed out waiting for server startup."


def run_completion():
    url = f"http://{HOST}:{PORT}/v1/chat/completions"
    payload = {
        "model": "qwen3.6",
        "messages": [{"role": "user", "content": PROMPT}],
        "max_tokens": MAX_TOKENS,
        "temperature": 0.0,
        "stream": False,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read().decode("utf-8"))


def test_config(ncmoe):
    cmd = [
        SERVER_EXE,
        "-m", MODEL_PATH,
        "--host", HOST,
        "--port", str(PORT),
        "-c", str(CONTEXT_SIZE),
        "-ngl", "999",
        "-fa", "on",
        "-ctk", "q8_0",
        "-ctv", "q8_0",
        "--parallel", "1",
    ]
    if ncmoe is not None:
        cmd.extend(["-ncmoe", str(ncmoe)])

    label = f"-ncmoe {ncmoe}" if ncmoe is not None else "no flag"
    print(f"\n[*] Testing {label} ...")

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )

    try:
        ok, msg = wait_for_server(proc)
        if not ok:
            err_tail = ""
            if proc.stderr:
                err_tail = proc.stderr.read()[-400:].strip()
            print(f"    [!] Failed: {msg} {err_tail}")
            return None

        # Warmup pass (small generation to settle CUDA buffers)
        warmup_req = urllib.request.Request(
            f"http://{HOST}:{PORT}/v1/chat/completions",
            data=json.dumps({
                "messages": [{"role": "user", "content": "Hi"}],
                "max_tokens": 10,
                "temperature": 0.0,
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(warmup_req, timeout=120) as _:
            pass

        # Timed benchmark pass
        result = run_completion()
        timings = result.get("timings", {})
        gen_tps = timings.get("predicted_per_second", 0.0)
        prompt_tps = timings.get("prompt_per_second", 0.0)

        vram_gb = get_vram_gb()
        ram_gb = get_process_ram_gb(proc.pid)

        print(
            f"    -> Gen: {gen_tps:.2f} tok/s | Prompt: {prompt_tps:.1f} tok/s | "
            f"VRAM: {vram_gb} GB | RAM: {ram_gb} GB"
        )
        return {
            "flag": label,
            "ncmoe": ncmoe,
            "gen_tps": gen_tps,
            "prompt_tps": prompt_tps,
            "vram_gb": vram_gb,
            "ram_gb": ram_gb,
        }

    except Exception as e:
        print(f"    [!] Error during inference: {e}")
        return None
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
        time.sleep(2.0)  # Give Windows/CUDA time to release VRAM


def main():
    if not os.path.exists(SERVER_EXE):
        print(f"ERROR: llama-server not found at {SERVER_EXE}")
        return
    if not os.path.exists(MODEL_PATH):
        print(f"ERROR: Model not found at {MODEL_PATH}")
        return

    print("=== Qwen3.6-35B-A3B RTX 3070 Ti (-ncmoe) Peak Finder ===")
    print(f"Context: {CONTEXT_SIZE} | KV Cache: q8_0 | Flash Attn: on")

    results = []
    for val in NCMOE_VALUES:
        res = test_config(val)
        if res:
            results.append(res)
            # Stop pushing lower if VRAM exceeds 7.45 GB to avoid hard driver hang/OOM
            if res["vram_gb"] is not None and res["vram_gb"] > 7.45 and val is not None:
                print("    [!] VRAM > 7.45 GB (under 550MB headroom). Stopping sweep safely.")
                break

    print("\n" + "=" * 68)
    print(f"{'Flag value':<14} {'Gen Speed':<14} {'Prompt':<14} {'RAM':<10} {'VRAM':<10}")
    print("-" * 68)
    for r in results:
        vram_str = f"{r['vram_gb']:.2f} GB" if r["vram_gb"] is not None else "N/A"
        ram_str = f"{r['ram_gb']:.2f} GB" if r["ram_gb"] is not None else "N/A"
        print(
            f"{r['flag']:<14} "
            f"{r['gen_tps']:>6.2f} tok/s   "
            f"{r['prompt_tps']:>6.1f} tok/s   "
            f"{ram_str:<10} "
            f"{vram_str:<10}"
        )
    print("=" * 68)

    if results:
        # Filter for safe headroom (<= 7.2 GB VRAM) first, fallback to overall max
        safe_results = [r for r in results if r["vram_gb"] is None or r["vram_gb"] <= 7.20]
        pool = safe_results if safe_results else results
        best = max(pool, key=lambda x: x["gen_tps"])
        print(
            f"\nPEAK SAFE CONFIG: {best['flag']} -> {best['gen_tps']:.2f} tok/s "
            f"(VRAM: {best['vram_gb']} GB, RAM: {best['ram_gb']} GB)"
        )


if __name__ == "__main__":
    main()
