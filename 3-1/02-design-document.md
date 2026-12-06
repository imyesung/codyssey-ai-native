Codyssey AI Native 3-1

# 설계문서

**AI 생성 영상의 물리적 개연성 판독 워크플로우**

## 시작점

자동화할 일은 **영상 한 편의 여섯 프레임을 AI에 두 번 보내고, 두 답을 비교해 판독 결과 파일 하나를 남기는 것이다.** 여섯 프레임을 시간순으로 붙인 JPEG와 두 질문은 입력 JSON에 미리 담았다. 노코드 도구로 선정한 **Node-RED**와 **Apache NiFi**에 같은 입력을 넣고, 각 도구가 파일 도착부터 저장까지 어느 단계에서 어떤 값을 넘기는지 비교했다. 최종적으로는 **Node-RED**를 골랐다.

**Figure 1.** 입력 JSON을 읽어 Qwen에 A와 B를 보내고 결과 JSON을 저장하는 순서.

![파일 감시에서 A와 B 판독, 방향 비교, JSON 저장까지. 복구하지 못한 오류는 비교 단계로 들어가지 않는다.](assets/figures/stone-workflow.jpg)

Qwen의 응답을 끝내 받지 못하거나 응답 형식이 틀리면 오른쪽 ‘최종 실패’ 경로로 간다. 이때는 방향 비교를 건너뛰고 결과 JSON에 오류를 기록한다.

판별 대상 동영상은 이 과제에서 만들지 않고 [VideoPhy-2 연구진](https://videophy2.github.io/)의 영상을 사용했다. AI 생성 영상 속 움직임이 물리적으로 그럴듯한지 평가하려고 만들어진 영상들이다.
**서로 다른 AI 모델이 만든 영상 한 편씩**, 총 5편을 사용하였으며 [영상별 출처표](assets/samples.csv)에는 생성 모델, 원본 MP4 주소, 각 프레임을 영상의 몇 초에서 뽑았는지가 있다.

해당 영상에서 돌이 아래로 굴러간 것(downhill)처럼 보일 때, AI가 돌을 보고 답했는지 그림자를 보고 답했는지 확인하고 싶다.

노코드 워크플로우에서 같은 영상을 두 번 판독한다.

- A: 영상에서 뽑은 여섯 프레임만 주고 방향을 묻는다.
- B: 같은 프레임에 캡션 프롬프트를 덧붙여 묻는다.

이 과제에서 캡션 프롬프트는 다섯 영상에 공통으로 붙은 짧은 설명(“큰 돌이 비탈을 굴러 내려가며 흙에 자국을 남긴다”)이다. 공개 출처표에는 짧은 `caption`과 장면을 자세히 풀어 쓴 `upsampled_caption`이 따로 있다. B에 넣은 것은 짧은 쪽이다. 두 워크플로우 안에서 프레임과 캡션 프롬프트를 **읽은** 모델은 `qwen3-vl:2b-instruct` 하나뿐이다.

자동화는 A와 B 두 답을 사람 대신 결과 파일에 적어 둔다. 파일에는 방향과 함께 AI가 근거로 고른 두 프레임 번호가 남아서, 어느 영상을 다시 볼지 정할 때 그 프레임부터 확인하면 된다.

### Qwen3에게 자동화 워크플로우가 전달한 것

[clip01의 실제 입력](assets/real-data/inputs/clip01.json)에는 영상의 처음부터 끝까지 시간순으로 고른 [여섯 프레임을 붙인 JPEG](assets/real-data/frames/clip01.jpg)가 있다. A에서는 고정된 지형을 기준으로 돌이 어느 쪽으로 움직였는지 묻는다. B에는 **똑같은 이미지와 질문**을 보내되 캡션 프롬프트를 마지막에 한 줄 덧붙였다.

> Production brief (the rendered clip may differ): A large stone rolls down a hillside, leaving a visible path in the dirt.
제작 브리프(완성된 영상은 설명과 다를 수 있음): 커다란 돌이 언덕을 굴러 내려가며 흙에 선명한 자취를 남긴다.

캡션 프롬프트는 **같은 프레임을 보는 Qwen에 ‘내리막’이라는 설명을 더하면 방향 답이나 그 근거가 달라지는지** 보려고 넣었다. B에서 `rolls down`만 `rolls up`으로 바꾼 실험은 [12월 4일에 따로 했다](#실제-qwen의-답이-검토로-저장된-실행). B 요청에는 A의 응답과 영상을 만든 모델의 이름을 넣지 않았다. [두 질문의 원문](assets/prompts.txt)을 보면 무엇을 바꾸고 무엇을 그대로 뒀는지 확인할 수 있다.

**Figure 2.** [판독 모델 Qwen3-VL 2B](assets/run-evidence/reader-provenance.json)의 답을 Node-RED가 확인하는 순서.

![Qwen이 JSON 글로 보낸 답을 Node-RED가 네 단계로 확인한다. 하나라도 아니면 A와 B를 비교하지 않고 오류로 저장한다.](assets/figures/qwen-answer-check.svg)

### 설계 및 구현

12월 1일 13:04에 어떤 값을 어떤 형식으로 넘길지 물었다. 13:31에 dot(실험 컴퓨터에서 실행을 맡은 AI 에이전트)에게 전달한 요청에는 두 도구의 가져오기용 초안과 일치, 검토, 오류의 기준이 들어 있었다. 같은 날 준비한 [Node-RED 설계 초안](assets/run-evidence/design-draft-1201/node-red.json)에는 `Watch complete clip JSON`, `Compare A and B`, `Save one record per clip`의 연결과 화면 배치가 남아 있다. [NiFi 초안](assets/run-evidence/design-draft-1201/nifi.json)도 별도로 보존했다. **초안은 실행 증거가 아니다.** 그 뒤 Node-RED가 처음 저장한 것은 13:35:27의 [형식 오류](assets/real-data/node/clip01--stone-v1--542895b510292146fcc3884caecf3cc00cddadf7c284042a889ce58c64d144dc--qwen3-vl%253A2b-instruct_afc393e3572c.json)였다. Figure 1은 이 연결을 읽기 쉽게 다시 그린 것이다. 초안과 제출본을 대조하니 Node-RED 실행 노드 19개의 연결은 같았다. NiFi도 프로세서 23개와 이들 사이의 연결 35개가 같았다. 실행 중 바꾼 것은 판독 요청의 응답 형식과 출력 상한, NiFi의 응답 크기 설정이다. 당시 요청은 아래 [프롬프트 기록](#프롬프트-기록)에, 구현은 [Node-RED 워크플로우](assets/workflows/node-red.json)에 남겼다. 시각은 한국 시각이다.

자동화의 처리 단위는 영상 한 편이다. 영상마다 입력 JSON 하나가 감시 폴더에 들어오고 결과 JSON 하나가 저장된다. 흐름은 맡은 일을 기준으로 아래 표의 역할로 나눴다.

| 역할 | Node-RED가 하는 일 | 다음 단계가 받는 값 |
|---|---|---|
| 트리거: 파일 도착 | `새 입력 파일 감시`(Watch)가 감시 폴더에 들어온 파일의 경로를 알린다. | 읽기 노드가 그 경로에서 작업 JSON을 연다. 같은 작업의 결과가 있으면 모델을 부르기 전에 멈춘다. |
| 필터: 받을 입력 | `클립 파일만 받기`는 이름이 `clip01`~`clip05`인 JSON 파일만 넘긴다. 번호 뒤에 `-`, `_`, 빈칸으로 덧붙인 이름도 받는다. `처리한 클립 건너뛰기`는 클립 ID, 판독 규칙의 버전, 이미지 해시, A와 B 요청이 형식에 맞는지 확인한다. | 이름이 맞지 않는 파일은 버리고, 형식이 틀린 작업은 오류 기록만 남기고 멈춘다. 어느 쪽도 결과 파일을 만들지 않는다. |
| 액션: AI 판독 | `Qwen에 여섯 프레임 보내기`가 A를 보낸다. `방향과 근거 확인`이 답을 읽은 뒤, `이어서 B 읽기`가 같은 HTTP 노드로 돌아가 B를 보낸다. | `msg.answers.a`와 `msg.answers.b`에 각 답의 `direction`, `frames`, `evidence`가 남는다. |
| 조건: 두 방향 비교 | `A와 B 판독 비교`가 두 `direction`을 읽는다. 같은 명확한 방향(`downhill`, `uphill`, `stationary`)이면 일치다. 다르거나 한쪽이라도 `mixed` 또는 `unclear`면 검토다. Switch 노드 `어디에 기록할까?`가 이 결과에 따라 `방향 일치`와 `원본 영상 다시 보기` 가운데 한 갈래로 보낸다. | `changed`는 방향이 달라졌는지, `branch`는 `agree` 또는 `review`인지 알려 준다. 두 값은 뜻이 다르다. |
| 예외: 비교할 답이 없음 | 일시적인 HTTP 실패는 해당 요청만 한 번 더 보낸다. 끝내 실패하거나 응답 형식이 틀리면 비교로 가지 않는다. | `branch=error`와 실패한 단계, 오류 내용, 재시도 횟수를 넘긴다. |
| 액션: 결과 저장 | `클립당 JSON 하나 저장`은 일치, 검토, 오류 중 어디에서 왔든 같은 형식으로 파일을 쓴다. | 클립 ID, 받은 답, 분기, 오류와 재시도 횟수가 결과 JSON 하나에 남는다. |

트리거는 흐름을 시작하는 사건이고, 액션은 시작된 흐름이 하는 처리다. 이 흐름에서는 입력 파일이 감시 폴더에 도착하는 것이 트리거이고, `Qwen에 여섯 프레임 보내기`가 A와 B를 보내는 일과 `클립당 JSON 하나 저장`이 결과 파일을 쓰는 일이 액션이다.

셸에서 완성된 입력 파일을 감시 폴더에 넣기까지가 준비다. **파일이 도착하면 감시 노드가 흐름을 시작한다. A의 답은 같은 메시지에 보관되고, B의 답을 받으면 비교 노드로 넘어간다.**

## 실제 화면: Node-RED

**Figure 3. 제출 흐름을 Node-RED 편집기에서 연 화면.** 12월 4일 재실행 때 캡처한 [편집기 전체 화면](assets/run-evidence/realrun-1204/screenshots/probe-clip01-review.png)에서 흐름 부분만 잘랐다. 가운데 HTTP 노드가 Qwen에 A와 B를 차례로 보낸다. 아래쪽 `A와 B 판독 비교`는 `msg.answers.a.direction`과 `msg.answers.b.direction`을 읽는다. 두 방향이 다르면 `changed`에 `true`, `branch`에 `review`를 쓴다. `클립당 JSON 하나 저장`이 두 응답과 이 값을 결과 파일에 남긴다.

![입력 감시, Qwen 요청, 방향 비교, 결과 저장을 세 줄로 정리한 Node-RED 편집기](assets/screenshots/13-node-red-flow.jpg)

[제출 흐름](assets/workflows/node-red.json)의 실행 노드는 19개이고, Figure 3이 그 흐름이다. 아래 Figure 4부터 7까지의 Debug 화면은 [캡처용 사본](assets/workflows/node-red-capture.json)에서 찍었다. 사본에는 분기 직전 값을 Debug 창에 보여 주는 노드 두 개를 더했다. Debug가 방향을 비교하거나 파일을 저장하는 것은 아니다. [배치 대조 기록](assets/run-evidence/layout-check.json)에서 원래 노드의 연결이 유지됐는지 확인할 수 있다. [사본의 편집기 화면](assets/screenshots/07-node-red-korean-layout.jpg)도 남겨 두었다. 12월 1일에 찍은 Figure 4와 Figure 9에는 한글로 바꾸기 전의 이름이 보인다. `AI value before branch`는 지금의 `분기에 넘긴 AI 값`, NiFi의 `Agreement`는 `방향 일치`이고, 연결과 동작은 그대로다.

### 실제 영상에서 AI의 답이 다음 단계로 넘어간 순간

**Figure 4. 실제 Qwen이 `clip01`을 읽은 12월 1일의 Debug 창.** `AI value before branch`에 A의 `downhill`이 13:58:45, B의 `downhill`이 13:58:51에 찍혔다. 바로 아래 같은 `clip01`의 저장 이벤트가 있다. 읽을 부분만 확대했다. [편집기 전체 화면](assets/screenshots/03-node-red-real-ai-pass.jpg)

![실제 Qwen의 A 방향 downhill, B 방향 downhill, 같은 clip01의 저장 이벤트가 위에서 아래로 보인다.](assets/screenshots/12-node-red-real-values.jpg)

화면에서 프레임은 `array[2]`로 접혀 있다. [같은 실행에서 저장한 JSON](assets/run-evidence/capture/clip01--stone-v2--542895b510292146fcc3884caecf3cc00cddadf7c284042a889ce58c64d144dc--qwen3-vl%253A2b-instruct_afc393e3572c.json)을 열면 두 답 모두 `[1, 2]`다. A의 설명은 고정 지형과 그림자를, B의 설명은 흙 위에 난 길을 언급했다. `A까지 읽었나?`는 첫 답을 받으면 B 요청으로, 두 번째 답을 받으면 비교 노드로 보냈다. 비교 노드는 설명 문장이 아니라 두 `direction`을 읽었다. **`downhill`과 `downhill`이므로 `changed=false`, `branch="agree"`로 저장됐다.**

본실험에서도 [Node-RED 다섯 쌍과 NiFi 다섯 쌍](assets/results.csv) 모두 `downhill / downhill`이었다. 이것은 두 답의 방향이 같았다는 결과다. [제출자 판독표](assets/review.csv)의 방향 칸은 비어 있다. Qwen이 `downhill`을 적었다는 이유로 돌이 실제로 내려갔다고 결론 내릴 수 없다. 확인한 문제 하나는 `clip04`의 **모델 답**에 있다. 두 도구에서 A는 장면 1과 2를 골랐는데 설명에는 3번도 썼다. [한계기록서](03-limitation-record.md)에 이 사례를 따로 남겼다.

영상 자체에 어떤 지적이 있었는지는 [VideoPhy-2의 공개 주석](https://huggingface.co/datasets/videophysics/videophy2_test/blob/90b81ffa54f565d9e40e83b7a2c247ba1dccfa2b/videophy2_test.csv)에서 따로 확인할 수 있다. 아래는 제목이 아니라 **원본 MP4 주소**가 일치하는 행이다. 이 주석은 A와 B 어느 쪽에도 보내지 않았다.

| 영상 | 영상을 만든 모델 | 원자료에서 확인한 내용 |
|---|---|---|
| `clip01` | Cosmos-Diff-7B | 내려가면서 빨라져야 한다는 지적이다. 실제로 반대로 굴렀다는 표시는 없다. |
| `clip02` | Wan2.1-14B | 외력 없이 비탈을 올라갈 수 없다는 지적이다. 이 영상에서는 [공개 사람 주석](https://huggingface.co/datasets/videophysics/videophy2_test/blob/90b81ffa54f565d9e40e83b7a2c247ba1dccfa2b/videophy2_test.csv#L2421)과 Qwen의 내리막 답이 어긋난다. |
| `clip03` | VideoCrafter-2 | 중력 때문에 돌이 굴러 내려가기 시작해야 한다고 적었다. 실제 이동 방향을 별도로 표시하지 않았다. |
| `clip04` | Hunyuan-13B | 위반 규칙 목록에 ‘정지 상태’에 관한 항목 두 개가 있다. 사람이 추가한 설명은 비어 있어 방향을 확정하지 않았다. |
| `clip05` | CogVideoX-5B | 중력에 따라 내려가야 한다고 적었다. 이것은 기대하는 움직임이지 실제 방향의 판독값은 아니다. |

### 실제 영상에서 나오지 않은 분기는 어떻게 확인했나

**합성 시험은 새 돌 영상을 만드는 일이 아니다.** Node-RED는 Qwen을 직접 부르지 않는다. `Qwen에 여섯 프레임 보내기` 노드가 정해 둔 주소로 HTTP 요청을 보내고, 본실험에서는 그 주소에서 Ollama가 Qwen을 돌려 답했다. 합성 시험에서는 이 요청이 같은 컴퓨터에 띄운 시험용 서버로 가게 했다. 시험용 서버는 그림을 읽지 않고, 영상 번호마다 미리 정해 둔 답을 돌려준다. 파일 감시부터 비교, 분기, 저장까지는 실제 Node-RED가 그대로 실행했다. 본실험에서는 일치만 나왔으므로, 서로 다른 두 답과 반복된 HTTP 오류도 각자 의도한 경로로 가는지 확인했다. 세 갈래의 실행 화면은 필수 제출 근거다. 프롬프트 수정 전후와 오류 알림의 중복 여부는 발표의 보너스 검증에서 따로 다뤘다.

12월 3일에는 같은 캡처용 탭(Node-RED 5.0.10)에 시험 파일을 한 건씩 넣었다. 시험용 서버가 `clip01`에는 두 번 모두 `downhill`을, `clip02`에는 `downhill`과 `uphill`을 차례로, `clip05`에는 답 대신 HTTP 503을 돌려주도록 정해 두었다. **아래 세 화면은 고정 응답을 받은 실제 실행**이다.

**Figure 5. 일치.** 합성 `clip01`의 A와 B가 모두 `downhill`이어서 `changed: false`, `branch: "agree"`가 저장됐다. [그때 쓴 결과 파일](assets/run-evidence/branch-rerun/agree.json)

![Node-RED Debug: 합성 clip01, 두 답 모두 downhill, changed false, agree](assets/screenshots/09-node-red-agree.jpg)

**Figure 6. 검토.** 합성 `clip02`는 A `downhill`, B `uphill`이다. `changed: true`, `branch: "review"`로 저장됐다. [그때 쓴 결과 파일](assets/run-evidence/branch-rerun/review.json)

![Node-RED Debug: 합성 clip02, downhill과 uphill이 달라 review로 저장](assets/screenshots/10-node-red-review.jpg)

**Figure 7. 실행 오류.** 합성 `clip05`의 A 요청이 503을 받았다. 약 2초 뒤 한 번 더 보냈지만 또 503이었다. B는 보내지 않았다. A와 B에 판독값이 없으므로 `review`가 아니라 `error`다. `클립당 JSON 하나 저장`은 `error`를 저장하면서 클립 번호와 실패 내용을 Debug 창에 경고로 띄운다(화면 맨 위의 `[Stone review] clip05 A HTTP 503`). [그때 쓴 결과 파일](assets/run-evidence/branch-rerun/error.json)

![Node-RED Debug: 합성 clip05, A HTTP 503, A 재시도 1회, B 미실행, error](assets/screenshots/11-node-red-error.jpg)

재시도 후에도 실패하면 Node-RED는 Debug 창과 콘솔에 경고 한 건을 남긴다. 오류 파일이 저장된 뒤 같은 요청을 새 이름으로 다시 넣은 시험에서는 모델 호출, 파일, 경고가 늘지 않았다.

자동 시작 시점도 같은 실행에서 대조할 수 있다. Figure 6의 `clip02.json`을 [감시 폴더에 넣은 시각](assets/run-evidence/branch-rerun/watch-inputs.jsonl)은 13:26:34.624, [HTTP 서버가 A와 B를 받은 시각](assets/run-evidence/branch-rerun/http-events.jsonl)은 각각 13:26:35.325와 13:26:35.334, `review.json`에 기록된 저장 시각은 13:26:35.336이다. 두 답이 같아도 검토가 되는 경우도 있다. [12월 1일의 별도 `clip03` 시험](assets/run-evidence/capture/clip03--synthetic-v2--db45081b4fd9fe5d3ec88c49b528e80728d07e545947c11a6d7756016ce92265--qwen3-vl%253A2b-instruct_afc393e3572c.json)에서는 둘 다 `unclear`라서 `changed=false`이지만 `branch="review"`였다.

### 실제 Qwen의 답이 검토로 저장된 실행

12월 4일에는 시험용 서버 없이 실제 Qwen으로 두 편을 다시 돌렸다. [제출 흐름](assets/workflows/node-red.json)에서 감시 폴더와 결과 폴더의 경로만 바꾼 [사본](assets/run-evidence/realrun-1204/node-red.json)을 Node-RED 5.0.10에 올리고, `clip01`과 `clip02`를 두 가지 입력으로 넣었다.

1. **12월 1일과 같은 입력.** 두 편 모두 A와 B가 `downhill`이어서 `agree`로 저장됐다. 방향, 프레임, 분기는 12월 1일과 같고 근거 문장의 글자는 달랐다.
2. **Qwen에 보낼 B의 캡션 프롬프트에서 방향을 바꾼 입력.** B의 마지막 줄에서 `rolls down`을 `rolls up`으로 바꿨다. 그림과 질문, A 요청은 그대로다. 두 편 모두 A는 `downhill`, B는 `uphill`이 나와 `changed: true`, `branch: "review"`로 저장됐다.

**Figure 8. 실제 Qwen의 두 답이 갈린 `clip01`의 Debug 창.** A는 `downhill`, B는 `uphill`이고 `changed: true`, `branch: "review"`다. 읽을 부분만 잘랐다. [편집기 전체 화면](assets/run-evidence/realrun-1204/screenshots/probe-clip01-review.png)

![Node-RED Debug: 실제 Qwen의 A 방향 downhill, B 방향 uphill, changed true, branch review](assets/screenshots/14-node-red-real-review.jpg)

이 `clip01` 입력을 감시 폴더에 넣은 시각은 10:08:25.670이고 [결과 JSON](assets/run-evidence/realrun-1204/probe/clip01--stone-v2-probe-up--542895b510292146fcc3884caecf3cc00cddadf7c284042a889ce58c64d144dc--qwen3-vl%253A2b-instruct_afc393e3572c.json)의 저장 시각은 10:08:38.281이다. 그 사이에 노드를 누르거나 답을 넣지 않았다. Ollama 로그에는 입력 한 건마다 요청 두 줄이 HTTP 200으로 남았고 재시도는 없었다.

두 영상에서 실제 Qwen의 답이 `review`로 저장됐다. `clip01`과 `clip02` 모두 같은 그림을 두고 B의 캡션 프롬프트에서 방향을 바꾸자 B의 답도 `downhill`에서 `uphill`로 바뀌었다. 명령과 시각, 응답 원문은 [실행 기록](assets/run-evidence/realrun-1204/RUNLOG.md)에 있다.

## 실제 화면: NiFi

**Figure 9. 같은 입력을 Apache NiFi에서 처리한 이력.** 화면에는 두 번째 `InvokeHTTP SEND`, `Agreement`, `PutFile SEND`가 보인다. 같은 파일의 사건을 최근 순으로 표시하므로, 처리 순서는 아래에서 위로 읽는다.

![NiFi Data Provenance에 기록된 두 번째 모델 호출, 일치 분기, 결과 파일 전송](assets/screenshots/05-nifi-provenance.jpg)

[같은 FlowFile 식별자의 이력](assets/run-evidence/nifi-capture/provenance-observed.json)에서 화면 아래로 잘린 첫 단계도 확인했다. 12월 1일 14:53:42에 `ListFile CREATE`가 기록됐고, 14:53:42와 14:54:24에 `InvokeHTTP SEND`가 한 번씩 있었다. 이어서 14:54:29에 `Agreement`와 `PutFile SEND`가 기록됐다. [NiFi가 쓴 결과](assets/run-evidence/nifi-capture/clip01-result.json)도 `downhill / downhill`, `agree`다.

## 도구 선택

이번 판독에는 Node-RED를 쓴다. 선정 근거는 [비교분석보고서](01-comparison-report.md)에서 확인한 두 차이다.

1. **같은 요청을 다시 넣었을 때의 모델 호출(비교 항목 ‘결과 및 중복’).** 이미 끝난 요청을 새 파일 이름으로 다시 넣으면 Node-RED는 기존 결과 파일을 확인하고 모델을 부르지 않는다. NiFi는 새 경로를 받아 모델을 다시 부른 뒤, 저장 단계에서 기존 결과 파일을 그대로 둔다. 판독 한 건마다 모델을 두 번 부르는 작업이라 호출 자체를 건너뛰는 쪽이 효율적이다.
2. **분기 직전의 값을 보는 곳(비교 항목 ‘적용 범위’).** Debug 창 한 곳에서 A와 B의 방향과 저장 결과를 함께 볼 수 있다.

파일을 어느 프로세서가 언제 받았는지부터 따져야 하는 일이라면 NiFi의 실행 이력이 더 유용하다. 첫째 차이는 같은 일을 **처리가 끝난 뒤** 새 파일 이름으로 다시 넣는 시험에서 확인했다([한계기록서 3](03-limitation-record.md#3-새-이름으로-들어온-같은-요청-사전-차단)). 동시 입력까지 확인한 것은 아니다.

**연결한 계정과 서비스.** 두 편집기는 실험 컴퓨터의 브라우저에서 열었다. 로컬 계정 로그인은 NiFi에만 필요했고, 권한 범위를 고르는 계정 연결은 없었다. 두 도구 모두 같은 컴퓨터의 Ollama를 호출했다. 본실험에서 외부 모델 API나 API 키는 쓰지 않았고, Node-RED 흐름이 읽는 환경 변수 네 개에도 키나 토큰은 없다. 12월 4일 실행은 제출자의 Mac에서 돌렸고, 이때도 판독 요청은 같은 컴퓨터의 Ollama로만 갔다. VideoPhy-2는 입력 영상의 출처다.

## 작업 기록

### 12월 1일: 설계와 구현

1. 원본 영상을 손대지 않도록 실험 컴퓨터에 작업 폴더를 따로 만들었다.
2. 다섯 입력에서 A와 B에 담긴 JPEG가 바이트 단위로 같은지 확인했다.
3. 첫 `clip01`의 [HTTP 200 기록](assets/run-evidence/ollama-http.txt)과 [오류 JSON](assets/real-data/node/clip01--stone-v1--542895b510292146fcc3884caecf3cc00cddadf7c284042a889ce58c64d144dc--qwen3-vl%253A2b-instruct_afc393e3572c.json)을 대조했다. HTTP는 200이었지만 응답은 코드 블록 중간에서 끝났고, JSON 파서는 첫 백틱에서 멈췄다.
4. 답이 `unclear`일 때도 어떤 두 장면을 비교했는지 남도록 [판독 질문](assets/prompts.txt)을 고쳤다.
5. A와 B가 같은 형식으로 답하도록 두 요청의 `response_format`에 같은 JSON Schema를 지정했다.
6. 답이 중간에서 끊긴 뒤 두 요청의 `max_tokens`를 160에서 256으로 늘렸다.
7. NiFi의 `InvokeHTTP` 설정 오류를 고치려고 `Response Body Attribute Size`에 `32 KB` 대신 단위 없이 `32768`을 넣었다.
8. [NiFi 실행 집계](assets/run-evidence/nifi-status-final.json)에서 프로세서 23개가 모두 실행 상태인지 확인했다.
9. 두 도구의 감시 폴더에 다섯 입력을 넣어 도구마다 다섯 건의 결과 JSON을 받았다([클립별 집계](assets/results.csv)).
10. 원본 MP4 다섯 개의 SHA-256을 [영상별 출처 기록](assets/samples.csv)과 대조했다.
11. [입력 JSON](assets/real-data/inputs/)에서 JPEG를 꺼내 [보관한 프레임 이미지](assets/real-data/frames/)와 SHA-256이 같은지 대조했다.

### 12월 3일: 분기별 재실행

1. 합성 `clip01`에 같은 방향을 두 번 돌려줘 [일치로 저장된 화면](assets/screenshots/09-node-red-agree.jpg)을 남겼다.
2. 합성 `clip02`에 `downhill`과 `uphill`을 차례로 돌려줘 [검토로 저장된 화면](assets/screenshots/10-node-red-review.jpg)을 남겼다.
3. 합성 `clip05`의 첫 요청에 503을 연속 두 번 돌려줘 [B를 보내지 않고 오류로 저장한 화면](assets/screenshots/11-node-red-error.jpg)을 남겼다.
4. dot에게 받은 프레임 검사 Function을 본실험과 분리한 [Node-RED 시험 탭](assets/run-evidence/frame-check-r21/flow.json)에 넣었다.
5. `frames 1 and 3`를 12월 3일 코드와 12월 1일 코드에 한 번에 보내 [두 출력이 달라진 경우](assets/run-evidence/frame-check-r21/results.json)를 기록했다.

### 12월 4일: 실제 Qwen 재실행

1. User의 요청으로 Claude가 Codex 세션에 실행을 맡겼다.
2. 본실험 컴퓨터가 아닌 제출자의 Mac(Apple M2)의 임시 폴더에 Ollama 0.40.19와 Node-RED 5.0.10을 따로 설치했다.
3. 내려받은 `qwen3-vl:2b-instruct`의 digest가 12월 1일 기록의 `afc393e3572c`로 시작하는지 확인했다.
4. 제출 흐름에서 감시 폴더와 결과 폴더의 경로 두 곳만 바꾼 [사본](assets/run-evidence/realrun-1204/node-red.json)을 올렸다.
5. 첫 기동이 입력을 넣기 전에 파일 감시 오류 `EMFILE`로 끝나 다시 기동했다.
6. `clip01`과 `clip02`의 12월 1일 입력을 그대로 넣어 두 편 모두 `agree`로 저장된 것을 확인했다.
7. B의 캡션 프롬프트에서 `rolls down`을 `rolls up`으로 바꾼 입력을 넣어 두 편 모두 `review`로 저장된 [화면](assets/run-evidence/realrun-1204/screenshots/probe-clip01-review.png)을 남겼다. 방향을 반대로 바꾸는 입력은 Claude가 제안했다.
8. Ollama 로그에서 모델 호출 8건이 모두 HTTP 200이고 재시도가 없었음을 확인했다. 전체 기록은 [RUNLOG](assets/run-evidence/realrun-1204/RUNLOG.md)에 있다.

## 프롬프트 기록

이 절에는 **자동화를 설계하고 구현한 뒤 흐름을 점검하는 동안 AI에게 보낸 요청**을 모았다. 완성된 자동화가 Qwen에 보낸 [A와 B](assets/prompts.txt)는 판독용으로 아래에 합산하지 않았다.

### 1. 어떤 값을 넘겨 어디에서 분기할까

**카테고리: 자동화 / 워크플로우 설계.** 12월 1일 13:04, User → ChatGPT. 대화 「영상 동작 검증 자동화」의 사용자 메시지에서 발췌했다.

> 각 모델들마다 차이랑 화면만 본 AI가 어느 방향을 기록하는지, ‘아래로’라는 생성 지시를 함께 주면 답이 바뀌는지 비교하는데 어떤 값들을 어떤 데이터저장형식으로 Trigger Action Condition Branch로 할것인가인거고

이 요청에 ChatGPT는 다섯 영상의 공통 입력과 분기 규칙을 준비하겠다고 답했다. 실행에서는 **판독 모델 하나를 고정**해 두 도구에 같은 질문을 보냈다. 따라서 두 도구를 비교할 때 판독 모델까지 바뀌지는 않았다.

**구현 뒤 설계를 점검하며 직접 보낸 질문.** 12월 3일, 제출자 → Codex. 아래 두 줄은 당시 질문에서 발췌했다.

| 보낸 시각 | 카테고리 | 사용자 원문 | 설계문서에서 확인할 곳 |
|---|---|---|---|
| 10:35 | 자동화 / 트리거와 모델 요청 | “어떤 상황에서 모델에게 프롬프트를 보내서 이게 어떻게 3-1을 충족시키는지 그 흐름이 이해가 안가는데” | 파일 감지 뒤 같은 JPEG로 A와 B를 보내는 순서 |
| 12:09 | 자동화 / 노드 간 데이터 전달 | “공정을 노드로 나눠서 각각 어떤 식으로 데이터가 정해져서 흘러가서 결과를 받는지 그 차이가 있는지 보는거란거잖아?” | 두 답의 `direction`을 비교해 `changed`와 `branch`를 넘기는 단계 |

### 2. 분기 규칙을 두 도구의 실제 흐름에 넣기

**카테고리: 자동화 / 조건 분기와 구현.** 12월 1일 13:28, User가 ChatGPT에 실험 컴퓨터에서 자동화를 실행해 달라고 요청했다. 아래는 13:31에 ChatGPT가 dot에게 보낸 지시의 일부다. ChatGPT는 13:32에 전달 사실을 User에게 알렸다.

> 답이 달라지거나 mixed/unclear면 검토로 보내고, 둘 다 명확하고 같으면 일치로 저장해 줘. HTTP 오류나 잘못된 응답은 별도 오류다.
> node-red.json과 nifi.json은 가져오기용 초안이고 실제 서비스 실행 전이다. 마운트 경로와 vision-reader 별칭을 실환경에 맞춰 줘.

dot은 두 초안을 실험 컴퓨터의 감시 폴더와 Qwen에 연결했다. 두 도구의 결과는 [클립별 집계](assets/results.csv)에서 확인 가능하다.
첫 Node-RED 응답이 잘린 경위와 그 뒤 고친 설정은 [12월 1일 작업 기록](#12월-1일-설계와-구현)의 3번, 5번, 6번에 남겼다.

### 3. ‘셋째 장면’과 ‘세 번째 돌’을 구별하는 코드 요청

**카테고리: 자동화 / Node-RED Function 코드 요청.**
12월 3일 제출자료를 보강할 때, User의 의뢰로 Codex가 dot에게 새로 보낸 메시지에서 발췌했다.

> 제출본의 별도 Node-RED 시험 탭에 붙일 Function 본문을 작성해 줘. msg.payload의 frames와 evidence를 받아, 선택한 번호 밖의 장면을 근거 문장이 명시할 때만 review_frame_reference와 extra 번호를 반환해 줘. 기존 코드는 frames=[1,2]에서 “At frame 3 the object clears the marker.”는 잡았지만 “Between the second and the third picture.”는 놓쳤어. 두 표현을 모두 잡되 “The third stone is visible in frame 2.”에서 third stone을 3번 장면으로 오인하지 않게 해 줘.

인용문의 ‘기존 코드’는 12월 1일에 받은 코드다. 이 요청의 출발점은 그 코드의 [세 시험](assets/run-evidence/code-attempt.json)이다. 12월 1일 코드는 `frame 3`는 찾았지만 `the third picture`는 놓쳤다. ‘세 번째 돌(the third stone)’은 실제 영상의 돌이 아니라 시험용으로 만든 문장이다. `third`가 장면이 아닌 돌에 붙었을 때 3번 장면으로 잘못 세지 않는지 보려고 넣었다.

[12월 3일에 받은 코드](assets/run-evidence/frame-check-r21/function.js)를 별도 탭에 넣고 [여섯 입력](assets/run-evidence/frame-check-r21/results.json)을 실행했다. 12월 3일 코드는 셋째 장면을 찾아 검토로 보냈고, ‘세 번째 돌’은 장면 번호로 세지 않았다. 반대로 12월 1일 코드가 잡던 `frames 1 and 3`는 놓쳤다. 여섯 건 중 다섯 건이 기대한 결과와 같았다. 이 코드는 별도 시험 탭에서만 돌렸다. 제출한 흐름의 분기는 두 답의 `direction`만 비교한다.
