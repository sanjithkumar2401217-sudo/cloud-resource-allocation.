
import streamlit as st
import pandas as pd
import plotly.express as px

from simulation.engine import run_allocation
from simulation.sample_data import SAMPLE_WORKLOADS
from utils.theme import apply_theme
from utils.database import (
    initialize_database,
    load_vms,
    save_vms,
    load_workloads,
    save_workloads,
    load_simulation_history
)

st.set_page_config(
    page_title="Cloud Resource Allocation",
    page_icon="☁️",
    layout="wide"
)

apply_theme()
initialize_database()

# --------------------------------------------------
# PROJECT HEADER
# --------------------------------------------------

st.html("""
<div style="
    background:linear-gradient(110deg,#071426,#0B2945,#06213A);
    border:1px solid #087EA4;
    border-radius:18px;
    padding:35px 30px;
    margin-bottom:25px;
    box-shadow:0 0 22px rgba(34,211,238,0.12);
">
    <div style="
        color:#34D399;
        font-size:13px;
        font-weight:bold;
        letter-spacing:2px;
    ">● CLOUD PLATFORM ONLINE</div>

    <h1 style="
        color:#F1F5F9;
        font-size:38px;
        margin-top:15px;
        margin-bottom:8px;
    ">
        CLOUD RESOURCE
        <span style="color:#22D3EE">ALLOCATION</span>
    </h1>

    <p style="color:#BAE6FD;font-size:17px;margin-bottom:0;">
        Smart Resource Management for a Scalable Cloud Future
    </p>
</div>
""")

# --------------------------------------------------
# LOAD PERSISTENT DATA
# --------------------------------------------------

if "vms" not in st.session_state:
    st.session_state.vms = load_vms()

if "workloads" not in st.session_state:
    saved_workloads = load_workloads()

    if saved_workloads:
        st.session_state.workloads = saved_workloads
    else:
        st.session_state.workloads = [
            dict(w) for w in SAMPLE_WORKLOADS
        ]
        save_workloads(st.session_state.workloads)


def clear_results():
    for key in [
        "last_result",
        "last_algorithm",
        "comparison_results",
        "comparison_details",
        "simulation_result"
    ]:
        st.session_state.pop(key, None)


vms = st.session_state.vms
workloads = st.session_state.workloads

# --------------------------------------------------
# DASHBOARD OVERVIEW
# --------------------------------------------------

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

# --------------------------------------------------
# CLOUD PERFORMANCE ANALYTICS
# --------------------------------------------------

st.subheader("Cloud Performance Analytics")

history = load_simulation_history()

if history:

    history_df = pd.DataFrame(history)

    history_df["performance_score"] = pd.to_numeric(
        history_df["performance_score"],
        errors="coerce"
    )

    history_df["execution_time"] = pd.to_numeric(
        history_df["execution_time"],
        errors="coerce"
    )

    left, right = st.columns(2)

    with left:

        st.markdown("### Algorithm Performance")

        performance_df = (
            history_df.groupby("algorithm")[
                "performance_score"
            ]
            .mean()
            .reset_index()
        )

        fig = px.bar(
            performance_df,
            x="algorithm",
            y="performance_score",
            title="Average Algorithm Success Rate",
            labels={
                "algorithm": "Algorithm",
                "performance_score": "Success Rate (%)"
            },
            range_y=[0, 100]
        )

        st.plotly_chart(fig, width="stretch")

    with right:

        st.markdown("### Execution Time Comparison")

        execution_df = (
            history_df.groupby("algorithm")[
                "execution_time"
            ]
            .mean()
            .reset_index()
        )

        fig = px.bar(
            execution_df,
            x="algorithm",
            y="execution_time",
            title="Average Execution Time",
            labels={
                "algorithm": "Algorithm",
                "execution_time": "Execution Time (seconds)"
            }
        )

        st.plotly_chart(fig, width="stretch")

    st.markdown("### Recent Simulation Activity")

    for _, row in history_df.head(5).iterrows():

        st.html(f"""
        <div style="
            background:#10243A;
            border:1px solid #164E63;
            border-radius:10px;
            padding:12px;
            margin-bottom:10px;
        ">
            <span style="color:#22D3EE;font-weight:bold;">
                ● {row['algorithm']}
            </span>

            <p style="color:#CBD5E1;font-size:13px;">
                Allocated: {row['allocated']} |
                Unallocated: {row['unallocated']}
            </p>

            <p style="color:#94A3B8;font-size:12px;">
                Success: {float(row['performance_score']):.2f}%
            </p>
        </div>
        """)

else:

    st.info(
        "No simulation history available. "
        "Run an allocation simulation to view analytics."
    )

st.divider()

# --------------------------------------------------
# RESOURCE CONFIGURATION
# --------------------------------------------------

st.subheader("Resource Configuration")

left, right = st.columns(2)

with left:

    st.markdown("### Virtual Machines")

    if vms:
        st.dataframe(
            pd.DataFrame(vms),
            hide_index=True,
            width="stretch"
        )
    else:
        st.info("No virtual machines added yet.")

with right:

    st.markdown("### Workloads")

    if workloads:
        st.dataframe(
            pd.DataFrame(workloads),
            hide_index=True,
            width="stretch"
        )
    else:
        st.info("No workloads available.")

st.divider()

# --------------------------------------------------
# VIRTUAL MACHINE MANAGEMENT
# --------------------------------------------------

st.subheader("Virtual Machine Management")

add_vm_tab, edit_vm_tab, delete_vm_tab = st.tabs([
    "Add VM",
    "Edit VM",
    "Delete VM"
])

# ADD VM

with add_vm_tab:

    with st.form("add_vm_form"):

        vm_id = st.text_input(
            "VM ID",
            placeholder="VM-01"
        )

        cpu = st.number_input(
            "CPU Capacity (Cores)",
            min_value=1,
            value=2
        )

        ram = st.number_input(
            "RAM Capacity (GB)",
            min_value=1,
            value=4
        )

        add_vm_button = st.form_submit_button(
            "Add Virtual Machine",
            type="primary"
        )

        if add_vm_button:

            vm_id = vm_id.strip()

            existing_ids = [
                vm["vm_id"]
                for vm in st.session_state.vms
            ]

            if not vm_id:

                st.error("Please enter a VM ID.")

            elif vm_id in existing_ids:

                st.error("This VM ID already exists.")

            else:

                st.session_state.vms.append({
                    "vm_id": vm_id,
                    "cpu": cpu,
                    "ram": ram
                })

                save_vms(st.session_state.vms)
                clear_results()

                st.success(
                    f"{vm_id} added successfully!"
                )

                st.rerun()

# EDIT VM

with edit_vm_tab:

    if st.session_state.vms:

        vm_ids = [
            vm["vm_id"]
            for vm in st.session_state.vms
        ]

        selected_vm_id = st.selectbox(
            "Select VM to Edit",
            vm_ids,
            key="edit_vm_select"
        )

        selected_vm = next(
            vm for vm in st.session_state.vms
            if vm["vm_id"] == selected_vm_id
        )

        with st.form("edit_vm_form"):

            new_cpu = st.number_input(
                "CPU Capacity (Cores)",
                min_value=1,
                value=int(selected_vm["cpu"])
            )

            new_ram = st.number_input(
                "RAM Capacity (GB)",
                min_value=1,
                value=int(selected_vm["ram"])
            )

            edit_button = st.form_submit_button(
                "Update VM",
                type="primary"
            )

            if edit_button:

                selected_vm["cpu"] = new_cpu
                selected_vm["ram"] = new_ram

                save_vms(st.session_state.vms)
                clear_results()

                st.success(
                    f"{selected_vm_id} updated successfully!"
                )

                st.rerun()

    else:

        st.info("No VMs available. Please add a VM first.")

# DELETE VM

with delete_vm_tab:

    if st.session_state.vms:

        delete_vm_id = st.selectbox(
            "Select VM to Delete",
            [
                vm["vm_id"]
                for vm in st.session_state.vms
            ],
            key="delete_vm_select"
        )

        if st.button("Delete VM", type="primary"):

            st.session_state.vms = [
                vm for vm in st.session_state.vms
                if vm["vm_id"] != delete_vm_id
            ]

            save_vms(st.session_state.vms)
            clear_results()

            st.success(
                f"{delete_vm_id} deleted successfully!"
            )

            st.rerun()

    else:

        st.info("No VMs available to delete.")

# CURRENT VM LIST

st.subheader("Current Virtual Machine List")

if st.session_state.vms:

    st.dataframe(
        pd.DataFrame(st.session_state.vms),
        hide_index=True,
        width="stretch"
    )

else:

    st.warning(
        "No VMs added yet. Please enter your VM details."
    )

st.metric(
    "Current Total Virtual Machines",
    len(st.session_state.vms)
)

st.divider()

# --------------------------------------------------
# WORKLOAD MANAGEMENT
# --------------------------------------------------

st.subheader("Workload Management")

add_tab, edit_tab, delete_tab = st.tabs([
    "Add Workload",
    "Edit Workload",
    "Delete Workload"
])

# ADD WORKLOAD

with add_tab:

    with st.form("add_workload_form"):

        workload_id = st.text_input(
            "Workload ID",
            placeholder="WL-11"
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

                save_workloads(st.session_state.workloads)
                clear_results()

                st.success(
                    f"{workload_id} added successfully!"
                )

                st.rerun()

# EDIT WORKLOAD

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
                value=int(selected_workload["cpu"])
            )

            new_ram = st.number_input(
                "Required RAM (GB)",
                min_value=1,
                value=int(selected_workload["ram"])
            )

            edit_button = st.form_submit_button(
                "Update Workload",
                type="primary"
            )

            if edit_button:

                selected_workload["cpu"] = new_cpu
                selected_workload["ram"] = new_ram

                save_workloads(st.session_state.workloads)
                clear_results()

                st.success(
                    f"{selected_id} updated successfully!"
                )

                st.rerun()

    else:

        st.info("No workloads available to edit.")

# DELETE WORKLOAD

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

        if st.button("Delete Workload", type="primary"):

            st.session_state.workloads = [
                w for w in st.session_state.workloads
                if w["workload_id"] != delete_id
            ]

            save_workloads(st.session_state.workloads)
            clear_results()

            st.success(
                f"{delete_id} deleted successfully!"
            )

            st.rerun()

    else:

        st.info("No workloads available to delete.")

# CURRENT WORKLOAD LIST

st.subheader("Current Workload List")

if st.session_state.workloads:

    st.dataframe(
        pd.DataFrame(st.session_state.workloads),
        hide_index=True,
        width="stretch"
    )

else:

    st.warning(
        "No workloads available. Add a workload to continue."
    )

st.metric(
    "Current Total Workloads",
    len(st.session_state.workloads)
)

st.divider()

# --------------------------------------------------
# ALGORITHM SELECTION
# --------------------------------------------------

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
    "First Fit": (
        "Allocates each workload to the first VM "
        "with sufficient resources."
    ),
    "Best Fit": (
        "Selects a suitable VM that minimizes "
        "remaining resource space."
    ),
    "NSGA-II": (
        "Uses multi-objective evolutionary optimization."
    ),
    "PSO": (
        "Uses particle swarm optimization."
    ),
    "ACO": (
        "Uses ant colony optimization."
    ),
    "GWO": (
        "Uses grey wolf optimization."
    )
}

st.info(descriptions[algorithm])

# --------------------------------------------------
# RUN ALLOCATION
# --------------------------------------------------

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

# --------------------------------------------------
# DISPLAY SIMULATION RESULTS
# --------------------------------------------------

if "last_result" in st.session_state:

    result = st.session_state.last_result
    selected_algorithm = st.session_state.last_algorithm

    allocations = result.get("allocations", [])

    workload_map = {
        workload["workload_id"]: workload
        for workload in workloads
    }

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

    current_total_cpu = sum(
        vm["cpu"] for vm in vms
    )

    current_total_ram = sum(
        vm["ram"] for vm in vms
    )

    cpu_utilization = (
        used_cpu / current_total_cpu * 100
        if current_total_cpu else 0
    )

    ram_utilization = (
        used_ram / current_total_ram * 100
        if current_total_ram else 0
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

    # INDIVIDUAL VM UTILIZATION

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

        st.plotly_chart(fig, width="stretch")

    # ALLOCATION DETAILS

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

        st.plotly_chart(fig2, width="stretch")

        st.download_button(
            "Download Allocation Report",
            data=allocation_df.to_csv(index=False),
            file_name="cloud_allocation_report.csv",
            mime="text/csv"
        )

    if unallocated_count > 0:

        actual_unallocated = [
            w["workload_id"]
            for w in workloads
            if w["workload_id"] not in allocated_ids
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
        "Enter VM and workload details, select an algorithm, "
        "and click Run Allocation Simulation."
    )

# --------------------------------------------------
# AVAILABLE ALGORITHMS
# --------------------------------------------------

st.divider()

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

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.html("""
<div style="
    background:#0B1929;
    border:1px solid #164E63;
    border-radius:12px;
    padding:18px;
    text-align:center;
    margin-top:25px;
">
    <div style="
        color:#22D3EE;
        font-weight:bold;
        font-size:16px;
    ">
        ☁ CLOUD RESOURCE ALLOCATION PLATFORM
    </div>

    <div style="
        color:#94A3B8;
        font-size:12px;
        margin-top:8px;
    ">
        Strategy Evaluation and Simulation Platform
    </div>

    <div style="
        color:#34D399;
        font-size:12px;
        margin-top:8px;
    ">
        Optimize • Allocate • Scale
    </div>
</div>
""")
