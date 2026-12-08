# 4-B AI 정책 뉴스 수집함

과학기술정보통신부의 정책 발표와 국가인공지능전략위원회의 회의 소식을 한곳에서 읽을 수 있도록 RSS를 매일 수집합니다.

**[Grist에서 기사 보기](https://ai-policy-news-grist.limyesung.chatgpt.site/)**

- **Grist 열람본**　12월 8일 저장한 시민토론회 기사와 한국어 요약 2줄을 로그인 없이 확인할 수 있습니다.
- **운영 Grist**　Node-RED가 새로 수집하는 기사는 로컬 운영표에 저장합니다.

## 코랩에서 열 자료

- [workflow-diagram.png](assets/workflow-diagram.png)　# 워크플로우 구조
- [workflow-guide.md](docs/workflow-guide.md)　# 단계별 설명과 기사 선택 기준
- [grist-results.png](assets/grist-results.png)　# Grist에 저장한 시민토론회 기사
- [rss-briefing.html](docs/rss-briefing.html)　GitHub에서 **Download raw file**로 내려받아 **데이터 파이프라인** 재생

## 수집 기준

- **예약**　Node-RED가 매일 서울 시각 오전 9시에 과기정통부 보도자료 RSS를 읽습니다. [발행처 구독 안내](https://www.msit.go.kr/contents/cont.do?sCode=user&mPid=147&mId=173) / [공식 RSS](https://www.msit.go.kr/user/rss/rss.do?bbsSeqNo=94)
- **회의록**　위원회의 공개 회의 자료는 개인 수집기가 발행하는 RSS로 추가 구독합니다. [위원회 회의록](https://www.aikorea.go.kr/operation/meeting_sub.html)
- **주제**　다른 기관의 AI 행사와 구분하기 위해 제목, 출처, 본문에서 위원회 이름과 안건 키워드를 함께 찾습니다.
- **안건 키워드**　회의, 분과, 간담회, 태스크포스(TF), 전담반, 포럼, 토론회, 협의회, 의결
- **선정**　요약 근거로 쓸 본문 80자 이상, 원문 링크, 발행일이 있는 후보 중 아직 저장하지 않은 최신 기사 1건을 고릅니다.
- **요약**　llama.cpp에서 실행하는 Qwen3-4B-Instruct-2507이 원문에 나온 주체와 안건을 한국어 3줄 이내로 정리합니다.
- **저장**　Grist를 사용하면 API가 쓴 행을 브라우저에서 읽고 같은 표를 파일 하나로 옮길 수 있습니다. [Grist 원본 파일](node-red/news.grist)

## 실행 결과

- 2026년 12월 8일 수동 실행에서 공식 RSS 50건과 개인 RSS 46건을 수신했습니다.
- 시민토론회 보도자료 1건을 골라 모델 호출 1회로 요약 2줄을 저장했습니다. [기사 원문](https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=3188039)
- 보도자료 발행일은 **12월 2일**, 행사 예정일은 **12월 3일**이며, 원문이 제공하지 않은 발행 시각은 비워 뒀습니다.
- 오전 9시 예약은 별도 시험에서 시계를 9시 직전으로 맞춰 자동 시작을 확인했습니다. [실행 기록](responses/run-evidence.json)

## 중복과 오류 처리

- **새 기사 없음**　빈 목록이거나 원문 링크가 모두 Grist에 있으면 모델 호출 없이 종료합니다.
- **일시 오류**　실패한 단계만 최대 2회 재시도해 일시적인 연결 끊김을 처리합니다.
- **피드 오류**　피드 하나가 응답하지 않아도 다른 피드에서 받은 기사는 처리합니다.
- **권한 오류**　같은 요청을 반복해도 해결되지 않으므로 실행 기록에 원인을 남기고 중단합니다.
- **저장 오류**　이미 받은 요약을 보관해 저장만 재시도합니다.

## 직접 실행

- [setup.md](node-red/setup.md)　Grist와 모델을 켠 뒤 Node-RED 편집기에서 **지금 수집** 선택
- [workflow.json](workflow.json)　기존 Node-RED 편집기로 워크플로 가져오기

코랩 후 조원과 비교한 내용을 `코랩세션리포트.md`로 작성합니다.
최종 제출 시 과제에서 지정한 새 GitHub 저장소에 산출물과 리포트를 올립니다.
