
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from zoneinfo import ZoneInfo

from utils.theme import apply_theme
from utils.database import initialize_database, load_simulation_history

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Reports & Analytics",
    page_icon="📊",
    layout="wide"
)

apply_theme()
initialize_database()

IST = ZoneInfo("Asia/Kolkata")

def get_ist_time():
    return datetime.now(IST)

st.title("Reports & Analytics")
st.caption(
    "Generate, analyse and download cloud resource allocation reports. "
    "All timestamps are displayed in Indian Standard Time (IST)."
)

st.divider()

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

result = st.session_state.get(
    "last_result",
    st.session_state.get("simulation_result")
)

algorithm = st.session_state.get(
    "last_algorithm",
    st.session_state.get("simulation_algorithm", "Not available")
)

vms = st.session_state.get(
    "simulation_vms",
    st.session_state.get("vms", [])
)

workloads = st.session_state.get(
    "simulation_workloads",
    st.session_state.get("workloads", [])
)

metrics = st.session_state.get("simulation_metrics", {})

history = load_simulation_history()

history_df = pd.DataFrame(history) if history else pd.DataFrame()

# --------------------------------------------------
# 1. SIMULATION HISTORY REPORT
# --------------------------------------------------

st.subheader("1. Complete Simulation History")

if not history_df.empty:

    # Convert database UTC timestamps into IST
    history_df["created_at"] = (
        pd.to_datetime(
            history_df["created_at"],
            errors="coerce",
            utc=True
        ).dt.tz_convert("Asia/Kolkata")
    )

    display_history = history_df.copy()

    display_history["created_at"] = (
        display_history["created_at"].dt.strftime(
            "%d-%m-%Y %H:%M:%S"
        )
    )

    display_history = display_history.rename(columns={
        "id": "Simulation ID",
        "algorithm": "Algorithm",
        "allocated": "Allocated",
        "unallocated": "Unallocated",
        "performance_score": "Success Rate (%)",
        "execution_time": "Execution Time (seconds)",
        "created_at": "Date and Time (IST)"
    })

    st.dataframe(
        display_history,
        hide_index=True,
        width="stretch"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Simulations",
        len(history_df)
    )

    col2.metric(
        "Algorithms Tested",
        history_df["algorithm"].nunique()
    )

    col3.metric(
        "Average Success Rate",
        f"{history_df['performance_score'].mean():.2f}%"
    )

    col4.metric(
        "Average Execution Time",
        f"{history_df['execution_time'].mean():.6f} sec"
    )

    # Prepare IST CSV
    history_csv = history_df.copy()

    history_csv["created_at"] = (
        history_csv["created_at"].dt.strftime(
            "%d-%m-%Y %H:%M:%S"
        )
    )

    st.download_button(
        "Download Complete Simulation History",
        data=history_csv.to_csv(index=False),
        file_name="complete_simulation_history_IST.csv",
        mime="text/csv",
        width="stretch"
    )

    st.divider()

    # --------------------------------------------------
    # ALGORITHM PERFORMANCE SUMMARY
    # --------------------------------------------------

    st.subheader("Algorithm Performance Summary")

    performance_df = history_df.groupby("algorithm").agg(
        Total_Simulations=("id", "count"),
        Average_Success_Rate=("performance_score", "mean"),
        Average_Execution_Time=("execution_time", "mean"),
        Total_Allocated=("allocated", "sum"),
        Total_Unallocated=("unallocated", "sum")
    ).reset_index()

    performance_df.columns = [
        "Algorithm",
        "Total Simulations",
        "Average Success Rate (%)",
        "Average Execution Time (seconds)",
        "Total Allocated",
        "Total Unallocated"
    ]

    performance_df = performance_df.round(6)

    st.dataframe(
        performance_df,
        hide_index=True,
        width="stretch"
    )

    col1, col2 = st.columns(2)

    with col1:

        fig1 = px.bar(
            performance_df,
            x="Algorithm",
            y="Average Success Rate (%)",
            title="Average Algorithm Success Rate",
            color="Algorithm"
        )

        fig1.update_layout(showlegend=False)

        st.plotly_chart(
            fig1,
            width="stretch"
        )

    with col2:

        fig2 = px.bar(
            performance_df,
            x="Algorithm",
            y="Average Execution Time (seconds)",
            title="Average Algorithm Execution Time",
            color="Algorithm"
        )

        fig2.update_layout(showlegend=False)

        st.plotly_chart(
            fig2,
            width="stretch"
        )

    st.download_button(
        "Download Algorithm Performance Report",
        data=performance_df.to_csv(index=False),
        file_name="algorithm_performance_report.csv",
        mime="text/csv",
        width="stretch"
    )

else:

    st.info(
        "No simulation history found. Run an algorithm simulation first."
    )

st.divider()

# --------------------------------------------------
# 2. LATEST SIMULATION REPORT
# --------------------------------------------------

st.subheader("2. Latest Simulation Report")

if result is not None:

    allocations = result.get("allocations", [])
    unallocated = result.get("unallocated", [])

    total = len(workloads)

    allocated = metrics.get(
        "allocated",
        len(allocations)
    )

    unallocated_count = metrics.get(
        "unallocated",
        len(unallocated)
    )

    success_rate = metrics.get(
        "success_rate",
        (allocated / total * 100 if total else 0)
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Workloads", total)
    col2.metric("Allocated", allocated)
    col3.metric("Success Rate", f"{success_rate:.2f}%")

    st.write(f"**Algorithm:** {algorithm}")

    allocation_df = pd.DataFrame(allocations)

    if not allocation_df.empty:

        st.subheader("Allocation Details")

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
            "Unallocated workloads: "
            + ", ".join(map(str, unallocated))
        )

    else:

        st.success("All workloads allocated successfully!")

    st.subheader("Resource Utilization")

    col1, col2 = st.columns(2)

    col1.metric(
        "CPU Utilization",
        f"{metrics.get('cpu_utilization', 0)}%"
    )

    col2.metric(
        "RAM Utilization",
        f"{metrics.get('ram_utilization', 0)}%"
    )

    execution_time = st.session_state.get(
        "simulation_execution_time",
        0
    )

    st.metric(
        "Execution Time",
        f"{execution_time:.6f} seconds"
    )

    summary_df = pd.DataFrame([{
        "Date and Time (IST)": get_ist_time().strftime(
            "%d-%m-%Y %H:%M:%S"
        ),
        "Algorithm": algorithm,
        "Total Workloads": total,
        "Allocated": allocated,
        "Unallocated": unallocated_count,
        "Success Rate (%)": round(success_rate, 2),
        "CPU Utilization (%)": metrics.get("cpu_utilization", 0),
        "RAM Utilization (%)": metrics.get("ram_utilization", 0),
        "Execution Time (seconds)": execution_time
    }])

    st.download_button(
        "Download Latest Simulation Summary",
        data=summary_df.to_csv(index=False),
        file_name="simulation_summary_IST.csv",
        mime="text/csv"
    )

else:

    st.info(
        "No current simulation result found. "
        "Run an algorithm from Algorithm Simulation first."
    )

st.divider()

# --------------------------------------------------
# 3. ALGORITHM COMPARISON REPORT
# --------------------------------------------------

st.subheader("3. Algorithm Comparison Report")

comparison_results = st.session_state.get(
    "comparison_results"
)

if comparison_results is not None and len(comparison_results) > 0:

    comparison_df = pd.DataFrame(comparison_results)

    st.dataframe(
        comparison_df,
        hide_index=True,
        width="stretch"
    )

    st.download_button(
        "Download Algorithm Comparison",
        data=comparison_df.to_csv(index=False),
        file_name="algorithm_comparison_report.csv",
        mime="text/csv"
    )

else:

    st.info(
        "Run All Algorithm Comparisons from the Algorithm Comparison page "
        "to generate this report."
    )

st.divider()

# --------------------------------------------------
# 4. WHAT-IF ANALYSIS REPORT
# --------------------------------------------------

st.subheader("4. What-If Analysis Report")

what_if_data = st.session_state.get("what_if_data")

if what_if_data:

    original = what_if_data.get("original_metrics", {})
    alternative = what_if_data.get("scenario_metrics", {})

    comparison_data = []

    all_metrics = list(dict.fromkeys(
        list(original.keys()) + list(alternative.keys())
    ))

    for metric in all_metrics:

        original_value = original.get(metric, "N/A")
        alternative_value = alternative.get(metric, "N/A")

        comparison_data.append({
            "Metric": metric,
            "Original Configuration": original_value,
            "Alternative Configuration": alternative_value
        })

    comparison_df = pd.DataFrame(comparison_data)

    st.write(
        f"**Algorithm:** "
        f"{what_if_data.get('algorithm', 'Not available')}"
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
        "No What-If Analysis results found. Run an analysis first."
    )

st.divider()

# --------------------------------------------------
# 5. RESOURCE CONFIGURATION REPORT
# --------------------------------------------------

st.subheader("5. Resource Configuration Report")

if vms:

    vm_df = pd.DataFrame(vms)

    st.dataframe(
        vm_df,
        hide_index=True,
        width="stretch"
    )

    total_cpu = sum(
        int(vm["cpu"]) for vm in vms
    )

    total_ram = sum(
        int(vm["ram"]) for vm in vms
    )

    col1, col2 = st.columns(2)

    col1.metric("Total CPU Capacity", total_cpu)
    col2.metric("Total RAM Capacity", f"{total_ram} GB")

    st.download_button(
        "Download VM Resource Report",
        data=vm_df.to_csv(index=False),
        file_name="vm_resource_report.csv",
        mime="text/csv"
    )

else:

    st.info(
        "No virtual machine configuration available. "
        "Run a simulation to generate a resource report."
    )

st.divider()

# --------------------------------------------------
# 6. WORKLOAD REPORT
# --------------------------------------------------

st.subheader("6. Workload Report")

if workloads:

    workload_df = pd.DataFrame(workloads)

    st.dataframe(
        workload_df,
        hide_index=True,
        width="stretch"
    )

    total_cpu_required = sum(
        int(w["cpu"]) for w in workloads
    )

    total_ram_required = sum(
        int(w["ram"]) for w in workloads
    )

    col1, col2 = st.columns(2)

    col1.metric("Total CPU Required", total_cpu_required)
    col2.metric("Total RAM Required", f"{total_ram_required} GB")

    st.download_button(
        "Download Workload Report",
        data=workload_df.to_csv(index=False),
        file_name="workload_report.csv",
        mime="text/csv"
    )

else:

    st.info(
        "No workload information available. "
        "Run a simulation to generate a workload report."
    )

st.divider()

# --------------------------------------------------
# 7. REPORT SUMMARY
# --------------------------------------------------

st.subheader("7. Report Summary")

summary = {
    "Report Generated (IST)": get_ist_time().strftime(
        "%d-%m-%Y %H:%M:%S"
    ),
    "Total Virtual Machines": len(vms),
    "Total Workloads": len(workloads),
    "Total Simulation Records": len(history),
    "Algorithms Tested": (
        history_df["algorithm"].nunique()
        if not history_df.empty else 0
    )
}

for label, value in summary.items():

    st.write(f"**{label}:** {value}")

st.success(
    "Reports & Analytics module loaded successfully."
)

st.caption(
    "Cloud Resource Allocation Strategy Evaluation and Simulation Platform | Time Zone: IST"
)
