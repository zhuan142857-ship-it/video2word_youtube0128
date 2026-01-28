import subprocess
import os
import re

video_url = "https://www.youtube.com/watch?v=rLxJzeRGzV8"
output_base = "subtitle_result"
vtt_file = f"{output_base}.en-orig.vtt"

# 1. 下载字幕
cmd = [
    "yt-dlp", "--skip-download", "--write-auto-subs",
    "--sub-langs", "en.*", "--output", output_base, video_url
]

try:
    print("正在下载字幕...")
    subprocess.run(cmd, check=True)
    
    # 2. 清洗逻辑
    if os.path.exists(vtt_file):
        with open(vtt_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        clean_text = []
        for line in lines:
            # 剔除头部、时间戳及空行
            if '-->' not in line and line.strip() and not line.startswith('WEBVTT'):
                # 剔除 HTML 标签 (如 <c>)
                txt = re.sub(r'<[^>]+>', '', line).strip()
                # 简单去重
                if txt and (not clean_text or txt != clean_text[-1]):
                    clean_text.append(txt)

        # 3. 写入 1.txt
        with open('1.txt', 'w', encoding='utf-8') as f:
            f.write('\n'.join(clean_text))
        
        print("完成！已生成 1.txt")
    else:
        print(f"错误：未找到文件 {vtt_file}")

except Exception as e:
    print(f"运行失败: {e}")