"""Hatchling hook: refuse direct checkout builds and changed staged inputs."""

import importlib.util
import os
from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class CustomBuildHook(BuildHookInterface):
    def initialize(self, version, build_data):
        implementation = Path(__file__).resolve().parent / "build_io.py"
        spec = importlib.util.spec_from_file_location("workflow_build_io", implementation)
        if spec is None or spec.loader is None:
            raise ValueError("missing staged validator")
        adapter = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(adapter)
        adapter.read_stage(Path(self.root), os.environ.get("WORKFLOWS_BUILD_BINDING", ""))
