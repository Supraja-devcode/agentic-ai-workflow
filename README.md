# Agentic AI Workflow — Sample Project

> **SAMPLE / DEMONSTRATION PROJECT** — built Dec 1, 2026 by Supraja Boppana
> to show her agentic-AI skills. This is **not** production work from Gainwell,
> Elevance Health, or Amazon, and it contains no employer data, clients,
> or real metrics. All data in `tools.py` is fictional / mocked for the demo.

A multi-step agent that **plans, calls tools, validates its own work, and
escalates when uncertain** — the same pattern as the production agent
workflows she built with LangGraph / LangChain.

## What it demonstrates

- **Planning:** the agent breaks a request into steps before acting
- **Tool calling:** calculator, document search, and a mocked API
  (order lookup) — tools are registered in one place and described
  to the agent, exactly like LangChain tools
- **Multi-step reasoning:** steps run in order, later steps use earlier
  results (e.g. look up an order, then calculate its refund)
- **Validation:** every tool result is checked before the agent moves on
- **Human escalation:** if a tool fails, validation fails, or confidence
  is low, the agent stops and escalates instead of guessing

## LangGraph note

This demo is implemented in **plain Python** (a small state machine in
`agent.py`) so it runs anywhere with no installs — `langgraph` was not
installed on this machine. The structure maps 1:1 onto LangGraph:

| This demo | LangGraph equivalent |
|---|---|
| `plan()` | planning node |
| `run_step()` / tool dispatch | tool node |
| `validate()` | validation / conditional edge |
| `escalate()` | human-in-the-loop interrupt |
| `AgentState` dict | LangGraph state |

To use real LangGraph, replace the `Agent.run()` loop with a
`StateGraph` using the same nodes — the tools in `tools.py` already
follow the LangChain tool shape (`name`, `description`, `func`).

## Tech

Python 3.10+ only (stdlib). Optional: `langgraph`, `langchain-core`
(see `requirements.txt`).

## Run it

```bash
cd agentic-ai-workflow
python3 agent.py "What is the refund for order ORD-1001?"
python3 agent.py "What is 15 percent of 240?"
python3 agent.py "What is the refund for order ORD-9999?"
python3 agent.py "Tell me about the refund policy"
```

Expected: the first two answer with a tool trace; the third escalates
(order not found); the fourth searches the sample docs.

## Files

| File | What it does |
|---|---|
| `agent.py` | Agent: plan → tool calls → validate → answer / escalate |
| `tools.py` | Tools: calculator, document search, mocked order API |
| `state.py` | Agent state (steps, results, confidence, escalation) |
| `requirements.txt` | Optional LangGraph / LangChain deps |
