
def calculate_metrics(result, workloads, virtual_machines):
    total_workloads = len(workloads)
    allocated = len(result.get("allocations", []))
    unallocated = len(result.get("unallocated", []))

    total_cpu = sum(vm["cpu"] for vm in virtual_machines)
    total_ram = sum(vm["ram"] for vm in virtual_machines)

    used_cpu = sum(
        workload["cpu"]
        for workload in workloads
        if workload["workload_id"] in {
            item["workload_id"] for item in result.get("allocations", [])
        }
    )

    used_ram = sum(
        workload["ram"]
        for workload in workloads
        if workload["workload_id"] in {
            item["workload_id"] for item in result.get("allocations", [])
        }
    )

    cpu_utilization = (used_cpu / total_cpu * 100) if total_cpu else 0
    ram_utilization = (used_ram / total_ram * 100) if total_ram else 0
    success_rate = (allocated / total_workloads * 100) if total_workloads else 0

    return {
        "total_workloads": total_workloads,
        "allocated": allocated,
        "unallocated": unallocated,
        "cpu_utilization": round(cpu_utilization, 2),
        "ram_utilization": round(ram_utilization, 2),
        "success_rate": round(success_rate, 2)
    }
