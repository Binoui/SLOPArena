"""Architecture rules that used to live only in prose; CI runs them through unittest discover."""
from __future__ import annotations

import json
import re
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent


class Rule(NamedTuple):
    name: str
    root: str
    pattern: str
    allowed: frozenset[str]


RULES = (
    Rule("scenes reach the lobby only through ChatSession", "client/Unity/Assets/Scripts", r"new\s+LobbyClient\s*\(|\bLobbyClient\??\s+\w+\s*=\s*new\s*\(",
         frozenset({"client/Unity/Assets/Scripts/Runtime/Network/ChatSession.cs",
                    "client/Unity/Assets/Scripts/Editor/UnityAuditAsyncSelfTest.cs"})),
    Rule("only LobbyClient opens a SignalR hub connection", "client/Unity/Assets/Scripts", r"\bHubConnectionBuilder\b",
         frozenset({"client/Unity/Assets/Scripts/Runtime/Network/LobbyClient.cs"})),
    Rule("only the orchestrator creates matches", "src/Server", r"new\s+MatchInstance\s*\(|\bMatchInstance\??\s+\w+\s*=\s*new\s*\(",
         frozenset({"src/Server/MultiMatchOrchestrator.cs"})),
    Rule("simulation code never reads the wall clock or unseeded randomness", "src/Shared",
         r"new\s+(?:System\.)?Random\(\s*\)|DateTime\.(?:Now|UtcNow|Today)|Environment\.TickCount|\bStopwatch\b|Guid\.NewGuid",
         frozenset({"src/Shared/FighterWorkspaceCache.cs", "src/Shared/LocalFighterWorkspace.cs",
                    "src/Shared/Rollback/NetplayPredictor.cs"})),
    Rule("the retired character registry and factory dispatch stay retired", "src",
         r"\bCharacterRegistry\b|\bBuildRegistry\b|\bBuild(?:FightGuy|Wibou|Manki|Bonk|Nyx|Bashie|Nilus)\b", frozenset()),
    Rule("Unity's compiler has no record types or init accessors", "client/Unity/Assets",
         r"\brecord\s+(?:class\s+|struct\s+)?[A-Z]\w*\s*[({<:]|\{\s*get;\s*init;", frozenset()),
)

# Existing sites are frozen in architecture_baseline.json; a file may only lower its count.
RATCHETS = {
    "GetComponent ?? AddComponent never adds in the Editor (fake null); use TryGetComponent":
        ("client/Unity/Assets", r"\?\?\s*[A-Za-z_.]*AddComponent", ""),
    "AssetDatabase.SaveAssets flushes other threads' unsaved assets; save the asset you changed":
        ("client/Unity/Assets", r"AssetDatabase\.SaveAssets\s*\(", "/Editor/"),
}


def matching_lines(root: Path, base: str, pattern: str, path_part: str = ""):
    regex = re.compile(pattern)
    for path in sorted((root / base).rglob("*.cs")):
        relative = path.relative_to(root).as_posix()
        if path_part not in relative:
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if regex.search(line) and not line.lstrip().startswith("//"):
                yield relative, number


def violations(rule: Rule, root: Path) -> list[str]:
    return [f"{relative}:{number}: {rule.name}"
            for relative, number in matching_lines(root, rule.root, rule.pattern) if relative not in rule.allowed]


def ratchet_growth(root: Path, baseline: dict[str, dict[str, int]]) -> list[str]:
    grown = []
    for name, (base, pattern, path_part) in RATCHETS.items():
        counts: dict[str, int] = {}
        for relative, _ in matching_lines(root, base, pattern, path_part):
            counts[relative] = counts.get(relative, 0) + 1
        allowed = baseline.get(name, {})
        grown += [f"{relative}: {count} > {allowed.get(relative, 0)}: {name}"
                  for relative, count in sorted(counts.items()) if count > allowed.get(relative, 0)]
    return grown


def fixed_timestep(time_manager: str) -> Fraction:
    block = re.search(r"Fixed Timestep:\s*m_Count:\s*(\d+)\s*m_Rate:\s*m_Denominator:\s*(\d+)\s*m_Numerator:\s*(\d+)",
                      time_manager)
    if block is None:
        raise ValueError("TimeManager.asset has no rational Fixed Timestep")
    count, denominator, numerator = map(int, block.groups())
    return Fraction(count) / Fraction(numerator, denominator)


class ArchitectureRuleTests(unittest.TestCase):
    def test_repository_follows_every_rule(self) -> None:
        self.assertEqual([v for rule in RULES for v in violations(rule, ROOT)], [])

    def test_rules_report_a_planted_violation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            planted = Path(tmp) / "src/Server/Lobby.cs"
            planted.parent.mkdir(parents=True)
            planted.write_text("var match = new MatchInstance(0, id);\n// new MatchInstance( in a comment\n"
                               "MatchInstance spare = new(1, id);\n")
            self.assertEqual(violations(RULES[2], Path(tmp)), ["src/Server/Lobby.cs:1: only the orchestrator creates matches",
                                                               "src/Server/Lobby.cs:3: only the orchestrator creates matches"])

    def test_frozen_unity_pitfalls_do_not_spread(self) -> None:
        baseline = json.loads((ROOT / "tools/architecture_baseline.json").read_text(encoding="utf-8"))
        self.assertEqual(ratchet_growth(ROOT, baseline), [])

    def test_ratchet_reports_a_new_site(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            planted = Path(tmp) / "client/Unity/Assets/Scripts/Runtime/New.cs"
            planted.parent.mkdir(parents=True)
            planted.write_text("var view = GetComponent<View>() ?? gameObject.AddComponent<View>();\n")
            growth = ratchet_growth(Path(tmp), {})
            self.assertEqual(len(growth), 1)
            self.assertTrue(growth[0].startswith("client/Unity/Assets/Scripts/Runtime/New.cs: 1 > 0"))

    def test_removed_unity_mcp_packages_stay_removed(self) -> None:
        manifest = (ROOT / "client/Unity/Packages/manifest.json").read_text(encoding="utf-8")
        self.assertNotIn("com.ivanmurzak", manifest)

    def test_unity_fixed_timestep_matches_the_60hz_simulation(self) -> None:
        settings = (ROOT / "client/Unity/ProjectSettings/TimeManager.asset").read_text(encoding="utf-8")
        self.assertEqual(fixed_timestep(settings), Fraction(1, 60))

    def test_fixed_timestep_reads_unity_rational_time(self) -> None:
        sample = "Fixed Timestep:\n    m_Count: 2822400\n    m_Rate:\n      m_Denominator: 1\n      m_Numerator: 141120000\n"
        self.assertEqual(fixed_timestep(sample), Fraction(1, 50))


if __name__ == "__main__":
    unittest.main()
