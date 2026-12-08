"""Shared transformation instances."""

from .bcd_transformation import BcdTransformation
from .identity_transformation import IdentityTransformation
from .mapping_transformation import MappingTransformation
from .numeric_transformation import NumericTransformation


class Transformations:
    """Namespace for shared transformations."""

    IDENTITY = IdentityTransformation()
    BCD = BcdTransformation()
    NUMERIC_ONE_TENTH = NumericTransformation(multiplier=0.1)
    NUMERIC_UNSCALED = NumericTransformation(multiplier=1)
    # Allowed additional heat power is a bitmap: 1 = 1/3, 2 = 2/3, 4 = 3/3
    # of the installed power, in percent. Other codes decode to None.
    ADDHEAT_MAX_POWER = MappingTransformation({1: 33.3, 2: 66.7, 4: 100.0})
