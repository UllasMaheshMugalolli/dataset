"""
Dataset Folder Finder
=====================
This script helps you locate your extracted MIMIC-IV and MIMIC-CXR folders.
Run this to find where your datasets are located.
"""

import os
from pathlib import Path

def check_folder(path, name):
    """Check if a folder contains expected files"""
    print(f"\n🔍 Checking: {path}")
    
    if not os.path.exists(path):
        print(f"   ❌ Folder does not exist")
        return False
    
    print(f"   ✅ Folder exists")
    
    # List contents
    contents = os.listdir(path)
    print(f"   📁 Contains {len(contents)} items:")
    for item in contents[:10]:  # Show first 10 items
        print(f"      - {item}")
    if len(contents) > 10:
        print(f"      ... and {len(contents) - 10} more")
    
    return True

def find_csv_files(path, pattern):
    """Search for CSV files matching pattern"""
    results = []
    try:
        for root, dirs, files in os.walk(path):
            # Limit search depth to avoid taking too long
            depth = root[len(path):].count(os.sep)
            if depth > 3:
                continue
            
            for file in files:
                if pattern in file.lower() and (file.endswith('.csv') or file.endswith('.csv.gz')):
                    results.append(os.path.join(root, file))
    except Exception as e:
        print(f"   ⚠ Error searching: {e}")
    
    return results

print("="*70)
print("🔍 MIMIC Dataset Folder Finder")
print("="*70)
print("\nThis script will help you locate your extracted MIMIC datasets.")
print("\nPlease enter the path where you extracted your datasets.")
print("(Press Enter to search common locations)")

# Ask user for base path
base_path = input("\nEnter path to search (or press Enter): ").strip()

if not base_path:
    # Search common locations
    common_locations = [
        r"D:\Downloads",
        r"C:\Users",
        r"D:",
        r"C:",
        os.path.expanduser("~\\Downloads"),
        os.path.expanduser("~\\Desktop"),
    ]
    print("\n📍 Searching common locations...")
    base_path = None
    for loc in common_locations:
        if os.path.exists(loc):
            print(f"\nSearching in: {loc}")
            # Look for mimic folders
            try:
                for item in os.listdir(loc):
                    if 'mimic' in item.lower():
                        potential_path = os.path.join(loc, item)
                        if os.path.isdir(potential_path):
                            print(f"   ✅ Found: {potential_path}")
                            if base_path is None:
                                base_path = loc
            except:
                pass

# Search for MIMIC-IV
print("\n" + "="*70)
print("🏥 SEARCHING FOR MIMIC-IV")
print("="*70)

if base_path and os.path.exists(base_path):
    print(f"\nSearching in: {base_path}")
    
    # Look for MIMIC-IV indicators
    print("\n🔍 Looking for MIMIC-IV folders...")
    mimic_iv_candidates = []
    
    try:
        for root, dirs, files in os.walk(base_path):
            depth = root[len(base_path):].count(os.sep)
            if depth > 2:  # Limit depth
                continue
            
            # Check if this looks like MIMIC-IV
            if 'hosp' in dirs or 'icu' in dirs:
                mimic_iv_candidates.append(root)
            
            for dirname in dirs:
                if 'mimic' in dirname.lower() and 'iv' in dirname.lower():
                    mimic_iv_candidates.append(os.path.join(root, dirname))
    except Exception as e:
        print(f"Error during search: {e}")
    
    if mimic_iv_candidates:
        print(f"\n✅ Found {len(mimic_iv_candidates)} potential MIMIC-IV folder(s):")
        for i, candidate in enumerate(mimic_iv_candidates[:5], 1):
            print(f"\n   [{i}] {candidate}")
            # Check for required files
            hosp_path = os.path.join(candidate, 'hosp')
            if os.path.exists(hosp_path):
                files = os.listdir(hosp_path)
                has_diagnoses = any('diagnoses' in f for f in files)
                has_patients = any('patients' in f for f in files)
                has_admissions = any('admissions' in f for f in files)
                
                if has_diagnoses and has_patients and has_admissions:
                    print(f"       ✅ Contains required files (diagnoses, patients, admissions)")
                else:
                    print(f"       ⚠ Missing some required files")
    else:
        print("\n❌ No MIMIC-IV folders found")

# Search for MIMIC-CXR
print("\n" + "="*70)
print("📷 SEARCHING FOR MIMIC-CXR")
print("="*70)

if base_path and os.path.exists(base_path):
    print(f"\nSearching in: {base_path}")
    
    # Look for MIMIC-CXR indicators
    print("\n🔍 Looking for MIMIC-CXR folders...")
    mimic_cxr_candidates = []
    
    try:
        for root, dirs, files in os.walk(base_path):
            depth = root[len(base_path):].count(os.sep)
            if depth > 2:  # Limit depth
                continue
            
            # Check if this looks like MIMIC-CXR
            if any('metadata' in f.lower() for f in files):
                mimic_cxr_candidates.append(root)
            
            for dirname in dirs:
                if 'mimic' in dirname.lower() and 'cxr' in dirname.lower():
                    mimic_cxr_candidates.append(os.path.join(root, dirname))
    except Exception as e:
        print(f"Error during search: {e}")
    
    if mimic_cxr_candidates:
        print(f"\n✅ Found {len(mimic_cxr_candidates)} potential MIMIC-CXR folder(s):")
        for i, candidate in enumerate(mimic_cxr_candidates[:5], 1):
            print(f"\n   [{i}] {candidate}")
            # Check for required files
            files = os.listdir(candidate)
            has_metadata = any('metadata' in f.lower() for f in files)
            
            if has_metadata:
                print(f"       ✅ Contains metadata file")
            else:
                print(f"       ⚠ No metadata file found")
    else:
        print("\n❌ No MIMIC-CXR folders found")

# Final instructions
print("\n" + "="*70)
print("📝 NEXT STEPS")
print("="*70)
print("\n1. Note the paths of your MIMIC-IV and MIMIC-CXR folders above")
print("2. Open 'merge_mimic_pneumonia.py'")
print("3. Update lines 17-18 with your folder paths:")
print("   MIMIC_IV_PATH = r\"your\\mimic-iv\\path\"")
print("   MIMIC_CXR_PATH = r\"your\\mimic-cxr\\path\"")
print("4. Run: python merge_mimic_pneumonia.py")
print("\n" + "="*70)

input("\nPress Enter to exit...")
