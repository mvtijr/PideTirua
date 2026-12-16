import numpy as np
from PIL import Image

p1 = r"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/media_1794179470057_3867a438.jpg"
im = Image.open(p1).convert("RGB")
arr = np.array(im, dtype=np.float32)

print("Min RGB:", arr.min(axis=(0,1)))
print("Max RGB:", arr.max(axis=(0,1)))
print("Corner 0,0:", arr[0,0])
print("Bottom-left 430, 10:", arr[430, 10])
print("Center bottom 430, 500:", arr[430, 500])

# Find pixels that are NOT background:
# Background is white/light gray
# Letters are:
# Navy letters: R < 70, G < 90, B < 120
# Gold letters: R > 120, G > 90, B < 100
# Road: R > 140, G > 110, B < 80
# Dashes: R > 200, G > 200, B > 180 (inside the road!)
# Let's inspect the saturation:
# For white/gray background and shadow: R, G, B are nearly identical!
# diff = max(R,G,B) - min(R,G,B)
diff = arr.max(axis=2) - arr.min(axis=2)
print("Diff min, max, mean:", diff.min(), diff.max(), diff.mean())
print("Pixels with diff > 15 count:", np.sum(diff > 15))
print("Pixels with diff < 10 and min > 200 (pure white/gray):", np.sum((diff < 10) & (arr.min(axis=2) > 200)))
