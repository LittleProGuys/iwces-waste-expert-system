# rules_db.py

RULES = [
    {
        "id": "R1",
        "waste_name": "Aluminium Can",
        "category": "Metal",
        "bin": "Orange Bin",
        "status": "Recyclable",
        "condition": "Any",
        "if_text": "Waste is Aluminium_Can",
        "then_text": "empty it, remove food residue, rinse it, and place it in the Orange Bin."
    },
    {
        "id": "R2",
        "waste_name": "Aluminium Sheet",
        "category": "Metal",
        "bin": "Orange Bin",
        "status": "Recyclable",
        "condition": "Any",
        "if_text": "Waste is Aluminium_Sheet",
        "then_text": "clean it and place it in the Orange Bin."
    },
    {
        "id": "R3",
        "waste_name": "Aluminium Tray",
        "category": "Metal",
        "bin": "Orange Bin",
        "status": "Recyclable",
        "condition": "Any",
        "if_text": "Waste is Aluminium_Tray",
        "then_text": "empty it, remove food residue, rinse it, and place it in the Orange Bin."
    },
    {
        "id": "R4",
        "waste_name": "Cigarette Butt",
        "category": "General Waste",
        "bin": "General waste bin",
        "status": "Non-recyclable",
        "condition": "Flammable",
        "if_text": "Waste is Cigarette_Butt AND Flammable",
        "then_text": "bag it securely and place it in the general waste bin."
    },
    {
        "id": "R16",
        "waste_name": "Metal Cap",
        "category": "Metal",
        "bin": "Orange Bin",
        "status": "Recyclable",
        "condition": "Any",
        "if_text": "Waste is Metal_Cap",
        "then_text": "rinse off any residue and place it in the Orange Bin."
    },
    {
        "id": "R29",
        "waste_name": "Plastic Bag",
        "category": "Plastic",
        "bin": "Orange Bin",
        "status": "Recyclable",
        "condition": "Dry",
        "if_text": "Waste is Plastic_Bag AND Dry",
        "then_text": "ensure it is clean and dry, tie it neatly, and place it in the Orange Bin."
    },
    {
        "id": "R30",
        "waste_name": "Plastic Bottle",
        "category": "Plastic",
        "bin": "Orange Bin",
        "status": "Recyclable",
        "condition": "Any",
        "if_text": "Waste is Plastic_Bottle",
        "then_text": "empty liquids, flatten the bottle, and place it in the Orange Bin."
    },
    {
        "id": "R35",
        "waste_name": "Paper Sheet",
        "category": "Paper",
        "bin": "Blue Bin",
        "status": "Recyclable",
        "condition": "Dry",
        "if_text": "Waste is Paper_Sheet AND Dry",
        "then_text": "keep it dry and uncontaminated, then place it in the Blue Bin."
    },
    {
        "id": "R40",
        "waste_name": "Glass Bottle",
        "category": "Glass",
        "bin": "Brown Bin",
        "status": "Recyclable",
        "condition": "Any",
        "if_text": "Waste is Glass_Bottle",
        "then_text": "remove the cap, rinse the interior, and place it in the Brown Bin."
    },
    {
        "id": "R45",
        "waste_name": "Face Mask",
        "category": "General Waste",
        "bin": "General waste bin",
        "status": "Non-recyclable",
        "condition": "Any",
        "if_text": "Waste is Face_Mask",
        "then_text": "fold inward, seal in a small bag, and dispose of in the General waste bin."
    },
    {
        "id": "R50",
        "waste_name": "Smartphone",
        "category": "E-Waste",
        "bin": "DOE-registered collector",
        "status": "Special collection",
        "condition": "Any",
        "if_text": "Waste is Smartphone",
        "then_text": "wipe personal data and drop off at a DOE-registered e-waste collector."
    }
]

INITIAL_HISTORY = [
    {"id": "DEMO-024", "date": "16 Nov 2026 10:30 AM", "customer": "Alex Morgan", "waste": "Aluminium Can", "category": "Metal", "status": "Recyclable", "bin": "Orange Bin", "rule_id": "R1"},
    {"id": "DEMO-023", "date": "15 Nov 2026 10:30 AM", "customer": "Alex Morgan", "waste": "Glass Bottle", "category": "Glass", "status": "Recyclable", "bin": "Brown Bin", "rule_id": "R40"},
    {"id": "DEMO-022", "date": "14 Nov 2026 10:30 AM", "customer": "Alex Morgan", "waste": "Paper Sheet", "category": "Paper", "status": "Recyclable", "bin": "Blue Bin", "rule_id": "R35"},
    {"id": "DEMO-021", "date": "12 Nov 2026 10:30 AM", "customer": "Alex Morgan", "waste": "Face Mask", "category": "General Waste", "status": "Non-recyclable", "bin": "General waste bin", "rule_id": "R45"},
    {"id": "DEMO-020", "date": "10 Nov 2026 10:30 AM", "customer": "Alex Morgan", "waste": "Smartphone", "category": "E-Waste", "status": "Special collection", "bin": "DOE-registered collector", "rule_id": "R50"},
]