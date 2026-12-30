
def best_fit(workloads, virtual_machines):
    vms = [dict(vm) for vm in virtual_machines]
    allocations = []
    unallocated = []

    for workload in workloads:
        candidates = []

        for vm in vms:
            if (vm["cpu"] >= workload["cpu"]
                    and vm["ram"] >= workload["ram"]):

                cpu_left = (
                    vm["cpu"] - workload["cpu"]
                ) / max(vm["cpu"], 1)

                ram_left = (
                    vm["ram"] - workload["ram"]
                ) / max(vm["ram"], 1)

                candidates.append(
                    (cpu_left + ram_left, vm)
                )

        if not candidates:
            unallocated.append(workload["workload_id"])
        else:
            chosen = min(
                candidates, key=lambda item: item[0]
            )[1]

            allocations.append({
                "workload_id": workload["workload_id"],
                "vm_id": chosen["vm_id"],
                "status": "Allocated"
            })

            chosen["cpu"] -= workload["cpu"]
            chosen["ram"] -= workload["ram"]

    return {
        "algorithm": "Best Fit",
        "allocations": allocations,
        "unallocated": unallocated
    }
