import os
import pytest
from unittest.mock import patch, MagicMock

os.environ.setdefault("ANTHROPIC_API_KEY", "test-key")
os.environ.setdefault("GITHUB_TOKEN", "test-token")
os.environ.setdefault("PR_NUMBER", "1")
os.environ.setdefault("REPO", "owner/repo")
os.environ.setdefault("BASE_REF", "main")

import config
import review


# --- config defaults ---

def test_config_has_required_fields():
    """config.py has all required settings with valid defaults."""
    assert isinstance(config.MODEL, str)
    assert isinstance(config.LANGUAGE, str)
    assert isinstance(config.MAX_DIFF_LENGTH, int)
    assert isinstance(config.MAX_TOKENS, int)
    assert isinstance(config.POST_COMMENT_TIMEOUT, int)


# --- get_diff() ---

def test_get_diff_returns_stdout_on_success():
    """Returns stdout on successful git diff."""
    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_result.stdout = "diff --git a/foo.py b/foo.py\n"

    with patch("subprocess.run", return_value=mock_result):
        result = review.get_diff()

    assert result == "diff --git a/foo.py b/foo.py\n"


def test_get_diff_raises_on_failure():
    """Raises RuntimeError when git diff fails."""
    mock_result = MagicMock()
    mock_result.returncode = 1
    mock_result.stderr = "fatal: not a git repository"

    with patch("subprocess.run", return_value=mock_result):
        with pytest.raises(RuntimeError, match="git diff failed"):
            review.get_diff()


# --- post_comment() ---

def test_post_comment_calls_github_api():
    """post_comment calls the correct GitHub API endpoint."""
    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()

    with patch("requests.post", return_value=mock_response) as mock_post:
        review.post_comment("test comment")

    mock_post.assert_called_once()
    call_kwargs = mock_post.call_args
    assert "owner/repo" in call_kwargs[0][0]
    assert call_kwargs[1]["timeout"] == config.POST_COMMENT_TIMEOUT
    mock_response.raise_for_status.assert_called_once()


def test_post_comment_raises_on_http_error():
    """Propagates exceptions from GitHub API errors."""
    mock_response = MagicMock()
    mock_response.raise_for_status.side_effect = Exception("403 Forbidden")

    with patch("requests.post", return_value=mock_response):
        with pytest.raises(Exception, match="403 Forbidden"):
            review.post_comment("test")


# --- run_review() truncation ---

def test_run_review_truncates_large_diff():
    """Truncates diff exceeding MAX_DIFF_LENGTH and appends warning."""
    large_diff = "x" * (config.MAX_DIFF_LENGTH + 1)

    mock_message = MagicMock()
    mock_message.content = [MagicMock(text="APPROVE")]
    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_message

    with patch("anthropic.Anthropic", return_value=mock_client):
        result = review.run_review(large_diff)

    assert "too large" in result
    call_content = mock_client.messages.create.call_args[1]["messages"][0]["content"]
    assert len(call_content) < len(large_diff) + 1000


def test_run_review_uses_config_model():
    """Uses the model specified in config."""
    mock_message = MagicMock()
    mock_message.content = [MagicMock(text="APPROVE")]
    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_message

    with patch("anthropic.Anthropic", return_value=mock_client):
        review.run_review("diff content")

    call_kwargs = mock_client.messages.create.call_args[1]
    assert call_kwargs["model"] == config.MODEL
    assert call_kwargs["max_tokens"] == config.MAX_TOKENS
