
import random
from .optimizer_utils import fitness, make_result


def dominates(a, b):
    return (
        all(x <= y for x, y in zip(a, b))
        and any(x < y for x, y in zip(a, b))
    )


def fast_non_dominated_sort(population, workloads, virtual_machines):
    scores = [
        fitness(p, workloads, virtual_machines)
        for p in population
    ]

    fronts = [[]]
    domination_count = [0] * len(population)
    dominated = [[] for _ in population]

    for p in range(len(population)):
        for q in range(len(population)):

            if p == q:
                continue

            if dominates(scores[p], scores[q]):
                dominated[p].append(q)

            elif dominates(scores[q], scores[p]):
                domination_count[p] += 1

        if domination_count[p] == 0:
            fronts[0].append(p)

    i = 0

    while i < len(fronts) and fronts[i]:

        next_front = []

        for p in fronts[i]:

            for q in dominated[p]:
                domination_count[q] -= 1

                if domination_count[q] == 0:
                    next_front.append(q)

        if next_front:
            fronts.append(next_front)

        i += 1

    return fronts, scores


def crowding_distance(front, scores):

    distance = {i: 0.0 for i in front}

    if len(front) <= 2:
        return {i: float("inf") for i in front}

    for objective in range(len(scores[0])):

        ordered = sorted(
            front,
            key=lambda i: scores[i][objective]
        )

        distance[ordered[0]] = float("inf")
        distance[ordered[-1]] = float("inf")

        low = scores[ordered[0]][objective]
        high = scores[ordered[-1]][objective]

        if high == low:
            continue

        for j in range(1, len(ordered) - 1):

            previous = scores[ordered[j - 1]][objective]
            following = scores[ordered[j + 1]][objective]

            distance[ordered[j]] += (
                following - previous
            ) / (high - low)

    return distance


def nsga2(workloads, virtual_machines,
          population_size=30, generations=40):

    if not workloads or not virtual_machines:
        return make_result(
            "NSGA-II", [], workloads, virtual_machines
        )

    n = len(workloads)
    m = len(virtual_machines)

    size = max(4, population_size)

    population = [
        [random.randrange(m) for _ in range(n)]
        for _ in range(size)
    ]

    for generation in range(generations):

        fronts, scores = fast_non_dominated_sort(
            population, workloads, virtual_machines
        )

        distances = {}

        for front in fronts:
            distances.update(
                crowding_distance(front, scores)
            )

        ranked = []

        for front in fronts:
            ranked.extend(
                sorted(
                    front,
                    key=lambda i: distances[i],
                    reverse=True
                )
            )

        parents = [
            population[i][:]
            for i in ranked[:size]
        ]

        offspring = []

        while len(offspring) < size:

            p1, p2 = random.sample(parents, 2)

            if n > 1:
                cut = random.randint(1, n - 1)
                child = p1[:cut] + p2[cut:]
            else:
                child = p1[:]

            for i in range(n):

                if random.random() < 0.12:
                    child[i] = random.randrange(m)

            offspring.append(child)

        combined = parents + offspring

        fronts, scores = fast_non_dominated_sort(
            combined, workloads, virtual_machines
        )

        new_population = []

        for front in fronts:

            distances = crowding_distance(front, scores)

            ordered = sorted(
                front,
                key=lambda i: distances[i],
                reverse=True
            )

            for index in ordered:

                if len(new_population) < size:
                    new_population.append(combined[index][:])

        population = new_population

    fronts, scores = fast_non_dominated_sort(
        population, workloads, virtual_machines
    )

    best_front = fronts[0]

    distances = crowding_distance(best_front, scores)

    best_index = min(
        best_front,
        key=lambda i: (
            scores[i][0],
            scores[i][1],
            -distances[i]
        )
    )

    return make_result(
        "NSGA-II",
        population[best_index],
        workloads,
        virtual_machines
    )
