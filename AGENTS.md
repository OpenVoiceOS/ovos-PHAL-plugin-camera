# ovos-PHAL-plugin-camera

An OVOS PHAL plugin that gives other programs a camera through the message bus, with an optional MJPEG server.

## Map

| Path | Content |
|---|---|
| `ovos_PHAL_plugin_camera/__init__.py` | `Camera` (backends), `PHALCamera` (the plugin and its bus handlers), `MJPEGServer` |
| `ovos_PHAL_plugin_camera/version.py` | Version block that the release workflows change |
| `pyproject.toml` | Dependencies and the `opm.phal` entry point `ovos-PHAL-plugin-camera` |
| `docs/` | Configuration, bus messages and Raspberry Pi pages |
| `docs/check_examples.py` | Compares the tables of the README and docs with the source |
| `.github/workflows/` | Calls of the shared workflows of `OpenVoiceOS/gh-automations`, and `conventional-label.yml`, which labels pull requests |

## Commands

Set up a local environment:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e .
```

The repository has no tests. CI runs these checks:

| Workflow | Check |
|---|---|
| `build-tests.yml` | `uv build`, then an install of the built package |
| `lint.yml` | `ruff check . --exclude _gh_automations`, and `actionlint` on the workflows |
| `opm-check.yml` | Build and install of the plugin. The pull request comment reports whether `ovos-plugin-manager` detects it |
| `license_check.yml` | Licenses of the dependencies |
| `pip_audit.yml` | Known vulnerabilities in the dependencies |
| `repo-health.yml` | Repository files and the version file |
| `release-preview.yml` | Preview of the next version |

Check the documentation after a change of the source:

```bash
python3 docs/check_examples.py
```

## Rules

- Keep the entry point group `opm.phal`, because PHAL finds the plugin through this group. When `ovos-plugin-manager` does not detect the plugin, `opm-check.yml` reports this in the pull request comment, and the job does not fail.
- Keep `version_file` in the workflows equal to `ovos_PHAL_plugin_camera/version.py`.
- Do not edit `version.py` by hand. `release_workflow.yml` changes it after a merge to `dev`.
- `docs/check_examples.py` fails when the tables of `README.md` and `docs/` do not match the source. No workflow runs it.
