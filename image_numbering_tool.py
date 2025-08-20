import os
from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt

# 입력/출력 폴더
input_folder = "input_images"
output_folder = "output_images"
os.makedirs(output_folder, exist_ok=True)

# 배지 설정
r = 45
font_size = 70
font = ImageFont.truetype("arial.ttf", font_size)

def draw_overlay(img, coords):
    """coords에 따라 overlay된 RGBA 이미지 리턴"""
    overlay = Image.new("RGBA", img.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)
    for i, (x, y) in enumerate(coords, start=1):
        draw.ellipse(
            (x-r, y-r, x+r, y+r),
            fill=(255, 0, 0, 180),
            outline=(255, 255, 255, 255),
            width=3
        )
        draw.text((x, y), str(i), font=font,
                  fill=(255, 255, 255, 255), anchor="mm")
    return Image.alpha_composite(img, overlay)

def annotate_image(image_path, output_path):
    base_img = Image.open(image_path).convert("RGBA")
    coords = []

    fig, ax = plt.subplots()
    preview = draw_overlay(base_img, coords)
    im = ax.imshow(preview)
    plt.title("Click=Add, Backspace=Undo, Enter=Finish")

    def update_preview():
        preview = draw_overlay(base_img, coords)
        im.set_data(preview)
        fig.canvas.draw()

    def onclick(event):
        if event.xdata is not None and event.ydata is not None:
            coords.append((int(event.xdata), int(event.ydata)))
            print(f"좌표 추가: {coords[-1]}")
            update_preview()

    def onkey(event):
        if event.key == "enter":   # Enter → 종료
            plt.close()
        elif event.key == "backspace":  # Backspace → 마지막 삭제
            if coords:
                removed = coords.pop()
                print(f"좌표 취소: {removed}")
                update_preview()

    fig.canvas.mpl_connect('button_press_event', onclick)
    fig.canvas.mpl_connect('key_press_event', onkey)
    plt.show()

    # 최종 결과 저장
    result = draw_overlay(base_img, coords)
    result.save(output_path, format="PNG")

# 폴더 단위 처리
for filename in os.listdir(input_folder):
    if filename.lower().endswith((".png", ".jpg", ".jpeg")):
        input_path = os.path.join(input_folder, filename)
        output_path = os.path.join(output_folder, filename)
        annotate_image(input_path, output_path)
        print(f"완료: {filename}")
