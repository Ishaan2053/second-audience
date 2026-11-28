"""The Claude Code lab driver: its CLI call, MCP config and session flow, with the CLI faked."""

import json
from collections.abc import AsyncIterator, Sequence
from pathlib import Path

import pytest

from second_audience.core.ledger import sessions, tool_calls
from second_audience.lab.claude_cli import (
    MCP_SERVER_NAME,
    claude_command,
    mcp_config,
    run_claude_session,
)
from second_audience.lab.models import SYSTEM_PROMPT
from second_audience.lab.runner import AGENT_LABEL_HEADER, LAB_KEY_HEADER
from tests.test_lab_runner import Lab

MODEL = "claude-test"
OK_OUTPUT = json.dumps({"is_error": False, "num_turns": 3, "total_cost_usd": 0.002})


@pytest.fixture
async def lab(tmp_path: Path) -> AsyncIterator[Lab]:
    lab = Lab(tmp_path)
    yield lab
    lab.engine.dispose()


def _option(command: list[str], flag: str) -> str:
    return command[command.index(flag) + 1]


def test_mcp_config_marks_lab_traffic_with_the_model_label() -> None:
    config = mcp_config("http://127.0.0.1:8000/mcp", "k", MODEL)
    server = config["mcpServers"][MCP_SERVER_NAME]
    assert server["url"] == "http://127.0.0.1:8000/mcp"
    assert server["headers"] == {LAB_KEY_HEADER: "k", AGENT_LABEL_HEADER: MODEL}


def test_command_isolates_the_cli_to_the_booking_tools() -> None:
    command = claude_command("claude", "the brief", MODEL, Path("mcp.json"))
    assert command[:3] == ["claude", "--print", "the brief"]
    assert _option(command, "--model") == MODEL
    assert _option(command, "--system-prompt") == SYSTEM_PROMPT
    assert _option(command, "--tools") == ""
    assert _option(command, "--setting-sources") == ""
    assert _option(command, "--allowedTools") == "mcp__booking"
    assert _option(command, "--disallowedTools") == "mcp__booking__begin_task"
    assert "--strict-mcp-config" in command
    assert json.loads(_option(command, "--settings")) == {"env": {"ENABLE_TOOL_SEARCH": "false"}}


async def test_session_is_begun_by_the_driver_and_closed_after_the_cli(lab: Lab) -> None:
    seen: list[tuple[list[str], Path]] = []

    def fake_cli(command: Sequence[str], cwd: Path) -> str:
        seen.append((list(command), cwd))
        assert list(cwd.iterdir()) == []  # an empty directory: no project instructions
        return OK_OUTPUT

    result = await run_claude_session(
        lab.open_session, "s01", cli="claude", model=MODEL, url="u", lab_key="k", run=fake_cli
    )

    [(command, _)] = seen
    message = command[2]
    assert result.session_id in message
    assert "s01" not in message  # the scenario stays hidden from the model
    [session] = lab.rows(sessions)
    assert (session.source, session.agent_label, session.scenario_id) == ("lab", MODEL, "s01")
    assert session.outcome == result.outcome
    assert [c.tool for c in lab.rows(tool_calls)] == ["finish_task"]
    assert (result.model_turns, result.cost_usd) == (3, 0.002)


async def test_cli_error_result_raises(lab: Lab) -> None:
    def failing_cli(command: Sequence[str], cwd: Path) -> str:
        return json.dumps({"is_error": True, "result": "usage limit reached"})

    with pytest.raises(RuntimeError, match="usage limit reached"):
        await run_claude_session(
            lab.open_session,
            "s01",
            cli="claude",
            model=MODEL,
            url="u",
            lab_key="k",
            run=failing_cli,
        )
