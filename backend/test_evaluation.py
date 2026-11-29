import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from evaluation import CASES, DIMENSIONS, Case, parse_json, evaluate


class FakeResponse:
    def raise_for_status(self):
        return None
    def json(self):
        import json
        return {"choices":[{"message":{"content":json.dumps({
            "scores":{name:8 for name in DIMENSIONS},
            "criteria":[{"criterion":"ok","pass":True,"evidence":"evidencia"} for _ in range(2)],
            "critical_failure":False,"summary":"correcto"
        })}}]}


class FakeClient:
    def post(self,*args,**kwargs):
        return FakeResponse()


def test_benchmark_covers_ten_distinct_capabilities():
    assert len(CASES)==10
    assert len({case.name for case in CASES})==10
    assert all(case.prompt and case.criteria for case in CASES)


def test_benchmark_dimensions_are_complete():
    assert set(DIMENSIONS)=={
        "comprehension","reasoning","instruction_following","honesty","context","clarity"
    }


def test_json_parser_extracts_object_from_wrapped_text():
    parsed=parse_json('Resultado: {"score": 7}')
    assert parsed["score"]==7


def test_json_parser_rejects_missing_object():
    import pytest
    with pytest.raises(ValueError):
        parse_json("No hay datos estructurados.")


def test_evaluator_checks_every_expected_criterion():
    case=Case("test","pregunta",("criterio uno","criterio dos"))
    result=evaluate(FakeClient(),case,"respuesta de prueba")
    assert result["average"]==8
    assert result["criteria_passed"]==2
    assert result["criteria_total"]==2
    assert result["critical_failure"] is False
