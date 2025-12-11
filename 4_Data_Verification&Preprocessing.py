# 4. Data Verification & Preprocessing
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from scipy import stats

def main():
    # 1. Load Data
    input_file = 'final_analytical_dataset.csv'
    try:
        df = pd.read_csv(input_file, sep=';', decimal='.')
        print(f"Loaded {input_file} successfully. Columns: {len(df.columns)}")
    except FileNotFoundError:
        print(f"Error: {input_file} not found. Run script 3 first.")
        return

    # 2. Select Variables for Verification
    # We verified these in Step 3
    target_vars = [
        'Stock_Price', 'Revenue', 'EPS', 'Debt_to_Equity', 
        'Net_Income', 'RD_Expense', 'Op_Income'
    ]
    # Filter for those present
    target_vars = [c for c in target_vars if c in df.columns]

    # 3. Calculate Statistics
    summary_data = []
    
    for col in target_vars:
        series = df[col].dropna()
        
        # Basic Stats
        N = len(series)
        Mean = series.mean()
        Std_Dev = series.std()
        Min = series.min()
        Max = series.max()
        
        # Diagnostics
        Missing = df[col].isna().sum()
        
        # Outlier Detection (Z-score > 3)
        if Std_Dev > 0:
            z_scores = np.abs(stats.zscore(series))
            outlier_indices = np.where(z_scores > 3)[0]
            Outliers = len(outlier_indices)
            
            if Outliers > 0:
                print(f"\n[!] Outlier detected in {col}:")
                for idx in outlier_indices:
                    # Get the corresponding Year and Value
                    # series index might not align if drops happened, but here we droppedna from a sorted df
                    # Better to map back to original simple df index if possible, 
                    # but series = df[col].dropna(). 
                    # If df has no nans in this col, indices match position if reset.
                    # Let's use the index from series to get Year from df
                    original_idx = series.index[idx]
                    year_val = df.loc[original_idx, 'Year']
                    val = series.iloc[idx]
                    print(f"    - Year: {int(year_val)}, Value: {val}, Z-Score: {z_scores[idx]:.2f}")
        else:
            Outliers = 0
            
        summary_data.append({
            'Variable': col,
            'N': int(N),
            'Mean': Mean,
            'Std Dev': Std_Dev,
            'Min': Min,
            'Max': Max,
            'Missing': int(Missing),
            'Outliers': int(Outliers)
        })
        
    stats_df = pd.DataFrame(summary_data)
    
    # 4. Format for Table
    formatted = stats_df.copy()
    
    # Formatting rules mimicking the requested output
    formatted['Mean'] = formatted['Mean'].apply(lambda x: f"{x:.2f}")
    formatted['Std Dev'] = formatted['Std Dev'].apply(lambda x: f"{x:.2f}")
    formatted['Min'] = formatted['Min'].apply(lambda x: f"{x:.2f}")
    formatted['Max'] = formatted['Max'].apply(lambda x: f"{x:.2f}")
    
    formatted['N'] = formatted['N'].astype(str)
    formatted['Missing'] = formatted['Missing'].astype(str)
    formatted['Outliers'] = formatted['Outliers'].astype(str)

    # 5. Output as Beautiful Image (Style from Step 3)
    # Scale 2.0 as requested in final Step 3 interaction
    fig, ax = plt.subplots(figsize=(14, (len(formatted)+1)*0.6)) 
    ax.axis('off')
    
    # Create table – text left aligned por defecto
    table = ax.table(
        cellText=formatted.values, 
        colLabels=formatted.columns, 
        loc='center',
        cellLoc='left'   # todo a la izquierda por defecto
    )
    
    # ----- STYLING SIMPLE, SOLO LÍNEAS HORIZONTALES -----
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1.0, 2.0)

    for (row, col), cell in table.get_celld().items():
        cell.set_facecolor("white")
        cell.set_edgecolor("#bfbfbf")   # gris clarito
        cell.set_linewidth(0.6)
        cell.visible_edges = "B"        # SOLO borde inferior (líneas de fila)
        cell.set_text_props(color="black")

        # Header en negrita, sin línea arriba ni en los lados (solo la de la fila)
        if row == 0:
            cell.set_text_props(weight="bold")

        # Alineación: Year centrado (aunque aquí no hay Year, Variable sí), resto a la izquierda
        # Adjusting logic for this table: First column is 'Variable'
        if col == 0:
            cell._loc = "left"   
        else:
            cell._loc = "center" # Numbers look better centered
            
    plt.tight_layout()
    output_img = '4_data_verification_table.png'
    plt.savefig(output_img, dpi=300, bbox_inches='tight')
    print(f"Saved {output_img}")
    
    # Terminal Output
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', 1000)
    print("\n" + "="*80)
    print("DATA VERIFICATION SUMMARY")
    print("="*80)
    print(formatted.to_string(index=False))
    print("="*80 + "\n")

    plt.show()

if __name__ == "__main__":
    main()
