# AIGO 안건 읽기

https://imyesung.github.io/codyssey-ai-native/4-A/

서울 날짜를 기준으로 수집한 RSS와 안건을 보여 줍니다. 발행할 안건을 고른 날에는 대표 안건 한 건과 제작한 영상을 지면에 붙입니다. 오늘 지면을 준비하는 동안에는 **보관 지면**에서 앞서 만든 안건과 영상을 열 수 있습니다.

## 수집표

- **새로 받은 원문**은 보관 기록에서 오늘 처음 등장한 주소입니다.
- **오늘 날짜 원문**은 게시일이나 회의일이 오늘인 자료입니다. 전날 받은 회의 자료도 오늘 회의라면 여기에 들어갑니다.
- **고유 원문**은 두 피드에서 겹친 주소를 한 번씩만 남긴 목록입니다.

두 피드를 모두 받고 전날 기록과 대조할 수 있을 때 첫 두 수치가 나옵니다. 한쪽만 받으면 그쪽 자료부터 열 수 있습니다. 서울 자정이 지나 새 날짜의 기록이 도착하기 전에는 **수집 대기 중**이 표시됩니다.

이 폴더의 HTML은 [수집 기록](today.json)을 읽습니다. 피드를 읽고 새 날짜의 파일을 만드는 작업은 별도입니다.

## 날짜별 기록

| 날짜 | 확인할 자료 |
| --- | --- |
| 2026년 12월 13일 | 과기정통부 RSS 50건과 공개 출처 두 곳에서 갱신한 테스트용 개인 RSS 48건 중 21건이 겹쳤습니다. 고유 원문 77건은 전날에도 받은 주소입니다. 이날이 게시일이나 회의일인 자료는 0건이었습니다. |
| 2026년 12월 12일 | [DDP 관람 안내](https://imyesung.github.io/codyssey-ai-native/4-A/안건읽기.html#story)에서 주간 전시의 현장 등록과 쿠킹 배틀의 사전 신청을 비교할 수 있습니다. |
| 2026년 12월 11일 | [안건 목록](https://imyesung.github.io/codyssey-ai-native/4-A/안건읽기.html#list/2026-12-11)에서 검토한 37건을 열고 **관심 안건** 17건으로 좁혀 보세요. [ASK 2027 참가 안내](https://imyesung.github.io/codyssey-ai-native/4-A/안건읽기.html#article/2026-12-11/3188083)와 [38초 영상](https://imyesung.github.io/codyssey-ai-native/4-A/안건읽기.html#watch/2026-12-11/3188083)은 두 부문의 제출 서류를 비교합니다. |

12월 11일에 받은 고유 원문은 75건입니다. AIGO가 RSS에서 위원회 이름을 찾는 기준을 적용해 4건을 골랐습니다. 읽어 온 범위에서 같은 표현을 찾지 못한 과기정통부 자료 33건도 함께 검토했습니다.

[보관 지면 내려받기](안건읽기.html?raw=1)를 누른 뒤 파일을 브라우저에서 열면 12월 12일 지면부터 볼 수 있습니다.

## 4-A 화면 설계

- [작업 로그](작업로그.md)에 OpenAI ImageGen에 입력한 프롬프트와 원문에 맞춰 고친 내용을 남겼습니다.
- [수정 전 화면](수정전/)과 [완성 화면 네 장](ui/)에서 표지, 목록, 회의록의 근거, 편집 장면을 비교할 수 있습니다.
- [Figma 시안](figma/)과 [모바일 화면 네 장](figma-ux/)은 디자인 과정의 기록입니다.
- [클릭 위치 안내](figma/04_화면흐름_Hotspot.png)는 Figma 편집기에서 실제 클릭 영역과 파란 연결선을 한 화면에 캡처한 것입니다.
  1. 첫 화면에서 **12월 11일 안건 37건 살펴보기**를 누르면 목록이 열립니다.
  2. 첫 기사에서 **안건 읽기 →** 버튼을 누르면 ASK 2027 상세가 열립니다.

## 원문과 화면 설계 참고

- [전국민 AI 페스티벌 보도자료](https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=3188085), [행사 관람 안내](https://festival.ailearn4all.kr/festival/2026_aifestival/faq/), [쿠킹 배틀 안내](https://festival.ailearn4all.kr/festival/2026_aifestival/battle/), [접수 마감 기록](https://event-us.kr/aifestival/event/140597)
- [국립과천과학관 동지 팥티 보도자료](https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=3188088)
- [국가인공지능전략위원회 제23차 교육 및 인재 분과 회의록](https://www.aikorea.go.kr/operation/meeting_sub_view.html?num=1171)
- [과기정통부 AI 연구동료 경진대회 보도자료](https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=3188083), [연구계획서 접수 안내](https://aifactory.space/ko/competitions/9332), [사전제안서 접수 안내](https://aifactory.space/ko/competitions/9333)
- [GOV.UK 링크 문구](https://design-system.service.gov.uk/styles/links/), [W3C 링크의 목적](https://www.w3.org/WAI/WCAG22/Techniques/html/H30), [Baymard 목록 복귀 관찰](https://baymard.com/research-articles/return-same-place), [GOV.UK 이전 화면으로 이동](https://design-system.service.gov.uk/components/back-link/)
- [Figma Pattern Library](https://www.figma.com/blog/figma-pattern-library/), [Joey Banks의 변수 설계](https://www.joeyabanks.me/posts/how-i-think-about-starting-with-variables), [ProPublica 뉴스 앱 설계 원칙](https://www.propublica.org/nerds/design-principles-for-news-apps-graphics): 화면 간 공통 동선과 본문 위계 참고.
- [Mosaic Selection](https://idl.uw.edu/mosaic/api/core/selection.html), [Code Hike Focus](https://codehike.org/docs/code/focus), [Generative Omnimatte](https://gen-omnimatte.github.io/), [Anthropic HTML 효과 사례](https://github.com/anthropics/html-effectiveness): 같은 기사의 근거와 장면 연결, 선택한 문장 강조, 파일 하나로 열 수 있는 시연 방식 참고.
