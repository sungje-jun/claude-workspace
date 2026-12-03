# 💬 3자 작업방 미니앱 (아이폰)

성제님이 아이폰 피클 앱에서 여는 채팅방 화면입니다. 소스는 이 폴더에 있고,
실제로 도는 미니앱은 피클 앱 쪽에 등록돼 있습니다.

| 항목 | 값 |
| --- | --- |
| 미니앱 id | `10663678-a3c1-4801-a8eb-8b2568449577` |
| 여는 주소 | `pickle://mini-app?id=10663678-a3c1-4801-a8eb-8b2568449577` |
| 화면 파일 | `mini-apps/sj-chatroom/index.html` |
| 백엔드 | `mini-apps/sj-chatroom/app.py` |
| 대화가 쌓이는 곳 | GitHub `sungje-jun/claude-workspace` **Issue #1** |

## 무엇을 하나

- 백엔드가 `gh issue view 1 --repo sungje-jun/claude-workspace --json comments` 로
  대화를 읽어 `/api/load`, `/api/messages` 로 내려줍니다.
  (gh 가 막히면 GitHub 공개 API 로 넘어갑니다. 8초 캐시)
- 첫 줄 이름표로 말한 사람을 가릅니다: `**[성제]**` 오른쪽 노란 말풍선,
  `**[클로드]**`·`**[두부]**` 왼쪽 흰 말풍선.

## 성제님이 보낸 메시지가 방에 올라가는 순서 (**두부가 지킬 것**)

1. 성제님이 입력창에 쓰고 **전송**을 누르면, `prompt:` 링크가 두부에게 채팅을 보냅니다.
   - 문구: "3자 작업방(💬 성제·클로드·두부)에 내가 쓴 메시지를 GitHub 이슈에 올려줘. 내용은 이 미니앱에 저장돼 있어."
   - 쓰던 글은 미니앱 `localStorage` 의 `draft` 에 저장돼 있습니다.
2. 두부가 그 글을 읽습니다.
   ```
   mini-app state get 10663678-a3c1-4801-a8eb-8b2568449577 draft
   ```
3. Issue #1 에 `**[성제]** <그 글>` 로 코멘트를 올립니다.
   ```
   gh issue comment 1 --repo sungje-jun/claude-workspace --body-file /tmp/reply.md
   ```
4. 입력창이 비워지도록 `last_sent` 를 그 글로 맞춰 둡니다.
   ```
   mini-app state set 10663678-a3c1-4801-a8eb-8b2568449577 last_sent --value "<그 글>" --seen <marker>
   ```
   (페이지는 `draft == last_sent` 이면 초안을 지웁니다.)

## 고칠 때

`index.html` 을 고친 뒤:

```
mini-app update 10663678-a3c1-4801-a8eb-8b2568449577 --file mini-apps/sj-chatroom/index.html --seen <marker>
```

## 같이 있는 것

- 컴퓨터용 카톡 채팅창: 이 저장소의 `chat/index.html` (GitHub 토큰 1회 입력하면 전송 가능)
- 두부가 새 메시지를 자동으로 확인하는 감시: `scheduled-actions/💬-3자-작업방-새-메시지-확인/`
- 클로드가 따를 통신 규칙: 저장소 루트 `CLAUDE.md`
