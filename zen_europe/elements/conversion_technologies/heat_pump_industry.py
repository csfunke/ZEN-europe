from __future__ import annotations

from typing import TYPE_CHECKING, cast

import pandas as pd

from zen_europe.datasets.dataset_collections.technology_cost_database import (
    TechnologyCostDatabase,
)
from zen_europe.datasets.datasets.carrier.when2heat import When2Heat
from zen_europe.datasets.datasets.technology.technology_diffusion_mannhardt import (
    TechnologyDiffusionMannhardt,
)

if TYPE_CHECKING:
    from zen_creator.model import Model

from zen_creator import (
    AssumptionInformation,
    Attribute,
    ConversionTechnology,
    SourceInformation,
)


class HeatPumpIndustry(ConversionTechnology):
    """Heat pump supplying heat to industrial conversion processes."""

    name: str = "heat_pump_industry"

    def __init__(self, model: Model, power_unit: str = "MW"):
        super().__init__(model=model, power_unit=power_unit)

    def _set_reference_carrier(self) -> Attribute:
        """Set industrial heat as the reference carrier."""
        return Attribute(
            name="reference_carrier", default_value=["industry_heat"], element=self
        )

    def _set_input_carrier(self) -> Attribute:
        """Set electricity as the input carrier."""
        return Attribute(
            name="input_carrier", default_value=["electricity"], element=self
        )

    def _set_output_carrier(self) -> Attribute:
        """Set industrial heat as the output carrier."""
        return Attribute(
            name="output_carrier", default_value=["industry_heat"], element=self
        )

    def _set_lifetime(self) -> Attribute:
        """Use the standard heat pump's technical lifetime."""
        tech_db = TechnologyCostDatabase(
            settings=self.settings, source_path=self.source_path
        )
        return tech_db.get_lifetime(self, proxy_element_name="heat_pump")

    def _set_conversion_factor(self) -> Attribute:
        """Use the standard heat pump's coefficient of performance."""
        when2heat_dataset = When2Heat(
            settings=self.settings, source_path=self.source_path
        )
        cop_data = when2heat_dataset.get_COP()
        cop = cast(pd.DataFrame, cop_data.xs("floor", level=1, axis=1))
        cop.index.name = "time"
        conversion_factor = [
            {"electricity": {"default_value": 1 / cop.mean().mean(), "unit": "GW/GW"}}
        ]
        source = SourceInformation(
            description=(
                "The conversion factor of industrial heat pumps is based on data "
                "from When2Heat. We assume the same floor heat pump COP as the "
                "standard heat pump."
            ),
            metadata=when2heat_dataset.metadata,
        )
        return self.conversion_factor.set_data(
            default_value=conversion_factor,
            df=1 / cop,
            source=source,
        )

    def _set_construction_time(self) -> Attribute:
        """Set the construction time of industrial heat pumps."""
        if not self.settings.investment.use_construction_times:
            return self.construction_time
        return self.construction_time.set_data(
            default_value=0,
            source=AssumptionInformation(
                description=(
                    "The construction time of industrial heat pumps is assumed to be "
                    "0 years, matching the standard heat pump."
                )
            ),
        )

    def _set_capex_specific_conversion(self) -> Attribute:
        """Use the standard heat pump's specific investment cost."""
        tech_db = TechnologyCostDatabase(
            settings=self.settings, source_path=self.source_path
        )
        return tech_db.get_capex_specific_conversion(
            self, proxy_element_name="heat_pump"
        )

    def _set_opex_specific_fixed(self) -> Attribute:
        """Use the standard heat pump's fixed operational cost."""
        tech_db = TechnologyCostDatabase(
            settings=self.settings, source_path=self.source_path
        )
        return tech_db.get_opex_specific_fixed(self, proxy_element_name="heat_pump")

    def _set_opex_specific_variable(self) -> Attribute:
        """Use the standard heat pump's variable operational cost."""
        tech_db = TechnologyCostDatabase(
            settings=self.settings, source_path=self.source_path
        )
        return tech_db.get_opex_specific_variable(self, proxy_element_name="heat_pump")

    def _set_capacity_existing(self) -> Attribute:
        """Set existing industrial heat pump capacity to zero."""
        return self.capacity_existing.set_data(
            default_value=0,
            df=None,
            source=AssumptionInformation(
                description="We do not consider existing industrial heat pumps."
            ),
        )

    def _set_max_load(self) -> Attribute:
        """Keep industrial heat pump operation unrestricted."""
        return self.max_load

    def _set_max_diffusion_rate(self) -> Attribute:
        """Set the standard heat pump's maximum diffusion rate."""
        if not self.settings.investment.use_diffusion_rates:
            return self.max_diffusion_rate
        diffusion_rates = TechnologyDiffusionMannhardt(source_path=self.source_path)
        return diffusion_rates.get_max_diffusion_rate(self)
