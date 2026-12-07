"""Select an integer contact proposal with bounded single-worker CP-SAT."""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class ContactSelection:
    selected: tuple[int, ...]
    weight: int
    status: str


def valid_selection(count, selection, conflicts, groups):
    chosen = set(selection)
    return (
        len(chosen) == len(selection)
        and all(0 <= i < count for i in chosen)
        and all(not (a in chosen and b in chosen) for a, b in conflicts)
        and all(
            lower <= sum(i in chosen for i in group) <= upper
            for group, lower, upper in groups
        )
    )


def select_topology(
    weights, *, conflicts=(), groups=(), incumbent=None, seed=1, budget=Fraction(1, 10)
):
    """Rank bounded Boolean contact subsets and independently check feasibility."""
    from ortools.sat.python import cp_model

    count = len(weights)
    if (
        not count
        or any(type(weight) is not int for weight in weights)
        or not isinstance(budget, (int, Fraction))
        or budget <= 0
        or type(seed) is not int
        or not 0 <= seed < 2**31
    ):
        raise ValueError(
            "expected integer weights, valid seed and positive solver budget"
        )
    conflict_pairs = tuple(conflicts)
    constraints = tuple(
        (tuple(indices), lower, upper) for indices, lower, upper in groups
    )
    for left, right in conflict_pairs:
        if (
            type(left) is not int
            or type(right) is not int
            or not 0 <= left < right < count
        ):
            raise ValueError("conflicting contact indices must be ordered and distinct")
    for members, lower, upper in constraints:
        if (
            len(members) != len(set(members))
            or any(type(i) is not int or not 0 <= i < count for i in members)
            or type(lower) is not int
            or type(upper) is not int
            or not 0 <= lower <= upper <= len(members)
        ):
            raise ValueError("invalid contact group or cardinality bounds")
    fallback = tuple(sorted(incumbent)) if incumbent is not None else None
    if fallback is not None and not valid_selection(
        count, fallback, conflict_pairs, constraints
    ):
        raise ValueError("the supplied incumbent violates the topology constraints")

    model = cp_model.CpModel()
    choices = [model.new_bool_var(f"contact_{index}") for index in range(count)]
    for left, right in conflict_pairs:
        model.add(choices[left] + choices[right] <= 1)
    for members, lower, upper in constraints:
        model.add_linear_constraint(sum(choices[i] for i in members), lower, upper)
    model.maximize(
        sum(weight * choice for weight, choice in zip(weights, choices, strict=True))
    )
    if fallback is not None:
        present = set(fallback)
        for index, choice in enumerate(choices):
            model.add_hint(choice, int(index in present))

    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = seed
    solver.parameters.max_deterministic_time = float(budget)
    outcome = solver.solve(model)
    status = solver.status_name(outcome)
    if outcome not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        if outcome == cp_model.MODEL_INVALID:
            raise ValueError("CP-SAT rejected the topology model")
        return (
            None
            if fallback is None
            else ContactSelection(fallback, sum(weights[i] for i in fallback), status)
        )

    selected = tuple(
        i for i, choice in enumerate(choices) if solver.boolean_value(choice)
    )
    if not valid_selection(count, selected, conflict_pairs, constraints):
        raise ValueError("the solver proposal failed independent topology validation")
    score = sum(weights[i] for i in selected)
    if fallback is not None:
        floor = sum(weights[i] for i in fallback)
        if score < floor:
            return ContactSelection(fallback, floor, status)
    return ContactSelection(selected, score, status)
