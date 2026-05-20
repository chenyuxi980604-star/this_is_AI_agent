import pandas as pd
import os
import json

class DataManager:
    def __init__(self, project_dir):
        self.project_dir = project_dir
        self.data_path = os.path.join(project_dir, "project_data.json")
        self.data = {
            "identity": {},
            "content": {
                "action": "",
                "reflection": "",
                "growth": ""
            },
            "images": []  # List of dicts: {"path": "...", "caption": "..."}
        }

    def save_data(self):
        with open(self.data_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=4)
        print(f"✅ 資料已儲存至: {self.data_path}")

    def load_data(self):
        if os.path.exists(self.data_path):
            with open(self.data_path, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
            print(f"✅ 資料已載入")
            return True
        return False

    def update_identity(self, info_dict):
        self.data["identity"].update(info_format_dict)
        self.save_data()

    def update_content(self, section, text):
        if section in self.data["content"]:
            self.data["content"][section] = text
            self.save_data()

    def add_image(self, img_path, caption):
        self.data["images"].append({"path": img_path, "caption": caption})
        self.save_data()

    def get_total_word_count(self):
        text = " ".join(self.data["content"].values())
        return len(text)

    def get_all_data(self):
        return self.data
