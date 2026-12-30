
import random
from .optimizer_utils import fitness, make_result


def pso(workloads, virtual_machines, particles=25, iterations=40):
    if not workloads or not virtual_machines:
        return make_result(
            "PSO", [], workloads, virtual_machines
        )

    n = len(workloads)
    m = len(virtual_machines)
    particles = max(3, particles)

    positions = [
        [random.uniform(0, m - 1) for _ in range(n)]
        for _ in range(particles)
    ]

    velocities = [
        [0.0] * n for _ in range(particles)
    ]

    def decode(position):
        return [
            max(0, min(m - 1, round(x)))
            for x in position
        ]

    personal_best = [p[:] for p in positions]

    personal_scores = [
        fitness(decode(p), workloads, virtual_machines)
        for p in positions
    ]

    best_index = min(
        range(particles),
        key=lambda i: personal_scores[i]
    )

    global_best = personal_best[best_index][:]

    for iteration in range(iterations):
        for i in range(particles):
            for d in range(n):
                r1 = random.random()
                r2 = random.random()

                velocities[i][d] = (
                    0.5 * velocities[i][d]
                    + 1.5 * r1 * (
                        personal_best[i][d] - positions[i][d]
                    )
                    + 1.5 * r2 * (
                        global_best[d] - positions[i][d]
                    )
                )

                positions[i][d] += velocities[i][d]

                positions[i][d] = max(
                    0, min(m - 1, positions[i][d])
                )

            score = fitness(
                decode(positions[i]),
                workloads,
                virtual_machines
            )

            if score < personal_scores[i]:
                personal_best[i] = positions[i][:]
                personal_scores[i] = score

        best_index = min(
            range(particles),
            key=lambda i: personal_scores[i]
        )

        global_best = personal_best[best_index][:]

    return make_result(
        "PSO",
        decode(global_best),
        workloads,
        virtual_machines
    )
