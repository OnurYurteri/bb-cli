#!/usr/bin/env python3
"""bb – Open Bitbucket URLs from the terminal."""

import platform
import subprocess
import sys


def git(*args):
    """Run a git command and return stripped stdout, or None on failure."""
    try:
        result = subprocess.run(
            ["git", *args], capture_output=True, text=True, check=True
        )
        return result.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def parse_remote(url):
    """Extract (workspace, repo) from a Bitbucket remote URL."""
    url = url.rstrip("/")
    if url.endswith(".git"):
        url = url[:-4]

    if url.startswith("git@"):
        # git@bitbucket.org:workspace/repo
        path = url.split(":", 1)[1]
    elif "://" in url:
        # https://bitbucket.org/workspace/repo
        path = url.split("bitbucket.org/", 1)[1]
    else:
        return None, None

    parts = path.split("/")
    if len(parts) >= 2:
        return parts[0], parts[1]
    return None, None


def open_url(url):
    """Open a URL in the default browser (cross-platform)."""
    print(url)
    system = platform.system()
    if system == "Darwin":
        subprocess.Popen(["open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    elif system == "Linux":
        subprocess.Popen(["xdg-open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    elif system == "Windows":
        subprocess.Popen(["cmd", "/c", "start", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        print(f"Unsupported platform: {system}", file=sys.stderr)


def get_base_url():
    """Return (base_url, workspace, repo) or exit on failure."""
    remote = git("remote", "get-url", "origin")
    if not remote:
        print("Error: not a git repo or no 'origin' remote found.", file=sys.stderr)
        sys.exit(1)

    workspace, repo = parse_remote(remote)
    if not workspace or not repo:
        print(f"Error: could not parse Bitbucket remote: {remote}", file=sys.stderr)
        sys.exit(1)

    return f"https://bitbucket.org/{workspace}/{repo}", workspace, repo


def cmd_repo():
    base, _, _ = get_base_url()
    open_url(base)


def cmd_pr(args):
    base, _, _ = get_base_url()
    if args:
        open_url(f"{base}/pull-requests/{args[0]}")
    else:
        branch = git("rev-parse", "--abbrev-ref", "HEAD")
        if not branch or branch == "HEAD":
            print("Error: could not determine current branch.", file=sys.stderr)
            sys.exit(1)
        open_url(f"{base}/pull-requests/new?source={branch}")


def cmd_commit(args):
    base, _, _ = get_base_url()
    if args:
        sha = args[0]
    else:
        sha = git("rev-parse", "HEAD")
        if not sha:
            print("Error: could not determine HEAD commit.", file=sys.stderr)
            sys.exit(1)
    open_url(f"{base}/commits/{sha}")


USAGE = """\
usage: bb <command> [args]

commands:
  repo            Open the repository page
  pr [id]         Open a PR by ID, or the new-PR page for the current branch
  commit [sha]    Open a commit by SHA, or the HEAD commit
"""


def main():
    args = sys.argv[1:]

    if not args or args[0] in ("-h", "--help"):
        print(USAGE)
        sys.exit(0)

    command, rest = args[0], args[1:]

    if command == "repo":
        cmd_repo()
    elif command == "pr":
        cmd_pr(rest)
    elif command == "commit":
        cmd_commit(rest)
    else:
        print(f"Unknown command: {command}\n", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
