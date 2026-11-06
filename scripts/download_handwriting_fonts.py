"""
InstantFilmFrame - 手書きフォント一括ダウンロードスクリプト
提案された日本語フリーフォント候補（SIL OFL 1.1 および 独自フリーライセンス）をダウンロードし、
fonts/ ディレクトリに配置します。
"""
import os
import sys
import urllib.request
import zipfile
import io
import shutil

PACKAGE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS_DIR = os.path.join(PACKAGE_ROOT, "fonts")
TEMP_DIR = os.path.join(PACKAGE_ROOT, "fonts_temp_download")

# ダウンロード対象の直接URL一覧
DIRECT_DOWNLOADS = [
    # 1. Yusei Magic (OFL 1.1)
    {
        "name": "Yusei Magic",
        "filename": "YuseiMagic-Regular.ttf",
        "url": "https://raw.githubusercontent.com/tanukifont/YuseiMagic/master/fonts/ttf/YuseiMagic-Regular.ttf",
    },
    # 2. 適当ポエム (OFL 1.1)
    {
        "name": "Tekitou Poem (Regular)",
        "filename": "TekitouPoem.ttf",
        "url": "https://raw.githubusercontent.com/Hagi42/TekitouPoem-Font/main/TekitouPoem.ttf",
    },
    {
        "name": "Tekitou Poem (Bold)",
        "filename": "TekitouPoem_Bold.ttf",
        "url": "https://raw.githubusercontent.com/Hagi42/TekitouPoem-Font/main/TekitouPoem_Bold.ttf",
    },
    # 3. 瀬戸フォント (SetoFont) (OFL 1.1)
    {
        "name": "Seto Font",
        "filename": "SetoFont.ttf",
        "url": "https://raw.githubusercontent.com/googlefonts/chinese/gh-pages/fonts/SetoFont/setofont.ttf",
    },
    # 4. Yuji Syuku (佑字 肅) (OFL 1.1)
    {
        "name": "Yuji Syuku",
        "filename": "YujiSyuku-Regular.ttf",
        "url": "https://raw.githubusercontent.com/google/fonts/main/ofl/yujisyuku/YujiSyuku-Regular.ttf",
    },
    # 5. Cinecaption (しねきゃぷしょん) (映画字幕・独自フリー)
    {
        "name": "Cinecaption",
        "filename": "cinecaption.ttf",
        "url": "https://raw.githubusercontent.com/ArgentArc/arcueidarcade/master/cinecaption.ttf",
    },
    # 6. Pinyon Script (OFL 1.1 - 流麗カリグラフィー)
    {
        "name": "Pinyon Script",
        "filename": "PinyonScript-Regular.ttf",
        "url": "https://raw.githubusercontent.com/google/fonts/main/ofl/pinyonscript/PinyonScript-Regular.ttf",
    },
    # 7. Slackside One (OFL 1.1 - かな英数)
    {
        "name": "Slackside One",
        "filename": "SlacksideOne-Regular.ttf",
        "url": "https://raw.githubusercontent.com/google/fonts/main/ofl/slacksideone/SlacksideOne-Regular.ttf",
    },
    # 9. 851マカポップ (独自フリー)
    {
        "name": "851 MakaPop",
        "filename": "851MkPOP_101.ttf",
        "url": "https://pm85122.onamae.jp/851MkPOP_101.ttf",
    },
    # 10. 851手書き雑フォント (独自フリー)
    {
        "name": "851 Tegaki Zatsu",
        "filename": "851tegaki_zatsu_normal_0883.ttf",
        "url": "https://pm85122.onamae.jp/851tegaki_zatsu_normal_0883.ttf",
    },
    # 11. 851チカラヅヨク (独自フリー)
    {
        "name": "851 Chikara Dzuyoku",
        "filename": "851CHIKARA-DZUYOKU_kanaA_004.ttf",
        "url": "https://pm85122.onamae.jp/851CHIKARA-DZUYOKU_kanaA_004.ttf",
    },
    # 12. なにフォント (おつとめフォント公式派生・OFL 1.1)
    {
        "name": "Nani Font (Otsutome derived)",
        "filename": "NaniFont-Regular.ttf",
        "url": "https://raw.githubusercontent.com/max32002/nanifont/master/ttf/NaniFont-Regular.ttf",
    },
    # 13. RocknRoll One (OFL 1.1)
    {
        "name": "RocknRoll One",
        "filename": "RocknRollOne-Regular.ttf",
        "url": "https://raw.githubusercontent.com/google/fonts/main/ofl/rocknrollone/RocknRollOne-Regular.ttf",
    },
    # 14. Zen Kurenaido (OFL 1.1)
    {
        "name": "Zen Kurenaido",
        "filename": "ZenKurenaido-Regular.ttf",
        "url": "https://raw.githubusercontent.com/google/fonts/main/ofl/zenkurenaido/ZenKurenaido-Regular.ttf",
    },
    # 15. Yomogi (OFL 1.1)
    {
        "name": "Yomogi",
        "filename": "Yomogi-Regular.ttf",
        "url": "https://raw.githubusercontent.com/google/fonts/main/ofl/yomogi/Yomogi-Regular.ttf",
    },
    # 16. Hachi Maru Pop (OFL 1.1)
    {
        "name": "Hachi Maru Pop",
        "filename": "HachiMaruPop-Regular.ttf",
        "url": "https://raw.githubusercontent.com/google/fonts/main/ofl/hachimarupop/HachiMaruPop-Regular.ttf",
    },
    # 17. Klee One (OFL 1.1)
    {
        "name": "Klee One",
        "filename": "KleeOne-Regular.ttf",
        "url": "https://raw.githubusercontent.com/google/fonts/main/ofl/kleeone/KleeOne-Regular.ttf",
    },
    # 18. Caveat Brush (OFL 1.1)
    {
        "name": "Caveat Brush",
        "filename": "CaveatBrush-Regular.ttf",
        "url": "https://raw.githubusercontent.com/google/fonts/main/ofl/caveatbrush/CaveatBrush-Regular.ttf",
    },
]

# ZIP形式のダウンロード対象
ZIP_DOWNLOADS = [
    # 13. 無心 (MODI工場・独自フリー)
    {
        "name": "Mushin",
        "url": "https://modi.jpn.org/download/MODI_mushin_2021_1104.zip",
        "extract_patterns": [".ttf", ".otf"],
        "target_prefix": "Mushin_",
    },
    # 14. FZコロタ (Font Zone 108・OFL)
    {
        "name": "FZ Korota",
        "url": "https://zone108.main.jp/download.php?id=JP009_korota",
        "extract_patterns": [".ttf", ".otf"],
        "target_prefix": "FZKorota_",
    },
]


def download_file(url: str, dest_path: str, user_agent: str = None) -> bool:
    headers = {
        "User-Agent": user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp, open(dest_path, "wb") as out_f:
            total_size = resp.getheader("Content-Length")
            print(f"  Fetching: {url}")
            if total_size:
                print(f"  Size: {int(total_size) / (1024*1024):.2f} MB")
            chunk_size = 64 * 1024
            while True:
                chunk = resp.read(chunk_size)
                if not chunk:
                    break
                out_f.write(chunk)
        return True
    except Exception as e:
        print(f"  [ERROR] Failed to download {url}: {e}")
        if os.path.exists(dest_path):
            try:
                os.remove(dest_path)
            except Exception:
                pass
        return False


def main():
    os.makedirs(FONTS_DIR, exist_ok=True)
    os.makedirs(TEMP_DIR, exist_ok=True)

    print("==================================================")
    print("InstantFilmFrame: 手書きフォント一括ダウンロード")
    print(f"保存先: {FONTS_DIR}")
    print("==================================================")

    # 1. 直接ダウンロードの処理
    for item in DIRECT_DOWNLOADS:
        name = item["name"]
        filename = item["filename"]
        url = item["url"]
        dest = os.path.join(FONTS_DIR, filename)

        print(f"\n[1/2] {name} ({filename})")
        if os.path.exists(dest) and os.path.getsize(dest) > 1024:
            print(f"  既に存在します: {dest} ({os.path.getsize(dest)/(1024*1024):.2f} MB)")
            continue

        success = download_file(url, dest)
        if success:
            print(f"  -> 保存完了: {dest} ({os.path.getsize(dest)/(1024*1024):.2f} MB)")

    # 2. ZIPダウンロードの処理
    for item in ZIP_DOWNLOADS:
        name = item["name"]
        url = item["url"]
        prefix = item["target_prefix"]
        patterns = item["extract_patterns"]

        print(f"\n[2/2] {name} (ZIP)")
        temp_zip = os.path.join(TEMP_DIR, f"{name}.zip")
        success = download_file(url, temp_zip)
        if not success:
            continue

        try:
            with zipfile.ZipFile(temp_zip, "r") as z:
                for zip_info in z.infolist():
                    if zip_info.is_dir():
                        continue
                    ext = os.path.splitext(zip_info.filename)[1].lower()
                    if ext in patterns:
                        base_fname = os.path.basename(zip_info.filename)
                        out_name = f"{prefix}{base_fname}" if not base_fname.startswith(prefix) else base_fname
                        out_path = os.path.join(FONTS_DIR, out_name)
                        with z.open(zip_info) as src, open(out_path, "wb") as dst:
                            dst.write(src.read())
                        print(f"  -> ZIP内フォント展開: {out_name} ({os.path.getsize(out_path)/(1024*1024):.2f} MB)")
        except Exception as e:
            print(f"  [ERROR] ZIP展開エラー ({name}): {e}")

    # 一時フォルダのクリーンアップ（空にして削除）
    if os.path.exists(TEMP_DIR):
        for f in os.listdir(TEMP_DIR):
            try:
                os.remove(os.path.join(TEMP_DIR, f))
            except Exception:
                pass
        try:
            os.rmdir(TEMP_DIR)
        except Exception:
            pass

    print("\n==================================================")
    print("ダウンロード完了後の fonts/ 一覧:")
    print("==================================================")
    total_bytes = 0
    for fname in sorted(os.listdir(FONTS_DIR)):
        fpath = os.path.join(FONTS_DIR, fname)
        if os.path.isfile(fpath):
            size_mb = os.path.getsize(fpath) / (1024 * 1024)
            total_bytes += os.path.getsize(fpath)
            print(f"  - {fname:<35} : {size_mb:6.2f} MB")
    print(f"\n合計フォントファイル数: {len(os.listdir(FONTS_DIR))}")
    print(f"合計容量: {total_bytes / (1024 * 1024):.2f} MB")


if __name__ == "__main__":
    main()
