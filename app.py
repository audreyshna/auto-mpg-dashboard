import pandas as pd
import hvplot.pandas
import panel as pn

pn.extension()

url = "https://archive.ics.uci.edu/ml/machine-learning-databases/auto-mpg/auto-mpg.data"
columns = [
    "mpg", "cylinders", "displacement", "horsepower",
    "weight", "acceleration", "model_year", "origin", "car_name"
]

df = pd.read_csv(url, delim_whitespace=True, names=columns, na_values='?')
df.dropna(inplace=True)
df['origin'] = df['origin'].map({1: 'USA', 2: 'Europe', 3: 'Japan'})

origin_filter = pn.widgets.MultiSelect(
    name = 'Pilih Asal Wilayah (Origin)',
    options = list(df['origin'].unique()),
    value = list(df['origin'].unique()),
)

year_filter = pn.widgets.IntRangeSlider(
    name = 'Rentang Tahun Model',
    start = int(df['model_year'].min()),
    end = int(df['model_year'].max()),
    value = (int(df['model_year'].min()), int(df['model_year'].max())),
    step = 1
)

@pn.depends(origin_filter, year_filter)
def update_dashboard(origins, year_range):
    filtered = df[
        (df['origin'].isin(origins)) &
        (df['model_year'].between(year_range[0], year_range[1]))
    ]

    # Distribusi nilai MPG
    hist_mpg = filtered.hvplot.hist(
        'mpg', bins = 20, color = 'skyblue',
        title = 'Distribusi Nilai MPG'
    )

    # Rata-rata MPG per Cylinders
    bar_cyl = filtered.groupby('cylinders')['mpg'].mean().hvplot.bar(
        title = 'Rata-rata MPG berdasarkan Jumlah Silinder',
        xlabel = 'Jumlah Silinder',
        ylabel = 'Rata-rata MPG',
        color = 'orange'
    )

    # Hubungan antara Weight dan MPG
    scatter_weight = filtered.hvplot.scatter(
        x = 'weight', y = 'mpg', by = 'origin',
        title = 'Hubungan Weight dan MPG', alpha = 0.7, size = 70
    )

    # Tren Rata-rata MPG per Tahun
    line_trend = filtered.groupby('model_year')['mpg'].mean().hvplot.line(
        title = 'Tren Rata-rata MPG per tahun',
        xlabel = 'Tahun Model',
        ylabel = 'Rata-rata MPG',
        color = 'green'
    )

    return pn.Column(
        pn.pane.Markdown(f"### Jumlah data setelah filter: **{len(filtered)} mobil**"),
        (hist_mpg + bar_cyl).cols(2),
        (scatter_weight + line_trend).cols(2)
    )

# Dashboard
dashboard = pn.Column(
        pn.pane.Markdown("# Auto MPG Dashboard - Business Intelligence \nAnalisis Efisiensi Mobil berdasarkan Data Auto MPG"),
        pn.Row(origin_filter, year_filter),
        update_dashboard
)

dashboard.servable()

if __name__ == "__main__":
    pn.serve(dashboard, show=True)