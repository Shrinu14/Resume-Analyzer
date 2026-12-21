"""Career guidance: which jobs a qualification leads to, and how each job rates
on earning potential and work-life balance.

Ratings are general tiers, not salary figures. Pay depends on city, employer,
skill, and years of experience, so the tiers only show the overall shape of a
career. They are a starting point for a conversation with a counsellor, not advice
on a specific decision.

Tiers
  earning  1 = modest early pay   2 = moderate, grows with experience
           3 = strong, high ceiling 4 = very high ceiling (top earners in the field)
  balance  1 = demanding hours and irregular schedules
           2 = moderate, busy at peaks
           3 = generally predictable hours
           4 = predictable hours with flexibility
"""

import re

EARNING_LABELS = {
    1: "modest early pay",
    2: "moderate, grows with experience",
    3: "strong, high ceiling",
    4: "very high ceiling for top performers",
}
BALANCE_LABELS = {
    1: "demanding hours, irregular schedules",
    2: "moderate, busy at peaks",
    3: "generally predictable hours",
    4: "predictable hours with flexibility",
}

DISCLAIMER = (
    "These are general tiers, not salary figures. Pay and hours depend on city, employer, "
    "skill and experience. Check current pay on job sites or with a career counsellor."
)


def _j(title, sector, earning, balance, note):
    return {
        "title": title,
        "sector": sector,
        "earning": earning,
        "balance": balance,
        "note": note,
    }


QUALIFICATIONS = [
    {
        "id": "btech-cs",
        "name": "B.E. / B.Tech in Computer Science or IT",
        "level": "undergraduate",
        "aliases": [
            "b.e",
            "b.tech",
            "btech",
            "engineering",
            "computer science",
            "cse",
            "it",
            "information technology",
            "software",
            "computer",
        ],
        "summary": "Software, data and AI roles are the most common routes. Demand is wide, and skill matters more than the degree once you are working.",
        "entry_path": "Campus placements, off-campus applications, internships, or a first role at a services or product company.",
        "further_study": "Cloud or data certifications, an MS or a specialised master's, or a product-focused portfolio.",
        "jobs": [
            _j(
                "Software Engineer",
                "Technology (product and services)",
                3,
                3,
                "Large number of openings; pay rises quickly for strong engineers.",
            ),
            _j(
                "Data Engineer",
                "Technology, banking, analytics",
                3,
                3,
                "Pipelines and warehouses; steady demand as data grows.",
            ),
            _j(
                "DevOps / Cloud Engineer",
                "Technology, all sectors",
                3,
                2,
                "Infrastructure and on-call work; pay is strong but out-of-hours support is common.",
            ),
            _j(
                "Machine Learning Engineer",
                "Technology, research labs",
                4,
                2,
                "Highest ceiling in tech for skilled people; long learning curve and fast-moving work.",
            ),
            _j(
                "Cybersecurity Analyst",
                "Banks, government, technology",
                2,
                3,
                "Steady demand; certifications help; on-call during incidents.",
            ),
            _j(
                "IT Support / Services Engineer",
                "Services and IT firms",
                1,
                2,
                "Good first step into the field; pay is lower at the start.",
            ),
        ],
    },
    {
        "id": "btech-ece",
        "name": "B.E. / B.Tech in Electronics & Communication",
        "level": "undergraduate",
        "aliases": [
            "ece",
            "electronics",
            "communication engineering",
            "b.e",
            "b.tech",
            "btech",
            "engineering",
            "telecom",
            "embedded",
        ],
        "summary": "Electronics and telecom roles range from chip design and embedded systems to network and product engineering.",
        "entry_path": "Campus placements, GATE for public-sector and research roles, and internships in telecom or semiconductor firms.",
        "further_study": "M.Tech or MS in VLSI, embedded systems or signal processing; GATE for PSU jobs and research.",
        "jobs": [
            _j(
                "Embedded Systems Engineer",
                "Electronics, automotive, devices",
                2,
                2,
                "Hands-on design and testing; steady demand in devices and cars.",
            ),
            _j(
                "VLSI / Chip Design Engineer",
                "Semiconductors",
                3,
                2,
                "Specialised skills earn well; design cycles can be intense.",
            ),
            _j(
                "Telecom Network Engineer",
                "Telecom operators and vendors",
                2,
                2,
                "Network roll-outs and field work; some on-call duty.",
            ),
            _j(
                "Public-sector Engineer (via GATE / exams)",
                "Government, PSUs",
                2,
                4,
                "Stable, predictable hours and benefits; entry depends on competitive exams.",
            ),
            _j(
                "Software Engineer (embedded / product)",
                "Technology",
                3,
                3,
                "Electronics graduates often move into software roles with extra coding practice.",
            ),
        ],
    },
    {
        "id": "btech-mech",
        "name": "B.E. / B.Tech in Mechanical Engineering",
        "level": "undergraduate",
        "aliases": [
            "mechanical",
            "mech",
            "b.e",
            "b.tech",
            "btech",
            "engineering",
            "manufacturing",
            "automobile",
        ],
        "summary": "Mechanical graduates work in manufacturing, automotive, energy, and design. Plant and site roles are common early on.",
        "entry_path": "Campus placements in manufacturing and automotive, GATE for PSUs, and internships on the shop floor.",
        "further_study": "M.Tech or MS in design, thermal or manufacturing; MBA later for management routes; Six Sigma or CAD certifications.",
        "jobs": [
            _j(
                "Design Engineer (CAD)",
                "Automotive, machinery, aerospace",
                2,
                3,
                "Office-based design work; pay grows with specialisation.",
            ),
            _j(
                "Production / Plant Engineer",
                "Manufacturing",
                2,
                1,
                "Shift work and plant floor duties; good experience for management later.",
            ),
            _j(
                "Quality Engineer",
                "Manufacturing, automotive",
                2,
                2,
                "Process and audit work; steady demand.",
            ),
            _j(
                "Energy / Power Plant Engineer",
                "Power, oil and gas",
                3,
                2,
                "Strong pay in some plants; remote sites and rotations are common.",
            ),
            _j(
                "Engineering Manager (after experience)",
                "Manufacturing, engineering firms",
                3,
                2,
                "Leadership track; long hours near project deadlines.",
            ),
        ],
    },
    {
        "id": "btech-civil",
        "name": "B.E. / B.Tech in Civil Engineering",
        "level": "undergraduate",
        "aliases": [
            "civil",
            "construction",
            "structural",
            "b.e",
            "b.tech",
            "btech",
            "engineering",
            "infrastructure",
        ],
        "summary": "Civil graduates work on buildings, roads, and infrastructure. Site work is common early; design, consulting, and government roles offer more regular hours.",
        "entry_path": "Campus placements with construction firms, site internships, or GATE for public works and PSUs.",
        "further_study": "M.Tech in structural or geotechnical engineering; PMP or project management certifications; RERA and project-compliance knowledge helps in real estate.",
        "jobs": [
            _j(
                "Site Engineer",
                "Construction, real estate",
                2,
                1,
                "Long site hours and weekends during deadlines; strong hands-on experience.",
            ),
            _j(
                "Structural Designer",
                "Consulting, design firms",
                2,
                3,
                "Office-based design; pay grows with licences and experience.",
            ),
            _j(
                "Project Manager (construction)",
                "Construction, infrastructure",
                3,
                2,
                "Responsibility for budgets and timelines; busy during delivery.",
            ),
            _j(
                "Government Engineer (public works)",
                "Government, municipal bodies",
                2,
                4,
                "Stable hours and benefits; entry through exams or recruitment.",
            ),
        ],
    },
    {
        "id": "bsc",
        "name": "B.Sc (Physics, Chemistry, Maths, Biology, Statistics)",
        "level": "undergraduate",
        "aliases": [
            "bsc",
            "b.sc",
            "science",
            "physics",
            "chemistry",
            "mathematics",
            "maths",
            "biology",
            "statistics",
            "b.sc",
        ],
        "summary": "A B.Sc opens research, analytics, lab, and teaching paths. Most well-paid roles need a master's or a specialised skill set.",
        "entry_path": "Entrance tests for master's courses (for example CUET-PG or university tests), data or analytics bootcamps, or lab and quality roles straight after graduation.",
        "further_study": "M.Sc, MS or a data science diploma; certifications in analytics (Excel, SQL, Python); PhD for research careers.",
        "jobs": [
            _j(
                "Data Analyst",
                "Technology, finance, retail",
                2,
                3,
                "Strong demand; SQL and Excel skills open many doors.",
            ),
            _j(
                "Lab Analyst / QC Chemist",
                "Pharma, food, manufacturing",
                1,
                3,
                "Entry-level, regular hours; progress needs further study.",
            ),
            _j(
                "Research Scientist",
                "Universities, research labs",
                2,
                3,
                "Pay rises with a PhD; grants and funding shape job security.",
            ),
            _j(
                "Statistician / Actuarial Analyst",
                "Insurance, banking, government",
                3,
                3,
                "Actuarial exams raise pay; strong demand in insurance.",
            ),
            _j(
                "School or College Teacher",
                "Education",
                1,
                4,
                "Predictable hours and holidays; pay depends on institution and qualifications.",
            ),
        ],
    },
    {
        "id": "bcom",
        "name": "B.Com (Commerce)",
        "level": "undergraduate",
        "aliases": ["bcom", "b.com", "commerce", "accounts", "accounting", "finance"],
        "summary": "Commerce graduates often begin in accounts, banking, or sales, and move on to professional courses such as CA, CMA, or CS for stronger earning potential.",
        "entry_path": "Accounts and banking jobs straight after graduation; professional courses (CA, CMA, CS) run alongside work.",
        "further_study": "CA, CMA or CS; MBA with finance focus; GST and taxation certifications.",
        "jobs": [
            _j(
                "Accounts Executive",
                "All sectors",
                1,
                2,
                "Typical starting role; close-period hours can be long.",
            ),
            _j(
                "Bank Probationary Officer / Banking Associate",
                "Banks",
                2,
                3,
                "Recruitment exams; predictable hours and benefits.",
            ),
            _j(
                "Tax Consultant (after CA / CMA)",
                "Consulting, accounting firms",
                3,
                2,
                "Strong pay with professional qualifications; tax-season pressure.",
            ),
            _j(
                "Financial Analyst",
                "Corporates, banks",
                2,
                2,
                "Reporting and planning work; pay rises with experience.",
            ),
            _j(
                "Company Secretary (after CS)",
                "Corporates, compliance",
                2,
                3,
                "Regulatory and board work; steady demand.",
            ),
        ],
    },
    {
        "id": "bba",
        "name": "BBA (Bachelor of Business Administration)",
        "level": "undergraduate",
        "aliases": ["bba", "business administration", "management", "business"],
        "summary": "A BBA gives a general business base for sales, operations, marketing, and HR. Growth comes from specialising and from a later MBA.",
        "entry_path": "Campus placements in sales, operations, and marketing; internships build the record employers look for.",
        "further_study": "MBA or PGDM after a few years of work; certifications in digital marketing, analytics, or project management.",
        "jobs": [
            _j(
                "Sales Executive",
                "All sectors",
                1,
                1,
                "Targets and travel; strong earning potential for top sellers.",
            ),
            _j(
                "Marketing Executive",
                "Consumer brands, agencies",
                1,
                2,
                "Campaign deadlines; pay rises with specialisation.",
            ),
            _j(
                "Operations Executive",
                "Manufacturing, logistics, services",
                1,
                2,
                "Process and supplier work; steady path into management.",
            ),
            _j(
                "HR Executive",
                "All sectors",
                1,
                3,
                "Predictable hours; pay grows after a few years.",
            ),
            _j(
                "Business Analyst",
                "Technology, consulting, banking",
                2,
                3,
                "Requirements and reports; good route into product and tech roles.",
            ),
        ],
    },
    {
        "id": "mba",
        "name": "MBA / PGDM (Management)",
        "level": "postgraduate",
        "aliases": [
            "mba",
            "pgdm",
            "management",
            "post graduate management",
            "business school",
        ],
        "summary": "An MBA is a route into management, consulting, finance, and product roles. The pay jump depends heavily on the college, the specialisation, and the work experience you bring.",
        "entry_path": "Entrance tests (CAT, XAT, GMAT, or college tests) then campus placements; many people join after 2 to 5 years of work.",
        "further_study": "Specialisation (finance, marketing, operations); CFA or certifications in analytics; executive programmes later.",
        "jobs": [
            _j(
                "Management Consultant",
                "Consulting firms",
                4,
                1,
                "Top pay for strong performers; long hours and frequent travel.",
            ),
            _j(
                "Product Manager",
                "Technology and consumer products",
                4,
                2,
                "High ceiling; busy around launches.",
            ),
            _j(
                "Investment Banking Analyst",
                "Banking, finance",
                4,
                1,
                "Very high pay early; demanding hours.",
            ),
            _j(
                "Marketing Manager",
                "Consumer brands",
                3,
                2,
                "Campaign pressure; strong long-term pay.",
            ),
            _j(
                "Operations Manager",
                "Manufacturing, logistics",
                3,
                2,
                "Responsibility for teams and budgets; busy at peaks.",
            ),
            _j(
                "HR Business Partner",
                "All sectors",
                2,
                3,
                "Predictable hours; steady path to senior HR.",
            ),
        ],
    },
    {
        "id": "ca",
        "name": "Chartered Accountancy (CA)",
        "level": "professional",
        "aliases": [
            "ca",
            "chartered accountant",
            "chartered accountancy",
            "accountancy",
            "accounts",
            "audit",
        ],
        "summary": "CA is a long professional course with strong earnings once qualified. Audit and tax seasons are demanding, but the credential is respected across industries.",
        "entry_path": "CA Foundation, Intermediate and Final exams with articleship (paid training) at a firm, which can run alongside exams.",
        "further_study": "Specialisation in tax, audit, or finance; CFA or DISA; partnership or own-practice route later.",
        "jobs": [
            _j(
                "Audit Associate (Big Four or mid-size firm)",
                "Audit and assurance",
                3,
                1,
                "Strong start; audit season has very long hours.",
            ),
            _j(
                "Tax Consultant",
                "Tax practice",
                3,
                2,
                "Busy around tax deadlines; steady client work.",
            ),
            _j(
                "Corporate Finance Manager",
                "Corporates",
                3,
                3,
                "Predictable hours and good progression to CFO-track roles.",
            ),
            _j(
                "Own Practice / Partner",
                "Accounting practice",
                4,
                2,
                "Income depends on client base; high ceiling and more control.",
            ),
        ],
    },
    {
        "id": "mbbs",
        "name": "MBBS (Medicine)",
        "level": "professional",
        "aliases": ["mbbs", "medicine", "doctor", "medical", "ms surgery", "surgeon"],
        "summary": "Medicine is long training with a high social standing. Specialisation after MBBS adds years of study but raises earning potential and changes the work-life balance.",
        "entry_path": "NEET for MBBS admission (India), then internship; NEET-PG for MD or MS specialisation.",
        "further_study": "MD or MS (for example cardiology, radiology, dermatology); fellowships and super-specialisation.",
        "jobs": [
            _j(
                "General Physician (after MBBS)",
                "Clinics, hospitals",
                2,
                2,
                "Steady work; hours vary with clinic type.",
            ),
            _j(
                "Specialist Physician (after MD / MS)",
                "Hospitals, private practice",
                4,
                2,
                "High pay after specialisation; long training years.",
            ),
            _j(
                "Surgeon (after MS)",
                "Hospitals",
                4,
                1,
                "Very high pay for experienced surgeons; long and unpredictable hours.",
            ),
            _j(
                "Public-health Doctor",
                "Government health services",
                2,
                4,
                "Regular hours and benefits; postings can be remote.",
            ),
            _j(
                "Medical Researcher / Clinical Trials Doctor",
                "Pharma, research",
                3,
                3,
                "Regular research hours; strong demand for trained doctors.",
            ),
        ],
    },
    {
        "id": "bpharm",
        "name": "B.Pharm / Pharm.D (Pharmacy)",
        "level": "undergraduate",
        "aliases": [
            "pharmacy",
            "b.pharm",
            "bpharm",
            "pharm",
            "pharmd",
            "pharm.d",
            "pharmaceutical",
            "drug",
        ],
        "summary": "Pharmacy opens retail, hospital, manufacturing, and quality roles. Regulatory and quality careers are often steadier than retail pharmacy.",
        "entry_path": "Campus placements with pharma firms, retail and hospital pharmacy jobs, or GPAT for postgraduate study.",
        "further_study": "M.Pharm, GPAT, Pharm.D for clinical roles; regulatory affairs or quality assurance certifications.",
        "jobs": [
            _j(
                "Retail or Hospital Pharmacist",
                "Pharmacies, hospitals",
                1,
                2,
                "Shift work in hospitals; steady but modest pay early on.",
            ),
            _j(
                "Quality Assurance Executive",
                "Pharma manufacturing",
                2,
                2,
                "Regular plant hours; audits near inspection dates.",
            ),
            _j(
                "Regulatory Affairs Associate",
                "Pharma companies",
                3,
                3,
                "Documentation and approvals; strong demand for regulatory skills.",
            ),
            _j(
                "Clinical Research Associate",
                "Pharma, CROs",
                3,
                2,
                "Travel to trial sites; pay strong with experience.",
            ),
        ],
    },
    {
        "id": "nursing",
        "name": "B.Sc Nursing / GNM (Nursing)",
        "level": "undergraduate",
        "aliases": [
            "nursing",
            "nurse",
            "bsc nursing",
            "b.sc nursing",
            "gnm",
            "healthcare",
            "patient care",
        ],
        "summary": "Nursing has steady demand in hospitals at home and abroad. Shift work is standard, but specialisation and overseas roles can improve pay.",
        "entry_path": "Nursing entrance exams and direct hospital recruitment after the course; registration with the nursing council is needed.",
        "further_study": "Specialisation (critical care, paediatrics, oncology); nurse educator or nurse manager courses.",
        "jobs": [
            _j(
                "Staff Nurse (hospital)",
                "Hospitals",
                1,
                1,
                "Shift work including nights and weekends.",
            ),
            _j(
                "Critical Care / ICU Nurse",
                "Hospitals",
                2,
                1,
                "Higher pay for specialised skills; intense shifts.",
            ),
            _j(
                "Nurse Educator",
                "Nursing colleges",
                2,
                3,
                "Regular hours and holidays; needs a postgraduate qualification.",
            ),
            _j(
                "Overseas Nurse",
                "International hospitals",
                3,
                2,
                "Higher pay abroad; requires licensing exams.",
            ),
        ],
    },
    {
        "id": "hotel",
        "name": "Hotel Management (BHM / diploma)",
        "level": "undergraduate",
        "aliases": [
            "hotel management",
            "hotel",
            "bhm",
            "ihm",
            "hospitality",
            "catering",
            "culinary",
            "restaurant",
            "chef",
            "cooking",
            "tourism",
            "front office",
            "housekeeping",
        ],
        "summary": "Hotel management covers front office, food and beverage, housekeeping, and revenue. Shifts and weekends are common, but senior roles pay well and can take you overseas.",
        "entry_path": "BHM or diploma at an Institute of Hotel Management (entrance through NCHMCT JEE in India), then campus placements with hotel chains, cruise lines, and airlines.",
        "further_study": "MBA in hospitality, revenue management certifications, culinary or patisserie courses, and language skills for overseas postings.",
        "jobs": [
            _j(
                "Front Office Executive",
                "Hotels",
                1,
                1,
                "Entry role; shift work including nights and weekends.",
            ),
            _j(
                "Food & Beverage Manager",
                "Hotels, restaurants",
                2,
                1,
                "Busy service hours; strong responsibility for costs and staff.",
            ),
            _j(
                "Executive Chef",
                "Hotels, resorts, restaurants",
                3,
                1,
                "Top chefs earn well; kitchen hours are long.",
            ),
            _j(
                "Revenue Manager",
                "Hotel chains",
                3,
                2,
                "Data and pricing work; strong pay with analytics skills and fewer night shifts.",
            ),
            _j(
                "Cruise Ship or Airline Catering Crew",
                "Cruise lines, airlines",
                2,
                1,
                "Strong pay and travel; long contracts away from home.",
            ),
            _j(
                "Event Manager",
                "Events, weddings, corporate hospitality",
                2,
                1,
                "Weekend and event-day work; freelance income can vary.",
            ),
            _j(
                "Hotel General Manager (after experience)",
                "Hotels, resorts",
                4,
                2,
                "Top management pay after many years; responsible for the whole property.",
            ),
        ],
    },
    {
        "id": "llb",
        "name": "LLB (Law)",
        "level": "undergraduate",
        "aliases": [
            "law",
            "llb",
            "lawyer",
            "advocate",
            "legal",
            "corporate law",
            "litigation",
        ],
        "summary": "Law leads to litigation, corporate, and in-house roles. Pay in litigation grows slowly at first; corporate and in-house work starts higher.",
        "entry_path": "CLAT or AILET for NLU programmes (India), or direct admission to private law colleges; bar registration to practise.",
        "further_study": "LLM; specialisation in IP, tax, or arbitration; certifications in compliance or data privacy.",
        "jobs": [
            _j(
                "Corporate Lawyer",
                "Law firms, corporates",
                3,
                1,
                "Strong pay; long hours during deals.",
            ),
            _j(
                "In-house Counsel",
                "Corporates",
                3,
                3,
                "Predictable hours compared to law firms; good progression.",
            ),
            _j(
                "Litigation Lawyer",
                "Courts, chambers",
                2,
                2,
                "Income grows slowly at first; irregular court hours.",
            ),
            _j(
                "Compliance Officer",
                "Banks, financial services",
                2,
                3,
                "Regulatory work; steady demand.",
            ),
            _j(
                "Judicial Services Officer (after exams)",
                "Courts, government",
                2,
                4,
                "Stable pay and hours; entry through competitive exams.",
            ),
        ],
    },
    {
        "id": "barch",
        "name": "B.Arch (Architecture)",
        "level": "undergraduate",
        "aliases": ["architecture", "b.arch", "barch", "architect", "architectural"],
        "summary": "Architecture pays modestly at the start and rewards licensing and experience. Deadlines are intense, and senior roles can bring strong income through practice ownership.",
        "entry_path": "NATA or JEE Paper 2 for admission (India), then architectural firm internships.",
        "further_study": "M.Arch, urban design, sustainable design, and BIM or software skills; licensing as a registered architect.",
        "jobs": [
            _j(
                "Junior Architect",
                "Architecture firms",
                1,
                1,
                "Deadline-driven; modest start.",
            ),
            _j(
                "Urban Designer / Planner",
                "Government, consultancies",
                2,
                3,
                "Predictable hours; long-term projects.",
            ),
            _j(
                "Architect (licensed, practising)",
                "Architecture practice",
                3,
                2,
                "Income grows with licensing and client base.",
            ),
            _j(
                "Own Practice Principal",
                "Architecture practice",
                4,
                1,
                "High ceiling; business and client pressure.",
            ),
        ],
    },
    {
        "id": "bed",
        "name": "B.Ed (Teaching)",
        "level": "undergraduate",
        "aliases": [
            "b.ed",
            "bed",
            "teaching",
            "teacher",
            "education",
            "school teacher",
            "tutor",
        ],
        "summary": "Teaching offers predictable hours and holidays. Pay depends on the school type and your qualifications, and it grows more in private international schools and higher education.",
        "entry_path": "B.Ed after a graduate degree, then school recruitment or teacher eligibility exams (TET/CTET in India).",
        "further_study": "M.Ed, NET/SET for college teaching, and specialised teaching certifications or training.",
        "jobs": [
            _j(
                "School Teacher (government)",
                "Government schools",
                2,
                4,
                "Stable hours, holidays, and benefits.",
            ),
            _j(
                "School Teacher (private / international)",
                "Private schools",
                2,
                3,
                "Good hours; pay varies a lot by school.",
            ),
            _j(
                "College Lecturer",
                "Colleges, universities",
                2,
                3,
                "Regular teaching loads; research adds to the workload.",
            ),
            _j(
                "Corporate Trainer",
                "Companies, training firms",
                3,
                2,
                "Travel and on-site training; strong pay for specialist subjects.",
            ),
        ],
    },
    {
        "id": "iti",
        "name": "ITI / Polytechnic Diploma (Technical trades)",
        "level": "diploma",
        "aliases": [
            "iti",
            "diploma",
            "polytechnic",
            "trade",
            "electrician",
            "technician",
            "welding",
            "machinist",
        ],
        "summary": "Technical diplomas lead to skilled trades and technician roles with good demand. Experience and certifications raise pay quickly.",
        "entry_path": "Admission to ITI or polytechnic; campus or direct hiring in manufacturing, power, and maintenance.",
        "further_study": "Lateral entry into B.Tech; industry certifications (for example electrical or PLC); supervisor and maintenance courses.",
        "jobs": [
            _j(
                "Technician (maintenance / production)",
                "Manufacturing, plants",
                1,
                1,
                "Shift work; steady demand across industries.",
            ),
            _j(
                "Electrician / Electrical Technician",
                "Construction, plants, services",
                1,
                2,
                "Jobs are everywhere; self-employment is common.",
            ),
            _j(
                "Supervisor / Shift In-charge",
                "Manufacturing",
                2,
                1,
                "Leadership on the floor; long shifts.",
            ),
            _j(
                "Automation / PLC Technician",
                "Manufacturing, automation",
                2,
                2,
                "Skill-based pay; certifications help.",
            ),
        ],
    },
    {
        "id": "design",
        "name": "Design (B.Des / BFA, fashion, graphic, UX)",
        "level": "undergraduate",
        "aliases": [
            "design",
            "b.des",
            "bdes",
            "bfa",
            "fashion",
            "graphic",
            "ux",
            "animation",
        ],
        "summary": "Design work ranges from freelance and agency roles to product design in technology. Strong portfolios matter more than the degree.",
        "entry_path": "Portfolio-based admissions (NID, UCEED, NIFT entrance tests in India), then internships at agencies and product teams.",
        "further_study": "Specialisation in UX research or motion; product design certifications; MDes.",
        "jobs": [
            _j(
                "Graphic Designer",
                "Agencies, brands",
                1,
                2,
                "Deadlines and client changes; pay grows with a strong portfolio.",
            ),
            _j(
                "UI/UX Designer",
                "Technology, product companies",
                3,
                3,
                "Strong pay in product companies; steady hours.",
            ),
            _j(
                "Fashion Designer",
                "Fashion houses, retail",
                2,
                1,
                "Seasonal peaks; strong growth with a known brand.",
            ),
            _j(
                "Freelance Designer",
                "Self-employed",
                2,
                2,
                "Flexible hours; income depends on clients.",
            ),
        ],
    },
    {
        "id": "bjmc",
        "name": "Journalism & Mass Communication",
        "level": "undergraduate",
        "aliases": [
            "journalism",
            "mass communication",
            "bjmc",
            "media",
            "communication",
            "reporter",
            "content",
        ],
        "summary": "Media careers are competitive and pay modestly at first. Digital content, PR, and corporate communication can offer better pay and steadier hours.",
        "entry_path": "Internships at newsrooms and agencies; portfolio building with digital content.",
        "further_study": "PG diploma in digital media, PR, or data journalism; certifications in SEO and analytics.",
        "jobs": [
            _j(
                "Reporter / Journalist",
                "News media",
                1,
                1,
                "Irregular hours; modest pay early on.",
            ),
            _j(
                "Content Strategist",
                "Digital media, brands",
                2,
                3,
                "Predictable hours; pay grows with analytics skills.",
            ),
            _j(
                "PR / Corporate Communications Manager",
                "Corporates, agencies",
                3,
                2,
                "Strong pay; crisis periods are demanding.",
            ),
            _j(
                "Video Producer / Editor",
                "Media, brands",
                2,
                2,
                "Project deadlines; freelance work is common.",
            ),
        ],
    },
]

_BY_ID = {q["id"]: q for q in QUALIFICATIONS}
PRIORITIES = ("balanced", "wealth", "balance")


def _sort_key(job, priority):
    if priority == "wealth":
        return (job["earning"], job["balance"])
    if priority == "balance":
        return (job["balance"], job["earning"])
    return (job["earning"] + job["balance"], job["earning"])


def _describe(job):
    return {
        **job,
        "earning_label": EARNING_LABELS[job["earning"]],
        "balance_label": BALANCE_LABELS[job["balance"]],
    }


def _check_priority(priority):
    if priority not in PRIORITIES:
        raise ValueError(f"priority must be one of {', '.join(PRIORITIES)}")


def list_qualifications():
    return [
        {"id": q["id"], "name": q["name"], "level": q["level"]} for q in QUALIFICATIONS
    ]


def guide(qualification_id, priority="balanced"):
    _check_priority(priority)
    q = _BY_ID.get(qualification_id)
    if q is None:
        raise KeyError(qualification_id)
    jobs = sorted(q["jobs"], key=lambda j: _sort_key(j, priority), reverse=True)
    return {
        "id": q["id"],
        "name": q["name"],
        "level": q["level"],
        "summary": q["summary"],
        "entry_path": q["entry_path"],
        "further_study": q["further_study"],
        "priority": priority,
        "jobs": [_describe(j) for j in jobs],
        "disclaimer": DISCLAIMER,
    }


def _has_word(text, phrase):
    return (
        re.search(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])", text)
        is not None
    )


def search(query, priority="balanced", limit=5):
    """Qualifications matching the query text, best match first.

    A qualification scores on its longest alias found in the query as whole words
    (tier 2), or else on a query word found inside one of its aliases (tier 1).
    Whole-phrase matches always rank above word matches, and longer phrases rank
    above shorter ones. "hotel management" returns hotel management first, then
    other management courses as related options.
    """
    _check_priority(priority)
    text = " ".join((query or "").lower().replace("/", " ").replace(",", " ").split())
    if not text:
        return []
    words = [w for w in text.split() if len(w) > 2]

    def best_match(q):
        whole = [len(a) for a in q["aliases"] if _has_word(text, a)]
        if whole:
            return (2, max(whole))
        if any(
            w == a or (len(w) >= 4 and w in a.split())
            for a in q["aliases"]
            for w in words
        ):
            return (1, 0)
        return (0, 0)

    scored = []
    for q in QUALIFICATIONS:
        tier, length = best_match(q)
        if tier:
            scored.append(((tier, length), q["id"]))
    scored.sort(key=lambda item: (-item[0][0], -item[0][1], item[1]))
    return [guide(qid, priority) for _, qid in scored[:limit]]


def rank_careers(priority="wealth", limit=10):
    """Careers across all qualifications, ranked by the chosen priority."""
    _check_priority(priority)
    rows = []
    for q in QUALIFICATIONS:
        for job in q["jobs"]:
            rows.append(
                {
                    "qualification": q["name"],
                    "qualification_id": q["id"],
                    **_describe(job),
                }
            )
    rows.sort(key=lambda j: _sort_key(j, priority), reverse=True)
    return rows[:limit]
