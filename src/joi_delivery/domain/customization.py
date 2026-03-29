from dataclasses import dataclass


@dataclass
class Customization:
    """Represents a customization option for a product (e.g., spice level, size, extras)"""
    option_name: str
    option_value: str
    additional_cost: float = 0.0

    def to_json(self):
        return {
            "option_name": self.option_name,
            "option_value": self.option_value,
            "additional_cost": self.additional_cost,
        }
