"""Test setup: the resume-matching pipeline (spaCy, torch, LanguageTool) is not
needed for these tests, so the `main` module is replaced with a stub.
The real pipeline is still used when the app runs."""

import sys
import types
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

if "main" not in sys.modules:
    stub = types.ModuleType("main")

    def analyze_resume_pipeline(*args, **kwargs):
        raise RuntimeError("analyze_resume_pipeline is stubbed in tests")

    stub.analyze_resume_pipeline = analyze_resume_pipeline
    sys.modules["main"] = stub
