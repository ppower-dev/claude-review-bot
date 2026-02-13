import os
import subprocess
import anthropic
import requests
import config

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
PR_NUMBER = os.environ.get("PR_NUMBER")
REPO = os.environ.get("REPO")
BASE_REF = os.environ.get("BASE_REF")


def validate_env():
    missing = [k for k, v in {
        "ANTHROPIC_API_KEY": ANTHROPIC_API_KEY,
        "GITHUB_TOKEN": GITHUB_TOKEN,
        "PR_NUMBER": PR_NUMBER,
        "REPO": REPO,
        "BASE_REF": BASE_REF,
    }.items() if not v]
    if missing:
        raise EnvironmentError(f"Missing required env vars: {', '.join(missing)}")


def get_diff():
    result = subprocess.run(
        ["git", "diff", f"origin/{BASE_REF}...HEAD"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"git diff failed: {result.stderr}")
    return result.stdout


def run_review(diff: str) -> str:
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    truncated = len(diff) > config.MAX_DIFF_LENGTH
    if truncated:
        diff = diff[:config.MAX_DIFF_LENGTH]

    truncation_notice = (
        "\n\n> ⚠️ The diff was too large — only a partial review was performed."
        if truncated else ""
    )

    try:
        message = client.messages.create(
            model=config.MODEL,
            max_tokens=config.MAX_TOKENS,
            messages=[
                {
                    "role": "user",
                    "content": f"""Please review the following PR diff.

Diff:
```
{diff}
```

Review criteria:
1. Code quality (type safety, error handling, performance)
2. Maintainability (naming, comments, duplication)
3. Test coverage
4. Security issues (XSS, API key exposure, etc.)

Output format:
- Verdict: APPROVE / REQUEST CHANGES / COMMENT
- Separate positive aspects from areas needing improvement
- Tag improvements by severity (High / Medium / Low)
  - Don't force all severity levels — if everything is minor, mark them all as Low
- If there are no issues, just say it looks good. Don't invent problems
- Write in {config.LANGUAGE}. Keep technical terms in English
- Be concise and direct (results only, no intermediate reasoning)
""",
                }
            ],
        )
    except anthropic.APIError as e:
        raise RuntimeError(f"Anthropic API error: {e}") from e

    return message.content[0].text + truncation_notice


def post_comment(body: str):
    url = f"https://api.github.com/repos/{REPO}/issues/{PR_NUMBER}/comments"
    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
    }
    response = requests.post(
        url, headers=headers, json={"body": body},
        timeout=config.POST_COMMENT_TIMEOUT,
    )
    response.raise_for_status()


def main():
    validate_env()

    diff = get_diff()
    if not diff.strip():
        print("No changes found, skipping review")
        return

    review = run_review(diff)
    post_comment(f"## 🤖 Code Review\n\n{review}")
    print("Review comment posted successfully")


if __name__ == "__main__":
    main()
