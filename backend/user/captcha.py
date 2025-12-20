import random
import string
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from django.http import HttpResponse


class Captcha:
    """
    验证码生成类
    用于生成图像验证码
    """

    def __init__(self, width=120, height=40, font_size=24):
        """
        初始化验证码生成器
        
        Args:
            width (int): 验证码图片宽度
            height (int): 验证码图片高度
            font_size (int): 字体大小
        """
        self.width = width
        self.height = height
        self.font_size = font_size
        # 生成随机字符
        self.captcha_code = self._generate_captcha_text()

    def _generate_captcha_text(self, length=4):
        """
        生成随机验证码文本
        
        Args:
            length (int): 验证码长度
            
        Returns:
            str: 随机验证码文本
        """
        # 字符集，去除容易混淆的字符如0和O，1和l
        chars = string.ascii_uppercase + string.digits
        chars = chars.replace('0', '').replace('O', '').replace('1', '').replace('l', '')
        return ''.join(random.sample(chars, length))

    def _create_captcha_image(self):
        """
        创建验证码图片
        
        Returns:
            Image: PIL图像对象
        """
        # 创建图像
        image = Image.new('RGB', (self.width, self.height), (255, 255, 255))
        draw = ImageDraw.Draw(image)
        
        # 绘制干扰点
        for _ in range(100):
            x = random.randint(0, self.width)
            y = random.randint(0, self.height)
            draw.point((x, y), fill=(random.randint(64, 255), random.randint(64, 255), random.randint(64, 255)))
        
        # 绘制干扰线
        for _ in range(5):
            x1 = random.randint(0, self.width)
            y1 = random.randint(0, self.height)
            x2 = random.randint(0, self.width)
            y2 = random.randint(0, self.height)
            draw.line((x1, y1, x2, y2), fill=(random.randint(64, 255), random.randint(64, 255), random.randint(64, 255)))
        
        # 绘制验证码文本
        try:
            # 尝试使用系统默认字体
            font = ImageFont.truetype("arial.ttf", self.font_size)
        except:
            # 如果找不到字体文件，使用默认字体
            font = ImageFont.load_default()
            
        # 计算文本位置使其居中
        text_width = draw.textlength(self.captcha_code, font=font)
        text_height = self.font_size
        x = (self.width - text_width) / 2
        y = (self.height - text_height) / 2
        
        # 绘制每个字符（不同颜色）
        for i, char in enumerate(self.captcha_code):
            char_x = x + i * (text_width / len(self.captcha_code))
            char_color = (random.randint(32, 127), random.randint(32, 127), random.randint(32, 127))
            draw.text((char_x, y), char, font=font, fill=char_color)
        
        # 添加模糊效果
        image = image.rotate(random.randint(-2, 2), expand=1)
        image = image.crop((0, 0, self.width, self.height))
        
        return image

    def get_image(self):
        """
        获取验证码图片
        
        Returns:
            HttpResponse: 包含验证码图片的HTTP响应
        """
        image = self._create_captcha_image()
        # 将图片保存到内存中
        buffer = BytesIO()
        image.save(buffer, 'PNG')
        buffer.seek(0)
        
        # 创建HTTP响应
        response = HttpResponse(buffer.getvalue(), content_type="image/png")
        response['Content-Length'] = len(buffer.getvalue())
        return response

    def get_code(self):
        """
        获取验证码文本
        
        Returns:
            str: 验证码文本
        """
        return self.captcha_code