# MIMIC-IV + MIMIC-CXR Pneumonia Patient Merger

This project merges MIMIC-IV clinical data with MIMIC-CXR imaging data, filtering specifically for pneumonia patients.

## ⚡ Quick Start

1. **Install dependencies**: `pip install -r requirements.txt`
2. **Find your datasets**: `python find_my_datasets.py` (optional helper)
3. **Update paths** in `merge_mimic_pneumonia.py` (lines 17-18)
4. **Run**: `python merge_mimic_pneumonia.py`

---

## 📋 Prerequisites

### Required Datasets (Already Extracted)
1. **MIMIC-IV v3.1**: Extracted folder from [PhysioNet](https://physionet.org/content/mimiciv/3.1/)
2. **MIMIC-CXR**: Extracted folder from [Kaggle](https://www.kaggle.com/datasets/simhadrisadaram/mimic-cxr-dataset)

✅ **Note**: Since you've already extracted both ZIP folders, you just need to point the script to those extracted folders.

### Python Requirements
- Python 3.8 or higher
- pandas
- numpy
- tqdm

## 🚀 Setup Instructions

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Locate Your Extracted Folders (Optional Helper)

If you're not sure where your extracted folders are located, run:

```bash
python find_my_datasets.py
```

This will search your system for MIMIC-IV and MIMIC-CXR folders and show you the paths.

### Step 3: Configure Dataset Paths

Open `merge_mimic_pneumonia.py` and update these paths at the top of the file (lines 17-18) to point to your **extracted dataset folders**:

```python
MIMIC_IV_PATH = r"D:\your\path\to\mimic-iv-3.1"  # Point to extracted MIMIC-IV folder
MIMIC_CXR_PATH = r"D:\your\path\to\mimic-cxr"    # Point to extracted MIMIC-CXR folder
OUTPUT_PATH = r"D:\6th SEM\CAPPY\DATASET\output"  # Output directory
```

**Example paths:**
```python
# If your extracted folders are in D:\Downloads:
MIMIC_IV_PATH = r"D:\Downloads\mimic-iv-3.1"
MIMIC_CXR_PATH = r"D:\Downloads\mimic-cxr-jpg-2.0.0.physionet.org"
```

### Step 4: Verify Dataset Structure

Make sure your **extracted folders** contain the required files:

**MIMIC-IV Structure (check your extracted folder):**
```
mimic-iv-3.1/                           # Your extracted MIMIC-IV folder
├── hosp/
│   ├── diagnoses_icd.csv.gz (or .csv)  # Required: diagnosis codes
│   ├── patients.csv.gz (or .csv)       # Required: patient demographics
│   └── admissions.csv.gz (or .csv)     # Required: hospital admissions
└── ...
```

**MIMIC-CXR Structure (check your extracted folder):**
```
mimic-cxr/                                      # Your extracted MIMIC-CXR folder
├── mimic-cxr-2.0.0-metadata.csv.gz (or .csv)  # Required: CXR metadata
├── mimic-cxr-2.0.0-split.csv.gz (optional)    # Optional: train/test split
├── mimic-cxr-2.0.0-chexpert.csv.gz (optional) # Optional: CheXpert labels
├── files/                                      # Optional: actual image files
│   └── (image files organized by patient/study)
└── ...
```

**Note**: The script works with both `.csv.gz` (compressed) and `.csv` (uncompressed) files.

### Step 5: Run the Script

```bash
python merge_mimic_pneumonia.py
```

## 📊 What the Script Does

1. **Loads MIMIC-IV Data:**
   - Patient demographics
   - Hospital admissions
   - ICD diagnosis codes

2. **Identifies Pneumonia Patients:**
   - Filters using ICD-9 codes: 480-487 (various pneumonia types)
   - Filters using ICD-10 codes: J12-J18 (pneumonia categories)

3. **Loads MIMIC-CXR Data:**
   - Chest X-ray metadata
   - CheXpert labels (if available)
   - Train/test split information (if available)

4. **Filters and Merges:**
   - Filters CXR records for identified pneumonia patients
   - Merges clinical and imaging data by `subject_id`

5. **Saves Output Files:**
   - `pneumonia_patients.csv` - Patient demographics
   - `pneumonia_admissions.csv` - Hospital admission records
   - `pneumonia_diagnoses.csv` - Diagnosis codes
   - `pneumonia_cxr_metadata.csv` - CXR metadata
   - `pneumonia_merged_data.csv` - Combined dataset
   - `summary.json` - Statistics and summary

## 📁 Output Files Description

### pneumonia_patients.csv
Contains demographic information for all pneumonia patients:
- `subject_id` - Unique patient identifier
- `gender` - Patient gender
- `anchor_age` - Age at anchor year
- `anchor_year` - De-identification anchor year
- `dod` - Date of death (if applicable)

### pneumonia_admissions.csv
Hospital admission records for pneumonia patients:
- `subject_id` - Patient identifier
- `hadm_id` - Hospital admission identifier
- `admittime` - Admission timestamp
- `dischtime` - Discharge timestamp
- `admission_type` - Type of admission
- `admission_location` - Where patient was admitted from

### pneumonia_diagnoses.csv
ICD diagnosis codes for pneumonia:
- `subject_id` - Patient identifier
- `hadm_id` - Hospital admission identifier
- `icd_code` - ICD diagnosis code
- `icd_version` - ICD version (9 or 10)

### pneumonia_cxr_metadata.csv
Chest X-ray metadata for pneumonia patients:
- `subject_id` - Patient identifier
- `study_id` - Radiology study identifier
- `dicom_id` - DICOM image identifier
- `ViewPosition` - X-ray view (PA, AP, LATERAL, etc.)
- Plus other metadata fields

### pneumonia_merged_data.csv
Combined dataset with patient demographics, admission info, and CXR metadata

### summary.json
JSON file containing:
- Total counts of patients, admissions, diagnoses
- File locations
- ICD codes used for filtering

## 🔍 Pneumonia ICD Codes Used

### ICD-9 Codes (480-487)
- **480.x**: Viral pneumonia
- **481**: Pneumococcal pneumonia
- **482.x**: Other bacterial pneumonia
- **483.x**: Pneumonia due to other specified organism
- **484.x**: Pneumonia in infectious diseases classified elsewhere
- **485**: Bronchopneumonia, organism unspecified
- **486**: Pneumonia, organism unspecified
- **487.x**: Influenza with pneumonia

### ICD-10 Codes (J12-J18)
- **J12.x**: Viral pneumonia
- **J13**: Pneumonia due to Streptococcus pneumoniae
- **J14**: Pneumonia due to Haemophilus influenzae
- **J15.x**: Bacterial pneumonia
- **J16.x**: Pneumonia due to other infectious organisms
- **J17.x**: Pneumonia in diseases classified elsewhere
- **J18.x**: Pneumonia, unspecified organism

## 📈 Expected Output

After running the script, you should see:
```
✅ Process completed successfully!

📊 PNEUMONIA DATASET SUMMARY
============================================================
Total pneumonia patients: XX,XXX
Total pneumonia admissions: XX,XXX
Total diagnosis records: XX,XXX
Total CXR records: XX,XXX
Patients with CXR images: XX,XXX

📁 Output files saved to: D:\6th SEM\CAPPY\DATASET\output
   • patients: pneumonia_patients.csv
   • admissions: pneumonia_admissions.csv
   • diagnoses: pneumonia_diagnoses.csv
   • cxr_metadata: pneumonia_cxr_metadata.csv
   • merged: pneumonia_merged_data.csv
============================================================
```

## 🛠️ Troubleshooting

### Issue: "File not found" errors
- **Solution**: Verify your dataset paths point to the **extracted folders**
- Run `python find_my_datasets.py` to locate your datasets
- Check if files are compressed (.gz) or uncompressed (.csv)
- Make sure you're pointing to the root folder of each dataset

### Issue: "Module not found" errors
- **Solution**: Install required packages: `pip install -r requirements.txt`

### Issue: No pneumonia patients found
- **Solution**: Verify your MIMIC-IV dataset includes the `hosp/diagnoses_icd` file
- Check that the ICD codes in the dataset match the filtering criteria

### Issue: Low number of CXR matches
- **Solution**: This is expected - not all MIMIC-IV patients have chest X-rays
- Only patients who had imaging studies will appear in the merged dataset

## 📝 Notes

- **Data Access**: Both MIMIC-IV and MIMIC-CXR require credentialed access through PhysioNet
- **Ethics**: This is de-identified health data - maintain appropriate security and privacy standards
- **Performance**: Processing may take several minutes depending on your system
- **Memory**: Large datasets may require 8GB+ RAM

## 🔗 Useful Links

- [MIMIC-IV Documentation](https://mimic.mit.edu/docs/iv/)
- [MIMIC-CXR Documentation](https://physionet.org/content/mimic-cxr/2.0.0/)
- [PhysioNet](https://physionet.org/)

## 📧 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Verify your dataset structure matches the expected format
3. Review the error messages in the console output

## 📄 License

MIMIC-IV and MIMIC-CXR data are provided under the PhysioNet Credentialed Health Data License.
