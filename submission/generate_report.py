"""Generate the final academic report PDF from the checked project data.

Requires ReportLab (the Codex bundled Python runtime provides it). From the project
root, run: /path/to/bundled/python submission/generate_report.py
"""
from __future__ import annotations
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "HCLTech_Personal_Expense_Tracker_Project_Report.pdf"
BUNDLED_SITE = Path("/Users/vanshgupta/.cache/codex-runtimes/codex-primary-runtime/dependencies/python")
if BUNDLED_SITE.is_dir():
    sys.path.insert(0, str(BUNDLED_SITE))
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
    Table, TableStyle, PageBreak, KeepTogether, Flowable, HRFlowable)
from reportlab.graphics.shapes import Drawing, Rect, Line, String, Polygon

NAVY = colors.HexColor("#15324B")
TEAL = colors.HexColor("#087E8B")
BLUE = colors.HexColor("#3C78A8")
GOLD = colors.HexColor("#E6A23C")
INK = colors.HexColor("#243447")
MUTED = colors.HexColor("#5E6B75")
PALE = colors.HexColor("#EDF4F7")
GRID = colors.HexColor("#D6E0E5")
WHITE = colors.white
PAGE_W, PAGE_H = A4
LEFT = RIGHT = 19 * mm
TOP = 20 * mm
BOTTOM = 17 * mm
CONTENT_W = PAGE_W - LEFT - RIGHT

# Recompute all report figures directly from the cleaned CSV.
raw_path = ROOT / "data" / "expenses_raw.csv"
clean_path = ROOT / "data" / "expenses_cleaned.csv"
with raw_path.open(newline="", encoding="utf-8-sig") as f:
    raw_reader = csv.DictReader(f); raw_rows = list(raw_reader)
with clean_path.open(newline="", encoding="utf-8-sig") as f:
    clean_reader = csv.DictReader(f); rows = list(clean_reader)
if len(rows) != 30 or len(raw_rows) != 30:
    raise ValueError("Expected the inspected 30-row raw and cleaned sample CSVs")
months = defaultdict(lambda: {"expenses": Decimal("0"), "refunds": Decimal("0")})
cats = defaultdict(lambda: {"expenses": Decimal("0"), "refunds": Decimal("0")})
for row in rows:
    amount = Decimal(row["amount"]); month = row["expense_date"][:7]
    bucket = "expenses" if row["transaction_type"] == "EXPENSE" else "refunds"
    months[month][bucket] += amount
    cats[row["category"]][bucket] += amount
expenses = sum(v["expenses"] for v in months.values())
refunds = sum(v["refunds"] for v in months.values())
net = expenses - refunds
budgets = {"2026-01": Decimal("5000"), "2026-02": Decimal("6000"), "2026-03": Decimal("5500")}
cat_counts = Counter(r["category"] for r in rows)

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="TitleCover", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=26, leading=31, textColor=NAVY, alignment=TA_LEFT, spaceAfter=8))
styles.add(ParagraphStyle(name="SubCover", parent=styles["Normal"], fontName="Helvetica", fontSize=13, leading=18, textColor=TEAL, spaceAfter=14))
styles.add(ParagraphStyle(name="Section", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=19, leading=23, textColor=NAVY, spaceBefore=0, spaceAfter=8, keepWithNext=True))
styles.add(ParagraphStyle(name="Subhead", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11.5, leading=14, textColor=TEAL, spaceBefore=7, spaceAfter=4, keepWithNext=True))
styles.add(ParagraphStyle(name="BodyProject", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.2, leading=13.2, textColor=INK, spaceAfter=5))
styles.add(ParagraphStyle(name="SmallProject", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.6, leading=10, textColor=INK, spaceAfter=3))
styles.add(ParagraphStyle(name="TinyProject", parent=styles["BodyText"], fontName="Helvetica", fontSize=6.7, leading=8.4, textColor=INK, spaceAfter=1))
styles.add(ParagraphStyle(name="TableHeadProject", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=7.5, leading=9, textColor=WHITE, wordWrap="CJK", splitLongWords=1))
styles.add(ParagraphStyle(name="TableCellProject", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.4, leading=9.2, textColor=INK, wordWrap="CJK", splitLongWords=1))
styles.add(ParagraphStyle(name="TableCellSmall", parent=styles["BodyText"], fontName="Helvetica", fontSize=6.6, leading=8.1, textColor=INK, wordWrap="CJK", splitLongWords=1))
styles.add(ParagraphStyle(name="Callout", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=9, leading=12.5, textColor=NAVY, backColor=PALE, borderColor=TEAL, borderWidth=0.7, borderPadding=7, spaceBefore=4, spaceAfter=6))
styles.add(ParagraphStyle(name="MetricValue", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=14, leading=17, textColor=NAVY, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="MetricLabel", parent=styles["BodyText"], fontName="Helvetica", fontSize=7, leading=8, textColor=MUTED, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="CenterTiny", parent=styles["SmallProject"], alignment=TA_CENTER))


def P(text, style="BodyProject"):
    # The source narrative uses Markdown-style code ticks; PDF paragraphs do
    # not parse Markdown, so remove them instead of printing stray punctuation.
    return Paragraph(str(text).replace("`", ""), styles[style])

def money(value):
    return f"INR {Decimal(value):,.2f}"

def bullet(text, small=False):
    return Paragraph("<font color='#087E8B'>&bull;</font>  " + str(text).replace("`", ""),
                     styles["SmallProject"] if small else styles["BodyProject"])

def section(title, kicker=None):
    arr=[]
    if kicker: arr.append(P(kicker.upper(), "SmallProject"))
    arr.append(P(title, "Section"))
    arr.append(HRFlowable(width="100%", thickness=1.2, color=TEAL, spaceAfter=9))
    return arr

def styled_table(data, widths, header=True, font=7.4, repeatRows=1, padd=4):
    cmds=[("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),padd),("RIGHTPADDING",(0,0),(-1,-1),padd),("TOPPADDING",(0,0),(-1,-1),padd),("BOTTOMPADDING",(0,0),(-1,-1),padd),("GRID",(0,0),(-1,-1),0.35,GRID)]
    if header:
        cmds += [("BACKGROUND",(0,0),(-1,0),NAVY),("TEXTCOLOR",(0,0),(-1,0),WHITE)]
        for c in range(len(data[0])):
            data[0][c] = Paragraph(str(data[0][c]).replace("`", ""), styles["TableHeadProject"])
    for ri in range(1 if header else 0,len(data)):
        for ci, cell in enumerate(data[ri]):
            if not isinstance(cell,Flowable): data[ri][ci]=Paragraph(str(cell).replace("`", ""),styles["TableCellSmall"] if font<7 else styles["TableCellProject"])
        if ri%2==0: cmds.append(("BACKGROUND",(0,ri),(-1,ri),colors.HexColor("#F5F8FA")))
    t=Table(data, colWidths=widths, repeatRows=repeatRows if header else 0, hAlign="LEFT")
    t.setStyle(TableStyle(cmds)); return t

class CategoryChart(Flowable):
    def __init__(self, width, height, values): super().__init__(); self.width=width; self.height=height; self.values=values
    def draw(self):
        c=self.canv; c.setFillColor(NAVY); c.setFont("Helvetica-Bold",9); c.drawString(0,self.height-11,"Net spend by category (INR)")
        ordered=sorted(self.values.items(), key=lambda x:x[1]["expenses"]-x[1]["refunds"], reverse=True)
        maxv=max(v["expenses"]-v["refunds"] for _,v in ordered); top=self.height-25; row_h=(self.height-31)/len(ordered); label_w=88; bar_w=self.width-label_w-52
        for i,(name,v) in enumerate(ordered):
            y=top-(i+1)*row_h+2; val=v["expenses"]-v["refunds"]
            c.setFillColor(INK); c.setFont("Helvetica",6.8); c.drawRightString(label_w-5,y+2,name)
            c.setFillColor(PALE); c.roundRect(label_w,y,bar_w,6,3,fill=1,stroke=0)
            c.setFillColor(TEAL if i<3 else BLUE); c.roundRect(label_w,y,max(1,bar_w*float(val/maxv)),6,3,fill=1,stroke=0)
            c.setFillColor(MUTED); c.setFont("Helvetica",6.3); c.drawString(label_w+bar_w+5,y+1,f"{val:,.0f}")

class MonthlyChart(Flowable):
    def __init__(self,width,height,values): super().__init__(); self.width=width; self.height=height; self.values=values
    def draw(self):
        c=self.canv; c.setFillColor(NAVY); c.setFont("Helvetica-Bold",8.4); c.drawString(0,self.height-10,"Monthly net spending")
        x0=32; x1=self.width-5; y0=22; y1=self.height-24; vals=[(m,v["expenses"]-v["refunds"]) for m,v in sorted(self.values.items())]; ymax=float(max(v for _,v in vals))*1.12
        c.setStrokeColor(GRID); c.setLineWidth(.4); c.line(x0,y0,x1,y0); c.line(x0,y0,x0,y1)
        pts=[]
        for i,(m,v) in enumerate(vals):
            x=x0+(i*(x1-x0)/(len(vals)-1) if len(vals)>1 else 0); y=y0+(float(v)/ymax)*(y1-y0); pts.append((x,y))
            c.setFillColor(TEAL); c.circle(x,y,3.4,fill=1,stroke=0); c.setFillColor(INK); c.setFont("Helvetica",6.1); c.drawCentredString(x,y-11,m[5:])
            c.setFillColor(MUTED); c.setFont("Helvetica",5.8); c.drawCentredString(x,y+6,f"{v/Decimal(1000):.1f}k")
        c.setStrokeColor(TEAL); c.setLineWidth(1.5)
        for a,b in zip(pts,pts[1:]): c.line(a[0],a[1],b[0],b[1])

class BudgetChart(Flowable):
    def __init__(self,width,height,values,budgets): super().__init__(); self.width=width; self.height=height; self.values=values; self.budgets=budgets
    def draw(self):
        c=self.canv; c.setFillColor(NAVY); c.setFont("Helvetica-Bold",8.4); c.drawString(0,self.height-10,"Budget vs actual (INR)")
        x0=24; x1=self.width-5; y0=22; y1=self.height-24; vals=[(m,self.budgets[m],self.values[m]["expenses"]-self.values[m]["refunds"]) for m in sorted(self.budgets)]; ymax=float(max(max(a,b) for _,a,b in vals))*1.15
        c.setStrokeColor(GRID); c.setLineWidth(.4); c.line(x0,y0,x1,y0)
        group=(x1-x0)/len(vals); bw=min(12,group*.27)
        for i,(m,budget,actual) in enumerate(vals):
            gx=x0+group*i+group/2; hb=float(budget)/ymax*(y1-y0); ha=float(actual)/ymax*(y1-y0)
            c.setFillColor(BLUE); c.rect(gx-bw-1,y0,bw,hb,fill=1,stroke=0)
            c.setFillColor(TEAL); c.rect(gx+1,y0,bw,ha,fill=1,stroke=0)
            c.setFillColor(INK); c.setFont("Helvetica",5.9); c.drawCentredString(gx,y0-10,m[5:])
        c.setFillColor(BLUE); c.rect(x0+2,y1-4,6,4,fill=1,stroke=0); c.setFillColor(MUTED); c.setFont("Helvetica",5.8); c.drawString(x0+11,y1-4,"Budget")
        c.setFillColor(TEAL); c.rect(x0+53,y1-4,6,4,fill=1,stroke=0); c.setFillColor(MUTED); c.drawString(x0+62,y1-4,"Net actual")

class ArchitectureDiagram(Flowable):
    def __init__(self,width,height): super().__init__(); self.width=width; self.height=height
    def draw(self):
        c=self.canv
        boxes=[("CSV DATA","raw transactions"),("PYTHON","validate, clean, analyze"),("ORACLE","tables and SQL"),("PL/SQL","budget monitor"),("POWER BI WEB","report and KPIs")]
        gap=12; w=(self.width-gap*4)/5; h=62; y=self.height/2-h/2
        for i,(head,sub) in enumerate(boxes):
            x=i*(w+gap)
            c.setFillColor(PALE if i%2==0 else colors.HexColor("#E6F3F3")); c.setStrokeColor(TEAL); c.roundRect(x,y,w,h,6,fill=1,stroke=1)
            c.setFillColor(NAVY); c.setFont("Helvetica-Bold",7.1); c.drawCentredString(x+w/2,y+h-18,head)
            c.setFillColor(INK); c.setFont("Helvetica",6.1)
            for j,line in enumerate(sub.split(" | ")): c.drawCentredString(x+w/2,y+h-33-j*9,line)
            if i<4:
                c.setStrokeColor(TEAL); c.setLineWidth(1.2); c.line(x+w+2,y+h/2,x+w+gap-3,y+h/2)
                c.setFillColor(TEAL); c.setStrokeColor(TEAL); c.line(x+w+gap-7,y+h/2+3,x+w+gap-3,y+h/2); c.line(x+w+gap-7,y+h/2-3,x+w+gap-3,y+h/2)
        c.setFillColor(MUTED); c.setFont("Helvetica-Oblique",7); c.drawCentredString(self.width/2,8,"Cleaned CSV also feeds Power BI directly; Oracle stores and analyzes the same transaction rows.")

class ERDiagram(Flowable):
    def __init__(self,width,height): super().__init__(); self.width=width; self.height=height
    def draw_box(self,c,x,y,w,h,title,fields):
        c.setFillColor(PALE); c.setStrokeColor(TEAL); c.roundRect(x,y,w,h,5,fill=1,stroke=1)
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold",8); c.drawString(x+8,y+h-14,title)
        c.setStrokeColor(GRID); c.line(x+5,y+h-20,x+w-5,y+h-20)
        c.setFillColor(INK); c.setFont("Helvetica",6.7)
        for i,f in enumerate(fields): c.drawString(x+8,y+h-31-i*10,f)
    def draw(self):
        c=self.canv; eh=102; ew=223; bh=51; bw=166; y=(self.height-eh)/2; bx=self.width-bw-5; by=(self.height-bh)/2
        self.draw_box(c,5,y,ew,eh,"EXPENSES",["PK  expense_id NUMBER(10)","expense_date DATE", "description VARCHAR2(150)","amount NUMBER(10,2) > 0", "transaction_type: EXPENSE / REFUND", "payment_method / category"])
        self.draw_box(c,bx,by,bw,bh,"MONTHLY_BUDGET",["PK  budget_month DATE (month start)","budget_amount NUMBER(10,2)"])
        c.setStrokeColor(TEAL); c.setLineWidth(1.1); midy=self.height/2; c.line(ew+5,midy,bx-5,midy)
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold",5.8); c.drawCentredString((ew+bx)/2,midy+10,"month_start key")
        c.setFillColor(MUTED); c.setFont("Helvetica",5.3); c.drawCentredString((ew+bx)/2,midy-10,"TRUNC(expense_date, 'MM')")

class CoverPage(Flowable):
    pass

def page_decor(canvas,doc):
    n=canvas.getPageNumber(); canvas.saveState()
    if n>1:
        canvas.setFillColor(NAVY); canvas.rect(0,PAGE_H-12*mm,PAGE_W,12*mm,fill=1,stroke=0)
        canvas.setFillColor(WHITE); canvas.setFont("Helvetica-Bold",8); canvas.drawString(LEFT,PAGE_H-8*mm,"HCLTECH PROJECT 9  |  DATA ANALYTICS")
        canvas.setFillColor(TEAL); canvas.rect(LEFT,12*mm,CONTENT_W,0.7,fill=1,stroke=0)
        canvas.setFillColor(MUTED); canvas.setFont("Helvetica",7); canvas.drawString(LEFT,8*mm,"Personal Expense Tracker and Budget Dashboard")
        canvas.drawRightString(PAGE_W-RIGHT,8*mm,f"Page {n}")
    else:
        canvas.setFillColor(TEAL); canvas.rect(0,0,PAGE_W,7*mm,fill=1,stroke=0)
        canvas.setFillColor(MUTED); canvas.setFont("Helvetica",7); canvas.drawRightString(PAGE_W-RIGHT,12*mm,"Page 1")
    canvas.restoreState()

class ProjectDocTemplate(BaseDocTemplate):
    def __init__(self,filename,**kwargs):
        super().__init__(filename,pagesize=A4,leftMargin=LEFT,rightMargin=RIGHT,topMargin=TOP,bottomMargin=BOTTOM,**kwargs)
        frame=Frame(LEFT,BOTTOM,CONTENT_W,PAGE_H-TOP-BOTTOM,id="normal",leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
        self.addPageTemplates(PageTemplate(id="all",frames=frame,onPage=page_decor))

story=[]
# PAGE 1 - cover
story.append(Spacer(1,24*mm))
story.append(P("HCLTECH PROJECT 9  /  BANKING AND FINANCE", "SubCover"))
story.append(Spacer(1,8*mm))
story.append(P("PERSONAL EXPENSE<br/>TRACKER &amp; BUDGET<br/>DASHBOARD", "TitleCover"))
story.append(P("Data analytics academic project", "SubCover"))
story.append(Spacer(1,3*mm))
story.append(HRFlowable(width="100%",thickness=2,color=TEAL,spaceAfter=13*mm))
cover_rows=[("Project reference","HCLTech Project 9"),("Domain","Banking and Finance"),("Course","B.Tech CSE"),("Student","[Student Name]"),("College","[College Name]"),("Academic year","[Academic Year]")]
cover_table=Table([[P(f"<b>{k}</b>","BodyProject"),P(v,"BodyProject")] for k,v in cover_rows],colWidths=[48*mm,105*mm],rowHeights=[14*mm]*len(cover_rows))
cover_table.setStyle(TableStyle([("BACKGROUND",(0,0),(0,-1),PALE),("GRID",(0,0),(-1,-1),.5,GRID),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LEFTPADDING",(0,0),(-1,-1),10),("RIGHTPADDING",(0,0),(-1,-1),10)]))
story.append(cover_table); story.append(Spacer(1,17*mm))
story.append(P("Prepared from the supplied synthetic sample dataset and the project source files. No real customer or bank data is used.","Callout"))
story.append(Spacer(1,16*mm)); story.append(P("Submission report  |  8 December 2026", "SmallProject")); story.append(PageBreak())

# PAGE 2 - abstract
story += section("Abstract", "02 / Overview")
story.append(P("This project demonstrates a reproducible expense analytics workflow using a small synthetic transaction dataset. Python validates records, assigns categories using documented description keywords, and calculates expenses, refunds, and net spending. Oracle SQL scripts define transaction and monthly budget tables and provide analysis queries. A PL/SQL procedure compares monthly net spending with configured budgets. A saved Power BI Web dashboard presents the results using verified measures and visuals.","BodyProject"))
story.append(P("The supplied dataset has 30 transactions from January through March 2026. It contains 28 expense rows and 2 refund rows. Recalculated results are INR 20,963 gross expenses, INR 400 refunds, and INR 20,563 net spending. Each of the three example months exceeds its configured sample budget. Python tests passed and the Power BI Web report was saved and visually checked. Oracle execution remains pending because no Oracle connection was available.","BodyProject"))
story.append(Spacer(1,3*mm))
story.append(P("Keywords: data cleaning, Python, Oracle Database, PL/SQL, refund-aware analytics, budget monitoring, Power BI Web.","Callout"))
story.append(Spacer(1,6*mm)); story.append(P("Deliverables at a glance","Subhead"))
story.append(styled_table([["Area","Project output","Verification"],["Python","Validated CSV cleaning and analysis","13 automated tests passed"],["Oracle","Oracle tables, queries, budget procedure","Static review; database execution pending"],["Power BI","Saved Web model and dashboard","Saved and checked in reader view"],["Documentation","Reports, execution guide, and this PDF","Recalculated from source CSV"]],[30*mm,77*mm,59*mm]))
story.append(PageBreak())

# PAGE 3 - intro
story += section("Introduction and Problem Statement", "03 / Context")
story.append(P("Background","Subhead")); story.append(P("Everyday transactions can be difficult to review when purchase details, refunds, categories, and monthly limits are kept in separate records. A compact data pipeline makes the records easier to validate and compare over time."))
story.append(P("Problem definition","Subhead")); story.append(P("The project addresses how a transaction CSV can be checked for common data errors, organized into useful categories, and summarized into monthly net spending after refunds. It also demonstrates how a database and a dashboard can support a budget review."))
story.append(P("Project objectives","Subhead"))
for x in ["Validate required fields, transaction IDs, dates, amounts, payment methods, and transaction types.","Classify descriptions into seven spending categories and keep unmatched rows visible as Uncategorised.","Preserve refunds as positive source amounts while subtracting them from net spending.","Provide Oracle SQL analysis and a PL/SQL monthly budget check.","Build and verify a browser-based Power BI report with KPIs, charts, slicers, and transaction details.","Record test evidence and distinguish verified Python work from external steps still pending."]:
    story.append(bullet(x))
story.append(Spacer(1,5*mm)); story.append(P("Need for expense tracking","Subhead")); story.append(P("A consistent monthly view helps identify spending patterns, compare actual results with a planned limit, and review uncategorised transactions. This project is a learning prototype and does not connect to a bank or make financial decisions."))
story.append(PageBreak())

# PAGE 4 - scope and technologies
story += section("Scope and Technologies", "04 / Project boundaries")
story.append(P("Scope","Subhead")); story.append(P("The work covers 30 supplied synthetic transactions, Python data validation and summaries, Oracle table/query/procedure scripts, a saved Power BI Web report and DAX, automated Python tests, and project documentation. It does not include live bank connectivity, real customer records, account security, or a verified Oracle/Power BI deployment."))
tech=[["Technology","Role in this project","Status"],
["Python 3","CSV checks, categories,<br/>financial summaries","Executed locally"],
["Oracle SQL","Tables, constraints,<br/>spending queries","Prepared;<br/>runtime unavailable"],
["PL/SQL","Budget check, refunds,<br/>missing-budget handling","Prepared;<br/>execution pending"],
["Power BI Web","Semantic model and<br/>dashboard visualization","Saved and visually checked;<br/>PBIX not confirmed locally"],
["GitHub","Repository structure<br/>and ignore rules","Prepared locally;<br/>not published"]]
story.append(styled_table(tech,[34*mm,86*mm,46*mm]))
story.append(P("Assumptions","Subhead")); story.append(bullet("All amounts are INR and remain positive in storage; transaction_type determines whether a row adds to expenses or subtracts as a refund."))
story.append(bullet("The three budgets are demonstration values: January INR 5,000; February INR 6,000; March INR 5,500."))
story.append(bullet("Categories are assigned through ordered keyword rules; ambiguous descriptions may need review."))
story.append(Spacer(1,4*mm))
story.append(P("No official HCLTech marking rubric or CCL submission template was provided. This report follows the detailed project brief and does not claim official rubric approval.","Callout"))
story.append(PageBreak())

# PAGE 5 - architecture
story += section("System Architecture", "05 / Data flow")
story.append(P("The raw CSV is validated and cleaned by Python. The resulting rows can be imported into Oracle for SQL analysis and PL/SQL budget checks. The cleaned data and monthly budget table feed the saved Power BI Web semantic model and report.","BodyProject"))
story.append(Spacer(1,15*mm)); story.append(ArchitectureDiagram(CONTENT_W,115)); story.append(Spacer(1,13*mm))
story.append(P("Processing stages","Subhead"))
flow=[["Stage","Input","Output"],["1. Source","expenses_raw.csv (30 rows)","Six validated raw fields"],["2. Python","Raw transactions","Cleaned CSV plus quality report"],["3. Database","Cleaned CSV and budget seeds","Oracle queries and procedure results"],["4. Dashboard","Transactions and monthly budgets","KPIs, trends, category and budget views"]]
story.append(styled_table(flow,[29*mm,64*mm,73*mm]))
story.append(PageBreak())

# PAGE 6 - dataset
story += section("Dataset Description", "06 / Source data")
story.append(P(f"The raw file contains {len(raw_rows)} sample transaction rows and six columns. The cleaned file retains all {len(rows)} rows and appends a derived category column. Dates cover 2026-01-01 through 2026-03-31; transaction amounts are positive INR values.","BodyProject"))
fields=[("expense_id","Whole number","Unique transaction identifier"),("expense_date","Date (YYYY-MM-DD)","Transaction date"),("description","Text","Short transaction description"),("amount","Decimal (INR)","Positive transaction amount"),("transaction_type","EXPENSE / REFUND","Determines sign in net calculations"),("payment_method","UPI / CARD / CASH","Payment channel"),("category","Text","Derived category; included in cleaned CSV")]
ft=[["Field","Type / values","Meaning"]]+[list(x) for x in fields]
story.append(styled_table(ft,[34*mm,47*mm,85*mm]))
story.append(P("Data quality snapshot","Subhead"))
quality=[["Check","Observed result"],["Raw rows / cleaned rows","30 / 30"],["Missing required fields","0"],["Duplicate transaction IDs","0"],["Refund rows preserved","2"],["Uncategorised rows","2"],["Date coverage","2026-01-01 to 2026-03-31"]]
story.append(styled_table(quality,[66*mm,100*mm]))
story.append(Spacer(1,4*mm))
story.append(P("Synthetic-data disclosure: these are self-generated sample transactions for demonstrating the project workflow. They do not represent actual customer activity.","Callout"))
story.append(PageBreak())

# PAGE 7 - Python
story += section("Python Implementation", "07 / Processing and validation")
story.append(P("`python/clean_expenses.py` uses the Python standard library. It checks the expected input columns; required values; positive, numeric and unique transaction IDs; canonical ID duplicates; ISO dates; positive amounts within Oracle NUMBER(10,2); allowed transaction types and payment methods; and the Oracle description length. It stops with row-level errors rather than silently dropping invalid rows."))
story.append(P("After validation, amounts are rounded to cents using decimal half-up rounding. Ordered case-insensitive keyword rules assign Food, Transport, Utilities, Shopping, Health, Entertainment, or Fitness. Unmatched text is assigned Uncategorised. Refund records remain intact."))
story.append(P("`python/expense_analysis.py` uses Decimal arithmetic to calculate gross expenses, refunds, net spending, month totals, category totals, payment-method totals, and budget variance. The scripts write the cleaned dataset and the data quality and insights reports."))
story.append(P("Reproducible commands","Subhead"))
story.append(Spacer(1,2*mm))
story.append(P("python3 python/clean_expenses.py<br/>python3 python/expense_analysis.py<br/>python3 -m unittest discover -s tests -v", "Callout"))
story.append(Spacer(1,4*mm))
story.append(P("Verified result: 30 valid rows written; 0 missing values; 0 duplicate IDs; 2 refund records; 2 uncategorised records. The complete automated suite passed 13 of 13 tests after the Oracle-compatible ID and amount checks were added.","BodyProject"))
story.append(P("Category rules are intentionally understandable for a beginner project. They do not use machine learning and may classify vague descriptions imperfectly.","SmallProject"))
story.append(PageBreak())

# PAGE 8 - database
story += section("Oracle Database Implementation", "08 / Relational design")
story.append(P("The schema keeps transaction and monthly budget facts in separate Oracle tables. `expenses.expense_id` and `monthly_budget.budget_month` are primary keys. Constraints require positive amounts, supported transaction types and payment methods, and month-start budget dates."))
story.append(styled_table([["Table","Key fields and constraints"],["EXPENSES",P("expense_id NUMBER(10) PK<br/>expense_date DATE; description VARCHAR2(150)<br/>amount NUMBER(10,2) &gt; 0<br/>type: EXPENSE / REFUND; method: UPI / CARD / CASH<br/>category VARCHAR2(30)","TableCellSmall")],["MONTHLY_BUDGET",P("budget_month DATE PK at month start<br/>budget_amount NUMBER(10,2) &gt;= 0","TableCellSmall")]], [38*mm,128*mm],font=7))
story.append(P("Entity relationship","Subhead")); story.append(ERDiagram(CONTENT_W,126)); story.append(Spacer(1,5*mm))
story.append(Spacer(1,3*mm)); story.append(P("A monthly budget relates to transaction rows through the month key TRUNC(expense_date, 'MM') = budget_month. Queries cover monthly net, category and payment-method totals, refund detail, budget comparisons, uncategorised rows, and reconciliation.")); story.append(Spacer(1,4*mm))
story.append(P("Oracle scripts are static-reviewed but were not executed because no Oracle client/database connection was available in this environment.","Callout"))
story.append(PageBreak())

# PAGE 9 - PL/SQL
story += section("PL/SQL Budget Monitoring", "09 / Monthly control")
story.append(P("`check_monthly_budget(p_month DATE)` normalizes the requested date to the month start, looks up that month's budget, calculates net spending for the half-open date interval [month start, next month start), and prints the budget and status using DBMS_OUTPUT."))
story.append(P("The spending expression adds EXPENSE amounts and subtracts REFUND amounts. The date interval includes month-end records such as January 31, February 28, and March 31, without relying on a time-of-day comparison at the final second."))
story.append(P("Procedure logic","Subhead"))
for x in ["Reject a NULL month with application error -20001.","If no budget row exists, print a clear no-budget message and return.","Sum expense amounts and subtract refund amounts within the selected calendar month.","Report BUDGET BREACH when net spending exceeds budget; otherwise report WITHIN BUDGET.","Use ADD_MONTHS(TRUNC(p_month,'MM'), 1) as the exclusive upper bound."]:
    story.append(bullet(x, small=True))
story.append(P("Expected demonstration outcomes from the sample calculations","Subhead"))
story.append(styled_table([["Month","Net spending","Budget","Expected status"],["2026-01",money(months['2026-01']["expenses"]-months['2026-01']["refunds"]),money(budgets['2026-01']),"BUDGET BREACH"],["2026-02",money(months['2026-02']["expenses"]-months['2026-02']["refunds"]),money(budgets['2026-02']),"BUDGET BREACH"],["2026-03",money(months['2026-03']["expenses"]-months['2026-03']["refunds"]),money(budgets['2026-03']),"BUDGET BREACH"],["2026-04","INR 0.00","No budget","No budget configured"]],[26*mm,42*mm,35*mm,63*mm],font=6.5,padd=2.2))
story.append(Spacer(1,3*mm))
story.append(P("These are expected values calculated from the CSV and budget seeds, not observed Oracle output. Compile and run the script in SQL Developer with DBMS Output enabled to verify the live procedure.","Callout"))
story.append(PageBreak())

# PAGE 10 - Power BI
story += section("Power BI Dashboard", "10 / Browser-based analytics")
story.append(P("The saved Power BI Web report contains four KPI cards, a category donut, a monthly net-spending line, a budget-versus-actual column chart, category and payment-method slicers, and a transaction detail table. It was reopened and visually checked in reader view. Its URL and verified model details are in `powerbi/dashboard_status.md`. KPI cards abbreviate currency totals to thousands; exact values are reported on page 11 and in the analysis report."))
story.append(P("Core DAX","Subhead"))
dax=[['Measure','Definition'],['Total Expenses','CALCULATE(SUM(expenses_cleaned[amount]),<br/>expenses_cleaned[transaction_type] = "EXPENSE")'],['Total Refunds','CALCULATE(SUM(expenses_cleaned[amount]),<br/>expenses_cleaned[transaction_type] = "REFUND")'],['Net Spending','[Total Expenses] - [Total Refunds]'],['Transaction Count','DISTINCTCOUNT(expenses_cleaned[expense_id])'],['Budget Amount','SUM(monthly_budget[budget_amount])'],['Budget Variance','[Budget Amount] - [Net Spending]']]
story.append(styled_table(dax,[38*mm,128*mm],font=6.8,padd=3))
story.append(P("Model plan","Subhead")); story.append(P("The saved model contains `expenses_cleaned` and `monthly_budget`. A calculated month-start column on the transaction table relates to the unique budget month. The broader Calendar and DimMonth model in `powerbi/data_model.md` is a recommended extension for larger datasets."))
story.append(P("Export status","Subhead")); story.append(Spacer(1,2*mm)); story.append(P("The report is saved in My workspace and was checked in reader view. Power BI showed a PBIX export notice, but no downloaded PBIX or screenshot was confirmed in the project. The local PBIX is therefore pending; see `powerbi/dashboard_status.md` for the retry step.","Callout"))
story.append(PageBreak())

# PAGE 11 - results and charts
story += section("Data Analysis and Results", "11 / Actual sample findings")
story.append(P("All values below are recalculated directly from the 30-row cleaned CSV using Decimal arithmetic. Refunds are subtracted for net spending."))
metrics=[[P(money(expenses),"MetricValue"),P(money(refunds),"MetricValue"),P(money(net),"MetricValue"),P(str(len(rows)),"MetricValue")],[P("Total Expenses","MetricLabel"),P("Total Refunds","MetricLabel"),P("Net Spending","MetricLabel"),P("Transactions","MetricLabel")]]
mt=Table(metrics,colWidths=[CONTENT_W/4]*4,rowHeights=[25,15]); mt.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),PALE),("BOX",(0,0),(-1,-1),.5,GRID),("INNERGRID",(0,0),(-1,-1),.4,GRID),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("TOPPADDING",(0,0),(-1,-1),3),("BOTTOMPADDING",(0,0),(-1,-1),3)])); story.append(mt); story.append(Spacer(1,7))
month_data=[["Month","Expenses","Refunds","Net","Budget","Variance","Status"]]
for m in sorted(months):
    actual=months[m]["expenses"]-months[m]["refunds"]; var=budgets[m]-actual
    month_data.append([m,money(months[m]["expenses"]),money(months[m]["refunds"]),money(actual),money(budgets[m]),money(var),"BREACH" if actual>budgets[m] else "WITHIN"])
story.append(styled_table(month_data,[22*mm,27*mm,25*mm,24*mm,25*mm,24*mm,19*mm],font=6.5,padd=2.6)); story.append(Spacer(1,6))
story.append(CategoryChart(CONTENT_W,178,cats)); story.append(Spacer(1,5))
small_w=(CONTENT_W-12)/2
chart_row=Table([[MonthlyChart(small_w,128,months),BudgetChart(small_w,128,months,budgets)]],colWidths=[small_w,small_w])
chart_row.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),2),("RIGHTPADDING",(0,0),(-1,-1),2),("TOPPADDING",(0,0),(-1,-1),2),("BOTTOMPADDING",(0,0),(-1,-1),2)])); story.append(chart_row)
story.append(P("Findings: February is the highest net-spend month at INR 7,700. Food is the largest net-spend category at INR 6,390. All three months exceed their example budgets; this is a result of the supplied sample and budget values, not a real-world benchmark.","SmallProject"))
story.append(PageBreak())

# PAGE 12 - testing
story += section("Testing and Validation", "12 / Evidence and limits")
story.append(P("Python validation was independently rerun for this report. The cleaner and analysis scripts completed; the automated suite recorded 13 passed and 0 failed. The full test log and pending-system verification steps are in `reports/testing_report.md`."))
py_tests=[["Test","Expected result","Observed result","Status"],
["Valid row","Accept ISO date and numeric amount","Accepted; 2026-01-31 / 10.25","PASS"],
["Missing value","Reject incomplete row","Validation error","PASS"],
["Duplicate ID","Reject repeated numeric ID","Rejected","PASS"],
["1 vs 01 IDs","Treat equivalent IDs as duplicate","Rejected","PASS"],
["Non-numeric ID","Reject A1","Validation error","PASS"],
["Invalid date","Reject DD/MM/YYYY format","Validation error","PASS"],
["Non-numeric amount","Reject text amount","Validation error","PASS"],
["Zero / rounds to zero","Reject 0 and 0.001","Both rejected","PASS"],
["Unknown description","Assign Uncategorised","Category confirmed","PASS"],
["Refund math","100 - 20 = 80 net","80 net","PASS"],
["Month-end","Jan 31, Feb 28, Mar 31 in month","All 3 month buckets","PASS"],
["Budget branches","Breach and within-budget","Both verified","PASS"],
["Dataset totals","30 / 20,963 / 400 / 20,563 INR","Decimal totals match","PASS"],
["Oracle reconciliation","Oracle matches CSV","Not run; no connection","PENDING"],
["PL/SQL procedure","Budget, refund, missing month","Not run against Oracle","PENDING"],
["Power BI report","Measures, visuals and filters work","Saved report and listed visuals observed in reader view","PASS"],
["PBIX export","Genuine local PBIX file exists","Export notice appeared; no file confirmed","PENDING"]]
story.append(styled_table(py_tests,[26*mm,54*mm,73*mm,19*mm],font=6.3,padd=2.2))
story.append(Spacer(1,6)); story.append(P("The 13 automated Python tests passed. Oracle SQL/PLSQL received static review only. Power BI model measures and visuals were observed in the saved report. A local PBIX export was not confirmed.","Callout"))
story.append(PageBreak())

# PAGE 13 - conclusion
story += section("Conclusion and Future Scope", "13 / Summary")
story.append(P("The project supplies an end-to-end academic prototype for cleaning, organizing, and summarizing expense transactions. The tested Python workflow preserves the 30 supplied rows, flags data issues, categorizes descriptions, and calculates refund-aware totals. Oracle SQL and PL/SQL scripts are prepared for relational analysis and monthly budget monitoring. A Power BI Web dashboard and model were saved and checked, with DAX measures documented."))
story.append(P("Achievements","Subhead"))
for x in ["Organized the supplied starter files without replacing the original root datasets.","Added Oracle-aligned transaction ID and amount validation to avoid import mismatches.","Verified gross expenses, refunds, net spending, monthly results, and budget comparisons from the source CSV.","Passed 13 automated Python tests and generated a testing report with clear pending checks.","Prepared the report, execution guide, SQL/PLSQL notes, DAX documentation, and final checklist."]:
    story.append(bullet(x))
story.append(P("Limitations","Subhead"))
story.append(P("The dataset is small and synthetic. Keyword categories may be imperfect. Oracle SQL/PL/SQL was not executed against an Oracle server. The Power BI Web report is saved, but a local PBIX, screenshot, or PDF export was not confirmed."))
story.append(P("Future scope","Subhead"))
story.append(P("Possible extensions include user-maintained category mappings, an Oracle import routine, larger anonymized datasets, stronger date and calendar dimensions, accessible visual themes, configurable budgets, and periodic data refresh after verifying service permissions."))
story.append(P("Conclusion","Subhead")); story.append(P("The completed local project demonstrates data quality, financial aggregation, refund treatment, relational schema design, budget logic, and a saved interactive dashboard, with clear evidence and stated limitations."))
story.append(PageBreak())

# PAGE 14 - references / appendix
story += section("References", "14 / Sources")
refs=[
("Microsoft Learn - Import a CSV into Power BI","https://learn.microsoft.com/en-us/power-bi/connect-data/service-comma-separated-value-files"),
("Microsoft Learn - Edit semantic models in Power BI Service","https://learn.microsoft.com/en-us/power-bi/transform-model/service-edit-data-models"),
("Oracle Database SQL Language Reference - CREATE TABLE","https://docs.oracle.com/en/database/oracle/oracle-database/26/sqlrf/CREATE-TABLE.html"),
("Oracle Database SQL Language Reference - TRUNC(date)","https://docs.oracle.com/en/database/oracle/oracle-database/18/sqlrf/TRUNC-date.html"),
("Oracle Database SQL Language Reference - ADD_MONTHS","https://docs.oracle.com/en/database/oracle/oracle-database/26/sqlrf/ADD_MONTHS.html"),
("Oracle PL/SQL Language Reference - CREATE PROCEDURE","https://docs.oracle.com/en/database/oracle/oracle-database/26/lnpls/CREATE-PROCEDURE-statement.html"),
("Python 3 Library Reference - csv","https://docs.python.org/3/library/csv.html"),
("Python 3 Library Reference - decimal","https://docs.python.org/3/library/decimal.html")]
refdata=[["Reference","Official documentation URL"]]+[[a,f"<link href='{b}' color='#087E8B'>Open official source</link>"] for a,b in refs]
story.append(styled_table(refdata,[62*mm,104*mm],font=6.4,padd=2.7))
story.append(PageBreak())
story += section("Appendix: Execution Guide", "15 / Run the project")
story.append(P("Execution quick start","Subhead")); story.append(P("1. Run `python3 python/clean_expenses.py`.<br/>2. Run `python3 python/expense_analysis.py`.<br/>3. Run `python3 -m unittest discover -s tests -v`.<br/>4. In Oracle SQL Developer, run create_tables.sql, import data/expenses_cleaned.csv using YYYY-MM-DD, then run insert_budget.sql, expense_queries.sql, and budget_procedure.sql.<br/>5. Open the saved Power BI report using the URL in `powerbi/dashboard_status.md`. If a local PBIX is required, retry File → Download this file and verify that it opens in Power BI Desktop."))
story.append(P("Important submission note","Subhead")); story.append(P("Replace the bracketed student, college, and academic-year cover fields before submission. Confirm CCL portal format requirements locally; no official submission template was supplied. The PDF, editable Markdown report, data copies, code copies, and supporting guides are included in `submission/`."))
story.append(P("End of report","SmallProject"))

class OnePageDoc(ProjectDocTemplate):
    pass

doc=OnePageDoc(str(OUT),title="Personal Expense Tracker and Budget Dashboard",author="HCLTech Project 9 Academic Project")
doc.build(story)
print(f"Created {OUT}")
print(f"Pages: 15 expected; transactions={len(rows)} gross={expenses} refunds={refunds} net={net}")
