from unittest.mock import patch, MagicMock
from src.llm.model_provider import get_llm


def test_get_llm_returns_instance():
    with patch("src.llm.model_provider.HuggingFaceEndpoint") as mock_endpoint, \
         patch("src.llm.model_provider.ChatHuggingFace") as mock_chat:

        mock_chat.return_value = MagicMock()
        llm = get_llm()

        assert llm is not None
        mock_endpoint.assert_called_once()
        mock_chat.assert_called_once()


def test_get_llm_is_cached():
    with patch("src.llm.model_provider.HuggingFaceEndpoint"), \
         patch("src.llm.model_provider.ChatHuggingFace") as mock_chat:

        mock_chat.return_value = MagicMock()

        # clear cache first
        get_llm.cache_clear()

        llm1 = get_llm()
        llm2 = get_llm()

        assert llm1 is llm2                  # same object returned
        assert mock_chat.call_count == 1     # only instantiated once


def test_get_llm_uses_correct_model():
    with patch("src.llm.model_provider.HuggingFaceEndpoint") as mock_endpoint, \
         patch("src.llm.model_provider.ChatHuggingFace"):

        get_llm.cache_clear()
        get_llm()

        call_kwargs = mock_endpoint.call_args.kwargs
        assert call_kwargs["repo_id"] == "Qwen/Qwen2.5-Coder-7B-Instruct"