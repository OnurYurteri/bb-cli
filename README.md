# bb

Open Bitbucket URLs from the terminal. That's it.

- **Zero dependencies** — just Python 3.9+ stdlib
- **No auth, no config** — reads `git remote` and opens your browser
- **Single file** — under 100 lines

## Install

```bash
pipx install git+https://github.com/OnurYurteri/bb-cli.git
```

Or clone and install locally:

```bash
git clone https://github.com/OnurYurteri/bb-cli.git
pipx install ./bb-cli
```

## Usage

Run from any git repo with a Bitbucket `origin` remote:

```bash
bb repo              # Open the repository page
bb pr                # New PR from current branch
bb pr 42             # Open PR #42
bb commit            # Open HEAD commit
bb commit abc123     # Open a specific commit
```

Workspace and repo are auto-detected from your git remote (SSH and HTTPS).
Works on macOS, Linux, and Windows.
