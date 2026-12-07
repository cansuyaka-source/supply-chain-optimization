
from pathlib import Path
import numpy as np
import pandas as pd
import pulp


# ==============================================================================
# 1. PARAMETRELER VE VARSAYIMLAR (METAL FABRİKASI TEDARİK ZİNCİRİ)
# ==============================================================================
PARAMS = {
    "regions": 40,
    "holding_rate": 0.15,
    "z_score": 1.645,  # %95 hizmet düzeyi
    "review_period_T": 1.0,
    "lead_time_L": 0.5,
    "mean_demand_per_region": 1000.0,
    "std_demand_per_region": 250.0,
}

# Stok senaryoları ve yıllık maliyetler ($)
STOCK_COSTS = {
    "Mevcut_Durum": 5_706_000.0,
    "Alternatif_1": 2_679_075.0,
    "Alternatif_2_Merkezi": 1_441_439.0,
}

# Ortalama yıllık yurtdışı taşıma maliyetleri ($)
INTL_CARRIER_COSTS = {
    "Sirket_A": 3_150_000.0,
    "Sirket_B": 3_320_000.0,
    "Sirket_C": 3_410_000.0,
}

# Ortalama yıllık yurtiçi taşıma maliyetleri ($)
DOM_CARRIER_COSTS = {
    "Sirket_1": 2_180_000.0,
    "Sirket_2": 1_950_000.0,
    "Sirket_3": 2_090_000.0,
}

# Hammadde taşıma yöntemleri ve mesafe birimleri
RAW_MATERIAL_METHODS = {
    "Direct_Shipping": {"extra_cost": 0.0, "distance": 36.0},
    "Milk_Run": {"extra_cost": 0.0, "distance": 19.0},
}


# ==============================================================================
# 2. RİSK HAVUZLAMA (RISK POOLING) TEORİK DOĞRULAMA HESABI
# ==============================================================================
def calculate_risk_pooling_metrics(params: dict) -> pd.DataFrame:
    """Merkezi vs. yerel stoklama için çevrim ve emniyet stoku metriklerini hesaplar."""
    n = params["regions"]
    t = params["review_period_T"]
    l = params["lead_time_L"]
    z = params["z_score"]
    mu = params["mean_demand_per_region"]
    sigma = params["std_demand_per_region"]

    # Yerel (40 bölge ayrı)
    q_local = t * mu
    ci_local_total = n * (q_local / 2.0)
    ss_local_total = n * (z * sigma * np.sqrt(t + l))

    # Merkezi (Risk Pooling: sigma_c = sqrt(N) * sigma)
    q_central = t * (n * mu)
    ci_central = q_central / 2.0
    sigma_c = np.sqrt(n) * sigma
    ss_central = z * sigma_c * np.sqrt(t + l)

    return pd.DataFrame(
        [
            {
                "Senaryo": "Yerel_Stoklama_40_Bolge",
                "Toplam_Cevrim_Stoku": round(ci_local_total, 2),
                "Toplam_Emniyet_Stoku": round(ss_local_total, 2),
                "Toplam_Ortalama_Stok": round(ci_local_total + ss_local_total, 2),
            },
            {
                "Senaryo": "Merkezi_Stoklama_Risk_Pooling",
                "Toplam_Cevrim_Stoku": round(ci_central, 2),
                "Toplam_Emniyet_Stoku": round(ss_central, 2),
                "Toplam_Ortalama_Stok": round(ci_central + ss_central, 2),
            },
        ]
    )


# ==============================================================================
# 3. AHP AĞIRLIK VE TUTARLILIK (CR) ANALİZİ
# ==============================================================================
def run_ahp_analysis() -> tuple[pd.DataFrame, float]:
    """Kriter ağırlıklarını ve tutarlılık oranını (CR) hesaplar."""
    criteria = ["Maliyet", "Teslimat_Suresi", "Guvenilirlik", "Esneklik"]
    pairwise = np.array(
        [
            [1.0, 3.0, 4.0, 5.0],
            [1 / 3, 1.0, 2.0, 3.0],
            [1 / 4, 1 / 2, 1.0, 2.0],
            [1 / 5, 1 / 3, 1 / 2, 1.0],
        ]
    )

    col_sums = pairwise.sum(axis=0)
    norm_matrix = pairwise / col_sums
    weights = norm_matrix.mean(axis=1)

    n = pairwise.shape[0]
    lambda_max = np.mean((pairwise @ weights) / weights)
    ci = (lambda_max - n) / (n - 1)
    ri_table = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12}
    cr = ci / ri_table[n]

    df_weights = pd.DataFrame(
        {
            "Kriter": criteria,
            "Agirlik": np.round(weights, 4),
            "Tutarlilik_Orani_CR": round(float(cr), 4),
            "Durum": "Tutarli (CR < 0.10)" if cr < 0.10 else "Tutarsiz",
        }
    )
    return df_weights, float(cr)


# ==============================================================================
# 4. İKİ AŞAMALI MILP OPTİMİZASYON MODELİ (PuLP + CBC)
# ==============================================================================
def solve_two_stage_milp(
    stock_costs: dict,
    intl_costs: dict,
    dom_costs: dict,
    raw_methods: dict,
) -> dict:
    """
    Aşama 1: Toplam yıllık tedarik zinciri maliyetini minimize eder.
    Aşama 2: Minimum maliyeti koruyarak hammadde taşıma mesafesini minimize eder.
    """
    solver = pulp.PULP_CBC_CMD(msg=False)

    def build_base_model(name: str):
        prob = pulp.LpProblem(name, pulp.LpMinimize)
        x = pulp.LpVariable.dicts("x_stock", stock_costs.keys(), cat="Binary")
        y = pulp.LpVariable.dicts("y_intl", intl_costs.keys(), cat="Binary")
        z = pulp.LpVariable.dicts("z_dom", dom_costs.keys(), cat="Binary")
        w = pulp.LpVariable.dicts("w_raw", raw_methods.keys(), cat="Binary")

        cost_expr = (
            pulp.lpSum(stock_costs[i] * x[i] for i in stock_costs)
            + pulp.lpSum(intl_costs[j] * y[j] for j in intl_costs)
            + pulp.lpSum(dom_costs[k] * z[k] for k in dom_costs)
            + pulp.lpSum(raw_methods[m]["extra_cost"] * w[m] for m in raw_methods)
        )
        dist_expr = pulp.lpSum(raw_methods[m]["distance"] * w[m] for m in raw_methods)

        prob += pulp.lpSum(x[i] for i in stock_costs) == 1, "Single_Stock_Policy"
        prob += pulp.lpSum(y[j] for j in intl_costs) == 1, "Single_Intl_Carrier"
        prob += pulp.lpSum(z[k] for k in dom_costs) == 1, "Single_Dom_Carrier"
        prob += pulp.lpSum(w[m] for m in raw_methods) == 1, "Single_Raw_Method"

        return prob, x, y, z, w, cost_expr, dist_expr

    # Aşama 1: Finansal Optimum
    prob1, _, _, _, _, cost1, _ = build_base_model("MetalPlant_Stage1_MinCost")
    prob1 += cost1, "Total_Annual_Cost"
    status1 = prob1.solve(solver)
    opt_cost = float(pulp.value(prob1.objective))

    # Aşama 2: Finansal Optimumu Koruyarak Mesafe Minimizasyonu
    prob2, x2, y2, z2, w2, cost2, dist2 = build_base_model("MetalPlant_Stage2_MinDistance")
    prob2 += dist2, "Total_Raw_Material_Distance"
    prob2 += cost2 <= opt_cost + 1e-4, "Preserve_Optimal_Cost"
    status2 = prob2.solve(solver)

    return {
        "stage1_status": pulp.LpStatus[status1],
        "stage2_status": pulp.LpStatus[status2],
        "optimal_annual_cost_usd": round(opt_cost, 2),
        "optimal_raw_distance_unit": round(float(pulp.value(prob2.objective)), 2),
        "selected_stock_policy": next(i for i in stock_costs if pulp.value(x2[i]) > 0.5),
        "selected_intl_carrier": next(j for j in intl_costs if pulp.value(y2[j]) > 0.5),
        "selected_dom_carrier": next(k for k in dom_costs if pulp.value(z2[k]) > 0.5),
        "selected_raw_method": next(m for m in raw_methods if pulp.value(w2[m]) > 0.5),
    }


# ==============================================================================
# 5. ANA ÇALIŞTIRMA VE EXCEL RAPORLAMA
# ==============================================================================
def main() -> None:
    df_risk_pooling = calculate_risk_pooling_metrics(PARAMS)
    df_ahp, _ = run_ahp_analysis()
    milp_result = solve_two_stage_milp(
        STOCK_COSTS, INTL_CARRIER_COSTS, DOM_CARRIER_COSTS, RAW_MATERIAL_METHODS
    )

    df_milp = pd.DataFrame([milp_result])
    df_stock_comparison = pd.DataFrame(
        [{"Senaryo": k, "Yillik_Maliyet_USD": v} for k, v in STOCK_COSTS.items()]
    )

    output_dir = Path(__file__).resolve().parent.parent / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    excel_path = output_dir / "metal_plant_sonuclar.xlsx"

    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        df_milp.to_excel(writer, sheet_name="MILP_Optimal_Kararlar", index=False)
        df_stock_comparison.to_excel(writer, sheet_name="Stok_Senaryolari", index=False)
        df_risk_pooling.to_excel(writer, sheet_name="Risk_Pooling_Analizi", index=False)
        df_ahp.to_excel(writer, sheet_name="AHP_Kriter_Agirliklari", index=False)

    print("=== Metal Fabrikası Tedarik Zinciri İki Aşamalı MILP Sonuçları ===")
    for key, val in milp_result.items():
        print(f"- {key}: {val}")
    print(f"\nExcel raporu oluşturuldu: {excel_path}")


if __name__ == "__main__":
    main()