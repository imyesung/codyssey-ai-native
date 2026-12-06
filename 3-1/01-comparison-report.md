Codyssey AI Native 3-1

# 비교분석보고서

## 두 도구의 구성 화면

Node-RED와 Apache NiFi에서 Qwen에 같은 여섯 프레임을 두 번 보냈다. A에서는 돌의 이동 방향을 물었다. B에서는 같은 질문에 돌이 비탈을 굴러 내려간다는 설명을 한 줄 덧붙였다. 두 도구 모두 영상 한 편의 판독 결과를 JSON 파일 하나에 저장한다.

### Node-RED 실제 화면

**Figure 1.** 제출한 흐름을 Node-RED 편집기에서 연 화면이다. 12월 4일 재실행 때 캡처한 [편집기 전체 화면](assets/run-evidence/realrun-1204/screenshots/probe-clip01-review.png)에서 흐름 부분만 잘랐다. 윗줄에서 입력 파일을 읽고 가운데 HTTP 노드에서 Qwen에 A와 B를 차례로 보낸다. 아랫줄의 `A와 B 판독 비교`는 두 응답의 `direction`을 비교한다. 이 캡처에서는 `clip01`의 B에 오르막이라는 설명을 넣었다. A는 `downhill`, B는 `uphill`이어서 `branch`에 `review`가 기록됐다.

![입력 파일 감시, A와 B 요청, 방향 비교와 JSON 저장을 세 줄로 배치한 Node-RED 편집기](assets/screenshots/13-node-red-flow.jpg)

[2013년 IBM의 Nick O’Leary와 Dave Conway-Jones가 시작한 Node-RED](https://nodered.org/about/)는 Node.js에서 실행되며, 노드 사이에는 A의 답이나 분기 값 같은 속성을 담은 [JavaScript 메시지 객체 `msg`](https://nodered.org/docs/user-guide/messages)가 오간다.

[제출한 흐름](assets/workflows/node-red.json)의 실행 노드는 19개다. 12월 1일과 3일의 Debug 화면은 [캡처용 사본](assets/workflows/node-red-capture.json)에서 찍었다. 이 사본에는 값을 보기 위한 노드 ‘판독값 따로 보기’와 ‘분기에 넘긴 AI 값’이 더 있다. [사본의 편집기 화면](assets/screenshots/07-node-red-korean-layout.jpg)도 남겨 두었다.

### NiFi 실제 화면

**Figure 2.** 왼쪽 위 `새 입력 파일 감시`가 파일을 감지한다. NiFi는 A의 응답을 보관한 뒤 같은 HTTP 프로세서에서 B를 보낸다. `명확한 방향이 같은가?`에서 두 방향을 비교하고, 아래쪽 `클립당 JSON 하나 저장`에서 결과 파일을 쓴다.

![입력 파일 감시에서 A와 B 판독을 거쳐 결과 파일을 저장하는 Apache NiFi 편집기](assets/screenshots/08-nifi-korean-layout.jpg)

[미국 국가안보국(NSA)의 NiagaraFiles에서 시작해 2014년 11월 Apache Incubator에 제출된 NiFi](https://blogsarchive.apache.org/foundation/entry/the_apache_software_foundation_announces77)는 파일 본문과 파일명 같은 속성을 묶은 [FlowFile](https://nifi.apache.org/nifi-docs/overview.html)을 프로세서 사이의 큐로 전달한다.

## 같은 입력을 두 도구에 넣었을 때

| 같게 맞춘 것 | 두 도구의 공통 설정 | Node-RED 노드 | NiFi 프로세서 |
|---|---|---|---|
| 시작 이벤트 | 본실험에서는 `clip01.json`부터 `clip05.json`까지 다섯 파일이 감시 폴더에 들어왔다. | `새 입력 파일 감시`(Watch), `클립 파일만 받기` | `새 입력 파일 감시`(ListFile) |
| 핵심 액션 | 같은 컴퓨터의 Ollama에 A와 B를 차례로 보내 `qwen3-vl:2b-instruct`가 읽게 한다. | `Qwen에 여섯 프레임 보내기`(HTTP Request) | `Qwen에 여섯 프레임 보내기`(InvokeHTTP) |
| 분기 조건 | 두 `direction`이 같고 `downhill`, `uphill`, `stationary` 가운데 하나면 `agree`, 아니면 `review`다. 답을 끝내 받지 못하거나 읽을 수 없으면 비교하지 않고 `error`로 보낸다. | `A와 B 판독 비교`, `어디에 기록할까?`(Switch), `실행 오류` | `명확한 방향이 같은가?`(RouteOnAttribute), `실행 오류` |
| 최종 결과 | 영상 하나에 결과 JSON 하나를 저장한다. 클립 ID, 두 답, `changed`, `branch`, 오류가 남는다. | `클립당 JSON 하나 저장` | `A와 B를 JSON에 담기`, `클립당 JSON 하나 저장`(PutFile) |

같은 여섯 프레임을 보여 줘도 ‘내리막’이라는 설명을 읽으면 AI가 방향이나 근거를 다르게 적을까? [VideoPhy-2](https://videophy2.github.io/)에서 짧은 캡션이 같고 만든 모델이 서로 다른 돌 영상 다섯 편을 골랐다. [연구진의 생성 조건](https://arxiv.org/html/2503.06800v1#A12.T8)을 보면 두 모델은 짧은 캡션을, 세 모델은 장면을 자세히 풀어 쓴 캡션을 받았다. 여기서 **캡션 프롬프트**는 다섯 편 모두 B에 덧붙인 짧은 한 줄이다.

한 영상에서 고른 여섯 프레임을 JPEG 한 장에 담았다. A에서는 이 이미지와 판독 질문을 보내고, B에서는 같은 요청에 캡션 프롬프트 한 줄만 덧붙였다. 두 도구 모두 파일이 들어오면 같은 모델에 A와 B를 차례로 보내고, 두 답을 비교해 결과 파일 하나를 저장한다. 아래 표는 이 과정을 각각 어떤 블록에 맡겼는지 보여 준다.

| 비교 항목 | Node-RED | Apache NiFi |
|---|---|---|
| 시작 | Watch 노드가 완료된 JSON 파일을 감지 | ListFile과 FetchFile이 완료된 JSON 파일을 가져옴 |
| AI 요청 | HTTP Request 한 블록을 A/B에 재사용 | InvokeHTTP 한 프로세서를 A/B에 재사용 |
| 검증 | Function에서 구조, 두 프레임 순서와 판독값 검사 | ValidateJson과 EvaluateJsonPath로 구조와 값을 분리 검사 |
| 분기 | 두 방향을 비교하는 Function이 `agree`와 `review`를 가른다. HTTP나 응답 검사에서 복구하지 못한 실패는 비교로 보내지 않고 `실행 오류`에서 `error`로 표시한다. | RouteOnAttribute가 일치와 검토를 나누고 HTTP 오류와 검증 오류는 별도로 처리한다. |
| 결과 및 중복 | 파일 키를 먼저 확인하고 기존 결과가 있으면 호출 생략 | ListFile이 같은 경로를 추적하고 PutFile이 동명의 결과를 보존. 새 파일명으로 같은 일을 다시 넣으면 재호출 가능 |
| 실행 확인 | 저장 파일, Debug와 실행 로그에 결과가 드러남 | 프로세서별 입출력 수와 Provenance가 남음 |
| 코드 사용 | Function 6개에 요청 구성, 응답 검사, 중복 확인 등을 넣음 | 선언형 프로세서 23개를 연결해 요청과 분기를 구성 |
| 적용 범위 | 중복 검사와 분기 직전의 값을 한 흐름 안에서 확인 | 파일 하나가 거친 단계와 시간을 이력에서 확인 |
| 협업 | 흐름을 JSON 파일로 내보내고 가져옴. 편집기는 로그인 없이 열림 | 흐름을 JSON 파일로 내보내고 가져옴. 편집기에 로컬 계정 로그인 필요 |
| 비용 | Apache License 2.0 오픈소스로 무료. 판독 한 건에 로컬 모델 호출 2번, 이름만 바꾼 같은 요청은 0번 | Apache License 2.0 오픈소스로 무료. 판독 한 건에 로컬 모델 호출 2번, 이름만 바꾼 같은 요청도 2번 |

## 구현 과정과 도구 선택

Node-RED의 첫 응답은 코드 블록 중간에서 잘려 있었고, JSON 파서는 맨 앞의 백틱에서 멈췄다. 두 요청에 같은 응답 형식을 지정하고 출력 길이를 늘린 뒤 다시 실행했다. NiFi에서는 `InvokeHTTP`의 응답을 담는 속성 크기에 `32 KB`를 입력하자 설정 오류가 났다. 단위 없이 `32768`을 입력한 뒤 같은 다섯 건을 처리했다. [NiFi 내보내기 파일](assets/workflows/nifi.json)의 `Response Body Attribute Size` 값은 `"32768"`이다. 수정 전후의 값은 [설계문서의 작업 기록](02-design-document.md#작업-기록)에 있다.

Node-RED에서는 19개 노드 가운데 6개가 JavaScript Function이다. 파일명 검사, 중복 검사, A/B 요청 선택, 응답 검사, 두 답의 비교, 결과 저장을 이 코드에 맡겼다. NiFi에서는 프로세서 23개를 연결 35개로 이었다. 운영 중 파일 하나의 처리 순서는 Provenance에서 확인할 수 있다. 판독 규칙을 확장할 때 Node-RED에서는 해당 Function을 고치고, 이 NiFi 흐름에서는 응답 형식과 분기 조건을 맡은 프로세서의 설정을 바꾼다.

| 도구 | 장점 | 단점 |
|---|---|---|
| Node-RED | 처리가 끝난 요청이 새 파일 이름으로 다시 들어와도 모델을 부르지 않는다. 두 답과 분기 값을 Debug 창 한 곳에서 본다. | 걸러 내는 규칙과 비교 규칙이 Function 코드 안에 있어, 어떤 입력을 걸러 냈는지 보려면 코드를 열어야 한다. |
| Apache NiFi | 코드 없이 프로세서 설정만으로 요청과 분기를 만든다. 파일 하나가 어느 단계를 언제 거쳤는지 Provenance에 남는다. | 이미 처리한 요청도 새 파일 이름으로 넣으면 모델을 다시 부른다. |

**도구 선택**

이 작업에는 Node-RED를 쓴다. 근거는 비교에서 확인한 두 차이다.

1. **같은 요청을 다시 넣었을 때의 모델 호출(비교 항목 ‘결과 및 중복’).** 이미 끝난 요청을 새 파일 이름으로 다시 넣자 Node-RED는 기존 결과 파일을 확인하고 모델을 부르지 않았다. NiFi는 A와 B를 다시 보낸 뒤 저장 단계에서만 기존 파일을 그대로 두었다. 판독 한 건에 모델 호출이 두 번 들어가므로, 호출 자체를 건너뛰는 Node-RED가 이 작업에 효율적이다.
2. **분기 직전의 값을 보는 곳(비교 항목 ‘적용 범위’).** 영상 하나를 다시 볼 때 필요한 것은 A와 B가 어떻게 달라서 검토로 넘어갔는지다. Node-RED에서는 두 답과 `changed`, `branch`를 Debug 창 한 곳에서 볼 수 있다.

파일 하나가 어느 단계를 언제 거쳤는지 나중에 복원해야 하는 일이라면 NiFi를 고른다.

## 실제 다섯 편의 결과

| 관찰 범위 | 결과 |
|---|---|
| 실제 모델 | Qwen3-VL 2B Instruct, 로컬 Ollama. 두 도구가 같은 모델과 같은 요청 형식 사용 |
| 방향 | 도구별 5/5쌍에서 A와 B 모두 downhill. 합계 10/10 일치 |
| 설명 | Node-RED A/B에서 흙자국이나 이동 경로 언급 0/5 → 4/5. NiFi A/B에서 1/5 → 4/5 |
| 사람이 정한 기준값 | 사람 판독표의 방향 칸은 비어 있다. 집계한 값은 A와 B의 일치 건수다. |

캡션 프롬프트를 추가한 뒤에도 방향 답은 모두 `downhill`이었다. 달라진 것은 근거 문장이다. B의 응답에는 캡션 프롬프트에 나온 흙자국이나 이동 경로가 더 자주 등장했다. 그 단서가 프레임에도 보이는지는 원본과 대조해야 한다. 두 도구에서 모델이 고른 프레임은 모두 `[1, 2]`였고, 두 도구의 clip04 A 응답은 근거 문장에 3번을 따로 언급했다. 이 두 응답도 JSON 형식 검사를 통과했다.

이때 붙인 캡션 프롬프트는 A의 답과 같은 방향이었다. 문장의 방향을 반대로 바꾼 시험은 [12월 4일에 따로 했다](#12월-4일-추가-실행-캡션-프롬프트의-방향을-반대로-바꿨을-때).

## 연결한 계정과 외부 서비스

12월 1일 본실험은 실험 컴퓨터(Dot's computer)에서 실행했다. 두 도구는 이 컴퓨터의 Ollama에 요청을 보냈다. 로그인은 NiFi 편집기의 로컬 계정에만 필요했고, 권한 범위를 고르는 계정 연결은 없었다. Node-RED 흐름이 읽는 환경 변수 네 개(`READER_URL`, `READER_MODEL`, `READER_REV`, `STONE_RESULTS`)에는 요청 주소, 모델 이름과 버전, 결과 폴더만 들어가고 키나 토큰은 없다. 본실험에서 외부 모델 호출과 API 키 사용은 각각 0건이었고, 두 도구와 Ollama에 유료 결제가 필요한 기능은 쓰지 않았다. 세 프로그램을 로컬에서 실행하므로 서비스가 정한 월별 호출 한도는 없다. 하루 한 편씩 30일을 처리하면 도구당 30편, 재시도 없는 모델 호출은 60회다. 실제 월 처리량은 측정하지 않았다. VideoPhy-2는 영상 출처다. 발표 부록 5의 별도 비교에서는 실험 컴퓨터에 로그인된 ChatGPT 웹 화면을 썼다. 이 응답은 두 워크플로우의 결과 집계에서 제외했다. 12월 4일 추가 실행은 제출자의 Mac에서 돌렸다. 이때도 판독 요청은 같은 컴퓨터의 Ollama로만 갔고, 외부 모델 API와 API 키는 쓰지 않았다.

[공개 MP4의 SHA-256](assets/run-evidence/video-source-check.json) 5/5 일치, 프레임 합성 JPEG SHA-256 5/5 일치를 확인했다. [프레임 위치 교차 확인](assets/run-evidence/frame-match-check.json)은 압축 및 리사이즈를 감안한 픽셀 거리로 30개 중 27개 정확한 후보 1위, 나머지 3개는 인접 프레임 1~2칸 차이다. 두 도구에 같은 프레임 이미지를 사용했다.

실행 근거: [Node-RED 실제 JSON](assets/real-data/node/), [NiFi 실제 JSON](assets/real-data/nifi/), [NiFi 프로세서 집계](assets/run-evidence/nifi-status-final.json).

## 두 도구의 실행 결과: 실제 영상 clip01

**Figure 3. Node-RED의 실제 Qwen 판독.** 12월 1일 캡처용 사본에 clip01을 다시 넣었을 때 Debug에 남은 A와 B의 답이다.

![Node-RED 실제 실행 결과: clip01 A와 B의 응답과 저장 결과](assets/screenshots/03-node-red-real-ai-pass.jpg)

[Node-RED의 같은 실행에서 저장한 JSON](assets/run-evidence/capture/clip01--stone-v2--542895b510292146fcc3884caecf3cc00cddadf7c284042a889ce58c64d144dc--qwen3-vl%253A2b-instruct_afc393e3572c.json)에 A와 B의 방향은 모두 `downhill`, 프레임은 모두 `[1, 2]`로 남았다.

**Figure 4. NiFi의 파일 저장 이벤트.** 같은 `clip01.json`을 다시 넣었을 때 저장된 기록이다. [NiFi 재실행 JSON](assets/run-evidence/nifi-capture/clip01-result.json)의 두 답도 모두 `downhill`이었다. Figure 3과 Figure 4에 보이는 영어 이름은 12월 1일 실행 당시의 이름이다. 제출한 흐름 파일은 연결과 동작을 그대로 두고 이름만 한글로 바꿨다([배치 대조 기록](assets/run-evidence/layout-check.json)).

![NiFi 실제 실행 결과: clip01 파일 저장 이벤트](assets/screenshots/06-nifi-result.jpg)

12월 3일에는 Qwen 대신 미리 정해 둔 응답을 돌려주는 시험용 서버를 써서, 실제 Node-RED에서 [일치](assets/screenshots/09-node-red-agree.jpg), [검토](assets/screenshots/10-node-red-review.jpg), [오류](assets/screenshots/11-node-red-error.jpg)의 세 갈래를 따로 실행했다. 각 화면의 결과 JSON과 요청 시각은 [설계문서](02-design-document.md#실제-영상에서-나오지-않은-분기는-어떻게-확인했나)에 있다.

## 12월 4일 추가 실행: 캡션 프롬프트의 방향을 반대로 바꿨을 때

본실험에서 B에 붙인 캡션 프롬프트는 `A large stone rolls down a hillside, leaving a visible path in the dirt.`다. 돌이 굴러 내려간다는 문장이고, A의 답도 다섯 편 모두 `downhill`이었다. 문장과 A의 답이 같은 방향이어서, B의 방향이 그대로였던 이유가 그림인지 문장인지 가를 수 없었다. 그래서 12월 4일에 `clip01`과 `clip02`를 실제 Qwen으로 다시 돌렸다. 한 번은 12월 1일 입력 그대로 넣었고, 한 번은 B의 캡션 프롬프트에서 `rolls down`만 `rolls up`으로 바꿔 넣었다. 그림과 질문, A 요청은 바꾸지 않았다.

| 입력 | 영상 | A | B | changed | branch |
|---|---|---|---|---|---|
| 12월 1일과 같은 입력 | clip01 | downhill | downhill | false | agree |
| 12월 1일과 같은 입력 | clip02 | downhill | downhill | false | agree |
| B의 캡션 프롬프트만 `rolls up` | clip01 | downhill | uphill | true | review |
| B의 캡션 프롬프트만 `rolls up` | clip02 | downhill | uphill | true | review |

Qwen에 보낸 요청에서 바꾼 것은 B의 마지막 줄이다. 두 편 모두 A는 `downhill`을 유지하고, B는 `downhill`에서 `uphill`로 바뀌었다. 그래서 `changed=true`, `branch=review`가 저장됐다. 작업 파일에서는 두 실행의 결과를 구별하려고 `protocol` 이름도 바꿨다. 이 기록만으로는 돌의 실제 방향을 정할 수 없다. 원래 입력으로 다시 돌린 두 건은 방향, 프레임, 분기가 12월 1일과 같았고 근거 문장의 표현이 달랐다.

**Figure 5. 실제 Qwen의 두 답이 갈려 `review`로 저장된 `clip01`의 Debug 창.** 읽을 부분만 잘랐다. [편집기 전체 화면](assets/run-evidence/realrun-1204/screenshots/probe-clip01-review.png)

![Node-RED Debug: a.direction downhill, b.direction uphill, changed true, branch review](assets/screenshots/14-node-red-real-review.jpg)

이 실행은 두 편만, Node-RED에서만, 본실험과 다른 컴퓨터에서 돌렸다. 모델 버전은 12월 1일 기록의 `afc393e3572c`와 같다. 명령, 시각, 응답 원문은 [실행 기록](assets/run-evidence/realrun-1204/RUNLOG.md)에 있다.
