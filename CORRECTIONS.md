# Corrections Log

Every factual, attribution, launcher, or measurement correction to this repository is logged here with an explicit date rather than silently scrubbed.

---

## 2026-12-10 — Re-Verification & Fence Clearances (M5 R21–R23, M1 R12–R13, M2 Air R5)

1. **`Nemotron-3.5-Bolt-74B-A9B` (`48gb-64gb/nemotron-3.5-bolt-74b-a9b`):**
   - **Cleared `2026-12-05` item #6:** Re-ran the 15-minute endurance soak directly on `llama.cpp b12843` (`2026-12-07`, passing **`6/6` (`100%`) valid visible turns**, `0` request errors, `0` quality failures, `0.0 MiB` swap-out) and completed a full 3-seed 72-task AST Track B v2 evaluation with observed `--reasoning-budget 3072` (`2026-12-10`, **`90.3` / `63/72`**, `1` truncation, `0.0 MiB` swap-out).
2. **`Qwen4-35B-A3B` clean endurance soaks (`48gb-64gb/qwen4-35b-a3b`, `qwen4-35b-a3b-omlx`, `qwen4-35b-a3b-mlx-serve`, `16gb/qwen4-35b-a3b`):**
   - Verified `100%` valid-visible 15-minute soaks with `0.0 MiB` swap-out on `Splash 1.8.0` 128K `int8` (`48/48`) and 256K `nvfp4` (`32/32`), `Splash 1.7.8` 128K (`45/45`), `oMLX 0.8.5` (`48/48`) and `0.8.6rc1` (`56/56` on both `RadixArk` & `incoai` DFlash2), `mlx-serve 26.12.1` (`33/33`), and M1 Pro 16 GB `UD-IQ1_S` with `--reasoning-budget 2048` (`17/17`). Explicitly retained the caveat that `Splash 1.8.0` 128K `nvfp4` (`46/48`) and uncapped M1 Pro `UD-IQ1_S` (`12/15`) did not clear the `100%` visible-answer soak gate.

---

## 2026-12-05 — Full Receipt & Attribution Audit

1. **`TensorFold` upstream attribution (`CREDITS.md`, `engines/tensorfold.md`):**
   - **Previous text:** Credited `TensorFold` to Grant Overton / `grantoverton/TensorFold-pr`.
   - **Correction:** Upstream `TensorFold` is built and maintained by Ash Hart ([`ashhart/TensorFold`](https://github.com/ashhart/TensorFold)). Grant Overton's [`grantoverton/TensorFold-pr`](https://github.com/grantoverton/TensorFold-pr) `inkling2-exl3` branch is specifically the PR fork used for our pinned `Inkling-2-Mini-EXL3` and `Nemotron-3.5-Lightning` runs.
2. **`Slotstream` PR `#505` attribution (`engines/slotstream.md`):**
   - **Previous text:** Presented `18.7 tok/s` decode / `153 tok/s` prefill as our own benchmark measurement.
   - **Correction:** `18.7 tok/s` decode / `153 tok/s` prefill is the upstream reference baseline from `carloslfu`'s Sybil PR `#505` (not a local run). Our local `Slotstream v0.2.28` M5 Max qualification runs (`80 GB` and `92 GB` budgets) measured `22.4–25.9 tok/s` decode / `232–277 tok/s` prefill; both are now distinguished clearly.
3. **README ↔ `recipe.json` speed alignment (`24gb/groot-19b-a3b-q4km`, `24gb/welp-35b-a3b`, `32gb-36gb/ornith-1.5-35b-a3b-q4km`, `16gb/ornith-1.5-9b`, `128gb/cortheon-test-time-scaling`):**
   - **Previous text:** Four recipe READMEs still displayed earlier `b12600` or `0.8.0` numbers (`130.1/825`, `118.4/832`, `141.3/761`, `33.3/56`) while their `recipe.json` files reported newer `b12843` / `0.8.4` runs (`143.2/856`, `128.3/849`, `145.9/763`, `33.9/136`), and `cortheon-test-time-scaling/README.md` omitted the baseline `124.5 tok/s` figure in `recipe.json`.
   - **Correction:** Aligned all five READMEs and `recipe.json` files to report exact matched runs and ranges.
4. **Matched-condition comparisons (`48gb-64gb/qwen4-35b-a3b`, `32gb-36gb/gemma-4-26b-a4b-mlx-serve`):**
   - **Previous text:** Claimed `+68.6%` on `Qwen4-35B-A3B` (comparing our 128K `213.9 tok/s` run against `#634`'s 256K `126.9 tok/s` run) and `"Beats RTX 6000 Ada"` on `Qwen4` and `Gemma 4 26B` (merged compliance `126.3 tok/s` < `128.6 tok/s`).
   - **Correction:** Removed both unmatched GPU comparisons and replaced `+68.6%` with the matched 256K comparison (`147.5` vs `126.9 tok/s`, `+16.2%`, single run) alongside the 128K pass range (`162.1–213.9 tok/s`, 2 passes).
5. **`GLM-5.3-Flash 320B` decode headline & `oMLX 0.8.4` cold-prefix retraction (`128gb/glm-5.3-flash-320b`, `engines/omlx.md`, `guides/findings-and-anti-patterns.md`):**
   - **Previous text:** Highlighted `48.1 tok/s` as `"32K Sustained Decode"` (a single 21,236-token completion from a 25-token prompt) and carried an undated retraction note referencing an earlier `11.8 tok/s` `oMLX 0.8.4` cold-prefix run.
   - **Correction:** Replaced `48.1 tok/s` with the verified 128K lab qualification proofs (`31.7 / 618` merged compliance in `#577`; `33.2–37.9 / 662` R8 lab) and added a dated correction noting that `oMLX 0.8.4` sustained `~54.5 tok/s` warm (`MTP[5]`) once prefix cache was warmed.
6. **`Nemotron-3.5-Bolt-74B-A9B` soak & config audit (`48gb-64gb/nemotron-3.5-bolt-74b-a9b`):**
   - **Previous text:** Reported `"15-min b12843 soak passed (54.1–55.3 tok/s, 0 failed)"` and attributed the `80.2` Track B v2 score to `TB=3072`.
   - **Correction:** Raw receipt inspection showed the soak `launch.json` referenced `b12600` (with no build line logged in `server.log`) and recorded `6` requests (`4` passed, `0` request errors, `1` quality failure, time budget expired), and Track B v2 ran uncapped rather than with `TB=3072`. Updated both README and `recipe.json` to match the raw receipts.
7. **Honest soak durations & visible-answer counts (all soaked recipes & `README.md`):**
   - **Previous text:** Described soaks as `"multi-hour"` (longest single soak was `27.7 minutes`) and labeled runs with empty visible replies (reasoning-only turns hitting `max_tokens`) as `"soak passed (0 errors)"` — including `8gb/lfm3-vl-2b` (`0 of 51` visible replies), `48gb-64gb/qwen4-35b-a3b` (`36/48` passed, `0/11` visible on long turns due to a 1,536-token harness output cap), and partial empty turns on `8gb/*` and `16gb/*` soaks.
   - **Correction:** Replaced `"multi-hour"` with exact soak durations (`15–28 min`) and added explicit visible-answer counts (`X/Y visible`) to every soaked `recipe.json` and `README.md`.
8. **True `vm_stat` swap-out bytes instead of net `vm.swapusage` file growth (`recipes/8gb/*`, `recipes/16gb/*`, all `recipe.json`):**
   - **Previous text:** Reported `metrics.swap_growth_mib` (net `vm.swapusage` file delta), which reported `393.8 MiB` on 8 GB `Nemotron-3.5-Bolt-E4B` when `vm_stat` swap-out bytes were `2,105.9 MiB` (`2.06 GiB`) and `3,187.0 MiB` (`3.11 GiB`), and reported `0.0 MiB` on 16 GB M1 Pro recipes where `vm_stat` logged `75.9 MiB` to `3,245.6 MiB` (`3.17 GiB`) of swap-outs.
   - **Correction:** Added explicit `metrics.swap_out_mib` (cumulative `vm_stat` `Swapouts × page_size`) to every `recipe.json` with exact receipt ranges (or `null` where `vm_stat` was not captured in an older round).
9. **Launcher budget-flag parity & quickstart clone steps (`launch.sh`, `README.md`, `guides/getting-started.md`):**
   - **Previous text:** Several `launch.sh` scripts omitted the thinking/reasoning budget flag advertised in their README (`8gb/{bonsai-2-9b,lfm2.5-8b-a1b,lfm3-1.7b,lfm3-vl-2b}`, `48gb-64gb/qwen4-35b-a3b`, `48gb-64gb/nemotron-3.5-bolt-74b-a9b`), `32gb-36gb/nemotron-3.5-lightning-30b` README showed `TB=4096` alongside `3072` in `launch.sh`, and `README.md` / `guides/getting-started.md` omitted `git clone`.
   - **Correction:** Added explicit configurable budget flags (`--reasoning-budget` / `--thinking-token-budget`) matching each recipe's documented default, aligned `Nemotron-3.5-Lightning` docs and launcher, and added `git clone` instructions.
10. **Maintainer identity, linked upstream PRs, `last_verified` dates, and automated CI:**
    - Added maintainer attribution & contact route (`Nate Friedman`), direct links to merged `sybil-solutions/local-ai-registry` PRs (`#568`, `#577`, `#579`, `#637`, `#638`), ISO `last_verified` timestamps on all 38 `recipe.json` files, sandboxed `macos-llm-bench` coding graders (`sandbox-exec`), and GitHub Actions CI enforcing schema, claims, launcher-budget parity, and zero personal identifier leaks.
