
import streamlit as st
import pandas as pd
import time

from simulation.engine import run_allocation
from metrics.calculator import calculate_metrics
from utils.database import initialize_database, save_simulation

st.set_page_config(
    page_title="Algorithm Simulation",
    page_icon="⚙️",
    layout="wide"
)

initialize_database()

st.title("Cloud Resource Allocation Simulation")
st.caption("Configure virtual machines and workloads, then run an allocation algorithm.")

ALGORITHMS = [
    "First Fit",
    "Best Fit",
    "NSGA-II",
    "PSO",
    "ACO",
    "GWO"
]

# 1. Algorithm selection
st.subheader("1. Select Allocation Algorithm")

algorithm = st.selectbox(
    "Choose an algorithm",
    ALGORITHMS
)

# 2. Virtual machine configuration
st.subheader("2. Configure Virtual Machines")

vm_count = st.number_input(
    "Number of Virtual Machines",
    min_value=1,
    max_value=20,
    value=3,
    step=1
)

vms = []

for i in range(int(vm_count)):
    st.markdown(f"**VM-{i + 1:02d}**")

    col1, col2 = st.columns(2)

    cpu = col1.number_input(
        f"CPU Cores - VM-{i + 1:02d}",
        min_value=1,
        max_value=128,
        value=[8, 16, 4][i % 3],
        key=f"vm_cpu_{i}"
    )

    ram = col2.number_input(
        f"RAM (GB) - VM-{i + 1:02d}",
        min_value=1,
        max_value=512,
        value=[16, 32, 8][i % 3],
        key=f"vm_ram_{i}"
    )

    vms.append({
        "vm_id": f"VM-{i + 1:02d}",
        "cpu": int(cpu),
        "ram": int(ram)
    })

# 3. Workload configuration
st.subheader("3. Configure Workloads")

workload_count = st.number_input(
    "Number of Workloads",
    min_value=1,
    max_value=50,
    value=5,
    step=1
)

workloads = []

for i in range(int(workload_count)):
    st.markdown(f"**WL-{i + 1:02d}**")

    col1, col2 = st.columns(2)

    cpu = col1.number_input(
        f"Required CPU - WL-{i + 1:02d}",
        min_value=1,
        max_value=128,
        value=[2, 6, 4, 8, 3][i % 5],
        key=f"wl_cpu_{i}"
    )

    ram = col2.number_input(
        f"Required RAM (GB) - WL-{i + 1:02d}",
        min_value=1,
        max_value=512,
        value=[4, 8, 6, 12, 4][i % 5],
        key=f"wl_ram_{i}"
    )

    workloads.append({
        "workload_id": f"WL-{i + 1:02d}",
        "cpu": int(cpu),
        "ram": int(ram)
    })

# 4. Configuration summary
st.subheader("4. Configuration Summary")

col1, col2 = st.columns(2)

with col1:
    st.write("Virtual Machines")
    st.dataframe(
        pd.DataFrame(vms),
        hide_index=True,
        width="stretch"
    )

with col2:
    st.write("Workloads")
    st.dataframe(
        pd.DataFrame(workloads),
        hide_index=True,
        width="stretch"
    )

# 5. Run simulation
st.subheader("5. Run Simulation")

if st.button(
    "Run Simulation",
    type="primary",
    width="stretch"
):

    try:
        start_time = time.perf_counter()

        result = run_allocation(
            algorithm,
            workloads,
            vms
        )

        metrics = calculate_metrics(
            result,
            workloads,
            vms
        )

        execution_time = time.perf_counter() - start_time

        performance_score = float(metrics["success_rate"])

        # Save simulation to SQLite
        save_simulation(
            algorithm=algorithm,
            allocated=metrics["allocated"],
            unallocated=metrics["unallocated"],
            performance_score=performance_score,
            execution_time=execution_time
        )

        # Save latest simulation in session state
        st.session_state["simulation_result"] = result
        st.session_state["simulation_metrics"] = metrics
        st.session_state["simulation_algorithm"] = algorithm
        st.session_state["simulation_execution_time"] = execution_time
        st.session_state["simulation_vms"] = vms.copy()
        st.session_state["simulation_workloads"] = workloads.copy()

        st.success(
            "Simulation completed and saved to SQLite database!"
        )

    except Exception as error:
        st.error(f"Simulation failed: {error}")

# 6. Display results
if "simulation_result" in st.session_state:

    result = st.session_state["simulation_result"]
    metrics = st.session_state["simulation_metrics"]

    st.divider()

    st.subheader(
        f"6. Results - {st.session_state['simulation_algorithm']}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Allocated Workloads",
        metrics["allocated"]
    )

    col2.metric(
        "Unallocated Workloads",
        metrics["unallocated"]
    )

    col3.metric(
        "Allocation Success",
        f"{metrics['success_rate']}%"
    )

    st.subheader("Allocation Results")

    st.dataframe(
        pd.DataFrame(result["allocations"]),
        hide_index=True,
        width="stretch"
    )

    if result["unallocated"]:
        st.warning(
            "Unallocated workloads: "
            + ", ".join(result["unallocated"])
        )
    else:
        st.success("All workloads allocated successfully!")

    st.subheader("Resource Utilization")

    col1, col2 = st.columns(2)

    col1.metric(
        "CPU Utilization",
        f"{metrics['cpu_utilization']}%"
    )

    col2.metric(
        "RAM Utilization",
        f"{metrics['ram_utilization']}%"
    )

    st.metric(
        "Execution Time",
        f"{st.session_state['simulation_execution_time']:.6f} seconds"
    )

    # Download allocation report
    report = pd.DataFrame(result["allocations"])

    st.download_button(
        "Download Allocation Report",
        data=report.to_csv(index=False),
        file_name="allocation_report.csv",
        mime="text/csv",
        width="stretch"
    )
