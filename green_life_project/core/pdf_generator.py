import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

class PDFGenerator:
    def __init__(self, output_path, font_path=None):
        self.output_path = output_path
        self.canvas = canvas.Canvas(output_path, pagesize=A4)
        self.width, self.height = A4
        self.font_path = font_path
        self._setup_fonts()

    def _setup_fonts(self):
        # 這裡需要一個支援中文的字型檔案，實作時會依環境調整
        # 暫時先用預設，若無字型則使用標準字型
        if self.font_path and os.path.exists(self.font_path):
            pdfmetrics.registerFont(TTFont('ChineseFont', self.font_path))
            self.font_name = 'ChineseFont'
        else:
            self.font_name = 'Helvetica'

    def draw_text(self, text, x, y, size=12, align='left'):
        self.canvas.setFont(self.font_name, size)
        if align == 'center':
            text_width = self.canvas.stringWidth(text, self.font_name, size)
            x = self.width/2 - text_width/2
        
        # 簡單的換行處理 (簡易版)
        lines = text.split('\n')
        current_y = y
        for line in lines:
            self.canvas.drawString(x, current_y, line)
            current_y -= (size + 5)
        return current_y

    def draw_image_with_caption(self, img_path, caption, y_start):
        """
        在指定高度繪製圖片與圖說
        """
        if not os.path.exists(img_path):
            return y_start

        try:
            # 繪製圖片
            img = ImageReader(img_path)
            # 這裡簡化處理，固定寬度為 400
            img_w, img_h = 400, 300 # 預設比例
            self.canvas.drawImage(img, (self.width-400)/2, y_start - 300, width=400, height=300, preserveAspectRatio=True)
            
            # 繪製圖說
            current_y = self.draw_text(caption, self.width/2, y_start - 320, size=10, align='center')
            return current_y
        except Exception as e:
            print(f"❌ 繪製圖片失敗: {e}")
            return y_start

    def finalize(self):
        self.canvas.save()
        print(f"✅ PDF 已生成: {self.output_path}")
