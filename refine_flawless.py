import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

p1 = r"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/media_1794179470057_3867a438.jpg"
im = Image.open(p1).convert("RGB")
w_2x, h_2x = im.width * 2, im.height * 2
im_2x = im.resize((w_2x, h_2x), Image.Resampling.LANCZOS)
arr = np.array(im_2x, dtype=np.float32)

r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
diff = np.maximum(np.maximum(np.abs(r - g), np.abs(r - b)), np.abs(g - b))

Y, X = np.ogrid[:h_2x, :w_2x]
in_road_area = (X >= 150) & (X <= 780) & (Y >= 280) & (Y <= 640)

# 1. Precise material recognition:
# Navy metal: blue is dominant (b > r + 8 or b > g + 3), and darkness r < 140
is_navy = (b > r + 8) & (r < 140) & (b < 160)
# Deep navy shadow/edges on letters: r < 70, g < 85, b < 110, diff > 8
is_deep_navy = (r < 75) & (g < 90) & (b < 120) & (b >= r) & (diff > 8)

# Gold metal: r > 115, g > 85, b < 110, r > b + 25
is_gold = (r > 115) & (g > 85) & (b < 110) & (r > b + 25)

# Road white stripes inside the road
is_stripe = in_road_area & (r > 180) & (g > 175) & (b > 160)

# True 3D solid geometry:
is_solid = is_navy | is_deep_navy | is_gold | is_stripe

# Remove tiny 1px noise
is_solid = ndimage.binary_opening(is_solid, structure=np.ones((2, 2)))

# Smooth edges
dist_in = ndimage.distance_transform_edt(is_solid)
dist_out = ndimage.distance_transform_edt(~is_solid)
alpha = np.clip((dist_in - dist_out + 0.5) * 1.6, 0.0, 1.0) * 255.0

# Decontaminate boundary
fg_inner = dist_in > 1.2
indices = ndimage.distance_transform_edt(~fg_inner, return_distances=False, return_indices=True)
clean_rgb = np.zeros_like(arr)
for c in range(3):
    chan = arr[:, :, c]
    clean_rgb[:, :, c] = chan[indices[0], indices[1]]

rgba_arr = np.dstack([clean_rgb, alpha]).astype(np.uint8)
clean_logo = Image.fromarray(rgba_arr)

bbox = clean_logo.getbbox()
logo_trimmed = clean_logo.crop(bbox)

# Test composite on dark navy
test_navy = Image.new("RGBA", (logo_trimmed.width + 120, logo_trimmed.height + 120), (7, 29, 58, 255))
test_navy.paste(logo_trimmed, (60, 60), logo_trimmed)
p_test = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\test_flawless_matte_navy.png"
test_navy.save(p_test)

p_out = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\logo_fb_matte_3d_flawless.png"
logo_trimmed.save(p_out)
print("Saved flawless test to:", p_test)
