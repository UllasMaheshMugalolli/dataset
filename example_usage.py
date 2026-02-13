"""
Quick Example: How to Use the Pneumonia Dataset After Creation
===============================================================
"""

import pandas as pd
import os

# Path to your output directory
OUTPUT_DIR = r"D:\6th SEM\CAPPY\DATASET\output"

# ==================== LOADING THE DATA ====================

print("Loading pneumonia dataset...")

# Load all the generated files
df_patients = pd.read_csv(os.path.join(OUTPUT_DIR, 'pneumonia_patients.csv'))
df_admissions = pd.read_csv(os.path.join(OUTPUT_DIR, 'pneumonia_admissions.csv'))
df_diagnoses = pd.read_csv(os.path.join(OUTPUT_DIR, 'pneumonia_diagnoses.csv'))
df_cxr = pd.read_csv(os.path.join(OUTPUT_DIR, 'pneumonia_cxr_metadata.csv'))
df_merged = pd.read_csv(os.path.join(OUTPUT_DIR, 'pneumonia_merged_data.csv'))

print(f"✓ Loaded {len(df_patients)} patients")
print(f"✓ Loaded {len(df_admissions)} admissions")
print(f"✓ Loaded {len(df_diagnoses)} diagnoses")
print(f"✓ Loaded {len(df_cxr)} CXR records")
print(f"✓ Loaded {len(df_merged)} merged records")

# ==================== BASIC STATISTICS ====================

print("\n" + "="*60)
print("BASIC STATISTICS")
print("="*60)

# Gender distribution
print("\nGender Distribution:")
print(df_patients['gender'].value_counts())

# Age distribution
print("\nAge Statistics:")
print(df_patients['anchor_age'].describe())

# Admission types
print("\nAdmission Types:")
print(df_admissions['admission_type'].value_counts())

# CXR view positions
print("\nCXR View Positions:")
if 'ViewPosition' in df_cxr.columns:
    print(df_cxr['ViewPosition'].value_counts())

# ==================== EXAMPLE QUERIES ====================

print("\n" + "="*60)
print("EXAMPLE QUERIES")
print("="*60)

# 1. Find patients with multiple pneumonia diagnoses
print("\n1. Patients with multiple pneumonia diagnoses:")
diagnosis_counts = df_diagnoses.groupby('subject_id').size()
multi_diagnosis = diagnosis_counts[diagnosis_counts > 1]
print(f"   {len(multi_diagnosis)} patients have multiple pneumonia diagnoses")

# 2. Find patients with multiple CXR images
print("\n2. Patients with multiple CXR images:")
cxr_counts = df_cxr.groupby('subject_id').size()
multi_cxr = cxr_counts[cxr_counts > 1]
print(f"   {len(multi_cxr)} patients have multiple CXR images")

# 3. Find patients with both anterior-posterior (AP) and PA views
print("\n3. Patients with multiple views:")
if 'ViewPosition' in df_cxr.columns:
    views_per_patient = df_cxr.groupby('subject_id')['ViewPosition'].nunique()
    multi_view = views_per_patient[views_per_patient > 1]
    print(f"   {len(multi_view)} patients have multiple view positions")

# 4. Sample patient data
print("\n4. Sample patient (first patient):")
sample_subject = df_patients['subject_id'].iloc[0]
print(f"\n   Subject ID: {sample_subject}")
print(f"   Patient info:")
print(df_patients[df_patients['subject_id'] == sample_subject].to_string(index=False))

print(f"\n   Admissions:")
print(df_admissions[df_admissions['subject_id'] == sample_subject][
    ['hadm_id', 'admittime', 'dischtime', 'admission_type']
].to_string(index=False))

print(f"\n   CXR studies:")
if len(df_cxr[df_cxr['subject_id'] == sample_subject]) > 0:
    print(df_cxr[df_cxr['subject_id'] == sample_subject][
        ['study_id', 'ViewPosition'] if 'ViewPosition' in df_cxr.columns else ['study_id']
    ].head().to_string(index=False))
else:
    print("   No CXR studies found for this patient")

# ==================== EXPORT SUBSETS ====================

print("\n" + "="*60)
print("CREATING SUBSETS")
print("="*60)

# Create a training subset of patients with at least one CXR
patients_with_cxr = df_cxr['subject_id'].unique()
df_train_patients = df_patients[df_patients['subject_id'].isin(patients_with_cxr)]

print(f"\nCreating training subset...")
print(f"   Patients with CXR images: {len(df_train_patients)}")

# Save subset
train_file = os.path.join(OUTPUT_DIR, 'pneumonia_patients_with_cxr.csv')
df_train_patients.to_csv(train_file, index=False)
print(f"   Saved to: {os.path.basename(train_file)}")

# ==================== IMAGE PATH CONSTRUCTION ====================

print("\n" + "="*60)
print("IMAGE PATH EXAMPLE")
print("="*60)

if len(df_cxr) > 0:
    # Show how to construct image paths
    sample_cxr = df_cxr.iloc[0]
    
    print("\nSample CXR record:")
    print(f"   Subject ID: {sample_cxr['subject_id']}")
    print(f"   Study ID: {sample_cxr['study_id']}")
    print(f"   DICOM ID: {sample_cxr['dicom_id']}")
    
    # Construct image path (typical MIMIC-CXR structure)
    # Format: files/p{XX}/p{XXXXXXXX}/s{XXXXXXXX}/{XXXXXXXX}.jpg
    subject_str = str(sample_cxr['subject_id'])
    study_str = str(sample_cxr['study_id'])
    dicom_str = str(sample_cxr['dicom_id'])
    
    # This is the typical path structure - adjust based on your actual MIMIC-CXR structure
    image_path = f"files/p{subject_str[:2]}/p{subject_str}/s{study_str}/{dicom_str}.jpg"
    
    print(f"\n   Typical image path: {image_path}")
    print(f"   (Adjust based on your actual MIMIC-CXR file structure)")

print("\n" + "="*60)
print("Done! You can now use this data for your analysis.")
print("="*60)
