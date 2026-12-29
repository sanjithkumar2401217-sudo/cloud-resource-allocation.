
import random


def evaluate_assignment(candidate, workloads, virtual_machines):
    vms = [dict(vm) for vm in virtual_machines]
    allocations = []
    unallocated = []

    for i, workload in enumerate(workloads):
        if not vms:
            unallocated.append(workload["workload_id"])
            continue

        preferred = int(candidate[i]) % len(vms)
        selected = None

        vm = vms[preferred]

        if vm["cpu"] >= workload["cpu"] and vm["ram"] >= workload["ram"]:
            selected = vm
        else:
            for vm in vms:
                if vm["cpu"] >= workload["cpu"] and vm["ram"] >= workload["ram"]:
                    selected = vm
                    break

        if selected is None:
            unallocated.append(workload["workload_id"])
        else:
            allocations.append({
                "workload_id": workload["workload_id"],
                "vm_id": selected["vm_id"],
                "status": "Allocated"
            })

            selected["cpu"] -= workload["cpu"]
            selected["ram"] -= workload["ram"]

    return {
        "allocations": allocations,
        "unallocated": unallocated
    }


def fitness(candidate, workloads, virtual_machines):
    result = evaluate_assignment(
        candidate, workloads, virtual_machines
    )

    unallocated_count = len(result["unallocated"])

    used = {}
    for allocation in result["allocations"]:
        vm_id = allocation["vm_id"]
        used[vm_id] = used.get(vm_id, 0) + 1

    loads = list(used.values())
    imbalance = max(loads) - min(loads) if len(loads) > 1 else 0

    return unallocated_count, imbalance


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
