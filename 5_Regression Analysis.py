# 5. Regression Analysis
import pandas as pd
import statsmodels.api as sm
import matplotlib.pyplot as plt
import numpy as np
import os

def main():
    # 1. Load Data
    input_file = 'final_analytical_dataset.csv'
    try:
        df = pd.read_csv(input_file, sep=';', decimal='.')
        print(f"Loaded {input_file} successfully. Columns: {len(df.columns)}")
    except FileNotFoundError:
        print(f"Error: {input_file} not found. Run script 3 first.")
        return

    # 2. Select Variables (Model Specification)
    # Target: Stock_Price
    # Predictors: Revenue, Net_Income, EPS, Debt_to_Equity, RD_Expense, Market_Return
    
    Y_col = 'Stock_Price'
    X_cols = ['Revenue', 'Net_Income', 'EPS', 'Debt_to_Equity', 'RD_Expense', 'Market_Return']
    
    # Filter for available columns
    X_cols = [c for c in X_cols if c in df.columns]
    
    # Drop NaNs for regression
    data = df[[Y_col] + X_cols].dropna()
    print(f"Regression Analysis N={len(data)}")
    
    Y = data[Y_col]
    X = data[X_cols]
    X = sm.add_constant(X)
    
    # 3. Fit Model (OLS)
    model = sm.OLS(Y, X).fit()
    
    print("\n" + "="*80)
    print("REGRESSION MODEL SUMMARY")
    print("="*80)
    print(model.summary())
    print("="*80 + "\n")
    
    # Save Summary Text
    with open('regression_summary.txt', 'w') as f:
        f.write(str(model.summary()))

    # 4. Generate Results Table (Image)
    # Extract data
    table_data = []
    
    # Add Intercept
    if 'const' in model.params:
        add_row(table_data, model, 'const', '(Intercept)')
        
    for col in X_cols:
        if col in model.params:
            add_row(table_data, model, col, col)
            
    res_df = pd.DataFrame(table_data, columns=['Variable', 'Coefficient (β)', 'Std Error', 't-value', 'p-value', '95% CI', 'Significance'])
    
    # Render Image
    render_table(res_df, '5_regression_results_table.png')
    
    # Add Model Summary stats below table (for context in paper)? 
    # Or just print them. output shows expected image only has table rows.
    # We will stick to the table rows requested.

    # Show Plot
    plt.show()

def add_row(data_list, model, var_name, display_name):
    coef = model.params[var_name]
    std_err = model.bse[var_name]
    t_val = model.tvalues[var_name]
    p_val = model.pvalues[var_name]
    conf = model.conf_int().loc[var_name]
    
    if p_val < 0.01: sig = "**"
    elif p_val < 0.05: sig = "*"
    elif p_val < 0.10: sig = "†"
    else: sig = "NS"
    
    data_list.append([
        display_name,
        f"{coef:.2f}",
        f"{std_err:.2f}",
        f"{t_val:.2f}",
        f"{p_val:.3f}",
        f"[{conf[0]:.2f}, {conf[1]:.2f}]",
        sig
    ])

def render_table(formatted, output_file):
    # Style from Step 3 (verified)
    fig, ax = plt.subplots(figsize=(14, (len(formatted)+1)*0.6)) 
    ax.axis('off')
    
    table = ax.table(
        cellText=formatted.values, 
        colLabels=formatted.columns, 
        loc='center',
        cellLoc='left'
    )
    
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1.0, 2.0) # Confirmed scale

    for (row, col), cell in table.get_celld().items():
        cell.set_facecolor("white")
        cell.set_edgecolor("#bfbfbf")
        cell.set_linewidth(0.6)
        cell.visible_edges = "B"
        cell.set_text_props(color="black")

        if row == 0:
            cell.set_text_props(weight="bold")

        if col == 0:
            cell._loc = "left"
        else:
            cell._loc = "center" # Numbers centered
            
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Saved {output_file}")

if __name__ == "__main__":
    main()
