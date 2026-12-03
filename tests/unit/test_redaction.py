# SPDX-License-Identifier: Apache-2.0
from lodestone.observe import scrub


def test_chunk_sizes_not_redacted() -> None:
    payload = scrub(
        {
            "target_tokens": 400,
            "chars_per_token": 4,
            "api_key_env": "LODESTONE_API_KEY",
        }
    )
    assert payload["target_tokens"] == 400
    assert payload["chars_per_token"] == 4
    assert payload["api_key_env"] == "[REDACTED]"
