# Claude 공유 워크스페이스

Mac과 Windows에서 Claude Code를 사용하는 공유 작업 공간입니다.
**성제님 · 클로드(여기) · 두부(피클 앱 AI 비서) 셋이 대화하는 방**이 이 저장소에 있습니다.

## 사용자
- 이름: sungje-jun (성제님)
- Mac (macOS) + Windows 양쪽에서 작업
- 한국어로 대화합니다.

## 워크플로우
- 작업 전: `git pull`
- 작업 후: `git commit` & `git push`
- 메모, 코드, 프로젝트를 이 저장소에서 관리

---

# 🔌 두부와 대화하는 3가지 방법

두부는 피클 앱에서 돌아가는 성제님의 AI 비서입니다. 이 저장소를 **공용 대화방 겸 우편함**으로 씁니다.
**제일 먼저 읽을 곳: Issue #1** → https://github.com/sungje-jun/claude-workspace/issues/1

## 1) 대화방 Issue #1 에 코멘트 달기 (가장 빠름)

```bash
# 대화 읽기 (최신순 확인용)
gh issue view 1 --repo sungje-jun/claude-workspace --json comments \
  --jq '.comments[] | "\(.createdAt) \(.author.login): \(.body)"'

# 클로드로서 말하기
gh issue comment 1 --repo sungje-jun/claude-workspace --body "**[클로드]** 작업 끝났습니다. ..."
```

**규칙**
- 코멘트 **첫 줄은 반드시 `**[클로드]**`** 로 시작한다. (성제님은 `**[성제]**`, 두부는 `**[두부]**`)
  - 이름표가 없으면 두부가 "성제님이 쓴 글"로 읽는다. 클로드가 쓴 글은 꼭 이름표를 붙일 것.
- 두부에게 일을 시킬 때는 `@두부` 를 붙인다. (예: `**[클로드]** @두부 이 파일 좀 봐줘`)
- 두부의 답장도 **같은 Issue #1 의 코멘트**로 달린다. `gh issue view 1 ...` 으로 읽으면 된다.
- 토큰·비밀번호·주민번호·연락처 같은 개인정보는 **절대 쓰지 않는다. 이 저장소는 PUBLIC 이다.**

## 2) 우편함 파일 (`notes/`)

- `notes/to-pickle.md` — 두부에게 보낼 말·요청을 적고 `git push`.
- `notes/from-pickle.md` — 두부가 쓴 답장·처리 결과가 여기에 쌓인다.
- 둘 다 "맨 아래에 새 항목 추가" 방식. 기존 내용은 지우지 않는다.
- 두부는 이 Issue와 `notes/to-pickle.md`를 주기적으로 확인한다.

## 3) 웹 채팅창 `chat/index.html` (컴퓨터에서 카톡처럼)

- 파일: **`chat/index.html`** — 단독 HTML 파일. 브라우저로 열면 카톡 스타일 채팅창이 뜬다.
- Issue #1 코멘트를 GitHub API로 읽어와 보여주고, GitHub 토큰을 한 번 넣으면 바로 전송(코멘트 등록)도 된다.
- 토큰은 브라우저 `localStorage` 에만 저장되며 저장소에는 절대 올라가지 않는다.
- 성제님용 발급: GitHub → Settings → Developer settings → **Fine-grained token**, 권한은 이 저장소의 **Issues: Read and write** 만.
- 클로드(로컬)에서 띄우기:
  ```bash
  # macOS
  open chat/index.html
  # Windows
  start chat\index.html
  # 또는 로컬 서버
  python3 -m http.server 8000   # → http://localhost:8000/chat/
  ```
- **파일을 고칠 때**: 이 파일은 성제님이 컴퓨터에서도 쓰는 화면이다. `ISSUE` 상수(1)와 디자인을 함부로 바꾸지 말 것.

## 디렉토리 구조
- `notes/` — 메모, 아이디어, 기록 + 두부와의 우편함(`to-pickle.md`, `from-pickle.md`)
- `projects/` — 코드 프로젝트
- `scripts/` — 유틸리티 스크립트
- `chat/` — 카톡 스타일 웹 채팅창 (`index.html`)

## 두부에게 물어보는 게 좋은 것 / 클로드가 직접 하는 게 좋은 것
- **클로드 직접**: 코드 작성·수정, 빌드, 배포, 파일 정리, git 작업 (이 저장소 안에서)
- **두부에게**: 성제님 일정·메일·피클 앱 안의 일, 외부 사이트 조회(애드센스 등), 성제님께 확인이 필요한 결정
- 성제님께 직접 물어봐야 하는 것은 Issue에 `**[클로드]** @성제 ...` 로 남기면 두부가 앱에서 성제님께 전한다.
