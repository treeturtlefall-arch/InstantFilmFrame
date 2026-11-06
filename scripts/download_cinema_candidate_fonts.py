"""
InstantFilmFrame - Cinema Monologue 新候補フォント取得スクリプト
1. しねきゃぷしょん (Cinecaption: 映画字幕フォント)
2. Pinyon Script (流麗英字カリグラフィー)
3. Shippori Mincho (しっぽり明朝: 文芸シネマ明朝)
"""
import os
import sys
import urllib.request

PACKAGE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS_DIR = os.path.join(PACKAGE_ROOT, "fonts")

CANDIDATES = [
    {
        "name": "Cinecaption (しねきゃぷしょん)",
        "filename": "cinecaption.ttf",
        "url": "https://raw.githubusercontent.com/ArgentArc/arcueidarcade/master/cinecaption.ttf",
    },
    {
        "name": "Pinyon Script",
        "filename": "PinyonScript-Regular.ttf",
        "url": "https://raw.githubusercontent.com/google/fonts/main/ofl/pinyonscript/PinyonScript-Regular.ttf",
    },
    {
        "name": "Shippori Mincho (しっぽり明朝)",
        "filename": "ShipporiMincho-Regular.ttf",
        "url": "https://raw.githubusercontent.com/google/fonts/main/ofl/shipporimincho/ShipporiMincho-Regular.ttf",
    },
]

def main():
    print("==================================================")
    print("Cinema Monologue 新候補フォント ダウンロード開始")
    print(f"保存先: {FONTS_DIR}")
    print("==================================================")
    
    os.makedirs(FONTS_DIR, exist_ok=True)
    
    for item in CANDIDATES:
        dest_path = os.path.join(FONTS_DIR, item["filename"])
        print(f"\n[ダウンロード中] {item['name']}...")
        print(f"  URL: {item['url']}")
        
        req = urllib.request.Request(item["url"], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
            with open(dest_path, "wb") as f:
                f.write(data)
                
        size_mb = os.path.getsize(dest_path) / (1024 * 1024)
        print(f"  -> 保存完了: {item['filename']} ({size_mb:.2f} MB)")
        
    print("\n==================================================")
    print("全候補フォントのダウンロードが完了しました！")
    print("==================================================")

if __name__ == "__main__":
    main()
