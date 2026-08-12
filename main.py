"""
Streamlit frontend for NCO Job Matcher & Census Tool
"""
import streamlit as st
import requests
from typing import Dict, List
import datetime

# Configuration
API_BASE_URL = "http://localhost:8000"

# Page configuration
st.set_page_config(
    page_title="Census Tool & NCO Matcher",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data(ttl=60)
def call_api_cached(endpoint: str) -> Dict:
    """Cached version of API call to avoid repeated health checks"""
    return call_api(endpoint)

def call_api(endpoint: str, method: str = "GET", data: Dict = None) -> Dict:
    """Make API calls to FastAPI backend"""
    url = f"{API_BASE_URL}/{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, timeout=5) # Add timeout
        elif method == "POST":
            response = requests.post(url, json=data, timeout=10)
        else:
            st.error(f"Unsupported HTTP method: {method}")
            return {}

        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return {}
    except requests.exceptions.ConnectionError:
        st.error("🔌 Cannot connect to FastAPI backend. Please check connection.")
        return {}
    except Exception as e:
        st.error(f"Request error: {str(e)}")
        return {}

def select_job_callback(code, title):
    """Callback to update session state without manual rerun"""
    st.session_state['selected_nco_code'] = code
    st.session_state['selected_job_title'] = title
    st.toast(f"✅ Selected: {title}")

def main():
    st.title("📋 Census Data Collection Tool")
    st.markdown("### Official Census Form with Integrated NCO Job Matcher")
    st.divider()

    # Sidebar
    with st.sidebar:
        st.header("🔧 Status")
        # Use cached health check to speed up reruns
        if call_api_cached("health"):
            st.success("✅ Backend Online")
        else:
            st.error("❌ Backend Offline")
        
        st.info("Fill all sections carefully before submitting.")

    # Initialize Session State for NCO Code
    if 'selected_nco_code' not in st.session_state:
        st.session_state['selected_nco_code'] = ""
    if 'selected_job_title' not in st.session_state:
        st.session_state['selected_job_title'] = ""

    # --- SECTION 1: Personal / Demographic Information ---
    st.header("1. Personal / Demographic Information")
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Name of the person")
        sex = st.selectbox("Sex", ["Male", "Female", "Other"])
        dob_age = st.text_input("Date of birth / Age")
    with col2:
        relationship = st.text_input("Relationship to head of household")
        marital_status = st.selectbox("Marital status", ["Never married", "Married", "Widowed", "Divorced", "Separated"])

    # --- SECTION 2: Social Characteristics ---
    st.header("2. Social Characteristics")
    col1, col2 = st.columns(2)
    with col1:
        religion = st.selectbox("Religion", ["Hindu", "Muslim", "Christian", "Sikh", "Buddhist", "Jain", "Other"])
        caste_status = st.selectbox("Caste / Tribe status", ["General", "SC", "ST", "OBC", "Others"])
    with col2:
        disability_status = st.selectbox("Disability status", ["None", "Physical", "Mental", "Visual", "Hearing", "Multiple"])
        mother_tongue = st.text_input("Mother tongue")
        other_languages = st.text_input("Other languages known")

    # --- SECTION 3: Educational Information ---
    st.header("3. Educational Information")
    col1, col2 = st.columns(2)
    with col1:
        literacy_status = st.selectbox("Literacy status", ["Literate", "Illiterate"])
        school_attendance = st.selectbox("School/college attendance", ["Currently studying", "Dropped out", "Never attended", "Completed"])
    with col2:
        highest_qualification = st.selectbox("Highest educational qualification", [
            "Below Primary", "Primary", "Middle", "Secondary", "Higher Secondary", 
            "Graduate", "Post Graduate", "Technical/Diploma", "PhD/Doctorate", "None"
        ])

    # --- SECTION 4: Economic & Work-Related Information ---
    st.header("4. Economic & Work-Related Information")
    
    work_status = st.selectbox("Work status", ["Main worker", "Marginal worker", "Non-worker"])
    
    # --- INTEGRATED JOB MATCHER ---
    st.subheader("🕵️ Occupation Search (NCO Job Matcher)")
    st.info("Search for the occupation and click 'Select This' to auto-fill the code.")
    
    col_search, col_results = st.columns([1, 2])
    
    with col_search:
        job_query = st.text_input("Search Job Title/Description")
        if st.button("🔍 Search Jobs"):
            if job_query:
                with st.spinner("Finding matches..."):
                    results = call_api("search", "POST", {"query": job_query, "language": "en"})
                    if results and "matches" in results:
                        st.session_state['search_matches'] = results['matches']
                    else:
                        st.warning("No matches found.")
    
    with col_results:
        if 'search_matches' in st.session_state:
            matches = st.session_state['search_matches']
            for i, match in enumerate(matches):
                with st.expander(f"{match['job_title']} ({match['nco_code']}) - {match['similarity_score']:.2f}"):
                    st.write(match['description'])
                    # Use callback instead of manual rerun
                    st.button(
                        f"✅ Select This", 
                        key=f"sel_{i}",
                        on_click=select_job_callback,
                        args=(match['nco_code'], match['job_title'])
                    )

    # Selected Job Display
    col1, col2 = st.columns(2)
    with col1:
        occupation_title = st.text_input("Occupation (Selected)", value=st.session_state['selected_job_title'], disabled=False)
    with col2:
        nco_code = st.text_input("NCO Code (Selected)", value=st.session_state['selected_nco_code'], disabled=False)

    col1, col2 = st.columns(2)
    with col1:
        industry = st.text_input("Industry / type of economic activity")
        employment_nature = st.selectbox("Nature of employment", ["Self-employed", "Regular wage/salaried", "Casual labor"])
    with col2:
        work_place = st.text_input("Place of work")
        monthly_income = st.number_input("Monthly Income / Salary (₹)", min_value=0, step=500)
    
    # --- SECTION 5: Migration Information ---
    st.header("5. Migration Information")
    col1, col2 = st.columns(2)
    with col1:
        place_of_birth = st.text_input("Place of birth")
        last_residence = st.text_input("Place of last residence")
    with col2:
        duration_of_stay = st.text_input("Duration of stay at current residence")
        migration_reason = st.selectbox("Reason for migration", ["Work/Employment", "Business", "Education", "Marriage", "Moved with household", "Other"])

    # --- SECTION 6: Household Information ---
    st.header("6. Household Information")
    col1, col2 = st.columns(2)
    with col1:
        total_members = st.number_input("Total number of household members", min_value=1, value=1)
        head_of_household = st.text_input("Head of the household name")
    with col2:
        household_type = st.selectbox("Type of household", ["Nuclear", "Joint", "Institutional", "Other"])
        ownership_status = st.selectbox("Ownership status", ["Owned", "Rented", "Quarters", "Other"])

    # --- SECTION 7: Housing Characteristics ---
    st.header("7. Housing Characteristics")
    col1, col2 = st.columns(2)
    with col1:
        house_type = st.selectbox("Type of house", ["Pucca", "Semi-pucca", "Kutcha"])
        materials = st.text_input("Roof, wall, and floor materials")
    with col2:
        num_rooms = st.number_input("Number of rooms", min_value=1, value=1)
        construction_year = st.text_input("Year of construction")

    # --- SECTION 8: Amenities & Facilities ---
    st.header("8. Amenities & Facilities")
    col1, col2 = st.columns(2)
    with col1:
        drinking_water_source = st.selectbox("Source of drinking water", ["Tap", "Well", "Handpump", "Tube well", "Tank", "River/Canal", "Other"])
        electricity_avail = st.selectbox("Availability of electricity", ["Yes", "No"])
        cooking_fuel = st.selectbox("Cooking fuel used", ["LPG/PNG", "Wood", "Kerosene", "Electric", "Biogas", "Other"])
    with col2:
        toilet_facility = st.selectbox("Toilet facilities", ["Within premises", "Shared", "Public", "None"])
        bathroom_avail = st.selectbox("Bathroom availability", ["Yes", "No"])
        drainage_system = st.selectbox("Drainage system", ["Closed", "Open", "No drainage"])

    # --- SECTION 9: Assets & Durables ---
    st.header("9. Assets & Durables")
    assets_owned = st.multiselect("Availability of assets", [
        "Radio", "Television", "Computer / Laptop", "Internet Access", 
        "Landline Telephone", "Mobile Phone", "Bicycle", "Two-wheeler", "Car / Jeep / Van"
    ])

    # --- SECTION 10: Fertility & Mortality Information ---
    st.header("10. Fertility & Mortality Information")
    col1, col2 = st.columns(2)
    with col1:
        children_born = st.number_input("Number of children born", min_value=0, value=0)
        deaths_in_household = st.number_input("Deaths in the household (last year)", min_value=0, value=0)
    with col2:
        surviving_children = st.number_input("Number of surviving children", min_value=0, value=0)

    # --- FORM SUBMISSION ---
    st.markdown("---")
    if st.button("📤 SUBMIT CENSUS DATA", type="primary", use_container_width=True):
        # Prepare Data Payload
        payload = {
            "name": name,
            "relationship_to_head": relationship,
            "sex": sex,
            "dob_age": dob_age,
            "marital_status": marital_status,
            "religion": religion,
            "caste_status": caste_status,
            "disability_status": disability_status,
            "mother_tongue": mother_tongue,
            "other_languages": other_languages,
            "literacy_status": literacy_status,
            "highest_qualification": highest_qualification,
            "school_attendance": school_attendance,
            "work_status": work_status,
            "occupation_title": occupation_title,
            "nco_code": nco_code,
            "industry": industry,
            "employment_nature": employment_nature,
            "work_place": work_place,
            "monthly_income": monthly_income,
            "place_of_birth": place_of_birth,
            "last_residence": last_residence,
            "duration_of_stay": duration_of_stay,
            "migration_reason": migration_reason,
            "total_members": total_members,
            "household_type": household_type,
            "head_of_household": head_of_household,
            "ownership_status": ownership_status,
            "house_type": house_type,
            "num_rooms": num_rooms,
            "materials": materials,
            "construction_year": construction_year,
            "drinking_water_source": drinking_water_source,
            "electricity_avail": electricity_avail,
            "toilet_facility": toilet_facility,
            "drainage_system": drainage_system,
            "cooking_fuel": cooking_fuel,
            "bathroom_avail": bathroom_avail,
            "assets_owned": assets_owned,
            "children_born": children_born,
            "surviving_children": surviving_children,
            "deaths_in_household": deaths_in_household
        }
        
        with st.spinner("Submitting data..."):
            result = call_api("submit_census", "POST", payload)
            if result:
                st.balloons()
                st.success("✅ Census data submitted successfully! Saved to CSV.")

if __name__ == "__main__":
    main()
