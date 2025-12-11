import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

def main():
    # 1. Load Data (SAP)
    input_file = 'NEW_SAP_dataset.csv'
    try:
        # Load CSV with semi-colon separator
        df = pd.read_csv(input_file, sep=';', decimal='.')
        print(f"Loaded {input_file} successfully. Columns: {len(df.columns)}")
    except Exception as e:
        print(f"Error loading {input_file}: {e}")
        return

    # 2. Map Columns (Exact Match from CSV Structure)
    col_map = {
        'Year': 'Year',
        'Stock_Price': 'Closing Share Price (€)',
        'Revenue': 'Revenue (Net Sales) (B€)',
        'Net_Income': 'Net Income (B€)',
        'EPS': 'EPS (€)',
        'Debt_to_Equity': 'Debt-to-Equity (Ratio)',
        'RD_Expense': 'R&D Expenses (B€)',
        'Op_Income': 'Operating Income (EBIT) (B€)',
        'Total_Assets': 'Total Assets (B€)',
        'Total_Debt': 'Total Liabilities (B€)', # Using Total Liabilities as proxy
        'ROE': 'ROE (%)',
        'ROA': 'ROA (%)',
        'Market_Index': 'DAX 40 Index (Points)*'
    }
    
    # Check if columns exist
    missing_cols = [c for c in col_map.values() if c not in df.columns]
    if missing_cols:
        print(f"Warning: The following columns were not found in the CSV: {missing_cols}")
        print("Available columns:", df.columns.tolist())
    
    # Rename for internal usage
    rename_dict = {v: k for k, v in col_map.items() if v in df.columns}
    df = df.rename(columns=rename_dict)
    
    # 3. Numeric Conversion & Sorting
    df['Year'] = pd.to_numeric(df['Year'], errors='coerce')
    df = df.sort_values('Year')
    
    numeric_vars = ['Stock_Price', 'Revenue', 'Net_Income', 'EPS', 'Debt_to_Equity', 
                    'RD_Expense', 'Op_Income', 'Total_Assets', 'Total_Debt', 'ROE', 'ROA', 'Market_Index']
                    
    for c in numeric_vars:
        if c in df.columns:
            if df[c].dtype == object:
                df[c] = df[c].astype(str).str.replace(',', '.').apply(pd.to_numeric, errors='coerce')
            else:
                df[c] = pd.to_numeric(df[c], errors='coerce')

    # 4. Calculations & Derivations
    # Growth Metrics
    if 'Revenue' in df.columns:
        df['Revenue_Growth'] = df['Revenue'].pct_change() * 100
        
    # Profitability Ratios
    if 'Op_Income' in df.columns and 'Revenue' in df.columns:
        df['Operating_Margin'] = (df['Op_Income'] / df['Revenue']) * 100
    
    # Investment Intensity
    if 'RD_Expense' in df.columns and 'Revenue' in df.columns:
        df['RnD_Intensity'] = (df['RD_Expense'] / df['Revenue']) * 100
        
    # Market Context
    if 'Market_Index' in df.columns:
        df['Market_Return'] = df['Market_Index'].pct_change() * 100
    
    # Stock Returns
    if 'Stock_Price' in df.columns:
        df['Stock_Return'] = df['Stock_Price'].pct_change() * 100

    # 5. Filter Range (2004-2025)
    final_df = df[(df['Year'] >= 2004)].copy()
    
    # 6. Select Final Columns for Analytical Dataset
    # Including both Absolutes and Ratios
    analytical_cols = [
        'Year', 'Stock_Price', 'Stock_Return', 
        'Revenue', 'Revenue_Growth', 
        'Net_Income', 'EPS', 
        'Debt_to_Equity', 
        'RD_Expense', 'RnD_Intensity',
        'Op_Income', 'Operating_Margin',
        'ROE', 'ROA',
        'Market_Index', 'Market_Return'
    ]
    analytical_cols = [c for c in analytical_cols if c in final_df.columns]
    
    final_output = final_df[analytical_cols].copy()
    
    # Save Analytical Dataset
    final_output.to_csv('final_analytical_dataset.csv', sep=';', decimal='.', index=False)
    print(f"Saved final_analytical_dataset.csv with {len(final_output)} rows.")
    
    # 7. Generate Image
    display_cols = ['Year', 'Stock_Price', 'Revenue', 'Net_Income', 'EPS', 'Debt_to_Equity', 'RD_Expense']
    display_cols = [c for c in display_cols if c in final_output.columns]
    
    formatted = final_output[display_cols].copy()
    
    # Pretty formatting
    if 'Revenue' in formatted.columns: formatted['Revenue'] = formatted['Revenue'].apply(lambda x: f"{x:.1f}B" if pd.notnull(x) else "-")
    if 'Net_Income' in formatted.columns: formatted['Net_Income'] = formatted['Net_Income'].apply(lambda x: f"{x:.1f}B" if pd.notnull(x) else "-")
    if 'RD_Expense' in formatted.columns: formatted['RD_Expense'] = formatted['RD_Expense'].apply(lambda x: f"{x:.1f}B" if pd.notnull(x) else "-")
    if 'EPS' in formatted.columns: formatted['EPS'] = formatted['EPS'].apply(lambda x: f"{x:.2f}" if pd.notnull(x) else "-")
    if 'Stock_Price' in formatted.columns: formatted['Stock_Price'] = formatted['Stock_Price'].apply(lambda x: f"{x:.2f}" if pd.notnull(x) else "-")
    if 'Debt_to_Equity' in formatted.columns: formatted['Debt_to_Equity'] = formatted['Debt_to_Equity'].apply(lambda x: f"{x:.2f}" if pd.notnull(x) else "-")

    # 6. Output as Beautiful Image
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

    n_rows, n_cols = formatted.shape

    for (row, col), cell in table.get_celld().items():
        cell.set_facecolor("white")
        cell.set_edgecolor("#bfbfbf")   # gris clarito
        cell.set_linewidth(0.6)
        cell.visible_edges = "B"        # SOLO borde inferior (líneas de fila)
        cell.set_text_props(color="black")

        # Header en negrita, sin línea arriba ni en los lados (solo la de la fila)
        if row == 0:
            cell.set_text_props(weight="bold")

        # Alineación: Year centrado, resto a la izquierda
        if col == 0:
            cell._loc = "center"   # Year centrado
        else:
            cell._loc = "left"     # demás columnas alineadas a la izquierda
            
    plt.tight_layout()
    plt.savefig('3_analytical_table.png', dpi=300, bbox_inches='tight')
    print("Saved 3_analytical_table.png")
    # Terminal Output
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', 1000)
    print("\n" + "="*80)
    print("FINAL ANALYTICAL DATASET")
    print("="*80)
    print(final_output.to_string(index=False))
    print("="*80 + "\n")

    # Plot
    plt.show()

if __name__ == "__main__":
    main()
