
import streamlit as st
import pandas as pd

from simulation.engine import run_allocation
from simulation.sample_data import SAMPLE_WORKLOADS, SAMPLE_VMS
from metrics.calculator import calculate_metrics

st.set_page_config(
    page_title="Algorithm Comparison",
    page_icon="📊",
    layout="wide"
)

st.title("Algorithm Performance Comparison")
st.caption("Compare six cloud resource allocation algorithms")

algorithms = [
    "First Fit",
    "Best Fit",
    "NSGA-II",
    "PSO",
    "ACO",
    "GWO"
]

if st.button("Run All Algorithms", type="primary", width="stretch"):

    results = []
    allocation_details = {}

    for algorithm in algorithms:
        result = run_allocation(
            algorithm,
            SAMPLE_WORKLOADS,
            SAMPLE_VMS
        )

        metrics = calculate_metrics(
            result,
            SAMPLE_WORKLOADS,
            SAMPLE_VMS
        )

        results.append({
            "Algorithm": algorithm,
            "Allocated": metrics["allocated"],
            "Unallocated": metrics["unallocated"],
            "CPU Utilization (%)": metrics["cpu_utilization"],
            "RAM Utilization (%)": metrics["ram_utilization"],
            "Success Rate (%)": metrics["success_rate"]
        })

        allocation_details[algorithm] = result

    df = pd.DataFrame(results)

    st.subheader("Performance Results")

    col1, col2, col3 = st.columns(3)

    col1.metric("Algorithms Tested", len(algorithms))
    col2.metric("Total Workloads", len(SAMPLE_WORKLOADS))
    col3.metric("Total Virtual Machines", len(SAMPLE_VMS))

    st.dataframe(df, width="stretch", hide_index=True)

    st.subheader("Success Rate Comparison")

    chart_data = df.set_index("Algorithm")[["Success Rate (%)"]]
    st.bar_chart(chart_data)

    st.subheader("CPU and RAM Utilization")

    utilization_data = df.set_index("Algorithm")[
        ["CPU Utilization (%)", "RAM Utilization (%)"]
    ]

    st.bar_chart(utilization_data)

    st.subheader("Individual Allocation Details")

    selected_algorithm = st.selectbox(
        "Select Algorithm",
        algorithms
    )

    st.dataframe(
        pd.DataFrame(
            allocation_details[selected_algorithm]["allocations"]
        ),
        width="stretch",
        hide_index=True
    )

    st.success("All six algorithms executed successfully!")

else:
    st.info("Click Run All Algorithms to start the comparison.")
