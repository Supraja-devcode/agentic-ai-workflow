"""Tools for the agentic workflow demo (sample project).

Every tool follows the LangChain tool shape: a name, a description the
agent can read, and a function. All data here is fictional / mocked —
no real orders, clients, or employer data.

Tools:
  - calculator: arithmetic, percentages ("15 percent of 240")
  - document_search: keyword search over the sample docs in this folder
  - order_lookup: mocked API — looks up a fictional order by ID
"""
import os
import re

# --- Mocked order data (fictional, demo only) ---
ORDERS = {
    "ORD-1001": {"item": "Wireless Headphones", "price": 120.00, "status": "delivered"},
    "ORD-1002": {"item": "USB-C Hub", "price": 45.00, "status": "delivered"},
    "ORD-1003": {"item": "Laptop Stand", "price": 89.99, "status": "shipped"},
}

DOCS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_docs")


def calculator(expression: str) -> str:
    """Evaluate simple arithmetic. Supports '15 percent of 240' and
    plain expressions like '120 * 0.9' or '45 + 12'."""
    expr = expression.strip().lower()
    m = re.search(r"([\d.]+)\s*percent of\s*([\d.]+)", expr)
    if m:
        pct, value = float(m.group(1)), float(m.group(2))
        return f"{pct}% of {value} = {pct / 100 * value:.2f}"
    # Pull a plain arithmetic expression out of a natural-language question.
    m = re.search(r"[\d\s.+\-*/()]+", expr)
    if m:
        expr = m.group(0).strip()
    if not expr or not re.fullmatch(r"[\d\s.+\-*/()]+", expr):
        raise ValueError(f"calculator cannot parse: {expression!r}")
    return f"{expression} = {eval(expr, {'__builtins__': {}}, {}):.2f}"  # noqa: S307


def document_search(query: str) -> str:
    """Keyword search over the sample docs in sample_docs/."""
    words = {w for w in re.findall(r"[a-z0-9]+", query.lower()) if len(w) > 3}
    hits = []
    if not os.path.isdir(DOCS_DIR):
        return "No documents available."
    for fname in sorted(os.listdir(DOCS_DIR)):
        if not fname.endswith(".md"):
            continue
        with open(os.path.join(DOCS_DIR, fname), encoding="utf-8") as f:
            text = f.read()
        score = sum(1 for w in words if w in text.lower())
        if score:
            snippet = " ".join(text.split())[:200]
            hits.append((score, f"{fname}: {snippet}..."))
    if not hits:
        return "No matching document found."
    hits.sort(reverse=True)
    return hits[0][1]


def order_lookup(order_id: str) -> str:
    """Mocked order API. Raises LookupError when the order does not exist,
    so the agent can validate the result and escalate."""
    order = ORDERS.get(order_id.strip().upper())
    if order is None:
        raise LookupError(f"Order {order_id} not found.")
    return (f"Order {order_id.upper()}: {order['item']}, "
            f"${order['price']:.2f}, status={order['status']}")


TOOLS = {
    "calculator": {
        "description": "Arithmetic and percentages, e.g. '15 percent of 240'.",
        "func": calculator,
    },
    "document_search": {
        "description": "Search the sample policy documents by keyword.",
        "func": document_search,
    },
    "order_lookup": {
        "description": "Look up a fictional order by ID, e.g. 'ORD-1001'.",
        "func": order_lookup,
    },
}
