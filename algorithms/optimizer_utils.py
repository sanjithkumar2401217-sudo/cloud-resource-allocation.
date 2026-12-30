
import random


def evaluate_assignment(candidate, workloads, virtual_machines):
    vms = [dict(vm) for vm in virtual_machines]
    allocations = []
    unallocated = []

    for i, workload in enumerate(workloads):
        if i >= len(candidate):
            unallocated.append(workload["workload_id"])
            continue

        vm_index = int(round(candidate[i]))

        if vm_index < 0 or vm_index >= len(vms):
            unallocated.append(workload["workload_id"])
            continue

        selected = vms[vm_index]

        if (selected["cpu"] >= workload["cpu"]
                and selected["ram"] >= workload["ram"]):
            allocations.append({
                "workload_id": workload["workload_id"],
                "vm_id": selected["vm_id"],
                "status": "Allocated"
            })

            selected["cpu"] -= workload["cpu"]
            selected["ram"] -= workload["ram"]
        else:
            unallocated.append(workload["workload_id"])

    return {
        "allocations": allocations,
        "unallocated": unallocated
    }


def fitness(candidate, workloads, virtual_machines):
    result = evaluate_assignment(
        candidate, workloads, virtual_machines
    )

    vm_usage = {
        vm["vm_id"]: {"cpu": 0, "ram": 0, "count": 0}
        for vm in virtual_machines
    }

    workload_map = {
        w["workload_id"]: w for w in workloads
    }

    for allocation in result["allocations"]:
        vm_id = allocation["vm_id"]
        workload_id = allocation["workload_id"]
        workload = workload_map[workload_id]

        vm_usage[vm_id]["cpu"] += workload["cpu"]
        vm_usage[vm_id]["ram"] += workload["ram"]
        vm_usage[vm_id]["count"] += 1

    cpu_percentages = []
    ram_percentages = []
    counts = []

    for vm in virtual_machines:
        usage = vm_usage[vm["vm_id"]]

        cpu_percentages.append(
            usage["cpu"] / vm["cpu"] * 100
            if vm["cpu"] > 0 else 0
        )

        ram_percentages.append(
            usage["ram"] / vm["ram"] * 100
            if vm["ram"] > 0 else 0
        )

        counts.append(usage["count"])

    def spread(values):
        if not values:
            return 0

        average = sum(values) / len(values)

        return sum(
            abs(value - average) for value in values
        ) / len(values)

    resource_imbalance = (
        spread(cpu_percentages) +
        spread(ram_percentages)
    ) / 2

    workload_imbalance = spread(counts)

    return (
        len(result["unallocated"]),
        round(resource_imbalance, 6),
        round(workload_imbalance, 6)
    )


def make_result(name, candidate, workloads, virtual_machines):
    result = evaluate_assignment(
        candidate, workloads, virtual_machines
    )

    result["algorithm"] = name
    return result


def random_candidate(workloads, vm_count):
    if vm_count == 0:
        return [-1] * len(workloads)

    return [
        random.randrange(vm_count)
        for _ in workloads
    ]
