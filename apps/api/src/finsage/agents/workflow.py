from langgraph.graph import END, START, StateGraph

from finsage.agents.state import InvestigationState


def build_workflow(session_factory):
    """Planner → parallel gather → Compliance → Reasoning."""

    async def planner(s: InvestigationState):
        async with session_factory() as session:
            from finsage.agents.nodes import planner_node

            return await planner_node(s, session)

    async def gather(s: InvestigationState):
        async with session_factory() as session:
            from finsage.agents.nodes import gather_evidence_node

            return await gather_evidence_node(s, session)

    async def compliance(s: InvestigationState):
        async with session_factory() as session:
            from finsage.agents.nodes import compliance_node

            return await compliance_node(s, session)

    async def reasoning(s: InvestigationState):
        async with session_factory() as session:
            from finsage.agents.nodes import reasoning_node

            return await reasoning_node(s, session)

    g = StateGraph(InvestigationState)
    g.add_node("planner", planner)
    g.add_node("gather", gather)
    g.add_node("compliance", compliance)
    g.add_node("reasoning", reasoning)

    g.add_edge(START, "planner")
    g.add_edge("planner", "gather")
    g.add_edge("gather", "compliance")
    g.add_edge("compliance", "reasoning")
    g.add_edge("reasoning", END)

    return g.compile()
