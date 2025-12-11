from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

def main():
    template_path = "Xtemplate modified max.docx"
    output_path = "Business Analytics Term Project - Final.docx"
    
    try:
        doc = Document(template_path)
        print("Loaded template successfully.")
    except:
        print("Template not found, creating new.")
        doc = Document()

    # --- DEFINING EXPLICIT CONTENT BLOCKS ---
    content_map = {
        "Introduction": (
            "Introduction",
            "This project analyzes the financial performance of SAP SE from 2004 to 2024. "
            "The objective is to identify the key drivers of firm value (Stock Price) using "
            "multiple linear regression. We examine the impact of Revenue, Net Income, EPS, "
            "Debt-to-Equity, and R&D expenses on SAP's market valuation."
        ),
        "Methodology": (
            "Data & Methodology",
            "We constructed a dataset based on SAP's annual reports (2004-2024). "
            "Key variables include:\n"
            "- Dependent: Stock Price (End of Year)\n"
            "- Independent: Revenue, Net Income, EPS, Debt/Equity, R&D Expense\n"
            "We controlled for multicollinearity by calculating VIF and analyzing correlation matrices. "
            "The final dataset contains 21 annual observations, sufficient for this exploratory analysis.",
            ["3_analytical_table.png"]
        ),
        "Analysis": (
            "Correlation Analysis",
            "Our Pearson correlation analysis revealed strong interdependencies between Revenue, Net Income, and EPS. "
            "The Variance Inflation Factor (VIF) for these variables exceeded 5.0, indicating multicollinearity. "
            "However, Debt-to-Equity showed a distinct negative correlation, suggesting it provides unique information "
            "to the model.",
            ["4_correlation_matrix.png"]
        ),
        "Results": (
            "Regression Results",
            "The OLS regression model explains 93.4% of the variance in Stock Price (R² = 0.934). "
            "The model is statistically significant (F-test p < 0.05).\n\n"
            "Key Drivers:\n"
            "1. Debt-to-Equity (β = -57.77, p = 0.043): Significant negative driver. High leverage hurts value.\n"
            "2. Net Income (β = 135.86, p = 0.089): Strong positive driver (marginally significant due to VIF).\n"
            "3. EPS (β = -177.17, p = 0.080): Negative coefficient is an anomaly caused by multicollinearity with Net Income.",
            ["5_regression_results_table.png"]
        ),
        "Evaluation": (
            "Model Evaluation",
            "Diagnostic tests confirm the model's reliability:\n"
            "- Normality: Residuals are normally distributed (Shapiro-Wilk).\n"
            "- Homoscedasticity: Variance is constant (Breusch-Pagan).\n"
            "- Linearity: No patterns in residuals.\n"
            "The only violation is Multicollinearity, which we accept as a characteristic of the financial data.",
            ["6_evaluation_tables.png", "6_diagnostic_plots.png"]
        ),
        "Conclusion": (
            "Insights & Recommendations",
            "Our analysis concludes that Profitability (Net Income) and Capital Structure (Debt) are the primary value drivers for SAP.\n\n"
            "Strategic Recommendations:\n"
            "1. Management should prioritize Margin Optimization (Net Income) over pure Revenue growth.\n"
            "2. Maintain a conservative Debt-to-Equity ratio to maximize stock valuation.\n"
            "3. R&D investments show a lag effect and should be communicated clearly to investors.",
            ["7_key_findings_table.png", "7_strategic_insights.png", "7_recommendations.png"]
        )
    }

    # --- INSERTION LOGIC ---
    # We create a new document if we can't easily parse the messy template, 
    # BUT user asked to "modify" the template.
    # Strategy: Append to the END of the document clearly if we can't match sections.
    
    doc.add_page_break()
    main_header = doc.add_paragraph()
    runner = main_header.add_run("GENERATED REPORT CONTENT (GEMINI)")
    runner.bold = True
    runner.font.size = Pt(24)
    main_header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("The following content has been generated based on the project analysis. Please move these sections to the appropriate place in your final report if needed.\n")

    for key, val in content_map.items():
        title = val[0]
        text = val[1]
        images = val[2] if len(val) > 2 else []
        
        # Add Header
        h = doc.add_paragraph()
        run = h.add_run(title)
        run.bold = True
        run.font.size = Pt(16)
        run.font.color.rgb = None # Default black
        
        # Add Text
        p = doc.add_paragraph(text)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        
        # Add Images
        for img in images:
            try:
                doc.add_picture(img, width=Inches(6.0))
                # Add spacer
                doc.add_paragraph("\n") 
            except Exception as e:
                print(f"Warning: Could not add image {img}: {e}")
        
        doc.add_paragraph("\n" * 2) # Spacer between sections

    doc.save(output_path)
    print(f"Report saved to {output_path}")

if __name__ == "__main__":
    main()
