import sys
from pathlib import Path

project_root = Path(r"C:\Users\HP\AppData\Local\Temp\GenderLens-NLP")
sys.path.insert(0, str(project_root))

from src.datasets.loader import DataLoader, DataFormat, DataSourceType, create_synthetic_source_info
from src.datasets.validator import ExtendedValidator
from config.settings import settings

def find_dataset_files(data_dir):
    extensions = [".csv", ".json", ".jsonl", ".parquet"]
    files = []
    for ext in extensions:
        files.extend(data_dir.rglob("*" + ext))
    return files

def audit_dataset(file_path, loader, validator):
    print("=" * 60)
    print("AUDITING: " + file_path.name)
    print("=" * 60)
    
    try:
        df = loader.load(file_path, validate=False)
        source_info = {"file": str(file_path), "size_bytes": file_path.stat().st_size}
        report = validator.generate_quality_report(df, is_synthetic=True, source_info=source_info)
        validator.print_report(report)
        
        return {
            "file": str(file_path),
            "status": "success",
            "rows": len(df),
            "columns": list(df.columns),
            "label_distribution": report.label_distribution,
            "domain_distribution": report.domain_distribution,
            "class_imbalance_ratio": report.class_imbalance_ratio,
            "warnings": report.warnings,
            "errors": report.errors,
        }
    except Exception as e:
        print("ERROR: " + str(e))
        return {"file": str(file_path), "status": "error", "error": str(e)}

def main():
    print("GenderLens-NLP Dataset Audit")
    print("=" * 60)
    
    loader = DataLoader()
    validator = ExtendedValidator()
    loader.register_source(create_synthetic_source_info())
    
    raw_dir = settings.raw_data_dir
    processed_dir = settings.processed_data_dir
    external_dir = settings.external_data_dir
    
    print("Raw data directory: " + str(raw_dir))
    print("Processed data directory: " + str(processed_dir))
    print("External data directory: " + str(external_dir))
    
    all_files = []
    for d in [raw_dir, processed_dir, external_dir]:
        if d.exists():
            files = find_dataset_files(d)
            all_files.extend(files)
            print("Found " + str(len(files)) + " files in " + str(d))
        else:
            print("Directory does not exist: " + str(d))
    
    if not all_files:
        print("No dataset files found.")
        print("Expected location for synthetic development dataset:")
        print("  " + str(raw_dir) + "/synthetic_discord_450k.csv")
        print("The 450,000 synthetic Discord-style messages dataset should have:")
        print("  - 450,000 rows")
        print("  - Domains: gaming (150k), education (100k), technology (100k), livestreaming (100k)")
        print("  - Labels: explicit_sexism, implicit_sexism, gender_stereotyping,")
        print("            gender_exclusion, counterspeech_support, neutral")
        print("  - Provenance: data_source=synthetic_discord_style,")
        print("    annotation_method=template_assigned_synthetic_label,")
        print("    is_real_discord_data=False")
        return
    
    results = []
    for file_path in all_files:
        result = audit_dataset(file_path, loader, validator)
        results.append(result)
    
    print("=" * 60)
    print("AUDIT SUMMARY")
    print("=" * 60)
    for r in results:
        if r["status"] == "success":
            name = Path(r["file"]).name
            print("OK " + name + ": " + str(r["rows"]) + " rows, " + str(len(r["columns"])) + " cols")
            if r["label_distribution"]:
                print("  Labels: " + str(r["label_distribution"]))
        else:
            name = Path(r["file"]).name
            print("FAIL " + name + ": " + r["error"])
    
    import json
    report_path = settings.reports_dir / "dataset_audit_report.json"
    with open(report_path, "w") as f:
        json.dump(results, f, indent=2, default=str)
    print("Audit report saved to: " + str(report_path))

if __name__ == "__main__":
    main()
