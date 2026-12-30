
import streamlit as st
import pandas as pd
import time
import random

from simulation.engine import run_allocation
from simulation.sample_data import SAMPLE_VMS, SAMPLE_WORKLOADS
from utils.theme import apply_theme

apply_theme()

ALGORITHMS = [
    "First Fit",
    "Best Fit",
    "NSGA-II",
    "PSO",
    "ACO",
    "GWO"
]

st.title("What-If Analysis")
st.caption(
    "Dynamic Explainable AI-based cloud resource allocation "
    "algorithm evaluation and recommendation."
)

# --------------------------------------------------
# 1. USER CONFIGURATION
# --------------------------------------------------

if "vms" not in st.session_state:
    st.session_state.vms = [dict(vm) for vm in SAMPLE_VMS]

if "workloads" not in st.session_state:
    st.session_state.workloads = [dict(w) for w in SAMPLE_WORKLOADS]

original_vms = [dict(vm) for vm in st.session_state.vms]
original_workloads = [dict(w) for w in st.session_state.workloads]

if not original_vms or not original_workloads:
    st.warning("Please add at least one VM and one workload.")
    st.stop()

st.subheader("1. Current Cloud Configuration")

col1, col2 = st.columns(2)

with col1:
    st.write("Virtual Machines")
    st.dataframe(
        pd.DataFrame(original_vms),
        hide_index=True,
        width="stretch"
    )

with col2:
    st.write("Workloads")
    st.dataframe(
        pd.DataFrame(original_workloads),
        hide_index=True,
        width="stretch"
    )

# --------------------------------------------------
# 2. WHAT-IF CONFIGURATION
# --------------------------------------------------

st.divider()
st.subheader("2. Configure What-If Scenario")

st.write(
    "Adjust resource capacity and workload requirements "
    "to evaluate how different algorithms perform."
)

col1, col2 = st.columns(2)

with col1:
    cpu_factor = st.slider(
        "VM CPU Capacity (%)",
        50, 200, 100, 10
    )

    ram_factor = st.slider(
        "VM RAM Capacity (%)",
        50, 200, 100, 10
    )

with col2:
    workload_cpu_factor = st.slider(
        "Workload CPU Requirement (%)",
        50, 200, 100, 10
    )

    workload_ram_factor = st.slider(
        "Workload RAM Requirement (%)",
        50, 200, 100, 10
    )

scenario_vms = [
    {
        "vm_id": vm["vm_id"],
        "cpu": max(1, round(vm["cpu"] * cpu_factor / 100)),
        "ram": max(1, round(vm["ram"] * ram_factor / 100))
    }
    for vm in original_vms
]

scenario_workloads = [
    {
        "workload_id": workload["workload_id"],
        "cpu": max(1, round(workload["cpu"] * workload_cpu_factor / 100)),
        "ram": max(1, round(workload["ram"] * workload_ram_factor / 100))
    }
    for workload in original_workloads
]

st.divider()
st.subheader("3. Alternative Scenario")

left, right = st.columns(2)

with left:
    st.write("Modified Virtual Machines")
    st.dataframe(
        pd.DataFrame(scenario_vms),
        hide_index=True,
        width="stretch"
    )

with right:
    st.write("Modified Workloads")
    st.dataframe(
        pd.DataFrame(scenario_workloads),
        hide_index=True,
        width="stretch"
    )

# --------------------------------------------------
# 3. ALGORITHM DESCRIPTIONS
# --------------------------------------------------

algorithm_descriptions = {
    "First Fit": (
        "Selects the first VM that has enough CPU and RAM "
        "for the workload. It is a simple and fast allocation strategy."
    ),

    "Best Fit": (
        "Selects a feasible VM with the least normalized remaining "
        "CPU and RAM resources."
    ),

    "NSGA-II": (
        "Uses non-dominated sorting, crowding distance, crossover "
        "and mutation to search for solutions across multiple objectives."
    ),

    "PSO": (
        "Uses particles, personal best positions and global best "
        "positions to search for suitable workload allocations."
    ),

    "ACO": (
        "Uses artificial ants and pheromone updates to discover "
        "suitable workload-to-VM assignments."
    ),

    "GWO": (
        "Uses alpha, beta and delta solutions to guide the population "
        "towards better resource allocation solutions."
    )
}

# --------------------------------------------------
# 4. PERFORMANCE METRIC CALCULATION
# --------------------------------------------------

def calculate_summary(result, workloads, vms):

    if not isinstance(result, dict):
        raise ValueError("Algorithm returned an invalid result.")

    allocations = result.get("allocations", [])
    unallocated = result.get("unallocated", [])

    if not isinstance(allocations, list):
        raise ValueError("Invalid allocation format.")

    if not isinstance(unallocated, list):
        raise ValueError("Invalid unallocated format.")

    workload_map = {
        w["workload_id"]: w for w in workloads
    }

    vm_map = {
        vm["vm_id"]: vm for vm in vms
    }

    vm_usage = {
        vm["vm_id"]: {
            "cpu": 0,
            "ram": 0,
            "count": 0
        }
        for vm in vms
    }

    allocated_ids = set()

    for allocation in allocations:

        if not isinstance(allocation, dict):
            raise ValueError("Invalid allocation entry.")

        workload_id = allocation.get("workload_id")
        vm_id = allocation.get("vm_id")

        if workload_id not in workload_map:
            raise ValueError(
                f"Unknown workload: {workload_id}"
            )

        if vm_id not in vm_map:
            raise ValueError(
                f"Unknown VM: {vm_id}"
            )

        if workload_id in allocated_ids:
            raise ValueError(
                f"Duplicate workload allocation: {workload_id}"
            )

        allocated_ids.add(workload_id)

        workload = workload_map[workload_id]

        vm_usage[vm_id]["cpu"] += workload["cpu"]
        vm_usage[vm_id]["ram"] += workload["ram"]
        vm_usage[vm_id]["count"] += 1

    # Validate VM resource capacity

    for vm_id, usage in vm_usage.items():

        vm = vm_map[vm_id]

        if usage["cpu"] > vm["cpu"]:
            raise ValueError(
                f"CPU capacity exceeded in {vm_id}"
            )

        if usage["ram"] > vm["ram"]:
            raise ValueError(
                f"RAM capacity exceeded in {vm_id}"
            )

    allocated = len(allocated_ids)
    total_workloads = len(workloads)

    unallocated_count = total_workloads - allocated

    total_cpu = sum(vm["cpu"] for vm in vms)
    total_ram = sum(vm["ram"] for vm in vms)

    used_cpu = sum(
        workload_map[wid]["cpu"]
        for wid in allocated_ids
    )

    used_ram = sum(
        workload_map[wid]["ram"]
        for wid in allocated_ids
    )

    cpu_utilization = (
        used_cpu / total_cpu * 100
        if total_cpu else 0
    )

    ram_utilization = (
        used_ram / total_ram * 100
        if total_ram else 0
    )

    average_utilization = (
        cpu_utilization + ram_utilization
    ) / 2

    cpu_percentages = []
    ram_percentages = []

    active_cpu_capacity = 0
    active_ram_capacity = 0

    for vm in vms:

        vm_id = vm["vm_id"]
        usage = vm_usage[vm_id]

        cpu_percentages.append(
            usage["cpu"] / vm["cpu"] * 100
            if vm["cpu"] else 0
        )

        ram_percentages.append(
            usage["ram"] / vm["ram"] * 100
            if vm["ram"] else 0
        )

        if usage["count"] > 0:
            active_cpu_capacity += vm["cpu"]
            active_ram_capacity += vm["ram"]

    def mean_deviation(values):

        if not values:
            return 0

        average = sum(values) / len(values)

        return sum(
            abs(value - average)
            for value in values
        ) / len(values)

    imbalance = (
        mean_deviation(cpu_percentages)
        + mean_deviation(ram_percentages)
    ) / 2

    balance_score = max(0, 100 - imbalance)

    if allocated == 0:
        balance_score = 0

    active_capacity = (
        active_cpu_capacity + active_ram_capacity
    )

    active_usage = used_cpu + used_ram

    active_utilization = (
        active_usage / active_capacity * 100
        if active_capacity else 0
    )

    resource_wastage = max(
        0,
        100 - active_utilization
    )

    success_rate = (
        allocated / total_workloads * 100
        if total_workloads else 0
    )

    return {
        "Allocated": allocated,
        "Unallocated": unallocated_count,
        "Success Rate (%)": round(success_rate, 2),
        "CPU Utilization (%)": round(cpu_utilization, 2),
        "RAM Utilization (%)": round(ram_utilization, 2),
        "Average Utilization (%)": round(average_utilization, 2),
        "Load Balance Score (%)": round(balance_score, 2),
        "Resource Wastage (%)": round(resource_wastage, 2)
    }


# --------------------------------------------------
# 5. EXPLAINABLE AI SCORING
# --------------------------------------------------

def calculate_performance_score(metrics):

    score = (
        metrics["Success Rate (%)"] * 0.40
        + metrics["Average Utilization (%)"] * 0.25
        + metrics["Load Balance Score (%)"] * 0.20
        + (100 - metrics["Resource Wastage (%)"]) * 0.15
    )

    return round(score, 2)


# --------------------------------------------------
# 6. CONFIGURATION SIGNATURE
# --------------------------------------------------

current_signature = (
    tuple(
        (vm["vm_id"], vm["cpu"], vm["ram"])
        for vm in original_vms
    ),
    tuple(
        (w["workload_id"], w["cpu"], w["ram"])
        for w in original_workloads
    ),
    tuple(
        (vm["vm_id"], vm["cpu"], vm["ram"])
        for vm in scenario_vms
    ),
    tuple(
        (w["workload_id"], w["cpu"], w["ram"])
        for w in scenario_workloads
    )
)

# --------------------------------------------------
# 7. RUN ALL SIX ALGORITHMS
# --------------------------------------------------

st.divider()
st.subheader("4. Automatic Algorithm Evaluation")

st.write(
    "All six algorithms are tested using exactly the same "
    "VM and workload configuration."
)

if st.button(
    "Run Explainable AI Analysis",
    type="primary",
    width="stretch"
):

    all_results = {}
    status_rows = []

    progress = st.progress(0)
    status = st.empty()

    for index, algorithm in enumerate(ALGORITHMS):

        status.write(
            f"Evaluating {algorithm}..."
        )

        try:

            random.seed(42)

            start_time = time.perf_counter()

            result = run_allocation(
                algorithm,
                [dict(w) for w in scenario_workloads],
                [dict(vm) for vm in scenario_vms]
            )

            execution_time = (
                time.perf_counter() - start_time
            )

            metrics = calculate_summary(
                result,
                scenario_workloads,
                scenario_vms
            )

            performance_score = calculate_performance_score(
                metrics
            )

            metrics["Performance Score (%)"] = performance_score
            metrics["Execution Time (seconds)"] = round(
                execution_time, 6
            )

            all_results[algorithm] = {
                "result": result,
                "metrics": metrics
            }

            status_rows.append({
                "Algorithm": algorithm,
                "Status": "SUCCESS",
                "Allocated": metrics["Allocated"],
                "Unallocated": metrics["Unallocated"],
                "Performance Score (%)": performance_score,
                "Execution Time (seconds)": round(
                    execution_time, 6
                ),
                "Error": "-"
            })

        except Exception as error:

            status_rows.append({
                "Algorithm": algorithm,
                "Status": "FAILED",
                "Allocated": 0,
                "Unallocated": len(scenario_workloads),
                "Performance Score (%)": 0,
                "Execution Time (seconds)": 0,
                "Error": str(error)
            })

        progress.progress(
            (index + 1) / len(ALGORITHMS)
        )

    comparison_rows = []

    for algorithm, data in all_results.items():

        comparison_rows.append({
            "Algorithm": algorithm,
            **data["metrics"]
        })

    comparison_df = pd.DataFrame(comparison_rows)

    if not comparison_df.empty:

        comparison_df = comparison_df.sort_values(
            by="Performance Score (%)",
            ascending=False
        ).reset_index(drop=True)

        comparison_df.insert(
            0,
            "Rank",
            comparison_df["Performance Score (%)"]
            .rank(method="min", ascending=False)
            .astype(int)
        )

    st.session_state.what_if_data = {
        "all_results": all_results,
        "status_df": pd.DataFrame(status_rows),
        "comparison_df": comparison_df,
        "signature": current_signature
    }

    status.success(
        "Algorithm evaluation completed."
    )

    progress.progress(1.0)


# --------------------------------------------------
# 8. DISPLAY EXECUTION STATUS
# --------------------------------------------------

if "what_if_data" not in st.session_state:

    st.info(
        "Click Run Explainable AI Analysis to evaluate all six algorithms."
    )

elif st.session_state.what_if_data["signature"] != current_signature:

    st.warning(
        "The configuration has changed. "
        "Run the analysis again to update the recommendation."
    )

else:

    data = st.session_state.what_if_data

    all_results = data["all_results"]
    status_df = data["status_df"]
    comparison_df = data["comparison_df"]

    st.divider()
    st.subheader("5. Algorithm Execution Status")

    st.dataframe(
        status_df,
        hide_index=True,
        width="stretch"
    )

    success_count = len(all_results)
    failed_count = len(ALGORITHMS) - success_count

    col1, col2 = st.columns(2)

    col1.metric(
        "Successfully Executed",
        success_count
    )

    col2.metric(
        "Failed Algorithms",
        failed_count
    )

    if failed_count > 0:

        st.warning(
            "Some algorithms failed. Check their error messages "
            "in the execution status table."
        )

    # --------------------------------------------------
    # 9. ALGORITHM COMPARISON
    # --------------------------------------------------

    if not comparison_df.empty:

        st.divider()
        st.subheader("6. Complete Algorithm Comparison")

        st.dataframe(
            comparison_df,
            hide_index=True,
            width="stretch"
        )

        st.bar_chart(
            comparison_df.set_index("Algorithm")[
                "Performance Score (%)"
            ]
        )

        # --------------------------------------------------
        # 10. BEST ALGORITHM RECOMMENDATION
        # --------------------------------------------------

        st.divider()

        st.subheader(
            "7. Explainable AI - Best Algorithm Recommendation"
        )

        best_score = comparison_df[
            "Performance Score (%)"
        ].max()

        winners = comparison_df[
            comparison_df["Performance Score (%)"] == best_score
        ]

        best_algorithms = winners["Algorithm"].tolist()

        st.success(
            "Recommended Algorithm(s): "
            + ", ".join(best_algorithms)
        )

        best_algorithm = best_algorithms[0]

        best_metrics = all_results[
            best_algorithm
        ]["metrics"]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Best Performance Score",
            f"{best_score:.2f}%"
        )

        col2.metric(
            "Allocation Success",
            f"{best_metrics['Success Rate (%)']:.2f}%"
        )

        col3.metric(
            "Unallocated Workloads",
            best_metrics["Unallocated"]
        )

        # --------------------------------------------------
        # 11. EXPLANATION
        # --------------------------------------------------

        st.markdown("#### Why was this algorithm recommended?")

        for algorithm in best_algorithms:

            metrics = all_results[algorithm]["metrics"]

            st.write(f"**{algorithm}**")

            st.write(
                f"- Allocation success: "
                f"{metrics['Success Rate (%)']}%"
            )

            st.write(
                f"- Average resource utilization: "
                f"{metrics['Average Utilization (%)']}%"
            )

            st.write(
                f"- Load balance: "
                f"{metrics['Load Balance Score (%)']}%"
            )

            st.write(
                f"- Resource wastage: "
                f"{metrics['Resource Wastage (%)']}%"
            )

            st.write(
                f"- Execution time: "
                f"{metrics['Execution Time (seconds)']} seconds"
            )

            st.write(
                f"- Algorithm strategy: "
                f"{algorithm_descriptions[algorithm]}"
            )

        st.info(
            "The recommendation is based on a weighted, rule-based "
            "Explainable AI scoring method. It is not a trained "
            "machine-learning model."
        )

        # --------------------------------------------------
        # 12. WHY OTHER ALGORITHMS WERE NOT SELECTED
        # --------------------------------------------------

        st.markdown("#### Why were other algorithms not recommended?")

        for _, row in comparison_df.iterrows():

            algorithm = row["Algorithm"]

            if algorithm not in best_algorithms:

                difference = (
                    best_score -
                    row["Performance Score (%)"]
                )

                st.write(
                    f"**{algorithm}:** Scored "
                    f"{difference:.2f} percentage points below "
                    f"the highest-performing algorithm."
                )

        # --------------------------------------------------
        # 13. INDIVIDUAL METRIC COMPARISON
        # --------------------------------------------------

        st.divider()
        st.subheader("8. Detailed Metric Comparison")

        metric_options = [
            "Success Rate (%)",
            "CPU Utilization (%)",
            "RAM Utilization (%)",
            "Average Utilization (%)",
            "Load Balance Score (%)",
            "Resource Wastage (%)",
            "Performance Score (%)",
            "Execution Time (seconds)"
        ]

        selected_metric = st.selectbox(
            "Select performance metric",
            metric_options
        )

        st.bar_chart(
            comparison_df.set_index("Algorithm")[
                selected_metric
            ]
        )

        # --------------------------------------------------
        # 14. ALGORITHM-WISE DETAILS
        # --------------------------------------------------

        st.divider()
        st.subheader("9. Algorithm-wise Analysis")

        for _, row in comparison_df.iterrows():

            algorithm = row["Algorithm"]
            metrics = all_results[algorithm]["metrics"]

            with st.expander(
                f"Rank {int(row['Rank'])} - {algorithm}"
            ):

                st.write(
                    f"**Strategy:** "
                    f"{algorithm_descriptions[algorithm]}"
                )

                st.write(
                    f"**Allocated workloads:** "
                    f"{metrics['Allocated']}"
                )

                st.write(
                    f"**Unallocated workloads:** "
                    f"{metrics['Unallocated']}"
                )

                st.write(
                    f"**Success rate:** "
                    f"{metrics['Success Rate (%)']}%"
                )

                st.write(
                    f"**CPU utilization:** "
                    f"{metrics['CPU Utilization (%)']}%"
                )

                st.write(
                    f"**RAM utilization:** "
                    f"{metrics['RAM Utilization (%)']}%"
                )

                st.write(
                    f"**Load balance:** "
                    f"{metrics['Load Balance Score (%)']}%"
                )

                st.write(
                    f"**Resource wastage:** "
                    f"{metrics['Resource Wastage (%)']}%"
                )

                st.write(
                    f"**Performance score:** "
                    f"{metrics['Performance Score (%)']}%"
                )

                st.write(
                    f"**Execution time:** "
                    f"{metrics['Execution Time (seconds)']} seconds"
                )

                if algorithm in best_algorithms:

                    st.success(
                        "Recommended for this scenario."
                    )

                else:

                    st.info(
                        "Not selected as the highest-performing strategy "
                        "for this scenario."
                    )

        # --------------------------------------------------
        # 15. ALLOCATION DETAILS
        # --------------------------------------------------

        st.divider()
        st.subheader("10. Workload Allocation Comparison")

        selected_algorithm = st.selectbox(
            "Select algorithm to view allocation details",
            list(all_results.keys())
        )

        selected_result = all_results[
            selected_algorithm
        ]["result"]

        st.write(
            f"Allocation details for {selected_algorithm}"
        )

        if selected_result.get("allocations"):

            st.dataframe(
                pd.DataFrame(selected_result["allocations"]),
                hide_index=True,
                width="stretch"
            )

        else:

            st.warning("No workloads were allocated.")

        st.write(
            "Unallocated workloads:",
            selected_result.get("unallocated", [])
        )

        # --------------------------------------------------
        # 16. DOWNLOAD REPORT
        # --------------------------------------------------

        st.divider()
        st.subheader("11. Download Comparison Report")

        csv = comparison_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Algorithm Comparison Report",
            data=csv,
            file_name="what_if_algorithm_comparison.csv",
            mime="text/csv",
            width="stretch"
        )

    else:

        st.error(
            "No algorithm completed successfully. "
            "Check the execution status table."
        )

    st.info(
        "What-If Analysis uses temporary copies of the current VM "
        "and workload inputs. Your original configuration is not modified."
    )

st.divider()

st.caption(
    "Cloud Resource Allocation - Dynamic Explainable AI "
    "Algorithm Recommendation System"
)
