
import streamlit as st
import pandas as pd
import plotly.express as px

from simulation.engine import run_allocation
from simulation.sample_data import SAMPLE_VMS, SAMPLE_WORKLOADS
from utils.theme import apply_theme

st.set_page_config(
    page_title="Cloud Resource Allocation",
    page_icon="☁️",
    layout="wide"
)

apply_theme()

# Dashboard heading
st.title("CLOUD RESOURCE ALLOCATION")
st.caption("Strategy Evaluation and Simulation Platform")

st.divider()

# Initialize project data
if "vms" not in st.session_state:
    st.session_state.vms = [dict(x) for x in SAMPLE_VMS]

if "workloads" not in st.session_state:
    st.session_state.workloads = [dict(x) for x in SAMPLE_WORKLOADS]

vms = st.session_state.vms
workloads = st.session_state.workloads

# Dashboard overview
st.subheader("Dashboard Overview")

total_vms = len(vms)
total_workloads = len(workloads)
total_cpu = sum(vm["cpu"] for vm in vms)
total_ram = sum(vm["ram"] for vm in vms)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Virtual Machines", total_vms)
col2.metric("Total Workloads", total_workloads)
col3.metric("Available CPU Cores", total_cpu)
col4.metric("Available RAM (GB)", total_ram)

st.divider()

# Resource configuration
st.subheader("Resource Configuration")

left, right = st.columns(2)

with left:
    st.markdown("### Virtual Machines")
    st.dataframe(
        pd.DataFrame(vms),
        hide_index=True,
        width="stretch"
    )

with right:
    st.markdown("### Workloads")
    st.dataframe(
        pd.DataFrame(workloads),
        hide_index=True,
        width="stretch"
    )

st.divider()

# Algorithm selection
st.subheader("Allocation Strategy")

algorithms = [
    "First Fit",
    "Best Fit",
    "NSGA-II",
    "PSO",
    "ACO",
    "GWO"
]

algorithm = st.selectbox(
    "Select an allocation algorithm",
    algorithms
)

descriptions = {
    "First Fit": "Allocates each workload to the first VM with sufficient resources.",
    "Best Fit": "Selects a suitable VM that minimizes the remaining resource space.",
    "NSGA-II": "Uses multi-objective evolutionary optimization.",
    "PSO": "Uses particle swarm optimization to search for suitable allocations.",
    "ACO": "Uses ant colony optimization and pheromone-based search.",
    "GWO": "Uses grey wolf optimization to search for better allocations."
}

st.info(descriptions[algorithm])

if st.button("Run Allocation Simulation", type="primary", width="stretch"):

    try:
        result = run_allocation(
            algorithm,
            workloads,
            vms
        )

        st.session_state.last_result = result
        st.session_state.last_algorithm = algorithm

    except Exception as error:
        st.error(f"Simulation error: {error}")

# Display simulation results
if "last_result" in st.session_state:

    result = st.session_state.last_result
    selected_algorithm = st.session_state.last_algorithm

    allocations = result.get("allocations", [])
    unallocated = result.get("unallocated", [])

    allocated_count = len(allocations)
    total = len(workloads)

    success_rate = (
        allocated_count / total * 100
        if total else 0
    )

    allocated_ids = {
        item["workload_id"] for item in allocations
    }

    used_cpu = sum(
        workload["cpu"]
        for workload in workloads
        if workload["workload_id"] in allocated_ids
    )

    used_ram = sum(
        workload["ram"]
        for workload in workloads
        if workload["workload_id"] in allocated_ids
    )

    cpu_utilization = (
        used_cpu / total_cpu * 100
        if total_cpu else 0
    )

    ram_utilization = (
        used_ram / total_ram * 100
        if total_ram else 0
    )

    st.divider()
    st.subheader(f"Simulation Results - {selected_algorithm}")

    a, b, c = st.columns(3)

    a.metric("Allocated Workloads", f"{allocated_count}/{total}")
    b.metric("Unallocated Workloads", len(unallocated))
    c.metric("Allocation Success", f"{success_rate:.1f}%")

    st.subheader("Resource Utilization")

    x, y = st.columns(2)

    x.metric("CPU Utilization", f"{cpu_utilization:.2f}%")
    y.metric("RAM Utilization", f"{ram_utilization:.2f}%")

    st.subheader("Workload Allocation Details")

    if allocations:
        allocation_df = pd.DataFrame(allocations)

        st.dataframe(
            allocation_df,
            hide_index=True,
            width="stretch"
        )

        counts = (
            allocation_df["vm_id"]
            .value_counts()
            .rename_axis("Virtual Machine")
            .reset_index(name="Workloads")
        )

        fig = px.bar(
            counts,
            x="Virtual Machine",
            y="Workloads",
            title="Workloads Assigned to Each VM",
            color="Workloads",
            color_continuous_scale=["#B8860B", "#FF3333"]
        )

        st.plotly_chart(fig, width="stretch")

    if unallocated:
        st.warning(
            "Unallocated workloads: " +
            ", ".join(map(str, unallocated))
        )
    else:
        st.success("All workloads were allocated successfully!")

    # Download report
    if allocations:
        st.download_button(
            "Download Allocation Report",
            data=pd.DataFrame(allocations).to_csv(index=False),
            file_name="cloud_allocation_report.csv",
            mime="text/csv"
        )

else:
    st.info("Select an algorithm and click Run Allocation Simulation.")

st.divider()

# Algorithm information
st.subheader("Available Algorithms")

algorithm_info = pd.DataFrame({
    "Algorithm": [
        "First Fit",
        "Best Fit",
        "NSGA-II",
        "PSO",
        "ACO",
        "GWO"
    ],
    "Category": [
        "Heuristic",
        "Heuristic",
        "Evolutionary",
        "Swarm Intelligence",
        "Swarm Intelligence",
        "Swarm Intelligence"
    ]
})

st.dataframe(
    algorithm_info,
    hide_index=True,
    width="stretch"
)

st.caption("Cloud Resource Allocation Strategy Evaluation and Simulation Platform")
