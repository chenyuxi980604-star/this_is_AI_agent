import os
from PIL import Image

class ImageProcessor:
    def __init__(self, output_dir):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def compress_image(self, input_path, quality=75, resize_factor=1.0):
        """
        壓縮圖片：調整品質與縮放比例
        """
        img_name = os.path.basename(input_path)
        save_path = os.path.join(self.output_dir, f"compressed_{img_name}")
        
        try:
            with Image.open(input_path) as img:
                # 處理 RGBA 轉 RGB (避免 JPEG 不支援透明度)
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                
                # 執行縮放
                if resize_factor < 1.0:
                    new_size = (int(img.width * resize_format), int(img.height * resize_format))
                    img = img.resize(new_size, Image.Resampling.LANCZOS)
                
                # 儲存並回傳路徑
                img.save(save_path, "JPEG", quality=quality, optimize=True)
                return save_path
        except Exception as e:
            print(f"❌ 圖片處理失敗: {input_path}, 錯誤: {e}")
            return input_path

    def optimize_all_images(self, image_list, quality_step=10, resize_step=0.8):
        """
        優化迴圈：逐次降低品質與尺寸，直到檔案大小達標
        """
        # 這邊會由 main.py 的 Orchestrator 呼叫，此處僅實作單次優化邏輯
        pass
