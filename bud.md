# 버드용 원고 허브 안내 (고정 주소)

이 페이지는 네이버 블로그 원고를 임시저장할 때 읽는 공개 원고 허브입니다.
매일 오후 새 글이 올라오면 아래 **고정 주소**의 내용이 최신 글로 바뀝니다.

## 고정 주소

- 최신 원고 (마크다운): https://seungj.github.io/big-drafts/latest.md
- 최신 원고 (JSON): https://seungj.github.io/big-drafts/latest.json
- 날짜별 글 목록: https://seungj.github.io/big-drafts/posts.json
- 전체 원고 화면: https://seungj.github.io/big-drafts/
- 날짜별 원고: https://seungj.github.io/big-drafts/posts/<YYYY-MM-DD>/draft.md
  (이미지·표는 같은 폴더의 `NN-*-web.png`, `table-NN.png`)

## 버드가 할 일

1. `latest.json` 또는 `latest.md`를 읽습니다. (특정 날짜는 `posts.json`에서 골라 그 날짜의 `post.json`·`draft.md`를 읽습니다.)
2. `title`을 띄어쓰기까지 그대로 블로그 제목에 넣습니다.
3. `body_markdown`을 말투·내용 수정 없이 그대로 옮깁니다.
   - `[ ... ]` 소제목은 한 줄 띄우고 굵게(볼드) 또는 소제목 스타일로 구분
   - 문단 사이는 빈 줄로 넉넉히 띄우기
   - `**굵게**` 표시된 문장은 볼드체로
   - `✔`, `▪`, `→`, `※` 특수문자는 그대로 유지
   - Q&A 섹션, 외부 URL 링크는 추가하지 않기
4. 사진은 `images[]`의 `url`에서 받아, 본문의 `[이미지 NN: ...]` 표시 자리에 넣고 바로 아래에 "AI 생성 연출 이미지" 캡션을 붙입니다. (최대 3장)
5. 표는 `tables[]`의 `url` 이미지를 본문의 표 자리에 넣습니다. 에디터 표로 직접 만들 수 있으면 `tables[]`의 `title`·`headers`·`rows`와 같은 내용으로 만들어도 됩니다. (최대 3장)
6. **임시저장만** 하고 절대 발행하지 않습니다. 끝나면 "임시저장 완료"라고만 알립니다.

`latest.json`의 `writing_guidelines`에 같은 지침이 구조화되어 있습니다.
