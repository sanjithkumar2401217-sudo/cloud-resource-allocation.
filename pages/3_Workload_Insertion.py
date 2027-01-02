
import streamlit as st
import pandas as pd

from simulation.sample_data import SAMPLE_WORKLOADS
from utils.theme import apply_theme
from utils.database import initialize_database, save_workloads, load_workloads

apply_theme()
initialize_database()

st.title("Workload Insertion")
st.caption("Add and manage cloud workloads and their resource requirements.")

# Load workloads from SQLite
if not st.session_state.get("workloads_db_initialized", False):

    saved_workloads = load_workloads()

    if saved_workloads:
        st.session_state.workloads = saved_workloads

    elif "workloads" not in st.session_state:
        st.session_state.workloads = [
            dict(workload) for workload in SAMPLE_WORKLOADS
        ]
        save_workloads(st.session_state.workloads)

    else:
        save_workloads(st.session_state.workloads)

    st.session_state.workloads_db_initialized = True

workloads = st.session_state.workloads

# Workload overview
st.subheader("Workload Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Workloads", len(workloads))
col2.metric("Total CPU Required", sum(w["cpu"] for w in workloads))
col3.metric("Total RAM Required", f'{sum(w["ram"] for w in workloads)} GB')

st.divider()

# Existing workloads
st.subheader("Existing Workloads")

if workloads:
    st.dataframe(
        pd.DataFrame(workloads),
        hide_index=True,
        width="stretch"
    )
else:
    st.info("No workloads available. Add your first workload below.")

st.divider()

# Add workload
st.subheader("Add New Workload")

with st.form("add_workload_form"):

    workload_id = st.text_input(
        "Workload ID",
        placeholder="Example: WL-06"
    )

    col1, col2 = st.columns(2)

    cpu = col1.number_input(
        "Required CPU Cores",
        min_value=1,
        max_value=128,
        value=2
    )

    ram = col2.number_input(
        "Required RAM (GB)",
        min_value=1,
        max_value=512,
        value=4
    )

    add_button = st.form_submit_button("Add Workload")

    if add_button:

        workload_id = workload_id.strip()

        if not workload_id:
            st.error("Please enter a workload ID.")

        elif any(
            w["workload_id"].lower() == workload_id.lower()
            for w in workloads
        ):
            st.error("This workload ID already exists.")

        else:
            st.session_state.workloads.append({
                "workload_id": workload_id,
                "cpu": int(cpu),
                "ram": int(ram)
            })

            save_workloads(st.session_state.workloads)

            st.success(f"{workload_id} added successfully!")
            st.rerun()

st.divider()

# Edit workload
st.subheader("Edit Existing Workload")

if workloads:

    selected_id = st.selectbox(
        "Select workload to edit",
        [w["workload_id"] for w in workloads]
    )

    selected_workload = next(
        w for w in workloads
        if w["workload_id"] == selected_id
    )

    with st.form("edit_workload_form"):

        edit_cpu = st.number_input(
            "Updated CPU Cores",
            min_value=1,
            max_value=128,
            value=int(selected_workload["cpu"])
        )

        edit_ram = st.number_input(
            "Updated RAM (GB)",
            min_value=1,
            max_value=512,
            value=int(selected_workload["ram"])
        )

        update_button = st.form_submit_button("Update Workload")

        if update_button:

            for workload in st.session_state.workloads:
                if workload["workload_id"] == selected_id:
                    workload["cpu"] = int(edit_cpu)
                    workload["ram"] = int(edit_ram)

            save_workloads(st.session_state.workloads)

            st.success(f"{selected_id} updated successfully!")
            st.rerun()

st.divider()

# Delete workload
st.subheader("Delete Workload")

if workloads:

    delete_id = st.selectbox(
        "Select workload to delete",
        [w["workload_id"] for w in workloads],
        key="delete_workload_selection"
    )

    if st.button("Delete Selected Workload"):

        st.session_state.workloads = [
            w for w in st.session_state.workloads
            if w["workload_id"] != delete_id
        ]

        save_workloads(st.session_state.workloads)

        st.success(f"{delete_id} deleted successfully!")
        st.rerun()

st.divider()

st.caption("Cloud Resource Allocation - Workload Management Module")
