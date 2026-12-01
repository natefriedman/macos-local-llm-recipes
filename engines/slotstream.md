# Engine Guide: `Slotstream` (Baseline Reference)

**Difficulty:** 🟡 Moderate (3 minutes) · **Pinned Version:** `v0.2.28` · **Upstream:** [carloslfu/slotstream](https://github.com/carloslfu/slotstream)

`Slotstream` pioneered lookahead Slotpack and RAM-budgeted expert streaming for `Qwen3.8-Flash-Next` on 128 GB Macs (Sybil reference PR #505).

## Role in This Repository

We benchmarked `Slotstream v0.2.28` (`80 GB` and `92 GB` process budgets) as our reproducible baseline control against `oMLX 0.8.0` on `Qwen3.8-Flash-Next` (128K, 128 GB M5 Max):
- **Slotstream `v0.2.28` (`carloslfu/Qwen3.8-Flash-Next-MLX-4bit` + Slotpack):** `18.7 tok/s` decode / `153 tok/s` prefill (6/6 qualified).
- **`oMLX 0.8.0` (`Jundot/Qwen3.8-Flash-Next-oQ4e-mtp`, A8 + F16 KV):** **`107.9 tok/s` decode / `2,768 tok/s` prefill** (**5.77× decode / 18.1× prefill**).

For daily use on 128 GB Macs, we recommend our **[`oMLX 0.8.0` Qwen3.8-Flash-Next recipe](../recipes/128gb/qwen3.8-flash-next/README.md)**. `Slotstream` remains documented here for historical baseline reproducibility and credit to `carloslfu`'s streaming work.
