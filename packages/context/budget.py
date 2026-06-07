from dataclasses import dataclass


@dataclass(frozen=True)
class ContextBudgetManager:
    token_ceiling: int

    def assert_within_budget(self, estimated_tokens: int) -> None:
        if estimated_tokens > self.token_ceiling:
            raise ValueError(
                f"context budget exceeded: {estimated_tokens} > {self.token_ceiling}"
            )
