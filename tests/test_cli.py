from leadreply.cli import build_prompt


def test_prompt_contains_customer_message():
    prompt = build_prompt("Do you deliver?", "professional")
    assert "Do you deliver?" in prompt
    assert "Suggested reply:" in prompt


def test_tone_is_applied():
    prompt = build_prompt("Hello", "friendly")
    assert "ton chaleureux" in prompt


def test_prompt_prevents_fake_actions():
    prompt = build_prompt("Where is my order?", "professional")
    assert "Never claim that you can check" in prompt
    assert "Never claim to have access" in prompt


def test_prompt_prevents_fake_signatures():
    prompt = build_prompt("Hello", "professional")
    assert "Never use fake signatures" in prompt