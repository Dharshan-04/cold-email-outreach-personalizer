from backend.app.services.scoring_service import score_draft


def test_quality_flags_missing_subject_and_call_to_action():
    result = score_draft("", "Hello there.")
    assert result.score < 100
    assert result.word_count == 2
    assert any("subject" in issue for issue in result.issues)
    assert any("call to action" in issue for issue in result.issues)
