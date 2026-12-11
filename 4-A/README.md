# AIGO — 회의록에서 쇼츠까지

한 안건을 읽고, 궁금한 대목에서 발행처 원문을 편다. 영상으로 고른 안건은 원문과 설명 영상을 같은 상세에서 열 수 있다.

## 12월 11일 지면

[안건 읽기 HTML 내려받기](안건읽기.html?raw=1). 받은 파일을 브라우저에서 열면 첫 지면이 나온다. 이 지면은 2026년 12월 11일 서울 기준 보관본이다. 독자는 제목 아래에서 비교한 안건 목록으로 들어가거나, ASK 2027을 영상으로 고른 이유를 읽을 수 있다.

## 새 Figma 비교본

[390px Figma 첫 화면 열기](https://www.figma.com/proto/mRYUQgN4Liu4z5LTu5FhnZ/AIGO?node-id=54-2&page-id=53%3A2&starting-point-node-id=54%3A2&scaling=scale-down). 첫 화면에서 12월 11일 안건 37건을 살펴보고 ASK 2027 상세로 들어가면 과기정통부 보도자료와 38초 영상 안내가 나온다. 표시한 17건 중간에서 안건을 열었다가 같은 행으로 돌아오는 경로도 확인했다.

[첫 화면 캡처](figma-ux/01_첫화면.png), [12월 11일 안건 목록](figma-ux/02_12월11일_안건목록.png), [선정 안건과 원문 링크](figma-ux/03_선정안건_원문.png), [영상 안내](figma-ux/04_38초_영상안내.png). 네 장은 새 Figma 프레임을 직접 캡처했다. Figma는 외부 영상 파일을 여는 화면까지, 위 HTML은 파일 안에 든 38초 영상의 재생까지 확인했다.

새 비교 페이지에는 날짜와 목록 복귀 상태에 맞춘 프레임 71개와 클릭 영역 210개가 있다. 12월 8일에 저장한 시민토론회 상세에서는 같은 보도자료에서 만든 채널 원고 3편을 읽을 수 있다. 두 날짜 목록에서 같은 원문 주소를 확인하고 연결했다. 공개용 HTML에 내장한 영상은 ASK 2027 한 편이다. Figma 영상 버튼은 별도 파일을 열며 열람 계정에 따라 접근 범위가 달라진다.

## 시안과 작업 기록

- [최종 시안 4장](ui/)과 [수정 전 3장](수정전/). 첫 지면, 목록, 회의록의 근거, 근거를 옮긴 장면을 1440 × 810 PNG로 남겼다.
- [작업 로그](작업로그.md). 서로 다른 역할의 화면 세 장에 실제로 넣은 ImageGen 프롬프트, 원문과 대조해 바꾼 글자와 요소, 수정 이유와 결과가 있다.
- [기존 Figma 발표용 첫 지면](https://www.figma.com/proto/mRYUQgN4Liu4z5LTu5FhnZ/AIGO?node-id=14-2&page-id=0%3A1&starting-point-node-id=14%3A2&scaling=min-zoom), [‘교사의 도구’의 회의록과 편집 장면](https://www.figma.com/proto/mRYUQgN4Liu4z5LTu5FhnZ/AIGO?node-id=5-2&page-id=0%3A1&starting-point-node-id=5%3A2&scaling=min-zoom), [ImageGen 원안 3장](https://www.figma.com/proto/mRYUQgN4Liu4z5LTu5FhnZ/AIGO?node-id=22-2&page-id=4%3A2&starting-point-node-id=22%3A2&scaling=min-zoom).
- [기존 Figma에서 캡처한 화면과 클릭 위치](figma/04_화면흐름_Hotspot.png). `figma/`에는 당시 Figma를, `ui/`에는 당시 브라우저를 캡처한 이미지가 들어 있다.

Figma는 초대 전용이다. 평가자 계정의 열람은 아직 확인할 항목이다.

## 링크와 복귀 문구를 고친 이유

- 표지의 ‘왜 이 한 편인가’만으로는 어떤 안건을 여는지 알기 어려웠다. 새 지면에서는 안건명과 선정 이유를 함께 적었다. 상세에 두 번 나오던 같은 원문은 발행처와 문서 종류를 적은 본문 링크 한 번으로 줄였다. 본문 링크에는 밑줄을, 이동 버튼에는 형태와 키보드 초점 표시를 썼다. [GOV.UK 링크](https://design-system.service.gov.uk/styles/links/), [USWDS 링크](https://designsystem.digital.gov/components/link/), [W3C H30](https://www.w3.org/WAI/WCAG22/Techniques/html/H30), [W3C G91](https://www.w3.org/WAI/WCAG22/Techniques/general/G91).
- 긴 목록의 상세를 본 뒤 맨 위로 돌아오면 같은 제목을 다시 찾아야 한다. Baymard가 관찰한 목록 왕복과 GOV.UK의 복귀 지침을 AIGO의 날짜, 필터와 읽던 안건에 적용했다. 상세 주소를 바로 열었을 때는 갈 수 있는 날짜 목록을 링크에 적었다. [Baymard 목록 왕복 관찰](https://baymard.com/research-articles/return-same-place), [GOV.UK 뒤로 가기](https://design-system.service.gov.uk/components/back-link/).

## 브라우저에서 확인한 동작

390px와 1440px에서 관심 안건 17건 중 같은 행을 눌렀다. 돌아왔을 때 스크롤은 각각 1,613px와 958px로 같았고 키보드 초점도 그 제목에 있었다. 상세 주소만 새로 연 탭에서는 12월 8일 또는 12월 11일의 안건 목록으로 이동했다. 보관 원문 37건의 주소를 전부 대조했고, 선정 원문 한 건에서 연 설명 영상은 38.125초로 재생됐다. HTML에서 보이는 수집 기록은 그날 남은 영수증이다. 운영 환경의 오전 9시 실행은 미확인이다.

## 사용한 도구

OpenAI ImageGen으로 첫 지면, 근거 읽기, 편집 장면의 구도를 잡았다. 후가공에서 글자와 인용을 다시 조판하고 교실 삽화를 SVG로 그렸다. Figma에서 생성 원안과 정리한 화면을 배치하고 전환을 연결했다. HTML, CSS, JavaScript로 브라우저에서 열 수 있는 시안을 만들었다.

## 코랩 준비

[트랙 A 코랩 사전작성본](코랩_사전작성_트랙A.md). 실제 세션에서 서로의 산출물을 설명하고 작업 방법을 비교한 뒤 `코랩세션리포트.md`를 완성한다. 조원의 접속 확인과 세션 토론란은 비어 있다.

## 출처와 참고

- [국가인공지능전략위원회 제23차 교육 및 인재 분과 회의록](https://www.aikorea.go.kr/operation/meeting_sub_view.html?num=1171): 교육부의 보고와 위원회의 권고를 구분했다.
- [과기정통부 AI 연구동료 경진대회 공고](https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=3188083): 12월 11일 지면의 선정 근거와 38초 영상의 출처다.
- [Figma Pattern Library](https://www.figma.com/blog/figma-pattern-library/), [Joey Banks의 변수 설계](https://www.joeyabanks.me/posts/how-i-think-about-starting-with-variables), [ProPublica 뉴스 앱 설계 원칙](https://www.propublica.org/nerds/design-principles-for-news-apps-graphics): 화면 간 공통 동선과 본문 위계 참고.
- [Mosaic Selection](https://idl.uw.edu/mosaic/api/core/selection.html), [Code Hike Focus](https://codehike.org/docs/code/focus), [Generative Omnimatte](https://gen-omnimatte.github.io/), [Anthropic HTML 효과 사례](https://github.com/anthropics/html-effectiveness): 같은 기사의 근거와 장면 연결, 선택한 문장 강조, 파일 하나로 열 수 있는 시연 방식 참고.
