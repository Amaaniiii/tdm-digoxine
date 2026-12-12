import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="TDM Digoxine", layout="wide")
st.title("💊 Analyse TDM de la Digoxine")

if 'df' not in st.session_state:
    st.session_state.df = pd.DataFrame(
        columns=['Patient', 'Concentration', 'Sampling_Time_Hours', 'Indication', 'Potassium_mmol_L'])

st.sidebar.header("Saisie des données patient")
with st.sidebar.form("patient_form"):
    p_in = st.text_input("Patient (ex: P1)")
    c_in = st.number_input("Concentration (ng/mL)", value=0.8, step=0.05)
    t_in = st.number_input("Sampling_Time_Hours", value=8, step=1)
    ind_in = st.selectbox("Indication", ["IC", "FA"])
    k_in = st.number_input("Potassium_mmol_L", value=4.0, step=0.1)

    if st.form_submit_button("Analyser le patient"):
        nouveau = pd.DataFrame([[p_in, c_in, t_in, ind_in, k_in]], columns=st.session_state.df.columns)
        st.session_state.df = pd.concat([st.session_state.df, nouveau], ignore_index=True)

df = st.session_state.df

if not df.empty:
    valid_rows = []
    rejected_rows = []

    for index, row in df.iterrows():
        p = row['Patient']
        c = row['Concentration']
        t = row['Sampling_Time_Hours']
        ind = row['Indication']
        k = row['Potassium_mmol_L']

        if pd.isna(c) or pd.isna(t) or pd.isna(ind) or pd.isna(k) or p == "":
            rejected_rows.append((p, "Donnée manquante"))
        elif c < 0:
            rejected_rows.append((p, f"Concentration négative ({c} ng/mL)"))
        elif t < 6:
            rejected_rows.append((p, f"Prélèvement précoce ({t}h < 6h)"))
        else:
            valid_rows.append(row)

    valid_df = pd.DataFrame(valid_rows)

    st.subheader("1. PATIENTS REJETÉS (CONTRÔLE QUALITÉ)")
    for p, reason in rejected_rows:
        st.error(f"- {p} : {reason}")


    def interpret_patient(row):
        c = row['Concentration']
        ind = row['Indication']
        k = row['Potassium_mmol_L']

        if ind == 'IC':
            low_lim, high_lim = 0.5, 0.9
        else:
            low_lim, high_lim = 0.8, 2.0

        if c > 2.0:
            status = "Toxique (Élevé)"
        elif c < low_lim:
            status = "Sous-thérapeutique (Bas)"
        elif c <= high_lim:
            status = "Thérapeutique (Normal)"
        else:
            status = "Supra-thérapeutique (Élevé pour IC)"

        if k < 3.5 and c >= low_lim:
            status += " [ALERTE: Hypokaliémie]"

        return status


    if not valid_df.empty:
        valid_df['Interpretation'] = valid_df.apply(interpret_patient, axis=1)

        st.subheader("2. RÉSULTATS D'INTERPRÉTATION CLINIQUE")
        st.dataframe(valid_df[['Patient', 'Indication', 'Concentration', 'Potassium_mmol_L', 'Interpretation']],
                     use_container_width=True)

        mean_c = np.mean(valid_df['Concentration'])
        median_c = np.median(valid_df['Concentration'])
        std_c = np.std(valid_df['Concentration'])

        st.subheader("3. ANALYSE STATISTIQUE")
        st.info(
            f"Patients retenus : {len(valid_df)} / {len(df)} | Moyenne : {mean_c:.2f} ng/mL | Médiane : {median_c:.2f} ng/mL | Écart-type : {std_c:.2f} ng/mL")

        fig, ax = plt.subplots(figsize=(11, 6))
        colors = []
        for interp in valid_df['Interpretation']:
            if "Toxique" in interp or "Supra" in interp:
                colors.append('#c0392b')
            elif "Sous" in interp:
                colors.append('#f39c12')
            elif "ALERTE" in interp:
                colors.append('#8e44ad')
            else:
                colors.append('#27ae60')

        bars = ax.bar(valid_df['Patient'], valid_df['Concentration'], color=colors, edgecolor='black')
        ax.axhline(0.5, color='blue', linestyle='--', label='Seuil min IC (0.5 ng/mL)')
        ax.axhline(0.9, color='teal', linestyle=':', label='Seuil max IC (0.9 ng/mL)')
        ax.axhline(2.0, color='red', linestyle='--', label='Seuil toxicité (2.0 ng/mL)')

        for bar in bars:
            yval = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, yval + 0.04, f"{yval:.2f}", ha='center', fontsize=9,
                    fontweight='bold')

        ax.set_title('Analyse TDM de la Digoxine selon l\'Indication et la Kaliémie', fontweight='bold')
        ax.set_xlabel('Patients Valides')
        ax.set_ylabel('Concentration Plasmatique (ng/mL)')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        plt.tight_layout()

        st.pyplot(fig)
else:
    st.write("👈 استخدم القائمة على اليسار لإدخال بيانات أول مريض.")

