import pandas as pd
import numpy as np
import statsmodels.api as sm
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.stattools import durbin_watson
from statsmodels.stats.diagnostic import het_breuschpagan

def main():
    # 1. Load Data
    input_file = 'final_analytical_dataset.csv'
    try:
        df = pd.read_csv(input_file, sep=';', decimal='.')
    except FileNotFoundError:
        print(f"Error: {input_file} not found.")
        return
        
    # Variables (Same as Step 5)
    Y_col = 'Stock_Price'
    X_cols = ['Revenue', 'Net_Income', 'EPS', 'Debt_to_Equity', 'RD_Expense', 'Market_Return']
    
    # Filter & Drop NaNs
    data = df[[Y_col] + X_cols].dropna()
    Y = data[Y_col]
    X = data[X_cols]
    X_const = sm.add_constant(X)
    
    # 2. Run Model
    model = sm.OLS(Y, X_const).fit()
    residuals = model.resid
    fitted = model.fittedvalues
    
    # 3. Calculate Metrics
    n = len(data)
    p = len(X_cols)
    rmse = np.sqrt(model.mse_resid)
    r2 = model.rsquared
    adj_r2 = model.rsquared_adj
    f_stat = model.fvalue
    f_pvalue = model.f_pvalue
    
    # 4. Assumption Tests
    # A. Linearity (Visual Check mostly, but here we assume met if no weirdness)
    # B. Normality (Shapiro-Wilk)
    shapiro_stat, shapiro_p = stats.shapiro(residuals)
    normality_status = "✓ Met" if shapiro_p > 0.05 else "⚠️ Violated"
    
    # C. Homoscedasticity (Breusch-Pagan)
    bp_stat, bp_p, _, _ = het_breuschpagan(residuals, X_const)
    homo_status = "✓ Met" if bp_p > 0.05 else "⚠️ Violated"
    
    # D. Independence (Durbin-Watson)
    dw_stat = durbin_watson(residuals)
    indep_status = "✓ Met" if 1.5 <= dw_stat <= 2.5 else "⚠️ Check Time Series"
    
    # E. Multicollinearity (VIF)
    vif_data = pd.DataFrame()
    vif_data["Variable"] = X.columns
    vif_data["VIF"] = [variance_inflation_factor(X_const.values, i+1) for i in range(len(X.columns))] # +1 skips const
    max_vif = vif_data["VIF"].max()
    multi_status = "✓ Met" if max_vif < 5 else "⚠️ High VIF"
    
    # F. Influential Outliers (Cook's D)
    influence = model.get_influence()
    cooks_d = influence.cooks_distance[0]
    max_cooks = np.max(cooks_d)
    outlier_status = "✓ Met" if max_cooks < 1 else "⚠️ Inspect Points"

    # =========================================================================
    # IMAGE 1: TABLES (Metrics + Tests + VIF)
    # =========================================================================
    fig, axes = plt.subplots(3, 1, figsize=(10, 12), gridspec_kw={'height_ratios': [1, 2, 2.5]})
    fig.patch.set_facecolor('white')
    
    # --- Table 1: Model Fit Summary ---
    ax1 = axes[0]
    ax1.axis('off')
    metrics_text = (
        f"Multiple R-squared:  {r2:.3f}\n"
        f"Adjusted R-squared:  {adj_r2:.3f}\n"
        f"F-statistic:         {f_stat:.1f} (p={f_pvalue:.3f})\n"
        f"RMSE:                {rmse:.2f}\n"
        f"Observations:        {n}"
    )
    ax1.text(0.05, 0.5, metrics_text, fontsize=12, family='monospace', va='center')
    ax1.set_title("Model Fit Summary", loc='left', fontsize=14, fontweight='bold')
    
    # --- Table 2: Assumption Tests ---
    ax2 = axes[1]
    ax2.axis('off')
    test_data = [
        ["Normality", "Shapiro-Wilk", f"p = {shapiro_p:.2f}", "Residuals normal", normality_status],
        ["Homoscedasticity", "Breusch-Pagan", f"p = {bp_p:.2f}", "Constant variance", homo_status],
        ["Independence", "Durbin-Watson", f"DW = {dw_stat:.2f}", "No autocorrelation", indep_status],
        ["Multicollinearity", "Max VIF", f"{max_vif:.1f}", "VIF < 5 desirable", multi_status],
        ["Influential Cases", "Max Cook's D", f"{max_cooks:.2f}", "D < 1 desirable", outlier_status]
    ]
    cols2 = ["Assumption", "Test", "Result", "Interpretation", "Status"]
    tbl2 = ax2.table(cellText=test_data, colLabels=cols2, loc='center', cellLoc='left', colLoc='left')
    style_table(tbl2)
    ax2.set_title("Assumption Test Results", loc='left', fontsize=14, fontweight='bold')
    
    # --- Table 3: VIF Details ---
    ax3 = axes[2]
    ax3.axis('off')
    vif_display = []
    for _, row in vif_data.iterrows():
        status = "✓ OK" if row['VIF'] < 5 else "⚠️ High"
        vif_display.append([row['Variable'], f"{row['VIF']:.2f}", status])
    
    tbl3 = ax3.table(cellText=vif_display, colLabels=["Variable", "VIF", "Status"], loc='center', cellLoc='left')
    style_table(tbl3)
    ax3.set_title("VIF Details (Multicollinearity)", loc='left', fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('6_evaluation_tables.png', dpi=300, bbox_inches='tight')
    print("Saved 6_evaluation_tables.png")

    # =========================================================================
    # IMAGE 2: DIAGNOSTIC PLOTS
    # =========================================================================
    fig2, axes2 = plt.subplots(3, 2, figsize=(14, 15))
    fig2.suptitle("Regression Diagnostic Plots", fontsize=16, fontweight='bold')
    
    # 1. Residuals vs Fitted
    sns.residplot(x=fitted, y=residuals, lowess=True, ax=axes2[0,0], 
                  line_kws={'color': 'red', 'lw': 1}, scatter_kws={'alpha': 0.6})
    axes2[0,0].set_title("Residuals vs Fitted (Linearity)")
    axes2[0,0].set_xlabel("Fitted Values")
    axes2[0,0].set_ylabel("Residuals")
    axes2[0,0].axhline(0, color='grey', linestyle='--')
    
    # 2. Q-Q Plot
    stats.probplot(residuals, dist="norm", plot=axes2[0,1])
    axes2[0,1].set_title("Normal Q-Q (Normality)")
    
    # 3. Scale-Location
    norm_resid = model.get_influence().resid_studentized_internal
    sqrt_resid = np.sqrt(np.abs(norm_resid))
    axes2[1,0].scatter(fitted, sqrt_resid, alpha=0.6)
    sns.regplot(x=fitted, y=sqrt_resid, scatter=False, ci=False, lowess=True, 
                line_kws={'color': 'red', 'lw': 1}, ax=axes2[1,0])
    axes2[1,0].set_title("Scale-Location (Homoscedasticity)")
    axes2[1,0].set_ylabel("√|Standardized Residuals|")
    
    # 4. Residuals vs Leverage
    sm.graphics.influence_plot(model, ax=axes2[1,1], criterion="cooks")
    axes2[1,1].set_title("Residuals vs Leverage (Influential Points)")
    
    # 5. Histogram of Residuals
    sns.histplot(residuals, kde=True, ax=axes2[2,0], color='blue', alpha=0.6)
    axes2[2,0].set_title("Histogram of Residuals (Normality Check)")
    axes2[2,0].set_xlabel("Residual Value")
    
    # 6. Blank (Remove last slot)
    axes2[2,1].axis('off')
    
    plt.tight_layout()
    plt.savefig('6_diagnostic_plots.png', dpi=300)
    print("Saved 6_diagnostic_plots.png")
    # plt.show()

def style_table(table):
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1.0, 1.8)
    for (row, col), cell in table.get_celld().items():
        cell.set_facecolor('white')
        cell.set_edgecolor('#bfbfbf')
        cell.set_linewidth(0.5)
        if row == 0:
            cell.set_text_props(weight='bold')

if __name__ == "__main__":
    main()
