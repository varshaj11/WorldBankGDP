import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os


@st.cache_data
def load_and_clean_data(file_path):
    gdp_df = pd.read_csv(file_path)
    gdp_df["Year"] = gdp_df["Year"].astype(int)
    gdp_df = gdp_df.dropna(subset=["GDP"])
    return gdp_df



st.title("World Bank GDP Explorer (1960–2021)")


default_file_path = "GDP.csv"
if os.path.exists(default_file_path):
    gdp_clean = load_and_clean_data(default_file_path)
else:
    uploaded_file = st.file_uploader("Upload GDP.csv file", type=["csv"])
    if uploaded_file:
        gdp_clean = load_and_clean_data(uploaded_file)
    else:
        st.warning("Please upload your GDP.csv file to start.")
        st.stop()


st.sidebar.header("Options")


years = sorted(gdp_clean["Year"].unique())
year1 = st.sidebar.selectbox("Select First Year", years, index=0)
year2 = st.sidebar.selectbox("Select Second Year", years, index=len(years) - 1)


all_countries = sorted(gdp_clean["Country Name"].unique(), key=lambda x: x.lower())

selected_countries = st.sidebar.multiselect(
    "Select Countries",
    options=all_countries,
    default=[],
)


show_data = st.sidebar.button("Show Data & Visualizations")


if show_data:
    if not selected_countries:
        st.warning("Please select at least one country before proceeding.")
        st.stop()


    filtered_data = gdp_clean[gdp_clean["Country Name"].isin(selected_countries)]


    st.subheader("GDP Trend (1960–2021)")
    fig, ax = plt.subplots(figsize=(12, 6))
    for country in selected_countries:
        subset = filtered_data[filtered_data["Country Name"] == country]
        ax.plot(subset["Year"], subset["GDP"], label=country)
    plt.title("GDP Growth Over Time (1960–2021)")
    plt.xlabel("Year")
    plt.ylabel("GDP (current US$)")
    plt.legend(title="Country", bbox_to_anchor=(1.05, 1), loc="upper left")
    st.pyplot(fig)


    st.subheader(f"GDP Comparison: {year1} vs {year2}")

    comp = filtered_data[filtered_data["Year"].isin([year1, year2])]
    comp_pivot = comp.pivot(index="Country Name", columns="Year", values="GDP").dropna()

    st.dataframe(comp_pivot.sort_values(by=year2, ascending=False))


    if not comp_pivot.empty:
        fig, ax = plt.subplots(figsize=(12, 6))
        comp_pivot[[year1, year2]].plot(kind="bar", ax=ax)
        plt.title(f"GDP Comparison ({year1} vs {year2})")
        plt.ylabel("GDP (current US$)")
        plt.xlabel("Country")
        plt.xticks(rotation=45, ha="right")
        st.pyplot(fig)
    else:
        st.info("No data available for the selected countries or years.")


    latest_year = filtered_data["Year"].max()
    st.subheader(f"Top 10 Economies (Latest Year {latest_year})")

    top_latest = (
        filtered_data[filtered_data["Year"] == latest_year]
        .nlargest(10, "GDP")
    )

    fig, ax = plt.subplots(figsize=(10, 6))
    top_latest = top_latest.sort_values("GDP", ascending=True)
    ax.hlines(y=top_latest["Country Name"], xmin=0, xmax=top_latest["GDP"], color="skyblue", linewidth=3)
    ax.plot(top_latest["GDP"], top_latest["Country Name"], "o", color="navy")
    plt.title(f"Top 10 Economies in {latest_year}")
    plt.xlabel("GDP (current US$)")
    plt.ylabel("Country")
    st.pyplot(fig)


    st.subheader("Fastest Growing Economies (1960–2021 CAGR)")

    gdp_pivot = filtered_data.pivot(index="Year", columns="Country Name", values="GDP")
    growth_rates = {}
    for country in gdp_pivot.columns:
        try:
            gdp_start = gdp_pivot.loc[1960, country]
            gdp_end = gdp_pivot.loc[latest_year, country]
            if pd.notna(gdp_start) and pd.notna(gdp_end):
                cagr = ((gdp_end / gdp_start) ** (1 / (latest_year - 1960)) - 1) * 100
                growth_rates[country] = cagr
        except KeyError:
            continue

    if growth_rates:
        growth_df = pd.DataFrame.from_dict(growth_rates, orient="index", columns=["CAGR (%)"])
        top_growth = growth_df.sort_values(by="CAGR (%)", ascending=False).head(10)

        fig, ax = plt.subplots(figsize=(10, 6))
        top_growth = top_growth.sort_values("CAGR (%)", ascending=True)
        ax.hlines(y=top_growth.index, xmin=0, xmax=top_growth["CAGR (%)"], color="lightgreen", linewidth=3)
        ax.plot(top_growth["CAGR (%)"], top_growth.index, "o", color="darkgreen")
        plt.title("Top 10 Fastest Growing Economies (1960–2021)")
        plt.xlabel("CAGR (%)")
        plt.ylabel("Country")
        st.pyplot(fig)
    else:
        st.info("Not enough data to calculate growth rates for the selected countries.")
else:
    st.info("Select countries, years, and click **Show Data & Visualizations** to begin.")

