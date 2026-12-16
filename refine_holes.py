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

Y, X = np.ogrid[:h_2x, :w_2x]
in_road_area = (X >= 180) & (X <= 750) & (Y >= 250) & (Y <= 630)

is_letter = (max_c < 165) | (diff > 25)
is_stripe = in_road_area & (arr[:, :, 0] > 180) & (arr[:, :, 1] > 175) & (arr[:, :, 2] > 160)

fg = is_letter | is_stripe

# Remove isolated noise specks
fg = ndimage.binary_opening(fg, structure=np.ones((2, 2)))

# Do NOT fill large holes! Only fill tiny holes (< 100 pixels) in solid letter regions
holes = ~fg
labeled_holes, n_holes = ndimage.label(holes)
hole_sizes = ndimage.sum(np.ones_like(holes), labeled_holes, range(1, n_holes + 1))
small_holes_mask = np.isin(labeled_holes, np.where(hole_sizes < 200)[0] + 1)
fg = fg | small_holes_mask

# Smooth edges slightly
dist_in = ndimage.distance_transform_edt(fg)
dist_out = ndimage.distance_transform_edt(~fg)
alpha = np.clip((dist_in - dist_out + 0.5) * 1.5, 0.0, 1.0) * 255.0

# Color decontamination
fg_inner = dist_in > 1.2
indices = ndimage.distance_transform_edt(~fg_inner, return_distances=False, return_indices=True)
clean_rgb = np.zeros_like(arr)
for c in range(3):
    chan = arr[:, :, c]
    clean_rgb[:, :, c] = chan[indices[0], indices[1]]

rgba_arr = np.dstack([clean_rgb, alpha]).astype(np.uint8)
logo_clean = Image.fromarray(rgba_arr)

# Crop
bbox = logo_clean.getbbox()
logo_cropped = logo_clean.crop(bbox)

# Test composite on dark navy
test_navy = Image.new("RGBA", (logo_cropped.width + 120, logo_cropped.height + 120), (7, 29, 58, 255))
test_navy.paste(logo_cropped, (60, 60), logo_cropped)
p_test = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\test_perfect_holes_navy.png"
test_navy.save(p_test)

p_out = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\logo_fb_matte_3d_final.png"
logo_cropped.save(p_out)
print("Saved perfect holes test to:", p_test)
