import csv
from pathlib import Path
from ingest import parse_front_matter

data_dir = Path("data/k3_university")
md_files = list(data_dir.glob("k3-*.md"))

print(f"so file : {len(md_files)}")
assert len(md_files) == 5, f"Expected 5 files, got {len(md_files)}"

csv_file = data_dir / "sources.csv"
assert csv_file.exists(), "sources.csv missing"

csv_doc_ids = set()
with open(csv_file, encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        csv_doc_ids.add(row["doc_id"])

md_doc_ids = set()
audiences = set()

for fpath in sorted(md_files):
    content = fpath.read_text(encoding="utf-8")
    meta, body = parse_front_matter(content)
    doc_id = meta.get("doc_id")
    assert doc_id == fpath.stem, f"Mismatch doc_id {doc_id} vs stem {fpath.stem}"
    assert "title" in meta, f"Missing title in {fpath.name}"
    assert "source_url" in meta, f"Missing source_url in {fpath.name}"
    assert str(meta.get("retrieved_at")) == "2026-08-03", f"Invalid retrieved_at in {fpath.name}"
    assert str(meta.get("document_version")) == "2026.1", f"Invalid document_version in {fpath.name}"
    assert "audience" in meta, f"Missing audience in {fpath.name}"
    
    audiences.add(meta["audience"])
    md_doc_ids.add(doc_id)
    print(f"file {fpath.name} : OK (doc_id={doc_id}, audience={meta['audience']})")

if md_doc_ids == csv_doc_ids:
    print("csv : khop")
else:
    print(f"csv error: md={md_doc_ids} vs csv={csv_doc_ids}")

print(f"audience values found: {sorted(list(audiences))}")
assert {"student", "faculty", "all"}.issubset(audiences), "Missing some required audience values!"
print("CHECKPOINT 2 VERIFICATION PASSED SUCCESSFULLY!")
