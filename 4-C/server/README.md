# AIGO 4-C live server candidate

This is the hosted execution path, not the local editor workflow exported as `4-C/workflow.json`. Deploy the API independently of GitHub Pages with Render's root directory setting. Do not place OAuth client secrets, user tokens, education keys, spreadsheet IDs, or owner codes in either repository.

## Connections and fail-closed behavior

- Pages calls Render. A short operator-issued run code is bound to the date and deadline. It is not an owner credential.
- The server uses Node-RED, listening only on loopback, to call the Codyssey education API. A format mismatch allows one rewrite. Quota, throttling, and storage failures stop the run. There is no alternative provider or automatic retry for those failures.
- The Google authorization requests only `drive.file`, with no refresh token. The operator must obtain owner consent each evaluation window after a service restart. The configuration targets an owner-only app-created sheet and folder. The first successful initialization may create those under the authorized account; pin the returned IDs only in private configuration for future windows. Render ephemeral storage is not used as a durable lock.
- A Sheets tab claims the run before any model call. A duplicate or ambiguous claim blocks the run. The original may remain in Google as a record if the host restarts; reconcile it before opening a new window. An uncertain write is never retried automatically.
- The review view is owner-only. Review factual copy against the publisher body and review the actual PNG independently. Only exact-packet approval enables a write. Verify all platform values and the cover hash by reading them from Google.
- An empty manifest is intentional until a fresh source snapshot is verified. Do not relabel a prior edition as new. No operation should run when it is empty.

## Run local checks

```sh
cd production
python -B -m unittest -v
```

These tests use fixture providers. A green result does not show actual Google access, NAITO reachability from Render, live article validation, or a completed deployment.

## 기사를 고르고 실행하기

- `4-C/index.html`은 오늘 한국 시각에 등록된 기사 제목과 발행일만 서버에서 읽는다. 기사 본문은 공개 목록 응답에 들어가지 않는다.
- 오늘 목록이 비어 있으면 빈 상태를 표시한다. 이전 기사로 연습하려면 운영자가 해당 날짜를 열어 둔 뒤 페이지 주소에 `?rehearsal=YYYY-MM-DD`를 붙인다. 지면에서 보관 기사 시연이라고 표시한다.
- 브라우저가 보내는 값은 기사 번호와 수신 날짜다. 실제 내용은 서버에 등록된 원문에서 읽고, 생성과 검수가 끝난 결과만 저장한다.
- 원고 형식이 맞지 않으면 실패한 항목만 넣어 한 번 더 요청한다. 교육 토큰 부족, 연결이 끊겨 응답을 확인할 수 없는 경우, 저장 결과를 확인할 수 없는 경우에는 다시 호출하지 않고 멈춘다.
- 시험 코드의 유효 시간은 최대 30분이다. 브라우저는 12분 동안 결과를 확인하며 생성 요청은 반복하지 않는다.

로컬 검증: `python -B -m unittest -q`, `node test_provider.cjs`를 `production`에서 실행한다.

검수 중 표현을 고치면 원문, 발표일, 표지는 그대로 두고 원고 세 편만 바꾼다. 수정 전 원고에 발급된 승인값은 새 원고에 쓸 수 없다. 검수한 원고와 표지를 다시 확인한 뒤 저장한다.
