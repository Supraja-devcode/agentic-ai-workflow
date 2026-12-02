"""Multi-step agent demo (sample project, stdlib only).

Flow: plan -> run steps (tool calls) -> validate each result -> answer,
or escalate to a human when a step fails / validation fails / confidence
is low. This is the LangGraph-style loop, implemented in plain Python so
it runs with no installs.

Usage:
    python3 agent.py "What is the refund for order ORD-1001?"
    python3 agent.py "What is 15 percent of 240?"
    python3 agent.py "What is the refund for order ORD-9999?"
"""
import re
import sys

from state import AgentState, Step
from tools import TOOLS


class Agent:
    def __init__(self):
        self.state: AgentState | None = None

    # -- Planning -----------------------------------------------------
    def plan(self, question: str) -> list[Step]:
        """Break the request into tool steps. Simple rule-based planner
        for the demo; in production this is the LLM planning node."""
        steps: list[Step] = []
        order_match = re.search(r"ORD-\d+", question, re.IGNORECASE)
        if order_match:
            steps.append(Step("order_lookup", {"order_id": order_match.group(0)}))
            # A refund question needs a calculation after the lookup.
            if "refund" in question.lower():
                steps.append(Step("calculator", {"expression": "PRICE * 1.0"}))
        elif re.search(r"percent of|\+|-|\*|/", question):
            steps.append(Step("calculator", {"expression": question}))
        else:
            steps.append(Step("document_search", {"query": question}))
        return steps

    # -- Tool execution + validation ----------------------------------
    def run_step(self, step: Step, state: AgentState) -> None:
        tool = TOOLS[step.tool]
        args = dict(step.args)
        # Later steps can use earlier results: "PRICE" is filled in from
        # the order_lookup result (multi-step reasoning).
        if args.get("expression") == "PRICE * 1.0":
            price_match = re.search(r"\$([\d.]+)", state.plan[0].result or "")
            price = float(price_match.group(1)) if price_match else 0.0
            args["expression"] = f"{price} * 1.0"
        try:
            step.result = str(tool["func"](**args))
            step.ok = self.validate(step)
        except Exception as exc:  # tool failure -> step fails, agent escalates
            step.result = f"Tool error: {exc}"
            step.ok = False

    @staticmethod
    def validate(step: Step) -> bool:
        """Validate a tool result before moving on. A result is valid if
        it is non-empty and does not contain an error marker."""
        return bool(step.result.strip()) and "not found" not in step.result.lower()

    def escalate(self, state: AgentState, reason: str) -> None:
        state.escalated = True
        state.escalation_reason = reason
        state.confidence = 0.0
        state.answer = (
            "I could not complete this reliably, so I am escalating it to a "
            f"human agent instead of guessing. Reason: {reason}"
        )

    # -- Main loop ------------------------------------------------------
    def run(self, question: str) -> AgentState:
        state = AgentState(question=question)
        self.state = state
        state.plan = self.plan(question)
        for step in state.plan:
            self.run_step(step, state)
            if not step.ok:
                self.escalate(state, f"step '{step.tool}' failed: {step.result}")
                return state
        # Compose the answer from the validated step results.
        state.answer = "\n".join(
            f"- {step.tool}: {step.result}" for step in state.plan
        )
        state.confidence = 0.9
        return state


def main() -> None:
    question = " ".join(sys.argv[1:]) or "What is the refund for order ORD-1001?"
    agent = Agent()
    state = agent.run(question)
    print(f"Q: {question}\n")
    print(state.trace())
    print(f"\nAnswer:\n{state.answer}")
    print(f"\nConfidence: {state.confidence}  |  Escalated: {state.escalated}")


if __name__ == "__main__":
    main()
