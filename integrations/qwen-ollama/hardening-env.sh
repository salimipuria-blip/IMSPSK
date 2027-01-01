# Qwen/Ollama low-memory profile (no download; model already qwen2.5:1.5b Q4_K_M)
export OLLAMA_HOST=127.0.0.1:11434          # loopback only; non-loopback needs explicit token proxy
export OLLAMA_KV_CACHE_TYPE=q8_0            # halves KV cache vs f16
export OLLAMA_FLASH_ATTENTION=1
export OLLAMA_NUM_PARALLEL=1
export OLLAMA_MAX_LOADED_MODELS=1
export OLLAMA_KEEP_ALIVE=60s                # unload quickly on small VM
# Per-request options: num_ctx=2048 (default 32768 wastes RAM), temperature=0 for tool tasks.
# Smaller quant/model (Q3, 0.5B) needs a heavy download and loses quality: not done without approval.
# 1.5B is not reliable for agentic file work; 3B/7B BLOCKED by RAM on this VM.
