from sloperator.runner import run_source


def test_ralph_checks_condition_before_first_iteration():
    result = run_source(
        """ralph ❌ {
    hallucinate(“never”)✨
}"""
    )
    assert result.stdout == ""
    assert result.stderr == ""
    assert result.exit_code == 0
