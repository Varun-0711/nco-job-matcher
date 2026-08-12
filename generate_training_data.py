import json, random

JOBS = [
    # IT
    {"code":"2512","title":"Software Engineer","query_templates":[
        "Designs and develops software applications using Python and Java, writes unit tests, and collaborates with product teams to deliver features on schedule. Works in an agile environment and participates in code reviews to ensure quality.",
        "Builds scalable backend services, debugs production issues, and implements REST APIs. Uses Git for version control and Docker for containerization.",
        "Develops and maintains enterprise software systems, translates business requirements into technical solutions, and mentors junior developers. Proficient in object-oriented design and CI/CD pipelines.",
    ],"negatives":["Web Developer","Data Engineer","DevOps Engineer","QA Engineer","Systems Analyst"]},
    {"code":"2513","title":"Web Developer","query_templates":[
        "Creates and maintains websites and web applications using HTML, CSS, JavaScript, and React. Collaborates with UX designers to implement responsive interfaces and ensures cross-browser compatibility.",
        "Builds front-end components for e-commerce platforms, optimizes page load performance, and integrates third-party APIs. Works with webpack and npm in a fast-paced startup environment.",
        "Develops interactive web pages, writes clean semantic HTML, and styles components using CSS frameworks. Tests across devices and browsers to ensure consistent user experience.",
    ],"negatives":["Software Engineer","UI/UX Designer","Full Stack Developer","Mobile App Developer","Front-End Engineer"]},
    {"code":"2521","title":"Database Administrator","query_templates":[
        "Manages and maintains relational databases including MySQL and PostgreSQL, performs query optimization, and implements backup and recovery procedures. Monitors database performance and resolves bottlenecks.",
        "Designs database schemas, manages user access controls, and ensures data integrity across production systems. Collaborates with developers to optimize slow queries.",
        "Administers cloud-based databases on AWS RDS, automates routine maintenance tasks using scripts, and ensures high availability through replication strategies.",
    ],"negatives":["Data Engineer","Data Analyst","Systems Administrator","Software Engineer","Data Warehouse Specialist"]},
    {"code":"2522","title":"Systems Administrator","query_templates":[
        "Manages and maintains Linux and Windows servers, configures network infrastructure, and monitors system health using tools like Nagios. Handles user account management and access control.",
        "Installs and configures server software, manages virtualization environments using VMware, and responds to system outages. Implements security patches and maintains documentation.",
        "Oversees on-premises and cloud infrastructure, automates deployment tasks using Ansible, and ensures 99.9% system uptime. Provides tier-2 technical support to end users.",
    ],"negatives":["Network Engineer","DevOps Engineer","Database Administrator","IT Support Specialist","Cloud Architect"]},
    {"code":"2511","title":"Data Analyst","query_templates":[
        "Analyzes large datasets using SQL and Python, creates dashboards in Tableau and Power BI, and presents insights to business stakeholders. Identifies trends and anomalies to support data-driven decisions.",
        "Collects, cleans, and interprets structured and unstructured data, builds KPI reports, and automates recurring analysis tasks. Works closely with marketing and operations teams.",
        "Queries production databases, performs statistical analysis, and generates weekly performance reports. Uses Excel pivot tables and Pandas for exploratory data analysis.",
    ],"negatives":["Data Scientist","Business Intelligence Developer","Data Engineer","Financial Analyst","Machine Learning Engineer"]},
    {"code":"2523","title":"Network Engineer","query_templates":[
        "Designs and implements enterprise network infrastructure, configures routers and switches using Cisco IOS, and troubleshoots connectivity issues. Ensures network security through firewall policies and VPN setup.",
        "Manages LAN/WAN environments, monitors network traffic with Wireshark and SolarWinds, and performs capacity planning. Coordinates with ISPs and vendors for circuit provisioning.",
        "Deploys SD-WAN solutions, configures BGP and OSPF routing protocols, and maintains network documentation. Responds to escalated incidents and performs root cause analysis.",
    ],"negatives":["Systems Administrator","Cloud Architect","IT Security Analyst","Telecommunications Engineer","DevOps Engineer"]},
    {"code":"2514","title":"DevOps Engineer","query_templates":[
        "Builds and maintains CI/CD pipelines using Jenkins and GitHub Actions, manages Kubernetes clusters, and automates infrastructure provisioning with Terraform. Bridges the gap between development and operations teams.",
        "Implements containerized deployments using Docker, monitors applications with Prometheus and Grafana, and manages cloud resources on AWS. Ensures rapid and reliable software delivery.",
        "Automates build and release processes, manages secrets and configuration using Vault, and participates in on-call rotations to resolve production incidents.",
    ],"negatives":["Systems Administrator","Software Engineer","Cloud Architect","Site Reliability Engineer","Platform Engineer"]},
    {"code":"2519","title":"Data Scientist","query_templates":[
        "Develops machine learning models using Python, scikit-learn, and TensorFlow, performs feature engineering, and evaluates model performance. Communicates findings through visualizations and reports to non-technical stakeholders.",
        "Applies statistical modeling and deep learning techniques to solve business problems, experiments with model architectures, and deploys solutions to production APIs.",
        "Builds predictive models for customer churn and demand forecasting, conducts A/B test analysis, and collaborates with data engineers to productionize ML pipelines.",
    ],"negatives":["Data Analyst","Machine Learning Engineer","Research Scientist","Business Intelligence Developer","Statistician"]},
    {"code":"2515","title":"IT Security Analyst","query_templates":[
        "Monitors network traffic for threats, investigates security incidents, and conducts vulnerability assessments using tools like Nessus and Splunk. Implements security policies and ensures regulatory compliance.",
        "Performs penetration testing, analyzes malware samples, and responds to cybersecurity incidents. Maintains SIEM dashboards and produces threat intelligence reports.",
        "Reviews system logs for anomalous activity, manages endpoint protection platforms, and trains staff on phishing awareness. Coordinates with vendors to remediate vulnerabilities.",
    ],"negatives":["Network Engineer","Systems Administrator","Ethical Hacker","Compliance Officer","Digital Forensics Analyst"]},
    {"code":"2516","title":"Machine Learning Engineer","query_templates":[
        "Builds and deploys production-grade ML models, optimizes inference pipelines, and collaborates with data scientists to take models from prototype to scale. Proficient in PyTorch, MLflow, and Kubeflow.",
        "Designs model serving infrastructure, implements feature stores, and monitors model drift in production. Works on NLP and computer vision systems.",
        "Converts research prototypes into scalable ML services, writes efficient data preprocessing pipelines, and automates model retraining workflows.",
    ],"negatives":["Data Scientist","Software Engineer","AI Research Scientist","Data Engineer","Deep Learning Researcher"]},

    # Healthcare
    {"code":"2221","title":"Registered Nurse","query_templates":[
        "Provides direct patient care, administers medications, monitors vital signs, and coordinates with physicians to develop and implement care plans. Works in a hospital ward managing 6-8 patients per shift.",
        "Conducts patient assessments, performs wound dressings, inserts IV lines, and educates patients and families on post-discharge care. Documents all clinical observations in the EMR system.",
        "Administers prescribed treatments, responds to patient emergencies, collaborates with multidisciplinary teams, and ensures infection control protocols are followed.",
    ],"negatives":["Medical Laboratory Technician","Pharmacist","Physiotherapist","Licensed Practical Nurse","Clinical Nurse Specialist"]},
    {"code":"2211","title":"Physician","query_templates":[
        "Diagnoses and treats medical conditions, prescribes medications, interprets diagnostic tests, and refers patients to specialists. Conducts ward rounds and manages complex cases in a tertiary hospital.",
        "Performs physical examinations, reviews medical histories, orders laboratory and imaging investigations, and develops evidence-based treatment plans for outpatients.",
        "Manages chronic disease patients, coordinates multidisciplinary care, and stays current with clinical guidelines. Supervises resident doctors and medical students.",
    ],"negatives":["Registered Nurse","Pharmacist","Physician Assistant","Surgeon","Radiologist"]},
    {"code":"3212","title":"Medical Laboratory Technician","query_templates":[
        "Performs clinical laboratory tests including blood counts, urinalysis, and microbiological cultures, calibrates instruments, and reports results to clinicians. Follows strict quality control protocols.",
        "Processes biological specimens, operates automated analyzers, and maintains laboratory equipment. Ensures accurate and timely test results in a busy hospital pathology lab.",
        "Conducts biochemistry and haematology tests, participates in external quality assurance programs, and troubleshoots equipment malfunctions.",
    ],"negatives":["Registered Nurse","Pharmacist","Radiographer","Biomedical Scientist","Phlebotomist"]},
    {"code":"2213","title":"Pharmacist","query_templates":[
        "Dispenses prescription medications, counsels patients on drug interactions and dosage, and reviews medication orders for appropriateness. Manages pharmacy inventory and ensures compliance with regulations.",
        "Verifies prescriptions, provides clinical pharmacy services in hospital wards, monitors patient drug therapy, and collaborates with physicians on medication management.",
        "Compounds medications, advises on over-the-counter products, and conducts medication reconciliation for admitted patients.",
    ],"negatives":["Registered Nurse","Medical Laboratory Technician","Pharmacy Technician","Clinical Pharmacologist","Drug Safety Analyst"]},
    {"code":"2264","title":"Physiotherapist","query_templates":[
        "Assesses and treats patients with musculoskeletal and neurological conditions, designs individualized rehabilitation programs, and uses modalities such as ultrasound and TENS. Documents patient progress and adjusts treatment plans.",
        "Conducts post-operative rehabilitation, teaches patients therapeutic exercises, and collaborates with occupational therapists to restore functional independence.",
        "Treats sports injuries, performs manual therapy techniques, and educates athletes on injury prevention strategies.",
    ],"negatives":["Occupational Therapist","Registered Nurse","Chiropractor","Sports Medicine Physician","Rehabilitation Counsellor"]},
    {"code":"2212","title":"Surgeon","query_templates":[
        "Performs surgical procedures, pre-operative assessments, and post-operative care. Collaborates with anaesthesiologists and surgical nurses in the operating theatre.",
        "Conducts elective and emergency operations, manages surgical complications, and supervises surgical trainees. Specializes in minimally invasive laparoscopic techniques.",
        "Evaluates surgical candidates, explains risks and benefits of procedures to patients, and leads operating theatre teams to ensure safe surgical outcomes.",
    ],"negatives":["Physician","Anaesthesiologist","Radiologist","Orthopaedic Technician","Surgical Nurse"]},
    {"code":"2261","title":"Radiographer","query_templates":[
        "Operates X-ray, CT, and MRI equipment to produce diagnostic images, positions patients correctly, and ensures radiation safety protocols are followed. Reviews image quality before submission to radiologists.",
        "Performs diagnostic imaging procedures, maintains imaging equipment, and injects contrast media for enhanced scans. Works in a fast-paced hospital radiology department.",
        "Conducts fluoroscopy and ultrasound examinations, maintains patient records, and assists radiologists during interventional procedures.",
    ],"negatives":["Radiologist","Medical Laboratory Technician","Nuclear Medicine Technologist","Sonographer","Biomedical Engineer"]},
    {"code":"2230","title":"Dentist","query_templates":[
        "Examines teeth and gums, diagnoses oral conditions, performs fillings, extractions, and root canal treatments, and advises patients on oral hygiene. Manages a private dental clinic.",
        "Executes preventive and restorative dental procedures, takes dental X-rays, and fits crowns and bridges. Works with dental nurses and hygienists.",
        "Treats patients with periodontal disease, performs minor oral surgery, and provides cosmetic dental services including whitening and veneers.",
    ],"negatives":["Orthodontist","Dental Technician","Oral Surgeon","Dental Hygienist","Maxillofacial Surgeon"]},

    # Finance
    {"code":"2411","title":"Accountant","query_templates":[
        "Prepares financial statements, manages general ledger accounts, performs month-end closing activities, and ensures compliance with accounting standards. Uses SAP and QuickBooks.",
        "Reconciles bank accounts, processes accounts payable and receivable, and assists in external audits. Maintains accurate financial records for a manufacturing company.",
        "Conducts variance analysis, prepares tax returns, and provides financial recommendations to management. Proficient in IFRS and local tax regulations.",
    ],"negatives":["Financial Analyst","Auditor","Tax Consultant","Bookkeeper","Management Accountant"]},
    {"code":"2412","title":"Financial Analyst","query_templates":[
        "Analyzes financial data, builds financial models in Excel, and prepares investment reports and valuation analyses. Tracks market trends and advises portfolio managers.",
        "Evaluates company financials, conducts DCF and comparable company analyses, and presents findings to senior management. Works in a corporate finance team.",
        "Monitors budget variances, forecasts revenue and costs, and builds scenario models for strategic planning. Collaborates with accounting and operations teams.",
    ],"negatives":["Accountant","Investment Banker","Credit Analyst","Business Analyst","Risk Analyst"]},
    {"code":"2413","title":"Auditor","query_templates":[
        "Plans and executes internal and external audit engagements, assesses internal controls, and identifies financial risks. Documents findings and prepares audit reports for management.",
        "Reviews financial statements for accuracy, tests compliance with policies and regulations, and recommends process improvements. Manages audit teams during fieldwork.",
        "Conducts IT audits, operational audits, and risk-based audits. Uses ACL and IDEA data analytics software to test large transaction populations.",
    ],"negatives":["Accountant","Financial Analyst","Compliance Officer","Forensic Accountant","Internal Controller"]},
    {"code":"2421","title":"Investment Banker","query_templates":[
        "Advises clients on mergers and acquisitions, capital raising transactions, and IPOs. Builds detailed financial models, coordinates due diligence, and pitches to C-suite executives.",
        "Structures debt and equity transactions, negotiates deal terms, and manages relationships with institutional investors. Works long hours in a high-pressure investment bank environment.",
        "Prepares pitch books, conducts valuation analyses, and coordinates with legal counsels and accountants during complex cross-border transactions.",
    ],"negatives":["Financial Analyst","Asset Manager","Credit Analyst","Equity Research Analyst","Corporate Treasurer"]},
    {"code":"2414","title":"Credit Analyst","query_templates":[
        "Assesses creditworthiness of loan applicants, analyzes financial statements and cash flows, and prepares credit proposals for approval. Monitors existing loan portfolios.",
        "Evaluates corporate and retail credit risk, assigns credit ratings, and recommends loan structures. Uses banking credit systems and Excel models.",
        "Conducts due diligence on borrower financials, assesses collateral, and prepares credit memorandums for credit committee review.",
    ],"negatives":["Financial Analyst","Risk Analyst","Accountant","Loan Officer","Underwriter"]},
    {"code":"2415","title":"Risk Analyst","query_templates":[
        "Identifies and quantifies financial and operational risks, develops risk models, and prepares risk reports for senior management. Works in a bank's risk management department.",
        "Monitors market, credit, and liquidity risks, conducts stress testing, and ensures compliance with Basel regulatory requirements.",
        "Analyses risk exposures in investment portfolios, performs scenario analysis, and recommends hedging strategies to minimize losses.",
    ],"negatives":["Financial Analyst","Compliance Officer","Quantitative Analyst","Actuary","Insurance Underwriter"]},
    {"code":"2416","title":"Actuary","query_templates":[
        "Uses statistical models to assess insurance risk, prices insurance products, and calculates reserves. Works with large datasets and actuarial software such as AXIS and MoSes.",
        "Develops mortality and morbidity tables, performs asset-liability matching analysis, and provides actuarial due diligence for mergers and acquisitions.",
        "Models catastrophic risk scenarios for a reinsurance company, prepares regulatory solvency reports, and advises underwriters on pricing strategy.",
    ],"negatives":["Risk Analyst","Statistician","Financial Analyst","Insurance Underwriter","Quantitative Analyst"]},

    # Education
    {"code":"2320","title":"Secondary School Teacher","query_templates":[
        "Plans and delivers lessons according to the national curriculum, assesses student progress through tests and projects, and communicates with parents regarding student performance. Manages a classroom of 30 students.",
        "Teaches mathematics and science to students aged 13-18, develops engaging teaching materials, and provides extra support to struggling learners.",
        "Designs lesson plans, uses interactive whiteboards and digital tools, grades assignments, and participates in school development programs.",
    ],"negatives":["Primary School Teacher","Lecturer","Tutor","Curriculum Developer","School Counsellor"]},
    {"code":"2310","title":"University Lecturer","query_templates":[
        "Delivers lectures and tutorials for undergraduate and postgraduate students, conducts academic research, and publishes findings in peer-reviewed journals. Serves on faculty committees.",
        "Teaches advanced courses in computer science, supervises student dissertations, and applies for research grants. Engages in knowledge transfer activities with industry partners.",
        "Develops course curriculum, facilitates seminars, marks examinations, and provides academic advising to students. Active member of professional academic associations.",
    ],"negatives":["Secondary School Teacher","Research Scientist","Academic Researcher","Training Instructor","Corporate Trainer"]},
    {"code":"2351","title":"Curriculum Developer","query_templates":[
        "Designs educational curricula and instructional materials, evaluates existing programs for effectiveness, and aligns content with learning outcomes and standards.",
        "Develops e-learning modules, creates assessment frameworks, and collaborates with subject matter experts to produce training content for a corporate learning platform.",
        "Reviews and updates course content, conducts needs assessments, and applies instructional design models such as ADDIE to create engaging educational programs.",
    ],"negatives":["University Lecturer","Training Coordinator","Instructional Designer","Educational Psychologist","Secondary School Teacher"]},
    {"code":"2352","title":"School Counsellor","query_templates":[
        "Provides individual and group counselling to students, addresses social-emotional issues, and coordinates with teachers and parents to support student wellbeing.",
        "Assists students with career planning, processes referrals for mental health support, and implements school-wide counselling programs and workshops.",
        "Conducts psychosocial assessments, helps students develop coping skills, and liaises with external mental health services for students requiring intensive support.",
    ],"negatives":["Educational Psychologist","Social Worker","Secondary School Teacher","Career Advisor","Clinical Psychologist"]},

    # Engineering
    {"code":"2141","title":"Civil Engineer","query_templates":[
        "Designs infrastructure projects including roads, bridges, and drainage systems, prepares engineering drawings using AutoCAD, and oversees construction activities on site.",
        "Conducts structural analysis, manages construction contractors, and ensures projects comply with safety standards and local building regulations.",
        "Prepares project specifications, estimates costs, and liaises with government authorities for approvals. Uses STAAD.Pro and Revit for structural modelling.",
    ],"negatives":["Structural Engineer","Quantity Surveyor","Architect","Construction Manager","Geotechnical Engineer"]},
    {"code":"2142","title":"Mechanical Engineer","query_templates":[
        "Designs and tests mechanical components and systems, creates 3D models using SolidWorks and CATIA, and performs finite element analysis to validate designs.",
        "Oversees manufacturing processes, troubleshoots equipment failures, and improves production efficiency through design modifications.",
        "Develops product prototypes, conducts thermal and stress analysis, and collaborates with manufacturing teams to ensure design feasibility.",
    ],"negatives":["Industrial Engineer","Electrical Engineer","Manufacturing Engineer","Automotive Engineer","HVAC Engineer"]},
    {"code":"2143","title":"Electrical Engineer","query_templates":[
        "Designs electrical systems for commercial and industrial facilities, prepares single-line diagrams and cable schedules, and commissions electrical equipment.",
        "Develops power distribution designs, performs load calculations, and ensures compliance with electrical standards such as IEC and NEC.",
        "Designs control panels, selects electrical components, and conducts site inspections during construction phases. Proficient in ETAP and AutoCAD Electrical.",
    ],"negatives":["Electronics Engineer","Mechanical Engineer","Instrumentation Engineer","Power Systems Engineer","Electrical Technician"]},
    {"code":"2144","title":"Chemical Engineer","query_templates":[
        "Designs chemical processes and equipment, optimizes production parameters, and ensures safe handling of hazardous materials in a petrochemical plant.",
        "Conducts process simulations using Aspen Plus, scale-up laboratory processes to industrial scale, and prepares process flow diagrams and P&IDs.",
        "Monitors reactor performance, troubleshoots process deviations, and implements process improvements to reduce waste and energy consumption.",
    ],"negatives":["Process Engineer","Environmental Engineer","Materials Engineer","Chemical Technician","Petroleum Engineer"]},
    {"code":"2145","title":"Environmental Engineer","query_templates":[
        "Assesses environmental impact of industrial projects, designs waste treatment systems, and ensures compliance with environmental regulations and permits.",
        "Conducts air quality and noise monitoring, prepares environmental impact assessments, and develops remediation plans for contaminated land.",
        "Manages wastewater treatment plant operations, monitors effluent quality, and liaises with regulatory authorities on compliance matters.",
    ],"negatives":["Chemical Engineer","Environmental Scientist","Geotechnical Engineer","Health and Safety Officer","Sustainability Manager"]},
    {"code":"2151","title":"Architect","query_templates":[
        "Designs buildings and spaces that meet functional and aesthetic requirements, prepares architectural drawings using Revit and AutoCAD, and coordinates with structural and MEP engineers.",
        "Develops design concepts for residential and commercial projects, presents proposals to clients, and manages the design process from concept to construction.",
        "Prepares detailed construction drawings, specifies materials and finishes, and conducts site visits to ensure construction adherence to design intent.",
    ],"negatives":["Civil Engineer","Interior Designer","Urban Planner","Construction Manager","Landscape Architect"]},
    {"code":"2146","title":"Industrial Engineer","query_templates":[
        "Analyses and improves manufacturing processes, designs efficient workstation layouts, and implements lean manufacturing and Six Sigma methodologies.",
        "Conducts time-and-motion studies, optimizes supply chain operations, and develops standard operating procedures for production lines.",
        "Uses simulation software to model production systems, identifies bottlenecks, and recommends process improvements to reduce cycle time and cost.",
    ],"negatives":["Mechanical Engineer","Operations Manager","Quality Engineer","Manufacturing Engineer","Logistics Analyst"]},

    # Logistics and Supply Chain
    {"code":"3331","title":"Logistics Coordinator","query_templates":[
        "Coordinates inbound and outbound shipments, tracks cargo movement, and liaises with freight forwarders and customs brokers to ensure timely delivery.",
        "Manages transportation bookings, monitors delivery schedules, and resolves shipment exceptions. Uses TMS software and Excel for tracking and reporting.",
        "Prepares shipping documents including bills of lading and commercial invoices, coordinates with warehouses, and communicates with overseas agents.",
    ],"negatives":["Supply Chain Analyst","Warehouse Supervisor","Freight Forwarder","Import/Export Specialist","Procurement Officer"]},
    {"code":"3332","title":"Warehouse Supervisor","query_templates":[
        "Supervises daily warehouse operations, manages receiving and dispatching of goods, and oversees a team of warehouse workers. Ensures accurate inventory records using WMS.",
        "Implements FIFO inventory management, conducts daily cycle counts, coordinates with forklift operators, and maintains health and safety standards.",
        "Plans warehouse space utilization, manages shift schedules, monitors KPIs such as pick accuracy and on-time dispatch, and trains new staff.",
    ],"negatives":["Logistics Coordinator","Inventory Controller","Distribution Manager","Operations Manager","Supply Chain Manager"]},
    {"code":"2431","title":"Procurement Officer","query_templates":[
        "Sources suppliers, negotiates purchase contracts, raises purchase orders, and manages supplier relationships. Ensures timely procurement of goods and services.",
        "Conducts supplier evaluations, analyses quotations, and coordinates with finance for payment approvals. Uses ERP systems such as SAP MM.",
        "Manages tender processes, evaluates vendor performance, and implements cost reduction initiatives. Works with cross-functional teams on category management.",
    ],"negatives":["Supply Chain Analyst","Logistics Coordinator","Contract Manager","Buyer","Inventory Planner"]},
    {"code":"2432","title":"Supply Chain Analyst","query_templates":[
        "Analyses supply chain data, monitors inventory levels, and develops demand forecasting models to optimize stock replenishment. Uses Python and Power BI.",
        "Tracks supplier lead times, identifies supply chain risks, and recommends mitigation strategies. Prepares weekly supply chain performance reports.",
        "Models supply chain scenarios, evaluates make-vs-buy decisions, and collaborates with procurement and logistics teams on process improvements.",
    ],"negatives":["Procurement Officer","Data Analyst","Logistics Coordinator","Operations Research Analyst","Inventory Planner"]},

    # Manufacturing/Quality
    {"code":"3115","title":"Quality Control Inspector","query_templates":[
        "Inspects manufactured products against specifications, uses measuring instruments such as vernier calipers and CMM machines, and documents non-conformances.",
        "Conducts incoming and in-process quality inspections, performs root cause analysis on defects, and collaborates with production teams to implement corrective actions.",
        "Tests finished goods for compliance with customer requirements, maintains inspection records, and participates in internal quality audits.",
    ],"negatives":["Quality Engineer","Production Supervisor","Reliability Engineer","Metrology Technician","Quality Assurance Manager"]},
    {"code":"2146.1","title":"Quality Engineer","query_templates":[
        "Develops quality management systems, conducts FMEA and process capability studies, and leads quality improvement projects using Six Sigma methodologies.",
        "Designs quality assurance processes, performs product validation, and prepares PPAP documentation for automotive customers.",
        "Manages customer complaints, drives corrective and preventive action processes, and conducts supplier quality audits.",
    ],"negatives":["Quality Control Inspector","Process Engineer","Reliability Engineer","Manufacturing Engineer","Compliance Officer"]},
    {"code":"3122","title":"Production Supervisor","query_templates":[
        "Supervises manufacturing operations, ensures production targets are met, manages a team of operators, and troubleshoots equipment issues. Maintains safety standards on the shop floor.",
        "Plans daily production schedules, coordinates with maintenance and quality teams, and implements lean improvement initiatives on the production line.",
        "Monitors OEE and production KPIs, conducts shift handovers, trains new operators, and ensures compliance with SOPs.",
    ],"negatives":["Industrial Engineer","Warehouse Supervisor","Quality Control Inspector","Operations Manager","Maintenance Technician"]},

    # Human Resources
    {"code":"2423","title":"Human Resources Manager","query_templates":[
        "Leads HR operations including recruitment, performance management, employee relations, and compensation and benefits. Develops HR policies aligned with business strategy.",
        "Manages talent acquisition processes, conducts job evaluations, oversees the payroll function, and ensures compliance with employment law.",
        "Partners with business leaders on workforce planning, handles disciplinary and grievance cases, and drives employee engagement initiatives.",
    ],"negatives":["Training and Development Manager","Recruitment Specialist","Compensation and Benefits Analyst","Organizational Development Consultant","Labour Relations Officer"]},
    {"code":"2423.1","title":"Recruitment Specialist","query_templates":[
        "Sources and screens candidates, manages the end-to-end recruitment process, and coordinates interviews with hiring managers. Uses LinkedIn Recruiter and ATS platforms.",
        "Writes job advertisements, headhunts passive candidates, conducts competency-based interviews, and negotiates offer packages with selected candidates.",
        "Manages graduate recruitment campaigns, attends career fairs, builds talent pipelines, and tracks recruitment metrics such as time-to-hire.",
    ],"negatives":["Human Resources Manager","Training Coordinator","Talent Management Specialist","Headhunter","HR Business Partner"]},

    # Marketing and Sales
    {"code":"2431.1","title":"Marketing Manager","query_templates":[
        "Develops and executes marketing strategies, manages brand identity, oversees digital and offline campaigns, and analyses market data to drive business growth.",
        "Leads a marketing team, manages advertising budgets, coordinates with agencies, and tracks campaign ROI using Google Analytics and CRM tools.",
        "Plans product launches, conducts market research and competitor analysis, and develops promotional materials across multiple channels.",
    ],"negatives":["Brand Manager","Digital Marketing Specialist","Product Manager","Sales Manager","Public Relations Manager"]},
    {"code":"2432.1","title":"Digital Marketing Specialist","query_templates":[
        "Manages SEO/SEM campaigns, creates content for social media platforms, runs paid advertisements on Google and Facebook, and analyses traffic using Google Analytics.",
        "Develops email marketing campaigns, manages social media communities, and optimizes landing pages for conversion. Uses HubSpot and Mailchimp.",
        "Creates and schedules social media content, monitors engagement metrics, performs keyword research, and prepares digital marketing performance reports.",
    ],"negatives":["Marketing Manager","Content Writer","Social Media Manager","Graphic Designer","E-commerce Manager"]},
    {"code":"2433","title":"Sales Manager","query_templates":[
        "Leads a sales team, sets revenue targets, develops sales strategies, and manages key client relationships. Monitors team performance using CRM dashboards.",
        "Recruits and coaches sales representatives, oversees territory planning, negotiates major contracts, and collaborates with marketing on lead generation.",
        "Drives new business development, prepares sales forecasts, manages pricing strategies, and resolves escalated customer issues.",
    ],"negatives":["Business Development Manager","Marketing Manager","Account Manager","Key Account Executive","Customer Success Manager"]},
    {"code":"2434","title":"Public Relations Manager","query_templates":[
        "Manages media relations, prepares press releases, organizes press conferences, and builds and maintains a positive public image for the organization.",
        "Develops communications strategies, handles corporate communications during crises, and manages relationships with journalists and influencers.",
        "Creates internal and external communications content, monitors media coverage, and advises senior management on reputation management.",
    ],"negatives":["Marketing Manager","Brand Manager","Corporate Communications Manager","Journalist","Content Strategist"]},

    # Legal
    {"code":"2611","title":"Lawyer","query_templates":[
        "Advises clients on legal matters, drafts and reviews contracts, represents clients in court proceedings, and conducts legal research. Specializes in corporate and commercial law.",
        "Handles mergers and acquisitions transactions, advises on regulatory compliance, and manages a portfolio of corporate clients in a law firm.",
        "Provides legal opinions, manages litigation cases, negotiates settlements, and liaises with government agencies on behalf of clients.",
    ],"negatives":["Legal Executive","Paralegal","Compliance Officer","Company Secretary","Arbitrator"]},
    {"code":"2612","title":"Paralegal","query_templates":[
        "Assists lawyers with legal research, drafts routine legal documents, organizes case files, and liaises with courts and external parties.",
        "Prepares legal correspondence, manages document discovery processes, and coordinates with witnesses and expert witnesses during litigation.",
        "Drafts simple contracts, maintains legal registers, tracks court deadlines, and provides administrative support to the legal team.",
    ],"negatives":["Lawyer","Legal Executive","Company Secretary","Compliance Officer","Court Clerk"]},

    # Social Services
    {"code":"2635","title":"Social Worker","query_templates":[
        "Supports vulnerable individuals and families, conducts needs assessments, develops care plans, and connects clients with community resources. Works in a statutory child protection role.",
        "Provides crisis intervention, manages caseloads of at-risk families, and collaborates with police, health, and education services. Documents cases and attends court hearings.",
        "Facilitates rehabilitation of offenders, provides counselling support, and advocates for social justice. Works with marginalized communities.",
    ],"negatives":["Counsellor","Psychologist","Community Development Officer","School Counsellor","Care Manager"]},
    {"code":"2634","title":"Psychologist","query_templates":[
        "Conducts psychological assessments, provides therapy to individuals with mental health conditions, and develops treatment plans based on evidence-based approaches.",
        "Administers psychometric tests, provides cognitive-behavioural therapy, and writes psychological reports for courts and employers.",
        "Works in a clinical setting treating anxiety, depression, and trauma, conducts research, and supervises trainee psychologists.",
    ],"negatives":["Psychiatrist","Counsellor","Social Worker","Neuropsychologist","Educational Psychologist"]},

    # Agriculture
    {"code":"6111","title":"Agricultural Extension Officer","query_templates":[
        "Advises farmers on modern agricultural practices, introduces new crop varieties, conducts training workshops, and helps improve farm productivity and sustainability.",
        "Provides technical support to smallholder farmers on soil management, pest control, and irrigation techniques. Liaises with government agencies and NGOs.",
        "Demonstrates new farming technologies, monitors crop development, and collects agricultural data for regional planning purposes.",
    ],"negatives":["Agronomist","Farm Manager","Soil Scientist","Horticulturist","Agricultural Researcher"]},
    {"code":"6112","title":"Agronomist","query_templates":[
        "Conducts field trials to evaluate new crop varieties, analyses soil and plant samples, and provides technical recommendations to improve crop yield and quality.",
        "Develops fertilization and crop protection programs, monitors pest and disease outbreaks, and advises farmers on best agronomic practices.",
        "Studies plant physiology and environmental interactions, prepares technical reports for seed companies, and collaborates with plant breeders on variety development.",
    ],"negatives":["Agricultural Extension Officer","Soil Scientist","Farm Manager","Horticulturist","Plant Pathologist"]},
    {"code":"6113","title":"Farm Manager","query_templates":[
        "Plans and manages all farm operations including planting, harvesting, labour management, and equipment maintenance. Monitors budgets and ensures profitability.",
        "Coordinates seasonal farm activities, manages a team of farm workers, liaises with suppliers and buyers, and ensures compliance with food safety standards.",
        "Oversees livestock and crop production, manages irrigation systems, handles farm administration, and implements sustainable farming practices.",
    ],"negatives":["Agronomist","Agricultural Extension Officer","Agricultural Technician","Horticulturist","Farm Supervisor"]},

    # Hospitality and Tourism
    {"code":"4223","title":"Hotel Front Desk Officer","query_templates":[
        "Checks guests in and out, manages room reservations using PMS software, handles guest inquiries and complaints, and coordinates with housekeeping and concierge teams.",
        "Processes payments, provides local information to guests, manages group check-ins, and ensures an exceptional guest experience at the front desk.",
        "Answers telephone enquiries, manages walk-in bookings, resolves billing disputes, and communicates with other hotel departments to fulfil guest requests.",
    ],"negatives":["Hotel Manager","Concierge","Guest Relations Officer","Reservations Agent","Travel Consultant"]},
    {"code":"1411","title":"Hotel Manager","query_templates":[
        "Oversees all hotel operations including front office, food and beverage, and housekeeping. Manages budgets, monitors guest satisfaction scores, and leads department heads.",
        "Develops hotel strategies to maximize occupancy and revenue, handles VIP guest complaints, and ensures compliance with brand standards.",
        "Manages staff performance, controls operational costs, reviews financial reports, and maintains relationships with travel agents and corporate clients.",
    ],"negatives":["Hotel Front Desk Officer","Restaurant Manager","Events Manager","Resort Manager","Operations Director"]},
    {"code":"5120","title":"Chef","query_templates":[
        "Prepares and cooks dishes according to recipes and quality standards, manages kitchen staff, orders ingredients, and maintains food hygiene in a restaurant kitchen.",
        "Designs menus, trains junior chefs, controls food costs, and ensures consistent food quality during service. Works in a busy five-star hotel kitchen.",
        "Creates seasonal menus, manages food inventory, oversees plating and presentation, and ensures compliance with food safety regulations.",
    ],"negatives":["Restaurant Manager","Pastry Chef","Food Technologist","Catering Manager","Nutritionist"]},
    {"code":"4225","title":"Travel Consultant","query_templates":[
        "Plans and books travel itineraries for clients, advises on destinations, visa requirements, and travel insurance, and handles flight and hotel reservations.",
        "Manages corporate travel accounts, negotiates with airlines and hotels for preferential rates, and provides 24/7 support to travelling clients.",
        "Creates tailor-made holiday packages, handles group travel bookings, and resolves travel disruptions such as flight cancellations and hotel issues.",
    ],"negatives":["Tour Guide","Hotel Manager","Events Manager","Hotel Front Desk Officer","Reservation Agent"]},

    # Transportation
    {"code":"3154","title":"Air Traffic Controller","query_templates":[
        "Manages aircraft movements in controlled airspace, provides pilots with clearances and instructions, and uses radar systems to ensure safe separation of aircraft.",
        "Coordinates arrivals and departures at a busy international airport, manages ATC strips, and communicates with flight crews using standardized phraseology.",
        "Monitors weather conditions, coordinates with military airspace users, issues traffic information, and handles emergency situations in the control tower.",
    ],"negatives":["Pilot","Flight Operations Officer","Airport Operations Manager","Aeronautical Engineer","Radio Operator"]},
    {"code":"3155","title":"Pilot","query_templates":[
        "Operates commercial aircraft, conducts pre-flight checks, navigates using aviation instruments and GPS, and ensures passenger safety throughout the flight.",
        "Files flight plans, coordinates with air traffic control, manages fuel loads, and responds to in-flight emergencies following standard operating procedures.",
        "Flies scheduled airline routes, conducts simulator training, reviews weather briefings, and completes flight documentation in accordance with regulatory requirements.",
    ],"negatives":["Air Traffic Controller","Flight Engineer","Aircraft Mechanic","Drone Operator","Helicopter Pilot"]},
    {"code":"7322","title":"Truck Driver","query_templates":[
        "Transports goods between warehouses and delivery points, plans efficient routes, performs vehicle inspections, and maintains delivery records.",
        "Drives heavy rigid trucks, loads and unloads cargo with forklift assistance, manages delivery paperwork, and ensures compliance with road transport regulations.",
        "Operates refrigerated transport vehicles for perishable goods, tracks deliveries using GPS, and communicates with dispatch coordinators.",
    ],"negatives":["Logistics Coordinator","Bus Driver","Delivery Driver","Fleet Manager","Courier"]},

    # Skilled Trades
    {"code":"7122","title":"Electrician","query_templates":[
        "Installs, maintains, and repairs electrical wiring systems in residential and commercial buildings, interprets electrical schematics, and ensures compliance with wiring regulations.",
        "Performs fault finding on electrical circuits, installs switchboards and distribution boards, and tests installations using multimeters and insulation testers.",
        "Installs solar panel systems, rewires old buildings, and commissions new electrical installations. Ensures all work meets safety standards and building codes.",
    ],"negatives":["Electrical Engineer","Electronic Technician","HVAC Technician","Instrumentation Technician","Cable Jointer"]},
    {"code":"7121","title":"Plumber","query_templates":[
        "Installs and maintains plumbing systems including pipes, fixtures, and drainage, reads technical drawings, and troubleshoots water supply and sewage issues.",
        "Fits bathrooms and kitchens, tests water pressure, solders pipe joints, and ensures all plumbing work meets building codes and regulations.",
        "Handles emergency pipe repairs, installs water heaters, maintains sprinkler systems, and detects hidden pipe leaks using specialized equipment.",
    ],"negatives":["HVAC Technician","Civil Engineer","Building Services Engineer","Gasfitter","Drainage Specialist"]},
    {"code":"7124","title":"HVAC Technician","query_templates":[
        "Installs, services, and repairs heating, ventilation, and air conditioning systems, performs refrigerant handling, and troubleshoots system faults.",
        "Commissions commercial HVAC systems, replaces compressors and evaporator coils, and conducts preventive maintenance on air handling units.",
        "Services split-type and centralised air conditioning systems, balances airflow, and reads and interprets HVAC engineering drawings.",
    ],"negatives":["Plumber","Refrigeration Technician","Building Services Engineer","Electrician","Mechanical Technician"]},
    {"code":"7123","title":"Welder","query_templates":[
        "Performs MIG, TIG, and stick welding on structural steel and pipework, reads welding procedure specifications, and inspects welds for quality compliance.",
        "Fabricates metal structures, cuts and shapes metal using plasma cutters and angle grinders, and produces welds to AWS and ASME standards.",
        "Welds stainless steel components for food processing equipment, maintains welding machines, and follows safety protocols for working with hazardous fumes.",
    ],"negatives":["Boilermaker","Metal Fabricator","Pipefitter","Sheet Metal Worker","Ironworker"]},

    # Personal Care
    {"code":"5141","title":"Hairdresser","query_templates":[
        "Cuts, styles, and colours hair according to client preferences, performs chemical treatments such as perming and relaxing, and provides scalp treatments.",
        "Consults with clients on suitable hairstyles, maintains a clean salon environment, manages appointment bookings, and stays current with hair fashion trends.",
        "Performs precision cuts, applies highlights and balayage, and builds a loyal clientele through excellent service in a high-end salon.",
    ],"negatives":["Beautician","Barber","Nail Technician","Makeup Artist","Spa Therapist"]},
    {"code":"5142","title":"Beautician","query_templates":[
        "Provides beauty treatments including facials, waxing, eyelash extensions, and body treatments. Advises clients on skincare routines and product recommendations.",
        "Performs manicures, pedicures, eyebrow threading, and makeup application. Maintains treatment rooms and manages product inventory.",
        "Conducts skin assessments, applies chemical peels and microdermabrasion treatments, and educates clients on skincare products.",
    ],"negatives":["Hairdresser","Spa Therapist","Dermatologist","Makeup Artist","Nail Technician"]},

    # Media and Communication
    {"code":"2642","title":"Journalist","query_templates":[
        "Researches and writes news articles, conducts interviews with sources, and reports on current affairs for a daily newspaper. Works under tight deadlines.",
        "Investigates stories, fact-checks information, files reports for online and print platforms, and collaborates with editors and photographers.",
        "Covers political and economic stories, attends press conferences, produces multimedia content, and maintains a network of news contacts.",
    ],"negatives":["Content Writer","Editor","Public Relations Manager","Broadcaster","Copywriter"]},
    {"code":"2643","title":"Graphic Designer","query_templates":[
        "Creates visual content including logos, brochures, and digital ads using Adobe Photoshop, Illustrator, and InDesign. Translates brand guidelines into creative designs.",
        "Designs marketing materials, web graphics, and packaging artwork. Collaborates with marketing teams and clients to deliver visually compelling creative work.",
        "Produces motion graphics and animations, manages multiple design projects simultaneously, and presents concepts to clients for feedback and approval.",
    ],"negatives":["UI/UX Designer","Web Developer","Multimedia Artist","Art Director","Illustrator"]},
    {"code":"2641","title":"Content Writer","query_templates":[
        "Writes SEO-optimized articles, blog posts, and website copy, conducts keyword research, and produces engaging content that drives organic traffic.",
        "Creates product descriptions, social media captions, and email newsletters for e-commerce brands. Adapts tone and style to fit different audiences.",
        "Develops long-form content including whitepapers and case studies, edits and proofreads drafts, and collaborates with marketing teams on content calendars.",
    ],"negatives":["Journalist","Copywriter","Technical Writer","Social Media Manager","Editor"]},
    {"code":"2644","title":"UI/UX Designer","query_templates":[
        "Designs user interfaces for web and mobile applications, conducts user research and usability testing, and creates wireframes and prototypes using Figma.",
        "Maps user journeys, develops information architecture, collaborates with developers, and iterates designs based on user feedback.",
        "Creates high-fidelity mockups, designs design systems and component libraries, and advocates for user-centred design principles within product teams.",
    ],"negatives":["Graphic Designer","Web Developer","Product Designer","Front-End Engineer","Interaction Designer"]},

    # Science and Research
    {"code":"2131","title":"Biologist","query_templates":[
        "Conducts biological research, performs laboratory experiments, analyses data, and publishes findings in scientific journals. Works in a university research lab.",
        "Studies cellular and molecular mechanisms of disease, manages postgraduate students, applies for research grants, and collaborates with international research partners.",
        "Collects and analyses field samples, conducts biodiversity surveys, and prepares environmental reports for conservation projects.",
    ],"negatives":["Biochemist","Microbiologist","Environmental Scientist","Geneticist","Zoologist"]},
    {"code":"2132","title":"Chemist","query_templates":[
        "Conducts chemical analyses, develops and validates analytical methods, and ensures product quality in a pharmaceutical manufacturing environment.",
        "Synthesizes compounds, characterizes materials using spectroscopy and chromatography, and documents experimental results in compliance with GLP.",
        "Performs R&D activities, formulates new products, and investigates chemical properties to support product development.",
    ],"negatives":["Biochemist","Chemical Engineer","Laboratory Technician","Materials Scientist","Quality Control Analyst"]},
    {"code":"2133","title":"Environmental Scientist","query_templates":[
        "Conducts environmental monitoring, assesses pollution levels, prepares environmental impact reports, and advises on mitigation measures.",
        "Collects air, water, and soil samples, analyses data using GIS tools, and contributes to environmental policy development.",
        "Manages environmental compliance programs, investigates pollution incidents, and coordinates with regulatory authorities on permitting.",
    ],"negatives":["Environmental Engineer","Ecologist","Geologist","Environmental Consultant","Conservation Scientist"]},

    # Real Estate and Property
    {"code":"3334","title":"Real Estate Agent","query_templates":[
        "Lists and markets residential and commercial properties, conducts property viewings, negotiates offers between buyers and sellers, and manages transaction documentation.",
        "Advises clients on property values, prepares comparative market analyses, manages a portfolio of listings, and coordinates with lawyers and banks.",
        "Builds and maintains a client database, markets properties on digital platforms, attends open houses, and closes sales transactions efficiently.",
    ],"negatives":["Property Manager","Valuer","Mortgage Broker","Land Developer","Leasing Agent"]},
    {"code":"3335","title":"Property Manager","query_templates":[
        "Manages residential and commercial properties on behalf of landlords, handles tenant inquiries, coordinates maintenance and repairs, and collects rent.",
        "Conducts property inspections, manages lease agreements, resolves tenant disputes, and ensures properties comply with safety regulations.",
        "Markets vacant units, screens tenant applications, manages property budgets, and provides monthly financial reports to property owners.",
    ],"negatives":["Real Estate Agent","Facilities Manager","Building Manager","Leasing Consultant","Strata Manager"]},

    # Customer Service
    {"code":"4141","title":"Customer Service Representative","query_templates":[
        "Handles inbound customer calls and emails, resolves complaints, processes orders and returns, and maintains customer records in CRM systems.",
        "Provides product information, troubleshoots customer issues, escalates complex cases to senior staff, and maintains high first-call resolution rates.",
        "Manages live chat and telephone support channels, processes refund requests, and collects customer feedback to improve service quality.",
    ],"negatives":["Call Centre Team Leader","Technical Support Specialist","Sales Representative","Help Desk Analyst","Account Manager"]},
    {"code":"4142","title":"Technical Support Specialist","query_templates":[
        "Provides technical assistance to end users, troubleshoots hardware and software issues, manages helpdesk tickets, and documents solutions in a knowledge base.",
        "Performs remote desktop support, installs and configures software, resolves network connectivity issues, and escalates unresolved issues to Tier 2 support.",
        "Supports users with enterprise applications including Office 365 and Salesforce, conducts user training, and maintains IT asset records.",
    ],"negatives":["Customer Service Representative","Systems Administrator","IT Support Engineer","Network Engineer","Desktop Support Technician"]},

    # Project Management
    {"code":"2422","title":"Project Manager","query_templates":[
        "Plans and manages projects from initiation to closure, develops project plans and schedules using MS Project, manages budgets, and coordinates cross-functional teams.",
        "Facilitates stakeholder meetings, tracks project milestones, manages risks and issues, and prepares status reports for senior management.",
        "Applies PMP and Agile methodologies, manages project scope changes, and ensures deliverables are completed on time and within budget.",
    ],"negatives":["Programme Manager","Product Manager","Operations Manager","Business Analyst","Scrum Master"]},
    {"code":"2422.1","title":"Scrum Master","query_templates":[
        "Facilitates agile ceremonies including sprint planning, daily stand-ups, and retrospectives, removes impediments, and coaches the development team on Scrum practices.",
        "Manages the sprint backlog with the Product Owner, tracks team velocity, and ensures the agile process is followed effectively.",
        "Drives continuous improvement in agile delivery, shields the team from distractions, and mediates between development and business stakeholders.",
    ],"negatives":["Project Manager","Product Manager","Agile Coach","Business Analyst","Programme Manager"]},
    {"code":"2422.2","title":"Product Manager","query_templates":[
        "Defines product vision and strategy, manages the product roadmap, writes user stories, and coordinates with engineering, design, and marketing teams.",
        "Conducts market research and user interviews, prioritizes the product backlog, and makes data-driven decisions to drive product growth and engagement.",
        "Launches new product features, tracks product metrics using analytics tools, and gathers customer feedback to inform product direction.",
    ],"negatives":["Project Manager","Business Analyst","Scrum Master","Product Owner","Marketing Manager"]},

    # Insurance
    {"code":"3321","title":"Insurance Underwriter","query_templates":[
        "Assesses insurance risk applications, determines coverage terms and premiums, and makes underwriting decisions for commercial and personal lines.",
        "Reviews policy submissions, analyses risk factors, negotiates terms with brokers, and ensures compliance with underwriting guidelines.",
        "Evaluates complex risk cases, consults with actuaries and loss adjusters, and develops new insurance products.",
    ],"negatives":["Actuary","Insurance Broker","Claims Adjuster","Risk Analyst","Compliance Officer"]},
    {"code":"3322","title":"Insurance Broker","query_templates":[
        "Advises clients on appropriate insurance coverage, markets risks to insurers, negotiates policy terms, and manages client insurance portfolios.",
        "Builds relationships with corporate clients, prepares risk reports for underwriters, and handles policy renewals and endorsements.",
        "Provides claims support to clients, researches insurance market solutions, and maintains accurate records of client transactions.",
    ],"negatives":["Insurance Underwriter","Financial Adviser","Real Estate Agent","Insurance Agent","Risk Manager"]},

    # Administrative
    {"code":"4121","title":"Administrative Assistant","query_templates":[
        "Manages schedules and correspondence for senior managers, organizes meetings, books travel, handles office supplies, and maintains filing systems.",
        "Prepares reports and presentations, manages incoming calls, processes invoices, and coordinates with other departments on administrative matters.",
        "Provides general office support, drafts correspondence, manages executives' calendars, and ensures smooth daily office operations.",
    ],"negatives":["Executive Assistant","Office Manager","Receptionist","Personal Assistant","Data Entry Clerk"]},
    {"code":"4122","title":"Receptionist","query_templates":[
        "Greets visitors, answers telephone calls, manages the reception area, and directs visitors to appropriate staff members.",
        "Handles incoming and outgoing mail, schedules meeting rooms, maintains visitor logs, and provides administrative support to the front office.",
        "Manages a multi-line telephone system, coordinates courier services, and maintains the professional appearance of the reception area.",
    ],"negatives":["Administrative Assistant","Customer Service Representative","Hotel Front Desk Officer","Office Manager","Switchboard Operator"]},

    # Extra IT roles
    {"code":"2517","title":"Business Analyst","query_templates":[
        "Gathers and documents business requirements, analyses current processes, and recommends system improvements. Creates BRDs, use cases, and process flow diagrams.",
        "Bridges business and IT teams, conducts gap analyses, facilitates workshops with stakeholders, and supports UAT activities.",
        "Analyses data to identify business improvement opportunities, prepares cost-benefit analyses, and manages change requests throughout the project lifecycle.",
    ],"negatives":["Data Analyst","Project Manager","Systems Analyst","Product Manager","Scrum Master"]},
    {"code":"2518","title":"QA Engineer","query_templates":[
        "Designs and executes test plans, performs manual and automated testing using Selenium and JUnit, logs defects, and ensures software quality before release.",
        "Conducts functional, regression, and performance testing, collaborates with developers to reproduce bugs, and maintains automated test suites.",
        "Develops test strategies for complex enterprise applications, performs API testing with Postman, and participates in sprint reviews.",
    ],"negatives":["Software Engineer","DevOps Engineer","Business Analyst","Test Manager","Performance Engineer"]},
    {"code":"2519.1","title":"Cloud Architect","query_templates":[
        "Designs scalable cloud infrastructure on AWS and Azure, defines architecture patterns, and guides development teams on cloud-native best practices.",
        "Architectures multi-region cloud deployments, manages cloud costs, implements security and compliance controls, and evaluates emerging cloud technologies.",
        "Develops cloud migration strategies, designs disaster recovery solutions, and ensures cloud infrastructure meets performance and reliability SLAs.",
    ],"negatives":["DevOps Engineer","Systems Administrator","Solutions Architect","Network Engineer","Site Reliability Engineer"]},
]

def generate_record(job):
    query = random.choice(job["query_templates"])
    neg_pool = [n for n in job["negatives"] if n != job["title"]]
    negatives = random.sample(neg_pool, min(3, len(neg_pool)))
    while len(negatives) < 3:
        extra = random.choice(JOBS)
        if extra["title"] != job["title"] and extra["title"] not in negatives:
            negatives.append(extra["title"])
    return {
        "query": query,
        "nco_code": job["code"],
        "positive_job": job["title"],
        "hard_negatives": negatives
    }

def augment_query(q):
    prefixes = [
        "", "In this role, the professional ", "The position requires someone who ",
        "This job involves a specialist who ", "The incumbent is expected to ",
        "Day-to-day responsibilities include: ",
    ]
    suffixes = [
        "", " Strong communication and teamwork skills are essential.",
        " The role demands attention to detail and adaptability.",
        " Experience with modern tools and methodologies is required.",
        " The candidate should demonstrate leadership and problem-solving abilities.",
    ]
    p = random.choice(prefixes)
    s = random.choice(suffixes)
    if p and not p.endswith(": "):
        q = q[0].lower() + q[1:] if q else q
    return (p + q + s).strip()

records = []
seen = set()
target = 1000

# First pass: generate base records
for job in JOBS:
    for _ in range(10):
        r = generate_record(job)
        key = (r["query"], r["positive_job"])
        if key not in seen:
            seen.add(key)
            records.append(r)

# Second pass: augment to reach target
iteration = 0
while len(records) < target and iteration < 5000:
    iteration += 1
    job = random.choice(JOBS)
    r = generate_record(job)
    aug_query = augment_query(r["query"])
    key = (aug_query, r["positive_job"])
    if key not in seen:
        seen.add(key)
        records.append({
            "query": aug_query,
            "nco_code": r["nco_code"],
            "positive_job": r["positive_job"],
            "hard_negatives": r["hard_negatives"]
        })

random.shuffle(records)
print(f"Generated {len(records)} records.")

output_path = r"d:\MINIPROJECT\nco-job-matcher\training_data.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(records, f, indent=2, ensure_ascii=False)

print(f"Saved to {output_path}")
