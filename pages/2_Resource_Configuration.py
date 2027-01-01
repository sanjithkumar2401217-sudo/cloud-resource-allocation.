
import streamlit as st
import pandas as pd

from simulation.sample_data import SAMPLE_VMS
from utils.theme import apply_theme
from utils.database import initialize_database, save_vms, load_vms

apply_theme()
initialize_database()

st.title("Resource Configuration")
st.caption("Manage virtual machine CPU and RAM resources.")

# Load VM data from SQLite when the application starts
if "vms" not in st.session_state:
    saved_vms = load_vms()

    if saved_vms:
        st.session_state.vms = saved_vms
    else:
        st.session_state.vms = [dict(vm) for vm in SAMPLE_VMS]
        save_vms(st.session_state.vms)

vms = st.session_state.vms

st.subheader("Virtual Machine Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Virtual Machines", len(vms))
col2.metric("Total CPU Cores", sum(vm["cpu"] for vm in vms))
col3.metric("Total RAM (GB)", sum(vm["ram"] for vm in vms))

st.divider()

# Display existing VMs
st.subheader("Existing Virtual Machines")

if vms:
    st.dataframe(
        pd.DataFrame(vms),
        hide_index=True,
        width="stretch"
    )
else:
    st.info("No virtual machines available.")

st.divider()

# Add a new VM
st.subheader("Add Virtual Machine")

with st.form("add_vm_form"):

    vm_id = st.text_input(
        "Virtual Machine ID",
        placeholder="Example: VM-04"
    )

    col1, col2 = st.columns(2)

    cpu = col1.number_input(
        "CPU Cores",
        min_value=1,
        max_value=128,
        value=4
    )

    ram = col2.number_input(
        "RAM (GB)",
        min_value=1,
        max_value=512,
        value=8
    )

    add_button = st.form_submit_button("Add Virtual Machine")

    if add_button:
        vm_id = vm_id.strip()

        if not vm_id:
            st.error("Please enter a VM ID.")

        elif any(vm["vm_id"].lower() == vm_id.lower() for vm in vms):
            st.error("This VM ID already exists.")

        else:
            st.session_state.vms.append({
                "vm_id": vm_id,
                "cpu": int(cpu),
                "ram": int(ram)
            })

            save_vms(st.session_state.vms)

            st.success(f"{vm_id} added successfully!")
            st.rerun()

st.divider()

# Edit an existing VM
st.subheader("Edit Virtual Machine")

if vms:

    selected_vm_id = st.selectbox(
        "Select VM to edit",
        [vm["vm_id"] for vm in vms]
    )

    selected_vm = next(
        vm for vm in vms
        if vm["vm_id"] == selected_vm_id
    )

    with st.form("edit_vm_form"):

        edit_cpu = st.number_input(
            "Updated CPU Cores",
            min_value=1,
            max_value=128,
            value=int(selected_vm["cpu"])
        )

        edit_ram = st.number_input(
            "Updated RAM (GB)",
            min_value=1,
            max_value=512,
            value=int(selected_vm["ram"])
        )

        update_button = st.form_submit_button(
            "Update Virtual Machine"
        )

        if update_button:
            for vm in st.session_state.vms:
                if vm["vm_id"] == selected_vm_id:
                    vm["cpu"] = int(edit_cpu)
                    vm["ram"] = int(edit_ram)

            save_vms(st.session_state.vms)

            st.success(f"{selected_vm_id} updated successfully!")
            st.rerun()

st.divider()

# Delete a VM
st.subheader("Delete Virtual Machine")

if vms:

    delete_vm_id = st.selectbox(
        "Select VM to delete",
        [vm["vm_id"] for vm in vms],
        key="delete_vm_selection"
    )

    if st.button("Delete Selected VM", type="secondary"):

        st.session_state.vms = [
            vm for vm in st.session_state.vms
            if vm["vm_id"] != delete_vm_id
        ]

        save_vms(st.session_state.vms)

        st.success(f"{delete_vm_id} deleted successfully!")
        st.rerun()

st.divider()

st.caption("Cloud Resource Allocation - Resource Management Module")
