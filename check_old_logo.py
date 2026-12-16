from PIL import Image

im_3d = Image.open("transportes-fb/assets/logo-fb-3d.png")
print("logo-fb-3d.png size:", im_3d.size, im_3d.mode)

# Save thumbnail to inspect
im_3d.resize((500, int(500 * im_3d.height / im_3d.width))).save(r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\check_old_3d_logo.png")
