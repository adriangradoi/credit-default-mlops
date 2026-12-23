"""`model_selection` sub-pipeline, re-exports `create_pipeline`.

This thin shim lets the project's pipeline registry import
`create_pipeline` directly from the sub-package without reaching into
`pipeline.py`.
"""

# Re-export so `from my_mlops_project.pipelines.model_selection import create_pipeline`
# is what `pipeline_registry.py` imports.
from my_mlops_project.pipelines.model_selection.pipeline import create_pipeline  # noqa: F401

__all__ = ["create_pipeline"]
