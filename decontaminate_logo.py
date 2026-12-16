import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

p1 = r"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/media_1794179470057_3867a438.jpg"
im = Image.open(p1).convert("RGB")
# 2x upscale with Lanczos
im_2x = im.resize((im.width * 2, im.height * 2), Image.Resampling.LANCZOS)
arr = np.array(im_2x, dtype=np.float32)
r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

# 1. Background identification:
# The background is white (r > 235, g > 235, b > 235)
# Distance from white
dist = np.sqrt((255.0 - r)**2 + (255.0 - g)**2 + (255.0 - b)**2)

# Solid foreground:
# Letters are distinctively colored (Navy, Gold, or white dashed road stripes inside gold road)
is_navy = (b > r + 15) & (dist > 80)
is_gold = (r > 110) & (g > 85) & (b < 100)
is_letter = (dist > 75)

# Interior white dashed lines: inside the gold road
# They are surrounded by gold
is_gold_dilated = ndimage.binary_dilation(is_gold, iterations=15)
is_road_stripe = (dist < 75) & is_gold_dilated & (r > 180) & (g > 180) & (b > 160)

fg_seed = is_letter | is_road_stripe
# Binary closing to smooth letter interiors
fg_solid = ndimage.binary_closing(fg_seed, structure=np.ones((5, 5)))
fg_solid = ndimage.binary_fill_holes(fg_solid)

# 2. Refined Alpha Matte:
# Erode background from outside to get a sharp, clean boundary exactly on the letter edges
bg_seed = (dist < 40)
labeled_bg, _ = ndimage.label(bg_seed)
border_mask = np.zeros_like(bg_seed)
border_mask[0, :] = border_mask[-1, :] = border_mask[:, 0] = border_mask[:, -1] = True
border_labels = np.unique(labeled_bg[border_mask])
true_bg = np.isin(labeled_bg, border_labels)

# Alpha mask:
alpha_raw = np.where(true_bg, 0.0, 255.0)
# Erode 2 pixels to remove the white halo fringe completely
struct = ndimage.generate_binary_structure(2, 2)
alpha_eroded = ndimage.binary_erosion(alpha_raw > 128, structure=struct, iterations=3)

# Smooth edges with 1px gaussian blur for anti-aliasing
alpha_smooth = ndimage.gaussian_filter(alpha_eroded.astype(np.float32) * 255.0, sigma=0.9)

# 3. Color Decontamination:
# For any pixel near the boundary, replace RGB with nearest solid interior pixel
core_fg = ndimage.binary_erosion(alpha_eroded, iterations=2)
indices = ndimage.distance_transform_edt(~core_fg, return_distances=False, return_indices=True)

decontaminated_rgb = np.zeros_like(arr)
for c in range(3):
    channel = arr[:, :, c]
    decontaminated_rgb[:, :, c] = channel[indices[0], indices[1]]

out_arr = np.dstack([decontaminated_rgb, alpha_smooth]).astype(np.uint8)
clean_logo = Image.fromarray(out_arr)

# Crop to bounding box
bbox = clean_logo.getbbox()
logo_trimmed = clean_logo.crop(bbox)

# Save test on dark navy
test_navy = Image.new("RGBA", (logo_trimmed.width + 100, logo_trimmed.height + 100), (7, 29, 58, 255))
test_navy.paste(logo_trimmed, (50, 50), logo_trimmed)
test_navy.save(r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\test_decontaminated_navy.png")

# Also save high-res transparent PNG asset
p_matte_logo = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\logo_fb_matte_3d_clean.png"
logo_trimmed.save(p_matte_logo)
print("Saved decontaminated test and asset. Dimensions:", logo_trimmed.size)
