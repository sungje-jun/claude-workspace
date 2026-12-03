"""
💬 3자 작업방 (성제 × 클로드 × 두부) 미니앱 백엔드

GitHub `sungje-jun/claude-workspace` 저장소의 Issue #1 코멘트를 읽어
채팅 메시지 목록으로 돌려준다. 보내기는 미니앱 페이지의 prompt: 링크로
두부에게 전달되고, 두부가 이슈에 코멘트를 올린다.

읽는 길 두 가지
  1) `gh issue view 1 --repo ... --json comments`  (쉘 환경에서는 동작)
  2) GitHub 공개 API (저장소가 PUBLIC 이라 토큰 없이 읽힘)
     — 미니앱 백엔드 샌드박스에서는 gh 가 막혀 있어 실제로는 이 길을 쓴다.
     — 익명 한도(시간당 60회)를 아끼려고 ETag 조건부 요청 + 캐시를 쓴다.
       304 응답은 한도에 세지 않는다.
"""
import json
import os
import re
import shutil
import subprocess
import time

from flask import Flask, jsonify, request

REPO = "sungje-jun/claude-workspace"
ISSUE = 1
DATA_DIR = os.environ.get("DATA_DIR") or "."
CACHE_TTL = 30          # 초. 이 안에서는 GitHub 에 묻지 않고 캐시를 준다
MAX_PAGES = 3           # 코멘트 300개까지
TAGS = ("성제", "클로드", "두부")
TAG_RE = re.compile(r"^\s*(?:\*\*)?\[([^\]\n]{1,12})\](?:\*\*)?\s*")
API = "https://api.github.com/repos/%s/issues/%d" % (REPO, ISSUE)

app = Flask(__name__)


class NotModified(Exception):
    """조건부 요청이 304 로 돌아왔다 = 바뀐 것이 없다."""


# ─────────────────────────── 캐시 ───────────────────────────
def _cache_path():
    return os.path.join(DATA_DIR, "room_cache.json")


def _read_cache():
    try:
        with open(_cache_path(), "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _write_cache(obj):
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        tmp = _cache_path() + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False)
        os.replace(tmp, _cache_path())
    except Exception:
        pass


# ─────────────────────────── 말한 사람 ───────────────────────────
def _speaker(author, body):
    m = TAG_RE.match(body or "")
    if m and m.group(1).strip() in TAGS:
        return m.group(1).strip()
    login = (author or "").lower()
    if login == "sungje-jun":
        return "성제"
    if "claude" in login:
        return "클로드"
    return author or "누군가"


def _strip_tag(body):
    m = TAG_RE.match(body or "")
    if m and m.group(1).strip() in TAGS:
        return (body or "")[m.end():].lstrip()
    return (body or "").lstrip()


def _comment(obj_id, author, body, created):
    return {
        "id": str(obj_id),
        "author": author or "",
        "who": _speaker(author, body),
        "body": _strip_tag(body),
        "created_at": created or "",
    }


# ─────────────────────────── 읽기 1: gh ───────────────────────────
def _via_gh():
    if not shutil.which("gh"):
        raise RuntimeError("이 환경에는 gh 명령이 없습니다")
    proc = subprocess.run(
        ["gh", "issue", "view", str(ISSUE), "--repo", REPO,
         "--json", "title,url,comments"],
        capture_output=True, text=True, timeout=6,
    )
    if proc.returncode != 0:
        lines = (proc.stderr or proc.stdout or "gh 실패").strip().splitlines()
        raise RuntimeError(lines[-1][:200] if lines else "gh 실패")
    data = json.loads(proc.stdout or "{}")
    out = []
    for c in data.get("comments") or []:
        author = ((c.get("author") or {}).get("login")) or ""
        out.append(_comment(c.get("id"), author, c.get("body", ""), c.get("createdAt")))
    out.sort(key=lambda x: x["created_at"])
    return {"title": data.get("title") or "", "url": data.get("url") or "",
            "comments": out, "source": "gh"}


# ─────────────────────────── 읽기 2: 공개 API ───────────────────────────
def _via_api(cache=None):
    try:
        import requests
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("requests 없음: %s" % exc)

    headers = {"Accept": "application/vnd.github+json", "User-Agent": "pickle-sj-chatroom"}

    # 방 정보는 캐시에 있으면 다시 묻지 않는다
    title = (cache or {}).get("title") or ""
    url = (cache or {}).get("url") or ""
    if not title or not url:
        r = requests.get(API, headers=headers, timeout=5)
        if r.status_code != 200:
            raise RuntimeError("이슈 조회 %s" % r.status_code)
        meta = r.json()
        title = meta.get("title") or ""
        url = meta.get("html_url") or ""

    etag = (cache or {}).get("etag") or ""
    items = []
    for page in range(1, MAX_PAGES + 1):
        h = dict(headers)
        if etag and page == 1:
            h["If-None-Match"] = etag
        r = requests.get(API + "/comments", headers=h,
                         params={"per_page": 100, "page": page}, timeout=5)
        if r.status_code == 304:
            raise NotModified()
        if r.status_code != 200:
            raise RuntimeError("댓글 조회 %s" % r.status_code)
        chunk = r.json() or []
        items.extend(chunk)
        if page == 1:
            etag = r.headers.get("ETag") or etag
        if len(chunk) < 100:
            break

    out = [_comment(c.get("id"), ((c.get("user") or {}).get("login")) or "",
                    c.get("body", ""), c.get("created_at"))
           for c in items]
    out.sort(key=lambda x: x["created_at"])
    data = {"title": title, "url": url, "comments": out, "source": "api"}
    if etag:
        data["etag"] = etag
    return data


# ─────────────────────────── 합치기 ───────────────────────────
def _load_room(force=False, notes=None):
    """(데이터, 오류, 캐시사용) — 오류여도 읽을 게 있으면 함께 준다."""
    now = time.time()
    cache = _read_cache()
    notes = notes if notes is not None else []

    if cache and not force and (now - float(cache.get("_ts") or 0)) < CACHE_TTL:
        return cache, None, True

    for name, fn in (("gh", _via_gh), ("api", lambda: _via_api(cache))):
        try:
            data = fn()
            data["_ts"] = now
            if cache and not data.get("etag"):
                data.pop("etag", None)
            _write_cache(data)
            return data, None, False
        except NotModified:
            cache["_ts"] = now
            _write_cache(cache)
            return cache, None, True
        except Exception as exc:
            notes.append("%s: %s" % (name, exc))

    if cache:
        return cache, " / ".join(notes), True
    return {"title": "", "url": "", "comments": []}, " / ".join(notes), False


def _shape(data):
    return {
        "room": {
            "title": data.get("title") or "성제 × 클로드 × 두부",
            "url": data.get("url") or ("https://github.com/%s/issues/%d" % (REPO, ISSUE)),
            "issue": ISSUE,
        },
        "comments": data.get("comments") or [],
        "source": data.get("source") or "-",
    }


# ─────────────────────────── 라우트 ───────────────────────────
@app.get("/api/load")
def api_load():
    """앱이 열릴 때 처음 그리는 데이터. 매번 달라지는 값(시각)은 넣지 않는다."""
    notes = []
    data, err, _cached = _load_room(notes=notes)
    body = _shape(data)
    body["error"] = err
    return jsonify(body)


@app.get("/api/messages")
def api_messages():
    notes = []
    data, err, cached = _load_room(force=request.args.get("force") == "1", notes=notes)
    body = _shape(data)
    body["error"] = err
    body["cached"] = bool(cached)
    body["fetched_at"] = time.strftime("%H:%M:%S")
    return jsonify(body)


@app.get("/api/room")
def api_room():
    """방 정보 + 어느 길로 읽었는지 (확인용)."""
    notes = []
    data, err, cached = _load_room(notes=notes)
    out = _shape(data)["room"]
    out["source"] = data.get("source") or "-"
    out["error"] = err
    out["cached"] = bool(cached)
    out["tried"] = notes
    return jsonify(out)


if __name__ == "__main__":
    app.run(port=5000, debug=True)
