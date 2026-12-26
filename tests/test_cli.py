from leadreply.cli import build_prompt

def test_prompt_contains_customer_message():
    prompt = build_prompt("Do you deliver?", "professional")
    assert "Do you deliver?" in prompt
    assert "Suggested reply:" in prompt

def test_tone_is_applied():
    prompt = build_prompt("Hello", "friendly")
    assert "friendly tone" in prompt
