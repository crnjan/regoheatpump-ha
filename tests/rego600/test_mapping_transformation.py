import datetime

import pytest

from custom_components.regoheatpump.rego600.last_error import LastError
from custom_components.regoheatpump.rego600.regoerror import RegoError
from custom_components.regoheatpump.rego600.transformations import Transformations
from custom_components.regoheatpump.rego600.transformations.mapping_transformation import (
    MappingTransformation,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [(1, 33.3), (2, 66.7), (4, 100.0)],
)
def test_to_value_maps_known_codes(raw, expected):
    assert Transformations.ADDHEAT_MAX_POWER.to_value(raw) == expected


@pytest.mark.parametrize("raw", [0, 3, 5, 8, -1])
def test_to_value_unknown_code_is_none(raw):
    assert Transformations.ADDHEAT_MAX_POWER.to_value(raw) is None


def test_to_value_none_should_return_none():
    transformation = MappingTransformation({1: 50.0})
    assert transformation.to_value(None) is None


def test_to_value_should_fail_with_last_error():
    with pytest.raises(RegoError):
        Transformations.ADDHEAT_MAX_POWER.to_value(
            LastError(code=1, timestamp=datetime.datetime(2010, 1, 1))
        )


def test_from_value_is_not_supported():
    with pytest.raises(RegoError):
        Transformations.ADDHEAT_MAX_POWER.from_value(66.7)
