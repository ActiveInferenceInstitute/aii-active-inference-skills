# Native client discovery

This page records the original discovery probe and shows how to repeat that kind of check with [check_client_discovery.py](../../scripts/check_client_discovery.py).

Both skill packs were exported to fresh disposable Git projects on Linux x86-64. Each client returned all 15 project skills with the descriptions in the catalogue. This check covers project discovery and metadata parsing. The client received only protocol initialization and discovery requests.

| Client observed | Project path | Discovery evidence |
|---|---|---|
| Codex CLI 0.172.0-alpha.2 | `.agents/skills/<id>/SKILL.md` | Native app-server `skills/list` returned 15 enabled repo entries under the export directory and zero scan errors. |
| Claude Code 2.1.341 | `.claude/skills/<id>/SKILL.md` | Native stream-JSON `initialize` returned 15 project commands. The client used a disposable settings directory, strict MCP configuration, and an environment without provider credentials. |

Claude Code was run from the official Linux x64 package for the version above, after checking the registry SHA-512 integrity value. The probe uses the standard launch mode because the reduced `--bare` startup omitted its project directory scan. The documented project folder agrees with the export destination. [Claude Code skill locations](https://code.claude.com/docs/en/skills#where-skills-live) · [Claude Code Linux x64 package](https://www.npmjs.com/package/@anthropic-ai/claude-code-linux-x64/v/2.1.341)

## Replay

With the native client executables available, run from a checkout with the generated catalogue in place.

```sh
python scripts/check_client_discovery.py
```

The script uses clients on PATH and accepts `--codex` and `--claude` executable paths. Its JSON output names the clients that ran, their versions, and the discovered skills. Codex uses stdio JSON-RPC and a trust override scoped to the disposable project. Claude Code uses a stream-JSON control request with subtype `initialize`. [Codex app-server protocol](https://developers.openai.com/codex/app-server/) · [Codex skills locations](https://developers.openai.com/codex/skills/)
