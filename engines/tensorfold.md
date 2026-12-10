# Engine Guide: `TensorFold` (Native Zig + Metal)

**Difficulty:** 🟡 Moderate (1–2 minutes via official prebuilt `v1.4.2` binary) · **Upstream:** [`ashhart/TensorFold`](https://github.com/ashhart/TensorFold) · **Pinned Release:** `v1.4.2` (`tensorfold-1.4.2-macos-arm64.tar.gz`)

`TensorFold` is a native Zig + Metal inference server created by Ash Hart ([`ashhart/TensorFold`](https://github.com/ashhart/TensorFold)). Official prebuilt **`v1.4.2`** includes full EXL3 + DFlash2 + Nemotron MTP support out of the box (no Zig source build required!), powering two top M5 Max records:
- **`Nemotron-3.5-Lightning-30B-A3B`** (`307.1 tok/s` all-time M5 Max 6/6 Lab decode peak, `266.2` median `225.2–307.1`, `281.0 / 277.2 tok/s` 3-seed Track B v2)
- **`Inkling-2-Mini-EXL3 V2`** (`2.67 bpw` EXL3 + bundled NVFP4 `DFlash2` in **`9.4 GiB`** — `135.5` median `105.9–165.0 tok/s` Lab, **`92.0` (`65/72`, `0` trunc)** 3-seed Track B v2, plus V1's **`375.6 tok/s`** `n=8` aggregate and `25/30` Cortheon AIME!)

*(Paired `TF_METAL4=0` vs `TF_METAL4=1` A/B across 4 models on `v1.4.2` confirmed bit-identical `3/3` SHA parity and `<0.3%` speed delta.)*

---

## Step-by-Step Prebuilt Install (`v1.4.2`, Apple Silicon)

```bash
mkdir -p ~/runtimes/tensorfold-1.4.2
curl -fL \
  "https://github.com/ashhart/TensorFold/releases/download/v1.4.2/tensorfold-1.4.2-macos-arm64.tar.gz" \
  -o /tmp/tensorfold-1.4.2.tar.gz
echo "07cb4a58f1de143aa5a8e353298a2c1648630d819ab54e8f1daacf593fbed9be  /tmp/tensorfold-1.4.2.tar.gz" | shasum -a 256 -c -
tar -xzf /tmp/tensorfold-1.4.2.tar.gz -C ~/runtimes/tensorfold-1.4.2
~/runtimes/tensorfold-1.4.2/tensorfold-1.4.2-macos-arm64/bin/tensorfold-native --help
```

*(Earlier `v1.3.7` benchmarks used Grant Overton's `grantoverton/TensorFold-pr` `inkling2-exl3` branch `@438a2cedd1e02c71118202aaef81b525d8cb8909` before EXL3 merged upstream into `ashhart/TensorFold`.)*

---

## Crucial M5 vs. Pre-M5 (M1–M4) Differences

- **On Apple M5 (NAX tensor units):** `TensorFold` keeps `Inkling-2-Mini-EXL3` dense/unembed weights in Q8 NAX, saving `~1.05 GiB` of GPU memory and delivering `106–165 tok/s` Lab with full `256K` context.
- **On Pre-M5 Macs (M1–M4, 24 GB+):** Without M5 NAX, `TensorFold` expands Block-FP8 dense weights to BF16 (`+2.1 GiB`, ~`10.6–11.2 GiB` resident). That fits comfortably on **24 GB+ Macs**, with speeds scaling by your chip's memory bandwidth.
- **On 16 GB Pre-M5 Macs (M1–M4):** `v1.3.8+` fixed `v1.3.7`'s hardcoded `2.0 GiB` cache margin refusal (`#5610`), though `Inkling-2-Mini-EXL3` still screens below `15 tok/s` on 16 GB M1 Pro (`6.7 tok/s` DFlash2); for 16 GB Macs use [`16gb/inkling-2-mini-ora`](../recipes/16gb/inkling-2-mini-ora/README.md) (`17.5 tok/s`, 6/6 ×2).

## Key `TensorFold` Flags

- `--context 262144` — Target context window (`256K`)
- `--parallel 1` (or `8` for batch/agentic parallelism such as Cortheon!)
- `--thinking` — Enables thinking mode by default (`Nemotron-3.5-Lightning`)
- `--thinking-budget 3072` (or `4096` for `Nemotron-3.5-Lightning`) — Caps `<think>` tokens for optimal accuracy & speed
- `--prompt-cache-gib 0` (set to `4` or `8` for warm multi-turn sessions)
- `--no-update-check` — Keeps server launches offline and deterministic
