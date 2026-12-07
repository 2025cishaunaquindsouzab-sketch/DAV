# CivicPulse Mysuru

A student mini-project prototype for citizen civic-issue reporting and administrator analytics.

## Features
- Citizen complaint submission form
- Supabase database storage
- Administrator login using Supabase Auth
- Admin complaint list and status updates
- Category, locality, status and monthly analytics
- Optional complaint map when citizens provide coordinates
- CSV export of filtered records

> This is an academic prototype, not an official Mysuru City Corporation service. It does not connect to private MCC systems or verify complaints.

## 1. Requirements
- Python 3.10 or newer
- VS Code (recommended)
- A Supabase account and project
- Internet connection

## 2. Create the Supabase project
1. Open https://supabase.com/ and create a free project.
2. Give it a project name, for example `civicpulse-mysuru`.
3. Save the database password securely.
4. Open **SQL Editor** in the Supabase dashboard.
5. Open `supabase_schema.sql`, copy all its contents and run the script.
6. Open **Project Settings > API** (or API Keys).
7. Copy the Project URL and the `anon` / publishable key.

## 3. Create the administrator account
1. In Supabase, open **Authentication > Users**.
2. Add a user manually using your team's admin email and a strong password.
3. Confirm the user if the dashboard requires it.
4. Disable public sign-ups in Authentication settings.
5. Do not share the admin password or Supabase database/service-role key.

The app uses the public anon key for normal requests. Row Level Security (RLS) allows anonymous users to INSERT complaints only. Authenticated administrator accounts can SELECT and UPDATE records.

## 4. Configure the app
1. Extract the ZIP file.
2. Open the `CivicPulse_Mysuru` folder in VS Code.
3. Open the terminal in VS Code.
4. Create a virtual environment (recommended):

   Windows:
   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

5. Install packages:
   ```bash
   pip install -r requirements.txt
   ```

6. Create `.streamlit/secrets.toml` using `.streamlit/secrets.toml.example` as a template:
   ```toml
   SUPABASE_URL = "https://YOUR_PROJECT_ID.supabase.co"
   SUPABASE_ANON_KEY = "YOUR_SUPABASE_ANON_OR_PUBLISHABLE_KEY"
   ```

7. Replace the example values with your own Supabase project values. Never upload `secrets.toml` to a public GitHub repository or include real keys in your submitted report.

## 5. Run the application
```bash
streamlit run app.py
```
The browser should open the CivicPulse Mysuru app. If it does not, open the local URL printed in the terminal (usually http://localhost:8501).

## 6. Test the project
1. Open **Citizen Portal**.
2. Submit a test complaint with a name, category, locality and description.
3. Note the complaint reference ID displayed after submission.
4. Open **Admin Dashboard**.
5. Log in using the administrator email and password created in Supabase.
6. Confirm the complaint appears in the table and charts.
7. Change its status to `In Progress` or `Resolved`.
8. Test filters and CSV export.
9. Optionally enter valid latitude and longitude while submitting a test complaint to verify the map.

## 7. Important data and privacy notes
- Use test data for demonstrations and obtain consent before collecting real personal information.
- Do not enter sensitive personal details in the demo.
- Citizens cannot read the complaints table through the public interface.
- This starter version displays a reference ID but does not provide public complaint tracking.
- The map only plots records with coordinates entered by the citizen. It does not geocode locality names automatically.
- The admin policy assumes all authenticated Supabase users are administrators. Keep public sign-ups disabled and create only trusted admin accounts.
- For production use, add stronger admin role management, abuse prevention/rate limiting, audit logs, data retention controls, secure image uploads and verified complaint handling.

## 8. Suggested team division
- Member 1: Supabase setup, schema and data validation.
- Member 2: Streamlit citizen portal and database integration.
- Member 3: Admin analytics, testing, screenshots and report.
All members should understand the overall workflow and be able to explain the project.

## 9. Suggested viva points
- What is Streamlit?
- What is Supabase?
- What is a relational database?
- What is Row Level Security (RLS)?
- Why are filters useful in dashboards?
- What does a KPI represent?
- How is resolution rate calculated?
- What is the difference between submitted, in-progress and resolved complaints?
- What are the limitations of the prototype?
