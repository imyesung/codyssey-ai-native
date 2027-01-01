# AIGO

원문은 주 1회 비공개로 수집하고 매월 1일에 지난달의 글과 원문 목록을 공개하는 것이 운영 기준입니다. 기존 일일 지면에서는 기사와 같은 원문을 다룬 영상을 볼 수 있습니다.

## 발표 화면

- [2026년 12월호 · 특허 검색창에 기술 이름 대신 동작을 쓴다면](https://imyesung.github.io/codyssey-ai-native/4-A/index.html?month=2026-12). 2027년 1월 1일 발행. 일일 기록에서 확인한 100건과 1월 1일 추가로 확인한 57건을 구분했습니다.
- [AIGO 첫 화면](https://imyesung.github.io/codyssey-ai-native/4-A/index.html). 가장 최근에 발행한 월간호가 열립니다. 상단의 [최근 일일 지면](https://imyesung.github.io/codyssey-ai-native/4-A/index.html?daily)에서 마지막 일간 기사와 영상을, **보관 지면**에서 월별 지면과 날짜별 기사를 볼 수 있습니다.
- [12월 13일 지면](https://imyesung.github.io/codyssey-ai-native/4-A/index.html?day=2026-12-13). 일요일에 받은 원문 77건을 보존하고, 동지 팥티 기사와 영상을 14일에 붙였습니다.
- [운영 화면 기기별 보기](https://imyesung.github.io/codyssey-ai-native/4-A/figma/%EC%9A%B4%EC%98%81%ED%99%94%EB%A9%B4.html). 같은 배포 화면을 데스크톱 1440px, 태블릿 768px, 모바일 390px에서 확인합니다.
- [세 기기 클릭 안내](figma/클릭안내.md). DDP 기사 제목을 눌러 본문을 열고, 읽던 검색 결과로 돌아가는 화면입니다. Figma 원본의 클릭 연결은 배포 화면과 구분해 두었습니다.
- [Figma 4-A 발표: 12월 14일 운영 화면과 시연](https://www.figma.com/design/mRYUQgN4Liu4z5LTu5FhnZ/AIGO?node-id=213-2). 초대 전용입니다. 위쪽에 실제 데스크톱, 태블릿, 모바일 화면을 놓고, 아래에 시안의 클릭과 목록 복귀를 모았습니다. 배포 지면은 위의 AIGO 링크에서 열 수 있습니다.

## 파일 위치

- `ui/`: 모바일 운영 화면 3장입니다. [12월 14일 첫 지면 시안](ui/화면1_메인.png), [보관 원문 목록](ui/화면2_목록.png), [DDP 본문](ui/화면3_상세.png) 순서입니다.
- `figma/`: [클릭 안내](figma/클릭안내.md), Figma 연결 캡처, 운영 화면 비교와 캡처가 들어 있습니다. Figma 연결 캡처에는 제작 당시의 시안이 보입니다.
- [작업 로그](작업로그.md): 이미지 생성 프롬프트, 후가공과 화면 전환을 바꾼 이유입니다.
- [코랩 세션 리포트](코랩세션리포트.md): 조원과 나눈 질문과 작업 비교입니다. 공개본은 이름과 조를 가렸습니다.

`index.html`에서 월간 지면과 일일 지면을 엽니다. `안건읽기.html`에서는 보관 지면과 상세를 볼 수 있습니다. `today.json`은 마지막 일일 기사와 수집 기록입니다. `editions/`에 날짜별 기록, `media/`에 같은 날의 영상, 표지, 자막을 둡니다. 발표할 때는 이 파일들을 각각 열 필요 없이 위의 지면 링크를 사용합니다.

이미지 생성에는 OpenAI ImageGen, 화면 편집과 연결에는 Figma, 웹 변환에는 ChatGPT를 사용했습니다.

## 원문 수집과 개인 RSS

이전 4-A `reader-v2`의 소스는 확인하지 못했습니다. [새 수집기](reader/collect.py)는 4-B의 공개 회의 탐색 순서와 [원문 변환 규칙](reader/records.py)을 가져와 Python 3.9 이상 표준 라이브러리로 실행합니다. 기준은 커밋 `65e4603efb1128f6f9f8a64eb5bc370d60501992`입니다. 두 파일의 첫머리에 각각 참조한 4-B 파일의 Git 객체 번호를 적었습니다. 실행 중 4-B를 불러오지 않습니다.

- 과기정통부 [공식 RSS](https://www.msit.go.kr/user/rss/rss.do?bbsSeqNo=94)는 보도자료 전체를 읽습니다. 같은 게시물 번호는 한 번만 셉니다.
- 위원회는 robots.txt를 확인하고 목록과 상세 JSON에서 회의록을 읽습니다. 분과 게시판에 섞인 특위와 전담반 등은 제외합니다. 한 번에 상세 주소를 최대 38개 확인합니다.
- Python의 `ElementTree`로 회의록과 공식 RSS 중 제목에 ‘인공지능’ 또는 ‘AI’가 들어간 보도자료를 묶어 개인 RSS를 만듭니다. 두 피드가 공유하는 보도자료는 원문 목록에서 한 주소로 합치고 수신 경로 두 개를 남깁니다.

4-A 폴더에서 `python3 reader/collect.py ~/aigo-private/run-001`을 실행하면 새 비공개 폴더가 생깁니다. 기존 폴더와 Git 작업 트리 안에는 쓰지 않습니다. 다음 실행에서는 새 출력 경로와 함께 `--previous ~/aigo-private/run-001/manifest.json`을 지정하면 최초 확인 시각과 대기 목록을 이어 갑니다.

`manifest.json`에는 원문 날짜, 확인 시각, 응답 상태와 SHA-256을 남깁니다. 원본 응답은 `raw/`, 회의록은 `minutes/`, 개인 RSS는 `rss/personal.xml`에 둡니다. 수집이 불완전하면 종료 코드는 1이고 해당 건수는 `null`입니다. 일부만 받았을 때는 `received`로 확인한 수를 따로 표시합니다. 양쪽 모두 실패하면 빈 RSS를 만들지 않습니다. 일일 지면과 영상은 바뀌지 않습니다.

## GitHub Actions 접속 확인

[진단 워크플로](../.github/workflows/aigo-rss-network-check.yml)는 공개 저장소에서 `test/aigo-rss-network-20270101` 브랜치를 만드는 첫 push에만 동작합니다. 저장소 읽기 권한과 표준 Ubuntu 러너를 쓰며 제한 시간은 3분입니다. 코드를 내려받거나 원문과 상태 파일을 올리는 단계는 없습니다.

첫 진단이 성공한 뒤 [전체 수집 검증](../.github/workflows/aigo-rss-full-check.yml)에서 수집기만 내려받아 위원회 상세와 개인 RSS를 확인했습니다. 두 작업 모두 테스트 브랜치에서 한 번씩 실행했습니다. [세 환경의 응답 비교와 재현 방법](docs/aigo-rss-network.md)에 HTTP 503과 수집 결과 0건을 구분하는 기준을 적었습니다.

공개 저장소의 표준 러너는 [GitHub 무료 사용 범위](https://docs.github.com/en/billing/concepts/product-billing/github-actions)에 들어갑니다. [러너 실행 환경](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners)은 작업마다 새로 만들어집니다. [공개 저장소의 아티팩트](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts)는 읽기 권한이 있으면 내려받을 수 있고 보관 기간이 지나면 만료됩니다.

## 주 1회 수집과 매월 1일 발행

1. 일요일 오전 7시 17분(한국 시간)에 비공개 보관처에서 직전 기록을 읽고 대기 중인 상세 주소를 이어서 확인합니다. 실제로 받은 시각과 응답 해시를 새 경로에 저장합니다. 이 공개 저장소에는 예약 작업을 두지 않습니다.
2. 과기정통부 RSS는 확인 당시 최신 50건을 제공했습니다. 두 수집 사이에 보도자료가 50건을 넘으면 일부가 목록에서 빠질 수 있습니다. [누락 가능성을 판단하는 방법](docs/aigo-rss-network.md#주간-수집-사이의-공백)을 따라 확인 범위를 표시합니다.
3. 매월 1일 발행 전에 전월 자료를 마지막으로 확인합니다. 그날 주간 수집을 이미 마쳤다면 같은 결과를 씁니다. 장애를 보완하거나 월초에 추가로 찾은 자료는 실제 확인 날짜로 남기고, 지난 수집 시점에 받았다고 기록하지 않습니다.
4. 주간 기록과 추가 확인 결과를 원문 주소별로 모아 기사와 출처를 대조합니다. 전월호만 글로 발행하고 일일 지면이나 영상을 새로 만들지 않습니다.

## 공개 월간 지면과 비공개 검토본

공개 주소의 `?month=2026-12`는 [12월호](monthly/2026-12.json)를 읽습니다. 공개본에는 기사와 출처, 원문 제목과 주소, 원문 날짜, 확인 날짜, 수집 범위만 담습니다. 발행일은 해당 월이 끝난 다음 날입니다. 일일 지면을 새로 발행하거나 영상을 추가하지 않습니다.

발행할 때는 검수를 마친 공개본을 `monthly/YYYY-MM.json`으로 추가합니다. GitHub Pages가 배포할 때 [월간 목록](monthly/issues.txt)을 자동으로 만듭니다. 첫 화면은 한국 시간으로 발행일이 지난 지면을 최신순으로 확인합니다. 최신호를 읽을 수 없으면 직전 정상 호를, 월간호가 없으면 최근 일간 기록을 보여 줍니다. `?month=YYYY-MM`은 요청한 호만 엽니다.

- 12월호(`aigo-public-monthly-v1`)는 기사 제목에서 당일 지면과 영상으로 연결됩니다.
- 주간 수집으로 만든 공개본(`aigo-public-monthly-v2`)은 제목에서 발행처 원문으로 연결됩니다. `sections[].articles[]`에 `day`를 넣지 않습니다. `coverage.checked_days`는 실제 확인일을 중복 없이 오름차순으로, `coverage.note`는 수집 범위와 누락 가능성을 독자에게 설명하는 글로 작성합니다.
- 주간 검토본에서 집계한 `counts`와 원문별 `url`, `title`, `source_date`, `checked_on`, `category`만 기사와 함께 옮깁니다. 해당 월에 확인한 원문은 `in_month`, 다음 달 1일에 처음 확인한 원문은 `later_only`입니다. `published_on`은 실제 발행일입니다. 비공개 검토본과 수집 이력은 배포하지 않습니다. [모의 지면과 검증 예시](tests/monthly-public.cjs)를 참고하세요.

월간 검토본은 원문 날짜가 해당 월인 자료를 주소별로 모읍니다. 일일 지면에 남은 확인 시각과 다음 달 이후에 받은 시각을 한국 시간으로 나눠 보여 줍니다. 예를 들어 1월에 찾아낸 12월 보도자료는 12월 수신 건수에 더하지 않습니다. 일일 기록이 없는 날은 수신량을 알 수 없습니다.

12월호에 사용한 [월간 빌더](monthly/build.cjs)의 기본 입력은 기존 일일 지면과 월이 끝난 뒤의 추가 수집 기록 한 개입니다. 검토본 형식은 `aigo-monthly-v1`입니다. 원문 날짜는 `source_date`, 확인 시각은 `observations[].observed_at`, 검토본 생성 시각은 `generated_at`입니다. 발행 전이라 `published_on`은 `null`입니다. 일일 지면과 월간 검토본은 서로 다른 형식으로 검사합니다.

4-A 폴더에서 Node.js 22로 `node monthly/build.cjs 2026-12 ~/aigo-private/run-001/manifest.json ~/aigo-private/2026-12.json`처럼 실행합니다. 출력은 저장소 밖의 새 파일로 제한합니다. `python3 -m http.server 8000 --bind 127.0.0.1`로 4-A만 열고 `http://127.0.0.1:8000/index.html?review`에서 검토 파일을 선택합니다. 브라우저가 파일을 직접 읽으며 서버에 전송하지 않습니다.

## Weekly review

2027년 1월호부터 주간 기록을 합칠 때는 `--weekly` 사용. 4-A 폴더에서 실행. `ARCHIVE`는 검증한 비공개 보관처, `REVIEW`는 Git 저장소 밖의 비공개 출력 폴더.

```sh
node monthly/build.cjs --weekly 2027-01 "$ARCHIVE"/snapshots/*/manifest.json "$REVIEW"/2027-01.json
```

- 출력은 발행 전 검토용 `aigo-weekly-review-v1` JSON. 기존 `?review`용 파일과 별도. 새 파일만 생성. 공개 지면, 일일 기록, 영상 변경 없음.
- 원문 날짜로 월을 정하고 같은 주소는 한 건으로 집계. 여러 번 받은 원문은 `observations`에 확인 시각, 수신 경로, 당시 제목 보존. 한국 시간 기준 해당 월에 확인한 건은 `in_month`, 월이 끝난 뒤에만 확인한 건은 `later_only`.
- `coverage.runs`에서 수집별 출처 상태, 실제 수신 건수와 대기 건수 확인. 실패 시 `count`는 `null`, 부분 수신 시 `received`에 실제 건수 기록. `coverage.json`이 있으면 원본 SHA-256과 수집 상태 대조.
- `missing_weeks`는 일요일 07:17 KST가 지났지만 해당 주 기록이 없는 경우. `upcoming_weeks`는 수집 예정. `possible_gap`은 공식 RSS 50건 이상이 직전 성공 기록과 하나도 겹치지 않는 경우. 누락 건수는 미상.

## 로컬 검증

- `python3 -B -m unittest discover -s tests -v`로 수집 실패, 중복, 다음 실행의 대기 목록과 진단 워크플로를 검사합니다.
- `node --test monthly/test.cjs monthly/weekly.test.cjs`로 기존 일일 기록과 월간 검토본의 날짜, 출처와 집계를 대조합니다.
- `node tests/monthly-public.cjs`로 Chrome에서 첫 화면과 월별 고정 주소, 한국 시간 기준 월 전환, 읽을 수 없는 최신호의 대체 지면, 12월호 원문 링크와 비공개 검토본의 분리를 확인합니다.
- Chrome과 Playwright가 있는 환경에서 `node tests/daily.cjs`로 최근 지면, 영상, 글 전용 화면, 목록 복귀와 로고 위치를 확인합니다. `today.json`을 읽을 수 없으면 보관 목록의 가장 최근 날짜와 지면 날짜가 같은지 검사한 뒤 표시합니다.

## 원문과 화면 설계 참고

- 원문: [동지 팥티 보도자료](https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=3188088), [국가인공지능전략위원회 회의록](https://www.aikorea.go.kr/operation/meeting_sub_view.html?num=1171).
- 링크와 복귀: [미국 정부 디자인 시스템](https://designsystem.digital.gov/components/link/), [W3C H30](https://www.w3.org/WAI/WCAG22/Techniques/html/H30), [W3C G91](https://www.w3.org/WAI/WCAG22/Techniques/general/G91), [영국 정부 디자인 시스템](https://design-system.service.gov.uk/components/back-link/).
