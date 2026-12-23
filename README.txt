========================================================================

I-WCES: INTELLIGENT WASTE CLASSIFICATION EXPERT SYSTEM (ISP543 PROTOTYPE)

========================================================================



1. PROJECT FOLDER STRUCTURE

------------------------------------------------------------------------

Ensure all files are organized inside the `iwces_flask` folder as follows:



iwces_flask/

├── app.py                  # Main Flask web server & session state

├── rules_engine.py         # Excel rule loader (@lru_cache) & IF-THEN engine

├── master_class.xlsx       # 50-class Malaysian waste knowledge base

├── README.txt              # Setup and demonstration instructions

└── templates/

    ├── base.html           # Shared sidebar navigation & header layout

    ├── dashboard.html      # Overview metrics & disposal breakdown

    ├── new_activity.html   # 3-step waste classification wizard

    ├── waste_catalogue.html# Searchable 50-item waste directory

    ├── history.html        # Session-persisted recycle activity log

    └── knowledge_base.html # Admin view of all 50 IF-THEN rules





2. PREREQUISITES & INSTALLATION

------------------------------------------------------------------------

- Python 3.9 or higher installed on your system.

- Internet connection (for loading Tailwind CSS CDN and Google Fonts).



Open Command Prompt / Terminal inside the `iwces_flask` directory and run:



    pip install flask openpyxl





3. HOW TO START THE WEBSITE

------------------------------------------------------------------------

1. In the terminal inside `iwces_flask`, start the Flask server:



    python app.py



2. Open your web browser (Chrome, Edge, or Firefox) and go to:



    http://127.0.0.1:5000





4. RECOMMENDED DEMO WALKTHROUGH (FOR EVALUATION)

------------------------------------------------------------------------

A. Dashboard (`/dashboard`)

   - View monthly recycling summary cards, bin distribution chart, and

     recent activity logs.



B. New Recycle Activity (`/new-activity`)

   - Step 1: Select a Waste Category (e.g., Metal or E-Waste) and Waste

             Type (e.g., Aluminium Can or Smartphone).

   - Step 2: Answer follow-up cleanliness/condition questions.

             * Try selecting "No, soiled / contaminated" on a recyclable

               item to demonstrate the IF-THEN contamination override rule.

             * Click the official JPSPN or DOE Malaysia guideline link

               to verify regulatory traceability.

   - Step 3: Review the matched Rule ID, handling instructions, and

             authoritative source link, then click "Save to Recycle History".



C. Recycle History (`/history`)

   - Confirm that the newly saved activity appears at the top of the table

     (e.g., DEMO-025) and click "View Details" to inspect its IF-THEN trace.



D. Waste Catalogue (`/catalogue`)

   - Search and filter all 50 waste classes by Malaysian disposal bin.



E. Knowledge Base (`/knowledge-base` - Admin View)

   - Switch profile to "Dr. Sarah Lim (System Admin)" in the bottom-left

     sidebar to unlock and inspect all 50 IF-THEN rules loaded from Excel.





5. TROUBLESHOOTING

------------------------------------------------------------------------

- FileNotFoundError for `master_class.xlsx`:

  Make sure `master_class.xlsx` is closed in Microsoft Excel and placed

  directly inside the `iwces_flask/` folder.

- Updating Rules in Excel:

  Because rules are cached in memory for fast performance, restart the

  Flask server (`Ctrl + C`, then `python app.py`) after editing Excel.

========================================================================