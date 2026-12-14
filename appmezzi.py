import streamlit as st
import csv
import os
from datetime import datetime

st.set_page_config(page_title="Assegnazione Mezzi", page_icon="🚐", layout="centered")
st.title("🚐 Assegnazione Mezzi")

# --- FILE ---
FILE_CSV = "assegnazioni.csv"
FILE_MEZZI = "mezzi.csv"
FILE_AUTISTI = "autisti.csv"

# --- DATI FITTIZI INIZIALI - solo se i file non esistono ---
if not os.path.exists(FILE_MEZZI):
    with open(FILE_MEZZI, "w", newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(["Targa", "Noleggio"])
        w.writerow(["FT123AB", "Arval"])
        w.writerow(["FT456CD", "Arval"])
        w.writerow(["FT789EF", "Leasys"])
        w.writerow(["GA111BB", "Ayvens"])
        w.writerow(["GA222CC", "Proprieta"])

if not os.path.exists(FILE_AUTISTI):
    with open(FILE_AUTISTI, "w", newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(["Nome"])
        w.writerow(["Rossi Mario"])
        w.writerow(["Bianchi Luca"])
        w.writerow(["Verdi Anna"])
        w.writerow(["Neri Paolo"])

if not os.path.exists(FILE_CSV):
    with open(FILE_CSV, "w", newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(["Data", "Tipo", "Targa", "Noleggio", "Nome", "Km", "Cric", "Ruota", "Carburante", "Danni", "Revisione"])

def leggi_mezzi():
    with open(FILE_MEZZI, encoding='utf-8') as f:
        righe = list(csv.reader(f))[1:]
    return {r[0]: r[1] for r in righe if len(r) >= 2}

def leggi_autisti():
    with open(FILE_AUTISTI, encoding='utf-8') as f:
        righe = list(csv.reader(f))[1:]
    return [r[0] for r in righe if r]

def leggi_righe():
    if not os.path.exists(FILE_CSV):
        return []
    with open(FILE_CSV, encoding='utf-8') as f:
        return list(csv.reader(f))[1:]

def mezzo_occupato(targa):
    righe = [r for r in leggi_righe() if len(r) > 2 and r[2] == targa]
    if not righe:
        return None
    if righe[-1][1] == "USCITA":
        return righe[-1]
    return None

def autista_occupato(nome):
    if not nome:
        return None
    for t in leggi_mezzi().keys():
        occ = mezzo_occupato(t)
        if occ and occ[4].lower() == nome.lower():
            return occ
    return None

def salva_riga(riga):
    with open(FILE_CSV, "a", newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(riga)

def ora():
    return datetime.now().strftime("%d/%m/%Y %H:%M")

MEZZI = leggi_mezzi()
TARGHE = list(MEZZI.keys())
AUTISTI = leggi_autisti()
NOLEGGI_LISTA = ["Arval", "Leasys", "Ayvens", "Proprieta", "Altro"]

# --- MENU ---
scelta = st.radio("Cosa vuoi fare?", ["➡️ ASSEGNA MEZZO", "🔄 CAMBIO CONDUCENTE", "⬅️ LIBERA MEZZO", "📋 STORICO", "⚙️ GESTIONE"], horizontal=True)

# --- GESTIONE - LA NOVITA' ---
if scelta == "⚙️ GESTIONE":
    st.subheader("Gestione - qui lei aggiunge tutto da sola")
    tab1, tab2 = st.tabs(["🚐 Aggiungi Mezzo", "👤 Aggiungi Autista"])

    with tab1:
        st.write("**Mezzi attuali:**")
        for t, n in MEZZI.items():
            st.write(f"- {t} - {n}")
        st.divider()
        st.write("**Aggiungi nuovo mezzo:**")
        nuova_targa = st.text_input("Nuova targa (es. FT999ZZ)").upper().strip()
        nuovo_noleggio = st.selectbox("Noleggio", NOLEGGI_LISTA)
        if st.button("➕ AGGIUNGI MEZZO", use_container_width=True):
            if nuova_targa == "":
                st.error("Metti la targa!")
            elif nuova_targa in MEZZI:
                st.error("Questa targa esiste gia'!")
            else:
                with open(FILE_MEZZI, "a", newline='', encoding='utf-8') as f:
                    w = csv.writer(f)
                    w.writerow([nuova_targa, nuovo_noleggio])
                st.success(f"Aggiunto {nuova_targa} ({nuovo_noleggio}). Ora appare in ASSEGNA.")
                st.rerun()

    with tab2:
        st.write("**Autisti attuali:**")
        for a in AUTISTI:
            st.write(f"- {a}")
        st.divider()
        st.write("**Aggiungi nuovo autista:**")
        nuovo_nome = st.text_input("Nome e Cognome (es. Rossi Mario)").strip()
        if st.button("➕ AGGIUNGI AUTISTA", use_container_width=True):
            if nuovo_nome == "":
                st.error("Metti il nome!")
            elif nuovo_nome in AUTISTI:
                st.error("Questo autista esiste gia'!")
            else:
                with open(FILE_AUTISTI, "a", newline='', encoding='utf-8') as f:
                    w = csv.writer(f)
                    w.writerow([nuovo_nome])
                st.success(f"Aggiunto {nuovo_nome}. Ora appare a tendina.")
                st.rerun()

# --- 1. ASSEGNA ---
if scelta == "➡️ ASSEGNA MEZZO":
    st.subheader("Assegna mezzo")
    if not TARGHE:
        st.warning("Non ci sono mezzi. Vai in GESTIONE e aggiungine uno.")
    else:
        targa = st.selectbox("Targa", TARGHE)
        noleggio = MEZZI[targa]
        st.info(f"Noleggio: **{noleggio}**")
        occ_mezzo = mezzo_occupato(targa)
        if occ_mezzo:
            st.error(f"⛔ {targa} e' gia' fuori con **{occ_mezzo[4]}**. Usa CAMBIO CONDUCENTE.")
        else:
            st.success(f"✅ {targa} e' libero.")
            nome = st.selectbox("Nome autista", [""] + AUTISTI)
            km = st.number_input("Km partenza", min_value=0, step=1)
            c1, c2 = st.columns(2)
            with c1:
                cric = st.checkbox("Cric presente")
            with c2:
                ruota = st.checkbox("Ruota di scorta presente")
            danni = st.text_area("Danni riportati")
            revisione = st.text_input("Revisione - note")
            altro = autista_occupato(nome) if nome else None
            km_chiusura = 0
            carb_chiusura = "1/2"
            if altro and altro[2] != targa:
                st.warning(f"⚠️ {nome} ha gia' **{altro[2]}** dalle {altro[0]}. Se gli dai {targa}, {altro[2]} verra' liberato in automatico.")
                km_chiusura = st.number_input(f"Km rientro di {altro[2]}", min_value=0, step=1)
                carb_chiusura = st.selectbox(f"Carburante {altro[2]}", ["Pieno", "3/4", "1/2", "1/4", "Riserva"])
            if st.button("✅ SALVA ASSEGNAZIONE", use_container_width=True):
                if nome == "":
                    st.error("Scegli l'autista!")
                else:
                    if altro and altro[2] != targa:
                        salva_riga([ora(), "RIENTRO", altro[2], MEZZI[altro[2]], nome, km_chiusura, "", "", carb_chiusura, "Cambio mezzo - liberato in automatico", ""])
                    salva_riga([ora(), "USCITA", targa, noleggio, nome, km, "SI" if cric else "NO", "SI" if ruota else "NO", "", danni, revisione])
                    st.success(f"Salvato! {nome} ha preso {targa} ({noleggio})")

# --- 2. CAMBIO ---
if scelta == "🔄 CAMBIO CONDUCENTE":
    st.subheader("Cambio conducente")
    targa = st.selectbox("Targa", TARGHE)
    noleggio = MEZZI[targa]
    occ = mezzo_occupato(targa)
    if not occ:
        st.warning(f"{targa} risulta libero. Usa ASSEGNA MEZZO.")
    else:
        st.info(f"Ora ce l'ha: **{occ[4]}** dalle {occ[0]} | Noleggio: **{noleggio}**")
        km_rientro = st.number_input("Km rientro di chi lascia", min_value=0, step=1)
        carburante = st.selectbox("Carburante a rientro", ["Pieno", "3/4", "1/2", "1/4", "Riserva"])
        danni_rientro = st.text_area("Danni nuovi di chi lascia?")
        nome_nuovo = st.selectbox("Nome nuovo conducente", [""] + AUTISTI)
        altro_nuovo = autista_occupato(nome_nuovo) if nome_nuovo else None
        if altro_nuovo:
            st.error(f"⛔ {nome_nuovo} ha gia' {altro_nuovo[2]}. Non puo' avere 2 mezzi.")
        if st.button("✅ CONFERMA CAMBIO", use_container_width=True):
            if nome_nuovo == "":
                st.error("Scegli il nuovo conducente!")
            elif altro_nuovo:
                st.error("Libera prima l'altro mezzo di questo autista.")
            else:
                salva_riga([ora(), "RIENTRO", targa, noleggio, occ[4], km_rientro, "", "", carburante, danni_rientro, ""])
                salva_riga([ora(), "USCITA", targa, noleggio, nome_nuovo, km_rientro, "", "", "", "", ""])
                st.success(f"Fatto! {occ[4]} ha chiuso, ora {targa} e' di {nome_nuovo}.")

# --- 3. LIBERA ---
if scelta == "⬅️ LIBERA MEZZO":
    st.subheader("Libera mezzo - solo se torna in sede")
    targa = st.selectbox("Targa", TARGHE)
    noleggio = MEZZI[targa]
    occ = mezzo_occupato(targa)
    if occ:
        st.info(f"Fuori con: **{occ[4]}** | Noleggio: **{noleggio}**")
    km = st.number_input("Km rientro", min_value=0, step=1)
    carburante = st.selectbox("Carburante a rientro", ["Pieno", "3/4", "1/2", "1/4", "Riserva"])
    danni_nuovi = st.text_area("Danni nuovi?")
    if st.button("✅ SALVA RIENTRO E LIBERA", use_container_width=True):
        salva_riga([ora(), "RIENTRO", targa, noleggio, occ[4] if occ else "", km, "", "", carburante, danni_nuovi, ""])
        st.success(f"Rientro salvato per {targa}. Ora e' libero.")

# --- 4. STORICO ---
if scelta == "📋 STORICO":
    st.subheader("Storico - qui non si cancella niente")
    filtro_noleggio = st.selectbox("Filtra per noleggio:", ["Tutti"] + sorted(set(MEZZI.values())))
    filtro_targa = st.selectbox("Filtra per targa:", ["Tutte"] + TARGHE)
    righe = leggi_righe()
    for r in reversed(righe):
        if len(r) < 11:
            continue
        if filtro_noleggio != "Tutti" and r[3] != filtro_noleggio:
            continue
        if filtro_targa != "Tutte" and r[2] != filtro_targa:
            continue
        st.write(f"**{r[0]} - {r[1]} - {r[2]} ({r[3]})**")
        st.write(f"👤 {r[4]} | 🛣️ {r[5]} km | ⛽ {r[8]} | 🧰 Cric: {r[6]} Ruota: {r[7]}")
        st.write(f"⚠️ Danni: {r[9]} | 🔧 Revisione: {r[10]}")
        st.divider()