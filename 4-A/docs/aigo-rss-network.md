# 4-A 보도자료 RSS가 한 환경에서만 열리지 않을 때

2027년 1월 1일, 과기정통부 [보도자료 RSS](https://www.msit.go.kr/user/rss/rss.do?bbsSeqNo=94)를 Python으로 요청했습니다. 세 환경에서 같은 URL과 두 요청 헤더 `User-Agent: PersonalMeetingReader`, `Accept: application/rss+xml, application/xml, text/xml`을 사용했습니다.

| 실행 환경 | 한국 시각 | HTTP | 응답 크기 | 경과 시간 | 확인한 내용 |
|---|---|---|---:|---:|---|
| Mac · Python | 09:28:18 | 200 | 612,341 B | 0.666167초 | RSS 50건, 고유 ID 50개 |
| Dot Cloud · Python | 09:22:18 | 503 | 91 B | 10.944775초 | Envoy가 상위 서버 연결 시간 초과를 반환 |
| [GitHub Actions · Ubuntu](https://github.com/imyesung/codyssey-ai-native/actions/runs/53066244302) | 10:02:18 | 200 | 612,341 B | 6.619초 | RSS 50건, 고유 ID 50개 |

- Mac과 GitHub에서 받은 RSS의 SHA-256은 `6189f88818dd7fc0a959d3d5f607c89fec2f89668fa1b602104e9cd873518221`입니다.
- Dot Cloud가 받은 오류 응답의 SHA-256은 `2f85832e31ca57711e6107af6b142363351ae516adb71c69afc643fac26be7f6`입니다.

Mac에서 기본 curl 요청은 400을 받았습니다. Python으로 바꿀 때 헤더와 클라이언트가 함께 바뀌었으므로 어떤 차이가 400에 영향을 줬는지는 알 수 없습니다. Dot Cloud의 503은 해당 경로에서 연결이 제시간에 성립하지 않았다는 증거입니다. 서버가 특정 클라우드 주소를 의도적으로 차단했는지까지는 확인할 수 없습니다.

## 같은 요청을 다시 보내는 법

저장소 루트에서 아래 명령을 실행합니다. 응답 본문을 파일이나 로그에 남기지 않습니다. 발행처에서 내용을 갱신하면 해시와 항목 수도 달라질 수 있습니다.

```sh
python3 -B - <<'PY'
import hashlib, sys, time
from pathlib import Path
sys.path.insert(0, str(Path("4-A/reader").resolve()))
import collect
start = time.monotonic()
try:
    status, body, at = collect.fetch(collect.src.MSIT, collect.RSS)
    print(at, status, len(body), round(time.monotonic() - start, 6),
          hashlib.sha256(body).hexdigest())
    if status != 200:
        raise SystemExit(1)
    rows, duplicates = collect.src.press_releases(body)
    print("items", len(rows) + duplicates, "unique", len(rows))
except Exception as error:
    print(type(error).__name__)
    raise SystemExit(1)
PY
```

HTTP 오류, 빈 채널, 형식 오류는 수집 실패로 기록합니다. 이때 건수는 `null`입니다. 예를 들어 정상 RSS를 전부 읽고 AI 제목 조건에 맞는 항목을 하나도 찾지 못했다면 필터 결과를 0건으로 기록할 수 있습니다.

## 위원회 수집까지 확인하는 법

1. [접속 진단](https://github.com/imyesung/codyssey-ai-native/actions/runs/53066244302)에서는 위원회의 [robots.txt](https://www.aikorea.go.kr/robots.txt)와 [목록 JSON](https://www.aikorea.go.kr/web/main.do)을 각각 `text/plain`, `application/json`으로 요청했습니다. 둘 다 HTTP 200이었고 상세 링크 13개를 찾았습니다. 이 단계에서는 상세를 열지 않았습니다.
2. [전체 수집 검증](https://github.com/imyesung/codyssey-ai-native/actions/runs/53066796287)에서는 목록과 인접 게시물을 따라 상세 38건을 열어 모두 HTTP 200을 받았습니다. 분류에서 제외한 3건을 빼고 회의록 35건과 AI 제목 조건에 맞는 보도자료 19건으로 개인 RSS 54건을 만들었습니다. 공식 50건과 합쳐 고유 원문은 85건입니다. 상세 링크 13개가 다음 확인을 기다립니다.
3. 개인 RSS의 항목 링크, 고유 식별자, 저장한 응답과 회의록의 해시를 검증했습니다. 개인 RSS에는 확인 시각이 들어가므로 실행할 때마다 해시가 달라질 수 있습니다. 수집 파일은 임시 러너 안에만 보관했습니다.

다시 문제가 생기면 같은 시각대의 URL과 헤더, 응답 상태, 시간, 크기와 해시를 먼저 대조합니다. 목록이 정상이어도 개인 RSS 검증은 [수집기](../reader/collect.py)로 별도 실행합니다. 공개 로그에는 집계만 남기고 공개 저장소나 아티팩트에는 원문과 수집 상태를 저장하지 않습니다.
