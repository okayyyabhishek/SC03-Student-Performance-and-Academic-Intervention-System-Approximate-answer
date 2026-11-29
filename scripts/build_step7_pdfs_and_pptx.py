"""Build Step 7 deliverables:
1. presentation/project_presentation.pptx (strictly 8 slides, <= 10 MB)
2. presentation/project_presentation.pdf  (matching 8 landscape slides)
3. report/final_report.pdf               (formatted final report with tables & charts)
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image as RLImage,
    PageBreak,
)

ROOT = Path(__file__).resolve().parents[1]
PRES_DIR = ROOT / "presentation"
ASSETS_DIR = PRES_DIR / "assets"
LOGO_DARK = ASSETS_DIR / "galgotias_logo_dark_bg.png"
LOGO_LIGHT = ASSETS_DIR / "galgotias_logo_light_bg.png"
REPORT_DIR = ROOT / "report"
RESULTS_DIR = ROOT / "results"

PRES_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Color Palette (Clean Academic Slate & Navy)
C_NAVY = RGBColor(15, 23, 42)
C_BLUE = RGBColor(37, 99, 235)
C_SLATE = RGBColor(51, 65, 85)
C_MUTED = RGBColor(100, 116, 139)
C_BG_LIGHT = RGBColor(248, 250, 252)
C_WHITE = RGBColor(255, 255, 255)
C_BORDER = RGBColor(203, 213, 225)
C_GREEN = RGBColor(21, 128, 61)
C_RED = RGBColor(185, 28, 28)

RL_NAVY = colors.HexColor("#0F172A")
RL_BLUE = colors.HexColor("#2563EB")
RL_SLATE = colors.HexColor("#334155")
RL_MUTED = colors.HexColor("#64748B")
RL_LIGHT = colors.HexColor("#F8FAFC")
RL_BORDER = colors.HexColor("#CBD5E1")
RL_HEADER_BG = colors.HexColor("#1E293B")


def add_header(slide, title_text, slide_num):
    """Consistent top bar, slide title, and Galgotias University logo."""
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_BLUE
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.28), Inches(9.7), Inches(0.68))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(23)
    p.font.bold = True
    p.font.color.rgb = C_NAVY

    if LOGO_LIGHT.is_file():
        slide.shapes.add_picture(str(LOGO_LIGHT), Inches(10.6), Inches(0.25), width=Inches(2.15))

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(12.0), Inches(0.35))
    ftf = ft.text_frame
    fp = ftf.paragraphs[0]
    fp.text = f"SC03: Student Performance & Academic Intervention System   |   Galgotias University   |   Slide {slide_num} / 8"
    fp.font.name = "Calibri"
    fp.font.size = Pt(10)
    fp.font.color.rgb = C_MUTED


def add_bullets(slide, left, top, width, height, items, font_size=15):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for idx, (bold_prefix, rest) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        if bold_prefix:
            r1 = p.add_run()
            r1.text = f"• {bold_prefix}: "
            r1.font.name = "Calibri"
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = C_NAVY
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = "Calibri"
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = C_SLATE
        else:
            r1 = p.add_run()
            r1.text = f"• {rest}"
            r1.font.name = "Calibri"
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = C_SLATE


def add_styled_table(slide, left, top, width, height, headers, rows, font_size=12):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    table = shape.table
    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.text_frame.word_wrap = True
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = "Calibri"
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = C_WHITE

    for r_idx, row in enumerate(rows):
        bg = C_BG_LIGHT if r_idx % 2 == 1 else C_WHITE
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.text_frame.word_wrap = True
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = "Calibri"
            p.font.size = Pt(font_size)
            p.font.color.rgb = C_NAVY if c_idx == 0 else C_SLATE
            if c_idx == 0:
                p.font.bold = True
    return table


def build_pptx(out_path: Path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # Slide 1: Project and Team
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    top_band = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(2.3))
    top_band.fill.solid()
    top_band.fill.fore_color.rgb = C_NAVY
    top_band.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.8), Inches(0.45), Inches(8.8), Inches(1.6))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = "SOFT COMPUTING CAPSTONE PROJECT  |  CODE: SC03  |  GALGOTIAS UNIVERSITY"
    p0.font.name = "Calibri"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = RGBColor(147, 197, 253)

    p1 = tf.add_paragraph()
    p1.text = "Student Performance and Academic Intervention System"
    p1.space_before = Pt(8)
    p1.font.name = "Calibri"
    p1.font.size = Pt(28)
    p1.font.bold = True
    p1.font.color.rgb = C_WHITE

    p2 = tf.add_paragraph()
    p2.text = "Faculty Guide: Bipul Shahi   |   Final Report, Validation & Demonstration (Steps 7 & 8)"
    p2.space_before = Pt(8)
    p2.font.name = "Calibri"
    p2.font.size = Pt(15)
    p2.font.color.rgb = RGBColor(203, 213, 225)

    if LOGO_DARK.is_file():
        s1.shapes.add_picture(str(LOGO_DARK), Inches(9.75), Inches(0.75), width=Inches(2.9))

    add_styled_table(
        s1, 0.8, 2.75, 11.7, 3.3,
        ["Team Member", "GitHub Username", "Role", "Primary Responsibility"],
        [
            ["Abhishek", "@okayyyabhishek", "Repository & Backend Lead", "Repo structure, Step 6 parity script, web UI, report & deck packaging"],
            ["Saumya Rawat", "@saumyaarawatt", "Data & ML Lead", "12,000-row benchmark pipeline, Step 3 ANN training, boundary tests"],
            ["Aman Sharma", "@amansharma-link", "Baseline & ML Support", "Weighted baseline rule, Step 4 comparison metrics, reference checks"],
            ["Riya Gupta", "@riyargupta09-star", "Testing & UI Lead", "Validator CLI, Streamlit app.py, unit tests, Step 6/7 rehearsal logs"],
        ],
        font_size=13,
    )

    note1 = s1.shapes.add_textbox(Inches(0.8), Inches(6.3), Inches(11.7), Inches(0.5))
    np1 = note1.text_frame.paragraphs[0]
    np1.text = "Repository: github.com/okayyyabhishek/SC03-Student-Performance-and-Academic-Intervention-System-Approximate-answer"
    np1.font.name = "Calibri"
    np1.font.size = Pt(12)
    np1.font.color.rgb = C_BLUE

    # ------------------------------------------------------------------
    # Slide 2: Problem and User
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "2. Problem Statement & Intended User", 2)

    add_bullets(s2, 0.7, 1.2, 11.8, 2.2, [
        ("Core Problem", "Given five anonymous student academic indicators, estimate a risk band (low, medium, high) and recommend a supportive intervention."),
        ("Intended User", "Faculty Mentors & Academic Advisors monitoring cohorts early in the semester before final exam failures occur."),
        ("Advisory Boundary", "Decision-support only. Predictions never trigger automated grading, penalties, or public ranking; a human mentor decides."),
    ], font_size=16)

    add_styled_table(
        s2, 0.7, 3.6, 11.8, 2.9,
        ["Direction", "Field / Output", "Details & Meaning"],
        [
            ["Inputs (5)", "attendance_pct, assessment_pct, assignment_pct", "Percentages (0.0 to 100.0%) covering attendance, tests, and coursework"],
            ["Inputs (5)", "engagement_score, prior_performance_pct", "LMS activity index (0.0 to 10.0) and prior grade percentage (0.0 to 100.0%)"],
            ["Output: Low", "Predicted low risk class", "Suggested intervention: Routine monitoring & check-in"],
            ["Output: Medium", "Predicted medium risk class", "Suggested intervention: Mentoring or study plan support"],
            ["Output: High", "Predicted high risk class", "Suggested intervention: Immediate faculty consultation & follow-up"],
        ],
        font_size=13,
    )

    # ------------------------------------------------------------------
    # Slide 3: Data and Preparation
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "3. Data, Splits & Key Assumptions", 3)

    add_bullets(s3, 0.7, 1.2, 11.8, 2.4, [
        ("Source & Licence", "100% synthetic parametric benchmark (12,000 rows) generated via src/pipeline/build_dataset.py (seed 42, MIT License)."),
        ("Design Inspiration", "OULAD (Kuzilek et al., 2017) inspired telemetry schema naming; zero live student or external records used."),
        ("Train-Only Preprocessing (Merged)", "Step 2 fixture cleaning (src/prepare_data.py) splits 70/15/15 FIRST, then fits median imputation strictly on train rows (verified by test_dataset.py)."),
        ("Non-Circular Truth", "Labels generated via latent aptitude/work-ethic traits + 4 non-linear penalties (cramming illusion, attendance spiral, prior strength breakdown, dual coursework collapse) + N(0, 6.0) noise."),
        ("Privacy Separation", "Demographic fields stay isolated in protected_attributes.csv and never enter model inputs; generated stress scenarios stay isolated from test metrics."),
    ], font_size=14)

    add_styled_table(
        s3, 0.7, 3.9, 11.8, 2.6,
        ["Dataset Partition", "File Path", "Rows", "Share", "Class Distribution (Low / Med / High)"],
        [
            ["Full Corpus", "data/processed/dataset.csv", "12,000", "100%", "44.5% (5,339) / 26.1% (3,135) / 29.4% (3,526)"],
            ["Training Split", "data/processed/train.csv", "8,400", "70%", "44.5% (3,737) / 26.1% (2,195) / 29.4% (2,468)"],
            ["Validation Split", "data/processed/validation.csv", "1,800", "15%", "44.5% (801) / 26.1% (470) / 29.4% (529)"],
            ["Sealed Test Split", "data/processed/test.csv", "1,800", "15%", "44.5% (801) / 26.1% (470) / 29.4% (529)"],
        ],
        font_size=13,
    )

    # ------------------------------------------------------------------
    # Slide 4: Method and Workflow
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "4. Method & Saved Inference Pipeline", 4)

    # Pipeline Boxes
    boxes = [
        ("5 Indicators", "attendance, assessment,\nassignment, engagement,\nprior performance"),
        ("Validation", "Type, finite & bound checks\n(0-100%, 0-10 index)\nsrc/product_predict.py"),
        ("StandardScaler", "Fitted strictly on\nStep 2 train split\ninside saved Pipeline"),
        ("MLPClassifier", "5 -> 16 -> 8 -> 3\nReLU + Adam (lr=0.001)\n79 iters, loss 0.36699"),
        ("Decision Support", "Risk class + action +\nethical notice\n(Zero app training)"),
    ]
    x = 0.65
    for idx, (head, sub) in enumerate(boxes):
        card = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.3), Inches(2.15), Inches(1.55))
        card.fill.solid()
        card.fill.fore_color.rgb = C_NAVY if idx == 3 else C_BG_LIGHT
        card.line.color.rgb = C_BLUE if idx == 3 else C_BORDER
        tf = card.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = head
        p.font.bold = True
        p.font.size = Pt(14)
        p.font.color.rgb = C_WHITE if idx == 3 else C_NAVY
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.space_before = Pt(6)
        p2.text = sub
        p2.font.size = Pt(11)
        p2.font.color.rgb = RGBColor(203, 213, 225) if idx == 3 else C_SLATE
        x += 2.45

    loss_img = RESULTS_DIR / "step3_ann_loss_curve.png"
    if loss_img.is_file():
        s4.shapes.add_picture(str(loss_img), Inches(0.65), Inches(3.15), width=Inches(5.6))

    add_bullets(s4, 6.5, 3.25, 6.1, 3.5, [
        ("Saved Artifacts", "models/ann_student_performance.pkl + models/ann_model_metadata.json."),
        ("Feature Parity Check", "load_model() verifies metadata and fitted feature_names_in_ match exact 5-feature order before inference."),
        ("Reproducibility", "Fixed seed=42; early stopping on 15% validation fraction converged cleanly in 79 epochs."),
        ("Validation Split Score", "84.94% accuracy, 0.8352 Macro F1 on 1,800 validation rows."),
    ], font_size=14)

    # ------------------------------------------------------------------
    # Slide 5: Baseline and Comparison
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "5. Baseline Comparison Design (Identical 1,800 Test Rows)", 5)

    add_bullets(s5, 0.7, 1.2, 11.8, 2.5, [
        ("Weighted Rule Baseline", "Score = 0.30*attendance + 0.30*assessment + 0.20*assignment + 0.10*(engagement*10) + 0.10*prior."),
        ("Baseline Thresholds", "Score < 50.0 -> High Risk;  50.0 <= Score < 70.0 -> Medium Risk;  Score >= 70.0 -> Low Risk."),
        ("Majority-Class Reference", "Always predicts 'low' (44.50% test accuracy, 0.2053 Macro F1, 0.00% High-Risk Recall)."),
        ("Fair Evaluation Protocol", "Both baseline (src/baseline.py) and Step 3 ANN evaluated on identical N=1,800 sealed data/processed/test.csv split with explicit record_id alignment check."),
    ], font_size=15)

    add_styled_table(
        s5, 0.7, 3.9, 11.8, 2.7,
        ["Test Metric (N=1,800)", "Majority Baseline", "Weighted Baseline", "Step 3 ANN (MLP)", "Change (ANN vs Baseline)"],
        [
            ["Overall Accuracy", "44.50%", "78.28%", "84.11%", "+5.83 percentage points (+105 records)"],
            ["Macro F1 Score", "0.2053", "0.7704", "0.8290", "+0.0587"],
            ["High-Risk Recall (Critical)", "0.00%", "63.71% (337/529)", "89.41% (473/529)", "+25.71 pp (+136 at-risk records caught)"],
            ["Medium-Risk Recall", "0.00%", "81.28%", "71.28%", "-10.00 pp (Baseline over-predicts medium)"],
        ],
        font_size=13,
    )

    # ------------------------------------------------------------------
    # Slide 6: Results, Errors and Limits
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "6. Saved Results, Model Behavior & Known Limitations", 6)

    bar_img = RESULTS_DIR / "step4_model_comparison_bar.png"
    if bar_img.is_file():
        s6.shapes.add_picture(str(bar_img), Inches(0.65), Inches(1.25), width=Inches(6.2))

    add_bullets(s6, 7.1, 1.3, 5.6, 5.4, [
        ("Primary Gain", "ANN cuts missed high-risk cases from 192 (Baseline) down to 56 on N=1,800 test rows (89.41% High-Risk Recall)."),
        ("Why Baseline Fails", "Linear addition lets high LMS clicks hide failing exams (e.g., STU-01217: 93.3% att, 10.1% assess -> Baseline score 55.82 = Medium; ANN = High, P=94.2%)."),
        ("Observed Weakness", "Medium-risk recall is 71.28% (Medium F1 0.7023 vs Baseline 0.6626) due to adjacent-band overlap."),
        ("Critical Limit", "Trained & tested on 100% synthetic data. Proves non-linear learning capacity, NOT proven efficacy on real university cohorts."),
    ], font_size=14)

    # ------------------------------------------------------------------
    # Slide 7: Working Application & Test Evidence
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "7. Working Application, Live Demo Flow & Test Evidence", 7)

    add_bullets(s7, 0.7, 1.12, 11.8, 1.95, [
        ("Saved-Model App (app.py -> :8501)", "ONLY app.py executes the serialized Step 3 ANN pipeline (models/ann_student_performance.pkl via src/product_predict.py), with live missing-model guardrails."),
        ("Heuristic Web Page (index.html -> :8000)", "Static client-side HTML/JS dashboard for presentation preview; runs an in-browser heuristic approximation and does NOT execute the .pkl ANN."),
    ], font_size=14)

    add_styled_table(
        s7, 0.7, 3.2, 11.8, 3.45,
        ["Verification Check", "Command / Case Tested", "Observed Result"],
        [
            ["Unit Validation & Recovery", "python -m unittest -v test_product_predict", "7/7 PASS (OK): bounds, invalid strings, missing-model recovery & 5-case parity"],
            ["5-Case App vs Script Parity", "python src/compare_step6_predictions.py --multi", "PASS on STU-07286, STU-004, STU-005, STU-003, STU-001 (app.py vs product_predict.py)"],
            ["Dataset & Baseline Suite", "python -m pytest tests", "19/19 PASS: includes train-only post-split imputation leakage check & baseline rules"],
            ["Invalid Input Guardrail", "engagement_score=15 / STU-BAD (att=112)", "Field range error shown cleanly; model inference withheld"],
            ["Missing Model Recovery (T07-T08)", "Rename & restore ann_student_performance.pkl", "Live app.py halts with st.error (T07) and recovers STU-07286 cleanly (T08)"],
        ],
        font_size=12,
    )

    # ------------------------------------------------------------------
    # Slide 8: Conclusion, Contributions & Credits
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "8. Conclusion, Member Contributions & Next Steps", 8)

    add_bullets(s8, 0.7, 1.2, 11.8, 2.3, [
        ("Completed Improvements", "End-to-end validated SC03 prototype (+25.71 pp high-risk recall); Step 2 train-only imputation fix and Step 6 missing-model recovery/5-case parity are merged."),
        ("Future Institutional Work", "Prospective evaluation on anonymized IRB-approved student cohorts and demographic fairness audit via protected_attributes.csv before any live deployment."),
        ("Key Sources & Credits", "OULAD (2017) schema inspiration; Scikit-learn MLPClassifier; Streamlit; Galgotias University; Faculty Guide: Bipul Shahi."),
    ], font_size=14)

    add_styled_table(
        s8, 0.7, 3.7, 11.8, 2.8,
        ["Member", "Finished Work & Changed Files", "Live Demo Responsibility"],
        [
            ["Abhishek", "Git workflow, app integration, index.html UI, Step 7/8 docs & deck", "Problem overview, architecture & live UI demo"],
            ["Saumya Rawat", "build_dataset.py (12k rows), train_ann.py, Step 3 model & metrics", "Data splits, synthetic assumptions & ANN pipeline"],
            ["Aman Sharma", "baseline.py, compare_baseline.py, Step 4 metrics & case analysis", "Baseline comparison metrics & non-linear case (STU-01217)"],
            ["Riya Gupta", "validate_data.py, app.py UI, test_product_predict.py, test logs", "Boundary/invalid input checks & CSV parity verification"],
        ],
        font_size=12,
    )

    prs.save(str(out_path))
    print(f"Saved PPTX ({len(prs.slides)} slides): {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


def build_presentation_pdf(out_path: Path):
    """Build 8 landscape slides as crisp PDF matching the 8-slide PPTX deck."""
    page_w, page_h = landscape((13.333 * inch, 7.5 * inch))
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=(page_w, page_h),
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.45 * inch,
        bottomMargin=0.4 * inch,
    )
    styles = getSampleStyleSheet()
    st_title = ParagraphStyle("SlideTitle", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=22, textColor=RL_NAVY, spaceAfter=14)
    st_hero = ParagraphStyle("HeroTitle", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=26, textColor=colors.white, spaceAfter=6)
    st_hero_sub = ParagraphStyle("HeroSub", parent=styles["Normal"], fontName="Helvetica", fontSize=13, textColor=colors.HexColor("#CBD5E1"), spaceAfter=4)
    st_bullet = ParagraphStyle("Bullet", parent=styles["Normal"], fontName="Helvetica", fontSize=13, leading=19, textColor=RL_SLATE, spaceAfter=8)
    st_footer = ParagraphStyle("Footer", parent=styles["Normal"], fontName="Helvetica", fontSize=9, textColor=RL_MUTED)

    st_tbl_hdr = ParagraphStyle("TblHdr", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=10.5, textColor=colors.white, leading=13)
    st_tbl_cell = ParagraphStyle("TblCell", parent=styles["Normal"], fontName="Helvetica", fontSize=10.5, textColor=RL_SLATE, leading=13)
    st_tbl_cell_b = ParagraphStyle("TblCellB", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=10.5, textColor=RL_NAVY, leading=13)

    def make_table(data, col_widths):
        wrapped = []
        for r_i, row in enumerate(data):
            if r_i == 0:
                wrapped.append([Paragraph(str(c), st_tbl_hdr) for c in row])
            else:
                wrapped.append([Paragraph(str(c), st_tbl_cell_b if c_i == 0 else st_tbl_cell) for c_i, c in enumerate(row)])
        t = Table(wrapped, colWidths=[w * inch for w in col_widths], repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), RL_NAVY),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, RL_LIGHT]),
            ("GRID", (0, 0), (-1, -1), 0.5, RL_BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        return t

    def pdf_slide_header(title_text: str):
        if LOGO_LIGHT.is_file():
            row = [[
                Paragraph(title_text, st_title),
                RLImage(str(LOGO_LIGHT), width=2.05 * inch, height=0.44 * inch),
            ]]
            t = Table(row, colWidths=[9.75 * inch, 2.25 * inch])
            t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
            return t
        return Paragraph(title_text, st_title)

    story = []

    # Slide 1
    hero_cells = [[
        [
            Paragraph("<font color='#93C5FD' size='11'><b>SOFT COMPUTING CAPSTONE PROJECT | CODE: SC03 | GALGOTIAS UNIVERSITY</b></font>", styles["Normal"]),
            Spacer(1, 6),
            Paragraph("Student Performance and Academic Intervention System", st_hero),
            Paragraph("Faculty Guide: Bipul Shahi | Final Report, Validation & Demonstration (Steps 7 & 8)", st_hero_sub),
        ],
        RLImage(str(LOGO_DARK), width=2.65 * inch, height=0.57 * inch) if LOGO_DARK.is_file() else Paragraph("Galgotias University", st_hero_sub),
    ]]
    hero_tbl = Table(hero_cells, colWidths=[9.1 * inch, 2.9 * inch])
    hero_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), RL_NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 18),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 18),
        ("LEFTPADDING", (0, 0), (-1, -1), 20),
        ("RIGHTPADDING", (0, 0), (-1, -1), 18),
    ]))
    story.append(hero_tbl)
    story.append(Spacer(1, 0.35 * inch))
    story.append(make_table([
        ["Team Member", "GitHub Handle", "Role", "Primary Responsibility"],
        ["Abhishek", "@okayyyabhishek", "Repository & Backend Lead", "Repo setup, Step 6 parity script, index.html UI, report & deck packaging"],
        ["Saumya Rawat", "@saumyaarawatt", "Data & ML Lead", "12,000-row benchmark pipeline, Step 3 ANN training, boundary tests"],
        ["Aman Sharma", "@amansharma-link", "Baseline & ML Support", "Weighted baseline rule, Step 4 comparison metrics, reference checks"],
        ["Riya Gupta", "@riyargupta09-star", "Testing & UI Lead", "Validator CLI, Streamlit app.py, unit tests, rehearsal logs"],
    ], [2.0, 2.0, 2.6, 5.4]))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph("Repository: https://github.com/okayyyabhishek/SC03-Student-Performance-and-Academic-Intervention-System-Approximate-answer", st_bullet))
    story.append(PageBreak())

    # Slide 2
    story.append(pdf_slide_header("2. Problem Statement & Intended User"))
    story.append(Paragraph("• <b>Core Problem:</b> Given five anonymous student academic indicators, estimate a risk band (low, medium, high) and suggest a supportive intervention.", st_bullet))
    story.append(Paragraph("• <b>Intended User:</b> Faculty Mentors & Academic Advisors reviewing cohorts early before end-of-semester exam failures occur.", st_bullet))
    story.append(Paragraph("• <b>Advisory Boundary:</b> Decision-support only. Predictions never trigger automated grading or disciplinary action; human mentors decide.", st_bullet))
    story.append(Spacer(1, 0.2 * inch))
    story.append(make_table([
        ["Direction", "Field / Output", "Details & Units"],
        ["Inputs (5)", "attendance_pct, assessment_pct, assignment_pct", "Percentages (0.0 to 100.0%) covering attendance, tests, and coursework"],
        ["Inputs (5)", "engagement_score, prior_performance_pct", "LMS index (0.0 to 10.0) and prior academic percentage (0.0 to 100.0%)"],
        ["Output: Low", "Predicted low risk class", "Suggested intervention: Routine monitoring & check-in"],
        ["Output: Medium", "Predicted medium risk class", "Suggested intervention: Mentoring or study plan support"],
        ["Output: High", "Predicted high risk class", "Suggested intervention: Immediate faculty consultation & follow-up"],
    ], [2.0, 4.2, 5.8]))
    story.append(PageBreak())

    # Slide 3
    story.append(pdf_slide_header("3. Data, Splits & Key Assumptions"))
    story.append(Paragraph("• <b>Source & Licence:</b> 100% synthetic parametric benchmark (12,000 rows) generated via src/pipeline/build_dataset.py (seed 42, MIT License).", st_bullet))
    story.append(Paragraph("• <b>Train-Only Preprocessing (Merged):</b> Step 2 fixture cleaning (src/prepare_data.py) splits 70/15/15 FIRST, then fits median imputation strictly on train rows (verified by test_dataset.py).", st_bullet))
    story.append(Paragraph("• <b>Non-Circular Truth:</b> Derived via latent traits + 4 non-linear penalties (cramming illusion, attendance spiral, prior breakdown, dual collapse) + N(0, 6.0) noise.", st_bullet))
    story.append(Paragraph("• <b>Privacy & Isolation:</b> OULAD inspired naming only (zero real students). Demographics stay isolated in protected_attributes.csv.", st_bullet))
    story.append(Spacer(1, 0.15 * inch))
    story.append(make_table([
        ["Dataset Partition", "File Path", "Rows", "Share", "Class Balance (Low / Med / High)"],
        ["Full Corpus", "data/processed/dataset.csv", "12,000", "100%", "44.5% (5,339) / 26.1% (3,135) / 29.4% (3,526)"],
        ["Training Split", "data/processed/train.csv", "8,400", "70%", "44.5% (3,737) / 26.1% (2,195) / 29.4% (2,468)"],
        ["Validation Split", "data/processed/validation.csv", "1,800", "15%", "44.5% (801) / 26.1% (470) / 29.4% (529)"],
        ["Sealed Test Split", "data/processed/test.csv", "1,800", "15%", "44.5% (801) / 26.1% (470) / 29.4% (529)"],
    ], [2.1, 3.3, 1.0, 1.0, 4.6]))
    story.append(PageBreak())

    # Slide 4
    story.append(pdf_slide_header("4. Method & Saved Inference Pipeline"))
    story.append(make_table([
        ["1. Five Inputs", "2. Validation", "3. Scaler", "4. Saved ANN", "5. Output"],
        ["att, assess, assign,\nengagement, prior", "Type, finite & bounds\n(0-100%, 0-10)", "StandardScaler fitted\non Step 2 train split", "MLPClassifier 5->16->8->3\nReLU, Adam, 79 iters", "Class + action + notice\n(Zero app training)"],
    ], [2.4, 2.4, 2.4, 2.4, 2.4]))
    story.append(Spacer(1, 0.25 * inch))
    loss_img = RESULTS_DIR / "step3_ann_loss_curve.png"
    row_items = []
    if loss_img.is_file():
        row_items.append(RLImage(str(loss_img), width=5.4 * inch, height=3.4 * inch))
    else:
        row_items.append(Paragraph("Loss curve image: results/step3_ann_loss_curve.png", st_bullet))
    row_items.append([
        Paragraph("• <b>Saved Pipeline:</b> models/ann_student_performance.pkl & models/ann_model_metadata.json.", st_bullet),
        Paragraph("• <b>Convergence:</b> 79 iterations, final cross-entropy loss 0.36699 (random_state=42).", st_bullet),
        Paragraph("• <b>Validation Accuracy:</b> 84.94% (Macro F1: 0.8352) on 1,800 validation records.", st_bullet),
        Paragraph("• <b>Parity Guard:</b> load_model() verifies exact 5-feature column order before predict().", st_bullet),
    ])
    layout_tbl = Table([row_items], colWidths=[5.8 * inch, 6.2 * inch])
    layout_tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(layout_tbl)
    story.append(PageBreak())

    # Slide 5
    story.append(pdf_slide_header("5. Baseline Comparison Design (Identical 1,800 Test Rows)"))
    story.append(Paragraph("• <b>Weighted Rule Baseline:</b> Score = 0.30*attendance + 0.30*assessment + 0.20*assignment + 0.10*(engagement*10) + 0.10*prior.", st_bullet))
    story.append(Paragraph("• <b>Cutoffs:</b> Score &lt; 50.0 -> High Risk; 50.0 &lt;= Score &lt; 70.0 -> Medium Risk; Score &gt;= 70.0 -> Low Risk.", st_bullet))
    story.append(Paragraph("• <b>Majority-Class Reference:</b> Always predicts 'low' (44.50% test accuracy, 0.00% High-Risk Recall).", st_bullet))
    story.append(Paragraph("• <b>Fair Protocol:</b> Both baseline (src/baseline.py) and Step 3 ANN evaluated on identical N=1,800 data/processed/test.csv split.", st_bullet))
    story.append(Spacer(1, 0.2 * inch))
    story.append(make_table([
        ["Test Metric (N=1,800)", "Majority Baseline", "Weighted Baseline", "Step 3 ANN (MLP)", "Change (ANN vs Baseline)"],
        ["Overall Accuracy", "44.50%", "78.28%", "84.11%", "+5.83 pp (+105 records)"],
        ["Macro F1 Score", "0.2053", "0.7704", "0.8290", "+0.0587"],
        ["High-Risk Recall (Critical)", "0.00%", "63.71% (337/529)", "89.41% (473/529)", "+25.71 pp (+136 records caught)"],
        ["Medium-Risk Recall", "0.00%", "81.28%", "71.28%", "-10.00 pp (Baseline over-predicts medium)"],
    ], [2.8, 2.0, 2.3, 2.2, 2.7]))
    story.append(PageBreak())

    # Slide 6
    story.append(pdf_slide_header("6. Saved Results, Model Behavior & Known Limitations"))
    bar_img = RESULTS_DIR / "step4_model_comparison_bar.png"
    s6_items = []
    if bar_img.is_file():
        s6_items.append(RLImage(str(bar_img), width=5.8 * inch, height=3.8 * inch))
    else:
        s6_items.append(Paragraph("Chart: results/step4_model_comparison_bar.png", st_bullet))
    s6_items.append([
        Paragraph("• <b>Primary Gain:</b> ANN cuts missed high-risk cases from 192 (Baseline) to 56 on N=1,800 test rows (89.41% High-Risk Recall).", st_bullet),
        Paragraph("• <b>Why Baseline Fails:</b> Linear sum allows high LMS clicks to mask failing exams (e.g., STU-01217: 93.3% att, 10.1% assess -> Baseline Medium 55.82; ANN High P=94.2%).", st_bullet),
        Paragraph("• <b>Observed Weakness:</b> Medium-risk recall is 71.28% (Medium F1 0.7023 vs Baseline 0.6626) due to boundary ambiguity.", st_bullet),
        Paragraph("• <b>Critical Limit:</b> 100% synthetic evaluation data; does not establish clinical or real-world student advising efficacy.", st_bullet),
    ])
    t6 = Table([s6_items], colWidths=[6.2 * inch, 5.8 * inch])
    t6.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(t6)
    story.append(PageBreak())

    # Slide 7
    story.append(pdf_slide_header("7. Working Application, Live Demo Flow & Test Evidence"))
    story.append(Paragraph("• <b>Saved-Model App (app.py -> localhost:8501):</b> Runs actual saved Step 3 ANN pipeline (models/ann_student_performance.pkl via src/product_predict.py) with live missing-model halt/recovery.", st_bullet))
    story.append(Paragraph("• <b>Heuristic Web Page (index.html -> localhost:8000):</b> Static client-side JS presentation preview only; uses an in-browser heuristic approximation and does NOT load the .pkl ANN.", st_bullet))
    story.append(Spacer(1, 0.15 * inch))
    story.append(make_table([
        ["Verification Check", "Command / Case Tested", "Observed Result"],
        ["Unit Validation & Recovery", "python -m unittest -v test_product_predict", "7/7 PASS (OK): bounds, invalid inputs, missing-model recovery & parity"],
        ["5-Case App vs Script Parity", "python src/compare_step6_predictions.py --multi", "PASS on STU-07286, STU-004, STU-005, STU-003, STU-001 (app.py vs product_predict.py)"],
        ["Dataset & Baseline Suite", "python -m pytest tests", "19/19 PASS: includes train-only post-split imputation leakage check"],
        ["Invalid Input Guardrail", "engagement_score=15 / STU-BAD (att=112)", "Range error shown cleanly; prediction withheld"],
        ["Missing Model Recovery (T07-T08)", "Rename & restore ann_student_performance.pkl", "Live app.py halts with st.error (T07) and recovers STU-07286 (T08)"],
    ], [2.6, 4.2, 5.2]))
    story.append(PageBreak())

    # Slide 8
    story.append(pdf_slide_header("8. Conclusion, Member Contributions & Next Steps"))
    story.append(Paragraph("• <b>Completed Improvements:</b> Validated SC03 prototype (+25.71 pp high-risk recall); Step 2 train-only imputation fix and Step 6 missing-model recovery/5-case parity are merged.", st_bullet))
    story.append(Paragraph("• <b>Future Work:</b> Prospective evaluation on IRB-approved anonymized university cohort records and demographic fairness audit via protected_attributes.csv.", st_bullet))
    story.append(Paragraph("• <b>Credits:</b> OULAD (2017) schema inspiration; Scikit-learn; Streamlit; Galgotias University; Faculty Guide: Bipul Shahi.", st_bullet))
    story.append(Spacer(1, 0.2 * inch))
    story.append(make_table([
        ["Member", "Finished Work & Files", "Live Demo Role"],
        ["Abhishek", "Git workflow, app integration, index.html UI, Step 7/8 report & slides", "Problem overview, architecture & live UI demo"],
        ["Saumya Rawat", "build_dataset.py (12k rows), train_ann.py, Step 3 model & metrics", "Data splits, synthetic limits & ANN pipeline"],
        ["Aman Sharma", "baseline.py, compare_baseline.py, Step 4 metrics & case analysis", "Baseline comparison metrics & STU-01217 analysis"],
        ["Riya Gupta", "validate_data.py, app.py, test_product_predict.py, test logs", "Boundary/invalid cases & CSV parity checks"],
    ], [2.0, 5.5, 4.5]))

    doc.build(story)
    print(f"Saved Presentation PDF: {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


def build_final_report_pdf(out_path: Path):
    """Build cleanly formatted report/final_report.pdf using ReportLab."""
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=A4,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=18, textColor=RL_NAVY, spaceAfter=8, keepWithNext=True)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=13, textColor=RL_BLUE, spaceBefore=12, spaceAfter=6, keepWithNext=True)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontName="Helvetica", fontSize=10, leading=14, textColor=RL_SLATE, spaceAfter=6)
    caption = ParagraphStyle("Caption", parent=styles["Normal"], fontName="Helvetica-Oblique", fontSize=9, textColor=RL_MUTED, spaceAfter=10)
    r_hdr = ParagraphStyle("RHdr", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.5, textColor=colors.white, leading=11)
    r_cell = ParagraphStyle("RCell", parent=styles["Normal"], fontName="Helvetica", fontSize=8.5, textColor=RL_SLATE, leading=11)
    r_cell_b = ParagraphStyle("RCellB", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.5, textColor=RL_NAVY, leading=11)

    def make_tbl(data, widths):
        wrapped = []
        for r_i, row in enumerate(data):
            if r_i == 0:
                wrapped.append([Paragraph(str(c), r_hdr) for c in row])
            else:
                wrapped.append([Paragraph(str(c), r_cell_b if c_i == 0 else r_cell) for c_i, c in enumerate(row)])
        t = Table(wrapped, colWidths=[w * inch for w in widths], repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), RL_NAVY),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, RL_LIGHT]),
            ("GRID", (0, 0), (-1, -1), 0.4, RL_BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        return t

    story = []
    if LOGO_LIGHT.is_file():
        hdr_tbl = Table([[
            [
                Paragraph("SC03: Student Performance and Academic Intervention System", h1),
                Paragraph("<b>Final Project Report</b> | Soft Computing Capstone | Galgotias University | Faculty Guide: Bipul Shahi", body),
            ],
            RLImage(str(LOGO_LIGHT), width=1.8 * inch, height=0.39 * inch),
        ]], colWidths=[5.1 * inch, 1.9 * inch])
        hdr_tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
        story.append(hdr_tbl)
    else:
        story.append(Paragraph("SC03: Student Performance and Academic Intervention System", h1))
        story.append(Paragraph("<b>Final Project Report</b> | Soft Computing Capstone | Galgotias University | Faculty Guide: Bipul Shahi", body))
    story.append(Paragraph("Repository: https://github.com/okayyyabhishek/SC03-Student-Performance-and-Academic-Intervention-System-Approximate-answer", caption))

    story.append(Paragraph("1. Project & Team", h2))
    story.append(make_tbl([
        ["Member", "Handle", "Role", "Completed Work"],
        ["Abhishek", "@okayyyabhishek", "Repo & Backend Lead", "Repo setup, Step 6 parity script, index.html UI, Step 7/8 report & slides"],
        ["Saumya Rawat", "@saumyaarawatt", "Data & ML Lead", "12,000-row dataset pipeline, Step 3 ANN model & metadata"],
        ["Aman Sharma", "@amansharma-link", "Baseline & ML Support", "Weighted baseline rule, Step 4 metrics & confusion matrices"],
        ["Riya Gupta", "@riyargupta09-star", "Testing & UI Lead", "Data validator, app.py UI, unit tests & rehearsal evidence"],
    ], [1.2, 1.3, 1.6, 2.9]))

    story.append(Paragraph("2. Problem Statement & Intended User", h2))
    story.append(Paragraph(
        "Mentors often notice struggling students late in a semester when indicators remain isolated. "
        "SC03 addresses one concrete task: <i>given five anonymous student academic indicators, estimate a risk band (low, medium, high) and suggest a supportive faculty intervention.</i> "
        "The primary user is a Faculty Mentor / Academic Advisor. Outputs are strictly advisory and never automate student grading or disciplinary action.",
        body,
    ))

    story.append(Paragraph("3. Inputs, Data & Assumptions", h2))
    story.append(Paragraph(
        "The system consumes 5 features in exact order: <b>attendance_pct</b> (0-100%), <b>assessment_pct</b> (0-100%), <b>assignment_pct</b> (0-100%), "
        "<b>engagement_score</b> (0-10 LMS index), and <b>prior_performance_pct</b> (0-100%). Any blank, non-numeric, or out-of-range input is rejected cleanly.",
        body,
    ))
    story.append(Paragraph(
        "All <b>12,000 records</b> (dataset.csv, MIT License) are 100% synthetic, generated via src/pipeline/build_dataset.py (seed 42), "
        "stratified 70/15/15 into <b>8,400 train</b>, <b>1,800 validation</b>, and <b>1,800 sealed test</b> rows. "
        "The Step 2 fixture-cleaning fix (src/prepare_data.py) is merged: it deduplicates, performs the 70/15/15 stratified split FIRST, "
        "and fits median imputation strictly on train rows (verified by test_prepare_data_fits_imputation_only_on_train). "
        "OULAD (Kuzilek et al., 2017) inspired indicator naming only; zero external student records were downloaded. "
        "Protected demographic columns reside strictly in protected_attributes.csv and are excluded from model training.",
        body,
    ))

    story.append(Paragraph("4. Method & Comparison Baseline", h2))
    story.append(Paragraph(
        "<b>Trained Method (Step 3 ANN):</b> Scikit-learn Pipeline pairing StandardScaler with MLPClassifier (5 -> 16 -> 8 -> 3, ReLU, Adam lr=0.001, seed=42), "
        "converged in 79 iterations (final loss 0.36699). Stored in models/ann_student_performance.pkl; no training runs inside the app.",
        body,
    ))
    story.append(Paragraph(
        "<b>Baseline Rule (Step 4):</b> Deterministic formula Score = 0.30*att + 0.30*assess + 0.20*assign + 0.10*(eng*10) + 0.10*prior, "
        "with thresholds Score &lt; 50 (high), 50 &lt;= Score &lt; 70 (medium), Score &gt;= 70 (low). Also benchmarked against a Majority-Class baseline (always 'low').",
        body,
    ))

    story.append(Paragraph("5. Saved Comparison Results (N = 1,800 Identical Test Split)", h2))
    story.append(make_tbl([
        ["Split", "Method", "Rows", "Accuracy", "Macro Prec", "Macro Rec", "Macro F1", "High-Risk Recall"],
        ["Validation", "ANN (MLPClassifier)", "1,800", "84.94%", "0.8351", "0.8354", "0.8352", "-"],
        ["Test", "Majority Baseline", "1,800", "44.50%", "0.1483", "0.3333", "0.2053", "0.00%"],
        ["Test", "Weighted Baseline", "1,800", "78.28%", "0.8100", "0.7704", "0.7704", "63.71%"],
        ["Test", "Step 3 ANN", "1,800", "84.11%", "0.8287", "0.8294", "0.8290", "89.41%"],
    ], [0.85, 1.5, 0.55, 0.75, 0.85, 0.85, 0.75, 0.90]))
    story.append(Spacer(1, 0.15 * inch))

    bar_img = RESULTS_DIR / "step4_model_comparison_bar.png"
    if bar_img.is_file():
        story.append(RLImage(str(bar_img), width=5.8 * inch, height=3.6 * inch))
        story.append(Paragraph("Figure 1: Side-by-side comparison of Majority Baseline, Weighted Rule Baseline, and Step 3 ANN on 1,800 test rows.", caption))

    story.append(Paragraph("6. Interpretation & Weaknesses", h2))
    story.append(Paragraph(
        "Test accuracy improves from 78.28% (Weighted Baseline) to 84.11% (ANN), a +5.83 percentage point gain (+105 records). "
        "Most importantly, High-Risk Recall jumps from 63.71% (337/529) to 89.41% (473/529), catching 136 additional high-risk profiles. "
        "The baseline misses cases like STU-01217 (93.3% attendance, 10.1% assessment -> score 55.82 Medium), whereas the ANN learns non-linear exam-collapse interactions (High, P=0.9421). "
        "However, ANN medium-risk recall is lower (71.28% vs 81.28% baseline) because the baseline over-predicts medium risk (683 predictions at 55.93% precision).",
        body,
    ))

    cm_img = RESULTS_DIR / "step4_baseline_confusion_matrix.png"
    if cm_img.is_file():
        story.append(RLImage(str(cm_img), width=6.2 * inch, height=2.9 * inch))
        story.append(Paragraph("Figure 2: Confusion matrices comparing Weighted Baseline and Step 3 ANN error distributions on 1,800 sealed test records.", caption))

    story.append(Paragraph("7. Application, Tests & Known Limits", h2))
    story.append(Paragraph(
        "<b>Saved-Model Application vs. Heuristic Web Page:</b> <b>app.py</b> (Streamlit, localhost:8501) is the actual saved-model ANN interface "
        "— it calls load_model() and predict_one() (src/product_predict.py) against models/ann_student_performance.pkl and stops cleanly if artifacts are missing (T07-T08). "
        "By contrast, <b>index.html</b> (localhost:8000) is a static client-side HTML/JS heuristic preview for layout demonstration and does NOT execute the serialized .pkl ANN. "
        "A fresh model-backed Step 8 demonstration of app.py (including STU-01217 where Baseline predicts Medium 55.8 while saved MLPClassifier predicts High, plus STU-07286 and boundary 0/100 cases) is captured in docs/evidence/step8/ and data/reports/step8_demo_transcript.txt. "
        "Automated tests pass: python -m unittest -v test_product_predict (7/7 OK), python src/compare_step6_predictions.py --multi (5/5 cases PASS across STU-07286, STU-004, STU-005, STU-003, STU-001), "
        "and python -m pytest tests (19/19 PASS, including post-split train-only imputation verification). "
        "Complete visible showcase attribution (public GitHub repo, project description, metrics, team members, Faculty Guide Bipul Shahi, and Galgotias University) is recorded in docs/STEP-8.md with zero placeholders. "
        "<b>Remaining Future Work:</b> Because all records are synthetic parametric simulations, prospective evaluation on IRB-approved institutional cohorts and fairness auditing via protected_attributes.csv are required before live advising deployment.",
        body,
    ))

    story.append(Paragraph("8. References", h2))
    story.append(Paragraph("1. Kuzilek, J., Hlosta, M., & Zdrahal, Z. (2017). Open University Learning Analytics Dataset (OULAD). Scientific Data, 4, 170171.", body))
    story.append(Paragraph("2. Pedregosa, F., et al. (2011). Scikit-learn: Machine Learning in Python. JMLR 12, pp. 2825-2830.", body))
    story.append(Paragraph("3. Galgotias University Soft Computing Capstone Reference Guides (Steps 1-8), Faculty Guide: Bipul Shahi.", body))

    doc.build(story)
    print(f"Saved Final Report PDF: {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build_pptx(PRES_DIR / "project_presentation.pptx")
    build_presentation_pdf(PRES_DIR / "project_presentation.pdf")
    build_final_report_pdf(REPORT_DIR / "final_report.pdf")
