---
name: reference-qwen4-tuning
description: Qwen4-35B-A3B on the RTX 3070 Ti 8 GB under llama.cpp b12977 -- tuned flags, speed against context, the largest context with and without speculative decoding, and the exact server commands for each mode (measured 2026-12-10)
metadata:
  node_type: memory
  type: reference
---

# Qwen4-35B-A3B tuning (measured 2026-12-10)

**Machine:** RTX 3070 Ti 8 GB, 31 GB RAM, Ryzen 7 9700X, driver 610.88.
**Model:** `C:\Users\bartl\models\gguf\Qwen4-35B-A3B-Q3_K_S.gguf`.
**Server:** `C:\Users\bartl\models\llama-server\llama-server.exe`, build b12977 (CUDA 12.4). The old build 10549 could not load this model ("unknown model architecture: qwen4exp"); it is kept as `C:\Users\bartl\models\llama-server-old-b10549` until vision, Llama and opencode are confirmed on the new build.
**Tuner:** `C:\Users\bartl\dev\Determined\tune_llmQ4.py` (new). The designer's old one is `tune_llmQ4.py.bak`. Results: `tune_llmQ4_results.json`, `tune_llmQ4_best.json`, `tune_llmQ4_logs\`.

## The two modes (pick one)

Both use KV cache q8_0 and batch sizes `-ub 2048 -b 4096`. Run from any shell; port and `-c` are the only things to change.

**Mode A, with speculative decoding (faster generation, smaller context). This is what is served by default.**

```
llama-server.exe -m C:\Users\bartl\models\gguf\Qwen4-35B-A3B-Q3_K_S.gguf --host 127.0.0.1 --port 8080 -c 163840 -ngl 999 -fa on -ctk q8_0 -ctv q8_0 --parallel 1 --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU --fit on -fitc 163840 -ub 2048 -b 4096 --spec-type draft-mtp
```

**Mode B, without speculative decoding (largest context, slower long generation).**

```
llama-server.exe -m C:\Users\bartl\models\gguf\Qwen4-35B-A3B-Q3_K_S.gguf --host 127.0.0.1 --port 8080 -c 290816 -ngl 999 -fa on -ctk q8_0 -ctv q8_0 --parallel 1 --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU --fit on -fitc 290816 -ub 2048 -b 4096
```

Start mode A with the tuner: `python tune_llmQ4.py --serve` (reads `tune_llmQ4_best.json`; `--ctx N` and `--port N` override). Its saved extras include speculative decoding, so use the mode B command above for mode B, not `--serve --ctx 290816` (that would ask for speculative decoding at a context where it does not load).

## Results

| | Largest context that passed | Short gen | Prompt speed | Long gen (4,114-token prompt) | VRAM |
|---|---|---|---|---|---|
| Old baseline (16384, no extra flags, q8_0) | n/a | 13.9 tok/s | 158.7 tok/s | 11.9 tok/s | 7.61 GB |
| Mode A, speculative decoding | 167,936 (fails at 172,032); served at 163,840 | 14.3-14.6 | 179-189 | 15.7-17.1 | 7.6-7.7 GB |
| Mode B, no speculative decoding | 290,816 (fails at 294,912) | 13.5-14.0 | 185-193 | 11.0-11.5 | 7.6-7.7 GB |

- **Speed against allocated context is flat** (16k, 32k, 64k, 131k with speculative decoding: short gen 14.3-14.4, prompt speed 181-188, long gen 16.0-16.6). Allocating more context does not slow anything by itself.
- **The slowdown comes from how full the context is.** With a 32,515-token prompt: mode A at 131072 gave prompt speed 147 tok/s and gen 11.1 tok/s; mode B at 262144 gave prompt speed 152 tok/s and gen 5.0 tok/s (one run, treat as rough). Only 4k and 32k fills were measured, not the whole curve.
- **Trade between the modes:** speculative decoding costs about 42% of the maximum context and adds about 45% to long generation.
- **Needle test** (a code hidden mid-prompt) passed in every run that loaded.

## Flags that helped

- `--spec-type draft-mtp` (the model carries unused draft tensors): long generation 11.9 to 16.3 tok/s. Draft accepted 77 of 215 tokens in every run (identical each time, so likely one fixed test prompt, not a general acceptance rate).
- `-ub 2048 -b 4096`: prompt speed about 159 to 187 tok/s. `-ub 1024` gave about 178. The tuner once passed `-ub` twice; fixed (the larger one is kept).

## Flags that did not help (within the 3% noise, or worse)

- `-t 8 -tb 16` threads, `-fitt 512`, `--poll 100 --prio 2 --prio-batch 2`: no gain.
- KV `q4_0` (with speculative decoding): long gen dropped to 4.9 tok/s (0.42 of baseline), failed the rule. KV `k8_v4` and `iq4_nl`: worse long gen or prompt speed in the sweep. Keep q8_0.

## How the limits were found

- Pass rule (guessed by me, VRAM cap confirmed by the designer 2026-12-10): generation at least 0.85 and prompt speed at least 0.70 of the baseline; VRAM at most baseline + 0.2 GB, cap 7.9 GB. Observed VRAM peaked at 7.71 GB, so the cap never bit.
- A probe passes only if the server loads, `/props` reports the asked context, and the needle is found.
- Mode B search: 524288, 393216, 327680 failed to load; 294912 loaded then the connection dropped during inference (server log not read); 290816 passed.
- Mode A search: 262144 failed (draft context could not allocate its KV cache); 196608 failed (draft context compute buffers); 163840 and 167936 passed; 180224 and 172032 failed (reason not read).
- Binary search stopped at 4,096-token precision.

## Not known

- The model's trained context length (the log does not print it), so I cannot say whether memory or the trained limit sets the 290,816 cutoff.
- Why 294912 died mid-inference.
- Output quality at long contexts beyond the needle test; speed between 4k and 32k filled and above 32k filled.
- Only the Q3_K_S quant was tested.

## Correction (2026-12-10, found while serving the judge): the fit flags did nothing

The server log of a later run says "failed to fit params to free device memory: n_gpu_layers already set by user to 999, abort" and, with that removed, "tensor_buft_overrides already set by user, abort". So in every command above that has `-ngl 999` and `-ot per_layer_token_embd=CPU`, the flags `--fit on`, `-fitc` and `-fitt` have NO effect: all layers sit on the GPU, the memory use (7.6 to 7.7 GB) is just the model and cannot adapt to other programs, and the "-fitt 512: no gain" result is explained. The speed and context figures stand as measured, but the 7.6 GB is not "fitted headroom": on a busy GPU the server crashed with a CUDA out-of-memory error (2026-12-10, 8:2x PM). For a shared GPU, drop `-ngl` and `-ot` and let `--fit on -fitt 1536` place the layers (slower: about 8.4 s against 5.4 s per judge call).
