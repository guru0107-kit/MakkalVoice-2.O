"""
Inspect and download relevant public dataset samples/metadata for Makkal Voice 2.0.

Sources inspected:
1. NYC 311 (Socrata Open Data API): https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9
2. AI4Bharat IndicLID: https://github.com/AI4Bharat/IndicLID
3. AI4Bharat IndicXlit: https://github.com/AI4Bharat/IndicXlit
4. AI4Bharat Samanantar: https://ai4bharat.iitm.ac.in/samanantar/
5. India Open Government Data: https://www.data.gov.in/

Policy:
- Never download huge multi-GB corpora unnecessarily; fetch relevant small subsets, schemas, and documentation.
- Record actual HTTP responses, licenses, and failures honestly in datasets/raw/download_manifest.json.
"""

from __future__ import annotations

import json
import os
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "datasets" / "raw"
USER_AGENT = "MakkalVoice2.0-DatasetInspector/1.0 (Educational Hackathon Project)"


def fetch_url(url: str, timeout: int = 20) -> tuple[int, str, dict[str, str]]:
    try:
        import requests  # type: ignore

        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
        resp.raise_for_status()
        headers = {k.lower(): v for k, v in resp.headers.items()}
        return resp.status_code, resp.text, headers
    except ImportError:
        req = Request(url, headers={"User-Agent": USER_AGENT})
        with urlopen(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            headers = {k.lower(): v for k, v in resp.headers.items()}
            body = resp.read().decode("utf-8", errors="replace")
            return status, body, headers


def save_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def inspect_local_nyc311_zip(nyc_dir: Path) -> dict[str, Any]:
    local_zip = ROOT_DIR / "311_ServiceRequest_2020-present_DataDictionary_Updated_2025.zip"
    if not local_zip.exists():
        return {"present": False}
    nyc_dir.mkdir(parents=True, exist_ok=True)
    extracted = []
    with zipfile.ZipFile(local_zip, "r") as zf:
        for member in zf.namelist():
            target = nyc_dir / Path(member).name
            with zf.open(member) as src, open(target, "wb") as dst:
                dst.write(src.read())
            extracted.append(str(target.relative_to(ROOT_DIR)))
    return {"present": True, "extracted_files": extracted}


def inspect_nyc_311(manifest: list[dict[str, Any]]) -> None:
    nyc_dir = RAW_DIR / "nyc_311"
    nyc_dir.mkdir(parents=True, exist_ok=True)
    local_info = inspect_local_nyc311_zip(nyc_dir)

    source_url = "https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9"
    api_url = (
        "https://data.cityofnewyork.us/resource/erm2-nwe9.json"
        "?$select=unique_key,created_date,agency,agency_name,complaint_type,descriptor,incident_zip,borough,status,latitude,longitude"
        "&$limit=250"
        "&$order=created_date%20DESC"
    )
    entry: dict[str, Any] = {
        "name": "NYC 311 Service Requests",
        "source_url": source_url,
        "api_url": api_url,
        "license": "NYC Open Data Public Domain / Open Government Terms (no API key needed for basic GET)",
        "intended_use": "Civic complaint taxonomy alignment and classification experiments",
        "local_data_dictionary": local_info,
        "status": "pending",
        "files_saved": list(local_info.get("extracted_files", [])),
    }
    try:
        status, body, _ = fetch_url(api_url, timeout=25)
        data = json.loads(body)
        sample_path = nyc_dir / "nyc_311_sample_250.json"
        save_text(sample_path, json.dumps(data, indent=2))
        entry["status"] = "downloaded"
        entry["http_status"] = status
        entry["records_downloaded"] = len(data)
        entry["files_saved"].append(str(sample_path.relative_to(ROOT_DIR)))
    except Exception as exc:
        entry["status"] = "failed"
        entry["error"] = str(exc)
    manifest.append(entry)


def inspect_github_repo(
    name: str,
    repo_url: str,
    raw_base: str,
    subdir: str,
    intended_use: str,
    license_name: str,
    manifest: list[dict[str, Any]],
) -> None:
    target_dir = RAW_DIR / subdir
    target_dir.mkdir(parents=True, exist_ok=True)
    entry: dict[str, Any] = {
        "name": name,
        "source_url": repo_url,
        "license": license_name,
        "intended_use": intended_use,
        "status": "pending",
        "files_saved": [],
    }
    fetched_any = False
    errors: list[str] = []
    for branch in ("main", "master"):
        for fname in ("README.md", "LICENSE", "requirements.txt"):
            raw_url = f"{raw_base}/{branch}/{fname}"
            try:
                status, body, _ = fetch_url(raw_url, timeout=20)
                if status == 200 and body.strip():
                    out = target_dir / fname
                    save_text(out, body)
                    entry["files_saved"].append(str(out.relative_to(ROOT_DIR)))
                    entry["branch_detected"] = branch
                    fetched_any = True
            except Exception as exc:
                errors.append(f"{raw_url}: {exc}")
        if fetched_any:
            break

    # Also inspect GitHub API metadata for exact repo description, stars, license key
    repo_slug = repo_url.rstrip("/").split("github.com/")[-1]
    api_meta_url = f"https://api.github.com/repos/{repo_slug}"
    try:
        _, meta_body, _ = fetch_url(api_meta_url, timeout=20)
        meta = json.loads(meta_body)
        meta_path = target_dir / "repo_metadata.json"
        save_text(
            meta_path,
            json.dumps(
                {
                    "full_name": meta.get("full_name"),
                    "description": meta.get("description"),
                    "license": (meta.get("license") or {}).get("spdx_id"),
                    "default_branch": meta.get("default_branch"),
                    "stargazers_count": meta.get("stargazers_count"),
                    "html_url": meta.get("html_url"),
                    "note": "Model weights and full benchmarks are hosted externally (see README.md); not downloaded in full to avoid multi-GB downloads.",
                },
                indent=2,
            ),
        )
        entry["files_saved"].append(str(meta_path.relative_to(ROOT_DIR)))
        fetched_any = True
    except Exception as exc:
        errors.append(f"{api_meta_url}: {exc}")

    entry["status"] = "downloaded_metadata_and_docs" if fetched_any else "failed"
    if errors and not fetched_any:
        entry["errors"] = errors[:3]
    manifest.append(entry)


def inspect_samanantar(manifest: list[dict[str, Any]]) -> None:
    sam_dir = RAW_DIR / "samanantar"
    sam_dir.mkdir(parents=True, exist_ok=True)
    primary_url = "https://ai4bharat.iitm.ac.in/samanantar/"
    fallback_url = "https://indicnlp.ai4bharat.org/samanantar/"
    entry: dict[str, Any] = {
        "name": "AI4Bharat Samanantar",
        "source_url": primary_url,
        "fallback_url": fallback_url,
        "license": "CC0 1.0 Universal (AI4Bharat corpus packaging)",
        "intended_use": "Multilingual parallel corpus reference for Tamil/Hindi/Telugu-English experiments (full dataset ~49.6M pairs is multi-GB; metadata inspected only)",
        "status": "pending",
        "files_saved": [],
    }
    for url in (primary_url, fallback_url):
        try:
            status, body, _ = fetch_url(url, timeout=20)
            snippet_path = sam_dir / "samanantar_page_snapshot.html"
            save_text(snippet_path, body[:50000])
            entry["status"] = "inspected_page_only"
            entry["inspected_url"] = url
            entry["http_status"] = status
            entry["files_saved"].append(str(snippet_path.relative_to(ROOT_DIR)))
            break
        except Exception as exc:
            entry.setdefault("errors", []).append(f"{url}: {exc}")
    if entry["status"] == "pending":
        entry["status"] = "failed"
    manifest.append(entry)


def inspect_data_gov_in(manifest: list[dict[str, Any]]) -> None:
    dgi_dir = RAW_DIR / "data_gov_in"
    dgi_dir.mkdir(parents=True, exist_ok=True)
    url = "https://www.data.gov.in/"
    api_key = os.getenv("DATA_GOV_IN_API_KEY", "").strip()
    entry: dict[str, Any] = {
        "name": "India Open Government Data (data.gov.in)",
        "source_url": url,
        "license": "Government Open Data License - India (GODL)",
        "intended_use": "Indian public administration & civic reference metadata",
        "api_key_configured": bool(api_key),
        "status": "pending",
        "files_saved": [],
    }
    try:
        status, body, _ = fetch_url(url, timeout=20)
        info = {
            "url": url,
            "http_status": status,
            "license": "Government Open Data License - India (GODL)",
            "requires_api_key_for_resource_apis": True,
            "api_key_present": bool(api_key),
            "note": (
                "Portal is reachable; programmatic resource APIs (https://api.data.gov.in/resource/{id}) "
                "require free user registration and an API key. Set DATA_GOV_IN_API_KEY in backend/.env to query specific resources."
            ),
            "html_title_found": "<title>" in body.lower(),
        }
        info_path = dgi_dir / "portal_inspection.json"
        save_text(info_path, json.dumps(info, indent=2))
        entry["status"] = "inspected_requires_api_key_for_resource_queries"
        entry["http_status"] = status
        entry["files_saved"].append(str(info_path.relative_to(ROOT_DIR)))
    except Exception as exc:
        entry["status"] = "failed"
        entry["error"] = str(exc)
    manifest.append(entry)


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    manifest: list[dict[str, Any]] = []

    inspect_nyc_311(manifest)
    inspect_github_repo(
        name="AI4Bharat IndicLID",
        repo_url="https://github.com/AI4Bharat/IndicLID",
        raw_base="https://raw.githubusercontent.com/AI4Bharat/IndicLID",
        subdir="indiclid",
        intended_use="Language identification reference (native + romanized Indic text across 22 Indian languages)",
        license_name="MIT License",
        manifest=manifest,
    )
    inspect_github_repo(
        name="AI4Bharat IndicXlit",
        repo_url="https://github.com/AI4Bharat/IndicXlit",
        raw_base="https://raw.githubusercontent.com/AI4Bharat/IndicXlit",
        subdir="indicxlit",
        intended_use="Roman-to-Indic transliteration reference (Aksharantar corpus)",
        license_name="MIT License (code/models); Aksharantar dataset CC-BY / CC0",
        manifest=manifest,
    )
    inspect_samanantar(manifest)
    inspect_data_gov_in(manifest)

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "sources": manifest,
    }
    manifest_path = RAW_DIR / "download_manifest.json"
    save_text(manifest_path, json.dumps(report, indent=2))
    print(f"Saved dataset inspection manifest to {manifest_path}")
    for src in manifest:
        print(f"- {src['name']}: {src['status']} (files: {len(src.get('files_saved', []))})")


if __name__ == "__main__":
    main()
