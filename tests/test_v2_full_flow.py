from nqis.generator import generate_draft
from unittest.mock import patch, MagicMock

@patch("nqis.generator.get_model")
def test_generator_full_v2_flow(mock_get_model):
    # Setup mock
    mock_response = MagicMock()
    mock_response.text = "Mock Draft Content"
    mock_model = MagicMock()
    mock_model.generate_content.return_value = mock_response
    mock_get_model.return_value = mock_model
    
    # Run with full metadata
    metadata = {
        "title": "A Serious Event",
        "source": "Reuters",
        "url": "http://example.com/news"
    }
    generate_draft("Article Body", metadata)
    
    # Verify Prompt content
    args, _ = mock_model.generate_content.call_args
    prompt_sent = args[0]
    
    # Check Metadata Injection
    assert "Title: A Serious Event" in prompt_sent
    assert "Source: Reuters" in prompt_sent
    assert "URL: http://example.com/news" in prompt_sent
    
    # Check Sections (Sampling)
    assert "## (D) 論点の骨格 (Structure of Argument)" in prompt_sent
    assert "| Stakeholder | Gain | Loss |" in prompt_sent
