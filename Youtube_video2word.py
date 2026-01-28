#使用pytorch3.14.2环境

import os
import easyocr
from difflib import SequenceMatcher

# 1. 下载视频 (若已存在则跳过)
url = "https://www.bilibili.com/video/BV1rhzDBrEGg/?spm_id_from=333.1387.homepage.video_card.click&vd_source=f3d0e3c98f08f50672a18432dd9a6c9b"
video_path = "v2.mp4"
if not os.path.exists(video_path):
    print("正在下载视频...")
    os.system(f'yt-dlp -o "{video_path}" {url}')

# 2. 使用 ffmpeg 极速抽帧并精准裁剪
# 裁剪逻辑：底部 1/6 (ih*0.166)，水平中间 6/8 (iw*0.75)
img_dir = "h3"
os.makedirs(img_dir, exist_ok=True)
if not os.listdir(img_dir):
    print("开始 ffmpeg 抽帧...")
    os.system(f'ffmpeg -i {video_path} -vf "fps=1,crop=iw*0.75:ih*0.166:iw*0.125:ih*0.833" -q:v 2 {img_dir}/%04d.jpg')

# 3. 模糊匹配函数 (相似度 > 50% 视为重复)
def is_similar(a, b):
    return SequenceMatcher(None, a, b).ratio() > 0.5

# 4. 初始化 OCR (显卡模式)
os.environ["DISABLE_MODEL_SOURCE_CHECK"] = "True"
reader = easyocr.Reader(['ch_sim', 'en'], gpu=True)

all_imgs = sorted([f for f in os.listdir(img_dir) if f.endswith('.jpg')])
total = len(all_imgs)
last_line = ""

print(f"找到 {total} 张图片，开始显卡 OCR 识别...")

# 5. 核心识别与模糊去重循环
with open("i5.txt", "w", encoding="utf-8") as f:
    for i, name in enumerate(all_imgs):
        img_path = os.path.join(img_dir, name)
        res = reader.readtext(img_path, detail=0)
        curr = " ".join(res).strip()
        
        if curr:
            # 只有当当前行与上一行相似度不高于 50% 时才写入
            if not is_similar(curr, last_line):
                f.write(curr + "\n")
                f.flush() 
                last_line = curr
        
        # 每 40 张打印一次进度
        if (i + 1) % 40 == 0 or (i + 1) == total:
            print(f"进度: {i + 1}/{total}")

print("全部完成！请检查 i5.txt")