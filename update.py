"""Single-slug image swap. Refuses batch operations.

Usage:
    python3 update.py 13-khun-paen path/to/new.jpg
    python3 update.py 13-khun-paen --search "ยันต์ขุนแผน"   # download + interactive pick
"""
import argparse, json, shutil, sys, hashlib
from pathlib import Path

ROOT = Path(__file__).parent
YANTS_DIR = ROOT / "yants"
MANIFEST = ROOT / "yants.json"

def load_slugs():
    data = json.loads(MANIFEST.read_text())
    return [it["slug"] for it in data["items"]]

def md5(p): return hashlib.md5(p.read_bytes()).hexdigest()

def swap(slug, src_path):
    valid = load_slugs()
    if slug not in valid:
        sys.exit(f"ERROR: '{slug}' not in manifest. Valid: {valid}")
    target_dir = YANTS_DIR / slug
    if not target_dir.exists():
        sys.exit(f"ERROR: {target_dir} does not exist")
    target = target_dir / "image.jpg"

    src = Path(src_path)
    if not src.exists():
        sys.exit(f"ERROR: source {src} not found")

    # backup current
    if target.exists():
        backup = target_dir / f"image.bak.{md5(target)[:8]}.jpg"
        if not backup.exists():
            shutil.copy(target, backup)
            print(f"  backed up old image -> {backup.name}")

    shutil.copy(src, target)
    print(f"  ✓ {slug}/image.jpg updated from {src}")
    print(f"  size={target.stat().st_size}, md5={md5(target)[:12]}")

def search_and_pick(slug, query):
    """Download candidates with OCR filter, present top 5 for manual pick."""
    from icrawler.builtin import BingImageCrawler
    from PIL import Image
    try:
        import pytesseract
    except ImportError:
        sys.exit("pytesseract not installed")

    REJECT = ["พระ", "เหรียญ", "ราคา", "บาท", "amulet", "talisman",
              "pendant", "locket", "necklace", "฿", "$", "USD", "THB"]

    tmp = ROOT / f"_search_{slug}"
    if tmp.exists(): shutil.rmtree(tmp)
    tmp.mkdir()
    print(f"Searching Bing for: {query!r}")
    BingImageCrawler(storage={"root_dir": str(tmp)}, log_level=30).crawl(
        keyword=query, max_num=20, min_size=(400, 400))

    cands = sorted(tmp.iterdir())
    valid = []
    for c in cands:
        if not c.is_file(): continue
        try:
            im = Image.open(c)
            if im.size[0] < 200 or c.stat().st_size < 5000: continue
            text = pytesseract.image_to_string(im, lang="tha+eng", timeout=8).lower()
            if any(kw.lower() in text for kw in REJECT): continue
            valid.append(c)
        except Exception:
            continue
        if len(valid) >= 5: break

    if not valid:
        shutil.rmtree(tmp)
        sys.exit("No valid candidates found")

    print(f"\n{len(valid)} candidates passed OCR filter:")
    for i, p in enumerate(valid, 1):
        print(f"  [{i}] {p.name}  size={p.stat().st_size}")
    print("\nOpening Finder to preview. Then pick number (or 0 to cancel):")
    import subprocess
    subprocess.run(["open", str(tmp)])
    choice = input("> ").strip()
    if choice == "0" or not choice.isdigit():
        shutil.rmtree(tmp)
        sys.exit("Cancelled")
    idx = int(choice) - 1
    if idx < 0 or idx >= len(valid):
        shutil.rmtree(tmp)
        sys.exit("Invalid choice")
    swap(slug, valid[idx])
    shutil.rmtree(tmp)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", help="single slug, e.g. 13-khun-paen")
    ap.add_argument("source", nargs="?", help="path to new image, OR omit and use --search")
    ap.add_argument("--search", help="search query — downloads + OCR filters + prompts pick")
    args = ap.parse_args()

    if args.search:
        search_and_pick(args.slug, args.search)
    elif args.source:
        swap(args.slug, args.source)
    else:
        ap.error("provide either source path or --search QUERY")

if __name__ == "__main__":
    main()
