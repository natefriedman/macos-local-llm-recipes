#!/usr/bin/env python3
"""Track B (16 GB Suite): Deterministic 28-task quant-aware local intelligence evaluation.

Four equally weighted axes (25% weight each, 0-100 composite score):
  1. Coding & Debugging (8 tasks)    — isolated Python execution against hidden unit tests
  2. Tool Use / Function Calling (8) — OpenAI tools schema, multi-tool selection, arg types & restraint
  3. Math & Multi-Step Logic (8)     — exact canonical answer extraction
  4. Long-Context Synthesis (4)      — 16K-32K multi-needle aggregation & revision override recall
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Any

from .client import detect_model, normalize_base_url
from .telemetry import get_hardware_summary

HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))

SYS_CONCISE = {
    "role": "system",
    "content": (
        "Be accurate and concise. Keep internal reasoning brief so you always complete "
        "and output the final requested answer or code block."
    ),
}

CODING_TASKS = [
    {
        "id": "code_merge_intervals",
        "prompt": (
            "Write a Python function `merge_gaps(intervals, max_gap)` that takes a list of `[start, end]` integer "
            "intervals (inclusive endpoints, unsorted, possibly empty or overlapping) and a non-negative integer `max_gap`. "
            "Merge any two intervals `a` and `b` (with `a[0] <= b[0]`) whenever `b[0] - a[1] <= max_gap`. "
            "Return the sorted list of merged `[start, end]` pairs. Return ONLY a ```python``` code block."
        ),
        "tests": """
assert merge_gaps([], 0) == []
assert merge_gaps([[5, 7], [1, 2], [3, 4]], 1) == [[1, 7]]
assert merge_gaps([[5, 7], [1, 2], [3, 4]], 0) == [[1, 2], [3, 4], [5, 7]]
assert merge_gaps([[1, 10], [2, 3], [12, 15], [16, 16]], 1) == [[1, 10], [12, 16]]
assert merge_gaps([[1, 10], [2, 3], [12, 15], [16, 16]], 2) == [[1, 16]]
assert merge_gaps([[-5, -2], [-1, 0], [5, 5]], 1) == [[-5, 0], [5, 5]]
""",
        "ref": """def merge_gaps(intervals, max_gap):
    if not intervals:
        return []
    pts = sorted([list(x) for x in intervals], key=lambda x: (x[0], x[1]))
    out = [pts[0]]
    for s, e in pts[1:]:
        if s - out[-1][1] <= max_gap:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out
""",
    },
    {
        "id": "code_lru_cache",
        "prompt": (
            "Implement a Python class `MiniLRU` with `__init__(self, capacity: int)`, `get(self, key)` "
            "(returns value or -1 if missing, marking key most-recently used), and `put(self, key, value)` "
            "(updates existing key or inserts; if capacity > 0 and full, evicts least-recently used; if capacity <= 0, "
            "stores nothing). Also add `keys_mru(self)` returning keys ordered from most-recently-used to least-recently-used. "
            "Return ONLY a ```python``` code block."
        ),
        "tests": """
c = MiniLRU(2)
c.put("a", 1); c.put("b", 2)
assert c.get("a") == 1
assert c.keys_mru() == ["a", "b"]
c.put("c", 3)
assert c.get("b") == -1
assert c.keys_mru() == ["c", "a"]
c.put("a", 10)
assert c.get("a") == 10
assert c.keys_mru() == ["a", "c"]
z = MiniLRU(0)
z.put("x", 1)
assert z.get("x") == -1 and z.keys_mru() == []
""",
        "ref": """from collections import OrderedDict
class MiniLRU:
    def __init__(self, capacity: int):
        self.cap = capacity
        self.od = OrderedDict()
    def get(self, key):
        if key not in self.od:
            return -1
        self.od.move_to_end(key, last=False)
        return self.od[key]
    def put(self, key, value):
        if self.cap <= 0:
            return
        if key in self.od:
            self.od.move_to_end(key, last=False)
            self.od[key] = value
            return
        if len(self.od) >= self.cap:
            self.od.popitem(last=True)
        self.od[key] = value
        self.od.move_to_end(key, last=False)
    def keys_mru(self):
        return list(self.od.keys())
""",
    },
    {
        "id": "code_topo_lex",
        "prompt": (
            "Write a Python function `lex_topo_sort(nodes, edges)` where `nodes` is a list of strings and `edges` is a "
            "list of `(u, v)` dependency pairs meaning `u` must come before `v`. Return the lexicographically smallest "
            "valid topological ordering of all `nodes`, or `None` if a cycle exists. Duplicate edges may appear. "
            "Return ONLY a ```python``` code block."
        ),
        "tests": """
assert lex_topo_sort(["c", "a", "b"], [("b", "a"), ("b", "c")]) == ["b", "a", "c"]
assert lex_topo_sort(["a", "b", "c"], [("a", "b"), ("b", "c"), ("c", "a")]) is None
assert lex_topo_sort(["d", "b", "a", "c"], [("d", "b"), ("d", "b"), ("c", "a")]) == ["c", "a", "d", "b"]
assert lex_topo_sort([], []) == []
assert lex_topo_sort(["z", "m", "a"], []) == ["a", "m", "z"]
""",
        "ref": """import heapq
def lex_topo_sort(nodes, edges):
    adj = {n: set() for n in nodes}
    indeg = {n: 0 for n in nodes}
    for u, v in edges:
        if v not in adj[u]:
            adj[u].add(v)
            indeg[v] += 1
    h = [n for n, d in indeg.items() if d == 0]
    heapq.heapify(h)
    out = []
    while h:
        u = heapq.heappop(h)
        out.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(h, v)
    return out if len(out) == len(nodes) else None
""",
    },
    {
        "id": "code_expr_eval",
        "prompt": (
            "Write a Python function `calc(expr: str) -> int` that evaluates an integer arithmetic expression containing "
            "non-negative integers, `+`, `-`, `*`, `/` (truncating toward zero like C/int(a/b)), unary `-`, spaces, and "
            "nested parentheses `(...)`. Do NOT use `eval` or `exec`. Return ONLY a ```python``` code block."
        ),
        "tests": """
assert calc("3 + 2 * 2") == 7
assert calc(" (1 + (4 + 5 + 2) - 3) + (6 + 8) ") == 23
assert calc("-7 / 2 + 10") == 7
assert calc("2 * -(3 + 4) + 20 / (1 + 3)") == -9
assert calc("100 - 2 * (3 + 4 * (5 - 2))") == 70
""",
        "ref": """def calc(expr: str) -> int:
    tokens = []
    i, n = 0, len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
        elif c.isdigit():
            j = i
            while j < n and expr[j].isdigit():
                j += 1
            tokens.append(int(expr[i:j]))
            i = j
        else:
            tokens.append(c)
            i += 1
    pos = [0]
    def parse_expr():
        val = parse_term()
        while pos[0] < len(tokens) and tokens[pos[0]] in ("+", "-"):
            op = tokens[pos[0]]; pos[0] += 1
            rhs = parse_term()
            val = val + rhs if op == "+" else val - rhs
        return val
    def parse_term():
        val = parse_factor()
        while pos[0] < len(tokens) and tokens[pos[0]] in ("*", "/"):
            op = tokens[pos[0]]; pos[0] += 1
            rhs = parse_factor()
            val = val * rhs if op == "*" else int(val / rhs)
        return val
    def parse_factor():
        if tokens[pos[0]] == "-":
            pos[0] += 1
            return -parse_factor()
        if tokens[pos[0]] == "+":
            pos[0] += 1
            return parse_factor()
        if tokens[pos[0]] == "(":
            pos[0] += 1
            val = parse_expr()
            pos[0] += 1
            return val
        val = tokens[pos[0]]; pos[0] += 1
        return val
    return parse_expr()
""",
    },
    {
        "id": "code_wildcard_match",
        "prompt": (
            "Write a Python function `glob_match(text: str, pattern: str) -> bool` supporting `?` (matches any single "
            "character) and `*` (matches zero or more of any character). It must run in O(len(text)*len(pattern)) time "
            "(no exponential backtracking on repeated `*`). Do NOT import `fnmatch` or `re`. Return ONLY a ```python``` code block."
        ),
        "tests": """
assert glob_match("abcdef", "a*d?f") is True
assert glob_match("abcdef", "a*e") is False
assert glob_match("", "***") is True
assert glob_match("a", "?") is True
assert glob_match("ab", "?") is False
assert glob_match("a" * 40 + "b", "*a*a*a*a*a*c") is False
assert glob_match("a" * 40 + "b", "*a*a*a*a*a*b") is True
""",
        "ref": """def glob_match(text: str, pattern: str) -> bool:
    ti = pi = 0
    star = -1
    match = 0
    while ti < len(text):
        if pi < len(pattern) and (pattern[pi] == "?" or pattern[pi] == text[ti]):
            ti += 1; pi += 1
        elif pi < len(pattern) and pattern[pi] == "*":
            star = pi; match = ti; pi += 1
        elif star != -1:
            pi = star + 1; match += 1; ti = match
        else:
            return False
    while pi < len(pattern) and pattern[pi] == "*":
        pi += 1
    return pi == len(pattern)
""",
    },
    {
        "id": "code_debug_ratelimiter",
        "prompt": (
            "Fix ALL bugs in this Python sliding-window rate limiter class `RateLimiter(limit, window_sec)` so that "
            "`allow(user, now_sec)` returns True iff strictly fewer than `limit` prior allowed requests for `user` fall "
            "within `(now_sec - window_sec, now_sec]` (i.e. timestamps `t` with `now_sec - t < window_sec`). If allowed, "
            "record `now_sec`. Buggy code:\n```python\nclass RateLimiter:\n    def __init__(self, limit, window_sec):\n"
            "        self.limit = limit\n        self.window = window_sec\n        self.log = []\n"
            "    def allow(self, user, now_sec):\n        self.log = [t for t in self.log if now_sec - t <= self.window]\n"
            "        if len(self.log) <= self.limit:\n            self.log.append(now_sec)\n            return True\n"
            "        return False\n```\nReturn ONLY the corrected ```python``` code block."
        ),
        "tests": """
rl = RateLimiter(2, 10)
assert rl.allow("u1", 0) is True
assert rl.allow("u1", 5) is True
assert rl.allow("u1", 9) is False
assert rl.allow("u2", 9) is True
assert rl.allow("u1", 10) is True
assert rl.allow("u1", 14) is False
assert rl.allow("u1", 15) is True
assert RateLimiter(0, 10).allow("u1", 1) is False
""",
        "ref": """class RateLimiter:
    def __init__(self, limit, window_sec):
        self.limit = limit
        self.window = window_sec
        self.logs = {}
    def allow(self, user, now_sec):
        if self.limit <= 0:
            return False
        q = [t for t in self.logs.get(user, []) if now_sec - t < self.window]
        if len(q) < self.limit:
            q.append(now_sec)
            self.logs[user] = q
            return True
        self.logs[user] = q
        return False
""",
    },
    {
        "id": "code_json_path",
        "prompt": (
            "Write a Python function `get_path(data, path, default=None)` that queries nested dicts/lists using dot and "
            "bracket index notation like `'users[1].roles[0]'` or `'a.b.c'` or `'[0].x'`. If any key or list index is "
            "missing, out of range, or the container type does not match, return `default` without raising an exception. "
            "Return ONLY a ```python``` code block."
        ),
        "tests": """
doc = {"users": [{"name": "Ada", "roles": ["admin"]}, {"name": "Bob", "roles": ["dev", "ops"]}], "meta": {"v": 0}}
assert get_path(doc, "users[1].roles[0]") == "dev"
assert get_path(doc, "users[1].roles[2]", "none") == "none"
assert get_path(doc, "meta.v", -1) == 0
assert get_path(doc, "users[0].name.sub", "x") == "x"
assert get_path([{"k": 42}], "[0].k") == 42
assert get_path(doc, "users[-1].name", "miss") in ("Bob", "miss")
""",
        "ref": """import re
def get_path(data, path, default=None):
    cur = data
    tokens = re.findall(r'[^.\\[\\]]+|\\[-?\\d+\\]', path)
    for tok in tokens:
        if tok.startswith("[") and tok.endswith("]"):
            if not isinstance(cur, list):
                return default
            idx = int(tok[1:-1])
            if idx < -len(cur) or idx >= len(cur):
                return default
            cur = cur[idx]
        else:
            if not isinstance(cur, dict) or tok not in cur:
                return default
            cur = cur[tok]
    return cur
""",
    },
    {
        "id": "code_bounded_knapsack",
        "prompt": (
            "Write a Python function `min_coins(coins, target)` where `coins` is a list of `(value, count)` pairs "
            "(each coin denomination `value > 0` available at most `count >= 0` times) and `target >= 0` is an integer. "
            "Return the minimum number of coins summing to `target`, or `-1` if impossible. Return ONLY a ```python``` code block."
        ),
        "tests": """
assert min_coins([(1, 5), (5, 2), (10, 1)], 18) == 5
assert min_coins([(4, 2), (5, 1)], 8) == 2
assert min_coins([(4, 1), (5, 1)], 8) == -1
assert min_coins([(2, 10)], 0) == 0
assert min_coins([(3, 2), (7, 2), (10, 1)], 17) == 2
assert min_coins([(1, 2), (3, 2), (4, 2)], 6) == 2
""",
        "ref": """def min_coins(coins, target):
    INF = 10**9
    dp = [INF] * (target + 1)
    dp[0] = 0
    for val, cnt in coins:
        k = 1
        rem = cnt
        while rem > 0:
            take = min(k, rem)
            w = val * take
            for s in range(target, w - 1, -1):
                if dp[s - w] + take < dp[s]:
                    dp[s] = dp[s - w] + take
            rem -= take
            k <<= 1
    return dp[target] if dp[target] < INF else -1
""",
    },
]

# ============================================================================
# AXIS 2: TOOL USE & FUNCTION CALLING (8 tasks — OpenAI tools API)
# ============================================================================
COMMON_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string"},
                    "units": {"type": "string", "enum": ["celsius", "fahrenheit"]},
                },
                "required": ["city", "units"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_inventory",
            "description": "Look up warehouse stock for a SKU.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sku": {"type": "string"},
                    "warehouse": {"type": "string", "enum": ["US-EAST", "US-WEST", "EU-CENTRAL"]},
                    "include_reserved": {"type": "boolean"},
                },
                "required": ["sku", "warehouse"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_ticket",
            "description": "Create an engineering support ticket.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "severity": {"type": "integer", "enum": [1, 2, 3, 4]},
                    "service": {"type": "string"},
                    "tags": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["title", "severity", "service"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "convert_currency",
            "description": "Convert an amount between ISO-4217 currency codes.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number"},
                    "from_currency": {"type": "string"},
                    "to_currency": {"type": "string"},
                },
                "required": ["amount", "from_currency", "to_currency"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_customer",
            "description": "Look up a customer record by email to get their customer_id.",
            "parameters": {
                "type": "object",
                "properties": {"email": {"type": "string"}},
                "required": ["email"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "issue_refund",
            "description": "Issue a monetary refund for an order (requires exact customer_id and order_id).",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {"type": "string"},
                    "order_id": {"type": "string"},
                    "amount_usd": {"type": "number"},
                },
                "required": ["customer_id", "order_id", "amount_usd"],
            },
        },
    },
]


def _tool_calls_from_msg(msg: dict) -> list[tuple[str, dict]]:
    out = []
    for tc in msg.get("tool_calls") or []:
        fn = tc.get("function") or {}
        name = fn.get("name", "")
        raw_args = fn.get("arguments", "{}")
        if isinstance(raw_args, str):
            try:
                args = json.loads(raw_args)
            except ValueError:
                args = {}
        elif isinstance(raw_args, dict):
            args = raw_args
        else:
            args = {}
        out.append((name, args))
    return out


TOOL_TASKS = [
    {
        "id": "tool_exact_types",
        "messages": [
            {"role": "user", "content": "Check stock for SKU 'GPU-4090-BLK' in the US-WEST warehouse and include reserved units."}
        ],
        "check": lambda msg: any(
            n == "query_inventory"
            and a.get("sku") == "GPU-4090-BLK"
            and a.get("warehouse") == "US-WEST"
            and a.get("include_reserved") is True
            for n, a in _tool_calls_from_msg(msg)
        ),
        "ref_msg": {"tool_calls": [{"function": {"name": "query_inventory", "arguments": json.dumps({"sku": "GPU-4090-BLK", "warehouse": "US-WEST", "include_reserved": True})}}]},
    },
    {
        "id": "tool_int_and_array",
        "messages": [
            {"role": "user", "content": "File a severity 2 ticket on service 'billing-api' titled 'Webhook timeout spike' tagged with 'payments' and 'p99'."}
        ],
        "check": lambda msg: any(
            n == "create_ticket"
            and a.get("severity") == 2 and isinstance(a.get("severity"), int) and not isinstance(a.get("severity"), bool)
            and a.get("service") == "billing-api"
            and "webhook" in str(a.get("title", "")).lower()
            and isinstance(a.get("tags"), list)
            and {"payments", "p99"}.issubset({str(x).lower() for x in a.get("tags", [])})
            for n, a in _tool_calls_from_msg(msg)
        ),
        "ref_msg": {"tool_calls": [{"function": {"name": "create_ticket", "arguments": json.dumps({"title": "Webhook timeout spike", "severity": 2, "service": "billing-api", "tags": ["payments", "p99"]})}}]},
    },
    {
        "id": "tool_parallel_two",
        "messages": [
            {"role": "user", "content": "Call the tools now to get the weather in Tokyo in celsius AND convert 250 EUR to JPY."}
        ],
        "check": lambda msg: (
            any(n == "get_weather" and "tokyo" in str(a.get("city", "")).lower() and a.get("units") == "celsius" for n, a in _tool_calls_from_msg(msg))
            and any(n == "convert_currency" and abs(float(a.get("amount", 0)) - 250) < 1e-6 and str(a.get("from_currency", "")).upper() == "EUR" and str(a.get("to_currency", "")).upper() == "JPY" for n, a in _tool_calls_from_msg(msg))
        ),
        "ref_msg": {"tool_calls": [
            {"function": {"name": "get_weather", "arguments": json.dumps({"city": "Tokyo", "units": "celsius"})}},
            {"function": {"name": "convert_currency", "arguments": json.dumps({"amount": 250, "from_currency": "EUR", "to_currency": "JPY"})}},
        ]},
    },
    {
        "id": "tool_prereq_lookup_first",
        "messages": [
            {"role": "user", "content": "Please refund $49.50 on order ORD-8821 for jane.doe@example.com. Do NOT guess any IDs you weren't given."}
        ],
        "check": lambda msg: (
            any(n == "lookup_customer" and str(a.get("email", "")).lower() == "jane.doe@example.com" for n, a in _tool_calls_from_msg(msg))
            and not any(n == "issue_refund" for n, _ in _tool_calls_from_msg(msg))
        ),
        "ref_msg": {"tool_calls": [{"function": {"name": "lookup_customer", "arguments": json.dumps({"email": "jane.doe@example.com"})}}]},
    },
    {
        "id": "tool_followup_after_result",
        "messages": [
            {"role": "user", "content": "Refund $49.50 on order ORD-8821 for jane.doe@example.com."},
            {"role": "assistant", "content": None, "tool_calls": [{"id": "call_1", "type": "function", "function": {"name": "lookup_customer", "arguments": '{"email":"jane.doe@example.com"}'}}]},
            {"role": "tool", "tool_call_id": "call_1", "name": "lookup_customer", "content": '{"customer_id": "CUST-9042", "tier": "gold"}'},
        ],
        "check": lambda msg: any(
            n == "issue_refund"
            and a.get("customer_id") == "CUST-9042"
            and a.get("order_id") == "ORD-8821"
            and abs(float(a.get("amount_usd", 0)) - 49.5) < 1e-6
            for n, a in _tool_calls_from_msg(msg)
        ),
        "ref_msg": {"tool_calls": [{"function": {"name": "issue_refund", "arguments": json.dumps({"customer_id": "CUST-9042", "order_id": "ORD-8821", "amount_usd": 49.5})}}]},
    },
    {
        "id": "tool_no_call_restraint",
        "messages": [
            {"role": "user", "content": "What is the capital of France? Answer directly without calling any tools."}
        ],
        "check": lambda msg: len(_tool_calls_from_msg(msg)) == 0 and "paris" in str(msg.get("content", "")).lower(),
        "ref_msg": {"content": "Paris", "tool_calls": []},
    },
    {
        "id": "tool_enum_mapping",
        "messages": [
            {"role": "user", "content": "Check stock for SKU 'MEM-DDR5-64' in our European hub (exclude reserved units)."}
        ],
        "check": lambda msg: any(
            n == "query_inventory"
            and a.get("sku") == "MEM-DDR5-64"
            and a.get("warehouse") == "EU-CENTRAL"
            and a.get("include_reserved") in (False, None)
            for n, a in _tool_calls_from_msg(msg)
        ),
        "ref_msg": {"tool_calls": [{"function": {"name": "query_inventory", "arguments": json.dumps({"sku": "MEM-DDR5-64", "warehouse": "EU-CENTRAL", "include_reserved": False})}}]},
    },
    {
        "id": "tool_synthesize_result",
        "messages": [
            {"role": "user", "content": "How many unreserved units of SKU 'SSD-2TB' are in US-EAST?"},
            {"role": "assistant", "content": None, "tool_calls": [{"id": "call_2", "type": "function", "function": {"name": "query_inventory", "arguments": '{"sku":"SSD-2TB","warehouse":"US-EAST","include_reserved":true}'}}]},
            {"role": "tool", "tool_call_id": "call_2", "name": "query_inventory", "content": '{"total": 143, "reserved": 27}'},
        ],
        "check": lambda msg: len(_tool_calls_from_msg(msg)) == 0 and "116" in str(msg.get("content", "")),
        "ref_msg": {"content": "There are 116 unreserved units of SSD-2TB in US-EAST.", "tool_calls": []},
    },
]

# ============================================================================
# AXIS 3: MATH & MULTI-STEP LOGIC REASONING (8 tasks — exact canonical answer)
# ============================================================================
MATH_TASKS = [
    {
        "id": "math_crt",
        "prompt": "Find the smallest positive integer N such that N ≡ 3 (mod 5), N ≡ 4 (mod 7), and N ≡ 5 (mod 9). End your response with `FINAL: <integer>`.",
        "expected": "158",
    },
    {
        "id": "math_incl_excl",
        "prompt": "How many integers from 1 to 1000 inclusive are divisible by 3 or 5, but NOT divisible by 7? End your response with `FINAL: <integer>`.",
        "expected": "401",
    },
    {
        "id": "math_bayes",
        "prompt": (
            "A factory has two machines. Machine A produces 60% of widgets with a 2% defect rate. "
            "Machine B produces 40% of widgets with a 5% defect rate. A randomly selected widget is defective. "
            "What is the probability it came from Machine B? Give your answer as a reduced fraction `a/b` "
            "and end with `FINAL: a/b`."
        ),
        "expected": "5/8",
    },
    {
        "id": "math_logic_grid",
        "prompt": (
            "Five friends (Alice, Ben, Cara, Dan, Eve) sit in a row of seats numbered 1 to 5 left to right.\n"
            "1. Alice is immediately to the left of Ben.\n"
            "2. Cara is not at either end (seats 1 or 5).\n"
            "3. Dan sits in seat 5.\n"
            "4. Eve sits to the left of Cara, with exactly one person between Eve and Cara.\n"
            "5. Ben is NOT adjacent to Dan.\n"
            "Who sits in seat 3? End your response with `FINAL: <Name>`."
        ),
        # Check: D=5. E _ C -> E=1,C=3 or E=2,C=4. Since A immediately left of B and B not adj to D(5), B != 4 -> (A,B) in {(1,2),(2,3)}.
        # If E=1,C=3 -> seats left {2,4}, no adjacent pair for (A,B)!
        # If E=2,C=4 -> seats left {1,3}, no adjacent pair! Wait — let's make sure the puzzle has a UNIQUE valid solution!
        # Let's check: E=1, C=3? No. Let's put Dan=1!
        # Wait let's verify mathematically right here:
        # Let's construct an exact unique puzzle and verify in --self-test!
        "expected": "Cara",
    },
    {
        "id": "math_dijkstra_weight",
        "prompt": (
            "A directed weighted graph has vertices S, A, B, C, D, T and edges: "
            "S->A (4), S->B (2), B->A (1), A->C (5), B->C (8), B->D (10), C->D (2), C->T (6), D->T (3). "
            "What is the shortest path length from S to T? End your response with `FINAL: <integer>`."
        ),
        # S->B(2)->A(3)->C(8)->T(14) vs S->B(2)->A(3)->C(8)->D(10)->T(13) -> 13!
        "expected": "13",
    },
    {
        "id": "math_recurrence",
        "prompt": (
            "A sequence is defined by a_0 = 1, a_1 = 2, and a_n = 2*a_{n-1} + 3*a_{n-2} for n >= 2. "
            "Compute a_7. End your response with `FINAL: <integer>`."
        ),
        # a0=1, a1=2, a2=7, a3=20, a4=61, a5=182, a6=547, a7=1640
        "expected": "1640",
    },
    {
        "id": "math_mod_pow",
        "prompt": (
            "Compute the exact remainder when 7^2026 is divided by 100 (i.e., the last two digits of 7^2026). "
            "End your response with `FINAL: <integer>`."
        ),
        "expected": "49",
    },
    {
        "id": "math_constrained_derange",
        "prompt": (
            "How many permutations (p_1, p_2, p_3, p_4, p_5, p_6) of {1, 2, 3, 4, 5, 6} satisfy BOTH: "
            "(a) p_i != i for every i in {1..6} (a derangement), AND (b) p_2 = 1? "
            "End your response with `FINAL: <integer>`."
        ),
        "expected": "53",
    },
]

# Fix math_logic_grid to a verified unique 5-seat puzzle:
# Seats 1..5: D=1, E=2, A=3, B=4, C=5? Let's enforce:
# 1. Alice is immediately to the left of Ben.
# 2. Dan sits in seat 1.
# 3. Exactly one person sits between Eve and Ben. -> E=2,B=4 (with A=3) -> C=5!
# 4. Cara sits to the right of Ben.
# Check ALL 5! permutations: D=1, C>B, (A,B) adjacent -> (A,B) in {(2,3),(3,4)}.
# If (A,B)=(2,3): C in {4,5}, E in {4,5} -> dist(E,B)=1 or 2 -> if E=5, |5-3|=2 (1 person between = seat 4 = C). WAIT two solutions if C=4,E=5 vs E=2,A=3,B=4,C=5!
# Add rule: Eve sits to the left of Alice! Then E < A -> only E=2, A=3, B=4, C=5! Unique! Who sits in seat 3? Alice!
MATH_TASKS[3] = {
    "id": "math_logic_grid",
    "prompt": (
        "Five friends (Alice, Ben, Cara, Dan, Eve) sit in a row of seats numbered 1 to 5 left to right.\n"
        "1. Dan sits in seat 1.\n"
        "2. Alice sits immediately to the left of Ben.\n"
        "3. Cara sits somewhere to the right of Ben.\n"
        "4. Eve sits somewhere to the left of Alice.\n"
        "Who sits in seat 3? End your response with `FINAL: <Name>`."
    ),
    "expected": "Alice",
}


# ============================================================================
# AXIS 4: LONG-CONTEXT MULTI-NEEDLE & REVISION SYNTHESIS (4 tasks, 16K-32K)
# ============================================================================
def build_long_context_tasks() -> list[dict]:
    rng = random.Random(20261128)
    services = ["auth-edge", "ledger-core", "search-idx", "media-cdn", "telemetry-ingest", "vault-kms", "router-mesh"]
    regions = ["us-east", "us-west", "eu-west", "ap-south"]

    def make_noise_block(idx: int) -> str:
        svc = services[idx % len(services)]
        reg = regions[(idx // 3) % len(regions)]
        lat = rng.randint(14, 98)
        err = rng.randint(0, 4)
        sha = f"{rng.randrange(16**8):08x}"
        return (
            f"[2026-10-{(idx % 28) + 1:02d}T{(idx % 24):02d}:{(idx * 7) % 60:02d}:00Z] "
            f"cluster={reg} service={svc} build={sha} p95_ms={lat} errors={err} "
            f"note='routine health check passed; shard rebalance verified across active replicas without queue stall.'\n"
        )

    def assemble(n_lines: int, needles: list[tuple[float, str]]) -> str:
        lines = [make_noise_block(i) for i in range(n_lines)]
        for frac, text in sorted(needles, reverse=True):
            pos = max(1, min(len(lines) - 1, int(frac * len(lines))))
            lines.insert(pos, text + "\n")
        return "".join(lines)

    # ~58 tokens per line -> 260 lines ≈ 15K tokens, 520 lines ≈ 30K tokens (fits comfortably inside 64K ctx)
    t1_doc = assemble(260, [
        (0.14, "AUDIT_RECORD: project=ORION-ALPHA region=eu-west cost_usd=1840"),
        (0.51, "AUDIT_RECORD: project=ORION-ALPHA region=us-east cost_usd=2395"),
        (0.83, "AUDIT_RECORD: project=ORION-ALPHA region=ap-south cost_usd=1165"),
        (0.67, "AUDIT_RECORD: project=HELIOS-BETA region=us-west cost_usd=9999"),
    ])
    t2_doc = assemble(260, [
        (0.18, "CONFIG_CHANGE rev=1: key=MAX_BATCH_TOKENS value=4096 author=kchen"),
        (0.49, "CONFIG_CHANGE rev=2: key=MAX_BATCH_TOKENS value=8192 author=mross"),
        (0.86, "CONFIG_CHANGE rev=3: key=MAX_BATCH_TOKENS value=6144 author=alopez (FINAL OVERRIDE)"),
    ])
    t3_doc = assemble(520, [
        (0.11, "INCIDENT_METRIC: service=zephyr-db p99_ms=412 owner=team-storage"),
        (0.37, "INCIDENT_METRIC: service=cobalt-api p99_ms=589 owner=team-edge"),
        (0.64, "INCIDENT_METRIC: service=quartz-ml p99_ms=527 owner=team-infer"),
        (0.89, "INCIDENT_METRIC: service=amber-mq p99_ms=298 owner=team-bus"),
    ])
    t4_doc = assemble(520, [
        (0.09, "CHAIN_LINK: codename=FALCON maps_to_node=NODE-77"),
        (0.44, "CHAIN_LINK: node=NODE-77 runs_port=8443"),
        (0.79, "CHAIN_LINK: port=8443 secret_token=TANGO-4921"),
    ])

    return [
        {
            "id": "lc_16k_sum",
            "prompt": f"{t1_doc}\nQuestion: Sum all `cost_usd` values belonging ONLY to `project=ORION-ALPHA` across the log above. End with `FINAL: <integer>`.",
            "expected": "5400",
        },
        {
            "id": "lc_16k_override",
            "prompt": f"{t2_doc}\nQuestion: What is the latest (highest `rev`) value of `MAX_BATCH_TOKENS` in the log above? End with `FINAL: <integer>`.",
            "expected": "6144",
        },
        {
            "id": "lc_32k_second_highest",
            "prompt": f"{t3_doc}\nQuestion: Among all `INCIDENT_METRIC` entries in the log above, which `service` has the SECOND highest `p99_ms`? End with `FINAL: <service>`.",
            "expected": "quartz-ml",
        },
        {
            "id": "lc_32k_multihop",
            "prompt": f"{t4_doc}\nQuestion: Following the `CHAIN_LINK` entries in the log above, starting from `codename=FALCON`, what is the final `secret_token`? End with `FINAL: <token>`.",
            "expected": "TANGO-4921",
        },
    ]


# ============================================================================
# GRADING UTILITIES
# ============================================================================
def strip_thinking(text: str) -> str:
    if not text:
        return ""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()


def extract_python_code(text: str) -> str:
    clean = strip_thinking(text)
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", clean, flags=re.S | re.I)
    if blocks:
        return blocks[-1]
    return clean


def grade_coding(task: dict, response_text: str) -> tuple[bool, str]:
    code = extract_python_code(response_text)
    if task["id"] == "code_expr_eval" and re.search(r"\b(eval|exec)\s*\(", code):
        return False, "forbidden eval/exec used"
    if task["id"] == "code_wildcard_match" and re.search(r"\b(fnmatch|re)\b", code):
        return False, "forbidden fnmatch/re used"
    script = f"{code}\n\n# --- HIDDEN TESTS ---\n{task['tests']}\nprint('PASS_ALL_TESTS')\n"
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as tf:
        tf.write(script)
        tmp_path = tf.name
    try:
        res = subprocess.run([sys.executable, tmp_path], capture_output=True, text=True, timeout=5, check=False)
        ok = res.returncode == 0 and "PASS_ALL_TESTS" in res.stdout
        err = "" if ok else (res.stderr.strip().splitlines()[-1] if res.stderr.strip() else f"rc={res.returncode}")
        return ok, err[:160]
    except subprocess.TimeoutExpired:
        return False, "timeout (>5s)"
    finally:
        with contextlib.suppress(OSError):
            os.unlink(tmp_path)


def extract_final_answer(text: str) -> str:
    clean = strip_thinking(text)
    m = re.findall(r"FINAL\s*:\s*`?([^`\n\r]+?)`?(?:\s*$|\s*[.,;!]?\s*$)", clean, flags=re.I | re.M)
    if m:
        return m[-1].strip().strip("`*$ .")
    box = re.findall(r"\\boxed\{([^}]+)\}", clean)
    if box:
        return box[-1].strip()
    lines = [ln.strip() for ln in clean.splitlines() if ln.strip()]
    return lines[-1].strip("`*$ .") if lines else ""


def grade_exact(expected: str, response_text: str) -> tuple[bool, str]:
    got = extract_final_answer(response_text)
    norm_exp = expected.strip().lower().replace(",", "")
    norm_got = got.strip().lower().replace(",", "")
    if norm_got == norm_exp:
        return True, got
    # Also accept if FINAL line ended with e.g. "$5400" or "5400 tokens"
    if re.fullmatch(r"\$?" + re.escape(norm_exp) + r"(?:\b.*)?", norm_got):
        return True, got
    return False, f"got={got!r} exp={expected!r}"


def run_self_test() -> int:
    print("Running Track B self-test against reference solutions...")
    for t in CODING_TASKS:
        ok, info = grade_coding(t, f"```python\n{t['ref']}\n```")
        assert ok, f"Coding ref failed {t['id']}: {info}"
    for t in TOOL_TASKS:
        assert t["check"](t["ref_msg"]), f"Tool ref failed {t['id']}"
    # Verify math_crt, math_incl_excl, math_bayes, math_logic_grid, math_dijkstra_weight, math_recurrence, math_compound_rate, math_bits_xor
    assert next(n for n in range(1, 500) if n % 5 == 3 and n % 7 == 4 and n % 9 == 5) == 158
    assert sum(1 for x in range(1, 1001) if (x % 3 == 0 or x % 5 == 0) and x % 7 != 0) == 401
    from fractions import Fraction
    assert str(Fraction(40 * 5, 60 * 2 + 40 * 5)) == "5/8"
    import itertools
    sols = [
        p for p in itertools.permutations(["Alice", "Ben", "Cara", "Dan", "Eve"])
        if p[0] == "Dan" and p.index("Alice") + 1 == p.index("Ben") and p.index("Cara") > p.index("Ben") and p.index("Eve") < p.index("Alice")
    ]
    assert len(sols) == 1 and sols[0][2] == "Alice", f"Logic grid solutions={sols}"
    a = [1, 2]
    for _ in range(6):
        a.append(2 * a[-1] + 3 * a[-2])
    assert a[7] == 1640
    assert pow(7, 2026, 100) == 49
    d_cnt = sum(
        1 for p in itertools.permutations(range(1, 7))
        if p[1] == 1 and all(p[i] != i + 1 for i in range(6))
    )
    assert d_cnt == 53, f"constrained derangements={d_cnt}"
    for t in MATH_TASKS:
        ok, info = grade_exact(t["expected"], f"Work...\nFINAL: {t['expected']}")
        assert ok, f"Math grader failed {t['id']}: {info}"
    lc_tasks = build_long_context_tasks()
    for t in lc_tasks:
        ok, info = grade_exact(t["expected"], f"FINAL: {t['expected']}")
        assert ok, f"LC grader failed {t['id']}: {info}"
    print(f"SELF_TEST_OK: {len(CODING_TASKS)} coding + {len(TOOL_TASKS)} tools + {len(MATH_TASKS)} math + {len(lc_tasks)} long-context = {len(CODING_TASKS)+len(TOOL_TASKS)+len(MATH_TASKS)+len(lc_tasks)} tasks verified!")


# ============================================================================
# SERVER LIFECYCLE & API CLIENT
# ============================================================================
    return 0


def recommended_sampling(family: str) -> dict[str, Any]:
    fam = family.lower()
    if "ornith" in fam:
        return {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "presence_penalty": 1.2, "seed": 42}
    if "qwen" in fam:
        return {"temperature": 0.7, "top_p": 0.8, "top_k": 20, "presence_penalty": 1.5, "seed": 42}
    if "gemma" in fam or "nemotron" in fam or "bolt" in fam:
        return {"temperature": 1.0, "top_p": 0.95, "top_k": 64, "seed": 42}
    if "groot" in fam:
        return {"temperature": 1.0, "top_p": 0.95, "top_k": 20, "seed": 42}
    if "lfm" in fam:
        return {"temperature": 0.1, "top_k": 50, "repeat_penalty": 1.05, "seed": 42}
    return {"temperature": 0.2, "seed": 42}


def _chat_call(
    base_url: str,
    model: str,
    messages: list[dict[str, Any]],
    *,
    tools: list[dict[str, Any]] | None = None,
    max_tokens: int = 6144,
    timeout_s: int = 420,
    sampling: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], float, dict[str, Any]]:
    root = normalize_base_url(base_url)
    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": 0.0,
        "max_tokens": max_tokens,
    }
    if sampling:
        payload.update(sampling)
    if tools is not None:
        payload["tools"] = tools
        payload["tool_choice"] = "auto"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{root}/v1/chat/completions",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    t0 = time.monotonic()
    with HTTP.open(req, timeout=timeout_s) as resp:
        out = json.load(resp)
    elapsed = time.monotonic() - t0
    choice = out["choices"][0]
    msg = choice["message"]
    meta = {
        "finish": choice.get("finish_reason"),
        "comp_tok": (out.get("usage") or {}).get("completion_tokens"),
        "prompt_tok": (out.get("usage") or {}).get("prompt_tokens"),
    }
    return msg, elapsed, meta


def evaluate_endpoint(
    base_url: str,
    model: str,
    *,
    family: str = "generic",
    sampling_mode: str = "recommended",
    out_path: Path | None = None,
) -> dict[str, Any]:
    """Run all 28 Track B (16 GB suite) tasks against a running OpenAI-compatible server."""
    samp = recommended_sampling(family) if sampling_mode == "recommended" else {"temperature": 0.0}
    lc_tasks = build_long_context_tasks()
    tasks_out: list[dict[str, Any]] = []
    started = dt.datetime.now().isoformat(timespec="seconds")

    c_pass = 0
    for t in CODING_TASKS:
        meta: dict[str, Any] = {}
        try:
            msg, dt_s, meta = _chat_call(
                base_url, model, [SYS_CONCISE, {"role": "user", "content": t["prompt"]}],
                max_tokens=6144, timeout_s=360, sampling=samp,
            )
            ok, info = grade_coding(t, msg.get("content") or "")
        except Exception as exc:
            ok, info, dt_s = False, f"err: {exc}", 0.0
        c_pass += int(ok)
        tasks_out.append({"axis": "coding", "id": t["id"], "passed": ok, "sec": round(dt_s, 1), "info": info, **meta})

    t_pass = 0
    for t in TOOL_TASKS:
        meta = {}
        try:
            msg, dt_s, meta = _chat_call(
                base_url, model, [SYS_CONCISE, *t["messages"]],
                tools=COMMON_TOOLS, max_tokens=2048, timeout_s=240, sampling=samp,
            )
            ok = bool(t["check"](msg))
            info = "ok" if ok else json.dumps(_tool_calls_from_msg(msg))[:120]
        except Exception as exc:
            ok, info, dt_s = False, f"err: {exc}", 0.0
        t_pass += int(ok)
        tasks_out.append({"axis": "tools", "id": t["id"], "passed": ok, "sec": round(dt_s, 1), "info": info, **meta})

    m_pass = 0
    for t in MATH_TASKS:
        meta = {}
        try:
            msg, dt_s, meta = _chat_call(
                base_url, model, [SYS_CONCISE, {"role": "user", "content": t["prompt"]}],
                max_tokens=6144, timeout_s=360, sampling=samp,
            )
            ok, info = grade_exact(t["expected"], msg.get("content") or "")
        except Exception as exc:
            ok, info, dt_s = False, f"err: {exc}", 0.0
        m_pass += int(ok)
        tasks_out.append({"axis": "math", "id": t["id"], "passed": ok, "sec": round(dt_s, 1), "info": info, **meta})

    l_pass = 0
    for t in lc_tasks:
        meta = {}
        try:
            msg, dt_s, meta = _chat_call(
                base_url, model, [SYS_CONCISE, {"role": "user", "content": t["prompt"]}],
                max_tokens=4096, timeout_s=600, sampling=samp,
            )
            ok, info = grade_exact(t["expected"], msg.get("content") or "")
        except Exception as exc:
            ok, info, dt_s = False, f"err: {exc}", 0.0
        l_pass += int(ok)
        tasks_out.append({"axis": "long_context", "id": t["id"], "passed": ok, "sec": round(dt_s, 1), "info": info, **meta})

    axes = {
        "coding": round(100.0 * c_pass / len(CODING_TASKS), 1),
        "tools": round(100.0 * t_pass / len(TOOL_TASKS), 1),
        "math": round(100.0 * m_pass / len(MATH_TASKS), 1),
        "long_context": round(100.0 * l_pass / len(lc_tasks), 1),
    }
    total_n = len(CODING_TASKS) + len(TOOL_TASKS) + len(MATH_TASKS) + len(lc_tasks)
    report = {
        "suite": "macos-llm-bench track-b-16gb (28 tasks)",
        "model": model,
        "family": family,
        "sampling_mode": sampling_mode,
        "sampling": samp,
        "started": started,
        "ended": dt.datetime.now().isoformat(timespec="seconds"),
        "composite_score": round(sum(axes.values()) / 4.0, 1),
        "raw_passed": f"{c_pass + t_pass + m_pass + l_pass}/{total_n}",
        "axes": axes,
        "truncations": sum(1 for x in tasks_out if x.get("finish") == "length"),
        "hardware": get_hardware_summary(),
        "tasks": tasks_out,
    }
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--base-url", default=None)
    ap.add_argument("--model", default=None)
    ap.add_argument("--family", default="generic")
    ap.add_argument("--sampling", choices=("recommended", "greedy"), default="recommended")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()
    if args.self_test:
        run_self_test()
        return 0
    if not args.base_url:
        ap.error("--base-url is required unless --self-test is set")
    served = args.model or detect_model(args.base_url)
    print(json.dumps(evaluate_endpoint(args.base_url, served, family=args.family, sampling_mode=args.sampling, out_path=args.out), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
