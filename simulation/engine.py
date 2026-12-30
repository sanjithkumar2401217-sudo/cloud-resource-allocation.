
from algorithms.first_fit import first_fit
from algorithms.best_fit import best_fit
from algorithms.nsga2 import nsga2
from algorithms.pso import pso
from algorithms.aco import aco
from algorithms.gwo import gwo


def run_allocation(algorithm, workloads, virtual_machines):

    if algorithm == "First Fit":
        return first_fit(workloads, virtual_machines)

    elif algorithm == "Best Fit":
        return best_fit(workloads, virtual_machines)

    elif algorithm == "NSGA-II":
        return nsga2(workloads, virtual_machines)

    elif algorithm == "PSO":
        return pso(workloads, virtual_machines)

    elif algorithm == "ACO":
        return aco(workloads, virtual_machines)

    elif algorithm == "GWO":
        return gwo(workloads, virtual_machines)

    else:
        raise ValueError(
            f"Unsupported algorithm: {algorithm}"
        )
