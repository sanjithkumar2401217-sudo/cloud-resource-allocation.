
import streamlit as st
import pandas as pd
from datetime import datetime

from utils.theme import apply_theme

apply_theme()

st.title("Reports & Analytics")
st.caption("Generate and download cloud resource allocation reports.")

st.divider()

# Find the latest available simulation
result = st.session_state.get(
    "last_result",
    st.session_state.get("simulation_result")
)

algorithm = st.session_state.get(
    "last_algorithm",
    st.session_state.get("simulation_algorithm", "Not available")
)

workloads = st.session_state.get(
    "workloads", []
)

vms = st.session_state.get(
    "vms", []
)

st.subheader("1. Simulation Report")

if result is not None:

    allocations = result.get("allocations", [])
    unallocated = result.get("unallocated", [])

    total = len(workloads)
    allocated = len(allocations)

    success_rate = (
        allocated / total * 100 if total else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Workloads", total)
    col2.metric("Allocated", allocated)
    col3.metric("Success Rate", f"{success_rate:.2f}%")

    st.write(f"**Algorithm:** {algorithm}")

    st.write("Allocation Details")

    allocation_df = pd.DataFrame(allocations)

    if not allocation_df.empty:
        st.dataframe(
            allocation_df,
            hide_index=True,
            width="stretch"
        )

        st.download_button(
            "Download Allocation CSV",
            data=allocation_df.to_csv(index=False),
            file_name="allocation_report.csv",
            mime="text/csv"
        )
    else:
        st.warning("No allocation records are available.")

    if unallocated:
        st.warning(
            "Unallocated workloads: " +
            ", ".join(map(str, unallocated))
        )

    # Simulation summary CSV
    summary_df = pd.DataFrame([{
        "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Algorithm": algorithm,
        "Total Workloads": total,
        "Allocated": allocated,
        "Unallocated": len(unallocated),
        "Success Rate (%)": round(success_rate, 2)
    }])

    st.download_button(
        "Download Simulation Summary",
        data=summary_df.to_csv(index=False),
        file_name="simulation_summary.csv",
        mime="text/csv"
    )

else:
    st.info(
        "No simulation results found. "
        "Run an algorithm from the Algorithm Simulation page first."
    )

st.divider()

# What-If report
st.subheader("2. What-If Analysis Report")

what_if_data = st.session_state.get("what_if_data")

if what_if_data:

    original = what_if_data["original_metrics"]
    alternative = what_if_data["scenario_metrics"]

    comparison_df = pd.DataFrame({
        "Metric": list(original.keys()),
        "Original Configuration": list(original.values()),
        "Alternative Configuration": list(alternative.values())
    })

    st.write(
        f"**Algorithm:** {what_if_data['algorithm']}"
    )

    st.dataframe(
        comparison_df,
        hide_index=True,
        width="stretch"
    )

    st.download_button(
        "Download What-If Comparison",
        data=comparison_df.to_csv(index=False),
        file_name="what_if_comparison.csv",
        mime="text/csv"
    )

else:
    st.info(
        "No What-If Analysis results found. "
        "Run an analysis first to generate this report."
    )

st.divider()

# Resource configuration report
st.subheader("3. Resource Configuration Report")

if vms:

    vm_df = pd.DataFrame(vms)

    st.dataframe(
        vm_df,
        hide_index=True,
        width="stretch"
    )

    st.download_button(
        "Download VM Resource Report",
        data=vm_df.to_csv(index=False),
        file_name="vm_resource_report.csv",
        mime="text/csv"
    )

else:
    st.info("No virtual machine configuration available.")

st.divider()

# Workload report
st.subheader("4. Workload Report")

if workloads:

    workload_df = pd.DataFrame(workloads)

    st.dataframe(
        workload_df,
        hide_index=True,
        width="stretch"
    )

    st.download_button(
        "Download Workload Report",
        data=workload_df.to_csv(index=False),
        file_name="workload_report.csv",
        mime="text/csv"
    )

else:
    st.info("No workload information available.")

st.divider()

st.success("Reports module is ready.")

st.caption(
    "Cloud Resource Allocation Strategy Evaluation and Simulation Platform"
)
