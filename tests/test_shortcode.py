import pytest

from app.shortcode import (
    ALPHABET,
    generate_code,
    is_reserved_alias,
    is_valid_alias,
)


def test_generate_code_has_requested_length():
    code = generate_code(7)
    assert len(code) == 7


def test_generate_code_uses_base62_alphabet():
    code = generate_code(40)
    assert set(code).issubset(set(ALPHABET))


def test_generate_code_is_practically_unique():
    codes = {generate_code(8) for _ in range(1000)}
    # Collisions across 1000 eight-char base62 codes are astronomically unlikely.
    assert len(codes) == 1000


def test_generate_code_rejects_non_positive_length():
    with pytest.raises(ValueError):
        generate_code(0)


@pytest.mark.parametrize("alias", ["abc", "My-Link_1", "a" * 32])
def test_valid_aliases_accepted(alias):
    assert is_valid_alias(alias)


@pytest.mark.parametrize("alias", ["", "has space", "with/slash", "a" * 33, "emoji😀"])
def test_invalid_aliases_rejected(alias):
    assert not is_valid_alias(alias)


@pytest.mark.parametrize("alias", ["api", "health", "docs", "DOCS", "openapi.json"])
def test_reserved_aliases_detected(alias):
    assert is_reserved_alias(alias)
