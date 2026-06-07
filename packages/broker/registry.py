from dataclasses import dataclass
from hashlib import sha256


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    schema: str
    schema_hash: str


def schema_hash(schema: str) -> str:
    return sha256(schema.encode()).hexdigest()


def load_tool_definition(name: str, schema: str, expected_hash: str) -> ToolDefinition:
    actual = schema_hash(schema)
    if actual != expected_hash:
        raise ValueError("tool schema hash does not match registry provenance")
    return ToolDefinition(name=name, schema=schema, schema_hash=actual)
