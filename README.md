POLICYPULSE
AI-POWERED POLICY CHANGE & IMPACT INTELLIGENCE
================================================

OVERVIEW
--------
PolicyPulse is an AI-powered policy comparison and impact intelligence
prototype. It compares two versions of a policy document, identifies
added, deleted and modified clauses, explains the significance of detected
changes, and helps users understand which stakeholder groups may be affected.

Unlike a basic text-diff tool, PolicyPulse aims to connect:
    CHANGE  ->  POTENTIAL IMPACT  ->  STAKEHOLDER  ->  ACTION

The system is designed as a decision-support tool. Its findings and
recommendations should be reviewed by an appropriate human before being
used to make legal, institutional or operational decisions.


KEY FEATURES
------------
1. Policy document upload
   Upload previous and revised policy documents for comparison.

2. PDF text extraction
   Extract document text and retain page references where available.

3. Clause segmentation
   Organize extracted text into smaller, comparable policy sections or
   clauses.

4. Hybrid change detection
   Use text similarity and semantic matching to identify corresponding
   clauses, including clauses whose wording has changed.

5. Change classification
   Identify clauses as added, deleted, modified or unchanged, according
   to the comparison results.

6. Impact categorization
   Classify potential implications such as eligibility, deadlines,
   financial obligations, responsibilities, procedures and compliance.

7. Evidence-backed comparison
   Display the previous and revised clause text so users can inspect the
   evidence behind a detected change.

8. Stakeholder mapping
   Connect policy changes to stakeholder groups that may be affected.

9. "AM I AFFECTED?" Personal Impact Checker
   Let users select a role, such as Student, Faculty Member, Department
   Head or Administrator, and view role-relevant changes and suggested
   next steps.

10. Policy Impact Graph
    Visualize relationships between policy changes, impact categories,
    stakeholders and recommendations.

11. AI-generated explanations
    Generate readable explanations and suggested actions using the
    available policy evidence.

12. Review and reporting
    Support review of detected changes and present comparison and impact
    information in a consolidated report.


TECHNOLOGY STACK
----------------
The project is designed around the following technologies:

- Python: core application and processing logic
- Streamlit: user interface
- PyMuPDF: PDF text extraction
- RapidFuzz: text similarity and fuzzy matching
- Sentence Transformers: semantic similarity
- Gemini API (Google GenAI): AI-assisted explanations
- SQLite: local data storage
- NetworkX / PyVis: stakeholder and impact graph
- Plotly: charts and visual analytics
- Pandas: data handling
- Pytest: automated testing


PROJECT STRUCTURE
-----------------
A suggested modular project structure:

policypulse/
|
|-- app.py
|-- config/
|   |-- settings.py
|
|-- modules/
|   |-- pdf_processor.py
|   |-- clause_segmenter.py
|   |-- text_matcher.py
|   |-- semantic_matcher.py
|   |-- change_detector.py
|   |-- impact_engine.py
|   |-- stakeholder_mapper.py
|   |-- ai_explainer.py
|   |-- report_generator.py
|
|-- database/
|   |-- db.py
|   |-- models.py
|
|-- services/
|   |-- document_service.py
|   |-- comparison_service.py
|   |-- impact_service.py
|
|-- ui/
|   |-- dashboard.py
|   |-- comparison.py
|   |-- impact_view.py
|   |-- personal_checker.py
|
|-- tests/
|   |-- test_pdf.py
|   |-- test_matching.py
|   |-- test_changes.py
|   |-- test_impact.py
|
|-- sample_data/
|-- requirements.txt
|-- .env.example
|-- .gitignore
|-- README.txt


GETTING STARTED
---------------
Prerequisites:
- Python 3.12 (or a compatible version supported by the dependencies)
- pip
- Git
- A Google Gemini API key if AI-generated explanations are enabled

1. Clone the repository:

   git clone https://policypulse-sntqsb5rbekkmwhewyybkb.streamlit.app/

   
   cd PolicyPulse

3. Create a virtual environment:

   Windows:
   python -m venv venv
   .\venv\Scripts\Activate.ps1

   macOS / Linux:
   python3 -m venv venv
   source venv/bin/activate

4. Install dependencies:

   pip install --upgrade pip
   pip install -r requirements.txt

   If a requirements.txt file is not present, install the packages used
   by your implementation, for example:

   pip install streamlit pandas pymupdf rapidfuzz
   pip install sentence-transformers networkx pyvis plotly
   pip install python-dotenv google-genai pytest

5. Configure environment variables:

   Create a .env file in the project root and add the variables required
   by your implementation. For example:

   GEMINI_API_KEY=your_gemini_api_key

   Do not commit the .env file or expose API keys in source code.

6. Start the application:

   streamlit run app.py

7. Open the local URL displayed in the terminal by Streamlit.


HOW THE SYSTEM WORKS
--------------------
1. The user uploads an older policy document and a revised policy document.
2. The PDF processor extracts text and page information.
3. The clause segmenter divides the extracted content into comparable
   sections or clauses.
4. The comparison engine uses text and semantic similarity to identify
   corresponding clauses.
5. The change detector classifies additions, deletions and modifications.
6. The impact engine assigns potential impact categories and evaluates
   which stakeholder groups may be relevant.
7. The AI explanation component generates readable explanations grounded
   in the available clause evidence.
8. The Personal Impact Checker filters and explains relevant changes for
   the selected user role.
9. The graph and dashboard present relationships, evidence and suggested
   actions.
10. Users inspect and review the results before relying on them.


DATABASE CONCEPT
----------------
The local database is organized around these main entities:

- Documents: uploaded policy files and version metadata
- Clauses: extracted text, section information and page references
- Changes: matched clauses, change type, confidence and review status
- Impacts: impact category, severity and explanation
- Stakeholders: groups potentially affected by a policy change
- Impact-Stakeholder links: relationships between impacts and groups
- Recommendations: suggested actions associated with an impact

Added clauses may not have an old clause reference. Deleted clauses may
not have a new clause reference. These cases should be represented with
nullable clause references rather than fabricated matches.


TESTING
-------
Run automated tests, if the test suite is configured:

    pytest

Recommended manual checks:
- Upload valid PDF documents.
- Try an invalid or corrupted file.
- Compare identical policy versions.
- Verify an added clause.
- Verify a deleted clause.
- Verify a numerical modification, such as 75% changing to 80%.
- Verify a semantic rewrite where the wording changes but the meaning
  remains similar.
- Check ambiguous matches and low-confidence results.
- Confirm that page references point to the correct source pages.
- Compare the Personal Impact Checker output for different roles.
- Verify graceful behavior when the AI API is unavailable.
- Review whether generated explanations are supported by source clauses.

For evaluation, compare system output against a manually labelled set of
expected changes. Precision, recall and F1-score can be used to evaluate
change detection. Evaluate impact classification separately from clause
matching.


SECURITY AND PRIVACY
--------------------
- Keep API keys in environment variables, never in source code.
- Do not commit .env files, private policy documents or local databases
  containing sensitive information.
- Treat uploaded files as untrusted input.
- Validate file type and file size before processing.
- Avoid sending confidential policy content to external AI services
  unless the user is authorized and has agreed to that processing.
- Store only the information needed by the prototype.
- Use appropriate access controls before deploying the application for
  real organizational use.


LIMITATIONS
-----------
- PDF extraction quality depends on document structure and formatting.
- Scanned PDFs may require OCR before text extraction can work.
- Semantic similarity does not prove that two clauses have identical
  legal or operational meaning.
- A detected textual change does not automatically establish its real
  world impact.
- Stakeholder relationships and severity may be inferred and can require
  human confirmation.
- AI-generated explanations may be incomplete or incorrect.
- PolicyPulse is a prototype and is not a substitute for legal advice,
  compliance review or institutional approval.


FUTURE IMPROVEMENTS
-------------------
- OCR support for scanned policy documents
- Support for DOCX and additional document formats
- Multi-version policy history and change timelines
- Configurable impact categories and stakeholder templates
- Advanced reviewer workflows and audit logs
- Role-based access control and secure document storage
- More comprehensive evaluation datasets
- Deployment with production-grade authentication and monitoring


CONTRIBUTION
------------
Contributions and improvements are welcome.

Suggested contribution workflow:
1. Create a feature branch.
2. Make a focused change.
3. Add or update tests.
4. Run the test suite.
5. Submit a pull request describing the change.


TEAM
----
Project: PolicyPulse
Category: AI-powered policy change detection and impact analysis
Built as: Hackathon prototype


Repository:
- https://policypulse-sntqsb5rbekkmwhewyybkb.streamlit.app/

Demo:
- https://github.com/potnururahul477-cpu/policypulse.git


DISCLAIMER
----------
PolicyPulse provides automated analysis to assist users in understanding
policy revisions. All detected changes, impact assessments and suggested
actions must be independently reviewed. The project does not provide
legal advice and does not guarantee that every relevant policy change or
consequence will be identified.


================================================
PolicyPulse | Change -> Consequence -> Action
================================================
