import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

p1 = r"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/media_1794179470057_3867a438.jpg"
im = Image.open(p1).convert("RGB")
w_orig, h_orig = im.size

# Let's upscale first to 2x for subpixel precision
im_2x = im.resize((w_orig * 2, h_orig * 2), Image.Resampling.LANCZOS)
arr = np.array(im_2x, dtype=np.float32)
r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

# The white background is bright and neutral: r > 215, g > 215, b > 215 and saturation is low
# Let's compute color distance from pure white (255, 255, 255):
dist_from_white = np.sqrt((255.0 - r)**2 + (255.0 - g)**2 + (255.0 - b)**2)

# The letters and their beveled edges:
# Navy letters have dist > 150
# Gold road has dist > 120
# Dashed white lines inside the road are surrounded by gold, so they have dist ~ 40-70
# Soft shadow outside the letters has dist between 5 and 50

# To get the solid letters without the white halo:
# Let's find background by flood-filling from the corners with a threshold:
is_bg_seed = (r > 240) & (g > 240) & (b > 240)
# Flood fill from image borders:
labeled, num_features = ndimage.label(is_bg_seed)
# Find border labels
border_mask = np.zeros_like(is_bg_seed)
border_mask[0, :] = True
border_mask[-1, :] = True
border_mask[:, 0] = True
border_mask[:, -1] = True

border_labels = np.unique(labeled[border_mask])
# All pixels connected to border that are bright are background
bg_mask = np.isin(labeled, border_labels)

# Also dilate bg_mask slightly into the shadow area:
# The shadow is where dist_from_white < 55 and it touches the background
is_shadow_or_bg = (dist_from_white < 65)
# Grow background into the shadow
labeled_shadow, _ = ndimage.label(is_shadow_or_bg)
border_shadow_labels = np.unique(labeled_shadow[border_mask])
true_bg_and_shadow = np.isin(labeled_shadow, border_shadow_labels)

# Invert to get foreground mask:
fg_mask = ~true_bg_and_shadow

# Fill any small interior holes (like dashed lines inside road)
fg_mask_filled = ndimage.binary_fill_holes(fg_mask)

# Smooth edges slightly with distance transform for anti-aliasing:
dist_inside = ndimage.distance_transform_edt(fg_mask_filled)
dist_outside = ndimage.distance_transform_edt(~fg_mask_filled)
alpha = np.clip((dist_inside - dist_outside + 0.5) * 1.5, 0.0, 1.0) * 255.0

# Build RGBA image
out_arr = np.dstack([arr, alpha]).astype(np.uint8)
clean_logo = Image.fromarray(out_arr)

# Test on navy background
test_bg = Image.new("RGBA", clean_logo.size, (7, 29, 58, 255))
test_bg.paste(clean_logo, (0, 0), clean_logo)
p_test2 = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\test_clean_edges_on_navy.png"
test_bg.save(p_test2)

# Save the clean transparent logo asset
bbox = clean_logo.getbbox()
logo_cropped = clean_logo.crop(bbox)
p_logo_asset = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\logo_fb_matte_navy_clean.png"
logo_cropped.save(p_logo_asset)
print("Saved clean edges test:", p_test2)
print("Saved clean logo asset:", p_logo_asset, "Dimensions:", logo_cropped.size)
