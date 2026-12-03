"""Triage rules for the inference section. Edit this file, no code changes needed.

DOMAINS: where an item belongs (an item can sit in several).
ACTIONS: what Ash should do with it (an item can carry several; "read" is the default).
All keywords are lowercase substrings matched against title + summary + source.
Env overrides: TRIAGE_RULES_JSON=path to a JSON file with the same two keys.
"""
import json
import os

DOMAINS = {
    "locallama": {"label": "LocalLLaMA / local inference",
                  "keywords": ["localllama", "locallm", "local llm", "local ai", "gguf", "llama.cpp",
                               "ollama", "lm studio", "quantiz", "vllm", "sglang", "exllama", "mlx",
                               "tok/s", "tokens/s", "t/s", "kv cache", "speculative decoding",
                               "inference engine", "basalt", "avalon", "hipfire"]},
    "harness": {"label": "Harnesses (Antigravity / Claude Code / Codex)",
                "keywords": ["antigravity", "agy cli", "claude code", "codex", "opencode", "command code",
                             "gemini cli", "aider", "cline", "mcp server", "agent harness",
                             "coding agent", "app-server", "subagent"]},
    "cuda": {"label": "CUDA / NVIDIA",
             "keywords": ["cuda", "nvidia", "blackwell", "rtx 50", "5090", "5060", "3080", "tensorrt",
                          "nvfp4", "cutlass", "triton", "sm_120", "sm120"]},
    "rocm": {"label": "ROCm / AMD",
             "keywords": ["rocm", "hipblas", "hipfire", "gfx1100", "gfx906", "gfx12", "7900 xtx", "rdna",
                          "mi50", "mi100", "mi300", "radeon", "vulkan", "amd gpu"]},
    "v100": {"label": "V100 / older datacenter GPUs",
             "keywords": ["v100", "p100", "p40", "sxm2", "mi25", "sm_70", "sm70"]},
}

ACTIONS = {
    "read": {"label": "Read", "keywords": []},  # fallback when nothing else matches
    "repo": {"label": "Repo to fork (pin version + README)",
             "keywords": ["github.com/", "open-source", "open source", "github repo", "fork of",
                          "released", "v0.", "v1.", "pull request"]},
    "debunk": {"label": "Debunk / verify claims",
               "keywords": ["claims", "claimed", "faster than", "x faster", "beats", "outperform",
                            "breakthrough", "unverified", "10x", "100x", "sota",
                            "% faster", "% better", "game changer", "insane"]},
    "test": {"label": "Test on my box",
             "keywords": ["benchmark", "bench", "tok/s", "tokens/s", "t/s", "how to run", "guide",
                          "tutorial", "runbook", "reproduce", "my results", "tested on",
                          "5090", "7900 xtx", "3080", "v100"]},
    "engine": {"label": "Inference-engine re-iteration",
               "keywords": ["kernel", "cuda graph", "flash attention", "flashattention", "kv cache",
                            "speculative", "dflash", "quant", "iq3", "nvfp4", "mxfp4", "fused",
                            "paged attention", "scheduler", "llama.cpp", "basalt", "hipfire", "vllm",
                            "sglang", "exllama", "pr #"]},
}

# Debunk and test need these domains/signals to be worth tagging on weak keywords.
# Items with no domain keyword at all are NOT placed in the inference section.
MIN_DOMAIN_HITS = 1

# Weak keywords only count when an inference-context word is also present, so general
# hardware/business news ("Nvidia CEO testifies") stays out of the inference section.
WEAK = ["nvidia", "radeon", "amd gpu", "vulkan", "blackwell", "rtx 50", "5090", "5060", "3080",
        "7900 xtx", "rdna", "triton", "mlx", "mi300", "rocm hardware", "cursor", "codex"]
CONTEXT = ["llm", "inference", "model", "tok/s", "tokens/s", "t/s", "quant", "gguf", "local ai",
           "kernel", "cuda", "rocm", "vram", "token", "agent", "benchmark", "llama"]

# When a source-tagged item (e.g. from a Reddit ingest) has no domain keyword hit, fall
# back to the domain implied by its source. Keys are lowercase source names.
SOURCE_DOMAIN = {"r/locallama": "locallama", "r/localllm": "locallama", "r/localaiservers": "locallama",
                 "r/vllm": "locallama", "r/rocm": "rocm", "r/cuda": "cuda", "r/nvidia": "cuda",
                 "r/amd_mi50": "rocm", "r/homelab": "locallama"}

# Subreddits the logged-out browser job reads (every 10 min, one page each, jittered).
# The job fetches this list from /api/inference-config, so editing it here is enough.
REDDIT_SUBS = ["LocalLLaMA", "LocalLLM", "ROCm", "LocalAIServers", "vllm", "CUDA"]
REDDIT_POLL_MINUTES = 10

# Extra public feeds for the inference section (no Reddit here; Reddit arrives via the
# logged-out browser ingest, POST /api/ingest with topics ["inference"]).
EXTRA_FEEDS = [
    {"name": "llama.cpp releases", "url": "https://github.com/ggml-org/llama.cpp/releases.atom",
     "topics": ["inference"], "mode": "all", "poll_minutes": 30},
    {"name": "vLLM releases", "url": "https://github.com/vllm-project/vllm/releases.atom",
     "topics": ["inference"], "mode": "all", "poll_minutes": 60},
    {"name": "HN search: llama.cpp", "url": "https://hnrss.org/newest?q=llama.cpp&points=15",
     "topics": ["inference"], "mode": "all", "poll_minutes": 15},
    {"name": "HN search: CUDA/ROCm", "url": "https://hnrss.org/newest?q=ROCm+OR+CUDA&points=30",
     "topics": ["inference"], "mode": "all", "poll_minutes": 20},
]

if os.environ.get("TRIAGE_RULES_JSON"):
    try:
        with open(os.environ["TRIAGE_RULES_JSON"]) as _f:
            _o = json.load(_f)
        DOMAINS = _o.get("DOMAINS", DOMAINS)
        ACTIONS = _o.get("ACTIONS", ACTIONS)
    except Exception:
        pass
