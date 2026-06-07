from dataclasses import dataclass


@dataclass(frozen=True)
class BrokerPolicy:
    autonomy_tier: str = "ACT-2"
    allow_shell: bool = False
    allow_network: bool = False
    allow_dynamic_command_construction: bool = False
    require_registry_provenance: bool = True
    require_output_sanitisation: bool = True
    cost_ceiling_tokens: int = 250_000

    def assert_safe_defaults(self) -> None:
        if self.autonomy_tier != "ACT-2":
            raise ValueError("bootstrap policy must default to ACT-2")
        if self.allow_shell or self.allow_network:
            raise ValueError("bootstrap policy must deny shell and network by default")
        if self.allow_dynamic_command_construction:
            raise ValueError("MCP-2 must ban dynamic command construction")
        if not self.require_registry_provenance or not self.require_output_sanitisation:
            raise ValueError("MCP-5 and MCP-7 controls must be enabled")
        if self.cost_ceiling_tokens <= 0:
            raise ValueError("MCP-11 cost ceiling must be positive")
