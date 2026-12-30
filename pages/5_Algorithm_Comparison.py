
import streamlit as st
import pandas as pd
import plotly.express as px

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
st.caption("Compare six cloud resource allocation algorithms.")

# --------------------------------------------------
# SESSION DATA
# --------------------------------------------------

if "vms" not in st.session_state:
    st.session_state.vms = [dict(vm) for vm in SAMPLE_VMS]

if "workloads" not in st.session_state:
    st.session_state.workloads = [dict(w) for w in SAMPLE_WORKLOADS]

vms = [dict(vm) for vm in st.session_state.vms]
workloads = [dict(w) for w in st.session_state.workloads]

algorithms = [
    "First Fit",
    "Best Fit",
    "NSGA-II",
    "PSO",
    "ACO",
    "GWO"
]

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

with st.expander("View Workload Configuration"):
    st.dataframe(
        pd.DataFrame(workloads),
        use_container_width=True,
        hide_index=True
    )

# --------------------------------------------------
# METRIC CALCULATION
# --------------------------------------------------

def calculate_metrics(algorithm, result, workloads, vms):

    allocations = result.get("allocations", [])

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

    allocated_ids = set()

    for allocation in allocations:

        wid = allocation["workload_id"]
        vm_id = allocation["vm_id"]

        if wid not in workload_map:
            continue

        if wid in allocated_ids or vm_id not in vm_usage:
            continue

        workload = workload_map[wid]

        allocated_ids.add(wid)

        vm_usage[vm_id]["cpu"] += workload["cpu"]
        vm_usage[vm_id]["ram"] += workload["ram"]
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

    # Overall resource utilization
    cpu_utilization = (
        used_cpu / total_cpu * 100
        if total_cpu else 0
    )

    ram_utilization = (
        used_ram / total_ram * 100
        if total_ram else 0
    )

    # Individual VM utilization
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

    # Average utilization across VMs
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

    # Load imbalance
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
    use_container_width=True
):

    comparison_results = []
    detailed_results = {}
    all_vm_details = []

    progress = st.progress(0)

    for index, algorithm in enumerate(algorithms):

        result = run_allocation(
            algorithm,
            [dict(w) for w in workloads],
            [dict(vm) for vm in vms]
        )

        metrics = calculate_metrics(
            algorithm,
            result,
            workloads,
            vms
        )

        all_vm_details.extend(metrics["vm_details"])

        comparison_results.append({
            key: value
            for key, value in metrics.items()
            if key != "vm_details"
        })

        detailed_results[algorithm] = result

        progress.progress((index + 1) / len(algorithms))

    st.session_state.comparison_results = comparison_results
    st.session_state.detailed_results = detailed_results
    st.session_state.vm_comparison_details = all_vm_details

    st.success("All algorithm comparisons completed!")

# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

if "comparison_results" in st.session_state:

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
        "Average VM CPU (%)",
        "Average VM RAM (%)",
        "Maximum VM CPU (%)",
        "Maximum VM RAM (%)",
        "Load Imbalance (%)"
    ]

    st.divider()
    st.subheader("Algorithm Performance Comparison")

    st.dataframe(
        comparison_df[display_columns],
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------
    # BEST ALGORITHM RANKING
    # --------------------------------------------------

    st.divider()
    st.subheader("🏆 Best Algorithm Recommendation")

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
                "Overall Score (%)"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    best = ranking_df.iloc[0]

    st.success(
        f"Recommended Algorithm: {best['Algorithm']}"
    )

    st.metric(
        "Overall Performance Score",
        f"{best['Overall Score (%)']:.2f}%"
    )

    st.write(
        f"**Reason:** {best['Algorithm']} achieved "
        f"{best['Success Rate (%)']}% success rate "
        f"with {best['Load Imbalance (%)']}% load imbalance."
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
            use_container_width=True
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
            title="Overall CPU and RAM Utilization"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

    col3, col4 = st.columns(2)

    with col3:

        fig3 = px.bar(
            comparison_df,
            x="Algorithm",
            y=[
                "Average VM CPU (%)",
                "Average VM RAM (%)"
            ],
            barmode="group",
            title="Average VM Resource Utilization"
        )

        st.plotly_chart(
            fig3,
            use_container_width=True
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
            use_container_width=True
        )

    # --------------------------------------------------
    # VM-WISE COMPARISON
    # --------------------------------------------------

    st.divider()
    st.subheader("VM-Wise Resource Utilization")

    vm_df = pd.DataFrame(
        st.session_state.vm_comparison_details
    )

    selected_algorithm = st.selectbox(
        "Select Algorithm",
        algorithms
    )

    selected_vm_df = vm_df[
        vm_df["Algorithm"] == selected_algorithm
    ]

    st.dataframe(
        selected_vm_df,
        use_container_width=True,
        hide_index=True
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
            use_container_width=True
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
            use_container_width=True
        )

    # --------------------------------------------------
    # DETAILED ALLOCATION RESULTS
    # --------------------------------------------------

    st.divider()
    st.subheader("Detailed Allocation Results")

    for algorithm in algorithms:

        with st.expander(f"{algorithm} Allocation Details"):

            result = st.session_state.detailed_results[algorithm]

            allocations = result.get("allocations", [])
            unallocated = result.get("unallocated", [])

            st.write("Allocated Workloads")

            if allocations:

                st.dataframe(
                    pd.DataFrame(allocations),
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("No workloads allocated.")

            st.write("Unallocated Workloads")

            if unallocated:
                st.write(", ".join(map(str, unallocated)))
            else:
                st.success("All workloads allocated.")

    # --------------------------------------------------
    # DOWNLOAD REPORT
    # --------------------------------------------------

    st.divider()

    csv_data = comparison_df[display_columns].to_csv(
        index=False
    )

    st.download_button(
        "📥 Download Comparison Report",
        data=csv_data,
        file_name="algorithm_comparison_report.csv",
        mime="text/csv"
    )

else:

    st.info(
        "Click Run All Algorithm Comparisons to view results."
    )
