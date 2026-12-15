"""The charts of the website gallery, one cell per function.

``build_site.py`` runs each ``# %% name`` cell and shows its code as written,
below the imports. The last expression of a cell is the chart. ``# === Name``
lines start a category of the gallery.
"""
import pandas as pd
import ddplot

# === Basics

# %% bar_chart
df = pd.DataFrame({
    "fruit": ["Apple", "Banana", "Cherry", "Mango", "Orange"],
    "sales": [42, 58, 23, 35, 49],
})
ddplot.bar_chart(df, x="fruit", y="sales")

# %% horz_bar_chart
df = pd.DataFrame({
    "fruit": ["Apple", "Banana", "Cherry", "Mango", "Orange"],
    "sales": [42, 58, 23, 35, 49],
})
ddplot.horz_bar_chart(df, label="fruit", value="sales")

# %% lollipop_chart
df = pd.DataFrame({
    "fruit": ["Apple", "Banana", "Cherry", "Mango", "Orange"],
    "sales": [42, 58, 23, 35, 49],
})
ddplot.lollipop_chart(df, x="fruit", y="sales")

# %% horz_lollipop
df = pd.DataFrame({
    "fruit": ["Apple", "Banana", "Cherry", "Mango", "Orange"],
    "sales": [42, 58, 23, 35, 49],
})
ddplot.horz_lollipop(df, label="fruit", value="sales")

# %% line_chart
df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/finance-charts-apple.csv")
ddplot.line_chart(df, x="Date", y="AAPL.Close")

# %% area_chart
df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/finance-charts-apple.csv")
ddplot.area_chart(df, x="Date", y="AAPL.Close")

# %% area_band
df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/finance-charts-apple.csv")
ddplot.area_band(df, x="Date", y_lower="dn", y_upper="up")

# %% stacked_area_chart
df = pd.DataFrame({
    "year": [2020, 2021, 2022, 2023, 2024, 2025],
    "Web": [20, 28, 35, 41, 48, 60],
    "Mobile": [10, 18, 30, 44, 52, 58],
    "Desktop": [35, 33, 30, 26, 24, 20],
})
ddplot.stacked_area_chart(df, x="year")

# %% anim_line_chart
df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/finance-charts-apple.csv")
ddplot.anim_line_chart(df, x="Date", y="AAPL.Close")  # click the chart to start

# %% scatter_plot
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/penguins.csv")
ddplot.scatter_plot(df, x="flipper_length_mm", y="body_mass_g", group="species")

# %% pie_chart
df = pd.DataFrame({
    "fruit": ["Apple", "Banana", "Cherry", "Mango", "Orange"],
    "sales": [42, 58, 23, 35, 49],
})
ddplot.pie_chart(df, label="fruit", value="sales")

# %% histogram
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/penguins.csv")
ddplot.histogram(df["body_mass_g"])

# %% animated_histogram
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/geyser.csv")
ddplot.animated_histogram(df["waiting"])  # click the chart to start

# === Distributions

# %% box_plot
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/penguins.csv")
ddplot.box_plot(df, y="body_mass_g", group="species")

# %% violin_plot
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/penguins.csv")
ddplot.violin_plot(df, y="body_mass_g", group="species")

# %% density_plot
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/penguins.csv")
ddplot.density_plot(df, x="flipper_length_mm", group="species")

# %% ridgeline_plot
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/penguins.csv")
ddplot.ridgeline_plot(df, x="flipper_length_mm", group="species")

# %% beeswarm_plot
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/penguins.csv").dropna()
ddplot.beeswarm_plot(df, x="body_mass_g", group="species")

# %% hexbin_plot
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/geyser.csv")
ddplot.hexbin_plot(df, x="duration", y="waiting")

# === Proportions

# %% treemap_chart
df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/gapminderDataFiveYear.csv")
df = df[df["year"] == 2007]
ddplot.treemap_chart(df, value="pop", label="country", group="continent")

# %% sunburst_chart
df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/gapminderDataFiveYear.csv")
df = df[df["year"] == 2007]
ddplot.sunburst_chart(df, levels=["continent", "country"], value="pop")

# %% circle_packing
df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/gapminderDataFiveYear.csv")
df = df[df["year"] == 2007]
ddplot.circle_packing(df, label="country", value="pop", group="continent")

# %% waffle_chart
df = pd.DataFrame({
    "source": ["Solar", "Wind", "Hydro", "Gas"],
    "share": [30, 25, 15, 30],
})
ddplot.waffle_chart(df, category="source", value="share")

# %% crowd_chart
import numpy as np
rng = np.random.default_rng(7)
df = pd.DataFrame({
    "role": rng.choice(["Engineering", "Design", "Sales", "Support"], 48),
    "age": pd.Categorical(rng.choice(["20s", "30s", "40s", "50+"], 48),
                          categories=["20s", "30s", "40s", "50+"]),
    "site": rng.choice(["Office", "Remote", "Hybrid"], 48),
})
ddplot.crowd_chart(df, groups={"Role": "role", "Age": "age", "Site": "site"})

# %% mosaic_chart
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/titanic.csv")
ddplot.mosaic_chart(df, x="class", fill="alive")

# %% funnel_chart
df = pd.DataFrame({
    "stage": ["Visits", "Sign-ups", "Trials", "Customers"],
    "users": [12000, 5400, 2100, 860],
})
ddplot.funnel_chart(df, stage="stage", value="users")

# %% waterfall_chart
df = pd.DataFrame({
    "item": ["Sales", "Services", "Salaries", "Rent", "Taxes"],
    "amount": [500, 180, -290, -80, -60],
})
ddplot.waterfall_chart(df, x="item", y="amount")

# %% parliament_chart
df = pd.DataFrame({
    "party": ["Left", "Greens", "Centre", "Liberals", "Right"],
    "seats": [60, 45, 80, 35, 70],
})
ddplot.parliament_chart(df, "party", "seats")

# === Comparisons

# %% dumbbell_chart
df = pd.DataFrame({
    "team": ["Design", "Sales", "Support", "Product", "Data"],
    "before": [52, 61, 45, 58, 66],
    "after": [71, 68, 63, 74, 81],
})
ddplot.dumbbell_chart(df, x1="before", x2="after", y="team")

# %% slope_chart
df = pd.DataFrame({
    "team": ["Design", "Sales", "Support", "Product", "Data"],
    "before": [52, 73, 45, 58, 66],
    "after": [71, 64, 56, 77, 84],
})
ddplot.slope_chart(df, start="before", end="after", group="team")

# %% bump_chart
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/healthexp.csv")
df = df[df["Year"].isin([1980, 1990, 2000, 2010, 2020])]
ddplot.bump_chart(df, x="Year", y="Life_Expectancy", group="Country")

# %% radar_chart
df = pd.DataFrame({
    "player": ["Ana", "Ben"],
    "Speed": [88, 65],
    "Power": [60, 90],
    "Skill": [82, 70],
    "Stamina": [75, 80],
    "Vision": [90, 58],
})
ddplot.radar_chart(df, group="player")

# %% radial_bar_chart
df = pd.DataFrame({
    "goal": ["Move", "Exercise", "Stand", "Sleep"],
    "done": [85, 70, 55, 92],
})
ddplot.radial_bar_chart(df, label="goal", value="done")

# %% rose_chart
df = pd.DataFrame({
    "month": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"],
    "rain": [78, 62, 55, 48, 60, 35, 22, 30],
})
ddplot.rose_chart(df, category="month", value="rain")

# %% likert_chart
df = pd.DataFrame({
    "question": ["Easy to use"] * 5 + ["Good value"] * 5 + ["Would recommend"] * 5,
    "answer": ["Very bad", "Bad", "Neutral", "Good", "Very good"] * 3,
    "n": [4, 8, 14, 40, 34, 10, 20, 25, 30, 15, 5, 9, 18, 33, 35],
})
ddplot.likert_chart(df, question="question", response="answer", value="n")

# %% bullet_chart
ddplot.bullet_chart(value=270, ranges=[150, 225, 350], target=300)

# %% heatmap_chart
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/flights.csv")
ddplot.heatmap_chart(df, x="year", y="month", value="passengers")

# %% pulse_grid
df = pd.DataFrame({
    "day": ["Mon", "Tue", "Wed", "Thu"] * 3,
    "time": ["Morning"] * 4 + ["Noon"] * 4 + ["Evening"] * 4,
    "visits": [12, 18, 25, 20, 35, 42, 38, 47, 22, 15, 28, 33],
})
ddplot.pulse_grid(df, x="day", y="time", value="visits")

# === Time

# %% calendar_heatmap
df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/finance-charts-apple.csv")
ddplot.calendar_heatmap(df, date="Date", value="AAPL.Volume")

# %% candlestick_chart
df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/finance-charts-apple.csv").tail(60)
ddplot.candlestick_chart(df, "Date", "AAPL.Open", "AAPL.High", "AAPL.Low", "AAPL.Close")

# %% gantt_chart
df = pd.DataFrame({
    "task": ["Research", "Design", "Build", "Test", "Launch"],
    "start": ["2026-01-05", "2026-01-19", "2026-02-02", "2026-03-02", "2026-03-23"],
    "end": ["2026-01-23", "2026-02-06", "2026-03-06", "2026-03-20", "2026-03-23"],
})
ddplot.gantt_chart(df, task="task", start="start", end="end")

# %% streamgraph
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/healthexp.csv")
ddplot.streamgraph(df, x="Year", group="Country", value="Spending_USD")

# === Flows

# %% sankey_diagram
df = pd.DataFrame({
    "source": ["Salary", "Freelance", "Budget", "Budget", "Budget", "Budget"],
    "target": ["Budget", "Budget", "Rent", "Food", "Travel", "Savings"],
    "amount": [3000, 800, 1400, 900, 500, 1000],
})
ddplot.sankey_diagram(df, source="source", target="target", value="amount")

# %% chord_diagram
df = pd.DataFrame({
    "from": ["Asia", "Asia", "Europe", "Europe", "Africa", "Africa", "America"],
    "to": ["Europe", "America", "America", "Asia", "Europe", "Asia", "Europe"],
    "value": [30, 40, 18, 12, 25, 10, 8],
})
ddplot.chord_diagram(df)

# %% network_graph
df = pd.DataFrame({
    "person": ["Ana", "Ana", "Ana", "Ben", "Chloe", "Dev", "Dev", "Eve", "Farid", "Gus"],
    "friend": ["Ben", "Chloe", "Dev", "Chloe", "Dev", "Eve", "Farid", "Farid", "Gus", "Hana"],
})
ddplot.network_graph(df, from_="person", to="friend")

# === Races

# %% bar_chart_race
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/healthexp.csv")
ddplot.bar_chart_race(df, x="Spending_USD", y="Country", time="Year")

# %% line_race
df = pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/healthexp.csv")
ddplot.line_race(df, x="Year", y="Life_Expectancy", group="Country")

# %% bubble_race
df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/gapminderDataFiveYear.csv")
ddplot.bubble_race(df, x="gdpPercap", y="lifeExp", id="country", time="year", size="pop", group="continent", x_scale="log")

# %% radial_bar_race
df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/gapminderDataFiveYear.csv")
ddplot.radial_bar_race(df, label="country", value="pop", time="year")

# %% treemap_race
df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/gapminderDataFiveYear.csv")
ddplot.treemap_race(df, label="country", value="pop", time="year", group="continent")

# %% donut_race
df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/gapminderDataFiveYear.csv")
ddplot.donut_race(df, label="continent", value="pop", time="year")

# === Gauges and fun

# %% gauge_chart
ddplot.gauge_chart(72)

# %% liquid_chart
ddplot.liquid_chart(0.55)

# %% heart_fill
ddplot.heart_fill(0.7)

# %% glass_fill
ddplot.glass_fill(0.75)

# %% plant_growth
ddplot.plant_growth(0.8)

# %% flame
ddplot.flame(60)

# %% flower
ddplot.flower()

# %% hair_growth
ddplot.hair_growth(0.7)

# %% nose_growth
ddplot.nose_growth(0.6)

# %% muscle_growth
ddplot.muscle_growth(0.8)

# %% create_flag
ddplot.create_flag("algeria")

# %% create_bundesland_flag
ddplot.create_bundesland_flag("Hamburg")
