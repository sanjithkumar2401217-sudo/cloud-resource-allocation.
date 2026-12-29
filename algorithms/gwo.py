
import random
from .optimizer_utils import fitness, make_result


def gwo(workloads, virtual_machines, wolves=20, iterations=40):

    if not workloads or not virtual_machines:
        return make_result("GWO", [], workloads, virtual_machines)

    n = len(workloads)
    m = len(virtual_machines)

    wolves = max(3, wolves)

    population = [
        [random.uniform(0, m - 1) for _ in range(n)]
        for _ in range(wolves)
    ]

    def decode(position):
        return [
            max(0, min(m - 1, round(x)))
            for x in position
        ]

    for iteration in range(iterations):

        population.sort(
            key=lambda p: fitness(
                decode(p), workloads, virtual_machines
            )
        )

        alpha = population[0][:]
        beta = population[1][:]
        delta = population[2][:]

        a = 2 - (2 * iteration / max(iterations, 1))

        new_population = [alpha[:], beta[:], delta[:]]

        for i in range(3, wolves):

            position = population[i]
            new_position = []

            for d in range(n):

                values = []

                for leader in (alpha, beta, delta):

                    r1 = random.random()
                    r2 = random.random()

                    A = 2 * a * r1 - a
                    C = 2 * r2

                    distance = abs(
                        C * leader[d] - position[d]
                    )

                    values.append(
                        leader[d] - A * distance
                    )

                updated = sum(values) / 3

                updated = max(
                    0, min(m - 1, updated)
                )

                new_position.append(updated)

            new_population.append(new_position)

        population = new_population

    population.sort(
        key=lambda p: fitness(
            decode(p), workloads, virtual_machines
        )
    )

    return make_result(
        "GWO",
        decode(population[0]),
        workloads,
        virtual_machines
    )
