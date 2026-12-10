# Conversion XPT to Parquet
import time
import os
import pandas as pd

# 1. Définition des 14 variables retenues
COLS = [
    "CIMEMLO1", "CDHOUS1", "CDDISCU1",        # Cibles (Module Cognitive Decline)
    "_TOTINDA", "_EDUCAG",                    # Facteurs protecteurs
    "CVDSTRK3", "DIABETE4", "_MICHD",         # Comorbidités cardio-métaboliques
    "ADDEPEV3", "DEAF", "BLIND",              # Santé mentale & déficits sensoriels
    "_AGEG5YR", "_STATE", "_LLCPWT"           # Contrôle, géo & pondération
]

xpt_path = "LLCP2024.XPT"
parquet_raw_path = "brfss_2024_14cols.parquet"
parquet_clean_path = "brfss_2024_cognitive_clean.parquet"

# --- ÉTAPE 1 : Lecture du fichier SAS .XPT brut ---
t0 = time.perf_counter()
df_raw = pd.read_sas(xpt_path, format="xport")
t_xpt = time.perf_counter() - t0
size_xpt_mb = os.path.getsize(xpt_path) / (1024 ** 2)

print(f"Lecture .XPT complet ({df_raw.shape[0]}x{df_raw.shape[1]}) : {t_xpt:.2f} s | Taille : {size_xpt_mb:.1f} Mo")

# --- ÉTAPE 2 : Sélection des 14 colonnes & filtrage éligible (45+ ans + module posé) ---
df = df_raw[COLS].copy()

# Filtrage : âge >= 45 ans (_AGEG5YR entre 6 et 13) et réponse valide sur CIMEMLO1 (1=Oui, 2=Non)
df_clean = df[
    df["_AGEG5YR"].between(6, 13) &
    df["CIMEMLO1"].isin([1, 2])
].copy()

# Export en Parquet
df_clean.to_parquet(parquet_clean_path, index=False, compression="snappy")
size_pq_mb = os.path.getsize(parquet_clean_path) / (1024 ** 2)

# --- ÉTAPE 3 : Benchmark de relecture depuis Parquet ---
t0 = time.perf_counter()
_ = pd.read_parquet(parquet_clean_path)
t_pq = time.perf_counter() - t0

print(f"Dataset nettoyé ({df_clean.shape[0]}x{df_clean.shape[1]}) -> Lecture Parquet : {t_pq:.4f} s | Taille : {size_pq_mb:.2f} Mo")
print(f"Speed-up lecture : x{t_xpt / t_pq:.0f} | Réduction stockage : -{100 * (1 - size_pq_mb / size_xpt_mb):.1f}%")