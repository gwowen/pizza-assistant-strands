# AGENTS.md

Guidance for AI coding agents working in this repository.

## What this project is

A single-purpose Python CLI: a pizza-dough assistant built on the
[Strands Agents](https://strandsagents.com) SDK, backed by a local Ollama model.
The LLM is not trusted to do arithmetic — it calls the `calculate_dough` tool.

Keep the project small. It is a scratch/demo repo, not a library or a service, so
resist adding abstractions (no plugin systems, config frameworks, DI containers,
custom logging setups) unless explicitly asked.

## Setup

```bash
uv sync                      # create .venv and install deps
uv run strands-test          # run the CLI (needs Ollama running)
echo exit | uv run strands-test   # smoke test that needs no model call
```

`uv` is the only supported toolchain. Do not introduce pip, poetry, pipenv, or a
`requirements.txt`; `pyproject.toml` plus `uv.lock` are the source of truth. When
you add a dependency, use `uv add <pkg>` so the lockfile stays consistent.

Python 3.12+ (pinned in `.python-version`). Use modern typing (`list[str]`,
`X | None`) and avoid `typing.List`/`Optional`.

## Layout

```
src/strands_test/__init__.py   # re-exports main() for the [project.scripts] entry point
src/strands_test/main.py       # tool, model/agent wiring, REPL
```

Both the console script (`strands-test = "strands_test:main"`) and
`uv run python -m strands_test.main` must keep working. If you move `main()`,
update `pyproject.toml` and `__init__.py` together.

## Working on the tool

`calculate_dough` is the heart of the project. Its **docstring is prompt text**:
Strands sends the function name, type hints and docstring to the model as the
tool schema. Therefore:

- Keep the `Args:` section accurate — it is how the model learns the units
  (grams, and hydration/salt as percentages of flour weight).
- Keep the maths as the baker's-percentage inversion:
  `flour = total / (1 + hydration/100 + salt/100)`, with water and salt derived
  from `flour`. Do not "simplify" it into something that loses the total-weight
  guarantee (`flour + water + salt == balls × weight`).
- Keep it a pure function returning a plain dict, so it can be tested without a
  model. Example contract: `calculate_dough(4, 250, 65, 2.5)` →
  `{'flour': 597.01, 'water': 388.06, 'salt': 14.93}`.

## Agent and model wiring

- Config comes from the environment only: `OLLAMA_HOST` and `OLLAMA_MODEL`, with
  defaults in `build_agent()`. `load_dotenv()` is called at import so a local
  `.env` works.
- Never hardcode a host or model id at a call site; add a default in
  `build_agent()` and document it in `README.md` and `.env.example`.
- Nothing may leave the machine: do not add cloud model providers, telemetry, or
  analytics without an explicit request.
- Never commit `.env`, API keys, or model artefacts. `.env` is gitignored;
  `.env.example` is the only env file that belongs in git.

## CLI behaviour to preserve

- `exit` / `quit` (case-insensitive) leave the loop; blank input is skipped.
- `Ctrl-D` (`EOFError`) and `Ctrl-C` (`KeyboardInterrupt`) exit cleanly, no
  traceback. A plain `while True: input()` is a regression.
- The session is a REPL: conversation history accumulates in the same `Agent`
  instance, so don't rebuild the agent per turn.

## Licensing and metadata

MIT licensed, © Gareth Owen (see `LICENSE`). Keep the `LICENSE` file, the
`license` field in `pyproject.toml`, and the README licence section consistent. If
you copy code in from elsewhere, check it is MIT-compatible and attribute it.

## Before you finish

```bash
uv run python -c "from strands_test.main import calculate_dough; print(calculate_dough(4, 250, 65, 2.5))"
echo exit | uv run strands-test
uv lock --check
```

Report what you changed and what you could not verify (for example, anything that
needs a live Ollama model).
