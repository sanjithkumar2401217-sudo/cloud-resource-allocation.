
def calculate_metrics(result, workloads, virtual_machines):
    total_workloads = len(workloads)
    allocations = result.get("allocations", [])
    unallocated = result.get("unallocated", [])

    total_cpu = sum(vm["cpu"] for vm in virtual_machines)
    total_ram = sum(vm["ram"] for vm in virtual_machines)

    workload_map = {
        workload["workload_id"]: workload
        for workload in workloads
    }

    vm_usage = {
        vm["vm_id"]: {"cpu": 0, "ram": 0}
        for vm in virtual_machines
    }

    allocated_ids = set()

    for allocation in allocations:
        workload_id = allocation["workload_id"]
        vm_id = allocation["vm_id"]

        if workload_id not in workload_map:
            continue

        if vm_id not in vm_usage:
            continue

        workload = workload_map[workload_id]

        vm_usage[vm_id]["cpu"] += workload["cpu"]
        vm_usage[vm_id]["ram"] += workload["ram"]
        allocated_ids.add(workload_id)

    allocated = len(allocated_ids)
    unallocated_count = total_workloads - allocated

    used_cpu = sum(item["cpu"] for item in vm_usage.values())
    used_ram = sum(item["ram"] for item in vm_usage.values())

    cpu_utilization = used_cpu / total_cpu * 100 if total_cpu else 0
    ram_utilization = used_ram / total_ram * 100 if total_ram else 0

    cpu_percentages = [
        usage["cpu"] / vm["cpu"] * 100
        if vm["cpu"] else 0
        for vm, usage in zip(virtual_machines, vm_usage.values())
    ]

    ram_percentages = [
        usage["ram"] / vm["ram"] * 100
        if vm["ram"] else 0
        for vm, usage in zip(virtual_machines, vm_usage.values())
    ]

    return {
        "total_workloads": total_workloads,
        "allocated": allocated,
        "unallocated": unallocated_count,
        "cpu_utilization": round(cpu_utilization, 2),
        "ram_utilization": round(ram_utilization, 2),
        "success_rate": round(
            allocated / total_workloads * 100, 2
        ) if total_workloads else 0,
        "max_vm_cpu_utilization": round(
            max(cpu_percentages, default=0), 2
        ),
        "max_vm_ram_utilization": round(
            max(ram_percentages, default=0), 2
        )
    }
