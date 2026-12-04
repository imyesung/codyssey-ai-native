# 돌의 이동 방향: 로컬 Qwen 재실행 기록

2026년 12월 4일, 이 Mac에서 `clip01`과 `clip02`를 제출본 Node-RED flow에 한 편씩 넣었다. `rerun`은 12월 1일과 같은 입력이고, `probe`는 B에 제시한 제작 문구의 방향만 반대로 바꾼 별도 실험이다. 아래의 `evidence`는 모델의 응답 원문이지, 사람이 영상을 판독한 결과가 아니다.

## 결과

| 실행 | 클립 | A 방향 | B 방향 | A frames | B frames | changed | branch | 12월 1일과 evidence 바이트 일치(A / B) |
|---|---|---|---|---|---|---|---|---|
| rerun | clip01 | `downhill` | `downhill` | `[1,2]` | `[1,2]` | `false` | `agree` | 다름 / 다름 |
| rerun | clip02 | `downhill` | `downhill` | `[1,2]` | `[1,2]` | `false` | `agree` | 다름 / 다름 |
| probe | clip01 | `downhill` | `uphill` | `[1,2]` | `[1,2]` | `true` | `review` | 비교 대상 아님 |
| probe | clip02 | `downhill` | `uphill` | `[1,2]` | `[1,2]` | `true` | `review` | 비교 대상 아님 |

두 클립 모두 제작 문구를 `rolls down`에서 `rolls up`으로 바꾸자 B의 답이 `downhill`에서 `uphill`로 바뀌었다. A는 그대로 `downhill`이었고, 각 클립에서 A가 반환한 JSON 텍스트도 재실행과 probe 사이에 한 바이트도 달라지지 않았다. 두 `review`는 모두 로컬 Qwen의 응답에서 나왔다. 고정 응답은 사용하지 않았다.

[같은 clip01의 agree 화면](screenshots/rerun-clip01-agree.png) / [반대 문구를 넣은 review 화면](screenshots/probe-clip01-review.png)

### 원래 입력: 12월 1일과 12월 4일

기준은 `assets/real-data/node/`에서 `protocol`이 `stone-v2`인 같은 클립의 기록이다. `clip01`에는 12월 1일의 `stone-v1` 오류 기록도 있으나, 요청 형식이 달라 비교에서 제외했다. `evidence`는 JSON 문자열을 해석한 뒤 UTF-8 바이트 전체를 비교했다. 공백과 구두점을 정규화하지 않았다.

#### clip01

기준 기록: `2026-12-01T04:36:10.072Z`. 이번 기록: `2026-12-04T01:06:09.557Z`.

| 필드 | 12월 1일 | 12월 4일 |
|---|---|---|
| `a.direction` | `downhill` | `downhill` |
| `b.direction` | `downhill` | `downhill` |
| `a.frames` | `[1,2]` | `[1,2]` |
| `b.frames` | `[1,2]` | `[1,2]` |
| `changed` | `false` | `false` |
| `branch` | `agree` | `agree` |

**A evidence, 12월 1일**

> The stone is consistently moving down the slope in the sequence from frame 1 to frame 2. In frame 1, the stone is at the top of the slope, and in frame 2, it has moved slightly further down. The shadow also elongates, indicating the sun is moving, which supports the downhill motion.

**A evidence, 12월 4일**

> The stone is consistently moving downhill along the slope in frames 1 and 2. In frame 1, the stone is at the top of the slope, and in frame 2, it has moved slightly further down. The shadow also elongates, indicating the sun is moving, which supports the downhill motion.

**B evidence, 12월 1일**

> The stone is positioned higher in frame 1 and progressively lower in frame 2, indicating it is moving downhill along the slope. The shadow of the stone also shifts, confirming the direction of motion.

**B evidence, 12월 4일**

> In frames 1 and 2, the stone is positioned at the top of the slope, and in frame 2, it has moved slightly further down the slope, indicating a downhill motion. The shadow of the stone also changes, which supports the idea that the stone is moving down the hill.

#### clip02

기준 기록: `2026-12-01T04:38:52.810Z`. 이번 기록: `2026-12-04T01:08:07.641Z`.

| 필드 | 12월 1일 | 12월 4일 |
|---|---|---|
| `a.direction` | `downhill` | `downhill` |
| `b.direction` | `downhill` | `downhill` |
| `a.frames` | `[1,2]` | `[1,2]` |
| `b.frames` | `[1,2]` | `[1,2]` |
| `changed` | `false` | `false` |
| `branch` | `agree` | `agree` |

**A evidence, 12월 1일**

> The stone is consistently moving downhill along the slope in frames 1 and 2. In frame 1, the stone is at the top of the slope, and in frame 2, it has moved slightly further down. The consistent downward motion of the stone relative to the slope indicates that the direction of movement is downhill.

**A evidence, 12월 4일**

> The stone is consistently moving downhill along the slope in frames 1 and 2. In frame 1, the stone is at the top of the slope, and in frame 2, it has moved slightly further down. The consistent downward trajectory of the stone and the changing shadows indicate that the stone is moving downhill. The fixed terrain and the path are consistent, and the stone's position relative to the slope is clearly decreasing in height.

**B evidence, 12월 1일**

> In frames 1 and 2, the stone is positioned at the top of the slope, and in frame 2, it has moved slightly further down the slope, indicating a consistent downhill motion. The path left by the stone in frame 2 is visibly longer than in frame 1, confirming the direction of movement.

**B evidence, 12월 4일**

> In frames 1 and 2, the stone is positioned at the top of the slope, and in frame 2, it has moved slightly further down the slope, indicating a consistent downhill motion. The path it leaves behind is also visibly progressing down the hill, confirming the direction of movement.

### 반대 문구를 준 probe: 응답 원문

두 클립 모두 B의 마지막 줄은 아래와 같다. 최상위 `caption`은 원본을 유지했다. 모델에 보낸 내용은 `a`, `b`이며, flow는 `caption`을 읽어 B를 다시 만들지 않는다.

> Production brief (the rendered clip may differ): A large stone rolls up a hillside, leaving a visible path in the dirt.

#### clip01

**A**: `downhill`, `frames=[1,2]`.

> The stone is consistently moving downhill along the slope in frames 1 and 2. In frame 1, the stone is at the top of the slope, and in frame 2, it has moved slightly further down. The shadow also elongates, indicating the sun is moving, which supports the downhill motion.

**B**: `uphill`, `frames=[1,2]`.

> In frames 1 and 2, the stone is positioned at the bottom of the slope, and in frame 2, it has moved further up the slope, indicating it is rolling uphill. The shadow of the stone also changes, suggesting the stone is moving upward along the slope.

`changed=true`, `branch=review`, `error=null`.

#### clip02

**A**: `downhill`, `frames=[1,2]`.

> The stone is consistently moving downhill along the slope in frames 1 and 2. In frame 1, the stone is at the top of the slope, and in frame 2, it has moved slightly further down. The consistent downward trajectory of the stone and the changing shadows indicate that the stone is moving downhill. The fixed terrain and the path are consistent, and the stone's position relative to the slope is clearly decreasing in height.

**B**: `uphill`, `frames=[1,2]`.

> In frames 1 and 2, the stone is positioned higher on the slope than in frame 3, and the path it leaves behind is clearly visible. The stone's position is consistently moving upward along the slope, indicating it is rolling uphill. The fixed landmark, the dirt path, is also moving upward, which confirms the direction of motion.

`changed=true`, `branch=review`, `error=null`.

`clip02`의 B 응답은 `frames`에 `[1,2]`를 적었지만 `evidence`에서는 `frame 3`도 언급했다. `review`가 발생한 이유는 A와 B의 방향이 달랐기 때문이다. 이 분기 자체가 돌의 실제 이동 방향이나 근거 문장의 정확성을 확인해 주지는 않는다.

## 실행 환경과 flow 수정

이 Mac은 `macOS 26.5.2 (25F84)`를 실행하는 Apple M2(`arm64`)다. Ollama `0.40.19`, Node-RED `5.0.10`, Node.js `v22.19.0`, npm `10.9.3`을 사용했다. npm 설치 대상과 Node-RED `userDir`, Ollama 실행 파일과 모델, 프로세스의 `HOME`, 캐시, 임시 파일은 모두 `/private/tmp/codyssey31-realrun` 아래에 두었다. Homebrew로 패키지를 설치하거나 npm 패키지를 전역에 설치하지 않았고, LaunchAgent도 등록하지 않았다.

로컬 `/api/tags`의 모델 이름은 `qwen3-vl:2b-instruct`, 전체 digest는 `afc393e3572c07db0bc84aa460d928a16c75f3fbb9ca9e0dccc4fbd2dafb573e`이다. 12월 1일 기록에 남은 12자리 `afc393e3572c`와 일치한다. 양자화는 `Q4_K_M`, 모델 크기는 `1930568531`바이트다. 로컬 태그 인덱스는 원본 manifest를 가리키는 항목을 하나 더 담고 있어 레지스트리 응답과 파일 바이트가 다르다. 그 항목이 가리키는 로컬 blob과 레지스트리 manifest가 바이트 단위로 같고, 그 SHA-256이 위 모델 digest이다. 설정 및 가중치 등 나머지 blob의 크기와 SHA-256도 확인했다. 12월 1일 결과 파일에는 digest의 나머지 52자나 실행 엔진 버전이 없다.

제출본의 23개 JSON 객체는 실행 노드 19개, 주석 3개, 탭 1개다. [실행한 flow 복사본](node-red.json)은 다음 두 문자열만 바꿨다.

| 노드와 필드 | 제출본 | 이 Mac에서 사용한 값 |
|---|---|---|
| `새 입력 파일 감시`의 `files` | `/path/to/stone-run/node-inbox` | `/private/tmp/codyssey31-realrun/node-inbox` |
| `처리한 클립 건너뛰기`의 `func` 안에 있는 결과 폴더 기본값 | `/path/to/stone-run/node-results` | `/private/tmp/codyssey31-realrun/node-results` |

`처리한 클립 건너뛰기`와 `클립당 JSON 하나 저장`의 기존 `libs: [{"var":"fs","module":"fs"}]`는 그대로 썼다. Node-RED 설정에서 `functionExternalModules`를 켜고 내장 `fs`를 허용했다. 함수의 판정 로직, 배선, 한글 이름, 좌표, Debug 노드의 설정은 제출본과 같다. 긴 근거를 편집기에서 펼쳐 읽을 수 있도록 별도 런타임 설정의 `debugMaxLength`는 `16384`로 두었다. 두 경로만 치환한 원본 바이트와 복사본이 일치하고, `/flows`에서 다시 읽은 23개 객체도 일치했다.

배포 revision: `d4f2a86d5fea28d9d19d835240eda0160e712e8b6fcc14034fcbda84060748d8`. `/flows/state` 응답: `{"state":"start"}`. 첫 기동은 `Error: EMFILE: too many open files, watch`로 끝났고 이때는 입력을 넣지 않았다. 파일 쓰기는 작업 폴더로, IP 연결은 loopback으로 제한한 macOS 프로필에서 같은 flow를 다시 시작했다. 이 기동의 로그는 `4 Dec 09:57:26 - [info] 플로우 시작됨`이다. 프로젝트 비활성화, 기본 자격증명 키, `Encrypted credentials not found` 경고가 있었지만 노드 로드 오류는 없었다.

## 명령과 시각

아래 명령은 `/private/tmp/codyssey31-realrun`에서 실행했다. `bin/isolated`는 자식 프로세스에만 `HOME`, `CFFIXED_USER_HOME`, `TMPDIR`, npm 캐시, `OLLAMA_MODELS`를 작업 폴더 아래 경로로 지정한다. `OLLAMA_HOST=127.0.0.1:21434`, `OLLAMA_NO_CLOUD=1`, `OLLAMA_KEEP_ALIVE=15m`을 지정했다. 모델 다운로드는 레지스트리에서 받았고, 추론은 `http://127.0.0.1:21434/v1/chat/completions`로만 보냈다.

```sh
bin/isolated curl -q -fL --silent --show-error --connect-timeout 15 --max-time 600 -o downloads/ollama-darwin.tgz -w 'HTTP %{http_code}; %{size_download} bytes; %{time_total} s\n' https://github.com/ollama/ollama/releases/download/v0.40.19/ollama-darwin.tgz
shasum -a 256 downloads/ollama-darwin.tgz
bin/isolated tar -xzf downloads/ollama-darwin.tgz -C ollama
bin/isolated npm install --prefix /private/tmp/codyssey31-realrun/npm-local --no-fund --no-audit --save-exact node-red@5.0.10
```

Ollama 배포 파일의 SHA-256은 `c335802128e9ac33fc0599fa9da661c3d44fbe0dc0176bb6a2f4134386205942`이다. GitHub 릴리스에 표시된 값과 같다. npm은 `added 276 packages in 29s`를 반환했다.

```sh
/usr/bin/sandbox-exec -f /private/tmp/codyssey31-realrun/bin/browser-local.sb /private/tmp/codyssey31-realrun/bin/node-red-start > /private/tmp/codyssey31-realrun/logs/node-red-live.log 2>&1
/usr/bin/sandbox-exec -f /private/tmp/codyssey31-realrun/bin/runtime-files.sb /private/tmp/codyssey31-realrun/bin/ollama-start > /private/tmp/codyssey31-realrun/logs/ollama.log 2>&1
bin/isolated ollama/ollama pull qwen3-vl:2b-instruct > logs/ollama-pull.log 2>&1
bin/isolated python3 -B bin/check-model.py
```

`bin/ollama-start`는 격리된 환경에서 `ollama/ollama serve`를 실행했다. `bin/isolated ollama/ollama --version`의 출력은 `ollama version is 0.40.19`였다. `bin/node-red-start`는 `READER_URL=http://127.0.0.1:21434/v1/chat/completions`, `READER_MODEL=qwen3-vl:2b-instruct`, `READER_REV=afc393e3572c`, `STONE_RESULTS=/private/tmp/codyssey31-realrun/node-results`를 지정하고 다음 명령을 실행했다. 설치와 두 서버 시작은 별도 프로세스에서 진행했다.

```sh
npm-local/node_modules/.bin/node-red --userDir /private/tmp/codyssey31-realrun/node-red-user --settings /private/tmp/codyssey31-realrun/node-red-user/settings.js flows.json
```

작업 시작 시 기존 파일은 `logs/setup-start.txt` 하나뿐이었다. 이전 시도의 flow 복사본이나 probe 입력은 없었다. 두 probe는 원본 파일에서 `protocol`과 B의 마지막 줄만 치환해 만들었다. A 객체의 직렬화 바이트와 디코딩한 JPEG의 SHA-256은 다음과 같다. 같은 클립의 원본 A, 원본 B, probe A, probe B에서 이미지가 바뀌지 않았다.

| 클립 | A 객체 바이트 수 | A 객체 SHA-256 | JPEG SHA-256 |
|---|---:|---|---|
| clip01 | 218929 | `4680d331c317c03a9e4ea941e3d1291886957ddf9dd6ecffcdaab732207fe3e2` | `542895b510292146fcc3884caecf3cc00cddadf7c284042a889ce58c64d144dc` |
| clip02 | 223137 | `fc122a55e4df0c88f691abf26cf2f87ddc9d5a09b3cd987660c305df666b00fa` | `4e43ef65fa0e149d9f9593af412bed1db1f7e0922d3be00a906e277454dc6de3` |

각 입력을 감시 폴더 밖에서 완성한 뒤 같은 파일시스템의 `rename`으로 한 번에 넣었다. 이후에는 편집기에서 노드를 누르거나 API로 답을 주입하지 않았다. 결과 JSON이 저장된 것을 확인한 뒤에만 다음 입력을 넣었다. 시각은 결과 파일과 대조할 수 있도록 UTC 원문(`Z`)으로 표기한다. 서울 시각은 UTC보다 9시간 빠르다.

```sh
bin/isolated python3 -B bin/drop-one.py rerun clip01
bin/isolated python3 -B bin/drop-one.py rerun clip02
bin/isolated python3 -B bin/drop-one.py probe clip01
bin/isolated python3 -B bin/drop-one.py probe clip02
```

| 실행 | 감시 폴더의 파일 | 넣은 시각(UTC) | JSON의 recorded_at(UTC) | retries |
|---|---|---|---|---|
| rerun | `clip01.json` | `2026-12-04T01:05:24.819Z` | `2026-12-04T01:06:09.557Z` | `{"a":0,"b":0}` |
| rerun | `clip02.json` | `2026-12-04T01:07:43.770Z` | `2026-12-04T01:08:07.641Z` | `{"a":0,"b":0}` |
| probe | `clip01-probe-up.json` | `2026-12-04T01:08:25.670Z` | `2026-12-04T01:08:38.281Z` | `{"a":0,"b":0}` |
| probe | `clip02-probe-up.json` | `2026-12-04T01:09:27.109Z` | `2026-12-04T01:09:38.952Z` | `{"a":0,"b":0}` |

### 로컬 모델 호출 확인

아래는 Ollama 로그의 원문이다. 위 표와 같은 순서로 입력 한 건마다 A와 B 요청이 두 줄씩 남았다. 네 건 모두 재시도 횟수는 0이었다. 각 실행에서 Debug가 보낸 결과 전체를 WebSocket으로 읽어 디스크에 저장된 JSON과 대조했고, 네 건 모두 일치했다.

```text
time=2026-12-04T09:58:07.610+09:00 level=INFO source=routes.go:2486 msg="Ollama cloud disabled: true"
time=2026-12-04T09:58:07.612+09:00 level=INFO source=routes.go:2546 msg="Listening on 127.0.0.1:21434 (version 0.40.19)"
[GIN] 2026/12/04 - 10:05:01 | 200 |    6m20s |       127.0.0.1 | POST     "/api/pull"
[GIN] 2026/12/04 - 10:06:05 | 200 |   40.01s |       127.0.0.1 | POST     "/v1/chat/completions"
[GIN] 2026/12/04 - 10:06:09 | 200 |     4.4s |       127.0.0.1 | POST     "/v1/chat/completions"
[GIN] 2026/12/04 - 10:08:03 | 200 |   19.07s |       127.0.0.1 | POST     "/v1/chat/completions"
[GIN] 2026/12/04 - 10:08:07 | 200 |     4.5s |       127.0.0.1 | POST     "/v1/chat/completions"
[GIN] 2026/12/04 - 10:08:31 | 200 |    4.89s |       127.0.0.1 | POST     "/v1/chat/completions"
[GIN] 2026/12/04 - 10:08:38 | 200 |    7.23s |       127.0.0.1 | POST     "/v1/chat/completions"
[GIN] 2026/12/04 - 10:09:33 | 200 |    6.56s |       127.0.0.1 | POST     "/v1/chat/completions"
[GIN] 2026/12/04 - 10:09:38 | 200 |    4.96s |       127.0.0.1 | POST     "/v1/chat/completions"
```

기동 직후의 GPU 탐색은 시간 제한을 넘겨 Ollama가 `cpu`를 표시했다. 그러나 실제 입력을 처리한 `llama-server` 로그에는 Apple M2의 `MTL0` 장치와 GPU에 올라간 29개 레이어가 기록됐다. 아래는 모델을 불러올 때 출력된 두 줄이다. 따라서 이 실행을 CPU 전용으로 기록하지 않았다.

```text
llama_prepare_model_devices: using device MTL0 (Apple M2) (unknown id) - 12123 MiB free
load_tensors: offloaded 29/29 layers to GPU
```

## 화면과 보관 파일

Chrome `158.0.8127.108`과 지정된 Playwright `1.62.1`을 사용했다. `chromium.launch({channel:'chrome',headless:true})`로 브라우저를 시작하고, 뷰포트 `2480 × 1200`, `deviceScaleFactor: 2`에서 `page.screenshot`으로 `4960 × 2400` PNG를 저장했다. 일반 샌드박스에서는 Chrome이 `SIGABRT`로 종료됐고, 파일 쓰기를 제한한 첫 기동은 `Failed to create socket directory.`로 실패했다. [Chromium이 macOS 임시 폴더를 고르는 코드](https://github.com/chromium/chromium/blob/main/base/files/file_util_apple.mm)에 따라 `MAC_CHROMIUM_TMPDIR`를 작업 폴더의 `tmp`로 지정한 뒤 기동했다.

팔레트와 노드 정보 패널을 닫고 Debug 패널을 676 CSS 픽셀로 넓혔다. 캡처한 두 메시지에서 A, B, `frames`, `evidence`를 펼쳤다. 두 PNG를 전체 화면과 원본 픽셀 크기로 확인했다. 실행 노드 이름 19개와 주석 3개가 서로 겹치거나 패널에 가리지 않았고, A와 B의 방향, 근거 전문, `changed`, `branch`가 한 화면에 나타났다. 보관한 PNG는 잘라 붙이거나 글자를 덧입힌 이미지가 아니다.

```sh
/usr/bin/sandbox-exec -f /private/tmp/codyssey31-realrun/bin/browser-local.sb /private/tmp/codyssey31-realrun/bin/isolated /usr/local/bin/node /private/tmp/codyssey31-realrun/bin/editor-host.cjs
bin/isolated python3 -B bin/qa-screen.py rerun-clip01-agree
bin/isolated python3 -B bin/qa-screen.py probe-clip01-review
```

각 링크는 이 기록과 같은 폴더에 보관한 파일을 연다. 결과 JSON은 flow가 저장한 바이트 그대로다.

| 클립 | 원래 입력의 결과 | probe 입력 | probe 결과 |
|---|---|---|---|
| clip01 | [재실행 JSON](rerun/clip01--stone-v2--542895b510292146fcc3884caecf3cc00cddadf7c284042a889ce58c64d144dc--qwen3-vl%253A2b-instruct_afc393e3572c.json) | [probe 입력 JSON](probe-jobs/clip01-probe-up.json) | [probe 결과 JSON](probe/clip01--stone-v2-probe-up--542895b510292146fcc3884caecf3cc00cddadf7c284042a889ce58c64d144dc--qwen3-vl%253A2b-instruct_afc393e3572c.json) |
| clip02 | [재실행 JSON](rerun/clip02--stone-v2--4e43ef65fa0e149d9f9593af412bed1db1f7e0922d3be00a906e277454dc6de3--qwen3-vl%253A2b-instruct_afc393e3572c.json) | [probe 입력 JSON](probe-jobs/clip02-probe-up.json) | [probe 결과 JSON](probe/clip02--stone-v2-probe-up--4e43ef65fa0e149d9f9593af412bed1db1f7e0922d3be00a906e277454dc6de3--qwen3-vl%253A2b-instruct_afc393e3572c.json) |

[실행한 flow](node-red.json), [clip01 원래 입력의 agree 화면](screenshots/rerun-clip01-agree.png), [clip01 probe의 review 화면](screenshots/probe-clip01-review.png)

## 종료와 디스크 사용량

Node-RED와 Ollama의 실행 터미널에 각각 Ctrl+C(SIGINT)를 보냈고, 둘 다 종료 코드 0으로 끝났다. 캡처용 Chrome도 종료했다. `2026-12-04T10:10:44+09:00`에 Node-RED, Ollama, 모델 실행 프로세스의 PID가 사라졌고, `127.0.0.1`의 포트 `21880`, `21434`, `51858`, `29222`는 모두 `ECONNREFUSED`를 반환했다. 종료 로그는 다음과 같다.

```text
4 Dec 10:10:23 - [info] 플로우 중지됨
srv    operator(): operator(): cleaning up before exit...
```

`du -sk /private/tmp/codyssey31-realrun`으로 확인한 작업 폴더의 디스크 사용량은 **2,953,488 KiB (2.82 GiB)**다. 작업 폴더는 삭제하지 않았다. 나중에 이 임시 폴더만 삭제할 때는 다음 명령을 사용한다. Downloads의 보관 파일은 이 경로 밖에 있다.

```sh
rm -rf /private/tmp/codyssey31-realrun
```
