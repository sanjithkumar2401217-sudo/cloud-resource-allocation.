
import streamlit as st
import pandas as pd

from simulation.engine import run_allocation
from simulation.sample_data import SAMPLE_VMS, SAMPLE_WORKLOADS
from utils.theme import apply_theme

apply_theme()

st.title("What-If Analysis")
st.caption("Test alternative cloud resource configurations and compare allocation performance.")

# Initialize original data
if "vms" not in st.session_state:
    st.session_state.vms = [dict(vm) for vm in SAMPLE_VMS]

if "workloads" not in st.session_state:
    st.session_state.workloads = [
        dict(w) for w in SAMPLE_WORKLOADS
    ]

original_vms = [dict(vm) for vm in st.session_state.vms]
original_workloads = [
    dict(w) for w in st.session_state.workloads
]

if not original_vms or not original_workloads:
    st.warning("Add at least one VM and one workload before running What-If Analysis.")
    st.stop()

# Algorithm selection
st.subheader("1. Select Algorithm")

algorithm = st.selectbox(
    "Choose allocation algorithm",
    ["First Fit", "Best Fit", "NSGA-II", "PSO", "ACO", "GWO"]
)

st.divider()

# Scenario configuration
st.subheader("2. Configure Alternative Scenario")

st.write("Adjust resource capacity and workload requirements.")

col1, col2 = st.columns(2)

with col1:
    cpu_factor = st.slider(
        "VM CPU Capacity (%)",
        min_value=50,
        max_value=200,
        value=100,
        step=10
    )

    ram_factor = st.slider(
        "VM RAM Capacity (%)",
        min_value=50,
        max_value=200,
        value=100,
        step=10
    )

with col2:
    workload_cpu_factor = st.slider(
        "Workload CPU Requirement (%)",
        min_value=50,
        max_value=200,
        value=100,
        step=10
    )

    workload_ram_factor = st.slider(
        "Workload RAM Requirement (%)",
        min_value=50,
        max_value=200,
        value=100,
        step=10
    )

# Create separate scenario copies
scenario_vms = []

for vm in original_vms:
    scenario_vms.append({
        "vm_id": vm["vm_id"],
        "cpu": max(1, round(vm["cpu"] * cpu_factor / 100)),
        "ram": max(1, round(vm["ram"] * ram_factor / 100))
    })

scenario_workloads = []

for workload in original_workloads:
    scenario_workloads.append({
        "workload_id": workload["workload_id"],
        "cpu": max(
            1,
            round(workload["cpu"] * workload_cpu_factor / 100)
        ),
        "ram": max(
            1,
            round(workload["ram"] * workload_ram_factor / 100)
        )
    })

st.divider()

# Show scenario configuration
st.subheader("3. Scenario Configuration")

left, right = st.columns(2)

with left:
    st.write("Alternative Virtual Machines")
    st.dataframe(
        pd.DataFrame(scenario_vms),
        hide_index=True,
        width="stretch"
    )

with right:
    st.write("Alternative Workloads")
    st.dataframe(
        pd.DataFrame(scenario_workloads),
        hide_index=True,
        width="stretch"
    )

st.divider()

# Run comparison
st.subheader("4. Compare Original and Alternative Scenario")

if st.button("Run What-If Analysis", type="primary", width="stretch"):

    try:
        original_result = run_allocation(
            algorithm,
            original_workloads,
            original_vms
        )

        scenario_result = run_allocation(
            algorithm,
            scenario_workloads,
            scenario_vms
        )

        def calculate_summary(result, workloads, vms):

            allocations = result.get("allocations", [])
            unallocated = result.get("unallocated", [])

            allocated_ids = {
                item["workload_id"]
                for item in allocations
            }

            total = len(workloads)
            allocated = len(allocations)

            total_cpu = sum(vm["cpu"] for vm in vms)
            total_ram = sum(vm["ram"] for vm in vms)

            used_cpu = sum(
                w["cpu"] for w in workloads
                if w["workload_id"] in allocated_ids
            )

            used_ram = sum(
                w["ram"] for w in workloads
                if w["workload_id"] in allocated_ids
            )

            return {
                "Allocated": allocated,
                "Unallocated": len(unallocated),
                "Success Rate (%)": round(
                    allocated / total * 100 if total else 0, 2
                ),
                "CPU Utilization (%)": round(
                    used_cpu / total_cpu * 100 if total_cpu else 0, 2
                ),
                "RAM Utilization (%)": round(
                    used_ram / total_ram * 100 if total_ram else 0, 2
                )
            }

        original_metrics = calculate_summary(
            original_result,
            original_workloads,
            original_vms
        )

        scenario_metrics = calculate_summary(
            scenario_result,
            scenario_workloads,
            scenario_vms
        )

        st.session_state.what_if_data = {
            "algorithm": algorithm,
            "original_metrics": original_metrics,
            "scenario_metrics": scenario_metrics,
            "original_result": original_result,
            "scenario_result": scenario_result
        }

        st.success("What-If Analysis completed successfully!")

    except Exception as error:
        st.error(f"Analysis failed: {error}")

# Display comparison
if "what_if_data" in st.session_state:

    data = st.session_state.what_if_data

    st.divider()
    st.subheader("5. Performance Comparison")

    st.caption(f"Algorithm used: {data['algorithm']}")

    comparison = pd.DataFrame(
        {
            "Original Configuration": data["original_metrics"],
            "Alternative Configuration": data["scenario_metrics"]
        }
    )

    st.dataframe(
        comparison,
        width="stretch"
    )

    original = data["original_metrics"]
    alternative = data["scenario_metrics"]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Original Success Rate",
        f"{original['Success Rate (%)']}%"
    )

    col2.metric(
        "Alternative Success Rate",
        f"{alternative['Success Rate (%)']}%"
    )

    difference = (
        alternative["Success Rate (%)"]
        - original["Success Rate (%)"]
    )

    col3.metric(
        "Success Rate Change",
        f"{difference:+.2f}%",
        delta=f"{difference:+.2f}%"
    )

    st.subheader("Allocation Results")

    left, right = st.columns(2)

    with left:
        st.write("Original Allocations")
        st.dataframe(
            pd.DataFrame(data["original_result"]["allocations"]),
            hide_index=True,
            width="stretch"
        )

    with right:
        st.write("Alternative Allocations")
        st.dataframe(
            pd.DataFrame(data["scenario_result"]["allocations"]),
            hide_index=True,
            width="stretch"
        )

    st.info(
        "What-If Analysis uses temporary copies. "
        "Your original VM and workload configurations are not modified."
    )

st.divider()

st.caption("Cloud Resource Allocation - What-If Analysis Module")
