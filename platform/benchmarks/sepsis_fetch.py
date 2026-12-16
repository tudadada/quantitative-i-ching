"""Download and cache a 1,500-patient cohort (Hospital A + Hospital B) from PhysioNet Challenge 2019 via AWS Open Data."""

from concurrent.futures import ThreadPoolExecutor, as_completed
import io
import os
import threading
from typing import List, Optional
import pandas as pd
import requests
from requests.adapters import HTTPAdapter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "physionet2019")
CACHE_CSV = os.path.join(DATA_DIR, "icu_cohort_1500.csv")

PHYSIONET_BASE = "https://physionet-open.s3.amazonaws.com/challenge-2019/1.0.0/training"
_TLS = threading.local()


def _get_session() -> requests.Session:
    if not hasattr(_TLS, "session"):
        s = requests.Session()
        s.mount("https://", HTTPAdapter(pool_connections=4, pool_maxsize=4))
        _TLS.session = s
    return _TLS.session


def _fetch_one(hospital: str, pid_num: int) -> Optional[pd.DataFrame]:
    folder = "training_setA" if hospital == "A" else "training_setB"
    fname = f"p{pid_num:06d}.psv"
    url = f"{PHYSIONET_BASE}/{folder}/{fname}"
    try:
        r = _get_session().get(url, timeout=12)
        if r.status_code != 200:
            return None
        df = pd.read_csv(io.StringIO(r.text), sep="|")
        df.insert(0, "patient_id", f"{hospital}_{fname[:-4]}")
        df.insert(1, "hospital", hospital)
        return df
    except Exception:
        return None


def fetch_physionet_cohort(n_hosp_a: int = 1000, n_hosp_b: int = 500) -> pd.DataFrame:
    os.makedirs(DATA_DIR, exist_ok=True)
    if os.path.exists(CACHE_CSV):
        df = pd.read_csv(CACHE_CSV)
        print(
            f"PhysioNet cohort loaded from cache: {df['patient_id'].nunique()} patients, "
            f"{len(df)} ICU hours, Sepsis patients={(df.groupby('patient_id')['SepsisLabel'].max() > 0).sum()}",
            flush=True,
        )
        return df

    tasks = [("A", i) for i in range(1, n_hosp_a + 1)] + [("B", 100000 + i) for i in range(1, n_hosp_b + 1)]
    frames: List[pd.DataFrame] = []
    print(f"Downloading {len(tasks)} patient PSV files from S3 physionet-open (A={n_hosp_a}, B={n_hosp_b})...", flush=True)
    with ThreadPoolExecutor(max_workers=32) as ex:
        futs = [ex.submit(_fetch_one, h, pid) for h, pid in tasks]
        done_cnt = 0
        for fut in as_completed(futs):
            done_cnt += 1
            res = fut.result()
            if res is not None:
                frames.append(res)
            if done_cnt % 300 == 0:
                print(f"  progress: {done_cnt}/{len(tasks)} ({len(frames)} valid)", flush=True)

    df = pd.concat(frames, ignore_index=True)
    df = df.sort_values(["hospital", "patient_id", "ICULOS"]).reset_index(drop=True)
    df.to_csv(CACHE_CSV, index=False)

    sepsis_pts = df.groupby("patient_id")["SepsisLabel"].max() > 0
    print(
        f"Saved {CACHE_CSV}: {df['patient_id'].nunique()} patients ({len(df)} hourly rows) | "
        f"Sepsis positive patients={int(sepsis_pts.sum())} ({sepsis_pts.mean()*100:.2f}%), "
        f"Positive hours={int(df['SepsisLabel'].sum())} ({df['SepsisLabel'].mean()*100:.2f}%)",
        flush=True,
    )
    return df


if __name__ == "__main__":
    fetch_physionet_cohort()
