
import pandas as pd
import numpy as np
from scipy import stats

# Load cleaned data
orders = pd.read_csv(
    "data/processed/clean_delivered_orders.csv"
)

assignments = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

# Parse dates
orders["order_date"] = pd.to_datetime(orders["order_date"])
assignments["assigned_at"] = pd.to_datetime(
    assignments["assigned_at"]
)

# Keep eligible post-launch night orders
night_orders = orders[
    (orders["since_launch"] == 1)
    & (orders["hour_band"] == "Night")
].copy()

# Attach experiment assignment
analysis = night_orders.merge(
    assignments[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

# Exclude orders before customer assignment
analysis = analysis[
    analysis["order_date"] >= analysis["assigned_at"]
]

# Count orders for every assigned user, including zero-order users
user_orders = (
    assignments[["customer_id", "experiment_group"]]
    .merge(
        analysis.groupby("customer_id").size().rename("night_orders"),
        on="customer_id",
        how="left"
    )
)

user_orders["night_orders"] = (
    user_orders["night_orders"].fillna(0)
)

control = user_orders.loc[
    user_orders["experiment_group"] == "control",
    "night_orders"
].to_numpy()

treatment = user_orders.loc[
    user_orders["experiment_group"] == "free_delivery",
    "night_orders"
].to_numpy()

# Group statistics
control_mean = control.mean()
treatment_mean = treatment.mean()

difference = treatment_mean - control_mean
lift = difference / control_mean * 100

# Welch's independent-samples t-test
test = stats.ttest_ind(
    treatment,
    control,
    equal_var=False
)

# Welch confidence interval for the difference in means
n_t = len(treatment)
n_c = len(control)

var_t = treatment.var(ddof=1)
var_c = control.var(ddof=1)

se = np.sqrt(var_t / n_t + var_c / n_c)

df = (
    (var_t / n_t + var_c / n_c) ** 2
    /
    (
        (var_t / n_t) ** 2 / (n_t - 1)
        + (var_c / n_c) ** 2 / (n_c - 1)
    )
)

critical = stats.t.ppf(0.975, df)

ci_low = difference - critical * se
ci_high = difference + critical * se

# Bootstrap confidence interval for relative lift
rng = np.random.default_rng(42)
bootstrap_lifts = []

for _ in range(10000):
    sampled_control = rng.choice(
        control, size=n_c, replace=True
    )
    sampled_treatment = rng.choice(
        treatment, size=n_t, replace=True
    )

    sampled_control_mean = sampled_control.mean()
    sampled_treatment_mean = sampled_treatment.mean()

    if sampled_control_mean > 0:
        bootstrap_lifts.append(
            (
                sampled_treatment_mean
                - sampled_control_mean
            )
            / sampled_control_mean
            * 100
        )

lift_ci = np.percentile(
    bootstrap_lifts, [2.5, 97.5]
)

# Results
print("\nEXPERIMENT FREQUENCY ANALYSIS")
print("--------------------------------")
print(f"Control assigned users: {n_c:,}")
print(f"Free-delivery assigned users: {n_t:,}")
print(f"Control night orders: {int(control.sum()):,}")
print(f"Free-delivery night orders: {int(treatment.sum()):,}")

print(f"\nControl orders/user: {control_mean:.4f}")
print(f"Free-delivery orders/user: {treatment_mean:.4f}")
print(f"Absolute difference: {difference:.4f}")
print(f"Relative lift: {lift:.2f}%")

print(f"\n95% CI for difference: [{ci_low:.4f}, {ci_high:.4f}]")
print(
    f"95% bootstrap CI for lift: "
    f"[{lift_ci[0]:.2f}%, {lift_ci[1]:.2f}%]"
)
print(f"Welch t-test p-value: {test.pvalue:.10g}")


# NIGHT CONVERSION RATE ANALYSIS

control_converted = (control > 0).sum()
treatment_converted = (treatment > 0).sum()

control_conversion = control_converted / n_c
treatment_conversion = treatment_converted / n_t

conversion_difference = (
    treatment_conversion - control_conversion
)

# Two-proportion z-test
from statsmodels.stats.proportion import proportions_ztest
from statsmodels.stats.proportion import proportion_confint

count = np.array([
    treatment_converted,
    control_converted
])

nobs = np.array([n_t, n_c])

z_stat, p_value = proportions_ztest(
    count,
    nobs,
    alternative="two-sided"
)

t_low, t_high = proportion_confint(
    treatment_converted,
    n_t,
    method="wilson"
)

c_low, c_high = proportion_confint(
    control_converted,
    n_c,
    method="wilson"
)

# Newcombe-style difference confidence interval
ci_conversion_low = (
    conversion_difference
    - np.sqrt(
        (control_conversion - c_low) ** 2
        + (t_high - treatment_conversion) ** 2
    )
)

ci_conversion_high = (
    conversion_difference
    + np.sqrt(
        (treatment_conversion - t_low) ** 2
        + (c_high - control_conversion) ** 2
    )
)

print("\nNIGHT CONVERSION ANALYSIS")
print("--------------------------------")
print(f"Control converted users: {control_converted:,}")
print(f"Free-delivery converted users: {treatment_converted:,}")
print(f"Control conversion: {control_conversion * 100:.2f}%")
print(f"Free-delivery conversion: {treatment_conversion * 100:.2f}%")
print(
    f"Conversion difference: "
    f"{conversion_difference * 100:.2f} percentage points"
)
print(
    f"95% CI: "
    f"[{ci_conversion_low * 100:.2f}, "
    f"{ci_conversion_high * 100:.2f}] percentage points"
)
print(f"Two-proportion z-test p-value: {p_value:.6f}")


# AOV SIGNIFICANCE ANALYSIS

# Attach GMV to experiment group for eligible night orders
aov_data = analysis[
    ["order_id", "experiment_group", "gmv"]
].copy()

control_aov = aov_data.loc[
    aov_data["experiment_group"] == "control",
    "gmv"
].dropna().to_numpy()

treatment_aov = aov_data.loc[
    aov_data["experiment_group"] == "free_delivery",
    "gmv"
].dropna().to_numpy()

control_mean_aov = control_aov.mean()
treatment_mean_aov = treatment_aov.mean()

aov_difference = treatment_mean_aov - control_mean_aov

aov_test = stats.ttest_ind(
    treatment_aov,
    control_aov,
    equal_var=False
)

# Welch confidence interval
n1 = len(treatment_aov)
n2 = len(control_aov)

v1 = treatment_aov.var(ddof=1)
v2 = control_aov.var(ddof=1)

aov_se = np.sqrt(v1 / n1 + v2 / n2)

aov_df = (
    (v1 / n1 + v2 / n2) ** 2
    /
    (
        (v1 / n1) ** 2 / (n1 - 1)
        + (v2 / n2) ** 2 / (n2 - 1)
    )
)

aov_critical = stats.t.ppf(0.975, aov_df)

aov_ci_low = aov_difference - aov_critical * aov_se
aov_ci_high = aov_difference + aov_critical * aov_se

print("\nAOV SIGNIFICANCE ANALYSIS")
print("--------------------------------")
print(f"Control AOV: Rs. {control_mean_aov:.2f}")
print(f"Free-delivery AOV: Rs. {treatment_mean_aov:.2f}")
print(f"AOV difference: Rs. {aov_difference:.2f}")
print(
    f"95% CI: [Rs. {aov_ci_low:.2f}, "
    f"Rs. {aov_ci_high:.2f}]"
)
print(f"Welch t-test p-value: {aov_test.pvalue:.6f}")


# CONTRIBUTION MARGIN SIGNIFICANCE ANALYSIS

# Prepare eligible night orders with experiment assignment
cm_data = analysis.merge(
    pd.read_csv("data/raw/cost_rider_by_hour.csv"),
    on="hour",
    how="left"
)

cm_data["net_revenue"] = (
    0.22 * (cm_data["gmv"] - cm_data["discount"])
    + cm_data["delivery_fee"]
)

cm_data["packaging_cost"] = 7.00

cm_data["contribution_before_store"] = (
    cm_data["net_revenue"]
    - cm_data["rider_cost_per_order"]
    - cm_data["packaging_cost"]
)

# Allocate fixed night-store cost by city across all night orders
stores = pd.read_csv("data/raw/stores.csv")

night_stores = stores[
    stores["night_enabled"].astype(str).str.lower().isin(
        ["true", "1"]
    )
]

city_store_cost = (
    night_stores.groupby("city")
    .size()
    .mul(56 * 2300.00)
)

city_night_orders = (
    cm_data.groupby("city")["order_id"].count()
)

cm_data["allocated_store_cost"] = (
    cm_data["city"].map(city_store_cost)
    / cm_data["city"].map(city_night_orders)
)

cm_data["contribution_margin"] = (
    cm_data["contribution_before_store"]
    - cm_data["allocated_store_cost"]
)

# Aggregate contribution margin to user level
user_cm = (
    cm_data.groupby("customer_id")["contribution_margin"]
    .sum()
    .rename("contribution_margin")
)

user_cm = (
    assignments[
        ["customer_id", "experiment_group"]
    ]
    .merge(user_cm, on="customer_id", how="left")
)

user_cm["contribution_margin"] = (
    user_cm["contribution_margin"].fillna(0)
)

control_cm = user_cm.loc[
    user_cm["experiment_group"] == "control",
    "contribution_margin"
].to_numpy()

treatment_cm = user_cm.loc[
    user_cm["experiment_group"] == "free_delivery",
    "contribution_margin"
].to_numpy()

control_cm_mean = control_cm.mean()
treatment_cm_mean = treatment_cm.mean()

cm_difference = treatment_cm_mean - control_cm_mean

cm_test = stats.ttest_ind(
    treatment_cm,
    control_cm,
    equal_var=False
)

# Welch confidence interval
cm_var_c = control_cm.var(ddof=1)
cm_var_t = treatment_cm.var(ddof=1)

cm_se = np.sqrt(
    cm_var_c / len(control_cm)
    + cm_var_t / len(treatment_cm)
)

cm_df = (
    (cm_var_c / len(control_cm) + cm_var_t / len(treatment_cm)) ** 2
    /
    (
        (cm_var_c / len(control_cm)) ** 2 / (len(control_cm) - 1)
        + (cm_var_t / len(treatment_cm)) ** 2 / (len(treatment_cm) - 1)
    )
)

cm_critical = stats.t.ppf(0.975, cm_df)

cm_ci_low = cm_difference - cm_critical * cm_se
cm_ci_high = cm_difference + cm_critical * cm_se

print("\nCONTRIBUTION MARGIN SIGNIFICANCE ANALYSIS")
print("--------------------------------")
print(f"Control CM/user: Rs. {control_cm_mean:.2f}")
print(f"Free-delivery CM/user: Rs. {treatment_cm_mean:.2f}")
print(f"Difference in CM/user: Rs. {cm_difference:.2f}")
print(
    f"95% CI: [Rs. {cm_ci_low:.2f}, "
    f"Rs. {cm_ci_high:.2f}]"
)
print(f"Welch t-test p-value: {cm_test.pvalue:.10g}")

# WEEKLY NOVELTY EFFECT ANALYSIS

analysis["week_start"] = (
    pd.to_datetime(analysis["order_date"])
    - pd.to_timedelta(
        pd.to_datetime(analysis["order_date"]).dt.day_of_week,
        unit="D"
    )
).dt.date

weekly_orders = (
    analysis.groupby(
        ["week_start", "customer_id"]
    )
    .size()
    .reset_index(name="night_orders")
)

weeks = sorted(analysis["week_start"].unique())

# Include every assigned user in every week, including zero-order users
weekly_grid = (
    assignments[["customer_id", "experiment_group"]]
    .assign(_key=1)
    .merge(
        pd.DataFrame({"week_start": weeks, "_key": 1}),
        on="_key"
    )
    .drop(columns="_key")
)

weekly_grid = weekly_grid.merge(
    weekly_orders,
    on=["week_start", "customer_id"],
    how="left"
)

weekly_grid["night_orders"] = (
    weekly_grid["night_orders"].fillna(0)
)

weekly_summary = (
    weekly_grid.groupby(
        ["week_start", "experiment_group"]
    )
    .agg(
        assigned_users=("customer_id", "nunique"),
        night_orders=("night_orders", "sum"),
        orders_per_user=("night_orders", "mean")
    )
    .reset_index()
)

weekly_pivot = weekly_summary.pivot(
    index="week_start",
    columns="experiment_group",
    values="orders_per_user"
)

weekly_pivot["lift_pct"] = (
    (
        weekly_pivot["free_delivery"]
        / weekly_pivot["control"]
    ) - 1
) * 100

print("\nWEEKLY NOVELTY EFFECT ANALYSIS")
print("--------------------------------")
print(weekly_pivot.round(4).to_string())