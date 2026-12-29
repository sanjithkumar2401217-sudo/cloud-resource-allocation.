from algorithms.first_fit import first_fit
from algorithms.best_fit import best_fit

VMS = [{"vm_id": "VM1", "cpu": 4, "ram": 8}, {"vm_id": "VM2", "cpu": 8, "ram": 16}]
WORKLOADS = [{"workload_id": "W1", "cpu": 2, "ram": 4}, {"workload_id": "W2", "cpu": 5, "ram": 8}]

def test_first_fit_allocates_feasible_workloads():
    result = first_fit(WORKLOADS, VMS)
    assert len(result["allocations"]) == 2
    assert not result["unallocated"]

def test_best_fit_allocates_feasible_workloads():
    result = best_fit(WORKLOADS, VMS)
    assert len(result["allocations"]) == 2
    assert not result["unallocated"]
