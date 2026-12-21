from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import ModuleType

from ingestion import schema


def load_aggregate_billing() -> ModuleType:
    """Load ingestion/aggregate-billing.py cleanly for scripts and tests."""
    module_path = Path(__file__).resolve().parent / "aggregate-billing.py"
    if not module_path.exists():
        raise FileNotFoundError(f"Missing aggregation module: {module_path}")

    spec = spec_from_file_location("finopsflow_aggregate_billing", module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to load spec for: {module_path}")

    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_all_ = ["schema", "load_aggregate_billing"]