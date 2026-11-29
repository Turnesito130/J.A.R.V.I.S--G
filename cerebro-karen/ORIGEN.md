# Karen brain snapshot integrated into J.A.R.V.I.S

Source repository: https://github.com/Turnesito130/karen-IA
Source branch: main
Source tree: a0e610bf8bfb5c6f167d93160cf75ca1cfafa644
Imported as a preserved snapshot; the source repository was not modified.

This directory contains the 32 text/source files present in the Karen repository tree at the source tree above. It is not yet wired into the J.A.R.V.I.S runtime; integration and compatibility work must be performed separately.

Important model facts:
- brain.js loads WebLLM dynamically from esm.run and selects a prebuilt model; the model weights are fetched at runtime and are not stored in this repository.
- server/app.py expects Ollama and a separately downloaded model (default qwen2.5:3b); the model weights are not stored here.
- cognition.js implements task classification, memory ranking and planning logic. It is not itself a trained neural network.
- The repository contains no committed model-weight files in its Git tree snapshot.

Review security and configuration before deployment. Never commit API keys, OAuth tokens, or private credentials.
