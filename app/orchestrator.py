from .agents import gemini_text, grok_text
from .store import add_record

def run_workflow(task: str):
    plan = gemini_text(
        "You are the planning agent for Gandham Group. Produce a factual, "
        "structured execution plan. Separate verified facts, assumptions, "
        "risks, and actions requiring human approval. Task: " + task
    )
    critique = grok_text(
        "Independently audit this plan. Find omissions, unsupported claims, "
        "risks, dependencies, and simpler alternatives. Do not execute actions.\n\n" + plan
    )
    final = gemini_text(
        "Revise the plan using the independent critique. Preserve uncertainty; "
        "do not invent facts. Mark every external action as requiring human approval.\n"
        "TASK: " + task + "\nPLAN:\n" + plan + "\nCRITIQUE:\n" + critique
    )
    add_record("workflow", f"TASK: {task}\nPLAN: {plan}\nCRITIQUE: {critique}\nFINAL: {final}")
    return {"plan": plan, "review": critique, "final": final}
