# ΕΠΟΣ

[**Cut 01 버전 비교 바로가기**](#cut-01-버전-비교) | [Cut Breakdown](#cut-breakdown)

**상영본** (16:9, 슬레이트와 크레딧 포함)

https://github.com/user-attachments/assets/c93a3d3e-e6a2-47e5-8350-70b4d71e8751

[상영본 MP4 열기](assets/EPOS_PICTURELOCK_SCREENING_CREDITS.mp4)

<a name="서비스-정체성"></a>

## 서비스 아이덴티티

<sub>[서비스 정체성]</sub>

ΕΠΟΣ(에포스)는 그리스 신화에 등장하는 이야기를 따라 실제 유적을 여행하는 코스를 추천하는 웹서비스다.

- **대상 고객:** 그리스 신화에 관심이 있고, 이야기 속 유적을 어디부터 돌아볼지 정하려는 여행자
- **USP (Unique Selling Proposition):** 명소의 인기 순위보다 신화 속 이야기의 흐름을 기준으로 유적을 고르고 방문 순서를 제안한다.
- **캠페인 목표(인지):** 광고를 본 사람이 “에포스는 그리스 신화 속 유적을 따라 걷는 여행 코스를 추천한다”고 설명할 수 있게 한다.
- **핵심 문구:** 나만의 서사시를 쓰는 그리스 여행.
- **화면 연출:** 신화를 판타지 장면으로 재현하기보다 여행자가 볼 만한 풍경을 실사풍으로 담았다. 돌을 딛는 샌들과 청동상의 손을 가까이서 보여 주고, 마지막에는 수니온의 신전과 바다를 한 화면에 담는다.
- **소리와 자막:** 남성 목소리가 그리스어로 말하면 노란 명조체 한글 자막이 뜻을 전한다. 마지막에는 “에포스”라는 발음과 낮은 북 한 번에 맞춰 바다 위에 ΕΠΟΣ 로고가 뜬다.

## 스토리라인: 가치 전달 구조

토리코스, 델포이, 미케네와 수니온을 한 여행의 흐름으로 이어, 신화를 따라 방문 순서를 고르는 ΕΠΟΣ의 가치를 보여 준다. 도약과 날개는 유적과 여행 경험에 집중하기 위해 본편에서 뺐다.

| 구간 | 화면 | 전달하는 가치 |
|---|---|---|
| Cut 01 | 샌들이 돌을 딛는다. | 유적을 보는 데서 그치지 않고 여행자가 직접 걷는 이야기로 시작한다. |
| Cut 02–04 | 토리코스 극장, 델포이, 미케네 사자의 문을 차례로 보여 준다. | 하나의 장소가 아니라 서로 다른 유적을 하나의 여행으로 이어 준다는 서비스의 가치를 보여 준다. |
| Cut 05 | 청동상의 손에서 눈으로 카메라가 올라간다. | 유적의 나열에서 이야기 속 인물을 상상하는 순간으로 넘어간다. |
| Cut 06 | 수니온의 신전과 바다 위로 ΕΠΟΣ가 뜬다. | ‘나만의 서사시를 쓰는 그리스 여행’이라는 제안을 브랜드 이름과 연결한다. |

## 결과물

제출물: 10초 광고 본편 및 스토리보드. 세로본은 화면 비율 비교용이며, 별도 상영본은 슬레이트와 크레딧을 포함한 관람용이다.

| 용도 | 파일 | 규격 |
|---|---|---|
| 광고 본편 | [ΕΠΟΣ_광고.mp4](ΕΠΟΣ_광고.mp4) | 1280×720, 10.000초, 24fps, 240 frames |
| 스토리보드 | [ΕΠΟΣ_스토리보드.pdf](ΕΠΟΣ_스토리보드.pdf) | 서비스 아이덴티티, 컷별 10개 항목, 수정 기록 |
| 세로본 | [ΕΠΟΣ_세로.mp4](bonus/ΕΠΟΣ_세로.mp4) | 720×1280, 10.000초, 24fps, 240 frames |
| 별도 상영본 | [슬레이트와 크레딧 포함 MP4](assets/EPOS_PICTURELOCK_SCREENING_CREDITS.mp4) | 1280×720, 12.042초, 289 frames |

## 제작 파이프라인

제작 기록을 바탕으로 소재가 다음 단계에 어떻게 쓰였는지 정리한 작업 흐름.

### 01 기획

- 서비스의 한 줄 소개와 캠페인 목표를 정했다.
- 10초를 여섯 컷으로 나누고, 컷마다 장소와 동작을 정해 생성 입력에 반영했다.

### 02 소재 생성

- Gemini에서 Cut 01의 v1과 v2를 생성했다. [V01](#v01)에 이어 [V02](#v02)에서는 양발이 바위턱을 떠나고 발과 바위 사이로 물이 보이도록 지시했다.
- [V03](#v03)으로 토리코스, 델포이, 미케네가 순서대로 들어간 영상 소스를 생성했다.
- 수니온의 [영어 요청](#v05)은 생성 오류로 끝났다. [두 번째 요청](#v04)에서는 영상 길이와 화면 속 신전의 위치 조건을 빼고, 고정된 카메라 앞에서 파도 한 줄이 절벽에 닿는 장면을 한국어로 요청해 영상을 얻었다.
- ChatGPT Images (ImageGen)로 [청동상 원화](#i01)를 생성했다. 기존 [올리브 원화](#i02)는 로고 질감에 쓸 명암 소재로 남겼다.
- Pocket TTS Greek에서 남성 내레이션 테이크를 생성해 사운드 편집용으로 넘겼다.

#### 생성 방식 선택

본편에서는 텍스트로 원화를 만드는 T2I와 텍스트로 영상을 요청하는 T2V를 사용했다. I2V는 기준 이미지를 입력해 영상을 생성하는 방식으로, 후속 제작의 대안으로 비교한다.

| Method | Strengths | Limitations | Use in This Project |
|---|---|---|---|
| T2I (Text -> Image) | 구도, 재질, 빛의 사전 확인과 수정 | 움직임 별도 제작 | 본편 적용: ChatGPT Images 청동상 [I01](#i01), RealVisXL 올리브 [I02](#i02) |
| I2V (Image -> Video) | 기준 이미지의 구도와 외형 활용 | 동작 중 형태 변형 위험, 원화와 영상의 생성 비용 | 후속 제작 대안: 지정 구도에서 피사체 동작 생성 |
| T2V (Text -> Video) | 장면과 동작 동시 생성, 원화 단계 생략 | 세부 구도와 동작 오차, 재생성 편차 | 본편 적용: Gemini 샌들 [V02](#v02), 세 유적 [V03](#v03), 수니온 [V04](#v04) |

청동상 컷은 조각상이 움직이기보다 손에서 눈으로 시선이 옮겨 가는 장면이다. 원화에 손과 얼굴을 함께 확보하고 편집에서 가상 카메라를 이동하면, 조각상의 형태를 유지하면서 경로를 조정할 수 있다. 이 컷의 재투영과 흐림 합성은 편집 과정이며, I2V 생성 모델로 만든 움직임과 구분한다. 반면 샌들의 동작과 수니온의 파도는 화면 안에서 실제로 움직이는 소재가 필요해 영상 생성 결과를 사용했다.

### 03 컷 편집 (Fine Cut)

- Cut 01의 v1과 v2를 비교해 도약 대신 v2의 착지 장면을 골랐다. 여행자가 바위를 딛고 앞꿈치로 체중을 옮기는 21 frames로 광고를 연다.
- 유적 영상에서 세 장소를 각각 잘라 토리코스, 델포이, 미케네 순으로 배치했다.
- 청동상은 원화 한 장을 썼다. 화면에 그린 화살표를 따라 가상 카메라가 창을 쥔 손에서 눈으로 천천히 올라가도록 편집했다.
- 발, 사자 부조, 신전과 포말이 세로 화면 안에 남도록 컷별 프레이밍을 조정했다.
- 가로와 세로에서 같은 시점인 `00:06.958`에 로고를 얹고, 올리브 원화의 명암을 로고 질감에 사용했다.
  - 원화의 색은 옮기지 않고, 밝고 어두운 무늬만 아이보리색 글자 획 안에 옅게 남겼다.

### 04 사운드

- 그리스어 테이크에서 본편에 쓸 구절과 마지막 브랜드 발화를 골라 배치했다.
- Suno의 기악곡을 깔고 내레이션과의 음량 균형을 맞췄다.
- 북은 합성해 추가하고, 파도는 Gemini 영상의 동반음과 합성층을 섞었다.
- 2초대에 배치했던 합성 날갯짓 소리는 최종 믹스에서 뺐다.

### 05 최종본 출력과 확인

- 16:9와 9:16의 10초 본편을 각각 출력하고, 슬레이트와 크레딧을 넣은 상영본을 별도로 출력했다.
- 세 영상의 해상도, 길이, 프레임 수와 AAC 오디오를 확인했다.
- 상영본과 세로본의 WebM 미리보기에서 화면과 스테레오 음성을 확인하고, README의 링크를 원본 MP4와 대조했다.

**Figure 1.** 10초 광고 제작 흐름: 컷 기획부터 최종본 출력까지

![여섯 컷 기획 뒤 영상과 원화는 컷 편집으로, 그리스어 음성과 기악곡은 사운드 믹싱으로 이어진다. 화면과 소리를 합쳐 가로본, 세로본, 크레딧 상영본을 출력하고 각 파일의 규격을 확인한다.](assets/production-workflow.svg)

### 크레딧 제약 시 재제작 계획

다음은 컷별 소스를 아직 모두 확보하지 못한 재제작 상황을 가정한 대응안이다. 이미 완성한 여섯 컷 본편의 제작 이력과 구분한다. 비율은 최초 계획 대비 남은 생성 예산을 뜻한다. 모든 구성은 광고 본편 10초를 유지한다.

| Budget | Cut Plan | Fallback |
|---|---|---|
| 100% | 기존 Cut 01–06의 여섯 컷 구성 | 기존 스토리보드 순서와 타임코드 유지 |
| 약 50% | 네 컷: Cut 01 샌들 1초, Cut 02 토리코스 2초, Cut 03 델포이 3초, Cut 06 수니온 4초 | Cut 04 미케네와 Cut 05 청동상 제외, 확보한 영상 우선 재사용 |
| 약 25% | 세 컷: Cut 02 토리코스 3초, Cut 03 델포이 3초, Cut 06 수니온 4초 | Cut 01 추가 제외, 부족한 구간에 기존 유적 스틸의 확대나 이동 효과 적용 |
| 신규 생성 불가 | 확보한 유적 소재 두 컷 3초씩, 수니온과 로고 4초 | 기존 영상과 스틸 재편집, 기존 내레이션과 자막 활용 |

대응 순서는 **기존 영상 재편집 → 기존 원화나 영상 스틸 활용 → 남은 크레딧과 입력 조건을 확인한 도구에서 새 생성**이다. 새 생성이 필요하면 본편에 사용할 결과를 확보한 Gemini의 잔여 한도부터 확인하고, 부족한 컷이 남으면 Flow, LTX 순으로 한 컷씩 검토한다. 크레딧이 없으면 정적 소재 편집으로 마친다. 축소안에서도 마지막 수니온 컷은 4초를 확보하고 로고는 마지막 3초 동안 노출한다.

## Cut Breakdown

타임코드는 **10초 광고 본편** 기준이다. `00:00.000`에 Cut 01이 시작되고, `00:00.875`에 화면이 샌들에서 Cut 02의 토리코스 극장으로 바뀐다.

| 컷과 화면 | 본편 타임코드 | 생성 도구 | 입력 프롬프트 |
|---|---|---|---|
| **Cut&nbsp;01**<br>샌들 타이트 | `00:00.000` ~ `00:00.875` | Gemini 영상 | [V02](#v02) |
| **Cut&nbsp;02**<br>토리코스 극장 | `00:00.875` ~ `00:02.458` | Gemini 영상 | [V03](#v03) |
| **Cut&nbsp;03**<br>델포이 유적 | `00:02.458` ~ `00:03.708` | Gemini 영상,<br>Pocket TTS Greek | [V03](#v03), [A01](#a01) |
| **Cut&nbsp;04**<br>미케네 사자의 문 | `00:03.708` ~ `00:04.250` | Gemini 영상,<br>Pocket TTS Greek | [V03](#v03), [A01](#a01) |
| **Cut&nbsp;05**<br>청동상 | `00:04.250` ~ `00:05.667` | ChatGPT Images (ImageGen),<br>Pocket TTS Greek | [I01](#i01), [A01](#a01), [A02](#a02) |
| **Cut&nbsp;06**<br>수니온 곶 | `00:05.667` ~ `00:10.000` | Gemini 영상, RealVisXL,<br>Pocket TTS Greek | [V04](#v04), [I02](#i02), [A02](#a02), [A03](#a03) |

#### Edit Notes by Cut

- **Cut 01** 샌들이 돌을 밀어내는 동작만 남겼다. 세로본은 발을 따라 구도를 왼쪽으로 옮겼다.
- **Cut 02** 돌 객석이 낮은 사선으로 뻗어 있는 구간을 골랐다. 세로본의 지명은 화면 중앙에 놓았다.
- **Cut 03** 객석에서 산기슭의 석주와 돌길로 넘어간다. `00:03.333`부터 그리스어 내레이션이 들린다.
- **Cut 04** 세로본에서는 사각 출입구 위의 사자 부조가 가운데 오게 했다. `00:04.250`에 돌문에서 청동상의 손으로 컷을 넘긴다.
- **Cut 05** 원화 한 장에서 창을 쥔 손과 얼굴을 차례로 보여 준다. 얼굴에 이르면 `00:05.667`에 수니온의 바다로 넘어간다.
- **Cut 06** 세로본은 `00:05.750` ~ `00:06.375`에 위아래로 화면을 넓힌다. `00:06.958`에 “에포스”라는 목소리, 북소리, 로고가 함께 들어온다. 올리브 원화의 명암을 입힌 로고는 `00:10.000`까지 남는다.

## Version Comparison

#### Cut 01 버전 비교

왼쪽은 **v1 기본 요청**, 오른쪽은 **도약 조건을 추가한 v2**. 두 생성본의 `00:00.000` ~ `00:04.500` 구간을 같은 속도로 재생한다.

![Cut 01 v1과 v2. 두 화면 모두 샌들에서 출발해 카메라가 뒤로 빠지면서 날개와 해안이 보인다.](assets/opening-v1-v2.gif)

- **v1** [입력 프롬프트 V01](#v01): 샌들이 돌을 밀면 카메라가 뒤로 빠지고 인물의 날개가 펼쳐지도록 했다. 첫 프레임부터 뒤꿈치가 바위에 닿아 있다.
- **v2** [입력 프롬프트 V02](#v02): 양발이 바위턱을 떠나고 발과 바위 사이로 물이 보여야 한다는 문장을 더했다. 실제 영상에서는 도약 대신 샌들이 바위를 밀고, 카메라가 뒤로 빠지면서 날개가 펼쳐진다.
- **본편에 쓴 부분:** v2에서 발을 디디고 앞꿈치로 돌을 미는 21 frames(원본 `F010` ~ `F030`)만 썼다. 본편 `00:00.875`에는 날개 대신 첫 여행지인 토리코스 극장이 나온다.

**비교에 사용한 원본 파일**

- v1: `EPOS-v09-Gemini-opening-original.mp4`
- v2: `EPOS-v09-Gemini-opening-v2-original.mp4`

#### Cut 05 청동상: 카메라 무빙 연출

[원화 프롬프트 I01](#i01)에서 먼저 카메라가 지나갈 두 지점을 정했다. 창을 쥔 오른손은 화면 왼쪽에서 45%, 위에서 66% 지점에, 얼굴은 왼쪽에서 56%, 위에서 25% 지점에 두도록 했다. 창대는 왼쪽 아래에서 비스듬히 올라가고, 얼굴과 눈은 그 옆으로 드러나도록 요청했다.

- **v21: 화면 이동.** 한 장의 원화에서 잘라 보여 주는 영역을 손에서 얼굴 쪽으로 옮겼다. 손과 얼굴은 한 평면 위에서 함께 움직였다.
- **v22: 깊이와 초점 이동.** 원화에 깊이 정보를 준 2.5D 무빙을 시험했다. 앞에 있는 손과 창대, 그 뒤의 얼굴 사이에 거리감을 만들고, 카메라가 올라가는 동안 어느 거리의 윤곽을 가장 선명하게 보여 줄지도 바꿨다.
- **본편(v25).** v22의 `F111`에서 출발해 창을 쥔 손에서 오른쪽을 거쳐 눈으로 올라간다. 깊이 맵과 초점은 고정했다. 가상 카메라를 오른쪽으로 183px, 위로 179px 옮기며 프레임마다 원화를 재투영하고 흐림을 합성했다.

| 화살표 그림 | Cut Motion |
| --- | --- |
| <img src="assets/storyboard/cut-05-camera-path.jpg" width="440" alt="손에서 눈으로 올라가는 카메라 경로"> | <img src="assets/cut05-hand-to-face.gif" width="440" alt="창을 쥔 손에서 눈까지 올라가는 본편 Cut 05"> |

본편 `00:04.250` ~ `00:05.667`, 34 frames.

#### Cut 06 수니온: 생성 요청과 화면 비율

[V05](#v05)는 영어로 4초를 지정하고, 신전은 오른쪽 위에, 빈 수면은 화면 아래 절반에 두도록 했다. 기와지붕과 긴 열주까지 지정한 이 요청은 오류로 끝났다. [V04](#v04)에서는 한국어로 고정 카메라, 절벽 위 신전, 절벽에 닿는 파도 한 줄만 남겨 영상을 얻었다.

**가장 유력한 수정은 ‘정확히 4초’라는 조건을 뺀 것이다.** 파도가 절벽에 닿는 동작은 두 요청에 공통이지만, 두 번째 영상의 다운로드 기록에 남은 길이는 10.03초다. 언어를 바꾼 것보다 길이와 세부 구도를 열어 둔 것이 유효했다는 쪽에 무게를 뒀다. 덕분에 파도가 부서지는 순간을 편집에서 고를 수 있었다. 첫 요청에는 일반 오류만 표시돼 일시적인 서비스 장애도 가능한 설명이다.

왼쪽은 **16:9 가로본**, 오른쪽은 **9:16 세로본**이다. 같은 `00:05.667` ~ `00:08.167` 구간이다. 세로본에서는 왼쪽 수평선 일부가 빠지는 대신 신전과 포말이 함께 남는다. 두 화면 모두 `00:06.958`에 로고가 뜬다. 화면 비율을 바꿔도 컷 경계, 전체 길이, 음향은 같다.

![같은 시점의 수니온. 가로본에서는 수평선이 길게 보이고, 세로본에서는 위아래로 화면이 열리며 신전과 포말 사이에 로고가 뜬다.](assets/cut06-wide-vertical.gif)

#### 가로 본편과 세로본 대조

<table>
  <thead>
    <tr><th scope="col">항목</th><th scope="col">가로 본편</th><th scope="col">세로본</th></tr>
  </thead>
  <tbody>
    <tr><td>파일</td><td>ΕΠΟΣ_광고.mp4</td><td>bonus/ΕΠΟΣ_세로.mp4</td></tr>
    <tr><td>화면 비율 및 해상도</td><td>16:9, 1280×720</td><td>9:16, 720×1280</td></tr>
    <tr><td>길이</td><td>10.000초</td><td>10.000초</td></tr>
    <tr><td>프레임</td><td>24fps, 240 frames</td><td>24fps, 240 frames</td></tr>
    <tr><td>영상 및 오디오 포맷</td><td colspan="2" align="center">H.264,&nbsp;AAC&nbsp;48&nbsp;kHz&nbsp;Stereo</td></tr>
    <tr><td>브랜드 노출</td><td>00:06.958–00:10.000</td><td>00:06.958–00:10.000</td></tr>
    <tr><td>AAC stream</td><td colspan="2" align="center">470&nbsp;packets</td></tr>
  </tbody>
</table>

## Credits and Usage

**기획, 제작, 연출:** Yesung Lim, ChatGPT dots Zelda

| 담당 도구 | 맡은 작업 |
|---|---|
| ChatGPT | **카피와 구성**<br>여행 카피, 컷별 목표와 편집안을 작성했다. |
| Google Gemini Apps (Google AI Plus) | **본편 영상**<br>Cut 01의 샌들 장면, 세 유적, 수니온 해안의 영상 원본을 만들었다. |
| ChatGPT Images (ImageGen) | **이미지: 청동상 원화**<br>창을 쥔 손과 투구 아래 눈이 한 장에 들어오도록 가상의 청동상 원화를 생성했다. |
| RealVisXL V5.0 Lightning | **이미지: 올리브 원화**<br>올리브 원화를 생성했다. ΕΠΟΣ 글자에는 이 원화의 명암만 사용했다. |
| Pocket TTS Greek | **그리스어 내레이션**<br>여행 문구와 마지막 “에포스”를 남성 목소리로 합성했다. |
| Suno v6-MINI | **음악**<br>기악곡 [〈Setting Sail for the Aegean〉](https://suno.com/song/b747b25e-a6ed-4079-8fe5-d7077d78685e)을 사용했다. |
| Codex<br>Python, NumPy, SciPy | **효과음**<br>감쇠 파형과 필터 노이즈에 지연과 컨볼루션 잔향을 더해 북소리를 만들었다. 파도는 Gemini 영상에 담긴 소리와 합성음을 섞었다. |
| Pillow, FFmpeg | **조판과 최종 편집**<br>자막과 로고를 배치하고 화면과 소리를 합쳤다. |

**화면에 쓴 서체**

| 쓰인 곳 | 서체 |
|---|---|
| 광고 본편 | GFS Didot, Noto Serif CJK KR, Noto Sans CJK KR |
| 슬레이트와 크레딧 | Nimbus Sans Narrow, JetBrains Mono, OpenAI Sans |

**보너스 생성 모델**

| 담당 도구 | 맡은 작업 |
|---|---|
| Google Gemini Omni Flash (네이토) | **BONUS 01: 얼굴 컷과 그리스어 발화**<br>같은 테이크의 화면과 원음을 사용했다. |
| `gemini-omni-1.2-flash` (네이토의 Google Gemini Omni Flash) | **BONUS 04: Apps Script에서 8초 영상 생성**<br>API 요청의 모델 ID를 실행 기록에 남겼다. |

**출처와 이용 범위**

- **카피:** 스토리보드 15쪽에는 장면 목표와 여행 카피를 다듬은 도구로 Codex가 기록돼 있다. 최종 한글 자막에는 제작자의 수정본을 반영했다.
- **영상:** 직접 촬영한 영상이나 유료 스톡 대신 생성 소재를 썼다. 컷마다 크기와 위치가 달랐던 화면의 Gemini 생성 표시는 편집 과정에서 정리했다. 표시가 남아 있는 생성 원본과 출처 기록은 보존했으며, Gemini 사용은 상영본의 슬레이트와 크레딧, 이 문서와 스토리보드에 표기했다. 성공한 생성본은 세부 모델 ID 대신 도구명 Gemini로 표기했다. [기존 본편 제작 당시](https://github.com/imyesung/codyssey-ai-native/commit/a293d78ad34ab7f016b3782f164611b272bceba1)에는 COPA 호출이 오류로 끝났고, 네이토, Flow, LTX에서는 편집에 쓸 결과물을 확보하지 못했다.
- **음성:** Myned AI와 Kyutai의 Pocket TTS Greek 모델을 사용했다. 모델 라이선스는 CC BY 4.0이다.
- **음악:** 2026년 11월 23일 15:16(KST)에 Suno에서 생성한 기악곡을 개인 비상업 학습 과제에 사용했다. [Suno의 Basic 이용 안내](https://help.suno.com/en/articles/9601601)는 개인 비수익 프로젝트 사용을 안내한다. 곡을 생성할 당시의 플랜과 공개 GitHub 배포에 관한 곡별 권한은 확인되지 않았다. 상세 출처는 [스토리보드 15쪽](ΕΠΟΣ_스토리보드.pdf#page=15)에 기록했다.

## 도구 선택과 대안

### 선택 우선순위

본편 제작 결과를 바탕으로 후속 제작의 선택 기준을 **품질 > 비용 > 속도**로 정리한다. 짧게 노출되는 컷에서도 유적과 여행자의 동작이 읽히고, 앞뒤 장면의 실사풍이 이어지는지를 먼저 본다. 이 품질 기준을 충족한 도구 사이에서는 추가 결제와 재생성 부담이 적은 쪽을 고르고, 그다음 생성부터 수정과 편집까지 걸리는 시간을 비교한다. 이미 확보한 Gemini 영상과 원화를 우선 활용하면 새 생성의 비용과 대기 시간을 줄일 수 있다. 정확한 10초 길이는 생성 요청보다 최종 편집에서 맞춘다.

### 대체 도구 비교

2026년 12월 6일 공개 평가와 공식 안내를 기준으로 [Flow](https://support.google.com/flow/answer/16352836)의 Omni Flash 1.2와 [LTX Studio](https://ltx.io/studio/pricing)의 LTX-2.5 Fast를 비교했다.

| Option | Quality | Speed | Cost |
|---|---|---|---|
| Flow / Omni Flash 1.2 | [Elo 1,152](https://artificialanalysis.ai/video/leaderboard/text-to-video)<br>[참고 이미지 유지와 연속 카메라 이동 개선](https://blog.google/innovation-and-ai/technology/developers-tools/introducing-gemini-omni-1-2-flash/) | [34.5초, DesignArena](https://www.designarena.ai/leaderboard/video/video) | [Flow: 3 × 10 = 30크레딧](https://support.google.com/flow/answer/16526234?hl=en)<br>[API: $0.07 × 10 = $0.70](https://blog.google/innovation-and-ai/technology/developers-tools/introducing-gemini-omni-1-2-flash/) |
| LTX Studio / LTX-2.5 Fast | [Elo 939](https://artificialanalysis.ai/video/leaderboard/text-to-video)<br>[최대 4K, 여러 쇼트 연속 생성](https://docs.ltx.io/models/ltx-2-5) | [75.17초, fal](https://fal.ai/learn/tools/fastest-ai-video-generation-models)<br>1080p, 6초 영상, 9:16 | [API Fast: $0.09 × 10 = $0.90<br>API Pro: $0.12 × 10 = $1.20](https://docs.ltx.io/pricing) |

- Quality: AA-Video-T2V v2.1의 음성 포함 영상 선호도. 같은 프롬프트의 결과를 모델명 없이 비교하며, 높은 점수일수록 우세.
- Speed: 출처별 생성 시간. 서비스와 영상 조건이 달라 직접 비교에 한계.
- Cost: 720p 10초 기준, 초당 단가 × 10초. API는 플랫폼 구독과 별도 과금.

| Plan | Monthly Credits |
|---|---|
| [Google AI Plus](https://support.google.com/flow/answer/16526234?hl=en) | Flow 200크레딧 추가 |
| [LTX Studio Lite, 월 $15](https://ltx.io/studio/pricing) | 8,000크레딧 |

크레딧 단위는 서비스마다 다르므로 후속 제작에서는 선호도 점수와 기존 구독을 고려해 Flow를 먼저 검토한다. LTX는 4K 원본을 잘라 쓰거나 여러 쇼트를 이어 만들 때의 대안으로 둔다.

## 실제 프롬프트

#### V01

<details>
<summary>영상 생성: Cut 01 v1</summary>

**[원문 (.txt)](prompts/V01.txt)**

<p>고대 그리스 신화를 따라 들어가는 가로 여행 광고의 첫 장면을, 컷 없이 이어지는 실사풍 동영상 한 편으로 만들어 줘. 낮은 카메라 앞에서 가죽 샌들을 신은 성인 여행자의 발 한쪽이 거친 석회암을 한 번 단단히 디디고 앞꿈치로 땅을 민다. 그 순간 카메라가 즉시 뒤로 빠져 인물의 등을 잠깐 스치고, 그 등에서 아이보리색 깃털 날개 한 쌍이 한 번 펼쳐진다. 바로 이어 가까운 암반이 빠르게 화면 옆으로 지나가며, 멀리 아티카 반도의 실제 같은 낮은 능선과 푸른 에게해의 큰 원경이 드러난다. 날개가 열린 뒤에는 인물보다 해안이 화면을 차지한다. 오후의 자연스러운 옆빛, 바위의 질감과 수평선의 거리감을 살려 실제 영화 카메라로 움직인 듯하게. 발이 두 번 반복해서 나오거나 카메라가 끊기거나 인물 얼굴이 보이지 않게. 화면 글자, 현대 소품, 음악은 넣지 마.</p>

</details>

#### V02

<details>
<summary>영상 생성: Cut 01 v2에 도약 조건 추가</summary>

**[원문 (.txt)](prompts/V02.txt)**

<p>고대 그리스 신화를 따라 들어가는 가로 여행 광고의 첫 장면을, 컷 없이 이어지는 실사풍 동영상 한 편으로 만들어 줘. 낮은 카메라 앞에서 가죽 샌들을 신은 성인 여행자의 발 한쪽이 거친 석회암을 한 번 단단히 디디고 앞꿈치로 땅을 민다. 이때 양발이 모두 바위턱을 벗어나고, 등에서 날개가 펴지는 동안 인물은 바다 쪽으로 계속 전진해 두 발과 뒤쪽 바위턱 사이로 물이 보이는 간격이 넓어진다. 그 순간 카메라가 즉시 뒤로 빠져 인물의 등을 잠깐 스치고, 그 등에서 아이보리색 깃털 날개 한 쌍이 한 번 펼쳐진다. 바로 이어 가까운 암반이 빠르게 화면 옆으로 지나가며, 멀리 아티카 반도의 실제 같은 낮은 능선과 푸른 에게해의 큰 원경이 드러난다. 날개가 열린 뒤에는 인물보다 해안이 화면을 차지한다. 오후의 자연스러운 옆빛, 바위의 질감과 수평선의 거리감을 살려 실제 영화 카메라로 움직인 듯하게. 발이 두 번 반복해서 나오거나 카메라가 끊기거나 인물 얼굴이 보이지 않게. 화면 글자, 현대 소품, 음악은 넣지 마.</p>

</details>

#### V03

<details>
<summary>영상 생성: 세 유적을 한 번에 요청한 프롬프트</summary>

**[원문 (.txt)](prompts/V03.txt)**

<p>16:9 가로 여행 광고 편집용 10초 동영상. 실제 고대 그리스 유적을 찾아가고 싶게 만드는, 살아 움직이는 실사풍 촬영 소스만. 서로 다른 세 장소의 세 쇼트를 순서대로 담고 장면 사이에는 눈에 띄는 하드 컷만 두세요. 한 장소 안에서 세 장면을 이어 본 것처럼 보이면 안 됩니다.<br>
0–3초: 토리코스 고대 극장. 낮은 황토색 석회암 객석의 한 줄을 따라 왼쪽에서 오른쪽으로 짧게 이동하며, 정반원이 아닌 길쭉하고 한쪽이 각져 꺾인 객석 전체와 뒤편 낮은 아티카 해안이 열린다. 꺾이는 객석 끝이 화면 중앙보다 조금 오른쪽에 남는다.<br>
3–6초: 델포이 아폴론 성역. 앞 돌길의 대각선 끝에서 시작해 짧게 전진하며, 산비탈을 따라 층층이 놓인 유적과 파르나소스 산의 거대한 회색 암벽을 함께 드러낸다. 여행자가 실제로 볼 수 있는 유적의 현재 모습으로, 지붕 있는 상상 신전 대신 낮은 돌기단과 남은 기둥만. 산 속 약간 높은 앵글로 바다 없이.<br>
6–10초: 미케네 사자의 문. 미케네의 거대한 불규칙한 돌을 쌓은 성벽 사이로 비스듬히 전진하다가 짙고 각진 사각 입구와 커다란 돌 인방이 화면 정면에 드러난다. 인방 위 돌 삼각형에 중앙 기둥과 마주 보는 두 머리 없는 사자 부조가 있다. 사자 부조를 중앙보다 약간 오른쪽에 두고 실제 유적의 거칠고 무거운 돌 감촉을 살린다. 로마식 둥근 아치, 살아 움직이는 사자, 가상의 건물은 없다.<br>
세 장소가 한눈에 다른 실루엣. 돌·빛·관성은 실제 영화 카메라처럼. 화면 글자, 로고, 내레이션, 음악, 전경 인물, 몬스터, 날개, 변신, 장면 모핑, 디졸브, 정지 이미지 패닝은 넣지 마세요.</p>

</details>

#### V04

<details>
<summary>영상 생성: 수니온 영상을 얻은 한국어 요청</summary>

**[원문 (.txt)](prompts/V04.txt)**

<p>해 질 무렵 에게해 풍경을 가로 동영상 한 편으로 만들어 줘. 고정된 카메라 앞에서 파도 한 줄이 옅은 석회암 절벽에 닿는다. 절벽 위에는 고대 그리스 도리아식 신전이 서 있다. 실제 카메라로 촬영한 듯한 자연스러운 빛과 바다의 움직임.</p>

</details>

#### V05

<details>
<summary>영상 생성: 오류가 난 수니온 영어 요청</summary>

**[원문 (.txt)](prompts/V05.txt)**

<p>Generate one 4-second landscape video, 16:9, in a photoreal live-action cinematic style. A locked wide camera just above the Aegean looks toward the limestone headland at Cape Sounion at dusk. One wave reaches the cliffs. The intact Classical Greek Temple of Poseidon sits on the upper right with a tiled roof and a long Doric colonnade. Keep the uninterrupted dark blue water in the lower half clear, and hold the architecture steady. Low warm sunlight on textured stone. No people, writing, graphics, or music.</p>

<details>
<summary>한국어 해석 (참고용)</summary>

16:9 가로 화면의 4초 영상 한 편을 실사 영화처럼 만들어 줘. 에게해 수면 바로 위에 고정한 광각 카메라가 해 질 무렵 수니온 곶의 석회암 돌출부를 바라본다. 파도 한 줄이 절벽에 닿는다. 화면 오른쪽 위에는 기와지붕과 길게 늘어선 도리아식 열주를 갖춘 고전기 그리스의 포세이돈 신전이 온전한 모습으로 서 있다. 화면 아래 절반의 짙푸른 바다를 가리는 요소 없이 유지하고, 건축물이 흔들리지 않게 해 줘. 낮게 드는 따뜻한 햇살이 돌의 질감을 비춘다. 인물, 글자, 그래픽, 음악은 넣지 마.

</details>

</details>

#### I01

<details>
<summary>이미지 생성: 청동상 원화</summary>

**[원문 (.txt)](prompts/I01.txt)**

<p>Use case: historical-scene. Generate ONE new landscape 3:2 high-resolution production photograph to serve as the plate for a half-second editorial camera rise in a premium travel film about ancient Greece. A clearly inanimate, original imagined ancient Greek bronze statue (not a named or identifiable artifact) of a helmeted young adult warrior. Oblique three-quarter side-light. Composition is very deliberate: statue's sculptural face has readable nose, eye and helmet at x=56%, y=25%; the cast bronze right hand is unmistakably gripping a long plain ancient spear shaft at x=45%, y=66%; the spear runs obliquely from bottom left into upper middle but crosses neither the face nor the eyes. Both face and hand must be fully present, near the central strip of the image so that moving crops read in both 16:9 and vertical. Medium-tight photograph contains the sculpture from helmet crest to mid torso, no whole-body statue. Strong, finely detailed hands and face: no melted fingers, no skin, no expression that looks alive. Worn deep green-black patina and burnished bronze glints. Warm low late-afternoon Mediterranean sunlight rakes from upper right matching a limestone cliff at sunset, blurred cool slate-blue shadow and quiet limestone behind. Tonal contrast like a RED cinema-camera close-up, tactile and restrained, realistic highlight rolloff, barely any visible museum or location. No red backdrop, no heroic fantasy or combat, no CGI gloss, no text, no emblems, nobody else. This is an original sculpture concept; do not recreate any existing reference photograph.</p>

<details>
<summary>한국어 해석 (참고용)</summary>

용도: 역사 장면. 고대 그리스를 다룬 고급 여행 영상에서 편집으로 카메라를 반초 동안 위로 움직이는 데 쓸 원판으로, 3:2 가로 비율의 고해상도 제작용 사진 한 장을 새로 만들어 줘. 투구를 쓴 젊은 성인 전사의 고대 그리스 청동상으로, 살아 있지 않은 조각상임이 분명해야 한다. 이름이 있거나 식별 가능한 유물이 아닌, 새로 상상한 조각상이다. 옆에서 비스듬히 비추는 3분의 4 방향 조명. 구도는 정확해야 한다. 조각상의 코와 눈, 투구가 x=56%, y=25% 지점에서 분명히 보여야 한다. 주조한 청동 오른손은 x=45%, y=66% 지점에서 장식 없는 긴 고대 창대를 확실히 쥔다. 창은 왼쪽 아래에서 위쪽 중앙으로 비스듬히 뻗되 얼굴이나 눈을 가로지르지 않는다. 얼굴과 손은 모두 온전히 보이고 화면 중앙 세로 띠 가까이에 있어야 한다. 그래야 크롭 위치를 옮겨도 16:9와 세로 화면 모두에서 알아볼 수 있다. 투구 볏에서 몸통 중간까지 담는 다소 타이트한 사진으로, 전신상은 보이지 않는다. 손과 얼굴의 형태는 선명하고 세밀해야 한다. 손가락이 녹아 붙은 듯 보이거나 피부가 드러나거나 살아 있는 듯한 표정은 없어야 한다. 짙은 녹흑색 녹청은 닳아 있고, 윤이 난 청동은 빛을 반사한다. 해 질 무렵 석회암 절벽에 드는 빛처럼, 늦은 오후 지중해의 따뜻하고 낮은 햇살이 오른쪽 위에서 표면을 스친다. 뒤쪽에는 흐릿하고 서늘한 슬레이트 블루 그림자와 차분한 석회암이 있다. RED 영화 카메라의 클로즈업 같은 명암 대비. 재질의 촉감을 살리되 과하지 않게 하고, 밝은 부분의 계조는 실제처럼 부드럽게 이어지게 한다. 박물관이나 촬영 장소임을 짐작할 만한 요소는 거의 보이지 않는다. 붉은 배경, 영웅 판타지나 전투, CGI 같은 번들거림, 글자, 상징 표식, 다른 인물은 넣지 마. 새로 만든 조각상 콘셉트이므로 기존 레퍼런스 사진을 재현하지 마.

</details>

</details>

#### I02

<details>
<summary>이미지 생성: 올리브 원화</summary>

**[원문 (.txt)](prompts/I02.txt)**

<p>Optical macro photograph of one slender olive twig on the Greek coast. A few long narrow dusty grey-green olive leaves, sage silver undersides and visible veins. Low white sun peeks through two overlapping leaves near upper right, producing a small, real warm lens flare over distant turquoise sea. Wind lifts the pointed leaf ends, gentle depth of field and natural tones. No fruit, no writing, no diagram.</p>

<details>
<summary>한국어 해석 (참고용)</summary>

그리스 해안의 가느다란 올리브 가지 하나를 광학 매크로 사진으로 담아 줘. 길고 좁은 잎 몇 장은 탁한 회녹색이고, 뒷면은 세이지빛이 도는 은색이며 잎맥이 보인다. 화면 오른쪽 위에서 겹친 잎 두 장 사이로 낮은 흰 해가 내다보이고, 멀리 보이는 청록색 바다 위로 작고 자연스러운 따뜻한 렌즈 플레어가 생긴다. 바람이 뾰족한 잎 끝을 들어 올린다. 심도는 부드럽게, 색감은 자연스럽게. 열매, 글자, 도식은 넣지 마.

</details>

</details>

#### A01

<details>
<summary>음성 생성: 그리스어 내레이션의 첫 구절</summary>

**[원문 (.txt)](prompts/A01.txt)**

<p>Για να γράψεις τη δική σου ιστορία.</p>

</details>

#### A02

<details>
<summary>음성 생성: 그리스어 내레이션의 둘째 구절</summary>

**[원문 (.txt)](prompts/A02.txt)**

<p>Ένα ταξίδι στην Ελλάδα.</p>

</details>

#### A03

<details>
<summary>음성 생성: 마지막 “에포스”를 발췌한 전체 테이크</summary>

**[원문 (.txt)](prompts/A03.txt)**

<p>Γράψε το έπος σου στην Ελλάδα. Έπος.</p>

</details>

#### T01

<details>
<summary>텍스트 생성: 이전 버전에서 화면 문구와 발화를 정할 때 쓴 입력</summary>

**[원문 (.txt)](prompts/T01.txt)**

<p>화면전체가로가 이러면<br>
|     나만의 서사를 쓰는                    그리스 여행     |  이렇게 촥촥 나만의 서사를 쓰는 1번 그리스여행 2번으로 뜨고 화면 꽉체우게 에포스 뜨면안돼? 저 로고?  로고 꽉차는건 이정도 이상을 상상했어 지금도 별로 눈에 띄진않잖아 내가 준레퍼도</p>

</details>

## BONUS

| 번호 | 항목 | 결과 | 수행 여부 |
|---|---|---|:---:|
| 01 | 입 모양과 대사 동기화 | [Omni 테이크의 화면과 원음 사용](#bonus-01-lip-sync). | ✓ |
| 02 | 도구별 생성 결과 비교 | 비교본 X | |
| 03 | 16:9와 9:16 비교 | [같은 프레임의 구도 비교](#bonus-03-aspect-ratio). | ✓ |
| 04 | Apps Script에서 생성 API 호출 | [8초 영상 요청, 완료, 다운로드 및 실제 차감 기록](#bonus-04-apps-script). | ✓ |

<a id="bonus-01-lip-sync"></a>

### BONUS 01

**생성 원음으로 맞춘 얼굴 컷**

**가로본** (16:9, 10초)

https://github.com/user-attachments/assets/ef8c3251-b6a4-45c2-9979-eeb6b6d5b5e3

<details>
<summary>세로본 (9:16, 10초)</summary>

https://github.com/user-attachments/assets/aa962283-ecbb-44d3-9d5b-6975f8fcfa7b

</details>

**크레딧 상영본** (16:9, 12.042초, 슬레이트와 크레딧 포함)

https://github.com/user-attachments/assets/e65ae606-b35f-4a4b-a032-58e7fe743b2c

기존 픽처락의 첫 프레임부터 청동상 컷 끝까지 그대로 두었다. 청동상과 노란 자막이 끝나는 프레임에서 바로 얼굴을 넣고, 기존 수니온의 파도와 제목으로 마친다. 새 얼굴을 기존 인물과 동일하다고 가정하지 않고 따로 검토했다. 네이토에서 생성한 얼굴 영상과 그 영상 속 낮은 여성 음성을 한 테이크로 사용했다. 입이나 턱만 따로 합성하던 R6와 달리, 발화 움직임과 원음의 시간 관계를 유지했다.

| Role | Tool | Material |
|---|---|---|
| 얼굴 연기와 그리스어 발화 | Google Gemini Omni Flash, 네이토 | `에포스립싱크.mp4`의 화면과 원음. 발화는 `Έπος` 한 단어. |
| 편집과 색보정 | FFmpeg, Codex | 소스의 검은 여백을 덜고 수니온 앞 컷에 맞춰 명암과 색온도를 보정했다. 가로는 중심을 유지하고 세로는 양눈 사이를 중앙선에 두었다. |
| 사운드와 타이포 | FFmpeg, Codex | 이전 여성 음성을 빼고 생성 원음에 맞춰 음악을 잠깐 낮췄다. 같은 음악을 컷 사이에서 끊지 않고 이어 갔다. 파도 소리를 조금 먼저 들리게 하고, 끝에서는 음악이 먼저 잦아들고 파도 잔향이 남는다. 발화가 끝나면 수니온으로 컷한다. 파도 소리를 살리고, 파도가 부서지는 박에 제목 ΕΠΟΣ를 올린다. |

| Output | Runtime | Resolution |
|---|---:|---:|
| [가로](bonus/01-lip-sync/EPOS_WIDE_BONUS-01_LIPSYNC.mp4) | `10.000 s`, 240 frames | 1280×720 |
| [세로](bonus/01-lip-sync/EPOS_VERTICAL_BONUS-01_LIPSYNC.mp4) | `10.000 s`, 240 frames | 720×1280 |
| [크레딧 상영본](bonus/01-lip-sync/EPOS_SCREENING_CREDITS_BONUS-01_LIPSYNC.mp4) | `12.042 s`, 289 frames | 1280×720 |

- 청동상 `00:04.250–00:05.667` (34 frames), 얼굴 `00:05.667–00:07.625`, 수니온 파도 `00:07.625–00:10.000`, 제목 `00:08.125–00:10.000`. 여자 얼굴은 자막 직후에 나온다. 남성 내레이션과 여성의 발화 사이에 약 `0.5 s`를 두고, 발화 뒤 약 `0.4 s`에 파도로 넘어간다. 세로 화면은 마지막 컷에서만 위아래로 열린다. 모두 본편 기준.
- 수니온과 앞 장면은 기존 본편 소재를 재사용했고, 말하는 얼굴과 음성은 새 테이크다. **입 모양과 발화의 동기화 결과**와 **기존 소재 재사용 조건**을 구분한다.
- 이번 얼굴과 여성 음성 출처는 Gemini Omni Flash다. R6에서 사용한 Veo, Wav2Lip GAN, OmniVoice는 이 편집본의 얼굴 컷에는 들어가지 않는다. [스토리보드 22쪽](ΕΠΟΣ_스토리보드.pdf#page=22).

<a name="bonus-03-aspect-ratio"></a>

### BONUS 03

**가로본과 세로본 비교**

**세로본** (9:16, 광고 본편 10초)

https://github.com/user-attachments/assets/3b82ae0d-891b-4b4f-9d64-9177f7fbacf1

[세로본 MP4 열기](bonus/ΕΠΟΣ_세로.mp4) | [가로·세로 구도 비교](#가로-본편과-세로본-대조) | [스토리보드 23쪽](ΕΠΟΣ_스토리보드.pdf#page=23)

<a id="bonus-04-apps-script"></a>

### BONUS 04

**Apps Script 영상 생성**

새 얼굴 스틸에서 회청색 눈, 금빛 귀걸이, 늦은 오후 빛의 방향을 골랐다. Astra 6.2 Max로 이 특징을 프롬프트에 정리하고, Naito에는 레퍼런스 이미지 대신 텍스트 프롬프트를 보냈다.

Apps Script에서 Google Gemini Omni Flash(`gemini-omni-1.2-flash`)로 8초 영상 한 편을 요청했다. 상태 조회는 자동으로 반복하지 않고 편집기에서 두 번 따로 실행했다. 실행 기록을 보면 접수 응답을 받은 지 39.9초 뒤에는 아직 처리 중이었고, 그로부터 65.7초 뒤에 다시 조회했을 때는 작업이 끝나 있었다.

이 영상은 API 호출 과정을 보여 주는 별도 결과물이다. 본편과 BONUS 01은 기존 편집을 유지했다.

| 단계 | 결과 |
|---|---|
| API 입력 | 텍스트 프롬프트 |
| 요청 | `HTTP 202`, job ID `vjob_3…8343` |
| 상태 조회 응답 | `HTTP 200 OK`, `completed` |
| 다운로드 | [8초 MP4](bonus/04-apps-script/EPOS_BONUS-04_OMNI_8S.mp4), 1280×720, 192 frames, AAC Stereo |
| 실제 차감 | 네이토 사용량 기준 요청 1회, 192,000토큰 |

<p align="center"><strong>Figure 2.</strong> From prompt to MP4 with the Naito Video API</p>

<p align="center"><img src="bonus/04-apps-script/naito-video-to-drive.png" alt="Apps Script가 네이토에 영상 생성을 요청하고 같은 작업 번호로 상태를 확인한 뒤 완성 MP4를 다운로드하는 흐름" width="480"></p>

[참고 스틸](bonus/04-apps-script/reference.png) | [프롬프트](bonus/04-apps-script/prompt.txt) | [Apps Script](bonus/04-apps-script/EPOS_Bonus04_8s.gs) | [실행 기록](bonus/04-apps-script/run-record.md) | [스토리보드 24쪽](ΕΠΟΣ_스토리보드.pdf#page=24)

<a id="파일-검증"></a>

## Appendix: 파일 대조

[스토리보드 25쪽](ΕΠΟΣ_스토리보드.pdf#page=25)

### 생성 결과 파일명

생성 자료들은 파일명으로 장면과 버전을 구분했다.

- `EPOS-v09-Gemini-opening-v2-original.mp4`: 프로젝트, 버전, 도구, 장면, 테이크, 원본 여부
- `EPOS_Sounion_Gemini_original.mp4`: 장소를 먼저 표기
- `G05_한호흡.wav`: 테이크 번호와 발화명

### 제출 파일 SHA-256

레포지토리에 업로드한 영상 및 BONUS 04 실행 자료의 SHA-256이다.

**기존 본편과 BONUS 03**

| 파일 | SHA-256 |
|---|---|
| [ΕΠΟΣ_광고.mp4](%CE%95%CE%A0%CE%9F%CE%A3_%EA%B4%91%EA%B3%A0.mp4) | `437e0e20fa312670d1ab505a0696e12280404b72326df8f503d753c3ef6c5b14` |
| [bonus/ΕΠΟΣ_세로.mp4](bonus/%CE%95%CE%A0%CE%9F%CE%A3_%EC%84%B8%EB%A1%9C.mp4) | `65fbad57ad9ef6827456e508446ec865765694524b1a418b8a4e7502b2739324` |
| [assets/EPOS_PICTURELOCK_SCREENING_CREDITS.mp4](assets/EPOS_PICTURELOCK_SCREENING_CREDITS.mp4) | `0cf7e63cafd1fc8af4b11ae0b50635f6bb6b31b150d21177cbd730297720baef` |

**BONUS 01. 립싱크**

| 파일 | SHA-256 |
|---|---|
| [bonus/01-lip-sync/EPOS_WIDE_BONUS-01_LIPSYNC.mp4](bonus/01-lip-sync/EPOS_WIDE_BONUS-01_LIPSYNC.mp4) | `c95f1dcdf6afb3b3309135aef531c6b1d777816a4adb62093192a6901e0d5033` |
| [bonus/01-lip-sync/EPOS_VERTICAL_BONUS-01_LIPSYNC.mp4](bonus/01-lip-sync/EPOS_VERTICAL_BONUS-01_LIPSYNC.mp4) | `25051983470d0ab00e0581272c32c9caa1231547c06c10c7112fca16e1eeecc1` |
| [bonus/01-lip-sync/EPOS_SCREENING_CREDITS_BONUS-01_LIPSYNC.mp4](bonus/01-lip-sync/EPOS_SCREENING_CREDITS_BONUS-01_LIPSYNC.mp4) | `e1880f54f32e5b931936f6db930cdf80017454d564ef820a1b972f3b033c9ab4` |

**BONUS 04. Apps Script**

| 파일 | SHA-256 |
|---|---|
| [bonus/04-apps-script/EPOS_BONUS-04_OMNI_8S.mp4](bonus/04-apps-script/EPOS_BONUS-04_OMNI_8S.mp4) | `93f7a663859340f4e56270142e886b8cf9339dc184016e1307067c58d4c7f581` |
| [bonus/04-apps-script/reference.png](bonus/04-apps-script/reference.png) | `d9071fd9e5607702b806980213af25342290a838e8dbc33d41843913e8730b3e` |
| [bonus/04-apps-script/prompt.txt](bonus/04-apps-script/prompt.txt) | `e42572dca0494185e520e4be4a74f373a5d9002e1a42b8f87cd84d6c9f417e86` |
| [bonus/04-apps-script/EPOS_Bonus04_8s.gs](bonus/04-apps-script/EPOS_Bonus04_8s.gs) | `094934415ccee4ad679580b17f01795aa2afaf29c02dc68ce75d61d71743b415` |
| [bonus/04-apps-script/run-record.md](bonus/04-apps-script/run-record.md) | `575fb8a3c3f0cc6749f09407a0dbf22b422e9a895813d1dcb6eda83af837c75e` |

**공통 AAC 스트림:** `7bdb59e03eddee288327fa3558a5833e5a071b15f0a89c2c51938fff180c5efa`

가로 본편과 BONUS 03 세로본은 같은 AAC 스트림을 사용했다. 해시는 AAC 패킷 데이터 기준이다.
