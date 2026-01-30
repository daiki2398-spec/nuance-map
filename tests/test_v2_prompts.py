from nqis.generator import generate_draft
from nqis.scoring import evaluate_fertility
from unittest.mock import patch, MagicMock

@patch("nqis.generator.get_model")
def test_generator_prompt_v2(mock_get_model):
    # Setup mock
    mock_response = MagicMock()
    mock_response.text = "Mock Draft"
    mock_model = MagicMock()
    mock_model.generate_content.return_value = mock_response
    mock_get_model.return_value = mock_model
    
    # Run
    generate_draft("Test Article Content", metadata={"title": "Test Title"})
    
    # Verify Prompt
    args, _ = mock_model.generate_content.call_args
    prompt_sent = args[0]
    
    # Check for V2 Sections
    assert "## (A) 今日の素材 (Today's Material)" in prompt_sent
    assert "## (B) 問い (The Question)" in prompt_sent
    assert "## (C) 暗黙の前提 (Hidden Assumptions)" in prompt_sent
    assert "## (D) 論点の骨格 (Structure of Argument)" in prompt_sent
    assert "## (E) 調べるべきこと (Required Investigation)" in prompt_sent
    assert "## (F) 明日の自分に効く一文 (Insight for Tomorrow)" in prompt_sent
    
    # Check that old sections are GONE
    assert "## (G)" not in prompt_sent
    assert "## (H)" not in prompt_sent
    assert "## (I)" not in prompt_sent

@patch("nqis.scoring.model_getter")
def test_scoring_prompt_v2(mock_get_model):
    # Setup mock
    mock_response = MagicMock()
    mock_response.text = '{"total_score": 50}'
    mock_model = MagicMock()
    mock_model.generate_content.return_value = mock_response
    # Mock generation_config usage
    mock_get_model.return_value = mock_model
    
    # Run
    evaluate_fertility("Test Article")
    
    # Verify Prompt
    args, kwargs = mock_model.generate_content.call_args
    prompt_sent = args[0]
    
    # Check for V2 Criteria Text
    assert "Freedom vs Safety" in prompt_sent
    assert "laws, systems, or operations" in prompt_sent
    assert "State vs Individual" in prompt_sent
    assert "information scarcity or unpredictability" in prompt_sent
    assert "daily behavior or decision-making" in prompt_sent
