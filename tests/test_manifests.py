from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "fde"


def load_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


class ManifestTests(unittest.TestCase):
    def test_host_manifests_have_the_same_identity_and_version(self) -> None:
        manifests = (
            load_json(PLUGIN / ".claude-plugin" / "plugin.json"),
            load_json(PLUGIN / ".codex-plugin" / "plugin.json"),
            load_json(PLUGIN / ".cursor-plugin" / "plugin.json"),
        )

        self.assertEqual({manifest["name"] for manifest in manifests}, {"fde"})
        versions = {str(manifest["version"]).split("+", 1)[0] for manifest in manifests}
        self.assertEqual(versions, {"0.5.1"})
        self.assertRegex(
            str(manifests[1]["version"]), r"^0\.5\.1\+codex\.\d{14}$"
        )

    def test_cursor_manifest_resolves_every_declared_component(self) -> None:
        manifest = load_json(PLUGIN / ".cursor-plugin" / "plugin.json")

        for field in ("skills", "commands", "hooks"):
            relative = manifest[field]
            self.assertIsInstance(relative, str)
            resolved = PLUGIN / relative
            self.assertTrue(resolved.exists(), f"missing Cursor {field}: {resolved}")

        hooks = load_json(PLUGIN / str(manifest["hooks"]))
        self.assertEqual(hooks["version"], 1)
        self.assertEqual(
            set(hooks["hooks"]), {"sessionStart", "beforeShellExecution"}
        )

    def test_claude_session_start_hook_matches_grok_start_sources(self) -> None:
        hooks = load_json(PLUGIN / "hooks" / "hooks.json")
        group = hooks["hooks"]["SessionStart"][0]
        matcher = group.get("matcher")
        self.assertTrue(
            matcher in (None, "", "*")
            or ("new" in str(matcher) and "load" in str(matcher)),
            f"SessionStart matcher {matcher!r} never fires for Grok new/load",
        )

    def test_marketplaces_resolve_the_plugin_directory(self) -> None:
        claude = load_json(ROOT / ".claude-plugin" / "marketplace.json")
        cursor = load_json(ROOT / ".cursor-plugin" / "marketplace.json")

        self.assertEqual(claude["name"], "adam-fde")
        self.assertEqual(cursor["name"], "adam-fde")
        claude_sources = {entry["name"]: entry["source"] for entry in claude["plugins"]}
        self.assertEqual(claude_sources["fde"], "./plugins/fde")
        self.assertEqual(cursor["metadata"]["pluginRoot"], "plugins")
        self.assertEqual(cursor["plugins"][0]["source"], "fde")

    def test_third_party_plugins_are_linked_with_sources_codex_can_read(self) -> None:
        claude = load_json(ROOT / ".claude-plugin" / "marketplace.json")
        third_party = [entry for entry in claude["plugins"] if entry["name"] != "fde"]

        self.assertEqual(
            {entry["name"] for entry in third_party},
            {"databricks", "frontend-design", "humanizer", "apple-design"},
        )
        for entry in third_party:
            source = entry["source"]
            # Codex rejects the Claude-only "github" source type; use git URLs.
            self.assertIn(source["source"], {"git-subdir", "url"}, entry["name"])
            self.assertTrue(source["url"].startswith("https://"), entry["name"])


if __name__ == "__main__":
    unittest.main()
