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