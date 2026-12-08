# 뉴스 수집함 실행 안내

## 발표 보기와 자동 수집

발표만 보려면 [발표 페이지](https://imyesung.github.io/codyssey-ai-native/4-B/)를 연다. 첫 화면에서 12월 8일 저장한 기사와 요약을 읽는다. 재생 버튼은 당시 수집 순서를 보여 준다. [Grist 보기 링크](https://ai-policy-news-grist.limyesung.chatgpt.site/table.html?p=2)에서도 같은 행을 열 수 있다.

실제 수집을 검증한 곳은 Codex Cloud의 Linux 작업환경이다. 직접 운영할 때는 예약 시각에 Node-RED 프로세스, 모델 서버, 쓰기 가능한 Grist가 실행 중이어야 한다. 사용자 브라우저와 발표 페이지는 닫아도 된다. GitHub Pages는 발표 파일을 제공한다.

## 저장된 결과와 RSS 원문 열기

GitHub에서 [RSS 수집실](../docs/rss-briefing.html)을 열고 **Download raw file**을 눌러 HTML을 내려받는다. 브라우저로 파일을 열면 12월 8일 저장한 예시와 위원회 회의 목록을 볼 수 있다. ‘RSS 두 종류 살펴보기 → XML 원문’에서 ‘부처 공식 RSS’ 또는 ‘개인 회의록 RSS’를 고른다. GitHub에서 이미지만 보려면 [편집기 화면](../assets/workflow-diagram.png)과 [Grist 저장 화면](../assets/grist-results.png)을 연다.

현재 피드도 확인하려면 저장소 루트에서 다음 명령으로 발표 서버를 켠다. Node.js와 npm, Python 3가 필요하다.

```sh
cd 4-B/node-red
npm run present
```

‘XML 원문’을 열면 발표 서버가 `/msit.xml`로 전달한 과기정통부 공식 RSS가 보인다. 개인 피드도 켜면 `/meetings.xml`로 읽은 회의록 XML과 목록을 함께 볼 수 있다. 화면의 출처 표시로 현재 받은 자료와 12월 8일 저장 예시를 구별한다. 모션을 재생하면 당시 수신의 순서가 보인다. 새 기사를 골라 Qwen과 Grist까지 실행할 때는 아래 편집기의 **‘지금 수집’**을 누른다. [내 컴퓨터의 RSS 수집실](http://127.0.0.1:8784/)

## 내 컴퓨터에서 처음 실행하기

아래 명령은 저장소를 내려받은 Linux 또는 macOS의 터미널을 기준으로 한다. Grist용 Docker, Node.js 22.12 이상과 npm, 모델 설치 도구용 Python 3.12와 Bash를 준비한다. 최초 설치 시 Grist 이미지, llama.cpp 실행 파일과 Qwen 가중치를 내려받을 네트워크와 디스크 공간이 필요하다. 이미 로컬 OpenAI 호환 모델 서버가 있으면 2단계에서 해당 서버 주소와 모델 이름을 사용할 수 있다.

### 1. Grist와 빈 뉴스표

터미널에서 전용 로컬 Grist를 시작한다. 아래 이메일은 이 컨테이너의 로컬 계정용 예시값이다.

```sh
docker run -d --name codyssey-b-news --restart unless-stopped \
  -p 127.0.0.1:8491:8484 -v codyssey-b-news:/persist \
  -e GRIST_IN_SERVICE=true -e GRIST_TELEMETRY_LEVEL=off \
  -e GRIST_SINGLE_ORG=news -e GRIST_LANG=ko \
  -e GRIST_DEFAULT_EMAIL=editor@example.invalid \
  gristlabs/grist@sha256:edbfebfa523d3ebc01280f138fb676ae31c9b774894a43676feada23ef2ef8d5
```

1. [로컬 Grist 홈](http://127.0.0.1:8491/)의 ‘새로 추가 → 문서 가져오기’에서 [빈 뉴스표](news-template.grist)를 연다. 이미 만들어 둔 컨테이너가 멈춰 있으면 `docker start codyssey-b-news`로 다시 켠다.
2. 가져온 문서의 문서 설정에서 문서 ID를 확인한다. 표 ID는 `News`다. 계정 설정의 API 키 항목에서 이 문서에 쓰기 권한이 있는 계정의 키를 준비한다.
3. 기사와 열 형식을 내 Grist에서도 확인하려면 [뉴스 수집함 사본](news.grist)을 별도로 가져온다. 시민토론회 제목 왼쪽의 행 번호를 클릭하고 스페이스 키를 누르면 두 줄 요약, 원문 주소, 발행일이 카드로 열린다. 이 로컬 주소는 Grist를 켠 컴퓨터에서 사용한다.

### 2. 로컬 Qwen 서버

저장소 루트에서 모델 서버를 시작한 뒤 이 터미널을 켜 둔다.

```sh
bash 4-B/model/start-model.sh
```

설치 도구는 실행 파일과 모델의 SHA-256을 대조한다. Qwen3-4B-Instruct-2507은 llama.cpp에서 `aigo-editor`라는 이름으로 실행된다. Node-RED가 요청할 주소는 `http://127.0.0.1:1885/v1/chat/completions`다. 이 로컬 모델에는 외부 AI 서비스의 API 키가 필요하지 않다. [모델 시작 파일](../model/start-model.sh)

### 3. Node-RED 연결 설정

새 터미널을 저장소 루트에서 열고 실행한다.

```sh
cd 4-B/node-red
npm ci
cp -n .env.example .env
chmod 600 .env
```

제공한 버전은 Node-RED 5.0.10이다. 편집기는 이 컴퓨터의 루프백 주소에 바인딩한다. Grist 인증 헤더는 HTTPS 또는 이 컴퓨터의 루프백 HTTP 주소로만 전송한다. 모델에 인증값을 설정한 경우에도 같은 제한을 적용한다. URL에 아이디나 비밀번호를 넣으면 모델 호출 전에 중단한다. 시작 스크립트가 로컬 서비스 통신을 프록시 예외에 추가한다.

같은 폴더의 `.env`를 열고 아래 값들을 맞춘다. 실제 인증값은 Git에서 제외한 이 파일에만 적는다. [공개 설정 예시](.env.example)

| 변수 | 채울 값 |
|---|---|
| `B_GRIST_RECORDS_URL` | 예시 주소의 `DOCUMENT_ID`를 1단계에서 확인한 문서 ID로 교체한다. 주소 끝은 `/tables/News/records`다. |
| `B_GRIST_AUTH` | 큰따옴표 안에 `Bearer`와 공백 하나를 쓰고 내 Grist API 키를 붙인다. |
| `B_FEED_OFFICIAL` | 예시에 든 과기정통부 공식 RSS를 쓴다. 부처의 ‘RSS 이용안내 → 보도자료 → RSS로 보기’에서 같은 주소를 확인할 수 있다. [안내 페이지](https://www.msit.go.kr/contents/cont.do?sCode=user&mPid=147&mId=173) / [공식 RSS](https://www.msit.go.kr/user/rss/rss.do?bbsSeqNo=94) |
| `B_FEED_MEETINGS` | 기본값은 빈칸이다. 아래 개인 회의록 피드도 구독하는 경우 주소를 채운다. |
| `B_MODEL_URL`, `B_MODEL_ID` | 2단계의 로컬 요청 주소와 모델 이름을 사용한다. 다른 로컬 호환 서버를 켰으면 그 서버에 맞춘다. |

### 4. 기사 한 건 수집

설정을 저장하고 같은 터미널의 `4-B/node-red`에서 실행한다.

```sh
npm start
```

1. [로컬 Node-RED 편집기](http://127.0.0.1:1889/)의 ‘뉴스 수집함’ 탭을 연다. 최초 시작 시 루트의 내보내기 파일을 편집기 작업 폴더로 가져온다. 이후에는 편집한 흐름과 원문 링크별 처리 기록을 이어 쓴다.
2. ‘지금 수집’ 블록 왼쪽의 작은 네모를 누른다. 오른쪽 디버그 창에서 ‘실행 결과’를 확인한다. `stored`면 Grist의 뉴스표에 들어간 행을 연다. 현재 피드에 유효한 후보가 없으면 `empty`, 후보가 모두 기존 기사면 `duplicate`로 끝날 수 있다. 기사 목록은 시간에 따라 달라진다.
3. ‘매일 서울 09:00’ 블록을 두 번 눌러 시간대 `Asia/Seoul`을 확인한다. 예약 시각에 컴퓨터, Node-RED 프로세스, 모델, Grist가 켜져 있으면 같은 경로가 자동으로 시작한다. 환경 파일을 바꾼 경우 편집기를 다시 시작해 새 값을 읽게 한다. [단계별 흐름과 오류 처리](../docs/workflow-guide.md) / [12월 8일 실행 기록](../responses/run-evidence.json)

이전 내보내기를 이미 실행한 경우에는 편집기에서 기존 흐름을 백업하고 새 버전의 수집 흐름으로 교체해 배포한다. 같은 일정이 두 번 실행되지 않도록 활성 수집 흐름을 하나로 유지한다.

기존 Node-RED를 쓰는 경우 팔레트에 `node-red-contrib-cron-plus` 2.2.4, `node-red-contrib-moment` 5.0.0, `node-red-contrib-semaphore` 1.0.1을 설치한다. 편집기 메뉴의 ‘가져오기’로 [workflow.json](../workflow.json)을 열고 배포한다. 같은 환경 변수를 제공하고 기본 context 저장소를 `localfilesystem`(`cache: false`)으로 지정하면 재시작 후 시도 횟수와 이미 받은 요약을 이어 쓸 수 있다. 제공한 `npm start`에는 이 설정이 들어 있다.

## 선택 사항　위원회 회의록 개인 RSS

과기정통부 공식 RSS만으로 수집, 요약, 저장을 실행할 수 있다. 위원회 회의록도 받으려면 저장소 루트의 새 터미널에서 개인 피드를 켠다. 수집기는 위원회가 공개한 게시물에서 원문 링크와 게시일을 읽어 RSS로 만든다. 이 기능에는 `lxml`이 필요하다.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install 'lxml>=5,<7'
.venv/bin/python 4-B/feeds/feed.py serve
```

첫 수집이 끝나면 `http://127.0.0.1:18766/feed.xml`에서 피드를 읽을 수 있다. 이 주소를 `.env`의 `B_FEED_MEETINGS`에 넣고 Node-RED를 다시 시작한다. 발표 서버 화면에서는 ‘RSS 두 종류 살펴보기’를 다시 열어 개인 피드에 실린 회의와 원문 링크를 살핀다. [개인 피드 발행 코드](../feeds/feed.py) / [위원회 공개 회의록 예시](https://www.aikorea.go.kr/operation/meeting_sub_view.html?num=1171)
