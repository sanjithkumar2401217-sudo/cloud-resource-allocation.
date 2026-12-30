
def first_fit(workloads, virtual_machines):
    vms = [dict(vm) for vm in virtual_machines]
    allocations = []
    unallocated = []

    for workload in workloads:
        chosen = None

        for vm in vms:
            if (vm["cpu"] >= workload["cpu"]
                    and vm["ram"] >= workload["ram"]):
                chosen = vm
                break

        if chosen is None:
            unallocated.append(workload["workload_id"])
        else:
            allocations.append({
                "workload_id": workload["workload_id"],
                "vm_id": chosen["vm_id"],
                "status": "Allocated"
            })

            chosen["cpu"] -= workload["cpu"]
            chosen["ram"] -= workload["ram"]

    return {
        "algorithm": "First Fit",
        "allocations": allocations,
        "unallocated": unallocated
    }
