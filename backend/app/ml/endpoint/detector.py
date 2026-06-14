"""Titration endpoint detection module with configurable rules."""

from dataclasses import dataclass

from app.domain.schemas import EndpointStatus, ENDPOINT_STATUS_LABELS


@dataclass
class EndpointRules:
    endpoint_ph_min: float = 6.8
    endpoint_ph_max: float = 7.2
    approaching_ph_min: float = 6.0
    approaching_ph_max: float = 8.0
    over_titrated_ph: float = 8.5
    under_titrated_ph: float = 5.5

    @classmethod
    def from_config(cls, config) -> "EndpointRules":
        if config is None:
            return cls()
        return cls(
            endpoint_ph_min=config.endpointPhMin,
            endpoint_ph_max=config.endpointPhMax,
            approaching_ph_min=config.approachingPhMin,
            approaching_ph_max=config.approachingPhMax,
            over_titrated_ph=config.overTitratedPh,
            under_titrated_ph=config.underTitratedPh,
        )


class EndpointDetector:
    """Detect titration phase and endpoint status from predicted pH."""

    def __init__(self, rules: EndpointRules | None = None):
        self.rules = rules or EndpointRules()

    def detect(self, predicted_ph: float, previous_ph: float | None = None) -> EndpointStatus:
        r = self.rules

        if predicted_ph >= r.over_titrated_ph:
            return EndpointStatus.OVER_TITRATED

        if r.endpoint_ph_min <= predicted_ph <= r.endpoint_ph_max:
            return EndpointStatus.ENDPOINT_REACHED

        if r.approaching_ph_min <= predicted_ph <= r.approaching_ph_max:
            if previous_ph is not None:
                delta = abs(predicted_ph - previous_ph)
                if delta > 0.3:
                    return EndpointStatus.APPROACHING_ENDPOINT
            return EndpointStatus.APPROACHING_ENDPOINT

        if predicted_ph < r.under_titrated_ph:
            return EndpointStatus.NOT_STARTED

        if predicted_ph > r.endpoint_ph_max and predicted_ph < r.over_titrated_ph:
            return EndpointStatus.APPROACHING_ENDPOINT

        return EndpointStatus.NOT_STARTED

    def to_label(self, status: EndpointStatus) -> str:
        return ENDPOINT_STATUS_LABELS.get(status, status.value)

    def compute_confidence(self, predicted_ph: float, status: EndpointStatus) -> float:
        """Estimate confidence based on distance to endpoint range."""
        r = self.rules
        if status == EndpointStatus.ENDPOINT_REACHED:
            center = (r.endpoint_ph_min + r.endpoint_ph_max) / 2
            distance = abs(predicted_ph - center)
            return min(99.9, max(70.0, 100.0 - distance * 20))
        if status == EndpointStatus.APPROACHING_ENDPOINT:
            return min(90.0, max(60.0, 85.0 - abs(predicted_ph - 7.0) * 5))
        if status == EndpointStatus.OVER_TITRATED:
            return min(95.0, max(75.0, 90.0 - (predicted_ph - r.over_titrated_ph) * 3))
        return max(50.0, min(80.0, 70.0 - abs(predicted_ph - 4.0) * 2))
