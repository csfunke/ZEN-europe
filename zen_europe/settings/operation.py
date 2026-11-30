from typing import ClassVar

from zen_creator.utils.settings import SettingsCategory


class OperationSettings(SettingsCategory):
    """Settings controlling technology operation."""

    name: ClassVar[str] = "operation"

    use_seasonal_nuclear_max_load: bool = True
    use_nodal_nuclear_max_load: bool = True
    use_nuclear_min_full_load_hours: bool = False
