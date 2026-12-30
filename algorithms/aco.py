
import random
from .optimizer_utils import fitness, make_result, random_candidate


def aco(workloads, virtual_machines, ants=20, iterations=40):
    if not workloads or not virtual_machines:
        return make_result(
            "ACO", [], workloads, virtual_machines
        )

    n = len(workloads)
    m = len(virtual_machines)

    pheromone = [
        [1.0 for _ in range(m)]
        for _ in range(n)
    ]

    best_candidate = random_candidate(workloads, m)
    best_score = fitness(
        best_candidate, workloads, virtual_machines
    )

    for iteration in range(iterations):
        solutions = []

        for ant in range(ants):
            candidate = []

            for i in range(n):
                weights = [
                    max(0.001, pheromone[i][j])
                    for j in range(m)
                ]

                selected = random.choices(
                    range(m),
                    weights=weights,
                    k=1
                )[0]

                candidate.append(selected)

            score = fitness(
                candidate, workloads, virtual_machines
            )

            solutions.append((candidate, score))

            if score < best_score:
                best_score = score
                best_candidate = candidate[:]

        for i in range(n):
            for j in range(m):
                pheromone[i][j] *= 0.80

        for candidate, score in solutions:
            quality = 1 / (
                1 + score[0] * 100
                + score[1] + score[2]
            )

            for i, vm in enumerate(candidate):
                pheromone[i][vm] += quality

        for i, vm in enumerate(best_candidate):
            pheromone[i][vm] += 0.1

    return make_result(
        "ACO", best_candidate, workloads, virtual_machines
    )
