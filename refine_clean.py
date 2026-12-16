import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

p1 = r"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/media_1794179470057_3867a438.jpg"
im = Image.open(p1).convert("RGB")
w_2x, h_2x = im.width * 2, im.height * 2
im_2x = im.resize((w_2x, h_2x), Image.Resampling.LANCZOS)
arr = np.array(im_2x, dtype=np.float32)

max_c = arr.max(axis=2)
min_c = arr.min(axis=2)
diff = max_c - min_c

# The road area: x between 150 and 780, y between 280 and 640
Y, X = np.ogrid[:h_2x, :w_2x]
in_road_area = (X >= 150) & (X <= 780) & (Y >= 280) & (Y <= 640)

# Solid letters:
# Navy letters: max_c < 165
# Gold letters and road: diff > 25
# Road stripes: in_road_area & bright
is_stripe = in_road_area & (arr[:, :, 0] > 180) & (arr[:, :, 1] > 175) & (arr[:, :, 2] > 160)
is_solid = (max_c < 165) | (diff > 25) | is_stripe

# Remove isolated noise specks
fg = ndimage.binary_opening(is_solid, structure=np.ones((2, 2)))

# Smooth edges
dist_in = ndimage.distance_transform_edt(fg)
dist_out = ndimage.distance_transform_edt(~fg)
alpha = np.clip((dist_in - dist_out + 0.5) * 1.5, 0.0, 1.0) * 255.0

# Decontaminate RGB
fg_inner = dist_in > 1.2
indices = ndimage.distance_transform_edt(~fg_inner, return_distances=False, return_indices=True)
clean_rgb = np.zeros_like(arr)
for c in range(3):
    chan = arr[:, :, c]
    clean_rgb[:, :, c] = chan[indices[0], indices[1]]

rgba_arr = np.dstack([clean_rgb, alpha]).astype(np.uint8)
clean_logo = Image.fromarray(rgba_arr)

bbox = clean_logo.getbbox()
logo_cropped = clean_logo.crop(bbox)

test_navy = Image.new("RGBA", (logo_cropped.width + 120, logo_cropped.height + 120), (7, 29, 58, 255))
test_navy.paste(logo_cropped, (60, 60), logo_cropped)
p_test = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\test_clean_no_holes_navy.png"
test_navy.save(p_test)

p_out = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\logo_fb_matte_navy_clean_final.png"
logo_cropped.save(p_out)
print("Saved clean no holes test to:", p_test)
