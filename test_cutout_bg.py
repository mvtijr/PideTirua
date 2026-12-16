from PIL import Image

logo = Image.open(r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\logo_fb_matte_3d_cutout.png")

# Test paste on a dark background (like Navy #071D3A)
dark_bg = Image.new("RGBA", (logo.width + 100, logo.height + 100), (7, 29, 58, 255))
dark_bg.paste(logo, (50, 50), logo)

p_test = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\test_cutout_on_navy.png"
dark_bg.save(p_test)
print("Saved dark test:", p_test)
