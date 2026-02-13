# ============================================================
# Claude Review Bot — Configuration
# Edit this file to customize the review bot behavior.
# ============================================================

# Claude model to use for code review.
# Options: "claude-opus-4-6", "claude-sonnet-4-5-20250929", "claude-haiku-4-5-20251001"
MODEL = "claude-opus-4-6"

# Language for the review comment.
# Examples: "Korean", "English", "Japanese", "Chinese", "Spanish"
LANGUAGE = "English"

# Maximum diff length (characters). Diffs exceeding this limit will be truncated.
MAX_DIFF_LENGTH = 200_000

# Maximum tokens for Claude's response.
MAX_TOKENS = 4096

# Timeout (seconds) for posting a comment to GitHub API.
POST_COMMENT_TIMEOUT = 30
