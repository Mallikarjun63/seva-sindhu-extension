import openpyxl
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.styles import Font, PatternFill, Alignment

# Create new workbook
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Application Data"

# Define columns and their specific dropdown choices
columns = [
    ("Allottee Type", ["Citizen/ನಾಗರಿಕ", "Organization/ಸಂಸ್ಥೆ"]),
    ("Joint Allottee?", ["Single Allottee", "Joint Allottee"]),
    ("Allottee Name", None),
    ("Date of Birth (DD/MM/YYYY)", None),
    ("Gender", ["M", "F", "T"]),
    ("Name As per Lease", None),
    ("Relationship Type", ["Son (ಮಗ)", "Daughter (ಮಗಳು)", "Wife (ಪತ್ನಿ)", "Husband (ಪತಿ)"]),
    ("Parent/Spouse Name", None),
    ("Mobile Number", None),
    ("Email Address", None),
    ("Pin Code", None),
    ("Full Address", None),
    ("Allotment Type", ["Flat (ಫ್ಲಾಟ್)", "Villa (ವಿಲ್ಲಾ)"]),
    ("Apartment Name", [
        "ALUR (Citizen)", "ALUR (Govt)", "KOMMAGHATTA", "DODDABANAHALLI",
        "VALGERAHALLI", "MALAGALA", "GUNJUR", "THIPPASANDRA",
        "HALAGE VADERAHALLI", "NAGARABHAVI", "KONDASPURA PHASE-2",
        "Dr. Puneeth Rajkumar Pride", "KOTHANUR", "KANIMINIKE"
    ]),
    ("Flat Type", ["1 BHK", "2 BHK", "3 BHK", "4 BHK"]),
    ("Apt Phase", None),
    ("Apt Block", None),
    ("Flat No", None),
    ("Floor No", None),
    ("Area Size", None),
    ("Area Unit", ["Sq Mtr", "Sq ft", "Sq Yds"])
]

# Write headers with styling (Blue background, white text)
header_fill = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
header_font = Font(color="FFFFFF", bold=True)

for col_idx, (header, choices) in enumerate(columns, start=1):
    cell = ws.cell(row=1, column=col_idx, value=header)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center")
    # Make columns wide enough
    ws.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = max(20, len(header) + 2)

# Apply Data Validation (Dropdown rules)
for col_idx, (header, choices) in enumerate(columns, start=1):
    if choices:
        col_letter = openpyxl.utils.get_column_letter(col_idx)
        dv = DataValidation(type="list", formula1=f'"{",".join(choices)}"', allow_blank=True)
        dv.error = 'Your entry is not in the list'
        dv.errorTitle = 'Invalid Entry'
        dv.prompt = 'Please select from the list'
        dv.promptTitle = 'Select Option'
        dv.add(f"{col_letter}2:{col_letter}1000")
        ws.add_data_validation(dv)

wb.save("/Users/santu/.gemini/antigravity/scratch/possession-cert-scraper/Seva_Sindhu_Template.xlsx")
print("Successfully generated Seva_Sindhu_Template.xlsx")
