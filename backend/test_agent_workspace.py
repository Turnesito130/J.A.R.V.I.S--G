import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import agent_workspace as agent


def prepare_workspace(tmp_path, monkeypatch):
    root = tmp_path / "workspaces"
    workspace_id = "a" * 32
    repo = root / workspace_id
    (repo / ".git").mkdir(parents=True)
    (repo / "src").mkdir()
    (repo / "src" / "main.py").write_text("print('hello')", encoding="utf-8")
    monkeypatch.setattr(agent, "WORKSPACE_ROOT", root)
    return workspace_id, repo


def test_file_listing_and_read(tmp_path, monkeypatch):
    workspace_id, _ = prepare_workspace(tmp_path, monkeypatch)
    assert agent.list_files(workspace_id)["files"] == ["src/main.py"]
    assert agent.read_file(workspace_id, "src/main.py")["content"] == "print('hello')"


def test_write_file_and_create_parent(tmp_path, monkeypatch):
    workspace_id, repo = prepare_workspace(tmp_path, monkeypatch)
    result = agent.write_file(workspace_id, "src/new/module.py", "x = 2\n")
    assert result["saved"] is True
    assert (repo / "src/new/module.py").read_text() == "x = 2\n"


@pytest.mark.parametrize("path", ["../outside.txt", "/etc/passwd", ".git/config", ".env", "src/../../secret"])
def test_blocked_paths(tmp_path, monkeypatch, path):
    workspace_id, _ = prepare_workspace(tmp_path, monkeypatch)
    with pytest.raises(agent.WorkspaceError):
        agent.read_file(workspace_id, path)


def test_blocked_symlink(tmp_path, monkeypatch):
    workspace_id, repo = prepare_workspace(tmp_path, monkeypatch)
    outside = tmp_path / "secret.txt"
    outside.write_text("secret")
    (repo / "leak.txt").symlink_to(outside)
    with pytest.raises(agent.WorkspaceError):
        agent.read_file(workspace_id, "leak.txt")


def test_public_workspace_can_be_cloned_without_github_token(tmp_path, monkeypatch):
    monkeypatch.setattr(agent, "GITHUB_TOKEN", "")
    monkeypatch.setattr(agent, "WORKSPACE_ROOT", tmp_path / "workspaces")
    calls = []
    def fake_git(args, cwd=None):
        calls.append((args, cwd))
        if args[0] == "clone":
            target = Path(args[-1])
            (target / ".git").mkdir(parents=True)
        return ""
    monkeypatch.setattr(agent, "_run_git", fake_git)
    result = agent.create_workspace("owner/repo")
    assert result["status"] == "ready"
    assert calls[0][0][:3] == ["clone", "--depth", "1"]
    assert calls[0][0][3] == "https://github.com/owner/repo.git"
    assert calls[1][0][0:2] == ["switch", "-c"]


def test_invalid_repository_name_is_rejected(monkeypatch):
    monkeypatch.setattr(agent, "GITHUB_TOKEN", "test-token")
    with pytest.raises(agent.WorkspaceError):
        agent.create_workspace("../repo")

def test_blocked_symlink_inside_workspace(tmp_path, monkeypatch):
    workspace_id, repo = prepare_workspace(tmp_path, monkeypatch)
    target = repo / "src" / "main.py"
    (repo / "alias.py").symlink_to(target)
    with pytest.raises(agent.WorkspaceError, match="simbólicos"):
        agent.read_file(workspace_id, "alias.py")


def test_file_size_limit_is_enforced(tmp_path, monkeypatch):
    workspace_id, repo = prepare_workspace(tmp_path, monkeypatch)
    (repo / "large.txt").write_text("x" * (agent.MAX_FILE_BYTES + 1))
    with pytest.raises(agent.WorkspaceError, match="200 KB"):
        agent.read_file(workspace_id, "large.txt")

@pytest.mark.parametrize("repository", ["../repo", "./repo", "owner/.."])
def test_invalid_repository_segments_are_rejected(monkeypatch, repository):
    monkeypatch.setattr(agent, "GITHUB_TOKEN", "test-token")
    with pytest.raises(agent.WorkspaceError, match="propietario/repositorio"):
        agent.create_workspace(repository)


@pytest.mark.parametrize("branch", ["--upload-pack=bad", "../main", "main/"])
def test_invalid_base_branch_is_rejected(monkeypatch, branch):
    monkeypatch.setattr(agent, "GITHUB_TOKEN", "test-token")
    with pytest.raises(agent.WorkspaceError, match="rama"):
        agent.create_workspace("owner/repo", branch)


def test_sync_project_files_copies_nested_files_without_touching_git(tmp_path, monkeypatch):
    workspace_id, repo = prepare_workspace(tmp_path, monkeypatch)
    result = agent.sync_project_files(workspace_id, [
        {"path": "src/app.py", "content": "print('new')\n"},
        {"path": "assets/readme.txt", "content": "asset"},
    ])
    assert result["synced"] == 2
    assert (repo / "src/app.py").read_text() == "print('new')\n"
    assert (repo / "assets/readme.txt").read_text() == "asset"
    assert (repo / ".git").is_dir()


@pytest.mark.parametrize("files", [
    [{"path": "../escape.txt", "content": "x"}],
    [{"path": ".env", "content": "secret"}],
    [{"path": "same.txt", "content": "a"}, {"path": "same.txt", "content": "b"}],
    [{"path": "big.txt", "content": "x" * (agent.MAX_FILE_BYTES + 1)}],
])
def test_sync_project_files_rejects_unsafe_or_oversized_input(tmp_path, monkeypatch, files):
    workspace_id, repo = prepare_workspace(tmp_path, monkeypatch)
    with pytest.raises(agent.WorkspaceError):
        agent.sync_project_files(workspace_id, files)
    assert not (tmp_path / "escape.txt").exists()
