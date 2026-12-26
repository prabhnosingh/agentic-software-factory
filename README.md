# Agentic Software Factory

**Four AI agents turn a natural-language project brief into a Python backend, a Gradio interface and a test suite.**

CrewAI handles **multi-agent orchestration**. An engineering lead designs the application and delegates work to backend, frontend and test engineers. The specialists can run generated code in Docker, inspect failures and revise their work.

Try the [trading simulator](examples/trading_simulator) without an API key, or give the team [a different brief](examples/reading-list.md) to generate a new application.

[Run the demo](#run-the-demo) · [Generate an application](#generate-an-application) · [Architecture](#architecture) · [Agentic workflow](#orchestrating-the-agentic-workflow) · [Tests](#tests)

## Run the demo

Install [uv](https://docs.astral.sh/uv/) and use Python 3.13. Run these commands from the root of the `agentic-software-factory` repository.

```sh
uv sync --locked --all-packages
uv run --locked --all-packages python examples/trading_simulator/app.py
```

Open the local URL printed by Gradio. Create an account with 5,000, buy eight AAPL shares and four GOOGL shares, and check that the remaining cash is 3,600. The simulator uses fixed prices, stores one account in memory and resets on restart.

![Trading simulator showing the cash balance, holdings and transaction history after two purchases](docs/trading-simulator.png)

## Generate an application

Preview the built-in brief or read a new one from a UTF-8 text file. Both commands leave the sandbox untouched and make no model calls.

```sh
uv run engineering_team --dry-run
uv run engineering_team --requirements examples/reading-list.md --dry-run
```

For a live run, start Docker with Linux containers, copy [`.env.example`](.env.example) to `.env` and set `OPENAI_API_KEY`. The agents use OpenAI and Context7. Model calls can incur charges. CrewAI tracing is enabled in the crew configuration.

> **Save any work in `sandbox/` before starting.** A live run clears this folder and regenerates the project. The example in `examples/trading_simulator/` stays intact. Use trusted briefs and inspect generated code before running it locally.

Choose one command. The first builds the trading simulator. The second builds a reading list from [a different brief](examples/reading-list.md).

```sh
uv run engineering_team
uv run engineering_team --requirements examples/reading-list.md
```

Look in `sandbox/` for the design, Python modules, `app.py`, validation script and tests. Output can vary by run. To open a generated interface after reviewing it, run `uv run --all-packages python sandbox/app.py`.

## Architecture

```mermaid
flowchart TD
    Brief[Project brief] --> Lead[Engineering lead]
    Lead -->|Design and delegation| Backend[Backend engineer]
    Lead --> Frontend[Frontend engineer]
    Lead --> QA[Test engineer]
    Backend -->|Python modules| Files[(Shared sandbox)]
    Frontend -->|Gradio app and validation| Files
    QA -->|Tests and fixes| Files
    Files -->|Mounted at /workspace| Docker[Docker execution]
    Docker -->|Exit code and logs| Team[Agent tools]
    Team --> Files
```

### Orchestrating the agentic workflow

1. **Plan and delegate.** CrewAI uses a hierarchical process. The engineering lead acts as the manager agent, translates the brief into a design and assigns work to the three specialist agents.
2. **Pass context between tasks.** The backend agent receives the design. The frontend and test agents receive both the design and the backend task's output, so they can work from the same Python interfaces.
3. **Run, inspect and revise.** The agents use tool calls to read and write files and run Python in Docker. The test agent can use the exit code and traceback to diagnose a failure, fix the backend and rerun the tests.

### AI components and implementation

| Capability | How the project uses it |
| --- | --- |
| LLM APIs and role-based prompting | All four [agents](src/engineering_team/config/agents.yaml) use OpenAI's `gpt-5.4-mini`. Each has a distinct role, goal and set of instructions. |
| Task orchestration | The [crew](src/engineering_team/crew.py) configures the manager and workers. The [task definitions](src/engineering_team/config/tasks.yaml) specify dependencies, expected outputs and which results to include in each prompt. |
| Model Context Protocol (MCP) | The lead and frontend agent can look up Gradio documentation through Context7. A [compatibility patch](src/engineering_team/patch.py) preserves MCP tool names in CrewAI 1.14.4. |
| Tool calling and code execution | The [sandbox tools](src/engineering_team/tools/sandbox_tools.py) handle file operations on the host and run Python in Docker with a writable mount of the shared directory. |
| Tracing and evaluation | The [crew](src/engineering_team/crew.py) enables execution tracing. The [CLI](src/engineering_team/main.py) also supports evaluating live runs with a separate LLM. |

The root [lockfile](uv.lock) covers both the crew and the [sandbox workspace member](sandbox/pyproject.toml).

## Tests

Run the following after setup. These checks require neither model credentials nor a running Docker daemon.

```sh
uv run --locked --all-packages python -m unittest discover -s tests -v
uv run --locked --all-packages python -m unittest discover -s examples/trading_simulator -v
uv run --locked --all-packages python examples/trading_simulator/_validate.py
```

| Verified locally | Result |
| --- | --- |
| Brief selection, input errors, trigger payloads and CLI routing | 8 tests passed |
| Account balances, holdings, transactions and invalid trades | 19 tests passed |
| Gradio interface construction | Passed |

The separate `uv run test` entry point evaluates the crew with a live model and can incur costs.
