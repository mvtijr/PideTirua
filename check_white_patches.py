import numpy as np
from PIL import Image

im = Image.open(r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\test_perfect_holes_navy.png")
arr = np.array(im)
# Find where white pixels remain: R > 200, G > 200, B > 200
# but not inside the road dashes
white_pixels = (arr[:, :, 0] > 200) & (arr[:, :, 1] > 200) & (arr[:, :, 2] > 200)
print("White pixels count:", np.sum(white_pixels))

# Let's see the coordinates of these white pixels:
y_coords, x_coords = np.where(white_pixels)
print("X range of white pixels:", x_coords.min(), x_coords.max())
print("Y range of white pixels:", y_coords.min(), y_coords.max())

# In original image:
p1 = r"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/media_1794179470057_3867a438.jpg"
im_orig = Image.open(p1)
arr_orig = np.array(im_orig)
# Check around x=100-250, y=100-250
print("Original at x=140, y=130:", arr_orig[130, 140])
print("Original at x=200, y=130:", arr_orig[130, 200])
print("Original at x=340, y=180 (inside B loop):", arr_orig[180, 340])
