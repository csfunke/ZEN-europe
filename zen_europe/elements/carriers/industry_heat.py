from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from zen_creator.model import Model

from zen_creator import AssumptionInformation
from zen_creator.elements import Carrier
from zen_creator.utils.attribute import Attribute


class IndustryHeat(Carrier):
    """Heat carrier dedicated to industrial conversion processes."""

    name: str = "industry_heat"

    def __init__(self, model: Model, power_unit: str = "MW"):
        super().__init__(model=model, power_unit=power_unit)

    def _set_demand(self) -> Attribute:
        """Return zero exogenous demand for industrial heat."""
        return self.demand.set_data(
            default_value=0,
            unit="GW",
            source=AssumptionInformation(
                description="Industrial heat has no exogenous demand."
            ),
        )

    def _set_availability_import(self) -> Attribute:
        """Prevent industrial heat from being imported."""
        return Attribute(
            "availability_import",
            default_value=0,
            element=self,
            unit="GW",
        )
