from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session
from rules_engine import (
    load_master_rules,
    evaluate_expert_decision,
    get_condition_options,
    add_rule_to_excel,
)

app = Flask(__name__)
app.secret_key = "iwces-expert-system-secret-key"

# Demo user accounts for Customer & System Admin roles
DEMO_USERS = {
    "alex@iwces.my": {
        "password": "customer123",
        "role": "user",
        "name": "Alex Morgan",
        "subtitle": "Customer · Demo profile",
    },
    "admin@iwces.my": {
        "password": "admin123",
        "role": "admin",
        "name": "Dr. Sarah Lim",
        "subtitle": "System Admin · Knowledge Engineer",
    },
}

# Sample initial history records matching the Recycle History prototype
INITIAL_ACTIVITIES = [
    {
        "id": "DEMO-024",
        "date": "16 Nov 2026",
        "time": "10:30 AM",
        "customerName": "Alex Morgan",
        "wasteName": "Aluminium Can",
        "category": "Metal",
        "recommendation": "Orange Bin",
        "status": "Recyclable",
        "ruleId": "R1",
        "condition": "Dry · Clean & separated",
        "advice": "Empty all liquid, rinse lightly, and place into the Orange Bin for metal & plastic recycling.",
    },
    {
        "id": "DEMO-023",
        "date": "15 Nov 2026",
        "time": "10:30 AM",
        "customerName": "Alex Morgan",
        "wasteName": "Glass Bottle",
        "category": "Glass",
        "recommendation": "Brown Bin",
        "status": "Recyclable",
        "ruleId": "R19",
        "condition": "Dry · Clean & separated",
        "advice": "Remove caps/lids, rinse out residue, and place intact glass bottles into the Brown Bin.",
    },
    {
        "id": "DEMO-022",
        "date": "14 Nov 2026",
        "time": "10:30 AM",
        "customerName": "Alex Morgan",
        "wasteName": "Paper Sheet",
        "category": "Paper",
        "recommendation": "Blue Bin",
        "status": "Recyclable",
        "ruleId": "R26",
        "condition": "Dry · Clean & separated",
        "advice": "Keep paper clean, dry, and flat before placing into the Blue Bin.",
    },
    {
        "id": "DEMO-021",
        "date": "12 Nov 2026",
        "time": "10:30 AM",
        "customerName": "Alex Morgan",
        "wasteName": "Face Mask",
        "category": "General Waste",
        "recommendation": "General waste bin",
        "status": "Non-recyclable",
        "ruleId": "R35",
        "condition": "Used · Sealed bag",
        "advice": "Fold inward, tie securely in a small bag, and dispose in the General Waste bin.",
    },
    {
        "id": "DEMO-020",
        "date": "10 Nov 2026",
        "time": "10:30 AM",
        "customerName": "Alex Morgan",
        "wasteName": "Smartphone",
        "category": "E-Waste",
        "recommendation": "DOE-registered collector",
        "status": "Special collection",
        "ruleId": "R44",
        "condition": "Intact · Battery enclosed",
        "advice": "Wipe personal data and drop off at a DOE-registered household e-waste collection point.",
    },
]


def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
    return wrapped


def get_context_base():
    role = session.get("role", "user")
    user = (
        {"name": "Dr. Sarah Lim", "subtitle": "System Admin · Knowledge Engineer"}
        if role == "admin"
        else {"name": "Alex Morgan", "subtitle": "Customer · Demo profile"}
    )
    rules, _ = load_master_rules()
    return {
        "current_role": role,
        "current_user": user,
        "total_rules": len(rules),
        "logged_in": session.get("logged_in", False),
    }


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    error = None
    email = ""

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        account = DEMO_USERS.get(email)

        if account and account["password"] == password:
            session["logged_in"] = True
            session["user_email"] = email
            session["role"] = account["role"]
            return redirect(url_for("dashboard"))
        else:
            error = "Invalid email or password. Try one of the demo accounts on the left."

    return render_template("login.html", error=error, email=email)


@app.route("/logout")
def logout():
    session.pop("logged_in", None)
    session.pop("user_email", None)
    session.pop("role", None)
    return redirect(url_for("login"))


@app.route("/")
@app.route("/intro")
def intro():
    return render_template("intro.html", **get_context_base())


@app.route("/dashboard")
@login_required
def dashboard():
    activities = session.get("activities", INITIAL_ACTIVITIES)
    recyclable_count = sum(1 for a in activities if a["status"] == "Recyclable")
    non_recyclable_count = sum(1 for a in activities if a["status"] == "Non-recyclable")
    total_count = len(activities)

    summary_cards = [
        {"title": "Total Recycle Activities This Month", "value": str(total_count), "description": "November 2026"},
        {"title": "Total Recyclable Waste", "value": str(recyclable_count + 15), "description": "Prepared for a second life"},
        {"title": "Total Non-Recyclable Waste", "value": str(non_recyclable_count + 5), "description": "Responsible disposal"},
        {"title": "Total Waste Activities", "value": str(total_count + 19), "description": "Across all time"},
    ]

    classifications = [
        {"name": "Orange Bin (Metal/Plastic)", "count": 9, "barWidth": "w-[211px]", "color": "bg-[#d58b43]"},
        {"name": "General Waste", "count": 4, "barWidth": "w-[94px]", "color": "bg-[#a4aea7]"},
        {"name": "Blue Bin (Paper)", "count": 6, "barWidth": "w-[141px]", "color": "bg-[#4f94c0]"},
        {"name": "E-Waste", "count": 2, "barWidth": "w-[47px]", "color": "bg-[#54a25a]"},
        {"name": "Brown Bin (Glass)", "count": 3, "barWidth": "w-[70px]", "color": "bg-[#9e7859]"},
    ]

    return render_template(
        "dashboard.html",
        **get_context_base(),
        summary_cards=summary_cards,
        activities=activities[:5],
        classifications=classifications,
    )


@app.route("/new-activity", methods=["GET", "POST"])
@login_required
def new_activity():
    _, category_map = load_master_rules()
    default_cat = "Metal" if "Metal" in category_map else list(category_map.keys())[0]
    default_type = category_map[default_cat][0]
    condition_options = get_condition_options(default_cat, default_type)

    step = 1
    matched_rule = None
    form_data = {
        "customer_name": get_context_base()["current_user"]["name"],
        "activity_date": datetime.now().strftime("%d %B %Y"),
        "waste_category": default_cat,
        "waste_type": default_type,
        "waste_quantity": "1",
        "waste_condition": condition_options[0],
        "description": "",
        "is_clean": "yes",
        "is_separated": "yes",
    }

    if request.method == "POST":
        action = request.form.get("action", "to_step_2")
        for key in form_data:
            if key in request.form:
                form_data[key] = request.form[key]

        # Recompute tailored condition list based on chosen category & waste type
        condition_options = get_condition_options(
            form_data["waste_category"],
            form_data["waste_type"],
        )
        if form_data["waste_condition"] not in condition_options:
            form_data["waste_condition"] = condition_options[0]

        if action == "back_to_1":
            step = 1
        elif action == "to_step_2":
            step = 2
            matched_rule = evaluate_expert_decision(
                waste_type=form_data["waste_type"],
                waste_condition=form_data["waste_condition"],
                is_clean=form_data["is_clean"],
            )
        elif action == "to_step_3":
            step = 3
            matched_rule = evaluate_expert_decision(
                waste_type=form_data["waste_type"],
                waste_condition=form_data["waste_condition"],
                is_clean=form_data["is_clean"],
            )
        elif action == "save_activity":
            matched_rule = evaluate_expert_decision(
                waste_type=form_data["waste_type"],
                waste_condition=form_data["waste_condition"],
                is_clean=form_data["is_clean"],
            )
            activities = session.get("activities", list(INITIAL_ACTIVITIES))
            next_num = 20 + len(activities)
            activities.insert(
                0,
                {
                    "id": f"DEMO-{next_num:03d}",
                    "date": datetime.now().strftime("%d %b %Y"),
                    "time": datetime.now().strftime("%I:%M %p"),
                    "customerName": form_data["customer_name"],
                    "wasteName": form_data["waste_type"],
                    "category": form_data["waste_category"],
                    "recommendation": matched_rule["bin"],
                    "status": matched_rule["status"],
                    "ruleId": matched_rule["rule_id"],
                    "condition": f"{form_data['waste_condition']} · {'Clean' if form_data['is_clean'] == 'yes' else 'Contaminated'}",
                    "advice": matched_rule["advice"],
                },
            )
            session["activities"] = activities
            return redirect(url_for("history"))

    return render_template(
        "new_activity.html",
        **get_context_base(),
        step=step,
        form_data=form_data,
        category_map=category_map,
        condition_options=condition_options,
        matched_rule=matched_rule,
    )


@app.route("/catalogue")
@login_required
def catalogue():
    rules, _ = load_master_rules()
    return render_template("waste_catalogue.html", **get_context_base(), rules=rules)


@app.route("/history")
@login_required
def history():
    activities = session.get("activities", INITIAL_ACTIVITIES)
    return render_template("history.html", **get_context_base(), activities=activities)


@app.route("/knowledge-base")
@login_required
def knowledge_base():
    if session.get("role", "user") != "admin":
        return redirect(url_for("dashboard"))
    rules, _ = load_master_rules()
    return render_template(
        "knowledge_base.html",
        **get_context_base(),
        rules=rules,
        added_rule=request.args.get("added", ""),
        rule_error=request.args.get("error", ""),
    )


@app.route("/knowledge-base/add", methods=["POST"])
@login_required
def add_rule():
    if session.get("role", "user") != "admin":
        return redirect(url_for("dashboard"))

    waste_name = request.form.get("waste_name", "").strip()
    waste_category = request.form.get("waste_category", "Recyclable").strip()
    bin_type = request.form.get("bin_type", "Orange Bin").strip()
    handling_instruction = request.form.get("handling_instruction", "").strip()
    guideline_source = request.form.get("guideline_source", "JPSPN").strip()
    source_url = request.form.get("source_url", "").strip()
    flammable = request.form.get("flammable", "No").strip()

    if not waste_name or not handling_instruction:
        return redirect(url_for("knowledge_base", error="Waste name and handling instruction are required."))

    try:
        result = add_rule_to_excel(
            waste_name=waste_name,
            waste_category=waste_category,
            bin_type=bin_type,
            handling_instruction=handling_instruction,
            guideline_source=guideline_source,
            source_url=source_url,
            flammable=flammable,
        )
        return redirect(url_for("knowledge_base", added=f"{result['rule_id']} ({result['waste_type']})"))
    except PermissionError:
        return redirect(
            url_for("knowledge_base", error="Cannot save to master_class.xlsx. Please close it in Excel and try again.")
        )
    except Exception as exc:
        return redirect(url_for("knowledge_base", error=str(exc)))


if __name__ == "__main__":
    app.run(debug=True)