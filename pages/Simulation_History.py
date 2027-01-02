
import streamlit as st
import pandas as pd

from utils.theme import apply_theme
from utils.database import initialize_database, load_simulation_history

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Simulation History",
    page_icon="📊",
    layout="wide"
)

apply_theme()
initialize_database()

st.title("Simulation History")
st.caption(
    "View, analyse and compare previously executed cloud resource allocation simulations. "
    "All timestamps are displayed in Indian Standard Time (IST)."
)

st.divider()

# --------------------------------------------------
# LOAD SIMULATION HISTORY
# --------------------------------------------------

history = load_simulation_history()

if history:

    df = pd.DataFrame(history)

    # Convert database UTC timestamps to IST
    df["created_at"] = (
        pd.to_datetime(
            df["created_at"],
            errors="coerce"
        ) + pd.Timedelta(hours=5, minutes=30)
    )

    df["execution_time"] = pd.to_numeric(
        df["execution_time"],
        errors="coerce"
    )

    df["performance_score"] = pd.to_numeric(
        df["performance_score"],
        errors="coerce"
    )

    df = df.sort_values(
        by="id",
        ascending=False
    ).reset_index(drop=True)

    # --------------------------------------------------
    # 1. SIMULATION OVERVIEW
    # --------------------------------------------------

    st.subheader("1. Simulation Overview")

    total_simulations = len(df)
    algorithms_tested = df["algorithm"].nunique()
    average_success = df["performance_score"].mean()
    average_execution = df["execution_time"].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Simulations", total_simulations)
    col2.metric("Algorithms Tested", algorithms_tested)
    col3.metric("Average Success Rate", f"{average_success:.2f}%")
    col4.metric("Average Execution Time", f"{average_execution:.6f} sec")

    st.divider()

    # --------------------------------------------------
    # 2. FILTER SIMULATION RECORDS
    # --------------------------------------------------

    st.subheader("2. Filter Simulation Records")

    col1, col2 = st.columns(2)

    with col1:
        selected_algorithms = st.multiselect(
            "Select Algorithms",
            options=sorted(df["algorithm"].unique()),
            default=sorted(df["algorithm"].unique())
        )

    with col2:
        search_id = st.text_input(
            "Search Simulation ID",
            placeholder="Enter simulation ID"
        )

    filtered_df = df[
        df["algorithm"].isin(selected_algorithms)
    ].copy()

    if search_id.strip():

        if search_id.strip().isdigit():

            filtered_df = filtered_df[
                filtered_df["id"] == int(search_id.strip())
            ]

        else:
            filtered_df = filtered_df.iloc[0:0]

    # --------------------------------------------------
    # 3. SAVED SIMULATION RECORDS
    # --------------------------------------------------

    st.subheader("3. Saved Simulation Records")

    if not filtered_df.empty:

        display_df = filtered_df.rename(columns={
            "id": "Simulation ID",
            "algorithm": "Algorithm",
            "allocated": "Allocated",
            "unallocated": "Unallocated",
            "performance_score": "Success Rate (%)",
            "execution_time": "Execution Time (seconds)",
            "created_at": "Date and Time (IST)"
        }).copy()

        display_df["Date and Time (IST)"] = (
            display_df["Date and Time (IST)"].dt.strftime(
                "%d-%m-%Y %H:%M:%S"
            )
        )

        display_df["Execution Time (seconds)"] = (
            display_df["Execution Time (seconds)"].map(
                lambda value: (
                    f"{value:.8f}" if pd.notna(value) else "N/A"
                )
            )
        )

        st.dataframe(
            display_df,
            hide_index=True,
            width="stretch"
        )

        st.caption(
            f"Showing {len(filtered_df)} of {total_simulations} simulation records. "
            "Time zone: IST (UTC+05:30)."
        )

    else:

        st.warning(
            "No simulation records match the selected filters."
        )

    st.divider()

    # --------------------------------------------------
    # 4. ALGORITHM PERFORMANCE COMPARISON
    # --------------------------------------------------

    st.subheader("4. Algorithm Performance Comparison")

    if not filtered_df.empty:

        comparison = filtered_df.groupby("algorithm").agg(
            Total_Simulations=("id", "count"),
            Average_Success_Rate=("performance_score", "mean"),
            Average_Execution_Time=("execution_time", "mean"),
            Total_Allocated=("allocated", "sum"),
            Total_Unallocated=("unallocated", "sum")
        ).reset_index()

        comparison = comparison.rename(columns={
            "algorithm": "Algorithm",
            "Total_Simulations": "Total Simulations",
            "Average_Success_Rate": "Average Success Rate (%)",
            "Average_Execution_Time": "Average Execution Time (seconds)",
            "Total_Allocated": "Total Allocated",
            "Total_Unallocated": "Total Unallocated"
        })

        comparison = comparison.sort_values(
            by=[
                "Average Success Rate (%)",
                "Average Execution Time (seconds)"
            ],
            ascending=[False, True]
        ).reset_index(drop=True)

        comparison.insert(
            0,
            "Rank",
            range(1, len(comparison) + 1)
        )

        st.dataframe(
            comparison.round(6),
            hide_index=True,
            width="stretch"
        )

        st.divider()

        # --------------------------------------------------
        # 5. SUCCESS RATE CHART
        # --------------------------------------------------

        st.subheader("5. Algorithm Success Rate")

        success_chart = comparison.set_index("Algorithm")[
            "Average Success Rate (%)"
        ]

        st.bar_chart(success_chart)

        # --------------------------------------------------
        # 6. EXECUTION TIME CHART
        # --------------------------------------------------

        st.subheader("6. Algorithm Execution Time")

        execution_chart = comparison.set_index("Algorithm")[
            "Average Execution Time (seconds)"
        ]

        st.bar_chart(execution_chart)

        # --------------------------------------------------
        # 7. WORKLOAD ALLOCATION CHART
        # --------------------------------------------------

        st.subheader("7. Workload Allocation Comparison")

        allocation_chart = comparison.set_index("Algorithm")[
            ["Total Allocated", "Total Unallocated"]
        ]

        st.bar_chart(allocation_chart)

        st.divider()

        # --------------------------------------------------
        # 8. PERFORMANCE ANALYSIS
        # --------------------------------------------------

        st.subheader("8. Performance Analysis")

        best_success = comparison.iloc[0]

        fastest = comparison.loc[
            comparison["Average Execution Time (seconds)"].idxmin()
        ]

        col1, col2 = st.columns(2)

        with col1:
            st.success(
                f"**Highest-ranked algorithm:** {best_success['Algorithm']}\n\n"
                f"Average success rate: "
                f"{best_success['Average Success Rate (%)']:.2f}%"
            )

        with col2:
            st.info(
                f"**Fastest algorithm:** {fastest['Algorithm']}\n\n"
                f"Average execution time: "
                f"{fastest['Average Execution Time (seconds)']:.8f} seconds"
            )

        st.divider()

        # --------------------------------------------------
        # 9. DOWNLOAD REPORTS
        # --------------------------------------------------

        st.subheader("9. Download Simulation Reports")

        # Prepare CSV with IST timestamps
        csv_df = filtered_df.copy()

        csv_df["created_at"] = (
            csv_df["created_at"].dt.strftime("%d-%m-%Y %H:%M:%S")
        )

        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                "Download Simulation History CSV",
                data=csv_df.to_csv(index=False),
                file_name="simulation_history_IST.csv",
                mime="text/csv",
                width="stretch"
            )

        with col2:
            st.download_button(
                "Download Algorithm Comparison CSV",
                data=comparison.to_csv(index=False),
                file_name="algorithm_comparison_history.csv",
                mime="text/csv",
                width="stretch"
            )

    else:

        st.info(
            "Select at least one algorithm or clear the simulation ID search "
            "to view performance comparisons."
        )

else:

    st.info(
        "No simulation history found. Run an algorithm simulation first."
    )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Cloud Resource Allocation Strategy Evaluation and Simulation Platform | Time Zone: IST"
)
