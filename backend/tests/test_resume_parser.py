import pytest

from interview.resume_parser import extract_text
from interview.exceptions import InterviewError


def test_extract_plain_text():
    text = extract_text("resume.txt", "text/plain", b"Java developer with Spring Boot experience")
    assert "Spring Boot" in text


def test_reject_empty_text():
    with pytest.raises(InterviewError):
        extract_text("resume.txt", "text/plain", b"")


def test_reject_unsupported_type():
    with pytest.raises(InterviewError):
        extract_text("resume.png", "image/png", b"not-an-upload")
