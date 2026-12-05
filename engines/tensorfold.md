# Engine Guide: `TensorFold` (Native Zig + Metal)

**Difficulty:** 🔴 Advanced (5–10 minutes, builds from source with Zig `0.17.0`) · **Upstream:** [`ashhart/TensorFold`](https://github.com/ashhart/TensorFold) · **Pinned Benchmark Fork:** `grantoverton/TensorFold-pr` (`inkling2-exl3` @ `438a2cedd1e02c71118202aaef81b525d8cb8909`)

`TensorFold` is a native Zig + Metal inference server created by Ash Hart ([`ashhart/TensorFold`](https://github.com/ashhart/TensorFold)). Our `Inkling-2-Mini-EXL3` and `Nemotron-3.5-Lightning` benchmarks were run on Grant Overton's pinned `inkling2-exl3` PR branch (`grantoverton/TensorFold-pr`), powering two top M5 Max records:
- **`Nemotron-3.5-Lightning-30B-A3B`** (`288.9 tok/s` Lab decode — our all-time M5 Max speed record, `281.7 @ 64K`, `227.9 @ 116K`)
- **`Inkling-2-Mini-EXL3`** (`2.49 bpw` KL-healed EXL3 + bundled NVFP4 `DFlash2` in just **`9.4 GiB`** — `145.7 tok/s` Lab, `180.3 tok/s` with `TB=3072`, `90.3` 3-seed Track B v2, and **`375.6 tok/s`** aggregate at `n=8` concurrency — `+42.7%` ahead of `mlx-serve`!)

---

## Step-by-Step Build From Source (Apple Silicon)

### 1. Install Zig `0.17.0` (Apple Silicon)
Download Zig `0.17.0` (`aarch64-macos`) from [ziglang.org/download](https://ziglang.org/download/) (or `brew install zig` if Homebrew serves `0.17.0`), and verify:
```bash
zig version
```

### 2. Clone & Build the Pinned `inkling2-exl3` Branch
```bash
mkdir -p ~/runtimes
git clone -b inkling2-exl3 https://github.com/grantoverton/TensorFold-pr.git ~/runtimes/tensorfold
cd ~/runtimes/tensorfold
git checkout 438a2cedd1e02c71118202aaef81b525d8cb8909
zig build native -Doptimize=ReleaseFast
./zig-out/native/bin/tensorfold-native --help
```

*(Note: On M1 Macs, you can pass `-Dcpu=apple_m1` if building directly on M1.)*

---

## Crucial M5 vs. Pre-M5 (M1–M4) Differences

- **On Apple M5 (NAX tensor units):** `TensorFold` keeps `Inkling-2-Mini-EXL3` dense/unembed weights in Q8 NAX, saving `~1.05 GiB` of GPU memory and delivering `145–180 tok/s` with full `256K` context.
- **On Pre-M5 Macs (M1–M4, 24 GB+):** Without M5 NAX, `TensorFold` expands Block-FP8 dense weights to BF16 (`+2.1 GiB`, ~`10.6–11.2 GiB` resident). That fits comfortably on **24 GB+ Macs**, with speeds scaling by your chip's memory bandwidth.
- **On 16 GB Pre-M5 Macs (M1–M4):** Stock `TensorFold` subtracts a hardcoded `2.0 GiB` margin from the `12.0 GiB` budget (`10.0 GiB` cap < `10.63 GiB` resident) and refuses to boot. See [`recipes/experimental/README.md`](../recipes/experimental/README.md) for our opt-in `TF_INK_MARGIN_MB` study (`93.8/100` Track B at `56K` and `10.0 tok/s` on M1 Pro 16 GB).

## Key `TensorFold` Flags

- `--context 262144` — Target context window (`256K`)
- `--parallel 1` (or `8` for batch/agentic parallelism such as Cortheon!)
- `--thinking` — Enables thinking mode by default (`Nemotron-3.5-Lightning`)
- `--thinking-budget 3072` — Caps `<think>` tokens for optimal accuracy & speed
- `--prompt-cache-gib 0` (set to `4` or `8` for warm multi-turn sessions)
- `--no-update-check` — Keeps server launches offline and deterministic
