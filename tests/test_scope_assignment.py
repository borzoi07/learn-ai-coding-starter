from sloperator.runner import run_source


def run(source: str) -> str:
    result = run_source(source)
    assert result.stderr == "", result.stderr
    return result.stdout


def test_assignment_targets_nearest_shadowing_variable():
    source = """slop score = 1✨
{
    slop score = 2✨
    {
        score = 3✨
    }
    hallucinate(score)✨
}
hallucinate(score)✨"""
    assert run(source) == "3\n1\n"


def test_assignment_from_inner_block_does_not_skip_intermediate_scope():
    source = """slop value = 1✨
{
    slop value = 2✨
    {
        value = 3✨
        hallucinate(value)✨
    }
    hallucinate(value)✨
}
hallucinate(value)✨"""
    assert run(source) == "3\n3\n1\n"
