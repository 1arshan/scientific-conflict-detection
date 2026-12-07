"""The two prompting strategies used in Assignment 1."""

CONFLICT_TYPES = """- contradictory_results: the papers report opposite or incompatible empirical or theoretical results on the same question
- methodological_disagreement: the papers disagree because of different experimental setups, evaluation protocols or methods
- replication_failure: a later paper fails to reproduce an earlier paper's result
- definition_scope_mismatch: the papers use different definitions, metrics or scope, so their conclusions differ although both may be internally correct
- effect_size_disagreement: the papers agree on the direction of an effect but disagree on how large it is
- outdated_information: an earlier claim is superseded by newer evidence"""

OUTPUT_SPEC_BASIC = """Return ONLY a JSON object with exactly these keys:
{"conflicting_claim": "<one sentence: the specific claim the papers disagree on>",
 "conflict_type": "<one of the six types above>",
 "explanation": "<2-4 sentences: why the papers reach different conclusions>"}"""

OUTPUT_SPEC_STRUCTURED = """Return ONLY a JSON object with exactly these keys:
{"paper_a_claim": "<main claim of Paper A, from its abstract>",
 "paper_b_claim": "<main claim of Paper B, from its abstract>",
 "shared_question": "<the research question both papers address>",
 "conflicting_claim": "<one sentence: the specific claim the papers disagree on>",
 "conflict_type": "<one of the six types above>",
 "explanation": "<2-4 sentences: why the papers reach different conclusions>"}"""


def _papers(abstract_a: str, abstract_b: str) -> str:
    return f"Paper A abstract:\n{abstract_a}\n\nPaper B abstract:\n{abstract_b}"


def zero_shot(abstract_a: str, abstract_b: str) -> str:
    """Strategy 1: direct question, no reasoning scaffold, no examples."""
    return (
        "You are given the abstracts of two scientific papers. They address the same research "
        "question but reach different conclusions. Identify the conflict.\n\n"
        f"Possible conflict types:\n{CONFLICT_TYPES}\n\n"
        f"{_papers(abstract_a, abstract_b)}\n\n{OUTPUT_SPEC_BASIC}"
    )


def structured_evidence(abstract_a: str, abstract_b: str) -> str:
    """Strategy 2: structured evidence comparison (claims first, then the shared question, then the conflict)."""
    return (
        "You are given the abstracts of two scientific papers. They address the same research "
        "question but reach different conclusions. Work in these steps, using ONLY information "
        "stated in the abstracts:\n"
        "1. State the main claim of Paper A and the main claim of Paper B, with the evidence each abstract gives.\n"
        "2. State the research question both papers address.\n"
        "3. Compare the two claims: where exactly do they disagree? Check whether the disagreement comes "
        "from different results, different setups, different definitions or scope, or a failed replication.\n"
        "4. Choose the single best conflict type.\n"
        "If the abstracts do not make the link between the papers explicit, say what you inferred.\n\n"
        f"Possible conflict types:\n{CONFLICT_TYPES}\n\n"
        f"{_papers(abstract_a, abstract_b)}\n\n{OUTPUT_SPEC_STRUCTURED}"
    )


STRATEGIES = {"zero_shot": zero_shot, "structured_evidence": structured_evidence}
