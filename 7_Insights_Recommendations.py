import pandas as pd
import numpy as np
import statsmodels.api as sm
import matplotlib.pyplot as plt

def main():
    # 1. Load Data & Run Model (to get fresh stats)
    try:
        df = pd.read_csv('final_analytical_dataset.csv', sep=';', decimal='.')
    except FileNotFoundError:
        print("Error: Data file not found.")
        return

    Y_col = 'Stock_Price'
    X_cols = ['Revenue', 'Net_Income', 'EPS', 'Debt_to_Equity', 'RD_Expense', 'Market_Return']
    data = df[[Y_col] + X_cols].dropna()
    Y = data[Y_col]
    X = sm.add_constant(data[X_cols])
    model = sm.OLS(Y, X).fit()

    # extract key stats
    params = model.params
    pvalues = model.pvalues
    r_squared = model.rsquared

    # 2. IMAGE 1: Key Findings Table
    create_findings_table(params, pvalues, r_squared)

    # 3. IMAGE 2: Strategic Insights
    create_strategic_insights()

    # 4. IMAGE 3: Recommendations
    create_recommendations()

def create_findings_table(params, pvalues, r_squared):
    # Prepare Data for Table
    # We select the most relevant variables for the summary
    
    # Logic for Interpretation text
    def get_interp(var, coef, p):
        if p < 0.05:
            sig = "Signif."
        elif p < 0.10:
            sig = "Marginal"
        else:
            sig = "NS"
            
        if var == 'Debt_to_Equity':
            return f"{sig}: High leverage hurts value (-€{abs(coef):.0f} / unit)"
        elif var == 'Net_Income':
            return f"{sig}: Strong profit driver (+€{coef:.0f} / €1B)"
        elif var == 'EPS':
            return f"{sig} (Anomaly): Neg. coefficient likely due to VIF"
        elif var == 'RD_Expense':
            return f"{sig}: Innovation impact not captured in short-term"
        elif var == 'Market_Return':
            return f"{sig}: Stock follows market trends"
        elif var == 'Revenue':
            return f"{sig}: Growth captured by Profit"
        return ""

    rows = []
    # Ordering by Significance (ish)
    vars_to_show = ['Net_Income', 'Debt_to_Equity', 'EPS', 'Revenue', 'RD_Expense']
    
    for var in vars_to_show:
        if var in params:
            coef = params[var]
            p = pvalues[var]
            interp = get_interp(var, coef, p)
            rows.append([var, f"{coef:.2f}", f"{p:.3f}", interp])

    # Plot
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.axis('off')
    ax.set_title(f"Executive Summary of Findings (R² = {r_squared:.2f})", fontsize=14, fontweight='bold', pad=20)
    
    col_labels = ["Metric", "Coefficient (β)", "p-value", "Business Interpretation"]
    table = ax.table(cellText=rows, colLabels=col_labels, loc='center', cellLoc='left')
    
    # Styling
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1.0, 2.0)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor('#d0d0d0')
        if row == 0:
            cell.set_facecolor('#f2f2f2')
            cell.set_text_props(weight='bold')
        else:
            cell.set_facecolor('white')

    plt.tight_layout()
    plt.savefig('7_key_findings_table.png', dpi=300, bbox_inches='tight')
    print("Saved 7_key_findings_table.png")

def create_strategic_insights():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.axis('off')
    
    # Text Content
    title = "Strategic Insights"
    content = [
        ("1. Profitability is the Primary Driver", 
         "Net Income is the most consistent positive signal. Investors are valuing SAP\nbased on earnings power rather than just top-line revenue growth."),
        
        ("2. Leverage is a Valuation Drag", 
         "Debt-to-Equity is the only statistically significant (p < 0.05) variable.\nA higher reliance on debt negatively impacts the stock price,\nsuggesting the market prefers a conservative capital structure."),
        
        ("3. The 'Growth vs Profit' Tension", 
         "The model shows multicollinearity between Revenue and EPS/Net Income.\nWhile Revenue growth is important, it does not add unique value\nmodel unless it translates into bottom-line Net Income."),
         
        ("4. R&D Lag Effect", 
         "R&D Expense was not significant in the current year.\nInnovation investments likely take multiple years to pay off,\nwhich this annual model does not fully capture.")
    ]
    
    # Rendering
    y_pos = 0.9
    ax.text(0.05, 0.95, title, fontsize=16, fontweight='bold', color='#2c3e50')
    
    for i, (head, body) in enumerate(content):
        y_pos -= 0.12
        ax.text(0.05, y_pos, head, fontsize=12, fontweight='bold', color='#2980b9')
        y_pos -= 0.05
        ax.text(0.08, y_pos, body, fontsize=11, color='#333333', va='top')
        y_pos -= 0.05 # spacer

    plt.tight_layout()
    plt.savefig('7_strategic_insights.png', dpi=300)
    print("Saved 7_strategic_insights.png")

def create_recommendations():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.axis('off')
    
    # Table Data
    data = [
        ["Management", "HIGH", "Optimize Net Income Margins", "+$136 price per $1B profit"],
        ["Management", "HIGH", "Deleverage (Reduce Debt/Equity)", "+$58 price per 1.0 ratio drop"],
        ["Management", "MEDIUM", "Communicate R&D value clearly", "Fix market perception of innovation"],
        ["Investors", "HIGH", "Monitor Debt Levels", "Key risk indicator"],
        ["Investors", "MEDIUM", "Focus on Earnings Reports", "Primary valuation driver"]
    ]
    
    cols = ["Stakeholder", "Priority", "Actionable Recommendation", "Expected Impact"]
    
    ax.text(0.05, 0.92, "Actionable Recommendations", fontsize=16, fontweight='bold', color='#2c3e50')

    table = ax.table(cellText=data, colLabels=cols, loc='center', cellLoc='left', bbox=[0.05, 0.1, 0.9, 0.7])
    
    # Styling
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1.0, 2.0)
    
    # Header Color
    for k, cell in table.get_celld().items():
        cell.set_edgecolor('#d0d0d0')
        if k[0] == 0:
            cell.set_facecolor('#e8f6f3') # Minty green header
            cell.set_text_props(weight='bold')
        else:
            cell.set_facecolor('white')

    plt.savefig('7_recommendations.png', dpi=300)
    print("Saved 7_recommendations.png")

if __name__ == "__main__":
    main()
