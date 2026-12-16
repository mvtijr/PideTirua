from PIL import Image

p1 = r"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/media_1794179470057_3867a438.jpg"
im1 = Image.open(p1)
print("im1 size:", im1.size)

# Crop the logo area to see bounds and background
im1.save(r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\new_logo_uploaded_full.png")
print("Saved new_logo_uploaded_full.png")
