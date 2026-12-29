import sys

import httpx
import pytest

import tubeulator
from tubeulator.generated.StopPoint import Identifier, Object


def test_identifier_parse():
    """This was a problem case due to the key and the model class name matching."""
    dto = tubeulator.generated.Journey.Identifier
    data = {"crowding": {"passengerFlows": [], "trainLoadings": []}}
    dto.model_validate(data)


def test_to_pandas_modes():
    pd = pytest.importorskip("pandas")
    response = httpx.Response(
        200,
        json=[
            {"modeName": "bus", "isTflService": True},
            {"modeName": "walking", "isTflService": False},
        ],
    )
    modes = tubeulator.fetch.stop_point.meta_modes.parse(response)
    frame = tubeulator.to_pandas(iter(modes))
    assert isinstance(frame, pd.DataFrame)
    assert list(frame.columns) == [
        "IsTflService",
        "IsFarePaying",
        "IsScheduledService",
        "ModeName",
    ]
    assert frame["ModeName"].tolist() == ["bus", "walking"]
    assert frame["IsTflService"].tolist() == [True, False]


def test_to_pandas_single_nested_response():
    pytest.importorskip("pandas")
    dto = Identifier.model_validate(
        {"crowding": {"passengerFlows": [{"value": 7}]}},
    )
    frame = tubeulator.to_pandas(dto)
    assert len(frame) == 1
    assert frame.at[0, "Crowding"] == {
        "PassengerFlows": [{"TimeSlice": None, "Value": 7}],
        "TrainLoadings": [],
    }


def test_to_pandas_empty():
    pytest.importorskip("pandas")
    assert tubeulator.to_pandas([]).empty


def test_to_pandas_models_without_fields():
    pytest.importorskip("pandas")
    assert tubeulator.to_pandas([Object(), Object()]).shape == (2, 0)


def test_to_pandas_missing_dependency(monkeypatch):
    monkeypatch.setitem(sys.modules, "pandas", None)
    with pytest.raises(ImportError, match="pip install pandas"):
        tubeulator.to_pandas([])
