from PIL import Image

p1 = r"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/media_1794179470057_3867a438.jpg"
im1 = Image.open(p1)
print("Image 1 (New Logo):")
print("  Dimensions:", im1.size)
print("  Format:", im1.format)
print("  Mode:", im1.mode)

p2 = r"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/media_1794179479376_a6d525bd.jpg"
im2 = Image.open(p2)
print("Image 2 (Current Hero Logo):")
print("  Dimensions:", im2.size)
