#!/usr/bin/env python3
"""End-to-end RAG smoke test against a running API."""

from __future__ import annotations

import json
import mimetypes
import os
import sys
import uuid
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

E2E_DIR = Path(__file__).resolve().parent
DEFAULT_FIXTURE = E2E_DIR / "test_document.txt"
CASES_PATH = E2E_DIR / "test_cases.json"

def fixture_path() -> Path:
    override = os.environ.get("RAG_TEST_FIXTURE", "").strip()
    if override:
        path = Path(override).expanduser()
        if not path.is_file():
            raise FileNotFoundError(f"RAG_TEST_FIXTURE not found: {path}")
        return path
    return DEFAULT_FIXTURE


def upload_filename(fixture: Path) -> str:
    if fixture.suffix.lower() == ".pdf":
        return "rag_e2e_cibc_ar25_en.pdf"
    return "rag_e2e_cibc_ar25_excerpt.txt"

UNANSWERABLE_PHRASES = (
    "do not know",
    "don't know",
    "does not know",
    "not in the context",
    "no information",
    "cannot answer",
    "unable to answer",
    "not present",
    "not found in",
)


def base_url() -> str:
    return os.environ.get("RAG_API_URL", "http://127.0.0.1:8000").rstrip("/")


def http_json(method: str, url: str, payload: dict | None = None) -> dict:
    data = None
    headers: dict[str, str] = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = Request(url, data=data, method=method, headers=headers)
    with urlopen(request, timeout=120) as response:
        return json.loads(response.read().decode("utf-8"))


def upload_document(url: str, filepath: Path, filename: str) -> dict:
    boundary = f"----RagE2eBoundary{uuid.uuid4().hex}"
    content_type = mimetypes.guess_type(filepath.name)[0] or "text/plain"
    file_bytes = filepath.read_bytes()

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: {content_type}\r\n\r\n"
    ).encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

    request = Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urlopen(request, timeout=120) as response:
        return json.loads(response.read().decode("utf-8"))


def check_keywords(answer: str, keywords: list[str]) -> str | None:
    lowered = answer.lower()
    missing = [kw for kw in keywords if kw.lower() not in lowered]
    if missing:
        return f"missing keywords: {', '.join(missing)}"
    return None


def check_sources(sources: list, expected: bool) -> str | None:
    if expected and not sources:
        return "expected sources but got none"
    return None


def check_unanswerable(answer: str) -> str | None:
    lowered = answer.lower()
    if any(phrase in lowered for phrase in UNANSWERABLE_PHRASES):
        return None
    return "answer does not indicate unknown / not in context"


def run_case(case: dict, chat_url: str) -> tuple[bool, str]:
    response = http_json(
        "POST",
        chat_url,
        {"message": case["question"], "top_k": 8},
    )
    answer = response.get("answer", "")
    sources = response.get("sources") or []

    if case.get("expect_unanswerable"):
        reason = check_unanswerable(answer)
        if reason:
            return False, reason
    else:
        reason = check_keywords(answer, case.get("expect_keywords", []))
        if reason:
            return False, reason

    if "expect_sources" in case:
        reason = check_sources(sources, bool(case["expect_sources"]))
        if reason:
            return False, reason

    return True, "ok"


def main() -> int:
    api = base_url()
    health_url = f"{api}/"
    upload_url = f"{api}/upload"
    chat_url = f"{api}/chat"

    print(f"RAG E2E test -> {api}\n")

    try:
        health = http_json("GET", health_url)
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"FAIL  health check: {exc}")
        print("\nStart the API first: cd backend && uvicorn app.main:app --reload")
        return 1

    if health.get("status") != "ok":
        print(f"FAIL  health check: unexpected response {health!r}")
        return 1

    try:
        fixture = fixture_path()
    except FileNotFoundError as exc:
        print(f"FAIL  {exc}")
        return 1

    upload_name = upload_filename(fixture)

    try:
        upload_result = upload_document(upload_url, fixture, upload_name)
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        print(f"FAIL  upload: HTTP {exc.code} {detail}")
        return 1
    except (URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"FAIL  upload: {exc}")
        return 1

    chunks = upload_result.get("chunks_indexed", 0)
    if chunks < 1:
        print(f"FAIL  upload: no chunks indexed ({upload_result!r})")
        return 1

    print(f"OK    uploaded {upload_name} ({chunks} chunks from {fixture.name})\n")

    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    results: list[tuple[str, bool, str]] = []

    for case in cases:
        name = case.get("name", case["question"][:40])
        try:
            passed, detail = run_case(case, chat_url)
        except HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            passed, detail = False, f"HTTP {exc.code} {body}"
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            passed, detail = False, str(exc)

        status = "PASS" if passed else "FAIL"
        print(f"{status}  {name}: {detail}")
        results.append((name, passed, detail))

    passed_count = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    print(f"\n{passed_count}/{total} passed")

    return 0 if passed_count == total else 1


if __name__ == "__main__":
    sys.exit(main())
