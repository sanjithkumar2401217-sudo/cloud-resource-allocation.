def allocation_summary(result, total_workloads):
    allocated = len(result["allocations"])
    return {
        "allocated": allocated,
        "unallocated": len(result["unallocated"]),
        "success_rate_percent": (allocated / total_workloads * 100) if total_workloads else 0.0,
    }
