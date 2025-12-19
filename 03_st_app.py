import streamlit as st
import pandas as pd
import joblib

model = joblib.load("gpa_pred_model.pkl")

def pred_gp(mte,cws,prs,ete,is_lab,mte_missing,cws_missing,prs_missing,ete_missing):
    '''predicting gradepoint for 1 course'''

    marks = pd.DataFrame([{
        "MTE":mte,
        "CWS":cws,
        "PRS":prs,
        "ETE":ete,
        "is_lab":is_lab,
        "MTE_missing": mte_missing,
        "CWS_missing": cws_missing,
        "PRS_missing": prs_missing,
        "ETE_missing": ete_missing
    }])

    gp = model.predict(marks)[0]
    return int(gp)

def calc_gpa(courses):
    '''calculating GPA from list of (credits, gps)
    sum(credit*gp)/sum(credits)'''

    total_credits = sum(c for c,gp in courses)
    weighted_sum = sum(c*gp for c, gp in courses)
    return round(weighted_sum/total_credits,2)

def calc_cgpa(sems):
    '''calculating CGPA from list of (credits, gpa)
    sum(credit*gpa)/sum(credits)'''

    total_credits = sum(c for c,gpa in sems)
    weighted_sum = sum(c*gpa for c, gpa in sems)
    return round(weighted_sum/total_credits,2)

# ================================
# Streamlit UI
# ================================
st.set_page_config(page_title="GPA Prediction System", layout="wide")

st.title("🎓 GPA & CGPA Prediction System")
st.write("Predict your semester GPA using partial marks + calculate CGPA.")

# ==========================================================
# TAB NAVIGATION
# ==========================================================
tab1, tab2 = st.tabs(["📘 GPA Prediction", "📗 CGPA Calculator"])

# ==========================================================
# GPA PREDICTION TAB
# ==========================================================
with tab1:
    st.header("📘 Semester GPA Prediction")

    num_subs = st.number_input("How many subjects do you have this semester?",
                               min_value=1, max_value=10, step=1)

    subjects_data = []

    for i in range(num_subs):
        st.subheader(f"Subject {i+1}")

        # --------------------
        # Marks Inputs
        # --------------------
        col1, col2, col3 = st.columns(3)

        with col1:
            credits = st.number_input(f"Credits (S{i+1})", min_value=1, max_value=5, step=1)

        with col2:
            type_choice = st.selectbox(f"Type (S{i+1})", ["Theory", "Lab"], key=f"type_{i}")
            is_lab = 1 if type_choice == "Lab" else 0

        with col3:
            known_grade = st.selectbox(f"Grade Known? (S{i+1})",
                                       ["No", "A+", "A", "B", "C", "D", "E", "F/U"],
                                       key=f"grade_{i}")

        # ================================
        # If student already knows grade
        # ================================
        if known_grade != "No":
            grade_map = {"A+": 10, "A": 9, "B": 8, "C": 7, "D": 6, "E": 5, "F/U": 0}
            gp = grade_map[known_grade]
            subjects_data.append((credits, gp))
            st.success(f"Grade Point: {gp}")
            st.divider()
            continue

        # ================================
        # Dynamic Inputs based on Course Type
        # ================================
        if is_lab == 0:
            # --------------------------
            # THEORY SUBJECT UI
            # --------------------------
            c1, c2, c3 = st.columns(3)

            with c1:
                mte = st.text_input(f"MTE (S{i+1}) - Leave BLANK if unknown")
                if mte.strip()=="":
                    mte=0.0
                else:
                    mte = float(mte)
                mte_missing=int(mte==0)
            with c2:
                cws = st.text_input(f"CWS (S{i+1}) - Leave BLANK if unknown")
                if cws.strip()=="":
                    cws=0.0
                else:
                    cws = float(cws)
                cws_missing=int(cws==0)

            with c3:
                ete = st.text_input(f"ETE (S{i+1}) - Leave BLANK if unknown")
                if ete.strip()=="":
                    ete=0.0
                else:
                    ete = float(ete)
                ete_missing=int(ete==0)

            prs = 0.0
            prs_missing = 0  # labs only

        else:
            # --------------------------
            # LAB SUBJECT UI
            # --------------------------
            c1, c2 = st.columns(2)

            with c1:
                prs = st.text_input(f"PRS (S{i+1}) - (Leave BLANK if unknown)")
                if prs.strip()=="":
                    prs=0.0
                else:
                    prs = float(prs)
                prs_missing=int(prs==0)
            with c2:
                ete = st.text_input(f"ETE (S{i+1}) - Leave BLANK if unknown")
                if ete.strip()=="":
                    ete=0.0
                else:
                    ete = float(ete)
                ete_missing=int(ete==0)
            mte = 0.0 
            mte_missing = 0 # theory only
            cws = 0.0
            cws_missing = 0

        # ================================
        # Predict grade using ML model
        # ================================
        gp = pred_gp(mte, cws, prs, ete, is_lab,mte_missing,cws_missing,prs_missing,ete_missing)
        subjects_data.append((credits, gp))

        st.info(f"Predicted Grade Point for Subject {i+1}: **{gp}**")
        st.divider()

    # ================================
    # Final GPA
    # ================================
    if st.button("Compute Semester GPA"):
        gpa = calc_gpa(subjects_data)
        st.success(f"🎯 **Your Estimated GPA: {gpa}**")
# ==========================================================
# CGPA TAB
# ==========================================================
with tab2:
    st.header("📗 CGPA Calculator")

    num_sems = st.number_input("How many semesters completed?",
                               min_value=1, max_value=12, step=1)

    sem_data = []

    for i in range(num_sems):
        col1, col2 = st.columns(2)
        with col1:
            cr = st.number_input(f"Credits (Sem {i+1})", min_value=1, max_value=40, step=1)
        with col2:
            gp = st.number_input(f"GPA (Sem {i+1})", min_value=0.0, max_value=10.0, step=0.01)
        sem_data.append((cr, gp))

    if st.button("Compute CGPA"):
        cgpa = calc_cgpa(sem_data)
        st.success(f"📈 **Your Final CGPA: {cgpa}**")