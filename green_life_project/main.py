import os
import shutil
from core.data_manager import DataManager
from core.image_processor import ImageProcessor
from core.pdf_generator import PDFGenerator

class GreenLifeOrchestrator:
    def __init__(self, project_dir):
        self.project_dir = project_dir
        self.output_dir = os.path.join(project_dir, "output")
        self.temp_dir = os.path.join(project_dir, "temp_images")
        
        for d in [self.output_dir, self.temp_dir]:
            if not os.path.exists(d):
                os.makedirs(d)

        self.data_manager = DataManager(project_dir)
        self.image_processor = ImageProcessor(self.temp_dir)
        self.max_retries = 3

    def run_pipeline(self):
        print("🚀 啟動綠生活心得製作流程...")
        
        # 1. 載入資料
        if not self.data_manager.load_data():
            print("❌ 找不到專案資料，請先執行 Phase 1-5 收集資料。")
            return

        # 2. 檢查字數 (Phase 7 - Check A)
        word_count = self.data_manager.get_total_word_count()
        print(f"📊 目前總字數: {word_count}")
        if word_count < 100:
            print("⚠️ 警告：內容字數不足 100 字，建議補充內容以符合規範。")

        # 3. 執行 PDF 生成與優化迴圈 (Phase 6 & 7 - Check B)
        success = False
        quality = 85
        resize_factor = 1.0
        
        for attempt in range(self.max_retries):
            print(f"🔄 正在進行第 {attempt + 1} 次 PDF 生成 (品質: {quality}, 縮放: {resize_factor:.2f})...")
            
            pdf_filename = f"Report_Attempt_{attempt}.pdf"
            pdf_path = os.path.join(self.output_dir, pdf_filename)
            
            # 準備圖片 (先複製原始圖片到 temp 並進行壓縮)
            current_image_list = []
            all_data = self.data_manager.get_all_data()
            
            for img_info in all_data["images"]:
                # 壓縮圖片
                comp_path = self.image_processor.compress_image(
                    img_info["path"], 
                    quality=quality, 
                    resize_factor=resize_factor
                )
                current_image_list.append({"path": comp_path, "caption": img_info["caption"]})

            # 生成 PDF
            self._generate_pdf_logic(pdf_path, all_data, current_image_list)

            # 檢查檔案大小
            file_size_mb = os.path.getsize(pdf_path) / (1024 * 1024)
            print(f"📦 生成完成，檔案大小: {file_size_mb:.2f} MB")

            if file_size_mb < 4.0:
                print(f"✅ 成功！最終檔案符合規格：{pdf_path}")
                # 將最終檔案移動到 output 並改名
                final_path = os.path.join(self.output_dir, "Final_Green_Life_Report.pdf")
                if os.path.exists(final_path):
                    os.remove(final_path)
                os.rename(pdf_path, final_path)
                success = True
                break
            else:
                print(f"⚠️ 檔案超過 4MB，啟動自動優化...")
                quality -= 20
                resize_factor *= 0.7

        if not success:
            print("❌ 錯誤：經過多次優化後，檔案仍無法小於 4MB。請嘗試減少照片張數。")

    def _generate_pdf_logic(self, pdf_path, data, processed_images):
        """內部調用 PDFGenerator 的邏輯"""
        gen = PDFGenerator(pdf_path)
        y_cursor = 750 # 起始高度

        # 繪製標題
        y_cursor = gen.draw_text(f"綠生活心得報告: {data['identity'].get('topic', '無標題')}", 
                                 gen.width/2, y_cursor, size=20, align='center')
        y_cursor -= 20
        gen.draw_text(f"姓名: {data['identity'].get('name', '未知')}", gen.width/2, y_cursor, align='center')
        y_cursor -= 40

        # 繪製文字內容
        content_text = f"【行動描述】\n{data['content']['action']}\n\n【反思心得】\n{data['content']['reflection']}\n\n【能力成長】\n{data['content']['growth']}"
        y_cursor = gen.draw_text(content_text, 50, y_cursor, size=11)
        y_cursor -= 30

        # 繪製圖片
        for img in processed_images:
            if y_cursor < 150: # 簡單的換頁邏輯
                gen.canvas.showPage()
                y_cursor = 750
            y_cursor = gen.draw_image_with_caption(img["path"], img["caption"], y_cursor)
            y_cursor -= 40

        gen.finalize()

if __name__ == "__main__":
    # 測試用
    orchestrator = GreenLifeOrchestrator("green_life_project")
    orchestrator.run_pipeline()
