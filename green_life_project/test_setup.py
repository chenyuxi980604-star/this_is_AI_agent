import os
from PIL import Image

def setup_test_environment(project_dir):
    print(f"🛠️ 正在建立測試環境: {project_dir}")
    
    # 1. 建立資料夾
    test_img_dir = os.path.join(project_dir, "test_images")
    if not os.path.exists(test_img_dir):
        os.makedirs(test_img_dir)

    # 2. 建立模擬的 JSON 資料 (模擬 Phase 1-5 的結果)
    data_path = os.path.join(project_dir, "project_data.json")
    
    # 建立幾張「超大」的圖片來測試壓縮功能 (每個約 5MB)
    image_files = []
    for i in range(1, 4):
        img_name = f"test_photo_{i:02d}.jpg"
        img_path = os.path.join(test_img_dir, img_name)
        
        # 建立一個高解析度、大面積單色的圖片
        img = Image.new('RGB', (4000, 4000), color=(i*50, 100, 200))
        img.save(img_path, "JPEG", quality=100)
        image_files.append(img_path)
        print(f"📸 已生成大圖: {img_name}")

    # 3. 模擬 Phase 1-5 的資料結構
    test_data = {
        "identity": {
            "name": "測試學生",
            "class": "101",
            "number": "1",
            "topic": "綠色生活實踐計畫",
            "role": "小組長"
        },
        "content": {
            "action": "我們在活動中進行了垃圾分類教學，並製作了環保袋。我們整理了回收站，並確保每個回收桶都有清晰的標示。",
            "reflection": "在活動過程中，我們遇到了垃圾分類標示不清楚的困難，導致民眾容易丟錯。後來我們透過製作大型圖卡來解決這個問題。",
            "growth": "透過這次活動，我練習到了溝通能力與危機處理能力，學會如何在混亂中建立秩序。"
        },
        "images": [
            {"path": image_files[0], "caption": "這是第一張測試照片：展示垃圾分類過程"},
            {"path": image_files[1], "caption": "這是第二張測試照片：展示環保袋製作"},
            {"path": image_files[2], "caption": "這是第三張測試照片：展示團隊合作"}
        ]
    }

    with open(data_path, 'w', encoding='utf-8') as f:
        import json
        json.dump(test_data, f, ensure_ascii=False, indent=4)
    
    print("✅ 測試資料與大圖環境建立完成！")
    print(f"👉 現在您可以執行: `uv run python green_life_project/main.py` 來測試優化功能。")

if __name__ == "__main__":
    setup_test_environment("green_life_project")
