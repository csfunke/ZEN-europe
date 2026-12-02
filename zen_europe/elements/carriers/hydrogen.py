from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from zen_creator.model import Model

from zen_creator import MetaData, Scenario, SourceInformation
from zen_creator.elements import Carrier
from zen_creator.utils.attribute import Attribute

from zen_europe.datasets.datasets.financial.ECB import ECBInflation
from zen_europe.reg4fuels import (
    CHEAP_H2_SCENARIOS,
    EXPENSIVE_H2_SCENARIOS,
    select_reg4fuels_scenarios,
)


class Hydrogen(Carrier):
    """Hydrogen carrier class.

    This class implements the specific behavior for the hydrogen carrier.
    """

    name: str = "hydrogen"

    def __init__(self, model: Model, power_unit: str = "MW"):
        super().__init__(model=model, power_unit=power_unit)

    # ----Example of optional methods for overriding default attributes ------

    def _set_availability_import(self) -> Attribute:
        """
        Return the import availability of hydrogen.

        """
        availability = (
            np.inf if self.settings.availability.allow_hydrogen_imports else 0
        )
        return Attribute(
            "availability_import",
            default_value=availability,
            element=self,
            unit=self.power_unit,
        )

    def _set_price_import(self) -> Attribute:
        """Set the hydrogen-import reference price and sensitivities."""
        if not self.settings.availability.allow_hydrogen_imports:
            return self.price_import

        inflation = ECBInflation(source_path=self.source_path).get_inflation_rate(
            base_year=2020,
            target_year=self.settings.time.price_year,
        )
        low_price = 73.8 * inflation
        high_price = 164.4 * inflation
        reference_price = (low_price + high_price) / 2

        scenarios = None
        if (
            self.settings.scenario.sensitivity_reg4fuels
            or self.settings.scenario.sensitivity_reg4fuels_expensive
        ):
            scenarios = [
                *[
                    Scenario(name, default_op=low_price / reference_price)
                    for name in select_reg4fuels_scenarios(
                        self.settings.scenario, CHEAP_H2_SCENARIOS
                    )
                ],
                *[
                    Scenario(name, default_op=high_price / reference_price)
                    for name in select_reg4fuels_scenarios(
                        self.settings.scenario, EXPENSIVE_H2_SCENARIOS
                    )
                ],
            ]
        return self.price_import.set_data(
            default_value=reference_price,
            unit="Euro/MWh",
            source=SourceInformation(
                description=(
                    "The Reg4Fuels low and high hydrogen import prices are taken "
                    "from Neumann et al. (2025) and rebased from 2020 to "
                    f"{self.settings.time.price_year} Euro using ECB HICP "
                    "inflation. The reference price is their arithmetic mean."
                ),
                metadata=MetaData(
                    name="neumann_green_energy_steel_imports",
                    title=(
                        "Green energy and steel imports reduce Europe's net-zero "
                        "infrastructure needs"
                    ),
                    author=["Fabian Neumann", "Johannes Hampp", "Tom Brown"],
                    publication="Nature Communications",
                    publication_year=2025,
                    url="https://doi.org/10.1038/s41467-025-60652-1",
                    doi="10.1038/s41467-025-60652-1",
                    note="Volume 16, issue 1.",
                ),
            ),
            scenarios=scenarios,
        )
