from __future__ import annotations

from functools import cached_property
from typing import TYPE_CHECKING

import pandas as pd
from zen_creator import Attribute, MetaData, Scenario, SourceInformation
from zen_creator.datasets.datasets.dataset import Dataset
from zen_creator.elements import TransportTechnology

from zen_europe.datasets.dataset_collections.edges import Edges
from zen_europe.utils.constants import Constants
from zen_europe.utils.utils import convert_country_names

if TYPE_CHECKING:
    from pathlib import Path


class TYNDP2024HydrogenInfrastructure(Dataset[pd.DataFrame]):
    """Cross-border hydrogen infrastructure in ENTSOG's TYNDP 2024.

    Annex C2 reports cumulative directional cross-border capacity for three
    infrastructure levels and the years 2030, 2040, and 2050. The
    Less-Advanced level is the broadest project envelope and is used here to
    represent the full documented 2040 backbone. Annex A is retained alongside
    Annex C2 and exposed through :attr:`projects` for project provenance.
    """

    name = "tyndp_2024_hydrogen_infrastructure"

    PROJECTS_FILE = "TYNDP 2024 Annex A - List of projects.xlsx"
    CAPACITIES_FILE = "TYNDP 2024 Annex C2 - Hydrogen Infrastructure Capacities.xlsx"
    PROJECTS_SHEET = "H2T"
    CAPACITIES_SHEET = "Annex C2_Cross-border"
    INFRASTRUCTURE_LEVEL = "Less-Advanced"
    CAPACITY_YEAR = 2040
    CONSTRUCTION_YEAR = 2040

    def __init__(self, source_path: Path | str | None = None):
        super().__init__(source_path=source_path)

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="TYNDP 2024 Annexes A and C2",
            author=["ENTSOG"],
            publication="Ten-Year Network Development Plan 2024",
            publication_year=2026,
            url="https://tyndp2024.entsog.eu/downloads/",
            note=(
                "Final TYNDP 2024 release published in March 2026. Capacities "
                "are promoter-reported plans and do not imply that projects "
                "have reached a final investment decision."
            ),
        )

    def _set_path(self) -> Path | None:
        if self.source_path is None:
            raise ValueError("source_path must be set to load the dataset.")
        return (
            self.source_path
            / "03-technology"
            / "capacity_existing"
            / "transport"
            / "tyndp_2024"
        )

    @cached_property
    def projects(self) -> pd.DataFrame:
        """Hydrogen transmission projects reported in TYNDP 2024 Annex A."""
        projects = pd.read_excel(
            self.path / self.PROJECTS_FILE,
            sheet_name=self.PROJECTS_SHEET,
            header=1,
        )
        columns = {
            "Code": "project_code",
            "Project Name": "project_name",
            "Promoter": "promoter",
            "Maturity Status": "maturity_status",
            "New/Repurposed": "new_or_repurposed",
            "Section Name": "section_name",
            "Commissioning Year": "commissioning_year",
        }
        return projects[list(columns)].rename(columns=columns).dropna(how="all")

    def _set_data(self) -> pd.DataFrame:
        """Load the broadest documented cross-border capacities for 2040."""
        capacities = pd.read_excel(
            self.path / self.CAPACITIES_FILE,
            sheet_name=self.CAPACITIES_SHEET,
        )
        country_columns = ["From Country", "To Country"]
        capacities[country_columns] = capacities[country_columns].ffill()
        capacities = capacities[
            capacities["LEVEL"].astype(str).str.strip() == self.INFRASTRUCTURE_LEVEL
        ].copy()
        capacities["capacity_gwh_per_day"] = pd.to_numeric(
            capacities[self.CAPACITY_YEAR], errors="coerce"
        )

        # Annex C2 uses the spelling "Luxemburg", while the shared country-name
        # converter follows the English spelling "Luxembourg".
        capacities[country_columns] = capacities[country_columns].replace(
            {"Luxemburg": "Luxembourg"}
        )
        capacities["node_from"] = convert_country_names(capacities["From Country"])
        capacities["node_to"] = convert_country_names(capacities["To Country"])
        capacities = capacities[
            capacities["node_from"].notna()
            & capacities["node_to"].notna()
            & (capacities["node_from"] != capacities["node_to"])
            & (capacities["capacity_gwh_per_day"] > 0)
        ].copy()
        capacities["edge"] = capacities["node_from"] + "-" + capacities["node_to"]
        duplicate_edges = capacities.loc[capacities["edge"].duplicated(), "edge"]
        if not duplicate_edges.empty:
            raise ValueError(
                "TYNDP 2024 Annex C2 contains duplicate Less-Advanced 2040 "
                f"capacity rows for edges: {sorted(duplicate_edges.unique())}."
            )
        return capacities[
            [
                "edge",
                "node_from",
                "node_to",
                "capacity_gwh_per_day",
                "From Country",
                "To Country",
            ]
        ].sort_values("edge")

    def get_capacity_existing_pipeline(
        self,
        element: TransportTechnology,
        scenario_names: tuple[str, ...],
    ) -> Attribute:
        """Add the documented 2040 backbone to the selected scenarios.

        Args:
            element: Hydrogen pipeline receiving the scenario capacity.
            scenario_names: Scenario names in which the backbone is available.

        Returns:
            The configured ``capacity_existing`` attribute.
        """
        attr = element.capacity_existing
        set_edges = element.model.energy_system.set_edges.df
        if set_edges is None:
            raise ValueError(
                "The hydrogen-pipeline capacity cannot be defined because the "
                "energy system defines no edges."
            )

        capacity = self.data[self.data["edge"].isin(set_edges.index)].copy()
        # excluded_offshore = pd.Index([], dtype=object)
        # if not element.settings.investment.allow_offshore_chemical_pipelines:
        #     offshore_edges = Edges(self.source_path).get_edges_offshore(
        #         element, element.model.config.system.set_nodes
        #     )
        #     excluded_offshore = pd.Index(
        #         capacity.loc[capacity["edge"].isin(offshore_edges), "edge"].unique()
        #     )
        #     capacity = capacity[~capacity["edge"].isin(offshore_edges)]

        backbone = (
            capacity.set_index("edge")["capacity_gwh_per_day"] / Constants.HOURS_PER_DAY
        )
        backbone.index = pd.MultiIndex.from_arrays(
            [backbone.index, [self.CONSTRUCTION_YEAR] * len(backbone)],
            names=["edge", "year_construction"],
        )
        backbone.name = "capacity_existing"

        attr.set_data(
            default_value=0,
            unit="GW",
            source=SourceInformation(
                description=(
                    "The cheap-hydrogen scenarios make the full documented "
                    "TYNDP 2024 Less-Advanced cross-border hydrogen "
                    "infrastructure level available in 2040. Annex C2 reports "
                    "cumulative directional capacities in GWh/day; they are "
                    "converted to GW and assigned to the 2040 construction "
                    "vintage. Country pairs outside the model, zero or missing "
                    "capacities. The data represents "
                    "planned infrastructure, not capacity existing today."
                ),
                metadata=self.metadata,
            ),
        )
        attr.add_scenarios(
            [
                Scenario(name, df=backbone, suffix="backbone_2040")
                for name in scenario_names
            ]
        )
        return attr
