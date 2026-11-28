"""The Flagsmith Agent Skill follows the Agent Skills spec and stands alone (SA-23)."""

import re
from pathlib import Path

import pytest
import yaml

SKILL_DIR = Path(__file__).resolve().parents[1] / "skills" / "flagsmith-run-experiment"
# EVIDENCE.md records the demo run in this repository; it is not one of the skill's instructions.
INSTRUCTION_FILES = sorted(p for p in SKILL_DIR.rglob("*.md") if p.name != "EVIDENCE.md")


def _frontmatter() -> dict[str, object]:
    """Parse SKILL.md's YAML frontmatter."""
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, "SKILL.md must start with YAML frontmatter"
    data = yaml.safe_load(match.group(1))
    assert isinstance(data, dict)
    return data


def test_frontmatter_follows_the_spec() -> None:
    """Name, description and optional fields meet https://agentskills.io/specification."""
    data = _frontmatter()
    assert set(data) <= {"name", "description", "license", "compatibility", "metadata",
                         "allowed-tools"}  # fmt: skip
    name = data["name"]
    assert isinstance(name, str)
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name)
    assert len(name) <= 64
    assert name == SKILL_DIR.name
    description = data["description"]
    assert isinstance(description, str)
    assert 1 <= len(description) <= 1024
    assert len(str(data.get("compatibility", ""))) <= 500
    metadata = data.get("metadata", {})
    assert isinstance(metadata, dict)
    assert all(isinstance(k, str) and isinstance(v, str) for k, v in metadata.items())


def test_skill_body_stays_short() -> None:
    """The spec recommends a SKILL.md under 500 lines; details live in references."""
    lines = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8").splitlines()
    assert len(lines) < 500


@pytest.mark.parametrize("path", INSTRUCTION_FILES, ids=lambda p: p.name)
def test_relative_links_resolve(path: Path) -> None:
    """Every relative Markdown link points at a file inside the skill."""
    for target in re.findall(r"\]\(([^)#]+)\)", path.read_text(encoding="utf-8")):
        if not target.startswith("http"):
            resolved = (path.parent / target).resolve()
            assert resolved.is_file(), f"{path.name} links to missing {target}"
            assert SKILL_DIR in resolved.parents


@pytest.mark.parametrize("path", INSTRUCTION_FILES, ids=lambda p: p.name)
def test_skill_does_not_depend_on_this_repository(path: Path) -> None:
    """The skill names no Second Audience code, CLI command or experiment."""
    text = path.read_text(encoding="utf-8")
    for forbidden in (r"second[_ -]audience", r"\bsa\b", r"error_style", r"\buv run\b"):
        assert not re.search(forbidden, text, re.IGNORECASE), f"{path.name}: {forbidden}"
