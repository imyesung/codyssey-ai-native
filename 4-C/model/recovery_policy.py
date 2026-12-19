#!/usr/bin/env python3
"""Classify a sanitized AIGO failure event. This tool never executes a retry."""

from __future__ import annotations

from datetime import date
import json
import re
import sys


STAGES = {
    "read_source": "read",
    "read_ledger": "read",
    "generate_text": "generate",
    "generate_cover": "generate",
    "validate_text": "validate",
    "validate_cover": "validate",
    "upload_cover": "write",
    "create_sheet": "write",
    "write_sheet": "write",
    "readback_cover": "read",
    "readback_sheet": "read",
}
PLATFORMS = ("instagram", "blog", "x")
TRANSIENT = frozenset({408, 425, 429, 500, 502, 503, 504})
READBACK = {
    "upload_cover": "readback_cover",
    "create_sheet": "readback_sheet",
    "write_sheet": "readback_sheet",
}
ISSUES = frozenset({
    "transport", "timeout", "service_unavailable", "source_missing",
    "invalid_format", "auth", "permission", "quota", "mismatch",
    "response_lost", "unknown",
})
OUTCOMES = {
    "not_sent", "unknown", "success", "verified_match", "verified_mismatch",
    "verified_no_effect", "not_found", "failed",
}


def _as_nonnegative_int(raw: object, limit: int) -> int:
    if type(raw) is not int or not 0 <= raw <= limit:
        raise ValueError("invalid counter")
    return raw


def _identity(raw: object) -> tuple[str, str, str | None]:
    if not isinstance(raw, dict):
        raise ValueError("expected event object")
    day, article, run = raw.get("day"), raw.get("article_key"), raw.get("round_key")
    if not isinstance(day, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day, re.ASCII):
        raise ValueError("invalid KST day")
    if date.fromisoformat(day).isoformat() != day:
        raise ValueError("invalid KST day")
    if not isinstance(article, str) or not re.fullmatch(r"(?:[0-9]{1,18}|manual)", article):
        raise ValueError("invalid article key")
    if run is not None and (
        not isinstance(run, str) or not re.fullmatch(r"[a-f0-9]{64}", run)
    ):
        raise ValueError("invalid round key")
    if article == "manual" and run is None:
        raise ValueError("manual input needs a round key")
    return day, article, run


def classify(event: object) -> dict:
    day, article, round_key = _identity(event)
    stage = event.get("stage")
    operation = STAGES.get(stage) if isinstance(stage, str) else None
    stage = stage if operation else "unknown"
    status = event.get("http_status")
    if status is not None:
        status = _as_nonnegative_int(status, 599)
        if status < 100:
            raise ValueError("invalid HTTP status")
    attempts = _as_nonnegative_int(event.get("retries_used", 0), 100)
    issue = event.get("issue", "unknown")
    issue = issue if isinstance(issue, str) and issue in ISSUES else "unknown"
    outcome = event.get("outcome", "unknown")
    outcome = outcome if isinstance(outcome, str) and outcome in OUTCOMES else "unknown"
    platform = event.get("platform")
    platform = platform if platform in PLATFORMS and stage == "validate_text" else None
    completed = event.get("completed_steps", [])
    if not isinstance(completed, list):
        raise ValueError("invalid completed steps")
    completed = [s for s in STAGES if s in completed]

    def report(
        level: str, category: str, action: str, note: str,
        *, auto: bool = False, target: str | None = None, delay: int | None = None,
    ) -> dict:
        return {
            "day": day,
            "article_key": article,
            "round_key": round_key,
            "stage": stage,
            "completed_steps": completed,
            "http_status": status,
            "level": level,
            "category": category,
            "next_action": action,
            "suggestion": note,
            "automatic_safe": auto,
            "target": target,
            "delay_seconds": delay,
        }

    if operation is None:
        return report("warning", "unknown_stage", "inspect", "기록한 실패 단계를 확인하세요.")
    if status == 401 or issue == "auth":
        return report("error", "authentication", "alert", "인증이 유효한지 확인하세요.")
    if status == 403 or issue == "permission":
        return report("error", "permission", "alert", "대상 문서와 쓰기 권한을 확인하세요.")
    if outcome == "verified_mismatch" or issue == "mismatch":
        return report("error", "mismatch", "alert", "기존 기록과 해시가 다릅니다. 기존 값을 보존하세요.")
    if issue == "quota":
        return report("error", "quota", "alert", "사용량과 다음 실행 가능 시각을 확인하세요.")
    if issue == "source_missing" or (stage == "read_source" and status in (404, 410)):
        return report("warning", "source_missing", "alert", "지정한 날짜와 기사 원문이 있는지 확인하세요.")
    if (status is None or 200 <= status < 300) and outcome == "success" and issue == "unknown":
        return report("info", "complete", "continue", "완료 기록을 남기고 다음 단계로 넘기세요.", auto=True)

    transient = status in TRANSIENT or issue in ("transport", "timeout", "service_unavailable")
    if operation == "read" and transient:
        if attempts < 2:
            return report("warning", "temporary_read", "retry_stage", "같은 읽기만 다시 시도하세요.",
                          auto=True, target=stage, delay=(5, 30)[attempts])
        return report("error", "retry_budget", "alert", "읽기를 두 번 다시 시도했습니다. 원인을 확인하세요.")

    if operation == "write":
        if outcome == "verified_match" and issue in ("unknown", "response_lost", "timeout", "transport"):
            # Require the caller to verify unique matching data under the same journal key.
            return report("info", "write_verified", "continue", "기존 저장을 확인했습니다. 다시 쓰지 마세요.",
                          auto=True)
        if outcome == "verified_no_effect":
            if not round_key:
                return report("error", "unbound_round", "alert", "같은 회차와 쓰기 시도를 먼저 식별하세요.")
            if attempts < 1:
                return report("warning", "confirmed_unwritten", "retry_stage",
                              "권위 있는 재조회에서 미저장을 확인했습니다. 같은 회차의 이 단계만 다시 시도하세요.",
                              auto=True, target=stage, delay=5)
            return report("error", "retry_budget", "alert", "같은 쓰기는 한 번만 다시 시도합니다.")
        if outcome in ("unknown", "not_found") or transient or issue == "response_lost":
            return report("warning", "uncertain_write", "reconcile", "같은 회차의 저장 상태를 먼저 읽으세요. 단순 미검색은 재시도 근거로 쓰지 마세요.",
                          auto=True, target=READBACK[stage])
        return report("error", "write_failed", "alert", "쓰기 실패 원인을 확인하세요. 다시 쓰기 전에 저장 상태를 읽으세요.")

    if operation == "generate":
        if outcome == "not_sent" and transient and attempts < 2:
            return report("warning", "confirmed_unsent", "retry_stage", "요청이 전송되지 않은 것이 확인됐습니다. 이 생성만 다시 시도하세요.",
                          auto=True, target=stage, delay=(5, 30)[attempts])
        return report("error", "generation_hold", "alert", "생성 요청을 다시 보내지 말고 기존 호출 결과와 사용량을 확인하세요.")

    if operation == "validate" and issue == "invalid_format":
        if stage == "validate_text" and platform and attempts == 0:
            return report("warning", "text_format", "repair_platform", "형식에 실패한 원고 하나만 고치세요.",
                          auto=True, target=platform)
        return report("warning", "format_hold", "alert", "실패한 결과와 검수 기준을 확인하세요.")

    return report("warning", "unclassified", "inspect", "저장 상태와 실패 원인을 확인하세요.")


def main() -> int:
    try:
        event = json.load(sys.stdin)
        decision = classify(event)
    except (ValueError, TypeError):
        print('{"level":"error","category":"invalid_event","next_action":"inspect"}')
        return 2
    print(json.dumps(decision, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
