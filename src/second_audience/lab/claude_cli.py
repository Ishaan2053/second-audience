"""Lab sessions driven by Claude through the headless Claude Code CLI (SA-19 contingency).

The Gemini runner owns its agent loop; here Claude Code runs the loop and reaches the booking
server as its only MCP server. The driver keeps everything the comparison depends on: the
runner's plan and run claiming, `begin_task` called by the driver with the scenario hidden from
the model, the fixed system prompt, the same task message and the lab-key headers. The
differences (Claude Code's loop and its short environment note) are recorded in
`HYPOTHESIS.md`, amendment A1.

    uv run python -m second_audience.lab.claude_cli plan --replicates 2
    uv run python -m second_audience.lab.claude_cli run
"""

import argparse
import asyncio
import json
import logging
import secrets
import subprocess
import tempfile
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from second_audience.config import Settings, get_settings
from second_audience.core.ledger import ClaimedRun, Ledger, make_engine
from second_audience.lab.models import SYSTEM_PROMPT
from second_audience.lab.plan import plan_runs
from second_audience.lab.runner import (
    AGENT_LABEL_HEADER,
    BEGIN_TASK,
    FINISH_TASK,
    LAB_KEY_HEADER,
    MAX_CONSECUTIVE_FAILURES,
    SessionOpener,
    _call_tool,
    http_session_opener,
    task_message,
)

logger = logging.getLogger(__name__)

MCP_SERVER_NAME = "booking"
CLI_TIMEOUT_SECONDS = 600
"""Upper bound on one session; the server's tool-call budget normally ends it far sooner."""

# Runs one CLI command (argument list, working directory) and returns its stdout.
CommandRunner = Callable[[Sequence[str], Path], str]


@dataclass(frozen=True, slots=True)
class ClaudeSessionResult:
    """How one Claude-driven session ended, as the server scored it."""

    session_id: str
    outcome: str
    model_turns: int | None
    cost_usd: float | None


def mcp_config(url: str, lab_key: str, model: str) -> dict[str, Any]:
    """Claude Code MCP config: the booking server only, with the lab key and model label."""
    headers = {LAB_KEY_HEADER: lab_key, AGENT_LABEL_HEADER: model}
    return {"mcpServers": {MCP_SERVER_NAME: {"type": "http", "url": url, "headers": headers}}}


def claude_command(cli: str, message: str, model: str, config_path: Path) -> list[str]:
    """The headless Claude Code call for one session: booking tools only, no settings loaded."""
    return [
        cli,
        "--print",
        message,
        "--model",
        model,
        "--system-prompt",
        SYSTEM_PROMPT,
        "--tools",
        "",  # no built-in tools: the booking server's tools are the whole toolset
        "--mcp-config",
        str(config_path),
        "--strict-mcp-config",
        "--allowedTools",
        f"mcp__{MCP_SERVER_NAME}",
        "--disallowedTools",
        f"mcp__{MCP_SERVER_NAME}__{BEGIN_TASK}",  # the driver begins the task, as in the runner
        "--setting-sources",
        "",  # no user or project settings, hooks, plugins or CLAUDE.md
        "--settings",
        json.dumps({"env": {"ENABLE_TOOL_SEARCH": "false"}}),  # tools loaded up front
        "--no-session-persistence",
        "--output-format",
        "json",
    ]


def run_command(command: Sequence[str], cwd: Path) -> str:
    """Run the CLI and return its stdout; a non-zero exit raises."""
    completed = subprocess.run(
        list(command),
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=CLI_TIMEOUT_SECONDS,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(f"claude exited {completed.returncode}: {completed.stderr[:500]}")
    return completed.stdout


async def run_claude_session(
    open_session: SessionOpener,
    scenario_id: str,
    *,
    cli: str,
    model: str,
    url: str,
    lab_key: str,
    run: CommandRunner = run_command,
) -> ClaudeSessionResult:
    """Begin the task, let Claude Code work it through MCP, then close the session."""
    async with open_session(model) as client:
        begun = await _call_tool(client, BEGIN_TASK, {"scenario_id": scenario_id})
        session_id = str(begun["session_id"])
        message = task_message(begun["brief"], session_id, begun["max_tool_calls"])
        # An empty working directory, so no project instructions are discovered.
        with tempfile.TemporaryDirectory(prefix="sa-claude-") as work:
            config_path = Path(work) / "mcp.json"
            config_path.write_text(json.dumps(mcp_config(url, lab_key, model)), "utf-8")
            cwd = Path(work) / "cwd"
            cwd.mkdir()
            output = await asyncio.to_thread(
                run, claude_command(cli, message, model, config_path), cwd
            )
        # Idempotent: returns the recorded outcome if Claude already called finish_task.
        finish = await _call_tool(
            client,
            FINISH_TASK,
            {"session_id": session_id, "summary": "Closed by the lab driver: Claude Code exited."},
        )
    summary = json.loads(output)
    if summary.get("is_error"):
        raise RuntimeError(f"claude reported an error: {str(summary.get('result'))[:500]}")
    return ClaudeSessionResult(
        session_id,
        str(finish.get("outcome", "unknown")),
        summary.get("num_turns"),
        summary.get("total_cost_usd"),
    )


def _require(value: str | None, name: str) -> str:
    """Return a required setting or exit with a clear message."""
    if not value:
        raise SystemExit(f"{name} must be set for the Claude lab driver (see .env.example)")
    return value


async def run_planned(ledger: Ledger, settings: Settings) -> tuple[int, int]:
    """Execute the Claude model's planned runs one at a time. Returns (done, failed)."""
    model = settings.sa_lab_claude_model
    url = _require(settings.sa_server_url, "SA_SERVER_URL")
    lab_key = _require(
        settings.sa_lab_key.get_secret_value() if settings.sa_lab_key else None, "SA_LAB_KEY"
    )
    open_session = http_session_opener(url, lab_key)
    done = failed = consecutive = 0
    while consecutive < MAX_CONSECUTIVE_FAILURES:
        claimed: ClaimedRun | None = ledger.claim_next_run(model)
        if claimed is None:
            break
        try:
            result = await run_claude_session(
                open_session,
                claimed.scenario_id,
                cli=settings.sa_claude_cli,
                model=model,
                url=url,
                lab_key=lab_key,
            )
        except Exception as error:
            reason = f"{type(error).__name__}: {error}"
            ledger.fail_run(claimed.run_id, reason[:2000])
            failed += 1
            consecutive += 1
            logger.error("run %s failed: %s", claimed.run_id, reason)
            continue
        ledger.complete_run(claimed.run_id, result.session_id)
        done += 1
        consecutive = 0
        logger.info(
            "run %s done: model=%s scenario=%s replicate=%d session=%s outcome=%s "
            "model_turns=%s cost_usd=%s",
            claimed.run_id,
            model,
            claimed.scenario_id,
            claimed.replicate,
            result.session_id,
            result.outcome,
            result.model_turns,
            result.cost_usd,
        )
    return done, failed


def main(argv: list[str] | None = None) -> None:
    """Command-line entry point: `plan` and `run` for the Claude lab model."""
    parser = argparse.ArgumentParser(description="Second Audience lab driver (Claude Code).")
    commands = parser.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("plan", help="add replicates of every scenario for the model")
    plan.add_argument("--replicates", type=int, required=True)
    plan.add_argument("--seed", type=int, help="shuffle seed; random and printed if omitted")
    commands.add_parser("run", help="execute the model's planned runs")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    for name in ("httpx", "httpx2"):
        logging.getLogger(name).setLevel(logging.WARNING)
    settings = get_settings()
    ledger = Ledger(make_engine(settings))
    if args.command == "plan":
        seed = secrets.randbelow(2**31) if args.seed is None else args.seed
        result = plan_runs(ledger, [settings.sa_lab_claude_model], args.replicates, seed)
        print(f"added {result.added} runs, seed {result.seed}")
    else:
        done, failed = asyncio.run(run_planned(ledger, settings))
        print(f"done {done}, failed {failed}")


if __name__ == "__main__":
    main()
