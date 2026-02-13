"""
MIMIC-IV and MIMIC-CXR Pneumonia Patient Merger
================================================
This script filters pneumonia patients from MIMIC-IV and merges them with MIMIC-CXR data.
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path
import json
from tqdm import tqdm
import warnings
warnings.filterwarnings('ignore')

# ==================== CONFIGURATION ====================
# Update these paths to point to your EXTRACTED dataset folders
MIMIC_IV_PATH = r"D:\path\to\mimic-iv-3.1"  # Path to extracted MIMIC-IV folder
MIMIC_CXR_PATH = r"D:\path\to\mimic-cxr"    # Path to extracted MIMIC-CXR folder
OUTPUT_PATH = r"D:\6th SEM\CAPPY\DATASET\output"  # Output directory

# Example:
# MIMIC_IV_PATH = r"D:\Downloads\mimic-iv-3.1"
# MIMIC_CXR_PATH = r"D:\Downloads\mimic-cxr-jpg-2.0.0.physionet.org"

# Pneumonia ICD codes
PNEUMONIA_ICD9_CODES = [
    '480', '4800', '4801', '4802', '4803', '4808', '4809',  # Viral pneumonia
    '481',  # Pneumococcal pneumonia
    '482', '4820', '4821', '4822', '4823', '48230', '48231', '48232', '48239',
    '4824', '48240', '48241', '48242', '48249', '4828', '48281', '48282',
    '48283', '48284', '48289', '4829',  # Other bacterial pneumonia
    '483', '4830', '4831', '4838',  # Pneumonia due to other specified organism
    '484', '4841', '4843', '4845', '4846', '4847', '4848',  # Pneumonia in infectious diseases
    '485',  # Bronchopneumonia
    '486',  # Pneumonia, organism unspecified
    '487', '4870', '4871'  # Influenza with pneumonia
]

PNEUMONIA_ICD10_CODES = [
    'J12', 'J120', 'J121', 'J122', 'J123', 'J128', 'J129',  # Viral pneumonia
    'J13',  # Pneumonia due to Streptococcus pneumoniae
    'J14',  # Pneumonia due to Haemophilus influenzae
    'J15', 'J150', 'J151', 'J152', 'J153', 'J154', 'J155', 'J156', 'J157', 'J158', 'J159',  # Bacterial pneumonia
    'J16', 'J160', 'J168',  # Pneumonia due to other infectious organisms
    'J17', 'J170', 'J171', 'J172', 'J173', 'J178',  # Pneumonia in diseases classified elsewhere
    'J18', 'J180', 'J181', 'J182', 'J188', 'J189'  # Pneumonia, organism unspecified
]

# ==================== HELPER FUNCTIONS ====================

def load_mimic_iv_diagnoses():
    """Load MIMIC-IV diagnosis data"""
    print("\n📂 Loading MIMIC-IV diagnosis data...")
    
    diagnoses_path = os.path.join(MIMIC_IV_PATH, 'hosp', 'diagnoses_icd.csv.gz')
    
    if not os.path.exists(diagnoses_path):
        # Try without .gz extension
        diagnoses_path = os.path.join(MIMIC_IV_PATH, 'hosp', 'diagnoses_icd.csv')
    
    if not os.path.exists(diagnoses_path):
        raise FileNotFoundError(f"diagnoses_icd file not found at {diagnoses_path}")
    
    df_diagnoses = pd.read_csv(diagnoses_path)
    print(f"   ✓ Loaded {len(df_diagnoses):,} diagnosis records")
    return df_diagnoses

def load_mimic_iv_patients():
    """Load MIMIC-IV patient demographics"""
    print("\n📂 Loading MIMIC-IV patient data...")
    
    patients_path = os.path.join(MIMIC_IV_PATH, 'hosp', 'patients.csv.gz')
    
    if not os.path.exists(patients_path):
        patients_path = os.path.join(MIMIC_IV_PATH, 'hosp', 'patients.csv')
    
    if not os.path.exists(patients_path):
        raise FileNotFoundError(f"patients file not found at {patients_path}")
    
    df_patients = pd.read_csv(patients_path)
    print(f"   ✓ Loaded {len(df_patients):,} patient records")
    return df_patients

def load_mimic_iv_admissions():
    """Load MIMIC-IV admissions data"""
    print("\n📂 Loading MIMIC-IV admissions data...")
    
    admissions_path = os.path.join(MIMIC_IV_PATH, 'hosp', 'admissions.csv.gz')
    
    if not os.path.exists(admissions_path):
        admissions_path = os.path.join(MIMIC_IV_PATH, 'hosp', 'admissions.csv')
    
    if not os.path.exists(admissions_path):
        raise FileNotFoundError(f"admissions file not found at {admissions_path}")
    
    df_admissions = pd.read_csv(admissions_path)
    print(f"   ✓ Loaded {len(df_admissions):,} admission records")
    return df_admissions

def identify_pneumonia_patients(df_diagnoses):
    """Identify patients with pneumonia diagnosis"""
    print("\n🔍 Identifying pneumonia patients...")
    
    # Filter for pneumonia ICD codes
    pneumonia_mask = df_diagnoses['icd_code'].apply(
        lambda x: any(str(x).startswith(code) for code in PNEUMONIA_ICD9_CODES + PNEUMONIA_ICD10_CODES)
    )
    
    df_pneumonia = df_diagnoses[pneumonia_mask].copy()
    print(f"   ✓ Found {len(df_pneumonia):,} pneumonia diagnosis records")
    
    # Get unique patients and admissions
    pneumonia_patients = df_pneumonia['subject_id'].unique()
    pneumonia_admissions = df_pneumonia['hadm_id'].unique()
    
    print(f"   ✓ Unique pneumonia patients: {len(pneumonia_patients):,}")
    print(f"   ✓ Unique pneumonia admissions: {len(pneumonia_admissions):,}")
    
    return pneumonia_patients, pneumonia_admissions, df_pneumonia

def load_mimic_cxr_metadata():
    """Load MIMIC-CXR metadata"""
    print("\n📂 Loading MIMIC-CXR metadata...")
    
    # Try different possible file locations
    possible_paths = [
        os.path.join(MIMIC_CXR_PATH, 'mimic-cxr-2.0.0-metadata.csv.gz'),
        os.path.join(MIMIC_CXR_PATH, 'mimic-cxr-2.0.0-metadata.csv'),
        os.path.join(MIMIC_CXR_PATH, 'metadata.csv.gz'),
        os.path.join(MIMIC_CXR_PATH, 'metadata.csv'),
    ]
    
    cxr_metadata = None
    for path in possible_paths:
        if os.path.exists(path):
            cxr_metadata = pd.read_csv(path)
            print(f"   ✓ Loaded {len(cxr_metadata):,} CXR records from {os.path.basename(path)}")
            break
    
    if cxr_metadata is None:
        raise FileNotFoundError(f"MIMIC-CXR metadata not found. Tried: {possible_paths}")
    
    return cxr_metadata

def load_mimic_cxr_split():
    """Load MIMIC-CXR train/test split information"""
    print("\n📂 Loading MIMIC-CXR split data...")
    
    split_path = os.path.join(MIMIC_CXR_PATH, 'mimic-cxr-2.0.0-split.csv.gz')
    
    if not os.path.exists(split_path):
        split_path = os.path.join(MIMIC_CXR_PATH, 'mimic-cxr-2.0.0-split.csv')
    
    if os.path.exists(split_path):
        df_split = pd.read_csv(split_path)
        print(f"   ✓ Loaded split information")
        return df_split
    else:
        print(f"   ⚠ Split file not found (optional)")
        return None

def load_mimic_cxr_chexpert():
    """Load MIMIC-CXR CheXpert labels (pneumonia labels)"""
    print("\n📂 Loading MIMIC-CXR CheXpert labels...")
    
    chexpert_path = os.path.join(MIMIC_CXR_PATH, 'mimic-cxr-2.0.0-chexpert.csv.gz')
    
    if not os.path.exists(chexpert_path):
        chexpert_path = os.path.join(MIMIC_CXR_PATH, 'mimic-cxr-2.0.0-chexpert.csv')
    
    if os.path.exists(chexpert_path):
        df_chexpert = pd.read_csv(chexpert_path)
        print(f"   ✓ Loaded CheXpert labels")
        return df_chexpert
    else:
        print(f"   ⚠ CheXpert labels not found (optional)")
        return None

def filter_cxr_for_pneumonia_patients(df_cxr, pneumonia_patients):
    """Filter MIMIC-CXR data for pneumonia patients"""
    print("\n🔍 Filtering MIMIC-CXR for pneumonia patients...")
    
    df_cxr_pneumonia = df_cxr[df_cxr['subject_id'].isin(pneumonia_patients)].copy()
    
    print(f"   ✓ Found {len(df_cxr_pneumonia):,} CXR records for pneumonia patients")
    print(f"   ✓ Unique patients with CXR: {df_cxr_pneumonia['subject_id'].nunique():,}")
    
    return df_cxr_pneumonia

def merge_and_save_data(df_patients, df_admissions, df_pneumonia_diagnoses, 
                        df_cxr_pneumonia, df_split, df_chexpert, pneumonia_patients):
    """Merge all data and save to output directory"""
    print("\n💾 Merging and saving data...")
    
    # Create output directory
    os.makedirs(OUTPUT_PATH, exist_ok=True)
    
    # Filter patients
    df_patients_pneumonia = df_patients[df_patients['subject_id'].isin(pneumonia_patients)].copy()
    
    # Filter admissions
    pneumonia_admissions = df_pneumonia_diagnoses['hadm_id'].unique()
    df_admissions_pneumonia = df_admissions[df_admissions['hadm_id'].isin(pneumonia_admissions)].copy()
    
    # Save filtered datasets
    output_files = {}
    
    # 1. Save pneumonia patients demographics
    patients_file = os.path.join(OUTPUT_PATH, 'pneumonia_patients.csv')
    df_patients_pneumonia.to_csv(patients_file, index=False)
    output_files['patients'] = patients_file
    print(f"   ✓ Saved {len(df_patients_pneumonia):,} pneumonia patients")
    
    # 2. Save pneumonia admissions
    admissions_file = os.path.join(OUTPUT_PATH, 'pneumonia_admissions.csv')
    df_admissions_pneumonia.to_csv(admissions_file, index=False)
    output_files['admissions'] = admissions_file
    print(f"   ✓ Saved {len(df_admissions_pneumonia):,} pneumonia admissions")
    
    # 3. Save pneumonia diagnoses
    diagnoses_file = os.path.join(OUTPUT_PATH, 'pneumonia_diagnoses.csv')
    df_pneumonia_diagnoses.to_csv(diagnoses_file, index=False)
    output_files['diagnoses'] = diagnoses_file
    print(f"   ✓ Saved {len(df_pneumonia_diagnoses):,} pneumonia diagnosis records")
    
    # 4. Save CXR metadata for pneumonia patients
    cxr_file = os.path.join(OUTPUT_PATH, 'pneumonia_cxr_metadata.csv')
    df_cxr_pneumonia.to_csv(cxr_file, index=False)
    output_files['cxr_metadata'] = cxr_file
    print(f"   ✓ Saved {len(df_cxr_pneumonia):,} CXR records")
    
    # 5. Save filtered split data if available
    if df_split is not None:
        df_split_pneumonia = df_split[df_split['subject_id'].isin(pneumonia_patients)]
        split_file = os.path.join(OUTPUT_PATH, 'pneumonia_cxr_split.csv')
        df_split_pneumonia.to_csv(split_file, index=False)
        output_files['split'] = split_file
        print(f"   ✓ Saved split information")
    
    # 6. Save filtered CheXpert labels if available
    if df_chexpert is not None:
        df_chexpert_pneumonia = df_chexpert[df_chexpert['subject_id'].isin(pneumonia_patients)]
        chexpert_file = os.path.join(OUTPUT_PATH, 'pneumonia_chexpert_labels.csv')
        df_chexpert_pneumonia.to_csv(chexpert_file, index=False)
        output_files['chexpert'] = chexpert_file
        print(f"   ✓ Saved CheXpert labels")
    
    # 7. Create merged dataset (patients + admissions + CXR)
    print("\n🔗 Creating merged dataset...")
    df_merged = df_cxr_pneumonia.merge(
        df_patients_pneumonia, on='subject_id', how='left'
    ).merge(
        df_admissions_pneumonia[['subject_id', 'hadm_id', 'admittime', 'dischtime', 'admission_type', 'admission_location']],
        on=['subject_id', 'hadm_id'], how='left'
    )
    
    merged_file = os.path.join(OUTPUT_PATH, 'pneumonia_merged_data.csv')
    df_merged.to_csv(merged_file, index=False)
    output_files['merged'] = merged_file
    print(f"   ✓ Created merged dataset with {len(df_merged):,} records")
    
    # 8. Save summary statistics
    summary = {
        'total_pneumonia_patients': int(len(pneumonia_patients)),
        'total_pneumonia_admissions': int(len(pneumonia_admissions)),
        'total_pneumonia_diagnoses': int(len(df_pneumonia_diagnoses)),
        'total_cxr_records': int(len(df_cxr_pneumonia)),
        'patients_with_cxr': int(df_cxr_pneumonia['subject_id'].nunique()),
        'output_files': output_files,
        'icd9_codes_used': PNEUMONIA_ICD9_CODES,
        'icd10_codes_used': PNEUMONIA_ICD10_CODES
    }
    
    summary_file = os.path.join(OUTPUT_PATH, 'summary.json')
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)
    print(f"   ✓ Saved summary statistics")
    
    return summary

def print_summary(summary):
    """Print summary statistics"""
    print("\n" + "="*60)
    print("📊 PNEUMONIA DATASET SUMMARY")
    print("="*60)
    print(f"Total pneumonia patients: {summary['total_pneumonia_patients']:,}")
    print(f"Total pneumonia admissions: {summary['total_pneumonia_admissions']:,}")
    print(f"Total diagnosis records: {summary['total_pneumonia_diagnoses']:,}")
    print(f"Total CXR records: {summary['total_cxr_records']:,}")
    print(f"Patients with CXR images: {summary['patients_with_cxr']:,}")
    print("\n📁 Output files saved to:", OUTPUT_PATH)
    for key, file in summary['output_files'].items():
        print(f"   • {key}: {os.path.basename(file)}")
    print("="*60)

# ==================== MAIN EXECUTION ====================

def main():
    """Main execution function"""
    print("\n" + "="*60)
    print("🏥 MIMIC-IV + MIMIC-CXR PNEUMONIA PATIENT MERGER")
    print("="*60)
    
    # Validate paths
    if not os.path.exists(MIMIC_IV_PATH):
        raise FileNotFoundError(f"MIMIC-IV path not found: {MIMIC_IV_PATH}")
    if not os.path.exists(MIMIC_CXR_PATH):
        raise FileNotFoundError(f"MIMIC-CXR path not found: {MIMIC_CXR_PATH}")
    
    print(f"\n📍 MIMIC-IV path: {MIMIC_IV_PATH}")
    print(f"📍 MIMIC-CXR path: {MIMIC_CXR_PATH}")
    print(f"📍 Output path: {OUTPUT_PATH}")
    
    try:
        # Step 1: Load MIMIC-IV data
        df_diagnoses = load_mimic_iv_diagnoses()
        df_patients = load_mimic_iv_patients()
        df_admissions = load_mimic_iv_admissions()
        
        # Step 2: Identify pneumonia patients
        pneumonia_patients, pneumonia_admissions, df_pneumonia_diagnoses = identify_pneumonia_patients(df_diagnoses)
        
        # Step 3: Load MIMIC-CXR data
        df_cxr_metadata = load_mimic_cxr_metadata()
        df_split = load_mimic_cxr_split()
        df_chexpert = load_mimic_cxr_chexpert()
        
        # Step 4: Filter CXR for pneumonia patients
        df_cxr_pneumonia = filter_cxr_for_pneumonia_patients(df_cxr_metadata, pneumonia_patients)
        
        # Step 5: Merge and save data
        summary = merge_and_save_data(
            df_patients, df_admissions, df_pneumonia_diagnoses,
            df_cxr_pneumonia, df_split, df_chexpert, pneumonia_patients
        )
        
        # Step 6: Print summary
        print_summary(summary)
        
        print("\n✅ Process completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error occurred: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
