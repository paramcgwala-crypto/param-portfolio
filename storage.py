"""Data save/load. GitHub secrets hon to repo mein commit hota hai, warna local disk par."""
import base64
import json
from pathlib import Path

import requests
import streamlit as st

ROOT = Path(__file__).parent
PROJECTS = "data/projects.json"
PROFILE = "data/profile.json"


def secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:  # secrets.toml hi nahi hai
        return default


def github_on():
    return bool(secret("GITHUB_TOKEN") and secret("GITHUB_REPO"))


def _api(method, url, raw=False, **kw):
    headers = {
        "Authorization": f"Bearer {secret('GITHUB_TOKEN')}",
        "Accept": "application/vnd.github.raw+json" if raw else "application/vnd.github+json",
    }
    r = requests.request(method, f"https://api.github.com/repos/{secret('GITHUB_REPO')}/{url}",
                         headers=headers, timeout=60, **kw)
    r.raise_for_status()
    return r


def _branch():
    return secret("GITHUB_BRANCH", "main")


def _remote(path, ref=None):
    return _api("GET", f"contents/{path}", raw=True, params={"ref": ref or _branch()}).content


@st.cache_data(ttl=60, show_spinner=False)
def _remote_cached(path):
    return _remote(path)


def read_file(path):
    local = ROOT / path
    if local.is_file():
        return local.read_bytes()
    if github_on():
        try:
            return _remote_cached(path)
        except requests.RequestException:
            return None
    return None


def load(path):
    if github_on():
        try:
            return json.loads(_remote_cached(path))
        except requests.RequestException:
            st.warning("GitHub se data nahi aaya, purani local copy dikh rahi hai.")
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def _dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")


def _write_local(files, deletes):
    for path, content in files.items():
        target = ROOT / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    for path in deletes:
        (ROOT / path).unlink(missing_ok=True)


def save(path, change, files=None, deletes=()):
    """Latest JSON par change() lagao, phir JSON + files ek hi commit mein save karo."""
    files = dict(files or {})
    if not github_on():
        data = change(json.loads((ROOT / path).read_text(encoding="utf-8")))
        _write_local({**files, path: _dump(data)}, deletes)
        return

    blobs = {p: _api("POST", "git/blobs", json={
        "content": base64.b64encode(c).decode(), "encoding": "base64"}).json()["sha"]
        for p, c in files.items()}

    for attempt in range(3):
        head = _api("GET", f"git/ref/heads/{_branch()}").json()["object"]["sha"]
        base = _api("GET", f"git/commits/{head}").json()["tree"]["sha"]
        data = change(json.loads(_remote(path, head)))
        json_sha = _api("POST", "git/blobs", json={
            "content": base64.b64encode(_dump(data)).decode(), "encoding": "base64"}).json()["sha"]
        tree = [{"path": p, "mode": "100644", "type": "blob", "sha": s}
                for p, s in {**blobs, path: json_sha}.items()]
        if deletes:
            listing = _api("GET", f"git/trees/{base}", params={"recursive": "1"}).json()["tree"]
            existing = {item["path"] for item in listing}
            tree += [{"path": p, "mode": "100644", "type": "blob", "sha": None}
                     for p in deletes if p in existing]
        new_tree = _api("POST", "git/trees", json={"base_tree": base, "tree": tree}).json()["sha"]
        commit = _api("POST", "git/commits", json={
            "message": "Portfolio update from app", "tree": new_tree, "parents": [head]}).json()["sha"]
        try:
            _api("PATCH", f"git/refs/heads/{_branch()}", json={"sha": commit})
            break
        except requests.HTTPError:
            if attempt == 2:
                raise
    _write_local({**files, path: _dump(data)}, deletes)
    _remote_cached.clear()
