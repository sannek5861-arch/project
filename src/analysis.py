from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from load_data import load_cars


def get_total(records, field):
    return sum(r[field] for r in records)


def get_average(records, field):
    if not records:
        return 0.0
    return sum(r[field] for r in records) / len(records)


def sum_by_key(records, group_field, value_field):
    totals = {}
    for r in records:
        key = r[group_field]
        totals[key] = totals.get(key, 0.0) + r[value_field]
    return totals


def avg_by_key(records, group_field, value_field):
    sums = {}
    counts = {}
    for r in records:
        key = r[group_field]
        sums[key] = sums.get(key, 0.0) + r[value_field]
        counts[key] = counts.get(key, 0) + 1
    return {k: sums[k] / counts[k] for k in sums}


def top_category(totals_dict):
    if not totals_dict:
        return ("нет данных", 0.0)
    return max(totals_dict.items(), key=lambda item: item[1])


def compare_two_groups(records, group_field, value_field, group_a, group_b):
    vals_a = [r[value_field] for r in records if r[group_field].lower() == group_a.lower()]
    vals_b = [r[value_field] for r in records if r[group_field].lower() == group_b.lower()]
    avg_a = sum(vals_a) / len(vals_a) if vals_a else 0.0
    avg_b = sum(vals_b) / len(vals_b) if vals_b else 0.0
    return avg_a, avg_b

    def run_numpy_block(records):
    prices = np.array([r["price"] for r in records], dtype=float)
    powers = np.array([r["horsepower"] for r in records], dtype=float)

    print("NumPy prices shape:", prices.shape)
    print("NumPy prices mean / max:", round(prices.mean(), 2), round(prices.max(), 2))

    above_average = prices[prices > prices.mean()]
    print("Count above average price:", len(above_average))

    table = np.column_stack((prices, powers))
    print("NumPy table shape:", table.shape)
    print("First 3 rows, 2 cols:\n", table[:3, :2])


def make_charts(records, out_dir="charts"):
    Path(out_dir).mkdir(parents=True, exist_ok=True)

    # 1. Линия: средняя цена по годам выпуска
    by_year = avg_by_key(records, "year", "price")
    years_sorted = sorted(by_year.keys())
    year_prices = [by_year[y] for y in years_sorted]

    fig, ax = plt.subplots()
    ax.plot(years_sorted, year_prices, marker="o")
    ax.set_title("Средняя цена автомобиля по годам выпуска")
    ax.set_xlabel("Год выпуска")
    ax.set_ylabel("Средняя цена (MSRP), $")
    fig.savefig(f"{out_dir}/by_year.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 2. Столбцы: топ-8 марок по средней цене (ось от 0)
    avg_make = avg_by_key(records, "make", "price")
    top_makes = sorted(avg_make.items(), key=lambda x: x[1], reverse=True)[:8]
    makes_labels = [m for m, _ in top_makes]
    makes_vals = [v for _, v in top_makes]

    fig, ax = plt.subplots()
    ax.bar(makes_labels, makes_vals)
    ax.set_ylim(bottom=0)
    ax.set_title("Топ-8 марок по средней цене автомобиля")
    ax.set_xlabel("Марка (Make)")
    ax.set_ylabel("Средняя цена (MSRP), $")
    ax.tick_params(axis="x", rotation=30)
    fig.savefig(f"{out_dir}/by_make.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 3. Гистограмма: распределение цен (до 150 000 $)
    all_prices = [r["price"] for r in records if r["price"] <= 150000]
    fig, ax = plt.subplots()
    ax.hist(all_prices, bins=25)
    ax.set_title("Распределение цен автомобилей (до 150 000 $)")
    ax.set_xlabel("Цена (MSRP), $")
    ax.set_ylabel("Количество автомобилей")
    fig.savefig(f"{out_dir}/price_hist.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 4. Точки (scatter): мощность vs цена
    all_powers = [r["horsepower"] for r in records]
    all_prices_full = [r["price"] for r in records]
    fig, ax = plt.subplots()
    ax.scatter(all_powers, all_prices_full, alpha=0.35)
    ax.set_title("Зависимость цены от мощности двигателя")
    ax.set_xlabel("Мощность (Engine HP), л.с.")
    ax.set_ylabel("Цена (MSRP), $")
    fig.savefig(f"{out_dir}/power_vs_price.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    records = load_cars("data/source.csv")
    total_rows = len(records)
    avg_price = get_average(records, "price")
    avg_make = avg_by_key(records, "make", "price")
    best_make, best_make_val = top_category(avg_make)
    by_year = avg_by_key(records, "year", "price")
    avg_bmw, avg_toyota = compare_two_groups(records, "make", "price", "BMW", "Toyota")
    avg_price_per_hp = get_average(records, "price_per_hp")

    recent_years = sorted(by_year.keys())[-5:]
    years_summary = ", ".join(f"{y}: {by_year[y]:.0f} $" for y in recent_years)

    lines = [
        f"Строк в файле (после фильтрации): {total_rows}",
        f"Средняя цена (MSRP): {avg_price:.2f} $",
        f"Марка с самой высокой средней ценой: {best_make} ({best_make_val:.2f} $)",
        f"Средняя цена за последние 5 лет в базе: {years_summary}",
        f"Сравнение средней цены (BMW vs Toyota): {avg_bmw:.2f} $ vs {avg_toyota:.2f} $",
        f"Средняя цена за 1 л.с. (MSRP / Engine HP): {avg_price_per_hp:.2f} $",
    ]

    report_text = "\n".join(lines)
    print(report_text)

    Path("results").mkdir(parents=True, exist_ok=True)
    Path("results/answers.txt").write_text(report_text + "\n", encoding="utf-8")

    run_numpy_block(records)
    make_charts(records)


if __name__ == "__main__":
    main()