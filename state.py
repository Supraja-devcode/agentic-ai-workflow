"""Agent state (sample project).

A plain dict-based state, mirroring a LangGraph state object: the plan,
the result of every step, a running confidence score, and whether the
run escalated to a human.
"""
from dataclasses import dataclass, field


@dataclass
class Step:
    tool: str
    args: dict
    result: str = ""
    ok: bool = False


@dataclass
class AgentState:
    question: str
    plan: list[Step] = field(default_factory=list)
    confidence: float = 1.0
    escalated: bool = False
    escalation_reason: str = ""
    answer: str = ""

    def trace(self) -> str:
        lines = [f"Plan ({len(self.plan)} steps):"]
        for i, step in enumerate(self.plan, 1):
            if step.result == "" and not step.ok:
                status = "NOT RUN (previous step failed)"
            else:
                status = "OK" if step.ok else "FAILED"
            lines.append(f"  {i}. {step.tool} {step.args} -> {status}: {step.result}")
        if self.escalated:
            lines.append(f"ESCALATED: {self.escalation_reason}")
        return "\n".join(lines)
