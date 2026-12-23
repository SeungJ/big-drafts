# big-drafts

네이버 블로그 공개용 원고와 AI 연출 이미지·표 이미지를 모아 두는 공개 저장소입니다.
GitHub Pages로 그대로 서비스되는 정적 사이트이며, 로그인 없이 브라우저나 AI 에이전트가
고정 URL로 최신 원고를 읽을 수 있습니다.

## 고정 주소

| 용도 | 주소 |
| --- | --- |
| 사람이 보는 화면 (원고 뷰어) | https://seungj.github.io/big-drafts/ |
| 최신 원고 (마크다운) | https://seungj.github.io/big-drafts/latest.md |
| 최신 원고 (JSON) | https://seungj.github.io/big-drafts/latest.json |
| 날짜별 글 목록 | https://seungj.github.io/big-drafts/posts.json |
| 에이전트용 안내 | https://seungj.github.io/big-drafts/bud.md |

## 구조

```
index.html              원고 뷰어 (최신 글 기본 표시, 날짜별 목록, 이미지·표 미리보기, 본문 복사)
latest.md               최신 글 원문 (마크다운, 이미지 경로는 절대 URL)
latest.json             최신 글 구조화 데이터 (제목·날짜·본문·이미지/표 절대 URL·작성 지침 요약)
posts.json              날짜별 글 목록
bud.md                  에이전트가 읽을 고정 안내문
posts/<YYYY-MM-DD>/
  draft.md              원고 (이미지 경로는 절대 URL)
  post.json             그 날짜의 구조화 데이터
  tables.json           표 원본 데이터 (있으면)
  NN-*-web.png          웹용 AI 연출 이미지
  table-NN.png          표 이미지 (가로 1000px PNG)
scripts/build.py        import·인덱스 재생성 스크립트
```

## 새 원고 추가하기

`posts/<날짜>/`에 원고 폴더의 `draft.md`, `tables.json`, `*-web.png`와
표 이미지 폴더의 `table-*.png`만 복사하면 됩니다. 개인정보·내부 메모·비공개 대화는 넣지 않습니다.

```bash
# 1) 새 원고 가져오기 + 인덱스 갱신
python3 scripts/build.py import 2026-12-24 /path/to/draft-folder /path/to/table-assets-folder

# 2) (원고를 고쳐 넣은 경우) 인덱스만 다시 만들기
python3 scripts/build.py

# 3) 배포 (Pages가 gh-pages 브랜치를 바라보므로 두 브랜치 모두 올립니다)
git add -A && git commit -m "posts: 2026-12-24" && git push origin main && git push origin main:gh-pages
```

`build.py`는 ① `draft.md`의 상대 이미지 경로를 GitHub Pages 절대 URL로 바꾸고
② 각 `posts/<날짜>/post.json`, 루트 `posts.json`, `latest.json`, `latest.md`를 다시 만듭니다.
GitHub Pages는 `gh-pages` 브랜치 루트(`/`)에서 배포됩니다(`main`과 같은 내용이고, `main`을 푸시한 뒤 `main:gh-pages`로 한 번 더 올리면 됩니다). 보통 푸시 후 1분 안에 반영됩니다.

## 공개 범위

이 저장소에는 블로그에 공개할 원고와 연출 이미지·표 이미지만 들어갑니다.
이메일, 전화번호, 로그인 아이디, 주소, 내부 메모·대화 내용은 넣지 않습니다.
