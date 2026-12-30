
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

st.title("CLOUD RESOURCE ALLOCATION")
st.caption("Strategy Evaluation and Simulation Platform")
st.divider()

# Initialize project data
if "vms" not in st.session_state:
    st.session_state.vms = [dict(vm) for vm in SAMPLE_VMS]

if "workloads" not in st.session_state:
    st.session_state.workloads = [dict(w) for w in SAMPLE_WORKLOADS]

vms = st.session_state.vms
workloads = st.session_state.workloads

# Dashboard Overview
st.subheader("Dashboard Overview")

total_vms = len(vms)
total_workloads = len(workloads)
total_cpu = sum(vm["cpu"] for vm in vms)
total_ram = sum(vm["ram"] for vm in vms)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Virtual Machines", total_vms)
c2.metric("Total Workloads", total_workloads)
c3.metric("Available CPU Cores", total_cpu)
c4.metric("Available RAM (GB)", total_ram)

st.divider()

# Resource Configuration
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

# Workload Management
st.subheader("Workload Management")

add_tab, edit_tab, delete_tab = st.tabs([
    "Add Workload",
    "Edit Workload",
    "Delete Workload"
])

# Add Workload
with add_tab:
    with st.form("add_workload_form"):

        workload_id = st.text_input(
            "Workload ID",
            placeholder="WL-06"
        )

        cpu = st.number_input(
            "Required CPU Cores",
            min_value=1,
            value=2
        )

        ram = st.number_input(
            "Required RAM (GB)",
            min_value=1,
            value=4
        )

        add_button = st.form_submit_button(
            "Add Workload",
            type="primary"
        )

        if add_button:

            workload_id = workload_id.strip()

            existing_ids = [
                w["workload_id"]
                for w in st.session_state.workloads
            ]

            if not workload_id:
                st.error("Please enter a Workload ID.")

            elif workload_id in existing_ids:
                st.error("This Workload ID already exists.")

            else:
                st.session_state.workloads.append({
                    "workload_id": workload_id,
                    "cpu": cpu,
                    "ram": ram
                })

                st.session_state.pop("last_result", None)
                st.session_state.pop("last_algorithm", None)
                st.session_state.pop("comparison_results", None)
                st.session_state.pop("comparison_details", None)

                st.success(
                    f"{workload_id} added successfully!"
                )

                st.rerun()


# Edit Workload
with edit_tab:

    if st.session_state.workloads:

        workload_ids = [
            w["workload_id"]
            for w in st.session_state.workloads
        ]

        selected_id = st.selectbox(
            "Select Workload to Edit",
            workload_ids,
            key="edit_workload_select"
        )

        selected_workload = next(
            w for w in st.session_state.workloads
            if w["workload_id"] == selected_id
        )

        with st.form("edit_workload_form"):

            new_cpu = st.number_input(
                "Required CPU Cores",
                min_value=1,
                value=int(selected_workload["cpu"]),
                key="edit_cpu"
            )

            new_ram = st.number_input(
                "Required RAM (GB)",
                min_value=1,
                value=int(selected_workload["ram"]),
                key="edit_ram"
            )

            edit_button = st.form_submit_button(
                "Update Workload",
                type="primary"
            )

            if edit_button:

                selected_workload["cpu"] = new_cpu
                selected_workload["ram"] = new_ram

                st.session_state.pop("last_result", None)
                st.session_state.pop("last_algorithm", None)
                st.session_state.pop("comparison_results", None)
                st.session_state.pop("comparison_details", None)

                st.success(
                    f"{selected_id} updated successfully!"
                )

                st.rerun()

    else:
        st.info("No workloads available to edit.")


# Delete Workload
with delete_tab:

    if st.session_state.workloads:

        delete_id = st.selectbox(
            "Select Workload to Delete",
            [
                w["workload_id"]
                for w in st.session_state.workloads
            ],
            key="delete_workload_select"
        )

        if st.button(
            "Delete Workload",
            type="primary"
        ):

            st.session_state.workloads = [
                w for w in st.session_state.workloads
                if w["workload_id"] != delete_id
            ]

            st.session_state.pop("last_result", None)
            st.session_state.pop("last_algorithm", None)
            st.session_state.pop("comparison_results", None)
            st.session_state.pop("comparison_details", None)

            st.success(
                f"{delete_id} deleted successfully!"
            )

            st.rerun()

    else:
        st.info("No workloads available to delete.")


# Updated Workload List
st.subheader("Current Workload List")

if st.session_state.workloads:

    st.dataframe(
        pd.DataFrame(st.session_state.workloads),
        hide_index=True,
        width="stretch"
    )

else:
    st.warning("No workloads available. Add a workload to continue.")

st.metric(
    "Current Total Workloads",
    len(st.session_state.workloads)
)

st.divider()

# Algorithm Selection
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
    "Best Fit": "Selects a suitable VM that minimizes remaining resource space.",
    "NSGA-II": "Uses multi-objective evolutionary optimization.",
    "PSO": "Uses particle swarm optimization.",
    "ACO": "Uses ant colony optimization.",
    "GWO": "Uses grey wolf optimization."
}

st.info(descriptions[algorithm])

if st.button(
    "Run Allocation Simulation",
    type="primary",
    width="stretch"
):

    if not workloads:
        st.warning("Please add at least one workload.")

    elif not vms:
        st.warning("Please add at least one virtual machine.")

    else:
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


# Display Simulation Results
if "last_result" in st.session_state:

    result = st.session_state.last_result
    selected_algorithm = st.session_state.last_algorithm

    allocations = result.get("allocations", [])
    unallocated = result.get("unallocated", [])

    workload_map = {
        workload["workload_id"]: workload
        for workload in workloads
    }

    # Calculate VM-wise resource usage
    vm_usage = {
        vm["vm_id"]: {
            "cpu": 0,
            "ram": 0,
            "workloads": 0
        }
        for vm in vms
    }

    allocated_ids = set()

    for allocation in allocations:

        workload_id = allocation["workload_id"]
        vm_id = allocation["vm_id"]

        if (
            workload_id in workload_map
            and vm_id in vm_usage
            and workload_id not in allocated_ids
        ):

            workload = workload_map[workload_id]

            vm_usage[vm_id]["cpu"] += workload["cpu"]
            vm_usage[vm_id]["ram"] += workload["ram"]
            vm_usage[vm_id]["workloads"] += 1

            allocated_ids.add(workload_id)

    total = len(workloads)
    allocated_count = len(allocated_ids)
    unallocated_count = total - allocated_count

    success_rate = (
        allocated_count / total * 100
        if total else 0
    )

    used_cpu = sum(
        item["cpu"]
        for item in vm_usage.values()
    )

    used_ram = sum(
        item["ram"]
        for item in vm_usage.values()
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

    st.subheader(
        f"Simulation Results - {selected_algorithm}"
    )

    a, b, c = st.columns(3)

    a.metric(
        "Allocated Workloads",
        f"{allocated_count}/{total}"
    )

    b.metric(
        "Unallocated Workloads",
        unallocated_count
    )

    c.metric(
        "Allocation Success",
        f"{success_rate:.2f}%"
    )

    # Overall Resource Utilization
    st.subheader("Overall Resource Utilization")

    x, y = st.columns(2)

    x.metric(
        "CPU Utilization",
        f"{cpu_utilization:.2f}%"
    )

    y.metric(
        "RAM Utilization",
        f"{ram_utilization:.2f}%"
    )

    # Individual VM Utilization
    st.subheader("Individual VM Resource Utilization")

    vm_rows = []

    for vm in vms:

        vm_id = vm["vm_id"]

        cpu_used = vm_usage[vm_id]["cpu"]
        ram_used = vm_usage[vm_id]["ram"]

        cpu_percent = (
            cpu_used / vm["cpu"] * 100
            if vm["cpu"] else 0
        )

        ram_percent = (
            ram_used / vm["ram"] * 100
            if vm["ram"] else 0
        )

        vm_rows.append({
            "VM ID": vm_id,
            "Allocated Workloads": vm_usage[vm_id]["workloads"],
            "CPU Used": cpu_used,
            "CPU Capacity": vm["cpu"],
            "CPU Utilization (%)": round(cpu_percent, 2),
            "RAM Used": ram_used,
            "RAM Capacity": vm["ram"],
            "RAM Utilization (%)": round(ram_percent, 2)
        })

    vm_df = pd.DataFrame(vm_rows)

    st.dataframe(
        vm_df,
        hide_index=True,
        width="stretch"
    )

    # VM Utilization Chart
    if not vm_df.empty:

        vm_chart_data = vm_df.melt(
            id_vars="VM ID",
            value_vars=[
                "CPU Utilization (%)",
                "RAM Utilization (%)"
            ],
            var_name="Resource",
            value_name="Utilization"
        )

        fig = px.bar(
            vm_chart_data,
            x="VM ID",
            y="Utilization",
            color="Resource",
            barmode="group",
            title="CPU and RAM Utilization for Each VM",
            range_y=[0, 100]
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    # Allocation Details
    st.subheader("Workload Allocation Details")

    if allocated_ids:

        allocation_rows = [
            allocation
            for allocation in allocations
            if allocation["workload_id"] in allocated_ids
        ]

        allocation_df = pd.DataFrame(allocation_rows)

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

        fig2 = px.bar(
            counts,
            x="Virtual Machine",
            y="Workloads",
            title="Workloads Assigned to Each VM"
        )

        st.plotly_chart(
            fig2,
            width="stretch"
        )

        st.download_button(
            "Download Allocation Report",
            data=allocation_df.to_csv(index=False),
            file_name="cloud_allocation_report.csv",
            mime="text/csv"
        )

    if unallocated_count > 0:

        allocated_workload_ids = allocated_ids

        actual_unallocated = [
            w["workload_id"]
            for w in workloads
            if w["workload_id"] not in allocated_workload_ids
        ]

        st.warning(
            "Unallocated workloads: "
            + ", ".join(actual_unallocated)
        )

    else:
        st.success(
            "All workloads were allocated successfully!"
        )

else:
    st.info(
        "Select an algorithm and click Run Allocation Simulation."
    )

st.divider()

# Algorithm Information
st.subheader("Available Algorithms")

algorithm_info = pd.DataFrame({
    "Algorithm": algorithms,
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

st.caption(
    "Cloud Resource Allocation Strategy Evaluation and Simulation Platform"
)
