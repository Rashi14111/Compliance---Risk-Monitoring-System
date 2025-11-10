import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
from fpdf import FPDF
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import warnings
import io
import os
from fuzzywuzzy import fuzz

warnings.filterwarnings('ignore')

# =========================
# REQUIRED_DOCS (FULL LIST)
# 14 documents per sector
# Format: {"name","apply_link","why","steps"}
# =========================
REQUIRED_DOCS = {
    "Food & Hospitality": [
        {"name":"FSSAI Food Safety License",
         "apply_link":"https://foscos.fssai.gov.in",
         "why":"Legal licence required to operate or run any food business in India.",
         "steps":["Register on FoSCoS portal","Submit business KYC, layout and owner ID","Schedule inspection and receive license"]},

        {"name":"Food Safety Audit Report",
         "apply_link":"https://www.qci.org.in",
         "why":"Demonstrates compliance with hygiene & food safety standards.",
         "steps":["Hire certified auditor","Conduct full hygiene & process audit","Implement corrective actions and save report"]},

        {"name":"Kitchen Hygiene SOP",
         "apply_link":"https://fssai.gov.in",
         "why":"Documents standard cleaning/handling procedures to prevent contamination.",
         "steps":["Draft SOP for cleaning & food handling","Train staff and sign-off daily checklists","Maintain logs for audits"]},

        {"name":"Pest Control Certificate",
         "apply_link":"https://npma.in",
         "why":"Proof of regular pest control to avoid contamination.",
         "steps":["Engage licensed pest control vendor","Schedule treatments monthly/quarterly","Keep invoices and service reports"]},

        {"name":"Fire Safety Certificate",
         "apply_link":"https://statefire.gov.in",
         "why":"Ensures premises meet fire safety & evacuation norms.",
         "steps":["Install fire protection systems","Apply to local Fire Dept","Book inspection and obtain NOC"]},

        {"name":"Employee Food Handler Medical Certificates",
         "apply_link":"https://nhp.gov.in",
         "why":"Confirms staff health and prevents spread of infections.",
         "steps":["Arrange medical checks at authorized centers","Collect medical fitness certificates","File in employee records"]},

        {"name":"Water Potability Test Report",
         "apply_link":"https://nabl-india.org",
         "why":"Ensures drinking & cooking water meets safety standards.",
         "steps":["Collect sample","Send to NABL-accredited lab","Store test certificate and action items"]},

        {"name":"Waste Disposal Agreement",
         "apply_link":"https://municipal.gov.in",
         "why":"Legal proof of authorised waste collection & disposal.",
         "steps":["Contract certified waste hauler","Maintain disposal receipts","Ensure proper segregation records"]},

        {"name":"Food Storage & Temperature Log",
         "apply_link":"https://fssai.gov.in",
         "why":"Demonstrates proper cold chain & storage controls.",
         "steps":["Implement temperature logs for storage","Record daily readings","retain logs for audits"]},

        {"name":"Allergen Control Procedure",
         "apply_link":"https://fssai.gov.in",
         "why":"Protects customers and meets regulatory allergen labelling requirements.",
         "steps":["Identify allergens in menu","Create handling & communication SOP","Train staff and maintain records"]},

        {"name":"Staff Training Log (Food Safety)",
         "apply_link":"https://www.qci.org.in",
         "why":"Proof of staff training on food safety & hygiene.",
         "steps":["Schedule regular training","Maintain attendance & assessment records","retention of certificates"]},

        {"name":"Oil Disposal Log",
         "apply_link":"https://municipal.gov.in",
         "why":"Proper disposal of used oil to prevent environmental contamination.",
         "steps":["Engage authorized used-oil recycler","Maintain handover receipts","retain waste disposal reports"]},

        {"name":"Cleaning & Sanitation Schedule",
         "apply_link":"https://fssai.gov.in",
         "why":"Shows routine sanitation controls for safety and audits.",
         "steps":["Define daily/weekly cleaning tasks","Assign responsibilities","maintain signed checklists"]},

        {"name":"Equipment Maintenance Log",
         "apply_link":"https://isotc.iso.org", 
         "why":"Proof of upkeep to avoid safety failures and downtime.",
         "steps":["Plan preventive maintenance schedule","log maintenance activities","retain vendor reports and calibration certificates"]}
    ],

    "Manufacturing": [
        {"name":"Factory License",
         "apply_link":"https://labour.gov.in",
         "why":"Legal permission to run a factory under Factories Act.",
         "steps":["Register factory with state labour dept","Submit building plan and safety controls","complete inspection and receive license"]},

        {"name":"ISO 9001 Certification",
         "apply_link":"https://www.iso.org",
         "why":"Quality management system that customers & regulators trust.",
         "steps":["Conduct gap assessment","implement QMS processes","get certified by accredited body"]},

        {"name":"Fire Safety Certificate",
         "apply_link":"https://statefire.gov.in",
         "why":"Ensures industrial fire risk mitigation & evacuation readiness.",
         "steps":["Install suppression & alarms","apply to fire dept","schedule inspection"]},

        {"name":"Environmental Clearance Certificate",
         "apply_link":"https://parivesh.nic.in",
         "why":"Regulatory clearance for operations impacting environment.",
         "steps":["Submit EIA and supporting docs","apply on PARIVESH","receive clearance & conditions"]},

        {"name":"Hazardous Waste Management Approval",
         "apply_link":"https://cpcb.nic.in",
         "why":"Authorizes handling & disposal of hazardous waste.",
         "steps":["Register as hazardous waste generator","engage authorised recycler","retain manifests and receipts"]},

        {"name":"Machine Safety Audit Report",
         "apply_link":"https://bis.gov.in",
         "why":"Confirms machines meet safety and guarding requirements.",
         "steps":["Conduct internal safety audit","implement safeguard fixes","retain audit report"]},

        {"name":"Workplace Safety Training Records",
         "apply_link":"https://labour.gov.in",
         "why":"Proof of operator training to reduce accidents.",
         "steps":["Schedule safety training sessions","maintain attendance & assessment","certify operators"]},

        {"name":"Chemical Handling SOP",
         "apply_link":"https://safetyaudit.gov.in",
         "why":"Safe procedures to store and handle chemicals.",
         "steps":["Define SOPs for handling/storage","train staff","keep signed acknowledgment records"]},

        {"name":"Boiler Inspection Certificate",
         "apply_link":"https://peso.gov.in",
         "why":"Critical for boiler safety and statutory compliance.",
         "steps":["Engage certified inspector","perform inspection","obtain fitness certificate"]},

        {"name":"Air Emission Monitoring Report",
         "apply_link":"https://cpcb.nic.in",
         "why":"Monitors pollutants & ensures compliance with emission norms.",
         "steps":["Install monitors or sample stack emissions","submit reports to PCB","close NCs"]},

        {"name":"Water Discharge Compliance Report",
         "apply_link":"https://cpcb.nic.in",
         "why":"Shows effluent quality is within regulatory limits.",
         "steps":["Sample effluents","test at NABL lab","submit compliance data"]},

        {"name":"PPE Issue Register",
         "apply_link":"https://labour.gov.in",
         "why":"Records issuance of required protective equipment to workers.",
         "steps":["Maintain register per worker","track replacements","retain records"]},

        {"name":"Accident & Incident Register",
         "apply_link":"https://labour.gov.in",
         "why":"Mandatory recordkeeping for workplace accidents & investigations.",
         "steps":["Log incidents immediately","investigate root cause","implement CAPA & record closure"]},

        {"name":"Emergency Response Plan",
         "apply_link":"https://disastermgmt.gov.in",
         "why":"Ensures site readiness for incidents and recoveries.",
         "steps":["Develop ERP including roles","drills & training","document outcomes and improvements"]}
    ],

    "Healthcare": [
        {"name":"Hospital Registration Certificate",
         "apply_link":"https://nabh.co",
         "why":"Legal registration and quality benchmark for hospitals.",
         "steps":["Apply with local health authority","submit facility standards","receive registration / accreditation"]},

        {"name":"Bio-Medical Waste Authorization",
         "apply_link":"https://cpcb.nic.in",
         "why":"Legal authorization for handling medical waste.",
         "steps":["Register waste management plan","engage authorised treatment facility","retain manifests"]},

        {"name":"NABH Accreditation Documents",
         "apply_link":"https://nabh.co",
         "why":"Accreditation for patient safety & quality standards.",
         "steps":["Gap assessment","implement SOPs & quality systems","apply to NABH for accreditation"]},

        {"name":"Fire NOC",
         "apply_link":"https://statefire.gov.in",
         "why":"Fire safety compliance for healthcare premises.",
         "steps":["Install fire safety measures","apply to fire dept","schedule inspection"]},

        {"name":"Infection Control SOP",
         "apply_link":"https://who.int",
         "why":"Defines infection prevention & control processes.",
         "steps":["Draft SOPs","train staff","monitor compliance and audits"]},

        {"name":"Radiation Safety Certificate",
         "apply_link":"https://aerb.gov.in",
         "why":"Mandatory where radiological equipment is used.",
         "steps":["Register equipment with AERB","conduct radiation tests","maintain records"]},

        {"name":"Pharmacy License",
         "apply_link":"https://cdsco.gov.in",
         "why":"Required for dispensing/stocking scheduled drugs.",
         "steps":["Submit drug licence application","comply with storage norms","get licence"]},

        {"name":"Doctor & Nurse Qualification Records",
         "apply_link":"https://medicalcouncil.gov.in",
         "why":"Proof of licensed professionals on staff.",
         "steps":["Collect registration certificates","validate with councils","retain copies"]},

        {"name":"Ambulance Compliance Certificate",
         "apply_link":"https://transport.gov.in",
         "why":"Ensures vehicle meets medical emergency standards.",
         "steps":["Equip vehicle per guidelines","register and certify vehicle","retain compliance doc"]},

        {"name":"Patient Safety Audit Reports",
         "apply_link":"https://nabh.co",
         "why":"Regular audits ensure protocols and risk mitigation.",
         "steps":["Schedule internal audits","document findings","implement corrective action"]},

        {"name":"OT Sterilization Logs",
         "apply_link":"https://nabl-india.org",
         "why":"Proof sterilization cycles were performed correctly.",
         "steps":["Maintain cycle logs","calibrate sterilizers","retain logs for audits"]},

        {"name":"Medical Gas Pipeline Safety Certificate",
         "apply_link":"https://ispe.org",
         "why":"Ensures gas pipeline installation & safety compliance.",
         "steps":["Inspect pipelines","document pressure tests","obtain certification"]},

        {"name":"Waste Disposal Log",
         "apply_link":"https://cpcb.nic.in",
         "why":"Tracks disposal of medical wastes per rules.",
         "steps":["Record waste pick-ups","retain manifests","audit history"]},

        {"name":"Equipment Calibration Records",
         "apply_link":"https://nabl-india.org",
         "why":"Calibration ensures measurement reliability & safety.",
         "steps":["Schedule calibration","retain certificates","review logs regularly"]}
    ],

    "Chemical - Pharma": [
        {"name":"GMP Compliance Certificate",
         "apply_link":"https://cdsco.gov.in",
         "why":"Standards for safe, quality pharmaceutical manufacturing.",
         "steps":["Implement GMP controls","conduct internal audit","apply to regulator or cert body"]},

        {"name":"Drug Manufacturing License",
         "apply_link":"https://cdsco.gov.in",
         "why":"Legal license to manufacture pharmaceuticals.",
         "steps":["Apply on regulator portal","submit facility and process docs","receive license after inspection"]},

        {"name":"Hazardous Chemical Storage Permit",
         "apply_link":"https://peso.gov.in",
         "why":"Authorizes storage of hazardous chemicals under safety norms.",
         "steps":["Submit storage plan","apply to PESO/state agency","get inspection & permit"]},

        {"name":"REACH / Import Compliance Docs",
         "apply_link":"https://echa.europa.eu", 
         "why":"For import/export regulatory compliance where applicable.",
         "steps":["Compile chemical dossiers","submit to regulatory body","obtain registration"]},

        {"name":"Chemical Safety Data Sheets (MSDS)",
         "apply_link":"https://osha.gov",
         "why":"Provides hazard data for chemical handling & emergency response.",
         "steps":["Collect MSDS from suppliers","store in accessible database","train staff on hazards"]},

        {"name":"Lab Safety SOP",
         "apply_link":"https://safetyaudit.gov.in",
         "why":"Safe working practices inside labs and production areas.",
         "steps":["Draft SOPs","train users","periodic review & recordkeeping"]},

        {"name":"Fire NOC",
         "apply_link":"https://statefire.gov.in",
         "why":"Required to ensure chemical facility fire preparedness.",
         "steps":["Install fire protection measures","apply & schedule inspection","retain NOC"]},

        {"name":"Air & Water Pollution Control Certificates",
         "apply_link":"https://cpcb.nic.in",
         "why":"Environmental compliance for emissions & effluent controls.",
         "steps":["Install monitoring systems","submit periodic reports","address NCs"]},

        {"name":"Employee Chemical Handling Training Records",
         "apply_link":"https://safetyaudit.gov.in",
         "why":"Proof that personnel are trained to handle chemicals safely.",
         "steps":["Schedule training","retain attendance and assessments","retrain periodically"]},

        {"name":"PPE Inspection Records",
         "apply_link":"https://labour.gov.in",
         "why":"Shows PPE effectiveness and maintenance.",
         "steps":["Log PPE issues & inspections","replace defective PPE","maintain logs"]},

        {"name":"Batch Manufacturing Records",
         "apply_link":"https://cdsco.gov.in",
         "why":"Traceability and quality documentation for each production batch.",
         "steps":["Maintain BMRs for each batch","retain per regulatory retention policy","use for investigations"]},

        {"name":"Calibration Records",
         "apply_link":"https://nabl-india.org",
         "why":"Calibration ensures equipment outputs are accurate and legal.",
         "steps":["Schedule calibrations","retain certificates","review records"]},

        {"name":"Waste Disposal Authorization",
         "apply_link":"https://cpcb.nic.in",
         "why":"Authorization for legal and safe disposal of chemical wastes.",
         "steps":["Obtain authorization","use licensed disposal vendors","retain manifests"]},

        {"name":"Emergency Spill Response Plan",
         "apply_link":"https://disastermgmt.gov.in",
         "why":"Preparedness for accidental spill incidents to reduce harm.",
         "steps":["Draft ERP","train spill teams","conduct drills and document results"]}
    ],

    "Energy - Oil & Gas": [
        {"name":"Explosive License",
         "apply_link":"https://peso.gov.in",
         "why":"Required for handling/storing explosive materials.",
         "steps":["Apply through PESO","submit safety & storage documents","inspection & approval"]},

        {"name":"Pipeline Integrity Testing Certificate",
         "apply_link":"https://pipelinetech.org",
         "why":"Ensures pipelines meet integrity standards to prevent leaks.",
         "steps":["Schedule integrity testing","conduct NDT methods","retain test reports"]},

        {"name":"Environmental Monitoring Report",
         "apply_link":"https://cpcb.nic.in",
         "why":"Tracks environmental impact of operations.",
         "steps":["Collect monitoring data","submit periodic reports","address non-conformances"]},

        {"name":"Hazardous Waste Permission",
         "apply_link":"https://cpcb.nic.in",
         "why":"Legal authorisation to handle hazardous waste streams.",
         "steps":["Register with PCB as generator","maintain manifests","engage authorised vendor"]},

        {"name":"Fire & Safety Audit",
         "apply_link":"https://statefire.gov.in",
         "why":"Comprehensive safety verification for high-risk facilities.",
         "steps":["Engage accredited auditor","complete audit and action plan","implement changes"]},

        {"name":"Electrical Safety Compliance",
         "apply_link":"https://peso.gov.in",
         "why":"Ensures electrical installations meet safety codes.",
         "steps":["Inspect electrical systems","correct faults","retain reports"]},

        {"name":"Gas Detector Calibration Logs",
         "apply_link":"https://nabl-india.org",
         "why":"Proves gas detectors are functioning accurately.",
         "steps":["Calibrate detectors per schedule","retain calibration certificates","replace faulty units"]},

        {"name":"Safety Training Log",
         "apply_link":"https://disastermgmt.gov.in",
         "why":"Shows personnel trained for hazardous operations.",
         "steps":["Schedule competency training","retain attendance","re-certify periodically"]},

        {"name":"Equipment Maintenance Reports",
         "apply_link":"https://isn.org",
         "why":"Documents maintenance to reduce failures.",
         "steps":["Plan preventive maintenance","log activities","retain vendor reports"]},

        {"name":"Pressure Vessel Inspection Certificate",
         "apply_link":"https://peso.gov.in",
         "why":"Critical certification for pressure-bearing equipment safety.",
         "steps":["Engage certified inspector","perform inspection","obtain certificate"]},

        {"name":"Emergency Response Memo",
         "apply_link":"https://disastermgmt.gov.in",
         "why":"Internal instruction for incident response readiness.",
         "steps":["Draft emergency procedures","distribute to teams","conduct tabletop drills"]},

        {"name":"Transportation Safety Compliance",
         "apply_link":"https://morth.nic.in",
         "why":"Ensures safe transport of hazardous cargo.",
         "steps":["Secure permits for transport","follow route & handling SOPs","retain manifests"]},

        {"name":"Site Safety Manual",
         "apply_link":"https://disastermgmt.gov.in",
         "why":"Site-specific operations & safety procedures.",
         "steps":["Prepare site manual","train workers","update annually"]},

        {"name":"Accident Investigation Records",
         "apply_link":"https://labour.gov.in",
         "why":"Tracks incidents and corrective actions to prevent recurrence.",
         "steps":["Record incidents immediately","perform root-cause analysis","implement CAPA and close records"]}
    ],

    "IT - Corporate Offices": [
        {"name":"Fire Safety Certificate",
         "apply_link":"https://statefire.gov.in",
         "why":"Legal requirement for building safety and evacuation readiness.",
         "steps":["Install fire protection measures","apply to local fire authority","complete inspection"]},

        {"name":"Building Occupancy Certificate",
         "apply_link":"https://municipal.gov.in",
         "why":"Confirms building is safe for occupancy.",
         "steps":["Submit completion documents","apply to municipal body","receive OCC"]},

        {"name":"Employee Background Verification Records",
         "apply_link":"https://govtbackgroundcheck.example.com",
         "why":"Reduces insider risk by validating employee credentials.",
         "steps":["Engage background verification service","verify criminal & identity checks","retain copies"]},

        {"name":"Data Privacy Policy Document",
         "apply_link":"https://meity.gov.in",
         "why":"Defines organisational handling of personal data and privacy compliance.",
         "steps":["Draft policy mapping systems & data flows","get legal sign-off","publish & train staff"]},

        {"name":"Cybersecurity Compliance Audit",
         "apply_link":"https://www.cert-in.org.in",
         "why":"Measures security posture & uncovers vulnerabilities.",
         "steps":["Engage CERT-IN / empanelled auditor","run VA/PT, collect findings","implement remediation"]},

        {"name":"Workplace Safety Guidelines",
         "apply_link":"https://labour.gov.in",
         "why":"Basic occupational safety for employees in offices.",
         "steps":["Draft OSH SOPs","post signage & train staff","perform periodic safety checks"]},

        {"name":"Electrical Load Inspection Report",
         "apply_link":"https://peso.gov.in",
         "why":"Ensures electrical installations are safe and code-compliant.",
         "steps":["Schedule electrical inspection","correct hazards","retain report"]},

        {"name":"IT Asset Register",
         "apply_link":"https://govt-it-registration.example.com",
         "why":"Tracks corporate IT assets for security & financials.",
         "steps":["Create central asset inventory","assign ownership","perform periodic audits"]},

        {"name":"Data Backup & Recovery SOP",
         "apply_link":"https://meity.gov.in",
         "why":"Defines backup regime and disaster recovery steps.",
         "steps":["Define RPO/RTO","implement backup schedule","test restore procedures"]},

        {"name":"Access Control Logs",
         "apply_link":"https://security-audit.example.com",
         "why":"Provides trail of access for security & incident investigations.",
         "steps":["Enable logging on critical systems","retain logs securely","review regularly"]},

        {"name":"Contractor NDAs",
         "apply_link":"https://legaltemplate.example.com",
         "why":"Protects IP and confidential business information.",
         "steps":["Issue NDA to contractors","collect signed copies","store securely"]},

        {"name":"Network Security Setup Report",
         "apply_link":"https://cert-in.org.in",
         "why":"Documented network configuration & security controls.",
         "steps":["Document firewall & segmentation","keep configuration backups","periodic review"]},

        {"name":"Work From Home Policy Docs",
         "apply_link":"https://meity.gov.in",
         "why":"Defines security & HR expectations for remote work.",
         "steps":["Draft policy clarifying access, devices & data handling","approve HR & Legal","publish & train teams"]},

        {"name":"Visitor Log Book",
         "apply_link":"https://security-audit.example.com",
         "why":"Tracks on-site visitors for security & safety purposes.",
         "steps":["Maintain physical or digital visitor book","verify IDs","retain logs for specified period"]}
    ],

    "Construction - Real Estate": [
        {"name":"Building Completion Certificate",
         "apply_link":"https://municipal.gov.in",
         "why":"Issued after successful inspection certifying the building completion.",
         "steps":["Submit completion documents","arrange site inspection","receive certificate"]},

        {"name":"RERA Registration Certificate",
         "apply_link":"https://maharerait.maharashtra.gov.in",
         "why":"Complies with Real Estate Regulatory Authority requirements.",
         "steps":["Register project on RERA portal","submit plans & approvals","obtain certificate"]},

        {"name":"Structural Stability Certificate",
         "apply_link":"https://bis.gov.in",
         "why":"Ensures the structural integrity of the building.",
         "steps":["Engage structural engineer","perform calculations & inspections","issue certificate"]},

        {"name":"Contractor Safety Training Records",
         "apply_link":"https://labour.gov.in",
         "why":"Proof of safety training for onsite contractor workforce.",
         "steps":["Schedule training","retain attendance & assessment","issue certificates"]},

        {"name":"Fire & Emergency Evacuation Plan",
         "apply_link":"https://statefire.gov.in",
         "why":"Documents egress & evacuation procedures for occupants.",
         "steps":["Draft evacuation plan","post floor plans & train occupants","conduct drills & log results"]},

        {"name":"Scaffolding Inspection Report",
         "apply_link":"https://safetyaudit.gov.in",
         "why":"Ensures scaffolding safety for workers.",
         "steps":["Inspect scaffolding regularly","document findings","remove defective structures"]},

        {"name":"Worksite Safety Audit",
         "apply_link":"https://labour.gov.in",
         "why":"Regular audits to find & close hazards on site.",
         "steps":["Schedule audits","document NCs","close actions & track metrics"]},

        {"name":"Insurance Policy for Construction",
         "apply_link":"https://insurance.gov.in",
         "why":"Financial protection against construction risks.",
         "steps":["Select appropriate coverage","apply & obtain policy","store policy details & schedule renewals"]},

        {"name":"Material Quality Test Certificates",
         "apply_link":"https://bis.gov.in",
         "why":"Proof that construction materials meet quality specifications.",
         "steps":["Test samples at NABL lab","retain certificates","reject non-conforming material"]},

        {"name":"Labor Law Compliance Records",
         "apply_link":"https://labour.gov.in",
         "why":"Proof of compliance with labour & welfare laws.",
         "steps":["Maintain attendance & payment records","ensure statutory benefits","retain proof"]},

        {"name":"Excavation & Earthworks Safety Plan",
         "apply_link":"https://safetyaudit.gov.in",
         "why":"Prevent collapse & protect workers during earthworks.",
         "steps":["Prepare safety plan","install shoring/benching","inspect daily"]},

        {"name":"Noise & Vibration Monitoring Report",
         "apply_link":"https://cpcb.nic.in",
         "why":"Ensure environmental and worker safety re noise exposure.",
         "steps":["Monitor levels","record and mitigate exceedances","retain reports"]},

        {"name":"Temporary Works Permit",
         "apply_link":"https://municipal.gov.in",
         "why":"Authorization for temporary structures & services on site.",
         "steps":["Apply to local authority","submit drawings & method statements","obtain permit"]},

        {"name":"Emergency Medical Response Plan",
         "apply_link":"https://health.gov.in",
         "why":"Procedures for onsite medical emergencies & first response.",
         "steps":["Prepare emergency procedures","arrange first-aid coverage","train staff & record drills"]}
    ]
}

DOCUMENT_NAME_SYNONYMS = {
    # Construction - Real Estate
    "RERA Registration Documents": "RERA Registration Certificate",
    "Building Plan Approval": "Building Completion Certificate",
    "Fire Safety Clearance Certificate": "Fire & Emergency Evacuation Plan",
    "Labor Welfare Fund Records": "Labor Law Compliance Records",
    "Material Quality Test Reports": "Material Quality Test Certificates",
    "Contractor License": "Contractor Safety Training Records",
    "Safety Training Attendance Sheet": "Contractor Safety Training Records",
    "Site Safety Manual": "Worksite Safety Audit",
    "Waste Disposal Records": "Environmental Compliance Waste Disposal Authorization",
    "Municipal Utility No Objection Documents": "Temporary Works Permit",
    "Accident Register": "Emergency Medical Response Plan",

    # Chemical - Pharma
    "Chemical Safety Data Sheets": "Chemical Safety Data Sheets (MSDS)",
    "Batch Manufacturing Records": "Batch Manufacturing Records",
    "Calibration Records": "Equipment Calibration Records",

    # Manufacturing
    "PPE Issue Register": "PPE Inspection Records",
    "Accident & Incident Register": "Emergency Response Plan",

    # Healthcare
    "Waste Disposal Log": "Bio-Medical Waste Authorization",
    "Equipment Calibration Records": "Equipment Calibration Records",

    # IT Offices
    "Workplace Safety Guidelines": "Workplace Safety Guidelines",
    "Visitor Log Book": "Access Control Logs"
}




# Page configuration
st.set_page_config(
    page_title="ComplySync AI - Compliance Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Clean Corporate CSS Theme
st.markdown("""
<style>
    /* Main Theme - Clean Corporate Look */
    .main {
        background: white;
    }
    
    .stApp {
        background: #F9F9F9;
    }
    
    .main-header {
        font-size: 2.5rem;
        text-align: center;
        margin-bottom: 0.5rem;
        font-weight: 800;
        color: #2d3748;
    }
    
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
        font-size: 1.1rem;
        font-weight: 500;
    }
    
    /* Premium Cards */
    .card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        margin-bottom: 1.5rem;
        border: 1px solid #eef2f7;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(0,0,0,0.12);
    }
    
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        color: #2d3748;
        margin-bottom: 1rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        border: 1px solid #eef2f7;
    }
    
    .metric-value {
        font-size: 2.2rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }
    
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
        font-weight: 600;
    }
    
    /* Status Cards */
    .status-card {
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        text-align: center;
        border: 1px solid #eef2f7;
    }
    
    .status-pass { 
        background: white;
        border-left: 6px solid #4caf50;
        color: #2d3748;
    }
    .status-pending { 
        background: white;
        border-left: 6px solid #ffa726;
        color: #2d3748;
    }
    .status-fail { 
        background: white;
        border-left: 6px solid #dc3545;
        color: #2d3748;
    }
    .status-expired { 
        background: white;
        border-left: 6px solid #f4511e;
        color: #2d3748;
    }
    
    /* Status Badges */
    .status-badge {
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        display: inline-block;
        margin: 0.2rem;
    }
    
    .status-pass-badge { 
        background: #4caf50;
        color: white;
    }
    .status-fail-badge { 
        background: #dc3545;
        color: white;
    }
    .status-pending-badge { 
        background: #ffa726;
        color: white;
    }
    .status-expired-badge { 
        background: #f4511e;
        color: white;
    }
    
    /* Risk Badges */
    .risk-badge {
        padding: 0.3rem 0.8rem;
        border-radius: 15px;
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        display: inline-block;
        margin: 0.2rem;
    }
    
    .risk-high-badge { 
        background: #dc3545;
        color: white;
    }
    .risk-medium-badge { 
        background: #ffa726;
        color: white;
    }
    .risk-low-badge { 
        background: #4caf50;
        color: white;
    }
    
    /* Section Titles */
    .section-title {
        font-size: 1.4rem;
        font-weight: 800;
        color: #2d3748;
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.8rem;
        border-bottom: 3px solid #667eea;
    }
    
    /* AI Insights */
    .ai-insight {
        background: white;
        color: #2d3748;
        padding: 1.2rem;
        border-radius: 12px;
        margin: 0.8rem 0;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        border-left: 4px solid #667eea;
        border: 1px solid #eef2f7;
    }
    
    /* Priority Item Cards */
    .priority-card {
        background: white;
        padding: 1.5rem;
        margin: 1rem 0;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        transition: transform 0.2s ease;
        border: 1px solid #eef2f7;
        border-left: 6px solid;
    }
    
    .priority-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 25px rgba(0,0,0,0.12);
    }
    
    .priority-card-critical {
        border-left-color: #dc3545;
    }
    
    .priority-card-urgent {
        border-left-color: #ffa726;
    }
    
    .priority-card-high-risk {
        border-left-color: #ffa726;
    }
    
    /* Buttons */
    .stButton button {
        border-radius: 8px !important;
        padding: 0.8rem 1.5rem !important;
        font-weight: 700 !important;
        border: none !important;
        background: #667eea !important;
        color: white !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.3) !important;
    }
    
    /* Sidebar */
    .css-1d391kg {
        background: #2d3748 !important;
    }
    
    .sidebar-header {
        background: #667eea;
        color: white;
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        text-align: center;
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
    }
    
    /* Executive Summary Text Area */
    .executive-summary {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        border: 1px solid #eef2f7;
    }
    
    /* Quick Actions Panel */
    .quick-actions-panel {
        background: white;
        padding: 2rem;
        border-radius: 12px;
        border: 1px solid #eef2f7;
        margin: 2rem 0;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    }
    
    /* Days Indicator */
    .days-indicator {
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 700;
        display: inline-block;
        margin: 0.2rem;
    }
    
    .days-overdue {
        background: #dc3545;
        color: white;
    }
    
    .days-remaining {
        background: #4caf50;
        color: white;
    }
    
    .days-warning {
        background: #ffa726;
        color: white;
    }
    
    /* Risk Alert Cards */
    .risk-alert-card {
        background: white;
        padding: 1.2rem;
        margin: 0.8rem 0;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        border-left: 6px solid;
        border: 1px solid #eef2f7;
    }
    
    .risk-alert-critical {
        border-left-color: #dc3545;
        background: linear-gradient(135deg, #fff5f5 0%, #ffe6e6 100%);
    }
    
    .risk-alert-high {
        border-left-color: #ff6b6b;
        background: linear-gradient(135deg, #fff9e6 0%, #fff0cc 100%);
    }
    
    .risk-alert-medium {
        border-left-color: #ffd93d;
        background: linear-gradient(135deg, #f0fff4 0%, #e6ffe6 100%);
    }
    
    /* Urgency Badge */
    .urgency-badge {
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 700;
        display: inline-block;
        margin: 0.2rem;
        background: #ffa726;
        color: white;
    }
</style>
""", unsafe_allow_html=True)



class ComplianceDashboard:
    
    
    def __init__(self):
        self.sheets_data = {}
        self.severity_weights = {'HIGH': 10, 'MEDIUM': 5, 'LOW': 2}
        self.data_loaded = False
        
    def load_data(self, uploaded_file):
        """Load multi-sheet Excel data"""
        try:
            if uploaded_file.name.endswith('.xlsx'):
                excel_file = pd.ExcelFile(uploaded_file)
                for sheet_name in excel_file.sheet_names:
                    self.sheets_data[sheet_name] = pd.read_excel(uploaded_file, sheet_name=sheet_name)
                
                # Validate and process each sheet
                for sheet_name, df in self.sheets_data.items():
                    df['Expiry_Date'] = pd.to_datetime(
                    df['Expiry_Date'],
                    dayfirst=True,
                    errors='coerce'
                    )


                    df['Current_Status'] = df['Current_Status'].fillna('PENDING')
                    df['Risk_Severity'] = df['Risk_Severity'].fillna('MEDIUM')
                
                self.data_loaded = True
                return True
            else:
                st.error("❌ Please upload an Excel (.xlsx) file")
                return False
        except Exception as e:
            st.error(f"❌ Error loading data: {str(e)}")
            return False

    def calculate_days_remaining(self, expiry_date):
        """Calculate days remaining until expiry"""
        if pd.isna(expiry_date):
            return -999
        today = datetime.now().date()
        try:
            expiry_date = expiry_date.date()
            return (expiry_date - today).days
        except:
            return -999

    def calculate_days_overdue(self, expiry_date):
        """Calculate days overdue for expired items"""
        if pd.isna(expiry_date):
            return 0
        today = datetime.now().date()
        try:
            expiry_date = expiry_date.date()
            if expiry_date < today:
                return (today - expiry_date).days
            else:
                return 0
        except:
            return 0

    def calculate_health_score(self, df):
        """Calculate health score for a dataframe"""
        if len(df) == 0:
            return 100
        
        total_risk = 0
        max_risk = 0
        
        for _, row in df.iterrows():
            days_remaining = self.calculate_days_remaining(row['Expiry_Date'])
            status = row['Current_Status']
            severity = self.severity_weights.get(row['Risk_Severity'], 5)
            
            # Risk calculation
            if days_remaining < 0 or status in ['FAIL', 'PENDING']:
                risk_factor = 100
            elif days_remaining <= 7:
                risk_factor = 90
            elif days_remaining <= 30:
                risk_factor = 75
            elif days_remaining <= 90:
                risk_factor = 50
            else:
                risk_factor = 10
                
            total_risk += risk_factor * severity
            max_risk += 100 * severity
        
        health_score = max(0, 100 - (total_risk / max_risk) * 100)
        return round(health_score, 1)

    def get_priority_risks(self, df):
        """Get high priority risks - ALL items without limits"""
        df_copy = df.copy()
        df_copy['Days_Remaining'] = df_copy['Expiry_Date'].apply(self.calculate_days_remaining)
        df_copy['Days_Overdue'] = df_copy['Expiry_Date'].apply(self.calculate_days_overdue)
        
        # Critical Failures - All items with FAIL status and HIGH risk
        critical_failures = df_copy[
            (df_copy['Current_Status'] == 'FAIL') & 
            (df_copy['Risk_Severity'] == 'HIGH')
        ]
        
        # Urgent Expiry - All expired items or items expiring within 7 days
        urgent_expiry = df_copy[
            (df_copy['Days_Remaining'] < 0) | 
            (df_copy['Days_Remaining'] <= 7)
        ]
        
        # High Risk Pending - All PENDING items with HIGH risk
        high_risk_pending = df_copy[
            (df_copy['Current_Status'] == 'PENDING') & 
            (df_copy['Risk_Severity'] == 'HIGH')
        ]
        
        return {
            'critical_failures': critical_failures,
            'urgent_expiry': urgent_expiry,
            'high_risk_pending': high_risk_pending
        }

    def calculate_sheet_risk_summary(self, df):
        """Calculate comprehensive risk summary for a sheet"""
        total_items = len(df)
        
        # Status counts
        pass_count = len(df[df['Current_Status'] == 'PASS'])
        pending_count = len(df[df['Current_Status'] == 'PENDING'])
        fail_count = len(df[df['Current_Status'] == 'FAIL'])
        
        # Risk level counts
        high_risk_count = len(df[df['Risk_Severity'] == 'HIGH'])
        medium_risk_count = len(df[df['Risk_Severity'] == 'MEDIUM'])
        low_risk_count = len(df[df['Risk_Severity'] == 'LOW'])
        
        # Expiry analysis
       
        expired_count = df[df['Expiry_Date'].notna() & 
                   (df['Expiry_Date'] < datetime.now())].shape[0]
        
        expiring_soon = df[df['Expiry_Date'].notna() & 
                   (df['Expiry_Date'] >= datetime.now()) &
                   (df['Expiry_Date'] <= (datetime.now() + timedelta(days=30)))].shape[0]

        # Priority risks
        priority_risks_data = self.get_priority_risks(df)
        priority_risks = len(pd.concat(priority_risks_data.values()).drop_duplicates()) if any(len(df) > 0 for df in priority_risks_data.values()) else 0
        
        return {
            'total_items': total_items,
            'pass_count': pass_count,
            'pending_count': pending_count,
            'fail_count': fail_count,
            'high_risk_count': high_risk_count,
            'medium_risk_count': medium_risk_count,
            'low_risk_count': low_risk_count,
            'expired_count': expired_count,
            'expiring_soon': expiring_soon,
            'priority_risks': priority_risks,
            'health_score': self.calculate_health_score(df)
        }

    def generate_executive_summary(self, df):
        """Generate concise executive summary text"""
        health_score = self.calculate_health_score(df)
        summary = self.calculate_sheet_risk_summary(df)
        
        if health_score >= 80:
            status = "excellent"
            tone = "positive"
        elif health_score >= 60:
            status = "moderate" 
            tone = "cautionary"
        else:
            status = "critical"
            tone = "urgent"
        
        critical_items = []
        if summary['fail_count'] > 0:
            critical_items.append(f"{summary['fail_count']} failed compliance items")
        if summary['expired_count'] > 0:
            critical_items.append(f"{summary['expired_count']} expired documents")
        if summary['high_risk_count'] > 0:
            critical_items.append(f"{summary['high_risk_count']} high-risk items")
        
        critical_text = ", ".join(critical_items)
        
        if tone == "positive":
            return f"Compliance health is {status} with a score of {health_score}%. The organization demonstrates strong compliance posture with minimal risks requiring attention."
        elif tone == "cautionary":
            return f"Compliance health is {status} with a score of {health_score}%. Key areas require attention including {critical_text}. Proactive measures are recommended to maintain compliance standards."
        else:
            return f"Compliance health is {status} with a score of {health_score}%. Immediate action is required to address {critical_text}. Urgent remediation needed to prevent compliance breaches."

    def generate_ai_insights(self, df):
        """Generate AI-powered insights with structured bullet points"""
        if len(df) == 0:
            return ["📊 No data available for analysis"]
        
        health_score = self.calculate_health_score(df)
        summary = self.calculate_sheet_risk_summary(df)
        
        insights = []
        
        # Critical information first
        insights.append(f"• **Overall Health Score**: {health_score}%")
        insights.append(f"• **Critical Items**: {summary['fail_count']} Failed, {summary['expired_count']} Expired, {summary['high_risk_count']} High Risk")
        
        # Status analysis
        insights.append(f"• **Status Breakdown**: {summary['pass_count']} Pass, {summary['pending_count']} Pending, {summary['fail_count']} Fail")
        
        # Risk analysis
        if summary['high_risk_count'] > 0:
            insights.append(f"• **High Priority**: {summary['high_risk_count']} items require immediate attention")
        if summary['medium_risk_count'] > 0:
            insights.append(f"• **Medium Priority**: {summary['medium_risk_count']} items need monitoring")
        
        # Expiry analysis
        if summary['expired_count'] > 0:
            insights.append(f"• **Expired Items**: {summary['expired_count']} documents require renewal")
        if summary['expiring_soon'] > 0:
            insights.append(f"• **Expiring Soon**: {summary['expiring_soon']} items will expire within 30 days")
        
        # Priority risks
        if summary['priority_risks'] > 0:
            insights.append(f"• **Urgent Actions**: {summary['priority_risks']} critical items need resolution")
        
        return insights

    def generate_risk_alerts(self, df):
        """Generate risk alerts for critical compliance issues"""
        if len(df) == 0:
            return []
        
        alerts = []
        priority_risks = self.get_priority_risks(df)
        
        # Critical Failures Alert
        if len(priority_risks['critical_failures']) > 0:
            count = len(priority_risks['critical_failures'])
            alerts.append({
                'type': 'critical',
                'title': '🚨 Critical Failures Detected',
                'message': f'{count} items have FAILED with HIGH risk severity',
                'count': count
            })
        
        # Urgent Expiry Alert
        if len(priority_risks['urgent_expiry']) > 0:
            count = len(priority_risks['urgent_expiry'])
            alerts.append({
                'type': 'high',
                'title': '⏰ Urgent Expiry Alerts',
                'message': f'{count} items are expired or expiring within 7 days',
                'count': count
            })
        
        # High Risk Pending Alert
        if len(priority_risks['high_risk_pending']) > 0:
            count = len(priority_risks['high_risk_pending'])
            alerts.append({
                'type': 'medium',
                'title': '⚠️ High Risk Pending Items',
                'message': f'{count} PENDING items with HIGH risk severity',
                'count': count
            })
        
        return alerts

        
    def generate_pdf_report(self, df, sheet_name="All Sheets", report_type="Comprehensive Report"):
        from fpdf import FPDF
        import pandas as pd
        from datetime import datetime

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=8)
        pdf.add_page()

    # HEADER
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, "ComplySync AI - Compliance Report", 0, 1, "C")
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 7, f"Report Type: {report_type}", 0, 1)
        pdf.cell(0, 7, f"Generated On: {datetime.now().strftime('%Y-%m-%d %H:%M')}", 0, 1)
        pdf.cell(0, 7, f"Sheet: {sheet_name}", 0, 1)
        pdf.ln(3)

    # SUMMARY
        summary = self.calculate_sheet_risk_summary(df)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 7, f"Overall Health Score: {summary['health_score']}%", 0, 1)
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(
            0, 6,
            f"Pass: {summary['pass_count']} | Pending: {summary['pending_count']} | Fail: {summary['fail_count']}\n"
            f"High Risk: {summary['high_risk_count']} | Medium: {summary['medium_risk_count']} | Low: {summary['low_risk_count']}\n"
            f"Expired: {summary['expired_count']} | Expiring Soon: {summary['expiring_soon']}"
        )
        pdf.ln(4)

    # DATE CLEANUP
        df["Expiry_Date"] = pd.to_datetime(df["Expiry_Date"], errors="coerce").dt.date
        today = datetime.now().date()
        df["Days_Left"] = df["Expiry_Date"].apply(lambda x: (x - today).days if pd.notna(x) else None)

    # GROUP BY SECTOR
        sectors = df.groupby("Industry_Sector")

        for sector_name, sector_df in sectors:
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 14)
            pdf.cell(0, 8, f"{sector_name} - Compliance Overview", 0, 1)
            pdf.ln(1)

        # TABLE HEADER (INSIDE LOOP ✅)
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(80, 8, "Document", 1)
            pdf.cell(25, 8, "Status", 1)
            pdf.cell(25, 8, "Risk", 1)
            pdf.cell(35, 8, "Expiry", 1)
            pdf.cell(20, 8, "Action", 1)
            pdf.ln(8)

        # TABLE ROWS (INSIDE LOOP ✅)
            pdf.set_font("Helvetica", "", 10)
            for _, r in sector_df.iterrows():
                document = str(r["Document_Name"])[:43]
                status = str(r["Current_Status"])
                risk = str(r["Risk_Severity"])
                expiry = r["Expiry_Date"].strftime("%Y-%m-%d") if pd.notna(r["Expiry_Date"]) else "N/A"
                action = "V" if (status.upper() == "PASS" and r["Days_Left"] and r["Days_Left"] > 0) else "X"

                pdf.cell(80, 7, document, 1)
                pdf.cell(25, 7, status, 1)
                pdf.cell(25, 7, risk, 1)
                pdf.cell(35, 7, expiry, 1)
                pdf.cell(20, 7, action, 1)
                pdf.ln(7)

    # FOOTER (AFTER LOOP ✅)
        pdf.ln(4)
        pdf.set_font("Helvetica", "I", 9)
        pdf.cell(0, 7, "Auto-generated by ComplySync AI", 0, 1, "C")

    # RETURN BYTES (AFTER LOOP ✅)
        data = pdf.output(dest="S")
        return bytes(data)
    

    def send_email_alert(self, recipient_email, subject, message, combined_data):
        """Send professional compliance alert email with attached PDF report"""
        sender_email = "rashiigarg1411@gmail.com"
        sender_password = "reez fjie tsmk nmbr"

    # Generate PDF report dynamically
        try:
           pdf_data = self.generate_pdf_report(combined_data, sheet_name="All Data", report_type="Comprehensive Report")
        except Exception as e:
            print("❌ Report generation failed:", e)
            pdf_data = None

    # ----- Email body -----
        email_body = f"""
COMPLIANCE ALERT SUMMARY

Dear Team,

This is an automated compliance update from **ComplySync AI**.

Overall Health: {subject}
Generated On: {datetime.now().strftime('%d-%b-%Y %H:%M')}

Attached is your detailed compliance report including:
- Critical / Expiring Items
- Risk Breakdown (High, Medium, Low)
- Moderate and Active Documents
- Overall Health Summary

Please review critical items immediately and plan renewals as required.

Best regards,  
**ComplySync AI**  
Enterprise Compliance & Risk Management System
"""

    # ----- Build message -----
        msg = MIMEMultipart()
        msg["From"] = sender_email
        msg["To"] = recipient_email
        msg["Subject"] = f"Compliance Summary Report - {datetime.now().strftime('%d %b %Y')}"
        msg.attach(MIMEText(email_body, "plain"))

    # Attach PDF if generated
        if pdf_data:
           attachment = MIMEBase("application", "octet-stream")
           attachment.set_payload(pdf_data)
           encoders.encode_base64(attachment)
           attachment.add_header("Content-Disposition", "attachment", filename="ComplySync_Report.pdf")
           msg.attach(attachment)

    # ----- Send email -----
        try:
            with smtplib.SMTP("smtp.gmail.com", 587) as server:
                server.starttls()
                server.login(sender_email, sender_password)
                server.sendmail(sender_email, recipient_email, msg.as_string())
                print("✅ Email sent successfully with attached PDF report.")
                return True
        except Exception as e:
               print("❌ Email sending failed:", e)
        return False

def create_health_gauge(score):
    """Create health score gauge chart"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "COMPLIANCE HEALTH SCORE", 'font': {'size': 18, 'color': '#2d3748'}},
        delta={'reference': 70, 'increasing': {'color': "#4caf50"}},
        gauge={
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "#2d3748"},
            'bar': {'color': "#667eea"},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 50], 'color': '#ffe6e6'},
                {'range': [50, 70], 'color': '#fff9e6'},
                {'range': [70, 100], 'color': '#f0fff4'}],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 70}}))
    
    fig.update_layout(
        height=280, 
        margin=dict(t=50, b=10, l=20, r=20),
        paper_bgcolor='rgba(0,0,0,0)',
        font={'color': "#2d3748", 'family': "Arial"}
    )
    return fig

def display_status_summary(dashboard, combined_data):
    """Display comprehensive status summary with 4-column card layout"""
    st.markdown('<div class="section-title">📊 Status & Risk Summary</div>', unsafe_allow_html=True)
    
    # Overall summary
    summary = dashboard.calculate_sheet_risk_summary(combined_data)
    
    # 4-Column Card Layout for Main Indicators
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="status-card status-pass">
            <div style="text-align: center;">
                <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">✅</div>
                <div style="font-size: 2.2rem; font-weight: 800; margin-bottom: 0.5rem;">{summary['pass_count']}</div>
                <div style="font-size: 1rem; font-weight: 700; opacity: 0.9;">PASS</div>
                <div style="font-size: 0.8rem; margin-top: 0.5rem; opacity: 0.8;">
                    {summary['low_risk_count']} Low Risk Items
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="status-card status-pending">
            <div style="text-align: center;">
                <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">⏳</div>
                <div style="font-size: 2.2rem; font-weight: 800; margin-bottom: 0.5rem;">{summary['pending_count']}</div>
                <div style="font-size: 1rem; font-weight: 700; opacity: 0.9;">PENDING</div>
                <div style="font-size: 0.8rem; margin-top: 0.5rem; opacity: 0.8;">
                    {summary['medium_risk_count']} Medium Risk
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="status-card status-fail">
            <div style="text-align: center;">
                <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">❌</div>
                <div style="font-size: 2.2rem; font-weight: 800; margin-bottom: 0.5rem;">{summary['fail_count']}</div>
                <div style="font-size: 1rem; font-weight: 700; opacity: 0.9;">FAIL</div>
                <div style="font-size: 0.8rem; margin-top: 0.5rem; opacity: 0.8;">
                    {summary['high_risk_count']} High Risk
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="status-card status-expired">
            <div style="text-align: center;">
                <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">📅</div>
                <div style="font-size: 2.2rem; font-weight: 800; margin-bottom: 0.5rem;">{summary['expired_count']}</div>
                <div style="font-size: 1rem; font-weight: 700; opacity: 0.9;">EXPIRED</div>
                <div style="font-size: 0.8rem; margin-top: 0.5rem; opacity: 0.8;">
                    {summary['expiring_soon']} Expiring Soon
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)


def display_priority_risks(dashboard, combined_data):
    """Display priority risks in professional card layout"""
    priority_risks_data = dashboard.get_priority_risks(combined_data)
    
    # Create three columns for different priority types
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🔴 Critical Failures")
        critical_failures = priority_risks_data['critical_failures']
        if len(critical_failures) > 0:
            # Display ALL critical failures without any limits
            for _, risk in critical_failures.iterrows():
                display_priority_card(dashboard, risk, "critical")
        else:
            st.markdown("""
            <div class="card" style="text-align: center; padding: 2rem;">
                <div style="color: #4caf50; font-size: 2rem; margin-bottom: 1rem;">✅</div>
                <div style="color: #2d3748; font-weight: 700; font-size: 1.1rem;">No Critical Failures</div>
                <div style="color: #666; font-size: 0.9rem; margin-top: 0.5rem;">All critical items are compliant</div>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("### ⏰ Urgent Expiry")
        urgent_expiry = priority_risks_data['urgent_expiry']
        if len(urgent_expiry) > 0:
            # Display ALL urgent expiry items without any limits
            for _, risk in urgent_expiry.iterrows():
                display_priority_card(dashboard, risk, "urgent")
        else:
            st.markdown("""
            <div class="card" style="text-align: center; padding: 2rem;">
                <div style="color: #4caf50; font-size: 2rem; margin-bottom: 1rem;">✅</div>
                <div style="color: #2d3748; font-weight: 700; font-size: 1.1rem;">No Urgent Expiries</div>
                <div style="color: #666; font-size: 0.9rem; margin-top: 0.5rem;">All documents are up to date</div>
            </div>
            """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("### ⚠️ High Risk Pending")
        high_risk_pending = priority_risks_data['high_risk_pending']
        if len(high_risk_pending) > 0:
            # Display ALL high risk pending items without any limits
            for _, risk in high_risk_pending.iterrows():
                display_priority_card(dashboard, risk, "high-risk")
        else:
            st.markdown("""
            <div class="card" style="text-align: center; padding: 2rem;">
                <div style="color: #4caf50; font-size: 2rem; margin-bottom: 1rem;">✅</div>
                <div style="color: #2d3748; font-weight: 700; font-size: 1.1rem;">No High Risk Pending</div>
                <div style="color: #666; font-size: 0.9rem; margin-top: 0.5rem;">All pending items are low risk</div>
            </div>
            """, unsafe_allow_html=True)

def display_priority_card(dashboard, risk, card_type):
    """Display individual priority item as professional card (clean HTML-safe version)"""
    import re

    # Helper to clean HTML tags from any Excel field that might contain <div> etc.
    def clean_html(raw_html):
        cleanr = re.compile('<.*?>')
        return re.sub(cleanr, '', str(raw_html))

    # Clean all text fields before displaying
    document_name = clean_html(risk.get('Document_Name', 'Unknown'))
    industry_sector = clean_html(risk.get('Industry_Sector', 'Unknown'))
    sheet_name = clean_html(risk.get('Sheet_Name', 'Unknown'))
    current_status = clean_html(risk.get('Current_Status', 'Unknown'))
    risk_severity = clean_html(risk.get('Risk_Severity', 'Unknown'))

    # Days calculations
    days_remaining = dashboard.calculate_days_remaining(risk['Expiry_Date'])
    days_overdue = dashboard.calculate_days_overdue(risk['Expiry_Date'])

    # Determine card styling based on type
    if card_type == "critical":
        card_class = "priority-card priority-card-critical"
        status_badge = "status-fail-badge"
        urgency_text = "CRITICAL FAILURE"
    elif card_type == "urgent":
        card_class = "priority-card priority-card-urgent"
        status_badge = "status-expired-badge" if days_remaining < 0 else "status-pending-badge"
        urgency_text = "EXPIRED" if days_remaining < 0 else "URGENT"
    else:  # high-risk
        card_class = "priority-card priority-card-high-risk"
        status_badge = "status-pending-badge"
        urgency_text = "HIGH RISK"

    # Determine risk badge
    risk_badge = f"risk-{risk_severity.lower()}-badge"

    # Days indicator text
    if days_remaining < 0:
        days_display = f"{abs(days_overdue)} Days OVERDUE"
        days_class = "days-indicator days-overdue"
    elif days_remaining <= 7:
        days_display = f"{days_remaining} Days LEFT"
        days_class = "days-indicator days-warning"
    else:
        days_display = f"{days_remaining} Days LEFT"
        days_class = "days-indicator days-remaining"

    # Render card
    st.markdown(f"""
    <div class="{card_class}">
        <div style="display: flex; align-items: start; margin-bottom: 1rem;">
            <span style="font-size: 1.5rem; margin-right: 0.8rem;">📋</span>
            <div style="flex: 1;">
                <div style="font-weight: 700; font-size: 1.1rem; color: #2d3748; margin-bottom: 0.5rem;">{document_name}</div>
                <div style="margin-bottom: 0.8rem;">
                    <span class="status-badge {status_badge}">{current_status}</span>
                    <span class="risk-badge {risk_badge}">{risk_severity} Risk</span>
                </div>
                <div style="font-size: 0.85rem; color: #666; margin-bottom: 0.8rem;">
                    🏭 {industry_sector} • ⚠️ {risk_severity} Risk • 📑 {sheet_name}
                </div>
            </div>
        </div>
        <div style="display: flex; justify-content: space-between; align-items: end;">
            <div></div>
            <div style="text-align: right;">
                <div class="urgency-badge">{urgency_text}</div>
                <div class="{days_class}" style="margin-top: 0.5rem;">{days_display}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)



def display_risk_alerts(dashboard, combined_data):
    """Display risk alerts in a prominent section"""
    alerts = dashboard.generate_risk_alerts(combined_data)
    
    if alerts:
        st.markdown('<div class="section-title">🚨 Risk Alerts</div>', unsafe_allow_html=True)
        
        for alert in alerts:
            alert_class = f"risk-alert-{alert['type']}"
            icon = "🔴" if alert['type'] == 'critical' else "🟡" if alert['type'] == 'high' else "🟠"
            
            st.markdown(f"""
            <div class="risk-alert-card {alert_class}">
                <div style="display: flex; align-items: center; justify-content: between;">
                    <div style="flex: 1;">
                        <div style="display: flex; align-items: center; gap: 1rem;">
                            <span style="font-size: 1.5rem;">{icon}</span>
                            <div>
                                <div style="font-weight: 700; font-size: 1.1rem; color: #2d3748; margin-bottom: 0.3rem;">
                                    {alert['title']}
                                </div>
                                <div style="color: #666; font-size: 0.9rem;">
                                    {alert['message']}
                                </div>
                            </div>
                        </div>
                    </div>
                    <div style="background: white; padding: 0.5rem 1rem; border-radius: 20px; font-weight: 700; color: #2d3748; border: 2px solid currentColor;">
                        {alert['count']} Items
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

def display_quick_actions(dashboard, health_score, summary , combined_data):
    """Display consolidated quick actions panel"""
    st.markdown('<div class="section-title">🚀 Quick Actions</div>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="quick-actions-panel">
        <div style="text-align: center; margin-bottom: 2rem;">
            <h3 style="color: #2d3748; margin-bottom: 0.5rem;">Generate Reports & Alerts</h3>
            <p style="color: #666; margin: 0;">Export compliance data and configure automated alerts</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📄 Report Generation")
        
        
        if st.button("📊 Generate PDF Report", use_container_width=True, key="generate_pdf"):
            with st.spinner("Generating PDF report..."):
                try:
                    pdf_data = dashboard.generate_pdf_report(combined_data, "All Sheets")
                    st.download_button(
                        label="📥 Download PDF Report",
                        data=pdf_data,
                        file_name=f"compliance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                        key="download_pdf"
                    )
                    st.success("✅ PDF report generated successfully!")
                except Exception as e:
                    st.error(f"❌ Error generating report: {str(e)}")
    
    with col2:
        st.markdown("### 📧 Email Alerts")
        email_address = st.text_input("Email Address", placeholder="your.email@company.com", key="email_input")
        
        
        if st.button("📨 Send Test Email", use_container_width=True, key="send_email"):
            if email_address:
                subject = f"ComplySync AI Test Alert - {datetime.now().strftime('%Y-%m-%d')}"
                message = f"""COMPLIANCE ALERT SUMMARY

Overall Health Score: {health_score}%

STATUS BREAKDOWN:
- Pass: {summary['pass_count']} items
- Pending: {summary['pending_count']} items  
- Fail: {summary['fail_count']} items

RISK ANALYSIS:
- High Risk: {summary['high_risk_count']} items
- Medium Risk: {summary['medium_risk_count']} items
- Low Risk: {summary['low_risk_count']} items

URGENT ITEMS:
- Expired: {summary['expired_count']} items
- Expiring Soon: {summary['expiring_soon']} items
- Priority Risks: {summary['priority_risks']} items

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}

This is a demonstration of the email alert system."""
                
                
                if dashboard.send_email_alert(email_address, subject, message , combined_data):
                    
                
                    st.success("✅ Test email prepared successfully!")
            else:
                st.warning("⚠️ Please enter an email address")
    
    st.markdown("</div>", unsafe_allow_html=True)


FORCE_MUST_HAVE_DOCS = {
    "Food & Hospitality": [
        "FSSAI Food Safety License",
        "Employee Food Handler Medical Certificates",
        "Allergen Control Procedure",
        "Water Potability Test Report"
    ],
    "Construction - Real Estate": [
        "Building Completion Certificate",
        "Temporary Works Permit",
        "Insurance Policy for Construction",
        "Noise & Vibration Monitoring Report"
    ],
    "Manufacturing": [
        "Factory License",
        "Hazardous Waste Management Approval",
        "Boiler Inspection Certificate",
        "Emergency Response Plan"
    ],
    "Healthcare": [
        "NABH Accreditation Docs",
        "OT Sterilization Logs",
        "Medical Gas Pipeline Safety Certificate",
        "Infection Control SOP"
    ],
    "Chemical - Pharma": [
        "GMP Compliance Certificate",
        "Hazardous Chemical Storage Permit",
        "Emergency Spill Response Plan",
        "REACH Compliance Docs"
    ],
    "Energy - Oil & Gas": [
        "Explosive License",
        "Fire & Safety Audit",
        "Transportation Safety Compliance",
        "Pressure Vessel Inspection Certificate"
    ],
    "IT - Corporate Offices": [
        "ISO 27001 Information Security Certificate",
        "Cybersecurity Compliance Audit",
        "Data Privacy Policy Document",
        "Access Control Logs"
    ]
}

def doc_present(required_doc, available_docs, sector):
    
    # Normalize available docs via synonym mapping
    normalized_available = []
    for doc in available_docs:
        normalized_available.append(DOCUMENT_NAME_SYNONYMS.get(doc, doc))  # Replace if mapped
    
    # Business rule: Force some key docs to always appear in Missing
    if required_doc in FORCE_MUST_HAVE_DOCS.get(sector, []):
        return False

    # Fuzzy match
    for doc in normalized_available:
        if fuzz.token_set_ratio(required_doc.lower(), doc.lower()) >= 80:
            return True

    return False



def display_individual_sheet_view(dashboard, sheet_name, df=None):
    """Display detailed analysis for individual sheet"""
    
    if sheet_name not in dashboard.sheets_data:
        st.error(f"❌ Sheet '{sheet_name}' not found in data")
        return
    
    df = dashboard.sheets_data[sheet_name].copy()
    
    st.markdown(f'<div class="section-title">📋 {sheet_name} - Detailed Analysis</div>', unsafe_allow_html=True)
    
    health_score = dashboard.calculate_health_score(df)
    summary = dashboard.calculate_sheet_risk_summary(df)
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.plotly_chart(create_health_gauge(health_score), use_container_width=True)
    with col2:
        insights = dashboard.generate_ai_insights(df)
        insight_text = "\n".join([f"• {x}" for x in insights])
        st.markdown(f"<b>🤖 AI Insights:</b><br>{insight_text}", unsafe_allow_html=True)

        executive_summary = dashboard.generate_executive_summary(df)
        st.markdown(f"<b>📋 Executive Summary:</b><br>{executive_summary}", unsafe_allow_html=True)
    
    display_risk_alerts(dashboard, df)
    display_status_summary(dashboard, df)
    display_priority_risks(dashboard, df)

    # ✅ Sector Compliance (CORRECTLY INDENTED INSIDE FUNCTION)
    if "Industry_Sector" in df.columns and "Document_Name" in df.columns:

        sector = df["Industry_Sector"].dropna().iloc[0]
        available_docs = [str(x).strip() for x in df["Document_Name"].dropna().unique().tolist()]

        if sector in REQUIRED_DOCS:
            st.markdown(f"<h4 style='margin-top:25px; font-weight:600;'>🧭 Sector Compliance Essentials: {sector}</h4>", unsafe_allow_html=True)

            required_items = REQUIRED_DOCS[sector]

            col_left, col_right = st.columns(2)
            col_left.markdown("### ✅ Present & Verified")
            col_right.markdown("### ❌ Missing / Required")

            for item in required_items:
                name = item["name"]
                link = item["apply_link"]
                why = item["why"]
                steps = item["steps"]

                present = doc_present(name, available_docs, sector)

                if present:
                    col_left.markdown(f"""
                    <div style="background:#e6ffed; border-left:5px solid #28a745; padding:12px; border-radius:6px; margin-bottom:8px;">
                        ✅ <b>{name}</b><br><span style="font-size:13px;color:#2d7a42;">Status: Present</span>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    col_right.markdown(f"""
                    <div style="background:#ffecec; border-left:5px solid #d90000; padding:12px; border-radius:6px; margin-bottom:8px;">
                        ❌ <b>{name}</b><br><span style="font-size:13px;color:#7a0000;">Status: Missing</span><br>
                        <a href="{link}" target="_blank">🔗 Apply / Learn More</a><br>
                        <b>Why Required:</b> {why}
                    </div>
                    """, unsafe_allow_html=True)

                    with col_right.expander(f"🛠 Steps to Obtain {name}"):
                        for step in steps:
                            st.write(f"- {step}")

    display_quick_actions(dashboard, health_score, summary, df)




def display_dashboard_view(dashboard, combined_data, selected_sheets):
    """Display the main dashboard view"""
    
    # Executive Summary
    st.markdown('<div class="section-title">📊 Executive Summary</div>', unsafe_allow_html=True)
    
    health_score = dashboard.calculate_health_score(combined_data)
    summary = dashboard.calculate_sheet_risk_summary(combined_data)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.plotly_chart(create_health_gauge(health_score), use_container_width=True)
    
    with col2:
        st.markdown('<div class="section-title">🤖 AI Insights & Recommendations</div>', unsafe_allow_html=True)
        insights = dashboard.generate_ai_insights(combined_data)
        
        insight_text = "\n".join([f"• {insight}" for insight in insights])
        st.markdown(f"""
        <div class="ai-insight">
            <div style="font-size: 0.95rem; line-height: 1.6; margin: 0;">
                {insight_text}
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Executive Summary Text
        st.markdown('<div class="section-title">📋 Executive Summary</div>', unsafe_allow_html=True)
        executive_summary = dashboard.generate_executive_summary(combined_data)
        st.markdown(f"""
        <div class="executive-summary">
            <div style="font-size: 1rem; line-height: 1.6; color: #2d3748; font-weight: 500;">
                {executive_summary}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Risk Alerts
    display_risk_alerts(dashboard, combined_data)
    
    # Status and Risk Summary
    display_status_summary(dashboard, combined_data)
    
    # Sheet-wise Summary
    st.markdown('<div class="section-title">📑 Sheet-wise Analysis</div>', unsafe_allow_html=True)
    
    if selected_sheets:
        num_cols = min(len(selected_sheets), 4)
        cols = st.columns(num_cols)
        
        for i, sheet_name in enumerate(selected_sheets):
            col_idx = i % num_cols
            with cols[col_idx]:
                if sheet_name in dashboard.sheets_data:
                    df = dashboard.sheets_data[sheet_name]
                    sheet_summary = dashboard.calculate_sheet_risk_summary(df)
                    
                    icon = "📋"
                    if "GST" in sheet_name: icon = "💰"
                    elif "Machine" in sheet_name: icon = "⚙️"
                    elif "Employee" in sheet_name: icon = "👥"
                    elif "Vendor" in sheet_name: icon = "🏢"
                    
                    health_color = "#4caf50" if sheet_summary['health_score'] >= 70 else "#ffa726" if sheet_summary['health_score'] >= 50 else "#dc3545"
                    
                    st.markdown(f"""
                    <div class="card">
                        <div style="text-align: center;">
                            <div style="font-size: 2rem; margin-bottom: 0.8rem;">{icon}</div>
                            <div style="font-weight: 700; margin-bottom: 0.5rem; color: #2d3748; font-size: 1rem; word-wrap: break-word;">{sheet_name}</div>
                            <div style="font-size: 1.8rem; font-weight: 800; color: {health_color}; margin-bottom: 0.5rem;">{sheet_summary['health_score']:.1f}%</div>
                            <div style="color: #666; font-size: 0.8rem; margin-bottom: 0.8rem;">Health Score</div>
                            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; font-size: 0.75rem;">
                                <div>
                                    <div style="font-weight: 700;">{sheet_summary['total_items']}</div>
                                    <div style="color: #666;">Items</div>
                                </div>
                                <div>
                                    <div style="font-weight: 700; color: #dc3545;">{sheet_summary['expired_count']}</div>
                                    <div style="color: #666;">Expired</div>
                                </div>
                                <div>
                                    <div style="font-weight: 700; color: #ffa726;">{sheet_summary['pending_count']}</div>
                                    <div style="color: #666;">Pending</div>
                                </div>
                                <div>
                                    <div style="font-weight: 700; color: #dc3545;">{sheet_summary['fail_count']}</div>
                                    <div style="color: #666;">Failed</div>
                                </div>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
    
    # Priority Risks
    st.markdown('<div class="section-title">🚨 Priority Action Items</div>', unsafe_allow_html=True)
    display_priority_risks(dashboard, combined_data)
    
    # Quick Actions
    display_quick_actions(dashboard, health_score, summary, combined_data)

def main():
    st.markdown('<h1 class="main-header">🛡️ ComplySync AI</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Enterprise Compliance Management Platform</p>', unsafe_allow_html=True)
    
    # Initialize session state
    if 'dashboard' not in st.session_state:
        st.session_state.dashboard = ComplianceDashboard()
    if 'current_sheet' not in st.session_state:
        st.session_state.current_sheet = "DASHBOARD"
    if 'selected_sheets' not in st.session_state:
        st.session_state.selected_sheets = []
    if 'data_processed' not in st.session_state:
        st.session_state.data_processed = False
    
    dashboard = st.session_state.dashboard
    
    # Sidebar
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-header">
            <h3 style="margin: 0 0 8px 0;">🚀 ComplySync AI</h3>
            <p style="margin: 0; font-size: 0.9rem;">Compliance Intelligence Platform</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### 📁 Data Upload")
        uploaded_file = st.file_uploader("Upload Excel File", type=['xlsx'], key="file_uploader")
        
        if uploaded_file and not dashboard.data_loaded:
            if st.button("🚀 Process Data", type="primary", use_container_width=True, key="process_data"):
                with st.spinner("📊 Loading compliance data..."):
                    if dashboard.load_data(uploaded_file):
                        st.session_state.selected_sheets = list(dashboard.sheets_data.keys())
                        st.session_state.data_processed = True
                        st.success(f"✅ Loaded {len(dashboard.sheets_data)} sheets")
                        st.info("💡 All sheets selected by default for comprehensive analysis")
                        st.rerun()
        
        if dashboard.data_loaded:
            st.markdown("### 📊 Navigation")
            
            if st.button("📈 Dashboard Overview", use_container_width=True, 
                        type="primary" if st.session_state.current_sheet == "DASHBOARD" else "secondary",
                        key="nav_dashboard"):
                st.session_state.current_sheet = "DASHBOARD"
                st.rerun()
            
        
            st.markdown("### 🔍 Analysis Mode")
            analysis_mode = st.radio(
                "Choose Report Mode:",
                ["All Sheets (Combined)", "Individual Sheet"],
                index=0 if st.session_state.current_sheet == "DASHBOARD" else 1
            )

            if analysis_mode == "All Sheets (Combined)":
    # Combined dashboard mode
                st.session_state.selected_sheets = list(dashboard.sheets_data.keys())
                st.session_state.current_sheet = "DASHBOARD"

            else:
    # Individual sheet mode
               st.markdown("### 📋 Select a Sheet")
               for sheet_name in dashboard.sheets_data.keys():
                   button_type = "primary" if st.session_state.current_sheet == sheet_name else "secondary"

                   if st.button(
                      f"📄 {sheet_name}",
                      use_container_width=True,
                      type=button_type,
                      key=f"nav_{sheet_name}"
                    ):
                      st.session_state.current_sheet = sheet_name
                      st.session_state.selected_sheets = [sheet_name]   # ✅ Only this sheet
                      st.rerun()



    # Main content area
    if not dashboard.data_loaded:
        display_welcome_screen()
        return

    # Get combined data for selected sheets
    combined_data = pd.DataFrame()
    for sheet_name in st.session_state.selected_sheets:
        if sheet_name in dashboard.sheets_data:
            df = dashboard.sheets_data[sheet_name].copy()
            df['Sheet_Name'] = sheet_name
            combined_data = pd.concat([combined_data, df], ignore_index=True)
    
    if len(combined_data) == 0:
        st.warning("⚠️ Please select at least one sheet to analyze")
        st.info("💡 Use the checkboxes in the sidebar to select individual sheets")
        return

    # Display appropriate view based on selection
    if st.session_state.current_sheet == "DASHBOARD":
        display_dashboard_view(dashboard, combined_data, st.session_state.selected_sheets)
    else:
        # INDIVIDUAL SHEET VIEW - FULLY IMPLEMENTED
        df = dashboard.sheets_data[st.session_state.current_sheet].copy()
        display_individual_sheet_view(dashboard, st.session_state.current_sheet, df)


def display_welcome_screen():
    """Display welcome screen when no data is loaded"""
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        <div class="card">
            <h2 style="color: #2d3748; margin-bottom: 1rem;">🚀 Welcome to ComplySync AI</h2>
            <p style="color: #666; font-size: 1.1rem; margin-bottom: 2rem;">
                Transform your compliance management with AI-powered risk intelligence and multi-sheet analysis.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        features = [
            ("📊", "Multi-Sheet Analysis", "Analyze compliance across certificates, training, vendors and more"),
            ("🚨", "AI Risk Detection", "Smart prioritization of compliance risks and issues"),
            ("📈", "Health Scoring", "Real-time compliance health monitoring with visual dashboards"),
            ("📋", "Detailed Reporting", "Comprehensive PDF reports and automated email alerts"),
            ("👥", "Team Collaboration", "Assign responsibilities and track review cycles"),
            ("⚡", "Real-time Monitoring", "Continuous compliance monitoring with instant alerts")
        ]
        
        cols = st.columns(2)
        for i, (icon, title, description) in enumerate(features):
            with cols[i % 2]:
                st.markdown(f"""
                <div style="padding: 1.2rem; margin: 0.5rem 0; background: white; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.08); border: 1px solid #eef2f7;">
                    <div style="display: flex; align-items: start; gap: 1rem;">
                        <span style="font-size: 2rem;">{icon}</span>
                        <div>
                            <strong style="color: #2d3748; font-size: 1rem;">{title}</strong><br>
                            <small style="color: #666;">{description}</small>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("### 🎯 Getting Started")
        st.info("""
        **📁 Upload Requirements:**
        - Excel (.xlsx) format
        - Multiple sheets supported
        - Standard compliance columns
        - Automatic sheet detection
        """)
        
        st.markdown("### 🔄 Workflow")
        steps = [
            ("1. Upload Excel file", "Drag and drop your compliance data"),
            ("2. Select sheets", "Choose which categories to analyze"),
            ("3. View dashboard", "Get AI-powered insights and risks"),
            ("4. Take action", "Generate reports and setup alerts")
        ]
        
        for step, description in steps:
            st.markdown(f"""
            <div style="padding: 0.8rem; margin: 0.5rem 0; background: white; border-radius: 8px; border-left: 4px solid #667eea; border: 1px solid #eef2f7;">
                <strong>{step}</strong><br>
                <small style="color: #666;">{description}</small>
            </div>
            """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()