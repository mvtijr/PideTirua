from PIL import Image

for name in ['media_1794031265213_83245839.jpg', 'media_1794069794658_c4b1a0d5.jpg']:
    p = f"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/{name}"
    try:
        im = Image.open(p)
        print(name, im.size, im.mode)
        im.resize((500, int(500 * im.height / im.width))).save(f"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/preview_{name}.png")
    except Exception as e:
        print(name, "ERR:", e)
