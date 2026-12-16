from rembg import remove
from PIL import Image

p1 = r"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/media_1794179470057_3867a438.jpg"
inp = Image.open(p1)

print("Running rembg on uploaded logo...")
out = remove(inp)

p_out = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\rembg_cutout.png"
out.save(p_out)
print("Saved rembg cutout to:", p_out)

# Test on navy background
navy = Image.new("RGBA", (out.width + 100, out.height + 100), (7, 29, 58, 255))
navy.paste(out, (50, 50), out)
p_navy = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\test_rembg_on_navy.png"
navy.save(p_navy)
print("Saved navy test to:", p_navy)
