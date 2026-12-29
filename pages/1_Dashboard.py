
import streamlit as st
import pandas as pd
import plotly.express as px

from simulation.sample_data import SAMPLE_VMS, SAMPLE_WORKLOADS
from utils.theme import apply_theme

apply_theme()

# Initialize data
if "vms" not in st.session_state:
    st.session_state.vms = [dict(vm) for vm in SAMPLE_VMS]

if "workloads" not in st.session_state:
    st.session_state.workloads = [dict(w) for w in SAMPLE_WORKLOADS]

vms = st.session_state.vms
workloads = st.session_state.workloads

# Dashboard heading
st.title("CLOUD RESOURCE ALLOCATION")
st.caption("Strategy Evaluation and Simulation Dashboard")

st.divider()

# Calculate resource totals
total_vms = len(vms)
total_workloads = len(workloads)
total_cpu = sum(vm["cpu"] for vm in vms)
total_ram = sum(vm["ram"] for vm in vms)

# Overview metrics
st.subheader("System Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Virtual Machines", total_vms)
col2.metric("Total Workloads", total_workloads)
col3.metric("Total CPU Cores", total_cpu)
col4.metric("Total RAM (GB)", total_ram)

st.divider()

# Latest simulation
st.subheader("Latest Simulation")

if "last_result" in st.session_state:

    result = st.session_state.last_result

    allocated = len(result.get("allocations", []))
    unallocated = len(result.get("unallocated", []))

    success_rate = (
        allocated / total_workloads * 100
        if total_workloads else 0
    )

    a, b, c = st.columns(3)

    a.metric("Allocated Workloads", allocated)
    b.metric("Unallocated Workloads", unallocated)
    c.metric("Success Rate", f"{success_rate:.1f}%")

    if "last_algorithm" in st.session_state:
        st.info(
            f"Last executed algorithm: "
            f"{st.session_state.last_algorithm}"
        )

    if result.get("allocations"):
        st.write("Allocation Details")

        allocation_df = pd.DataFrame(result["allocations"])

        st.dataframe(
            allocation_df,
            hide_index=True,
            width="stretch"
        )

else:
    st.info(
        "No simulation results available yet. "
        "Open Algorithm Simulation and run an algorithm."
    )

st.divider()

# Resource configuration
st.subheader("Resource Configuration")

left, right = st.columns(2)

with left:
    st.write("Virtual Machine Resources")

    st.dataframe(
        pd.DataFrame(vms),
        hide_index=True,
        width="stretch"
    )

with right:
    st.write("Workload Requirements")

    st.dataframe(
        pd.DataFrame(workloads),
        hide_index=True,
        width="stretch"
    )

# VM resource chart
st.subheader("Virtual Machine CPU and RAM Capacity")

vm_df = pd.DataFrame(vms)

if not vm_df.empty:
    chart_df = vm_df.melt(
        id_vars="vm_id",
        value_vars=["cpu", "ram"],
        var_name="Resource",
        value_name="Capacity"
    )

    fig = px.bar(
        chart_df,
        x="vm_id",
        y="Capacity",
        color="Resource",
        barmode="group",
        title="Resource Capacity per Virtual Machine",
        color_discrete_map={
            "cpu": "#FF3333",
            "ram": "#D4AF37"
        }
    )

    st.plotly_chart(fig, width="stretch")

st.divider()

# Available algorithms
st.subheader("Available Allocation Algorithms")

algorithm_data = pd.DataFrame({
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
        "Evolutionary Optimization",
        "Swarm Intelligence",
        "Swarm Intelligence",
        "Swarm Intelligence"
    ]
})

st.dataframe(
    algorithm_data,
    hide_index=True,
    width="stretch"
)

st.caption(
    "Cloud Resource Allocation Strategy Evaluation and Simulation Platform"
)
