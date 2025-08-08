from dataclasses import dataclass

@dataclass
class Task:
    name: str
    hours_required: float
    hours_logged: float = 0.0

    @property
    def is_completed(self) -> bool:
        return self.hours_logged == self.hours_required
