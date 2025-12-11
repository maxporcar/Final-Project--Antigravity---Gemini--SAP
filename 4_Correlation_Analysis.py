import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from statsmodels.stats.outliers_influence import variance_inflation_factor

def main():
    # 1. Load Data
    input_file = 'final_analytical_dataset.csv'
    try:
        df = pd.read_csv(input_file, sep=';', decimal='.')
    except FileNotFoundError:
        print(f"Error: {input_file} not found. Run script 3 first.")
        return

    # 2. Select Variables (SAP)
    # Revenue_Growth, RnD_Intensity, Operating_Margin, Market_Return, EPS, ROE, Current_Ratio, FCF
    # Exclude Stock_Price (DV) and Year
    
    # Identify Independent Variables (IVs)
    # Using available variables from dataset construction
    potential_ivs = ['Revenue_Growth', 'RnD_Intensity', 'Operating_Margin', 'Market_Return', 'EPS', 'ROE', 'ROA', 'Debt_to_Equity']
    ivs = [c for c in potential_ivs if c in df.columns]
    
    data = df[ivs].dropna()
    print(f"Correlation Analysis N={len(data)}")
    
    # 3. Correlation Matrix
    corr_matrix = data.corr()
    print("\n--- Correlation Matrix ---")
    print(corr_matrix)
    
    # Plot
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f", linewidths=0.5)
    plt.tight_layout()
    plt.savefig('4_correlation_matrix.png', dpi=300)
    print("Saved 4_correlation_matrix.png")
    plt.show()
    
    # 4. VIF (Multicollinearity)
    print("\n--- Variance Inflation Factor (VIF) ---")
    vif_data = pd.DataFrame()
    vif_data["Variable"] = data.columns
    vif_data["VIF"] = [variance_inflation_factor(data.values, i) for i in range(data.shape[1])]
    
    print(vif_data.to_string(index=False))

if __name__ == "__main__":
    main()
