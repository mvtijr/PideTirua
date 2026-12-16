import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

p1 = r"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/media_1794179470057_3867a438.jpg"
im = Image.open(p1).convert("RGB")

# 2x upscale with Lanczos
w_2x, h_2x = im.width * 2, im.height * 2
im_2x = im.resize((w_2x, h_2x), Image.Resampling.LANCZOS)
arr = np.array(im_2x, dtype=np.float32)

max_c = arr.max(axis=2)
min_c = arr.min(axis=2)
diff = max_c - min_c

# 1. Direct color segmentation:
# Dark navy letters: max_c < 170 (very dark or medium-dark blue)
# Gold metal letters / road: diff > 25 (saturated color)
# Road white stripes: located inside the road area: x between 180 and 750, y between 250 and 630
Y, X = np.ogrid[:h_2x, :w_2x]
in_road_area = (X >= 180) & (X <= 750) & (Y >= 250) & (Y <= 630)

is_letter = (max_c < 165) | (diff > 25)
is_stripe = in_road_area & (arr[:, :, 0] > 180) & (arr[:, :, 1] > 175) & (arr[:, :, 2] > 160)

fg = is_letter | is_stripe

# Remove tiny isolated noise specks (if any)
fg = ndimage.binary_opening(fg, structure=np.ones((2, 2)))
# Fill small interior reflections
fg = ndimage.binary_fill_holes(fg)

# Smooth edges slightly for subpixel anti-aliasing
dist_in = ndimage.distance_transform_edt(fg)
dist_out = ndimage.distance_transform_edt(~fg)
alpha = np.clip((dist_in - dist_out + 0.5) * 1.5, 0.0, 1.0) * 255.0

# Decontaminate RGB: at the 1px boundary, take color from 1px inside to kill any white bleed
fg_inner = dist_in > 1.2
indices = ndimage.distance_transform_edt(~fg_inner, return_distances=False, return_indices=True)
clean_rgb = np.zeros_like(arr)
for c in range(3):
    chan = arr[:, :, c]
    clean_rgb[:, :, c] = chan[indices[0], indices[1]]

rgba_arr = np.dstack([clean_rgb, alpha]).astype(np.uint8)
logo_clean = Image.fromarray(rgba_arr)

# Crop transparent padding
bbox = logo_clean.getbbox()
logo_cropped = logo_clean.crop(bbox)

# Test composite on dark navy
test_navy = Image.new("RGBA", (logo_cropped.width + 120, logo_cropped.height + 120), (7, 29, 58, 255))
test_navy.paste(logo_cropped, (60, 60), logo_cropped)
p_test = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\test_segmented_on_navy.png"
test_navy.save(p_test)

p_out = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\logo_fb_matte_navy_isolated.png"
logo_cropped.save(p_out)
print("Saved cleanly to:", p_test)
print("Asset size:", logo_cropped.size)
