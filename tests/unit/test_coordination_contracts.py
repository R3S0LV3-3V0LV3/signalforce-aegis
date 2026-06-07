import importlib.util
from pathlib import Path


def _load_coordination_status_main():
    script = Path("scripts/coordination_status.py")
    spec = importlib.util.spec_from_file_location("coordination_status", script)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.main


def test_coordination_status_contract_passes() -> None:
    main = _load_coordination_status_main()

    main()
