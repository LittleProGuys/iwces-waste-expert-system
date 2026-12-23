from functools import lru_cache
import glob
import os
import openpyxl

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(BASE_DIR)

CATEGORY_MAP_CLEAN = {
    "Metal": "Metal",
    "Plastic": "Plastic",
    "Paper": "Paper",
    "Glass": "Glass",
    "E-Waste": "E-Waste",
    "General": "General Waste",
    "General Waste": "General Waste",
}

# Dynamic physical condition options mapped by waste category
CONDITION_OPTIONS_BY_CATEGORY = {
    "Metal": [
        "Dry & Clean (Empty)",
        "Rinsed & Slightly Dented",
        "Crushed / Flattened",
        "Soiled / Food or Drink Residue",
        "Rusted / Heavily Corroded",
    ],
    "Plastic": [
        "Dry & Clean (Empty)",
        "Rinsed & Label Attached",
        "Compressed / Flattened",
        "Soiled / Oily or Food Residue",
        "Wet / Contains Leftover Liquid",
    ],
    "Paper": [
        "Dry & Clean",
        "Flat / Folded Neatly",
        "Torn / Crumpled (Still Dry)",
        "Wet / Damp",
        "Greasy / Oil-Stained / Food Residue",
    ],
    "Glass": [
        "Intact, Dry & Rinsed",
        "Intact (Caps / Lids Removed)",
        "Soiled / Contains Food Residue",
        "Cracked / Chipped",
        "Broken / Shattered",
    ],
    "E-Waste": [
        "Intact & Dry (Working / Non-Working)",
        "Screen Cracked (Battery Enclosed)",
        "Dismantled / Exposed Wiring",
        "Swollen / Leaking Battery",
        "Water-Damaged / Burnt",
    ],
    "General Waste": [
        "Dry & Sealed in Bag",
        "Used / Disposable Item",
        "Wet / Damp",
        "Soiled / Contaminated",
        "Sharp / Needs Wrapping",
    ],
}


def get_condition_options(waste_category: str, waste_type: str = "") -> list:
    """Returns tailored physical condition choices for the selected waste category/type."""
    cat = (waste_category or "").strip()
    wtype_lower = (waste_type or "").lower()

    if "battery" in wtype_lower or "smartphone" in wtype_lower or "charger" in wtype_lower:
        return CONDITION_OPTIONS_BY_CATEGORY["E-Waste"]
    if "pizza" in wtype_lower:
        return [
            "Clean & Grease-Free",
            "Top Lid Clean, Bottom Greasy",
            "Greasy / Oil-Stained / Food Residue",
            "Wet / Soggy",
        ]
    if "mask" in wtype_lower:
        return [
            "Used & Folded in Sealed Bag",
            "Used (Unbagged)",
            "Unused / Clean",
            "Wet / Contaminated",
        ]

    return CONDITION_OPTIONS_BY_CATEGORY.get(cat, CONDITION_OPTIONS_BY_CATEGORY["General Waste"])


def find_excel_path() -> str:
    """Automatically locates master_class.xlsx (or any .xlsx file) across project folders."""
    candidates = [
        os.path.join(BASE_DIR, "master_class.xlsx"),
        os.path.join(BASE_DIR, "data", "master_class.xlsx"),
        os.path.join(PARENT_DIR, "master_class.xlsx"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path

    for folder in (BASE_DIR, os.path.join(BASE_DIR, "data"), PARENT_DIR):
        for path in glob.glob(os.path.join(folder, "*.xlsx")):
            if not os.path.basename(path).startswith("~$"):
                return path

    raise FileNotFoundError(
        "Could not find 'master_class.xlsx'. Checked:\n" + "\n".join(f" - {p}" for p in candidates)
    )


def infer_material_category(raw_class: str, bin_type: str, waste_category: str) -> str:
    lower_name = raw_class.lower()
    lower_cat = (waste_category or "").strip().lower()
    lower_bin = (bin_type or "").strip().lower()

    if (
        lower_cat in ("e-waste", "ewaste", "special collection")
        or "doe" in lower_bin
        or "battery" in lower_name
        or "charger" in lower_name
        or "smartphone" in lower_name
        or "power_bank" in lower_name
    ):
        return "E-Waste"
    if "aluminium" in lower_name or "metal" in lower_name:
        return "Metal"
    if "glass" in lower_name:
        return "Glass"
    if "plastic" in lower_name or "tetra_pak" in lower_name or "condiment" in lower_name:
        return "Plastic"
    if (
        "paper" in lower_name
        or "cigarette_pack" in lower_name
        or "pizza_box" in lower_name
        or "receipt" in lower_name
        or "ticket" in lower_name
    ):
        return "Paper"
    if "orange bin" in lower_bin:
        return "Plastic"
    if "blue bin" in lower_bin:
        return "Paper"
    if "brown bin" in lower_bin:
        return "Glass"
    return "General Waste"


def get_source_reference(raw_source: str, waste_category: str, custom_url: str = "") -> dict:
    """Maps Guideline_Source to official Malaysian government portals (JPSPN or DOE)."""
    source_text = (raw_source or "").strip()
    source_upper = source_text.upper()

    if "DOE" in source_upper or waste_category == "E-Waste":
        return {
            "source_label": "Department of Environment (DOE Malaysia)",
            "source_short": "DOE Malaysia",
            "source_code": source_text or "DOE Household E-Waste Guidelines",
            "source_url": custom_url.strip() if custom_url.strip() else "https://ewaste.doe.gov.my/",
        }

    return {
        "source_label": "National Solid Waste Management Department (JPSPN)",
        "source_short": "JPSPN (KPKT)",
        "source_code": source_text or "JPSPN (SAS)",
        "source_url": custom_url.strip() if custom_url.strip() else "https://jpspn.kpkt.gov.my/",
    }


def get_drop_off_location(waste_category: str, status: str, bin_type: str) -> dict:
    """Returns recommended Malaysian disposal / drop-off locations based on classification."""
    if waste_category == "E-Waste" or status in ("Special collection", "E-Waste"):
        return {
            "title": "DOE-Registered Household E-Waste Collection Centre",
            "description": (
                "Do not place e-waste in household bins. Drop it off at a licensed collector "
                "or participating mall/agency collection point registered under DOE Malaysia."
            ),
            "examples": "Licensed e-waste centres, recovery facilities & authorised drop-off kiosks",
            "locator_label": "View DOE Collector List ↗",
            "locator_url": "https://ewaste.doe.gov.my/about/list-of-collectors/",
            "maps_url": "https://www.google.com/maps/search/e-waste+drop+off+near+me+Malaysia",
        }

    if status in ("Non-recyclable", "Residual") or "General" in bin_type:
        return {
            "title": "Household General Waste Bin (Residual Waste)",
            "description": (
                "Bag the item securely and dispose of it in your standard residual waste bin "
                "for scheduled local council / concessionaire collection."
            ),
            "examples": "Home rubbish bin, apartment refuse room, or designated communal bin",
            "locator_label": "Alam Flora Services ↗",
            "locator_url": "https://alamflora.com.my/",
            "maps_url": "https://www.google.com/maps/search/waste+disposal+site+near+me",
        }

    if "Orange Bin" in bin_type or waste_category in ("Metal", "Plastic"):
        return {
            "title": "Orange Recycling Bin / Buy-Back Centre",
            "description": (
                "Place clean, empty items into an Orange Recycling Bin, leave them beside your bin "
                "on weekly recycling collection day, or drop them off at a local Buy-Back Centre."
            ),
            "examples": "Alam Flora Buy-Back Centres (e.g., Jalan San Peng, KL & Precinct 9, Putrajaya)",
            "locator_label": "Alam Flora Buy-Back Centre ↗",
            "locator_url": "https://alamflora.com.my/index.php/bbc/",
            "maps_url": "https://www.google.com/maps/search/recycling+centre+buy+back+near+me+Malaysia",
        }

    if "Blue Bin" in bin_type or waste_category == "Paper":
        return {
            "title": "Blue Recycling Bin / Paper Drop-Off Centre",
            "description": (
                "Keep paper completely dry and flat, then place it into a Blue Recycling Bin "
                "or bring bundled paper to a community recycling kiosk or Buy-Back Centre."
            ),
            "examples": "Blue Recycling Bin, community recycling kiosks, Alam Flora Buy-Back Centres",
            "locator_label": "Alam Flora Buy-Back Centre ↗",
            "locator_url": "https://alamflora.com.my/index.php/bbc/",
            "maps_url": "https://www.google.com/maps/search/paper+recycling+drop+off+near+me+Malaysia",
        }

    if "Brown Bin" in bin_type or waste_category == "Glass":
        return {
            "title": "Brown Recycling Bin / Community Recycling Centre",
            "description": (
                "Place intact, rinsed glass bottles and jars (caps removed) into a Brown Recycling Bin "
                "or hand them over at a nearby community recycling centre."
            ),
            "examples": "Brown Recycling Bin, neighbourhood 3R centres, Alam Flora Buy-Back Centres",
            "locator_label": "Alam Flora Buy-Back Centre ↗",
            "locator_url": "https://alamflora.com.my/index.php/bbc/",
            "maps_url": "https://www.google.com/maps/search/glass+recycling+centre+near+me+Malaysia",
        }

    return {
        "title": "Nearest 3R Recycling Centre",
        "description": "Drop off clean, sorted recyclables at your nearest designated 3R collection point.",
        "examples": "Community recycling bins & local Buy-Back Centres",
        "locator_label": "Alam Flora Portal ↗",
        "locator_url": "https://alamflora.com.my/",
        "maps_url": "https://www.google.com/maps/search/recycling+centre+near+me+Malaysia",
    }


@lru_cache(maxsize=1)
def load_master_rules():
    """Loads and caches the Class_Master sheet from master_class.xlsx in memory."""
    excel_file = find_excel_path()
    wb = openpyxl.load_workbook(excel_file, data_only=True)
    ws = wb["Class_Master"] if "Class_Master" in wb.sheetnames else wb.active

    headers = [str(cell.value).strip() if cell.value is not None else "" for cell in ws[1]]
    rules = []
    category_map = {}

    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=1):
        if not any(row):
            continue
        row_dict = dict(zip(headers, row))

        raw_class = str(row_dict.get("Class", "")).strip()
        if not raw_class:
            continue

        class_idx = row_dict.get("Class_index")
        rule_num = int(class_idx) + 1 if isinstance(class_idx, (int, float)) else row_idx
        rule_id = f"R{rule_num}"

        display_name = raw_class.replace("_", " ")
        waste_category = str(row_dict.get("Waste_Category", "Residual")).strip()
        bin_type = str(row_dict.get("Bin_Type_MY", "Green/Black Bin (General)")).strip()
        advice = str(row_dict.get("Handling_Instruction", "")).strip()
        raw_source = str(row_dict.get("Guideline_Source", "JPSPN (SAS)")).strip()
        custom_url = str(row_dict.get("Source_URL", "") or "").strip()
        flammable_val = str(row_dict.get("Flammable", "No")).strip().lower()
        is_flammable = flammable_val in ("yes", "true", "1", "y")

        material_cat = infer_material_category(raw_class, bin_type, waste_category)
        source_ref = get_source_reference(raw_source, waste_category, custom_url)

        rule_obj = {
            "rule_id": rule_id,
            "raw_class": raw_class,
            "waste_type": display_name,
            "category": material_cat,
            "waste_category": waste_category,
            "status": waste_category,
            "bin": bin_type,
            "advice": advice,
            "flammable": is_flammable,
            "source": source_ref["source_code"],
            "source_label": source_ref["source_label"],
            "source_short": source_ref["source_short"],
            "source_url": source_ref["source_url"],
        }
        rules.append(rule_obj)
        category_map.setdefault(material_cat, []).append(display_name)

    wb.close()
    return rules, category_map


def add_rule_to_excel(
    waste_name: str,
    waste_category: str,
    bin_type: str,
    handling_instruction: str,
    guideline_source: str = "JPSPN (SAS)",
    source_url: str = "",
    flammable: str = "No",
) -> dict:
    """Appends a new rule row to the Class_Master tab in master_class.xlsx and clears cache."""
    excel_file = find_excel_path()
    wb = openpyxl.load_workbook(excel_file)
    ws = wb["Class_Master"] if "Class_Master" in wb.sheetnames else wb.active

    headers = [str(cell.value).strip() if cell.value is not None else "" for cell in ws[1]]
    header_map = {name: idx for idx, name in enumerate(headers) if name}

    # Determine next Class_index from existing rows
    max_idx = -1
    class_idx_col = header_map.get("Class_index")
    for row in ws.iter_rows(min_row=2, values_only=True):
        if class_idx_col is not None and class_idx_col < len(row):
            val = row[class_idx_col]
            if isinstance(val, (int, float)) and int(val) > max_idx:
                max_idx = int(val)
    next_index = max_idx + 1 if max_idx >= 0 else ws.max_row - 1

    # Convert display name to Excel class format (e.g., "Power Bank" -> "POWER BANK")
    raw_class = waste_name.strip().upper()

    # Prevent duplicate waste names (ignoring underscores/spaces & case)
    class_col = header_map.get("Class")
    normalized_new = raw_class.replace("_", " ").lower()
    if class_col is not None:
        for row in ws.iter_rows(min_row=2, values_only=True):
            if class_col < len(row):
                existing = str(row[class_col] or "").strip().replace("_", " ").lower()
                if existing == normalized_new:
                    wb.close()
                    raise ValueError(f"A rule for '{waste_name.strip()}' already exists in Class_Master.")

    # Build row matching existing Excel headers
    new_row = [""] * len(headers)
    values = {
        "Class_index": next_index,
        "Class": raw_class,
        "Waste_Category": waste_category.strip(),
        "Bin_Type_MY": bin_type.strip(),
        "Handling_Instruction": handling_instruction.strip(),
        "Guideline_Source": guideline_source.strip() or "JPSPN (SAS)",
        "Source_URL": source_url.strip(),
        "Flammable": "Yes" if flammable.strip().lower() in ("yes", "true", "1", "y") else "No",
    }
    for col_name, col_val in values.items():
        if col_name in header_map:
            new_row[header_map[col_name]] = col_val

    ws.append(new_row)
    wb.save(excel_file)
    wb.close()

    # Clear @lru_cache so the new rule appears immediately across all pages
    load_master_rules.cache_clear()

    return {
        "rule_id": f"R{next_index + 1}",
        "waste_type": waste_name.strip(),
    }


def evaluate_expert_decision(waste_type: str, waste_condition: str = "Dry", is_clean: str = "yes") -> dict:
    rules, _ = load_master_rules()
    matched = next(
        (r for r in rules if r["waste_type"].lower() == waste_type.strip().lower()),
        rules[0],
    ).copy()

    cond_lower = (waste_condition or "").lower()
    contaminated_keywords = (
        "soiled",
        "contaminated",
        "greasy",
        "oil-stained",
        "oily",
        "wet",
        "damp",
        "soggy",
        "food residue",
        "leftover liquid",
        "rusted",
        "corroded",
    )
    is_contaminated_condition = any(k in cond_lower for k in contaminated_keywords)

    # Expert system follow-up condition check (contamination overrides recyclability)
    if matched["status"] == "Recyclable" and (is_clean == "no" or is_contaminated_condition):
        jpspn_ref = get_source_reference("JPSPN (SAS)", "Residual")
        matched["original_bin"] = matched["bin"]
        matched["status"] = "Non-recyclable"
        matched["bin"] = "Green/Black Bin (General)"
        matched["override_note"] = (
            f"Contamination rule triggered: Because the {matched['waste_type']} is marked as "
            f"'{waste_condition}', it cannot enter the {matched['original_bin']} and must be disposed of in General Waste."
        )
        matched["advice"] = (
            "Bag the soiled item securely and place it in the General Waste bin to prevent contaminating clean recyclables."
        )
        matched["source"] = jpspn_ref["source_code"]
        matched["source_label"] = jpspn_ref["source_label"]
        matched["source_short"] = jpspn_ref["source_short"]
        matched["source_url"] = jpspn_ref["source_url"]
    elif matched["status"] == "Recyclable" and ("broken" in cond_lower or "shattered" in cond_lower):
        matched["override_note"] = (
            "Safety rule triggered: Broken/shattered glass should be wrapped carefully before disposal to prevent injury."
        )
        matched["advice"] = (
            "Wrap broken glass tightly in thick newspaper or cardboard, label it 'Broken Glass', and dispose safely according to local collection rules."
        )
    elif matched["waste_category"] == "E-Waste" and ("swollen" in cond_lower or "leaking" in cond_lower or "burnt" in cond_lower):
        matched["override_note"] = (
            "Hazard rule triggered: Swollen, leaking, or burnt batteries pose a fire and chemical risk."
        )
        matched["advice"] = (
            "Store in a cool, non-flammable container away from heat. Do NOT crush or bin it — hand it directly to a DOE-registered e-waste collector."
        )
    else:
        matched["override_note"] = ""

    matched["drop_off"] = get_drop_off_location(
        waste_category=matched["category"],
        status=matched["status"],
        bin_type=matched["bin"],
    )

    return matched