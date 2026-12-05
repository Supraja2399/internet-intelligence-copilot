"""Shared fixtures: a fresh agent (fresh store) and a clean audit log per test."""
import pytest

from intel_copilot import audit
from intel_copilot.graph import build_agent


@pytest.fixture()
def agent():
    audit.reset()
    return build_agent()


@pytest.fixture()
def ctx(agent):
    return agent.ctx
