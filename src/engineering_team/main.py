"""Command-line entry points for Agentic Software Factory."""

import argparse
import json
from pathlib import Path
import sys
import warnings

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

requirements = """
A simple account management system for a trading simulation platform.
The system should allow users to create an account, deposit funds, and withdraw funds.
The system should allow users to record that they have bought or sold shares, providing a quantity.
The system should calculate the total value of the user's portfolio, and the profit or loss from the initial deposit.
The system should be able to report the holdings of the user at any point in time.
The system should be able to report the profit or loss of the user at any point in time.
The system should be able to list the transactions that the user has made over time.
The system should prevent the user from withdrawing funds that would leave them with a negative balance, or
 from buying more shares than they can afford, or selling shares that they don't have.
 The system has access to a function get_share_price(symbol) which returns the current price of a share, and includes a test implementation that returns fixed prices for AAPL, TSLA, GOOGL.
"""


def _team():
    # Load the MCP compatibility fix before CrewAI constructs any agents.
    import engineering_team.patch  # noqa: F401
    from engineering_team.crew import EngineeringTeam

    return EngineeringTeam().crew()


def _inputs(brief: str = requirements) -> dict[str, str]:
    if not isinstance(brief, str) or not brief.strip():
        raise ValueError("Provide a non-empty project brief.")
    return {"requirements": brief}


def run(argv=None):
    """Run the crew with the default simulation or a UTF-8 requirements file."""
    parser = argparse.ArgumentParser(description="Build a Python application with Agentic Software Factory.")
    parser.add_argument("--requirements", type=Path, metavar="FILE",
                        help="Read a UTF-8 project brief from a file.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print the brief without calling the model or resetting the sandbox.")
    args = parser.parse_args(argv)
    try:
        brief = requirements if args.requirements is None else args.requirements.read_text(encoding="utf-8-sig")
        inputs = _inputs(brief)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.dry_run:
        print(inputs["requirements"].strip())
        return

    team = _team()
    from engineering_team.tools.sandbox_tools import reset_sandbox

    reset_sandbox()
    team.kickoff(inputs=inputs)


def train():
    """Train with the same requirements used by the default run."""
    _team().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=_inputs())


def replay():
    """Replay execution from an existing CrewAI task ID."""
    _team().replay(task_id=sys.argv[1])


def test():
    """Use the supplied evaluation model to score real crew runs."""
    _team().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=_inputs())


def run_with_trigger():
    """Pass the full trigger payload along with the project requirements."""
    if len(sys.argv) < 2:
        raise ValueError("Provide the trigger payload as a JSON argument.")
    payload = json.loads(sys.argv[1])
    brief = payload.get("requirements", requirements) if isinstance(payload, dict) else requirements
    inputs = {**_inputs(brief), "crewai_trigger_payload": payload}
    return _team().kickoff(inputs=inputs)
