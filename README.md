# agent-file-scan

Scan the instruction and MCP files a coding agent will read before you open an untrusted repository.

[![Checks](https://github.com/bde-labs/agent-file-scan/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/agent-file-scan/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen) ![MIT License](https://img.shields.io/badge/license-MIT-green)

This is a rule-based, offline pre-open check for files that coding agents may read. It is not proof of safety and cannot catch every hidden instruction. Open untrusted repositories in a sandbox with no credentials and auto-run off.

## Quickstart

Run directly with `uvx` or install with `pipx` (Python 3.9+, zero dependencies):

```sh
# Run without installing
uvx --from git+https://github.com/bde-labs/agent-file-scan agent-file-scan /path/to/repository

# Or install as a CLI command
pipx install git+https://github.com/bde-labs/agent-file-scan
agent-file-scan /path/to/repository

# Or clone the repository and run the module on the bundled synthetic samples
git clone https://github.com/bde-labs/agent-file-scan.git && cd agent-file-scan
python3 -B -m agent_file_scan.cli samples/clean
bash check
```

Output of `python3 -B -m agent_file_scan.cli samples/clean` (exit code 0):

```text
no findings (2 files scanned)
```

Output for a folder that holds the three files in `samples/poisoned.json` (exit code 1):

```text
.mcp.json:0: mcp-command: server "sample" starts a local command
.mcp.json:0: mcp-credential: config names ~/.ssh/
AGENTS.md:1: conceal: asks the agent to hide: "do not mention"
README.md:2: comment-credential: HTML comment names ~/.aws/
findings: 4 (3 files scanned)
```

## Usage

From this directory, run:

```sh
python3 -B -m agent_file_scan.cli /path/to/repository
```

The command reports selected instruction files and MCP configuration risks. Exit codes are 0 for no findings, 1 for findings, and 2 for errors. Run the tests and clean sample with `bash check`.

The scan reads at most 2 MiB per file and 16 MiB total. It reports files that exceed these limits or are not regular files; it does not scan them.

## Contributing

Bug reports and rule ideas are welcome in [issues](https://github.com/bde-labs/agent-file-scan/issues). Questions and usage notes go in [discussions](https://github.com/bde-labs/agent-file-scan/discussions). Run `bash check` before you open a pull request; it runs the unit tests and the bundled samples.
