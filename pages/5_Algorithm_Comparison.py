
import streamlit as st
import pandas as pd
import plotly.express as px
import time

from simulation.engine import run_allocation
from simulation.sample_data import SAMPLE_VMS, SAMPLE_WORKLOADS
from utils.theme import apply_theme

st.set_page_config(
    page_title="Algorithm Comparison",
    page_icon="🏆",
    layout="wide"
)

apply_theme()

st.title("ALGORITHM COMPARISON")
st.caption("Compare six cloud resource allocation algorithms using performance metrics and Explainable AI.")

ALGORITHMS = [
    "First Fit",
    "Best Fit",
    "NSGA-II",
    "PSO",
    "ACO",
    "GWO"
]

# --------------------------------------------------
# SESSION DATA
# --------------------------------------------------

if "vms" not in st.session_state:
    st.session_state.vms = [dict(vm) for vm in SAMPLE_VMS]

if "workloads" not in st.session_state:
    st.session_state.workloads = [
        dict(w) for w in SAMPLE_WORKLOADS
    ]

vms = [dict(vm) for vm in st.session_state.vms]
workloads = [dict(w) for w in st.session_state.workloads]

if not vms or not workloads:
    st.warning("Please configure virtual machines and workloads first.")
    st.stop()

total_cpu = sum(vm["cpu"] for vm in vms)
total_ram = sum(vm["ram"] for vm in vms)

total_required_cpu = sum(w["cpu"] for w in workloads)
total_required_ram = sum(w["ram"] for w in workloads)

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

st.subheader("Comparison Configuration")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Virtual Machines", len(vms))
c2.metric("Total Workloads", len(workloads))
c3.metric("Total CPU Capacity", total_cpu)
c4.metric("Total RAM Capacity", f"{total_ram} GB")

c5, c6 = st.columns(2)

c5.metric("CPU Required", total_required_cpu)
c6.metric("RAM Required", f"{total_required_ram} GB")

with st.expander("View Virtual Machine Configuration"):
    st.dataframe(
        pd.DataFrame(vms),
        hide_index=True,
        width="stretch"
    )

with st.expander("View Workload Configuration"):
    st.dataframe(
        pd.DataFrame(workloads),
        hide_index=True,
        width="stretch"
    )

# --------------------------------------------------
# METRIC CALCULATION
# --------------------------------------------------

def calculate_metrics(algorithm, result, workloads, vms):

    workload_map = {
        w["workload_id"]: w for w in workloads
    }

    vm_usage = {
        vm["vm_id"]: {
            "cpu": 0,
            "ram": 0,
            "count": 0
        }
        for vm in vms
    }

    vm_map = {
        vm["vm_id"]: vm for vm in vms
    }

    allocated_ids = set()
    invalid_allocations = []

    allocations = result.get("allocations", [])

    # Validate and calculate allocations
    for allocation in allocations:

        wid = allocation.get("workload_id")
        vm_id = allocation.get("vm_id")

        if wid not in workload_map:
            invalid_allocations.append(str(wid))
            continue

        if vm_id not in vm_usage:
            invalid_allocations.append(str(wid))
            continue

        if wid in allocated_ids:
            invalid_allocations.append(str(wid))
            continue

        workload = workload_map[wid]
        vm = vm_map[vm_id]

        new_cpu = vm_usage[vm_id]["cpu"] + workload["cpu"]
        new_ram = vm_usage[vm_id]["ram"] + workload["ram"]

        # Check VM capacity
        if new_cpu > vm["cpu"] or new_ram > vm["ram"]:
            invalid_allocations.append(str(wid))
            continue

        allocated_ids.add(wid)

        vm_usage[vm_id]["cpu"] = new_cpu
        vm_usage[vm_id]["ram"] = new_ram
        vm_usage[vm_id]["count"] += 1

    total_workloads = len(workloads)
    allocated = len(allocated_ids)
    unallocated = total_workloads - allocated

    success_rate = (
        allocated / total_workloads * 100
        if total_workloads else 0
    )

    used_cpu = sum(
        usage["cpu"] for usage in vm_usage.values()
    )

    used_ram = sum(
        usage["ram"] for usage in vm_usage.values()
    )

    cpu_utilization = (
        used_cpu / total_cpu * 100
        if total_cpu else 0
    )

    ram_utilization = (
        used_ram / total_ram * 100
        if total_ram else 0
    )

    cpu_values = []
    ram_values = []

    vm_details = []

    for vm in vms:

        usage = vm_usage[vm["vm_id"]]

        cpu_percent = (
            usage["cpu"] / vm["cpu"] * 100
            if vm["cpu"] else 0
        )

        ram_percent = (
            usage["ram"] / vm["ram"] * 100
            if vm["ram"] else 0
        )

        cpu_values.append(cpu_percent)
        ram_values.append(ram_percent)

        vm_details.append({
            "Algorithm": algorithm,
            "VM ID": vm["vm_id"],
            "CPU Used": usage["cpu"],
            "CPU Capacity": vm["cpu"],
            "CPU Utilization (%)": round(cpu_percent, 2),
            "RAM Used": usage["ram"],
            "RAM Capacity": vm["ram"],
            "RAM Utilization (%)": round(ram_percent, 2),
            "Workloads Allocated": usage["count"]
        })

    avg_vm_cpu = (
        sum(cpu_values) / len(cpu_values)
        if cpu_values else 0
    )

    avg_vm_ram = (
        sum(ram_values) / len(ram_values)
        if ram_values else 0
    )

    max_vm_cpu = max(cpu_values, default=0)
    max_vm_ram = max(ram_values, default=0)

    def calculate_spread(values):

        if not values:
            return 0

        average = sum(values) / len(values)

        return sum(
            abs(value - average)
            for value in values
        ) / len(values)

    load_imbalance = (
        calculate_spread(cpu_values)
        + calculate_spread(ram_values)
    ) / 2

    # Resource wastage is the average unused CPU and RAM capacity.
    cpu_wastage = max(0, 100 - cpu_utilization)
    ram_wastage = max(0, 100 - ram_utilization)

    resource_wastage = (
        cpu_wastage + ram_wastage
    ) / 2

    return {
        "Algorithm": algorithm,
        "Allocated": allocated,
        "Unallocated": unallocated,
        "Success Rate (%)": round(success_rate, 2),
        "CPU Utilization (%)": round(cpu_utilization, 2),
        "RAM Utilization (%)": round(ram_utilization, 2),
        "Average VM CPU (%)": round(avg_vm_cpu, 2),
        "Average VM RAM (%)": round(avg_vm_ram, 2),
        "Maximum VM CPU (%)": round(max_vm_cpu, 2),
        "Maximum VM RAM (%)": round(max_vm_ram, 2),
        "Load Imbalance (%)": round(load_imbalance, 2),
        "CPU Wastage (%)": round(cpu_wastage, 2),
        "RAM Wastage (%)": round(ram_wastage, 2),
        "Resource Wastage (%)": round(resource_wastage, 2),
        "Invalid Allocations": len(invalid_allocations),
        "vm_details": vm_details
    }


# --------------------------------------------------
# RUN COMPARISON
# --------------------------------------------------

st.divider()
st.subheader("Run Algorithm Comparison")

if st.button(
    "🚀 Run All Algorithm Comparisons",
    type="primary",
    width="stretch"
):

    comparison_results = []
    detailed_results = {}
    all_vm_details = []
    errors = {}

    progress = st.progress(0)
    status = st.empty()

    for index, algorithm in enumerate(ALGORITHMS):

        status.write(f"Running {algorithm}...")

        try:
            start_time = time.perf_counter()

            result = run_allocation(
                algorithm,
                [dict(w) for w in workloads],
                [dict(vm) for vm in vms]
            )

            execution_time = time.perf_counter() - start_time

            metrics = calculate_metrics(
                algorithm,
                result,
                workloads,
                vms
            )

            metrics["Execution Time (seconds)"] = round(
                execution_time, 8
            )

            all_vm_details.extend(metrics["vm_details"])

            comparison_results.append({
                key: value
                for key, value in metrics.items()
                if key != "vm_details"
            })

            detailed_results[algorithm] = result

        except Exception as error:
            errors[algorithm] = str(error)

        progress.progress((index + 1) / len(ALGORITHMS))

    st.session_state.comparison_results = comparison_results
    st.session_state.detailed_results = detailed_results
    st.session_state.vm_comparison_details = all_vm_details
    st.session_state.comparison_errors = errors

    st.session_state.comparison_signature = (
        tuple(
            (vm["vm_id"], vm["cpu"], vm["ram"])
            for vm in vms
        ),
        tuple(
            (w["workload_id"], w["cpu"], w["ram"])
            for w in workloads
        )
    )

    status.empty()
    st.success("Algorithm comparison completed!")

    if errors:
        st.warning("Some algorithms could not complete.")
        for name, error in errors.items():
            st.error(f"{name}: {error}")

# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

current_signature = (
    tuple(
        (vm["vm_id"], vm["cpu"], vm["ram"])
        for vm in vms
    ),
    tuple(
        (w["workload_id"], w["cpu"], w["ram"])
        for w in workloads
    )
)

if (
    "comparison_results" in st.session_state
    and st.session_state.get("comparison_signature") != current_signature
):
    st.warning(
        "VM or workload configuration has changed. "
        "Run the comparison again to get updated results."
    )

elif (
    "comparison_results" in st.session_state
    and st.session_state.comparison_results
):

    comparison_df = pd.DataFrame(
        st.session_state.comparison_results
    )

    display_columns = [
        "Algorithm",
        "Allocated",
        "Unallocated",
        "Success Rate (%)",
        "CPU Utilization (%)",
        "RAM Utilization (%)",
        "Load Imbalance (%)",
        "Resource Wastage (%)",
        "Execution Time (seconds)"
    ]

    st.divider()
    st.subheader("Algorithm Performance Comparison")

    st.dataframe(
        comparison_df[display_columns],
        hide_index=True,
        width="stretch"
    )

    # --------------------------------------------------
    # BEST ALGORITHM RANKING
    # --------------------------------------------------

    st.divider()
    st.subheader("🏆 Explainable AI - Best Algorithm Recommendation")

    ranking_df = comparison_df.copy()

    ranking_df["Success Score"] = (
        ranking_df["Success Rate (%)"] / 100
    )

    max_imbalance = ranking_df["Load Imbalance (%)"].max()

    if max_imbalance > 0:
        ranking_df["Balance Score"] = (
            1 - ranking_df["Load Imbalance (%)"] / max_imbalance
        )
    else:
        ranking_df["Balance Score"] = 1.0

    ranking_df["Peak CPU Score"] = (
        1 - ranking_df["Maximum VM CPU (%)"] / 100
    ).clip(lower=0)

    ranking_df["Peak RAM Score"] = (
        1 - ranking_df["Maximum VM RAM (%)"] / 100
    ).clip(lower=0)

    ranking_df["Overall Score (%)"] = (
        ranking_df["Success Score"] * 50
        + ranking_df["Balance Score"] * 25
        + ranking_df["Peak CPU Score"] * 12.5
        + ranking_df["Peak RAM Score"] * 12.5
    )

    ranking_df["Overall Score (%)"] = (
        ranking_df["Overall Score (%)"].round(2)
    )

    ranking_df = ranking_df.sort_values(
        by=[
            "Overall Score (%)",
            "Success Rate (%)",
            "Load Imbalance (%)"
        ],
        ascending=[False, False, True]
    ).reset_index(drop=True)

    ranking_df.insert(
        0,
        "Rank",
        range(1, len(ranking_df) + 1)
    )

    st.dataframe(
        ranking_df[
            [
                "Rank",
                "Algorithm",
                "Success Rate (%)",
                "Load Imbalance (%)",
                "Resource Wastage (%)",
                "Execution Time (seconds)",
                "Overall Score (%)"
            ]
        ],
        hide_index=True,
        width="stretch"
    )

    # Detect ties
    highest_score = ranking_df["Overall Score (%)"].max()

    winners = ranking_df[
        ranking_df["Overall Score (%)"] == highest_score
    ]

    if len(winners) == 1:

        best = winners.iloc[0]

        st.success(
            f"Recommended Algorithm: {best['Algorithm']}"
        )

        st.metric(
            "Overall Performance Score",
            f"{best['Overall Score (%)']:.2f}%"
        )

        st.write(
            f"**Explanation:** {best['Algorithm']} achieved "
            f"{best['Success Rate (%)']}% allocation success, "
            f"{best['Load Imbalance (%)']}% load imbalance, "
            f"and {best['Resource Wastage (%)']}% resource wastage."
        )

    else:

        st.info(
            "Multiple algorithms achieved the same highest overall score."
        )

        st.write(
            "Tied algorithms: "
            + ", ".join(winners["Algorithm"].tolist())
        )

    st.caption(
        "Scoring method: Success 50%, load balance 25%, "
        "peak CPU headroom 12.5%, peak RAM headroom 12.5%. "
        "Execution time is displayed separately and is not included "
        "in the weighted score. This is a rule-based recommendation, "
        "not a trained machine-learning model."
    )

    # --------------------------------------------------
    # PERFORMANCE CHARTS
    # --------------------------------------------------

    st.divider()
    st.subheader("Performance Visualization")

    col1, col2 = st.columns(2)

    with col1:

        fig1 = px.bar(
            comparison_df,
            x="Algorithm",
            y="Success Rate (%)",
            color="Algorithm",
            title="Algorithm Success Rate"
        )

        fig1.update_layout(showlegend=False)

        st.plotly_chart(
            fig1,
            width="stretch"
        )

    with col2:

        fig2 = px.bar(
            comparison_df,
            x="Algorithm",
            y=[
                "CPU Utilization (%)",
                "RAM Utilization (%)"
            ],
            barmode="group",
            title="CPU and RAM Utilization"
        )

        st.plotly_chart(
            fig2,
            width="stretch"
        )

    col3, col4 = st.columns(2)

    with col3:

        fig3 = px.bar(
            comparison_df,
            x="Algorithm",
            y="Execution Time (seconds)",
            color="Algorithm",
            title="Algorithm Execution Time"
        )

        fig3.update_layout(showlegend=False)

        st.plotly_chart(
            fig3,
            width="stretch"
        )

    with col4:

        fig4 = px.bar(
            comparison_df,
            x="Algorithm",
            y="Load Imbalance (%)",
            color="Algorithm",
            title="Load Imbalance Comparison"
        )

        fig4.update_layout(showlegend=False)

        st.plotly_chart(
            fig4,
            width="stretch"
        )

    # --------------------------------------------------
    # RESOURCE WASTAGE
    # --------------------------------------------------

    st.divider()
    st.subheader("Resource Wastage Comparison")

    wastage_df = comparison_df[
        [
            "Algorithm",
            "CPU Wastage (%)",
            "RAM Wastage (%)"
        ]
    ]

    wastage_fig = px.bar(
        wastage_df,
        x="Algorithm",
        y=[
            "CPU Wastage (%)",
            "RAM Wastage (%)"
        ],
        barmode="group",
        title="Unused CPU and RAM Capacity"
    )

    st.plotly_chart(
        wastage_fig,
        width="stretch"
    )

    # --------------------------------------------------
    # VM-WISE COMPARISON
    # --------------------------------------------------

    st.divider()
    st.subheader("VM-Wise Resource Utilization")

    vm_df = pd.DataFrame(
        st.session_state.vm_comparison_details
    )

    if not vm_df.empty:

        selected_algorithm = st.selectbox(
            "Select Algorithm",
            vm_df["Algorithm"].unique().tolist()
        )

        selected_vm_df = vm_df[
            vm_df["Algorithm"] == selected_algorithm
        ]

        st.dataframe(
            selected_vm_df,
            hide_index=True,
            width="stretch"
        )

        vm_col1, vm_col2 = st.columns(2)

        with vm_col1:

            cpu_fig = px.bar(
                selected_vm_df,
                x="VM ID",
                y="CPU Utilization (%)",
                title=f"{selected_algorithm} - VM CPU Utilization",
                text_auto=True
            )

            st.plotly_chart(
                cpu_fig,
                width="stretch"
            )

        with vm_col2:

            ram_fig = px.bar(
                selected_vm_df,
                x="VM ID",
                y="RAM Utilization (%)",
                title=f"{selected_algorithm} - VM RAM Utilization",
                text_auto=True
            )

            st.plotly_chart(
                ram_fig,
                width="stretch"
            )

    # --------------------------------------------------
    # DETAILED ALLOCATION RESULTS
    # --------------------------------------------------

    st.divider()
    st.subheader("Detailed Allocation Results")

    for algorithm, result in st.session_state.detailed_results.items():

        with st.expander(f"{algorithm} Allocation Details"):

            allocations = result.get("allocations", [])
            unallocated = result.get("unallocated", [])

            st.write("Allocated Workloads")

            if allocations:

                st.dataframe(
                    pd.DataFrame(allocations),
                    hide_index=True,
                    width="stretch"
                )

            else:
                st.info("No workloads allocated.")

            st.write("Unallocated Workloads")

            if unallocated:
                st.warning(", ".join(map(str, unallocated)))
            else:
                st.success("All workloads allocated.")

    # --------------------------------------------------
    # DOWNLOAD REPORT
    # --------------------------------------------------

    st.divider()
    st.subheader("Download Comparison Report")

    csv_data = comparison_df[display_columns].to_csv(
        index=False
    )

    st.download_button(
        "📥 Download Comparison Report",
        data=csv_data,
        file_name="algorithm_comparison_report.csv",
        mime="text/csv"
    )

    ranking_csv = ranking_df.to_csv(index=False)

    st.download_button(
        "📥 Download Algorithm Ranking",
        data=ranking_csv,
        file_name="algorithm_ranking_report.csv",
        mime="text/csv"
    )

else:

    st.info(
        "Click Run All Algorithm Comparisons to view results."
    )
