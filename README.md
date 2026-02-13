# claude-review-bot

PR을 올리면 Claude가 자동으로 코드 리뷰 코멘트를 달아주는 GitHub Actions 봇.

## Quick Start

### 1. 이 레포를 fork하거나 파일을 복사

레포 전체를 fork하거나, 아래 파일들을 프로젝트에 복사:

```
.github/
├── workflows/
│   └── claude-review.yml
└── scripts/
    ├── config.py
    ├── review.py
    └── test_review.py
```

### 2. GitHub Secret 설정

`Settings` → `Secrets and variables` → `Actions` → `New repository secret`:

| Secret | 설명 |
|--------|------|
| `ANTHROPIC_API_KEY` | [Anthropic Console](https://console.anthropic.com/)에서 발급 |

> `GITHUB_TOKEN`은 GitHub Actions가 자동으로 제공하므로 별도 설정 불필요.

### 3. PR 올리기

PR을 열면 자동으로 Claude가 리뷰 코멘트를 달아줍니다.

## Configuration

`.github/scripts/config.py`에서 모든 설정을 변경할 수 있습니다:

```python
# Claude 모델
MODEL = "claude-opus-4-6"

# 리뷰 언어
LANGUAGE = "English"

# diff 최대 길이 (초과 시 잘림)
MAX_DIFF_LENGTH = 200_000

# Claude 응답 최대 토큰
MAX_TOKENS = 4096

# GitHub API 타임아웃 (초)
POST_COMMENT_TIMEOUT = 30
```

### 모델 옵션

| Model | 특징 |
|-------|------|
| `claude-opus-4-6` | 가장 정확한 리뷰. 비용 높음 |
| `claude-sonnet-4-5-20250929` | 속도와 품질 밸런스. 추천 |
| `claude-haiku-4-5-20251001` | 빠르고 저렴. 간단한 리뷰에 적합 |

### 언어 옵션

`LANGUAGE`에 원하는 언어를 적으면 됩니다:

```python
LANGUAGE = "Korean"    # 한국어
LANGUAGE = "English"   # English
LANGUAGE = "Japanese"  # 日本語
```

## How It Works

1. PR이 열리면 GitHub Actions가 트리거됨
2. base 브랜치와의 diff를 추출
3. diff를 Claude API에 보내서 리뷰 요청
4. 리뷰 결과를 PR 코멘트로 작성

리뷰 기준:
- 코드 품질 (타입 안정성, 에러 처리, 성능)
- 유지보수성 (네이밍, 중복 제거)
- 테스트 커버리지
- 보안 이슈 (XSS, API 키 노출 등)

## License

MIT
