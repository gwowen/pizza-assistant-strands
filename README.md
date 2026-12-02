# strands-test

A tiny terminal assistant that works out pizza dough ingredients, built on the
[Strands Agents](https://strandsagents.com) SDK and a local Ollama model.

Ask it for dough for any number of balls, at any ball weight, hydration and salt
percentage, and it calls a Python tool to do the baker's-percentage maths instead
of guessing.

```
You: dough for 6 balls at 250g, 65% hydration, 2.5% salt

flour: 895.52 g
water: 582.09 g
salt: 22.39 g
```

## How it works

The model never does arithmetic. `calculate_dough` is decorated with `@tool`, so
Strands exposes its name, type hints and docstring to the LLM as a callable tool.
When you ask for dough, the model calls that function, gets a dict back, and
writes a natural-language reply around it.

Given a target total weight, the maths inverts the baker's percentages:

```
total  = balls × weight
flour  = total / (1 + hydration/100 + salt/100)
water  = flour × hydration/100
salt   = flour × salt/100
```

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com) running locally, with a model that supports tool
  calling pulled

## Quick start

```bash
git clone <this-repo> && cd strands-test
uv sync

ollama serve            # in another terminal, if not already running
ollama pull lfm3        # or any tool-calling capable model

uv run strands-test
```

`lfm3` is small and fast but weak at tool calling. If the agent chats about dough
instead of actually calculating it, switch to a larger model:

```bash
OLLAMA_MODEL=qwen2.5:7b uv run strands-test
```

Type `exit` or `quit`, or press `Ctrl-D`/`Ctrl-C`, to leave.

## Configuration

Settings come from the environment, optionally via a `.env` file in the repo root
(see `.env.example`). Nothing is uploaded anywhere — all inference is local.

| Variable       | Default                  | Purpose                     |
| -------------- | ------------------------ | --------------------------- |
| `OLLAMA_HOST`  | `http://localhost:11434` | Ollama API endpoint         |
| `OLLAMA_MODEL` | `lfm3:latest`            | Model used for the agent    |

## Layout

```
src/strands_test/
├── __init__.py    # re-exports main() for the console script
└── main.py        # @tool calculate_dough, model wiring, REPL loop
```

Run it any of these ways:

```bash
uv run strands-test                 # console script (pyproject [project.scripts])
uv run python -m strands_test.main  # as a module
```

## Development

```bash
uv sync              # install/refresh dependencies
uv add <package>     # add a dependency
uv run python -c "from strands_test.main import calculate_dough; print(calculate_dough(4, 250, 65, 2.5))"
```

The tool is a plain function, so it can be tested without any model involved.

## License

MIT © Gareth Owen. See [LICENSE](LICENSE).
