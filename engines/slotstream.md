# Engine Guide: `Slotstream` (Baseline Reference)

**Difficulty:** 🟡 Moderate (3 minutes) · **Pinned Version:** `v0.2.28` · **Upstream:** [carloslfu/slotstream](https://github.com/carloslfu/slotstream)

`Slotstream` pioneered lookahead Slotpack and RAM-budgeted expert streaming for `Qwen3.8-Flash-Next` on 128 GB Macs (Sybil reference PR #505).

## Role in This Repository

`Slotstream v0.2.28` serves as our reference baseline against `oMLX 0.8.0` on `Qwen3.8-Flash-Next` (128K, 128 GB M5 Max):
- **Upstream Sybil PR `#505` reference (`carloslfu`, `Slotstream v0.2.28` + Slotpack):** `18.7 tok/s` decode / `153 tok/s` prefill (6/6 qualified).
- **Local M5 Max `Slotstream v0.2.28` control runs (`80 GB` and `92 GB` process budgets):** `22.4–25.9 tok/s` decode / `232–277 tok/s` prefill (6/6 qualified, `0.0 MiB` swap-out).
- **`oMLX 0.8.0` (`Jundot/Qwen3.8-Flash-Next-oQ4e-mtp`, A8 + F16 KV):** **`107.9 tok/s` decode / `2,768 tok/s` prefill** (**4.2×–4.8× decode / 10×–12× prefill** vs our local Slotstream control runs; **5.77× / 18.1×** vs PR `#505`).

For daily use on 128 GB Macs, we recommend our **[`oMLX 0.8.0` Qwen3.8-Flash-Next recipe](../recipes/128gb/qwen3.8-flash-next/README.md)**. `Slotstream` remains documented here for historical baseline reproducibility and credit to `carloslfu`'s streaming work.
