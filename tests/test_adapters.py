from adapters import get_adapter
from adapters.deepseek_adapter import DeepSeekAdapter
from adapters.glm5_adapter import GLM5Adapter
from adapters.openai_adapter import OpenAIAdapter
from adapters.qwen3_adapter import Qwen3Adapter


def test_openai_direct_json():
    adapter = OpenAIAdapter()
    result = adapter.normalize('{"score": 85, "verdict": "adoptar"}')
    assert result["score"] == 85
    assert result["verdict"] == "adoptar"


def test_openai_fenced_json():
    adapter = OpenAIAdapter()
    result = adapter.normalize('```json\n{"score": 78, "verdict": "adaptar"}\n```')
    assert result["score"] == 78


def test_openai_json_with_prose():
    adapter = OpenAIAdapter()
    result = adapter.normalize('Aquí está el resultado:\n{"score": 60, "verdict": "adaptar"}\nGracias.')
    assert result["score"] == 60


def test_qwen_removes_thinking():
    adapter = Qwen3Adapter()
    raw = '<thinking>Análisis profundo</thinking>\n{"score": 72, "verdict": "adoptar"}'
    result = adapter.normalize(raw)
    assert result["score"] == 72
    assert result["verdict"] == "adoptar"


def test_deepseek_removes_thinking():
    adapter = DeepSeekAdapter()
    raw = '<thinking>razonamiento interno</thinking>\n{"score": 81, "verdict": "adaptar"}'
    result = adapter.normalize(raw)
    assert result["score"] == 81
    assert result["verdict"] == "adaptar"


def test_glm_prefix_and_fence():
    adapter = GLM5Adapter()
    raw = 'GLM: ```json\n{"score": 55, "verdict": "adaptar"}\n```'
    result = adapter.normalize(raw)
    assert result["score"] == 55


def test_heuristic_fallback():
    adapter = OpenAIAdapter()
    result = adapter.normalize("Mi recomendación es adoptar con score: 33 porque encaja bien")
    assert result["heuristic"] is True
    assert result["verdict"] == "adoptar"
    assert result["score"] == 33


def test_get_adapter_by_family():
    adapter = get_adapter("deepseek-v4.1-flash-free")
    assert isinstance(adapter, DeepSeekAdapter)
    assert adapter.model_name == "deepseek-v4.1-flash-free"


def test_empty_response():
    assert OpenAIAdapter().normalize("") == {}
