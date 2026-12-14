# AIGO

하루에 한 편을 영상과 기사로 먼저 읽고, 그날 받은 공개 원문을 이어 봅니다. 영상과 기사는 같은 원문을 다룹니다.

## 발표 화면

- [AIGO 오늘의 지면](https://imyesung.github.io/codyssey-ai-native/4-A/index.html). 데스크톱과 태블릿은 왼쪽 영상, 오른쪽 본문입니다. 모바일에서는 제목 다음에 영상과 본문이 이어집니다.
- [12월 13일 지면](https://imyesung.github.io/codyssey-ai-native/4-A/index.html?day=2026-12-13). 일요일에 받은 원문 77건을 보존하고, 동지 팥티 기사와 영상을 14일에 붙였습니다.
- [운영 화면 기기별 보기](https://imyesung.github.io/codyssey-ai-native/4-A/figma/%EC%9A%B4%EC%98%81%ED%99%94%EB%A9%B4.html). 같은 배포 화면을 데스크톱 1440px, 태블릿 768px, 모바일 390px에서 확인합니다.
- [세 기기 클릭 안내](figma/클릭안내.md). DDP 기사 제목을 눌러 본문을 열고, 읽던 검색 결과로 돌아가는 화면입니다. Figma 원본의 클릭 연결은 배포 화면과 구분해 두었습니다.
- [Figma 4-A 발표: 12월 14일 운영 화면과 시연](https://www.figma.com/design/mRYUQgN4Liu4z5LTu5FhnZ/AIGO?node-id=213-2). 초대 전용입니다. 위쪽에 실제 데스크톱, 태블릿, 모바일 화면을 놓고, 아래에 시안의 클릭과 목록 복귀를 모았습니다. 배포 지면은 위의 AIGO 링크에서 열 수 있습니다.

## 파일 위치

- `ui/`: 모바일 운영 화면 3장입니다. [12월 14일 첫 지면 시안](ui/화면1_메인.png), [보관 원문 목록](ui/화면2_목록.png), [DDP 본문](ui/화면3_상세.png) 순서입니다.
- `figma/`: [클릭 안내](figma/클릭안내.md), Figma 연결 캡처, 운영 화면 비교와 캡처가 들어 있습니다. Figma 연결 캡처에는 제작 당시의 시안이 보입니다.
- [작업 로그](작업로그.md): 이미지 생성 프롬프트, 후가공과 화면 전환을 바꾼 이유입니다.
- [코랩 세션 리포트](코랩세션리포트.md): 조원과 나눈 질문과 작업 비교입니다. 공개본은 이름과 조를 가렸습니다.

`index.html`은 오늘 지면, `안건읽기.html`은 보관 지면과 상세를 여는 파일입니다. `today.json`은 오늘의 기사와 수집 기록입니다. `editions/`에 날짜별 기록, `media/`에 같은 날의 영상, 표지, 자막을 둡니다. 발표할 때는 이 파일들을 각각 열 필요 없이 위의 지면 링크를 사용합니다.

이미지 생성에는 OpenAI ImageGen, 화면 편집과 연결에는 Figma, 웹 변환에는 ChatGPT를 사용했습니다.

## 원문과 화면 설계 참고

- 원문: [동지 팥티 보도자료](https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=3188088), [국가인공지능전략위원회 회의록](https://www.aikorea.go.kr/operation/meeting_sub_view.html?num=1171).
- 링크와 복귀: [미국 정부 디자인 시스템](https://designsystem.digital.gov/components/link/), [W3C H30](https://www.w3.org/WAI/WCAG22/Techniques/html/H30), [W3C G91](https://www.w3.org/WAI/WCAG22/Techniques/general/G91), [영국 정부 디자인 시스템](https://design-system.service.gov.uk/components/back-link/).
