import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "demo.db"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(str(DB_PATH))


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.executescript("""
        PRAGMA foreign_keys = OFF;

        DROP TABLE IF EXISTS admissions;
        DROP TABLE IF EXISTS lab_results;
        DROP TABLE IF EXISTS prescriptions;
        DROP TABLE IF EXISTS medications;
        DROP TABLE IF EXISTS diagnoses;
        DROP TABLE IF EXISTS appointments;
        DROP TABLE IF EXISTS patients;
        DROP TABLE IF EXISTS doctors;
        DROP TABLE IF EXISTS wards;
        DROP TABLE IF EXISTS departments;

        CREATE TABLE departments (
            id      INTEGER PRIMARY KEY,
            name    TEXT    NOT NULL,
            floor   INTEGER NOT NULL,
            phone   TEXT    NOT NULL
        );

        CREATE TABLE wards (
            id            INTEGER PRIMARY KEY,
            name          TEXT    NOT NULL,
            department_id INTEGER NOT NULL REFERENCES departments(id),
            capacity      INTEGER NOT NULL,
            floor         INTEGER NOT NULL,
            ward_type     TEXT    NOT NULL
        );

        CREATE TABLE doctors (
            id              INTEGER PRIMARY KEY,
            name            TEXT    NOT NULL,
            department_id   INTEGER NOT NULL REFERENCES departments(id),
            specialization  TEXT    NOT NULL,
            license_no      TEXT    NOT NULL UNIQUE,
            phone           TEXT    NOT NULL,
            email           TEXT    NOT NULL,
            years_experience INTEGER NOT NULL,
            join_date       TEXT    NOT NULL
        );

        CREATE TABLE patients (
            id                INTEGER PRIMARY KEY,
            name              TEXT    NOT NULL,
            dob               TEXT    NOT NULL,
            gender            TEXT    NOT NULL,
            blood_type        TEXT    NOT NULL,
            phone             TEXT    NOT NULL,
            email             TEXT    NOT NULL,
            address           TEXT    NOT NULL,
            emergency_contact TEXT    NOT NULL,
            insurance_no      TEXT    NOT NULL UNIQUE,
            registered_date   TEXT    NOT NULL
        );

        CREATE TABLE appointments (
            id               INTEGER PRIMARY KEY,
            patient_id       INTEGER NOT NULL REFERENCES patients(id),
            doctor_id        INTEGER NOT NULL REFERENCES doctors(id),
            appointment_date TEXT    NOT NULL,
            appointment_time TEXT    NOT NULL,
            reason           TEXT    NOT NULL,
            status           TEXT    NOT NULL DEFAULT 'scheduled',
            notes            TEXT
        );

        CREATE TABLE diagnoses (
            id             INTEGER PRIMARY KEY,
            patient_id     INTEGER NOT NULL REFERENCES patients(id),
            doctor_id      INTEGER NOT NULL REFERENCES doctors(id),
            diagnosis_date TEXT    NOT NULL,
            icd_code       TEXT    NOT NULL,
            description    TEXT    NOT NULL,
            severity       TEXT    NOT NULL,
            notes          TEXT
        );

        CREATE TABLE medications (
            id                    INTEGER PRIMARY KEY,
            name                  TEXT    NOT NULL,
            category              TEXT    NOT NULL,
            unit                  TEXT    NOT NULL,
            description           TEXT    NOT NULL,
            requires_prescription INTEGER NOT NULL DEFAULT 1
        );

        CREATE TABLE prescriptions (
            id            INTEGER PRIMARY KEY,
            patient_id    INTEGER NOT NULL REFERENCES patients(id),
            doctor_id     INTEGER NOT NULL REFERENCES doctors(id),
            diagnosis_id  INTEGER NOT NULL REFERENCES diagnoses(id),
            medication_id INTEGER NOT NULL REFERENCES medications(id),
            dosage        TEXT    NOT NULL,
            frequency     TEXT    NOT NULL,
            start_date    TEXT    NOT NULL,
            end_date      TEXT,
            notes         TEXT
        );

        CREATE TABLE lab_results (
            id              INTEGER PRIMARY KEY,
            patient_id      INTEGER NOT NULL REFERENCES patients(id),
            doctor_id       INTEGER NOT NULL REFERENCES doctors(id),
            test_name       TEXT    NOT NULL,
            test_date       TEXT    NOT NULL,
            result_value    TEXT    NOT NULL,
            unit            TEXT    NOT NULL,
            reference_range TEXT    NOT NULL,
            status          TEXT    NOT NULL,
            notes           TEXT
        );

        CREATE TABLE admissions (
            id             INTEGER PRIMARY KEY,
            patient_id     INTEGER NOT NULL REFERENCES patients(id),
            ward_id        INTEGER NOT NULL REFERENCES wards(id),
            doctor_id      INTEGER NOT NULL REFERENCES doctors(id),
            admission_date TEXT    NOT NULL,
            discharge_date TEXT,
            reason         TEXT    NOT NULL,
            status         TEXT    NOT NULL DEFAULT 'admitted',
            notes          TEXT
        );

        PRAGMA foreign_keys = ON;
    """)

    _seed(cur)
    conn.commit()
    conn.close()


def _seed(cur: sqlite3.Cursor) -> None:
    cur.executemany("INSERT INTO departments VALUES (?,?,?,?)", [
        (1,  "Cardiology",        3, "+1-555-0101"),
        (2,  "Neurology",         4, "+1-555-0102"),
        (3,  "Orthopedics",       2, "+1-555-0103"),
        (4,  "Pediatrics",        1, "+1-555-0104"),
        (5,  "Emergency",         1, "+1-555-0105"),
        (6,  "Oncology",          5, "+1-555-0106"),
        (7,  "Radiology",         2, "+1-555-0107"),
        (8,  "Surgery",           3, "+1-555-0108"),
        (9,  "Internal Medicine", 4, "+1-555-0109"),
        (10, "Psychiatry",        5, "+1-555-0110"),
        (11, "Dermatology",       2, "+1-555-0111"),
        (12, "Ophthalmology",     3, "+1-555-0112"),
        (13, "ENT",               4, "+1-555-0113"),
        (14, "Urology",           3, "+1-555-0114"),
        (15, "Gynecology",        2, "+1-555-0115"),
    ])

    cur.executemany("INSERT INTO wards VALUES (?,?,?,?,?,?)", [
        (1,  "Cardiac Care Unit",   1,  20, 3, "ICU"),
        (2,  "Cardiac General",     1,  30, 3, "General"),
        (3,  "Neuro ICU",           2,  15, 4, "ICU"),
        (4,  "Neuro General",       2,  25, 4, "General"),
        (5,  "Orthopedic Ward",     3,  30, 2, "General"),
        (6,  "Pediatric Ward",      4,  25, 1, "General"),
        (7,  "Pediatric ICU",       4,  10, 1, "ICU"),
        (8,  "Emergency Ward",      5,  40, 1, "Emergency"),
        (9,  "Oncology Ward",       6,  20, 5, "General"),
        (10, "Surgical ICU",        8,  15, 3, "ICU"),
        (11, "Surgical General",    8,  30, 3, "General"),
        (12, "Medical Ward A",      9,  35, 4, "General"),
        (13, "Medical Ward B",      9,  35, 4, "General"),
        (14, "Psychiatry Ward",    10,  20, 5, "General"),
        (15, "Maternity Ward",     15,  25, 2, "General"),
        (16, "Burn Unit",           8,  10, 3, "Specialized"),
    ])

    cur.executemany("INSERT INTO doctors VALUES (?,?,?,?,?,?,?,?,?)", [
        (1,  "Dr. Sarah Mitchell",  1,  "Cardiologist",               "MD-10021", "+1-555-2001", "s.mitchell@hospital.com",  15, "2010-03-01"),
        (2,  "Dr. James Patel",     1,  "Interventional Cardiologist","MD-10022", "+1-555-2002", "j.patel@hospital.com",     12, "2012-07-15"),
        (3,  "Dr. Emily Chen",      2,  "Neurologist",                "MD-10031", "+1-555-2003", "e.chen@hospital.com",      18, "2007-01-20"),
        (4,  "Dr. Robert Kim",      3,  "Orthopedic Surgeon",         "MD-10041", "+1-555-2004", "r.kim@hospital.com",       20, "2005-09-10"),
        (5,  "Dr. Lisa Nguyen",     4,  "Pediatrician",               "MD-10051", "+1-555-2005", "l.nguyen@hospital.com",    10, "2015-04-01"),
        (6,  "Dr. Michael Torres",  5,  "Emergency Medicine",         "MD-10061", "+1-555-2006", "m.torres@hospital.com",     8, "2017-06-15"),
        (7,  "Dr. Amanda Foster",   6,  "Oncologist",                 "MD-10071", "+1-555-2007", "a.foster@hospital.com",    14, "2011-02-28"),
        (8,  "Dr. David Okonkwo",   8,  "General Surgeon",            "MD-10081", "+1-555-2008", "d.okonkwo@hospital.com",   22, "2003-11-05"),
        (9,  "Dr. Rachel Green",    9,  "Internist",                  "MD-10091", "+1-555-2009", "r.green@hospital.com",      9, "2016-08-20"),
        (10, "Dr. Kevin Walsh",     10, "Psychiatrist",               "MD-10101", "+1-555-2010", "k.walsh@hospital.com",     16, "2009-05-12"),
        (11, "Dr. Sophia Martinez", 11, "Dermatologist",              "MD-10111", "+1-555-2011", "s.martinez@hospital.com",  11, "2014-03-17"),
        (12, "Dr. Thomas Nguyen",   7,  "Radiologist",                "MD-10121", "+1-555-2012", "t.nguyen@hospital.com",    13, "2012-09-01"),
        (13, "Dr. Nancy White",     15, "Gynecologist",               "MD-10131", "+1-555-2013", "n.white@hospital.com",     17, "2008-01-15"),
        (14, "Dr. Chris Johnson",   12, "Ophthalmologist",            "MD-10141", "+1-555-2014", "c.johnson@hospital.com",    7, "2018-06-01"),
        (15, "Dr. Priya Sharma",    2,  "Neurosurgeon",               "MD-10151", "+1-555-2015", "p.sharma@hospital.com",    19, "2006-10-22"),
    ])

    cur.executemany("INSERT INTO patients VALUES (?,?,?,?,?,?,?,?,?,?,?)", [
        (1,  "John Carter",       "1965-04-12", "M", "O+",  "+1-555-3001", "j.carter@email.com",    "45 Oak St, Chicago IL",         "Mary Carter +1-555-3011",    "INS-001", "2018-01-10"),
        (2,  "Maria Rodriguez",   "1978-09-23", "F", "A+",  "+1-555-3002", "m.rodriguez@email.com", "12 Maple Ave, Houston TX",      "Carlos Rodriguez +1-555-3012","INS-002", "2019-03-22"),
        (3,  "William Thompson",  "1952-11-30", "M", "B-",  "+1-555-3003", "w.thompson@email.com",  "89 Pine Rd, Boston MA",         "Susan Thompson +1-555-3013", "INS-003", "2015-07-05"),
        (4,  "Emily Davis",       "1990-02-14", "F", "AB+", "+1-555-3004", "e.davis@email.com",     "234 Elm St, Seattle WA",        "Tom Davis +1-555-3014",      "INS-004", "2021-11-30"),
        (5,  "Robert Wilson",     "1945-07-08", "M", "O-",  "+1-555-3005", "r.wilson@email.com",    "67 Cedar Blvd, Miami FL",       "Helen Wilson +1-555-3015",   "INS-005", "2012-05-18"),
        (6,  "Jennifer Lee",      "1983-12-01", "F", "A-",  "+1-555-3006", "j.lee@email.com",       "11 Birch Ln, Denver CO",        "Mark Lee +1-555-3016",       "INS-006", "2020-08-14"),
        (7,  "Michael Brown",     "1970-06-25", "M", "B+",  "+1-555-3007", "m.brown@email.com",     "56 Walnut Dr, Portland OR",     "Amy Brown +1-555-3017",      "INS-007", "2017-02-28"),
        (8,  "Sarah Johnson",     "1998-03-17", "F", "O+",  "+1-555-3008", "s.johnson@email.com",   "78 Spruce Ave, Phoenix AZ",     "Kevin Johnson +1-555-3018",  "INS-008", "2022-04-09"),
        (9,  "David Martinez",    "1988-08-04", "M", "A+",  "+1-555-3009", "d.martinez@email.com",  "33 Ash Ct, Atlanta GA",         "Rosa Martinez +1-555-3019",  "INS-009", "2020-01-15"),
        (10, "Lisa Anderson",     "1962-05-19", "F", "AB-", "+1-555-3010", "l.anderson@email.com",  "99 Oak Ave, Minneapolis MN",    "James Anderson +1-555-3020", "INS-010", "2016-09-03"),
        (11, "James Taylor",      "1975-10-11", "M", "O+",  "+1-555-3011", "j.taylor@email.com",    "22 Maple St, Dallas TX",        "Linda Taylor +1-555-3021",   "INS-011", "2019-06-12"),
        (12, "Patricia Harris",   "1955-03-28", "F", "B+",  "+1-555-3012", "p.harris@email.com",    "44 Pine Ave, Nashville TN",     "George Harris +1-555-3022",  "INS-012", "2013-10-07"),
        (13, "Charles Clark",     "1980-01-16", "M", "A+",  "+1-555-3013", "c.clark@email.com",     "88 Cedar Rd, St. Louis MO",     "Sandra Clark +1-555-3023",   "INS-013", "2021-02-25"),
        (14, "Barbara Lewis",     "1968-07-22", "F", "O-",  "+1-555-3014", "b.lewis@email.com",     "15 Elm Blvd, Charlotte NC",     "Richard Lewis +1-555-3024",  "INS-014", "2018-11-16"),
        (15, "Thomas Robinson",   "1992-11-05", "M", "B-",  "+1-555-3015", "t.robinson@email.com",  "63 Birch St, Indianapolis IN",  "Amy Robinson +1-555-3025",   "INS-015", "2022-07-30"),
        (16, "Dorothy Walker",    "1948-04-30", "F", "A+",  "+1-555-3016", "d.walker@email.com",    "77 Walnut Ave, Columbus OH",    "Frank Walker +1-555-3026",   "INS-016", "2011-03-14"),
        (17, "Kevin Hall",        "2001-08-12", "M", "O+",  "+1-555-3017", "k.hall@email.com",      "9 Spruce Blvd, El Paso TX",     "Diane Hall +1-555-3027",     "INS-017", "2023-01-20"),
        (18, "Karen Young",       "1972-02-07", "F", "AB+", "+1-555-3018", "k.young@email.com",     "51 Ash Dr, Memphis TN",         "Steven Young +1-555-3028",   "INS-018", "2019-08-05"),
        (19, "Daniel King",       "1985-09-29", "M", "A-",  "+1-555-3019", "d.king@email.com",      "36 Oak Ln, San Jose CA",        "Michelle King +1-555-3029",  "INS-019", "2020-12-11"),
        (20, "Nancy Scott",       "1960-06-15", "F", "O+",  "+1-555-3020", "n.scott@email.com",     "28 Maple Ct, Kansas City MO",   "Larry Scott +1-555-3030",    "INS-020", "2014-04-22"),
    ])

    cur.executemany("INSERT INTO appointments VALUES (?,?,?,?,?,?,?,?)", [
        (1,  1,  1,  "2024-01-10", "09:00", "Chest pain evaluation",              "completed",  "Follow-up recommended"),
        (2,  2,  9,  "2024-01-12", "10:30", "Annual physical",                    "completed",  "All vitals normal"),
        (3,  3,  3,  "2024-01-15", "14:00", "Headache and dizziness",             "completed",  "MRI ordered"),
        (4,  5,  1,  "2024-01-18", "11:00", "Hypertension follow-up",             "completed",  "Medication adjusted"),
        (5,  7,  8,  "2024-01-22", "08:30", "Pre-surgical consultation",          "completed",  "Surgery scheduled"),
        (6,  4,  5,  "2024-02-01", "15:00", "Vaccination",                        "completed",  "Influenza vaccine given"),
        (7,  6,  9,  "2024-02-05", "09:30", "Fatigue and joint pain",             "completed",  "Lab work ordered"),
        (8,  8,  5,  "2024-02-10", "11:00", "Asthma review",                      "completed",  "Inhaler prescription renewed"),
        (9,  10, 3,  "2024-02-14", "14:30", "Memory issues evaluation",           "completed",  "CT scan ordered"),
        (10, 11, 7,  "2024-02-18", "10:00", "Cancer screening",                   "completed",  "Biopsy recommended"),
        (11, 12, 1,  "2024-03-01", "09:00", "Palpitations",                       "completed",  "ECG performed"),
        (12, 13, 9,  "2024-03-05", "11:30", "Diabetes management",                "completed",  "A1C test ordered"),
        (13, 14, 11, "2024-03-10", "13:00", "Skin rash evaluation",               "completed",  "Allergy test ordered"),
        (14, 15, 6,  "2024-03-15", "16:00", "Wrist injury evaluation",            "completed",  "X-ray ordered"),
        (15, 16, 4,  "2024-03-20", "09:00", "Hip pain",                           "completed",  "Physiotherapy recommended"),
        (16, 17, 5,  "2024-04-01", "10:00", "Routine checkup",                    "completed",  "Growth parameters normal"),
        (17, 9,  9,  "2024-04-05", "14:00", "Acid reflux",                        "completed",  "PPI prescribed"),
        (18, 18, 13, "2024-04-10", "11:00", "Gynecological exam",                 "completed",  "Pap smear done"),
        (19, 19, 10, "2024-04-15", "15:30", "Anxiety treatment follow-up",        "scheduled",  "CBT sessions ongoing"),
        (20, 20, 1,  "2024-04-20", "09:30", "Coronary artery disease follow-up",  "scheduled",  "Stress test pending"),
    ])

    cur.executemany("INSERT INTO diagnoses VALUES (?,?,?,?,?,?,?,?)", [
        (1,  1,  1,  "2024-01-10", "I20.9",   "Unstable Angina",                   "severe",   "Requires close monitoring and medication adjustment"),
        (2,  5,  1,  "2024-01-18", "I10",     "Essential Hypertension",             "moderate", "BP consistently above 150/95"),
        (3,  3,  3,  "2024-01-15", "G43.909", "Migraine without aura",              "moderate", "Recurrent episodes, approximately 3 times per month"),
        (4,  7,  8,  "2024-01-22", "K80.20",  "Cholelithiasis",                     "severe",   "Multiple gallstones, laparoscopic surgery indicated"),
        (5,  10, 3,  "2024-02-14", "G30.1",   "Alzheimer's disease early onset",    "moderate", "Mild cognitive impairment confirmed by CT"),
        (6,  11, 7,  "2024-02-18", "C50.912", "Breast Cancer Stage II",             "severe",   "Invasive ductal carcinoma confirmed by biopsy"),
        (7,  12, 1,  "2024-03-01", "I48.0",   "Atrial Fibrillation",                "moderate", "Paroxysmal AF detected on ECG"),
        (8,  13, 9,  "2024-03-05", "E11.9",   "Type 2 Diabetes Mellitus",           "moderate", "HbA1c 8.2%, poorly controlled"),
        (9,  14, 11, "2024-03-10", "L20.9",   "Atopic Dermatitis",                  "mild",     "Eczema on forearms and neck"),
        (10, 16, 4,  "2024-03-20", "M16.1",   "Osteoarthritis of hip",              "moderate", "Bilateral hip involvement, Grade III"),
        (11, 6,  9,  "2024-02-05", "M79.3",   "Fibromyalgia",                       "moderate", "Widespread musculoskeletal pain with fatigue"),
        (12, 8,  5,  "2024-02-10", "J45.20",  "Mild intermittent asthma",           "mild",     "Well-controlled with inhaler therapy"),
        (13, 2,  9,  "2024-01-12", "E78.5",   "Hyperlipidemia",                     "mild",     "Total cholesterol 245 mg/dL"),
        (14, 9,  9,  "2024-04-05", "K21.0",   "Gastroesophageal reflux disease",    "mild",     "Heartburn 4 times per week"),
        (15, 19, 10, "2024-04-15", "F41.1",   "Generalized Anxiety Disorder",       "moderate", "Significant functional impairment, CBT initiated"),
        (16, 15, 6,  "2024-03-15", "S52.201A","Distal Radius Fracture",             "moderate", "Fracture from fall, cast applied"),
        (17, 20, 1,  "2024-04-20", "I25.10",  "Coronary Artery Disease",            "severe",   "Three-vessel disease confirmed by angiogram"),
        (18, 4,  5,  "2024-02-01", "Z23",     "Vaccination encounter",              "mild",     "Routine immunization, no adverse reaction"),
        (19, 17, 5,  "2024-04-01", "Z00.121", "Health supervision child",           "mild",     "Normal development, all milestones met"),
        (20, 18, 13, "2024-04-10", "N76.0",   "Bacterial Vaginosis",                "mild",     "Confirmed on lab culture"),
    ])

    cur.executemany("INSERT INTO medications VALUES (?,?,?,?,?,?)", [
        (1,  "Aspirin",        "Antiplatelet",              "mg",  "Low-dose antiplatelet for cardiovascular protection",       0),
        (2,  "Metoprolol",     "Beta-blocker",              "mg",  "Heart rate control and blood pressure management",         1),
        (3,  "Atorvastatin",   "Statin",                    "mg",  "Cholesterol lowering agent",                               1),
        (4,  "Lisinopril",     "ACE Inhibitor",             "mg",  "Blood pressure and heart failure management",              1),
        (5,  "Metformin",      "Antidiabetic",              "mg",  "First-line treatment for Type 2 diabetes",                 1),
        (6,  "Omeprazole",     "Proton Pump Inhibitor",     "mg",  "Acid reflux and gastric ulcer treatment",                  1),
        (7,  "Amoxicillin",    "Antibiotic",                "mg",  "Broad-spectrum antibiotic for bacterial infections",       1),
        (8,  "Ibuprofen",      "NSAID",                     "mg",  "Anti-inflammatory and pain relief",                        0),
        (9,  "Lorazepam",      "Benzodiazepine",            "mg",  "Anxiety and seizure management",                          1),
        (10, "Salbutamol",     "Bronchodilator",            "mcg", "Short-acting bronchodilator for asthma",                  1),
        (11, "Levothyroxine",  "Thyroid Hormone",           "mcg", "Hypothyroidism replacement therapy",                      1),
        (12, "Amlodipine",     "Calcium Channel Blocker",   "mg",  "Hypertension and angina treatment",                       1),
        (13, "Warfarin",       "Anticoagulant",             "mg",  "Blood clot prevention in atrial fibrillation",            1),
        (14, "Sertraline",     "SSRI",                      "mg",  "Depression and anxiety treatment",                        1),
        (15, "Gabapentin",     "Anticonvulsant",            "mg",  "Neuropathic pain and seizure treatment",                  1),
        (16, "Prednisone",     "Corticosteroid",            "mg",  "Anti-inflammatory and immunosuppressive therapy",         1),
        (17, "Hydrocodone",    "Opioid Analgesic",          "mg",  "Moderate to severe pain management",                      1),
        (18, "Cetirizine",     "Antihistamine",             "mg",  "Allergic rhinitis and urticaria treatment",               0),
        (19, "Tamoxifen",      "Antiestrogen",              "mg",  "Breast cancer treatment and prevention",                  1),
        (20, "Donepezil",      "Cholinesterase Inhibitor",  "mg",  "Alzheimer's disease symptom management",                  1),
    ])

    cur.executemany("INSERT INTO prescriptions VALUES (?,?,?,?,?,?,?,?,?,?)", [
        (1,  1,  1,  1,  1,  "81mg",         "Once daily",    "2024-01-10", None,         "Enteric coated"),
        (2,  1,  1,  1,  2,  "25mg",         "Once daily",    "2024-01-10", None,         "Take in morning"),
        (3,  5,  1,  2,  12, "5mg",          "Once daily",    "2024-01-18", None,         "Monitor BP weekly"),
        (4,  5,  1,  2,  4,  "10mg",         "Once daily",    "2024-01-18", None,         "Check potassium levels monthly"),
        (5,  12, 1,  7,  13, "5mg",          "Once daily",    "2024-03-01", None,         "INR monitoring required weekly"),
        (6,  3,  3,  3,  8,  "400mg",        "As needed",     "2024-01-15", "2024-02-15", "Take with food, max 3 doses/day"),
        (7,  7,  8,  4,  17, "10mg/325mg",   "Every 6 hours", "2024-01-22", "2024-02-05", "Post-surgical pain management"),
        (8,  13, 9,  8,  5,  "500mg",        "Twice daily",   "2024-03-05", None,         "Take with meals to reduce GI upset"),
        (9,  13, 9,  8,  3,  "20mg",         "Once daily",    "2024-03-05", None,         "Evening dose preferred"),
        (10, 8,  5,  12, 10, "100mcg",       "Twice daily",   "2024-02-10", None,         "Rinse mouth after use"),
        (11, 10, 3,  5,  20, "10mg",         "Once daily",    "2024-02-14", None,         "May cause GI upset initially"),
        (12, 11, 7,  6,  19, "20mg",         "Once daily",    "2024-02-18", None,         "Annual bone density check required"),
        (13, 2,  9,  13, 3,  "40mg",         "Once daily",    "2024-01-12", None,         "Take at bedtime"),
        (14, 9,  9,  14, 6,  "20mg",         "Once daily",    "2024-04-05", None,         "30 minutes before breakfast"),
        (15, 19, 10, 15, 14, "50mg",         "Once daily",    "2024-04-15", None,         "May take 4 weeks for full effect"),
        (16, 12, 1,  7,  2,  "50mg",         "Twice daily",   "2024-03-01", None,         "Monitor heart rate"),
        (17, 6,  9,  11, 15, "300mg",        "Twice daily",   "2024-02-05", None,         "Do not stop abruptly"),
        (18, 14, 11, 9,  16, "10mg",         "Twice daily",   "2024-03-10", "2024-04-10", "Taper dose before stopping"),
        (19, 20, 1,  17, 1,  "81mg",         "Once daily",    "2024-04-20", None,         "Lifelong antiplatelet therapy"),
        (20, 20, 1,  17, 2,  "50mg",         "Once daily",    "2024-04-20", None,         "Adjust based on resting heart rate"),
    ])

    cur.executemany("INSERT INTO lab_results VALUES (?,?,?,?,?,?,?,?,?,?)", [
        (1,  1,  1,  "Troponin I",          "2024-01-10", "0.8",               "ng/mL",  "0.0-0.04",       "abnormal", "Elevated indicating myocardial injury"),
        (2,  5,  1,  "Blood Pressure",       "2024-01-18", "158/98",            "mmHg",   "<120/80",        "abnormal", "Stage 2 hypertension"),
        (3,  3,  3,  "MRI Brain",            "2024-01-16", "normal",            "N/A",    "normal",         "normal",   "No structural abnormalities detected"),
        (4,  13, 9,  "HbA1c",               "2024-03-06", "8.2",               "%",      "4.0-5.6",        "abnormal", "Poor glycemic control"),
        (5,  2,  9,  "Total Cholesterol",    "2024-01-13", "245",               "mg/dL",  "<200",           "abnormal", "Borderline high, statin therapy indicated"),
        (6,  10, 3,  "CT Brain",             "2024-02-15", "early atrophy",     "N/A",    "normal",         "abnormal", "Mild cortical atrophy consistent with early Alzheimer's"),
        (7,  11, 7,  "Biopsy",              "2024-02-20", "malignant",         "N/A",    "benign",         "abnormal", "Invasive ductal carcinoma Grade II confirmed"),
        (8,  7,  8,  "Ultrasound Abdomen",   "2024-01-23", "multiple stones",   "N/A",    "normal",         "abnormal", "Gallbladder with multiple calculi"),
        (9,  12, 1,  "ECG",                 "2024-03-01", "irregular rhythm",  "N/A",    "normal sinus",   "abnormal", "Paroxysmal atrial fibrillation confirmed"),
        (10, 8,  5,  "Spirometry",           "2024-02-11", "FEV1 82%",          "%",      ">80%",           "normal",   "Mild obstruction pattern, well-controlled"),
        (11, 6,  9,  "CBC",                 "2024-02-06", "WBC 9.2",           "K/uL",   "4.5-11.0",       "normal",   "No signs of active infection"),
        (12, 1,  12, "Chest X-Ray",          "2024-01-11", "cardiomegaly",      "N/A",    "normal",         "abnormal", "Enlarged cardiac silhouette"),
        (13, 20, 1,  "Coronary Angiogram",   "2024-04-21", "3-vessel disease",  "N/A",    "normal",         "abnormal", "LAD 80%, RCA 70%, LCX 65% stenosis"),
        (14, 13, 9,  "Fasting Blood Glucose","2024-03-06", "186",               "mg/dL",  "70-100",         "abnormal", "Significantly elevated fasting glucose"),
        (15, 16, 4,  "Hip X-Ray",            "2024-03-21", "joint narrowing",   "N/A",    "normal",         "abnormal", "Bilateral hip arthritis Grade III"),
        (16, 15, 6,  "Wrist X-Ray",          "2024-03-16", "fracture",          "N/A",    "normal",         "abnormal", "Distal radius fracture confirmed"),
        (17, 3,  3,  "Vitamin D Level",      "2024-01-16", "18",                "ng/mL",  "30-100",         "abnormal", "Vitamin D deficiency, supplement recommended"),
        (18, 19, 10, "GAD-7 Score",          "2024-04-15", "14",                "points", "0-4 normal",     "abnormal", "Moderate anxiety confirmed"),
        (19, 5,  1,  "LDL Cholesterol",      "2024-01-19", "165",               "mg/dL",  "<100",           "abnormal", "Elevated LDL in hypertensive patient"),
        (20, 9,  9,  "H. pylori Test",       "2024-04-06", "negative",          "N/A",    "negative",       "normal",   "No H. pylori infection detected"),
    ])

    cur.executemany("INSERT INTO admissions VALUES (?,?,?,?,?,?,?,?,?)", [
        (1,  1,  1,  1,  "2024-01-10", "2024-01-15", "Unstable angina, cardiac monitoring required",     "discharged", "Patient stabilized with medication"),
        (2,  7,  10, 8,  "2024-01-22", "2024-01-27", "Laparoscopic cholecystectomy",                     "discharged", "Procedure successful, recovery uneventful"),
        (3,  5,  2,  2,  "2024-01-19", "2024-01-23", "Hypertensive crisis management",                   "discharged", "BP stabilized with IV antihypertensives"),
        (4,  10, 3,  3,  "2024-02-15", "2024-02-20", "Neurological evaluation and MRI workup",           "discharged", "Early Alzheimer's confirmed, family counselled"),
        (5,  11, 9,  7,  "2024-02-18", None,         "Chemotherapy cycle 1 for breast cancer",            "admitted",   "Undergoing treatment, tolerating well"),
        (6,  3,  4,  3,  "2024-01-15", "2024-01-17", "Severe migraine management",                       "discharged", "IV medication administered, discharged stable"),
        (7,  15, 5,  8,  "2024-03-15", "2024-03-18", "Fracture immobilization and pain management",      "discharged", "Cast applied, follow-up in 6 weeks"),
        (8,  20, 1,  1,  "2024-04-20", None,         "Coronary artery disease evaluation pre-CABG",       "admitted",   "Awaiting bypass surgery scheduling"),
        (9,  12, 1,  1,  "2024-03-01", "2024-03-04", "Atrial fibrillation management",                   "discharged", "Cardioversion performed successfully"),
        (10, 6,  12, 9,  "2024-02-05", "2024-02-08", "Fibromyalgia pain crisis management",              "discharged", "Pain management protocol initiated"),
        (11, 16, 5,  4,  "2024-03-20", "2024-03-22", "Hip pain assessment and physiotherapy",            "discharged", "Physiotherapy referral given"),
        (12, 4,  6,  5,  "2024-04-02", "2024-04-04", "Severe asthma exacerbation",                       "discharged", "Nebulization and steroids given, discharged stable"),
        (13, 13, 12, 9,  "2024-03-06", "2024-03-08", "Diabetic management and patient education",        "discharged", "Insulin therapy initiated, dietitian consulted"),
        (14, 19, 14, 10, "2024-04-15", None,         "Severe anxiety with panic attacks",                 "admitted",   "Stabilization in progress with CBT and medication"),
        (15, 2,  12, 9,  "2024-04-20", None,         "Metabolic syndrome comprehensive workup",           "admitted",   "Lipid and glucose management being optimized"),
    ])


def get_schema_info() -> str:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row[0] for row in cur.fetchall()]

    parts = ["HOSPITAL MANAGEMENT DATABASE SCHEMA", "=" * 50]
    for table in tables:
        cur.execute(f"PRAGMA table_info({table})")
        cols = cur.fetchall()
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        count = cur.fetchone()[0]

        parts.append(f"\nTable: {table}  ({count} rows)")
        for col in cols:
            _, name, type_, not_null, _, pk = col
            flags = []
            if pk:
                flags.append("PK")
            if not_null and not pk:
                flags.append("NOT NULL")
            suffix = f"  [{', '.join(flags)}]" if flags else ""
            parts.append(f"  {name}  {type_}{suffix}")

    conn.close()
    return "\n".join(parts)


def get_patient_timeline(patient_name: str) -> dict:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT id, name, dob, gender, blood_type, phone, email, address, "
        "emergency_contact, insurance_no, registered_date "
        "FROM patients WHERE name LIKE ? LIMIT 1",
        (f"%{patient_name}%",),
    )
    row = cur.fetchone()
    if not row:
        conn.close()
        return {"error": f"No patient found matching '{patient_name}'"}

    patient_id = row[0]
    patient_info = {
        "name": row[1], "dob": row[2], "gender": row[3], "blood_type": row[4],
        "phone": row[5], "email": row[6], "address": row[7],
        "emergency_contact": row[8], "insurance_no": row[9],
        "registered_date": row[10],
    }

    events: list[dict] = []

    cur.execute("""
        SELECT a.admission_date, a.discharge_date, a.reason, a.status, a.notes,
               w.name AS ward_name, d.name AS doctor_name
        FROM admissions a
        JOIN wards w ON a.ward_id = w.id
        JOIN doctors d ON a.doctor_id = d.id
        WHERE a.patient_id = ?
    """, (patient_id,))
    for r in cur.fetchall():
        events.append({
            "date": r[0], "event_type": "admission",
            "title": r[2],
            "details": {
                "ward": r[5], "doctor": r[6],
                "discharge_date": r[1] or "Currently admitted",
                "status": r[3], "notes": r[4] or "",
            },
        })

    cur.execute("""
        SELECT dia.diagnosis_date, dia.description, dia.icd_code, dia.severity,
               dia.notes, d.name AS doctor_name
        FROM diagnoses dia
        JOIN doctors d ON dia.doctor_id = d.id
        WHERE dia.patient_id = ?
    """, (patient_id,))
    for r in cur.fetchall():
        events.append({
            "date": r[0], "event_type": "diagnosis",
            "title": r[1],
            "details": {
                "icd_code": r[2], "severity": r[3],
                "doctor": r[5], "notes": r[4] or "",
            },
        })

    cur.execute("""
        SELECT p.start_date, p.end_date, p.dosage, p.frequency, p.notes,
               m.name AS med_name, m.category, d.name AS doctor_name
        FROM prescriptions p
        JOIN medications m ON p.medication_id = m.id
        JOIN doctors d ON p.doctor_id = d.id
        WHERE p.patient_id = ?
    """, (patient_id,))
    for r in cur.fetchall():
        events.append({
            "date": r[0], "event_type": "prescription",
            "title": f"{r[5]}  {r[2]}  ·  {r[3]}",
            "details": {
                "medication": r[5], "category": r[6],
                "dosage": r[2], "frequency": r[3],
                "end_date": r[1] or "Ongoing",
                "doctor": r[7], "notes": r[4] or "",
            },
        })

    cur.execute("""
        SELECT lr.test_date, lr.test_name, lr.result_value, lr.unit,
               lr.reference_range, lr.status, lr.notes, d.name AS doctor_name
        FROM lab_results lr
        JOIN doctors d ON lr.doctor_id = d.id
        WHERE lr.patient_id = ?
    """, (patient_id,))
    for r in cur.fetchall():
        events.append({
            "date": r[0], "event_type": "lab_result",
            "title": f"{r[1]}  —  {r[2]} {r[3]}",
            "details": {
                "test": r[1], "value": r[2], "unit": r[3],
                "reference_range": r[4], "status": r[5],
                "doctor": r[7], "notes": r[6] or "",
            },
        })

    conn.close()
    events.sort(key=lambda e: e["date"])
    return {
        "patient_name": patient_info["name"],
        "patient_info": patient_info,
        "events": events,
    }


def execute_sql(sql: str) -> dict:
    stripped = sql.strip()
    if not stripped.upper().startswith("SELECT"):
        return {"error": "Only SELECT queries are permitted."}
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(stripped)
        columns = [d[0] for d in (cur.description or [])]
        rows = [list(row) for row in cur.fetchall()]
        conn.close()
        return {"columns": columns, "rows": rows, "row_count": len(rows)}
    except Exception as exc:
        return {"error": str(exc)}
