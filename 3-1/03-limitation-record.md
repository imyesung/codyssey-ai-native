Codyssey AI Native 3-1

# 한계기록서

## 1. 화면의 높이와 실제 경사의 방향을 분리하는 판단이 어려움

카메라가 움직이면 돌과 주변 지형물이 화면에서 함께 밀려 보일 수 있다. 이번 구현의 검사 블록은 방향 값과 근거 형식만 검사한다. 설명 안에서 고정 지형물이 움직인다고 서술한 결과도 정상 JSON으로 들어왔다. 카메라 이동(ego-motion)과 돌의 이동을 구분하려면 같은 지형물을 두 프레임에서 찾아 위치를 비교해야 한다. 두 워크플로우의 블록은 그림을 Qwen에 보내기만 하고 그림을 직접 읽지 않는다. 모델의 답과 따로 지형물의 위치를 그림에서 재려면 이미지를 다루는 코드가 필요하다.

12월 4일 실행에서도 같은 일이 발생했다. 그림은 그대로 두고 B의 캡션 프롬프트만 ‘오른다’로 바꿨더니 `clip01`과 `clip02` 모두 방향 답이 `uphill`로 바뀌었다. `clip02`의 B는 고정 지형물인 흙길이 위로 움직인다고 썼고, 이 답도 형식 검사를 통과했다. 방향 값이 그림에서 나왔는지 문장에서 나왔는지는 형식 검사로 가를 수 없다. 응답 원문은 [실행 기록](assets/run-evidence/realrun-1204/RUNLOG.md)에 있다.

AI가 돌이 아래로 갔다고 쓰면 내가 먼저 확인할 것은 무엇을 기준으로 아래라고 했는지다. 그 판단을 하려면 원본에서 같은 기준물을 짚고 돌과의 간격을 다시 봐야 한다.

## 2. 근거 프레임과 근거 문장의 일치 검사

Qwen은 방향과 함께 근거로 고른 두 장면의 번호(`frames`)와 그 이유를 적은 문장(`evidence`)을 결과로 준다. Node-RED의 `방향과 근거 확인`과 NiFi의 `방향과 프레임 번호 확인`은 1부터 6 사이의 정수 두 개가 작은 번호부터 들어 있는지 검사한다. 방향이 `unclear`일 때는 빈 목록도 허용한다. 두 단계 모두 번호를 이유 문장과 대조하지 않아, 고르지 않은 프레임을 언급해도 통과한다.

12월 1일 `clip04`의 A 응답은 Node-RED와 NiFi 모두 1번과 2번 장면을 골라 놓고 이유에서는 3번 장면을 말했다. 12월 4일 캡션을 바꿔 넣은 `clip02`의 B 응답도 그랬다([실행 기록](assets/run-evidence/realrun-1204/RUNLOG.md)).

이런 답을 가려내려면 이유 문장에서 장면 번호를 꺼내 고른 번호와 대조해야 한다. 세 한계 가운데 이 대조 기능을 골라 AI에게 코드로 받아 붙여 봤다.

## 3. 새 이름으로 들어온 같은 요청 사전 차단

여기서 같은 요청은 같은 클립의 같은 이미지를 같은 판독 규칙과 같은 모델로 판독해 달라는 요청이다. 파일 이름만 바꿔 다시 넣으면 두 도구 모두 새 파일로 알아챈다. Node-RED [제출 흐름](assets/workflows/node-red.json)에서는 Function 하나가 클립 ID, 판독 규칙의 버전, 이미지 해시, 모델 이름과 버전으로 이전 결과를 찾고, 결과가 있으면 모델을 부르기 전에 멈춘다. 이 Function은 노코드 블록이 아니라, 12월 1일 ChatGPT가 보낸 가져오기용 초안에 들어 있던 JavaScript 코드다. NiFi에서는 `ListFile`이 새 이름의 파일을 그대로 다음 단계로 넘긴다. `PutFile`이 같은 이름의 결과 파일을 덮어쓰지 않고 남기지만, 그때는 이미 모델을 부른 뒤다.

첫 요청의 처리가 끝난 뒤 같은 요청을 이름만 바꿔 다시 넣어 보니, Node-RED는 모델을 다시 부르지 않았고 NiFi는 다시 불렀다. 내가 막고 싶은 것은 이미 받은 답을 얻으려고 모델을 다시 부르는 일이다. NiFi에도 모델을 부르기 전에 같은 요청인지 가려내는 단계가 필요하다.

## 자체 코드 요청과 적용 기록: 한계 2

이유 문장이 고르지 않은 장면을 말하는 답(한계 2)을 찾아내는 코드를 12월 1일과 12월 3일에 한 번씩 AI에게 받아 시험했다. 코드는 이유 문장에서 장면 번호를 찾아, 고른 두 장면에 없는 번호가 있으면 그 답을 검토로 보낸다. 12월 1일 코드는 `frame 3`처럼 숫자로 쓴 번호만 찾았고, 12월 3일 코드는 `third picture`(세 번째 그림)처럼 순서를 글자로 쓴 표현까지 찾도록 다시 요청해 받았다.

### 12월 1일: 처음 붙인 코드

**당시 기록에 적은 요청 내용.** “판독에서 선택한 두 프레임에 없는 번호를 근거 문장이 명시적으로 언급하면 검토로 보내는 Node-RED Function 코드를 작성한다. 영상 방향의 정답은 판단하지 않는다.”

**받은 코드.** [evidence-frame-function.js](assets/run-evidence/evidence-frame-function.js)는 근거 문장에서 `frame 3`처럼 쓴 번호를 뽑아 응답의 `frames`와 대조한다. 해당 Function에 넣은 코드는 다음과 같다.

```javascript
const answer = msg.payload;
if (!answer || !Array.isArray(answer.frames) || typeof answer.evidence !== 'string') {
  msg.payload = { outcome: 'invalid_input' };
  return msg;
}
// Match explicit English references only; this is not a visual judgment.
const named = new Set();
for (const m of answer.evidence.matchAll(/\bframes?\s+(\d+)(?:\s*(?:,|and|to|through)\s*(\d+))?/gi)) {
  named.add(Number(m[1]));
  if (m[2]) named.add(Number(m[2]));
}
const extra = [...named].filter(n => !answer.frames.includes(n)).sort((a,b) => a-b);
msg.payload = { outcome: extra.length ? 'review_frame_reference' : 'no_explicit_mismatch', extra };
return msg;
```

**넣은 위치.** 별도 Node-RED 시험 탭의 HTTP 입력 다음 Function이다.

**붙여 본 결과.** 아래 세 입력에서 `frames`는 모두 `[1, 2]`다. [세 입력의 실험 기록](assets/run-evidence/code-attempt.json)에서 반환값을 확인할 수 있다.

| 근거 문장 | 코드가 찾은 목록 밖 번호 | 결과 |
| --- | --- | --- |
| `From frame 1 to frame 2.` | 빈 목록 | 유지 |
| `At frame 3 the object clears the marker.` | 3 | 검토 |
| `Between the second and the third picture.` | 빈 목록 | 셋째 장면을 언급했지만 놓침 |

코드가 검사한 것은 문장에 적힌 번호다. 그 번호의 장면에 돌이나 지형물이 보이는지는 사람이 확인한다.

### 12월 3일: 같은 한계를 다시 시험한 코드

**새로 요청한 내용.** 12월 1일 코드는 숫자로 쓴 번호만 찾아서 `the third picture`를 놓쳤다. 그래서 `third` 같은 서수도 장면 번호로 읽되, `The third stone is visible in frame 2.`의 `third`처럼 돌을 세는 말은 장면 번호로 세지 않는 Function을 dot에게 요청했다. 이 돌 문장은 서수를 잘못 세는지 보려고 만든 시험 문장이다. 요청 원문과 보낸 경위는 [설계문서의 프롬프트 기록](02-design-document.md#프롬프트-기록)에 있다.

**받은 코드.** [Dot에게 받은 Function 본문](assets/run-evidence/frame-check-r21/function.js)은 `third picture`처럼 장면을 가리키는 표현에서 번호를 꺼낸다. 응답의 `frames`에 없는 번호만 `extra`에 담는다.

**넣은 위치.** [별도 Node-RED 5.0.10 시험 탭](assets/run-evidence/frame-check-r21/flow.json)의 Inject와 Debug 사이에 코드를 수정 없이 넣었다. 아래 마지막 입력만 같은 Inject에서 12월 1일 코드에도 보냈다.

**붙여 본 결과.** [Debug에 실제로 찍힌 여섯 입력과 출력](assets/run-evidence/frame-check-r21/results.json) 중 다섯 건이 기대와 같았다. 결과를 가른 세 문장에서 고른 프레임은 모두 `[1, 2]`다.

| 문장 속 표현 | 12월 3일 코드가 찾은 목록 밖 번호 | 실제 처리 |
|---|---|---|
| `the second and the third picture` | `[3]` | 12월 1일 코드가 놓친 셋째 장면을 검토로 보냈다. |
| `The third stone is visible in frame 2.` | `[]` | 장면은 2번뿐이다. 세 번째 돌은 장면 번호로 세지 않았다. |
| `between frames 1 and 3` | `[]` | 3번이 있는데도 통과했다. 12월 3일 코드는 `frames`처럼 복수형 뒤에 붙은 숫자를 읽지 않는다. 같은 입력에서 12월 1일 코드는 `[3]`을 찾아 검토로 보냈다. |

두 코드는 놓치는 문장이 서로 달랐다. 제출한 흐름은 `frames`의 형식까지만 검사하므로, 한계 2는 제출본에 그대로 남아 있다.

## 분기 경로를 따로 시험한 화면

### 분기 경로

12월 1일 본실험 다섯 편에서 실제 Qwen의 답은 모두 일치(`agree`)였다. 과제는 분기 경로마다 실행한 결과를 요구하는데, 검토(`review`)와 오류(`error`) 경로는 본실험에서 한 번도 거치지 않았다. 일부러 해당 경로로 가는 응답을 만들어야 했다.

### 어떻게 시험했나

12월 3일, Codex에 맡겨 실행했다.

1. Qwen(Ollama) 대신 같은 컴퓨터에 띄운 [시험용 서버](assets/run-evidence/branch-rerun/run_service.py)가 답하게 했다. 서버는 그림을 보지 않고 입력마다 정해 둔 답을 돌려준다. `clip02`에는 A와 B에 서로 다른 방향을, `clip05`에는 HTTP `503` 오류를 줘서 검토와 오류가 나오게 했다.
2. Node-RED는 요청 주소(`READER_URL`), 감시 폴더, 결과 폴더만 시험용으로 바꾸고 나머지 흐름은 그대로 썼다.
3. 그림 없이 이름만 `clip01`, `clip02`, `clip05`인 시험 입력을 감시 폴더에 한 건씩 넣었다. 그 뒤는 Node-RED가 처리했다.

각 입력의 요청 시각과 저장한 JSON은 [설계문서](02-design-document.md#실제-영상에서-나오지-않은-분기는-어떻게-확인했나)에 있다.

### 결과

Node-RED 흐름은 결과를 세 갈래 중 하나로 저장한다.

- 일치(`agree`)
A와 B의 `direction`이 같고 그 값이 `downhill`, `uphill`, `stationary` 중 하나.
- 검토(`review`)
두 방향이 다르거나 한쪽이라도 `mixed` 또는 `unclear`인 경우.
- 오류(`error`)
A나 B의 응답을 끝내 받지 못했거나 읽을 수 없으면 방향을 비교하지 않고 오류(`error`)로 저장한다.

입력마다 시험용 서버가 보낼 응답을 정해 두었다. 세 건 모두 예상한 분기로 저장됐다.

| 시험 입력 | 시험용 서버의 응답 | 규칙상 가야 할 갈래 | 실제로 저장된 갈래 |
| --- | --- | --- | --- |
| `clip01` | A와 B 모두 `downhill` | 같은 방향이라 `agree` | `agree` ([화면](assets/screenshots/09-node-red-agree.jpg)) |
| `clip02` | A는 `downhill`, B는 `uphill` | 방향이 달라 `review` | `review` ([화면](assets/screenshots/10-node-red-review.jpg)) |
| `clip05` | A 요청마다 HTTP `503` | 응답을 받지 못해 `error` | `error` (아래 Figure 1) |

`503`은 서버가 요청을 처리하지 못했다는 HTTP 오류 코드다. `clip05`에서 Node-RED는 첫 `503`을 받고 2초 뒤 A를 한 번 더 보냈다. 또 `503`이 오자 B는 보내지 않고 오류로 저장했다. 세 결과는 흐름이 맞게 갈리는지 본 것이고 영상을 판독한 결과가 아니어서, 본실험 집계에 포함하지 않았다. 실제 Qwen의 답이 검토로 저장된 경우는 12월 4일 실행에서 나왔다([설계문서](02-design-document.md#실제-qwen의-답이-검토로-저장된-실행)).

**Figure 1. 시험 입력 `clip05`를 처리한 Node-RED Debug 창.** A가 재시도 뒤에도 `503`이어서 오류를 저장했다.

![A HTTP 503, 재시도 1회, error로 끝난 실제 Debug 화면](assets/screenshots/11-node-red-error.jpg)

## NiFi 실행 화면

NiFi가 파일을 저장한 이벤트는 [비교분석보고서의 Figure 4](01-comparison-report.md#두-도구의-실행-결과-실제-영상-clip01)에 있다. 12월 1일 본실험에서 1번 영상을 처리한 뒤, 화면 기록을 위해 14시 53분에 같은 입력을 NiFi에 한 번 더 넣었다. 다시 받은 답도 A와 B 모두 `downhill`이었다.
