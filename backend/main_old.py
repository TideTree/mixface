import os
import cv2
import numpy as np
import mediapipe as mp
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uuid
import shutil

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directories
UPLOAD_DIR = "uploads"
RESULT_DIR = "results"
PRESETS_DIR = "assets/presets"

for d in [UPLOAD_DIR, RESULT_DIR, PRESETS_DIR]:
    os.makedirs(d, exist_ok=True)

# Mount static files
app.mount("/assets", StaticFiles(directory="assets"), name="assets")
app.mount("/results", StaticFiles(directory="results"), name="results")

# Face Mesh initialization
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=True,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5
)

def get_landmarks(image):
    """Extract face landmarks using MediaPipe."""
    h, w = image.shape[:2]
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb_image)
    
    if not results.multi_face_landmarks:
        return None
        
    landmarks = results.multi_face_landmarks[0].landmark
    points = []
    for lm in landmarks:
        pt = (int(lm.x * w), int(lm.y * h))
        points.append(pt)
    return np.array(points, np.int32)

def apply_affine_transform(src, srcTri, dstTri, size):
    """Apply affine transform calculated using srcTri and dstTri to src."""
    warpMat = cv2.getAffineTransform(np.float32(srcTri), np.float32(dstTri))
    dst = cv2.warpAffine(src, warpMat, (size[0], size[1]), None, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return dst

def morph_triangle(img1, img2, img, t1, t2, t, alpha):
    """Warps and alpha blends triangular regions from img1 and img2 to img."""
    # Find bounding rectangle for each triangle
    r1 = cv2.boundingRect(np.float32([t1]))
    r2 = cv2.boundingRect(np.float32([t2]))
    r = cv2.boundingRect(np.float32([t]))

    # Offset points by left top corner of the respective rectangles
    t1Rect = []
    t2Rect = []
    tRect = []

    for i in range(0, 3):
        tRect.append(((t[i][0] - r[0]), (t[i][1] - r[1])))
        t1Rect.append(((t1[i][0] - r1[0]), (t1[i][1] - r1[1])))
        t2Rect.append(((t2[i][0] - r2[0]), (t2[i][1] - r2[1])))

    # Get mask by filling triangle
    mask = np.zeros((r[3], r[2], 3), dtype=np.float32)
    cv2.fillConvexPoly(mask, np.int32(tRect), (1.0, 1.0, 1.0), 16, 0)

    # Apply warpImage to small rectangular patches
    img1Rect = img1[r1[1]:r1[1] + r1[3], r1[0]:r1[0] + r1[2]]
    img2Rect = img2[r2[1]:r2[1] + r2[3], r2[0]:r2[0] + r2[2]]

    size = (r[2], r[3])
    warpImage1 = apply_affine_transform(img1Rect, t1Rect, tRect, size)
    warpImage2 = apply_affine_transform(img2Rect, t2Rect, tRect, size)

    # Alpha blend rectangular patches
    imgRect = (1.0 - alpha) * warpImage1 + alpha * warpImage2

    # Copy triangular region of the rectangular patch to the output image
    img[r[1]:r[1]+r[3], r[0]:r[0]+r[2]] = img[r[1]:r[1]+r[3], r[0]:r[0]+r[2]] * (1 - mask) + imgRect * mask

def beautify_face(img):
    """Simple beautification: bilateral filter for skin smoothing."""
    # Bilateral filter preserves edges while smoothing flat areas
    return cv2.bilateralFilter(img, 9, 75, 75)

@app.get("/presets")
def list_presets():
    """List available celebrity preset images."""
    files = os.listdir(PRESETS_DIR)
    presets = []
    for f in files:
        if f.lower().endswith(('.png', '.jpg', '.jpeg')):
            presets.append({
                "id": f,
                "url": f"/assets/presets/{f}",
                "name": os.path.splitext(f)[0].replace("_", " ").title()
            })
    return presets

@app.post("/mix")
async def mix_face(file: UploadFile = File(...), preset_id: str = Form(...)):
    """
    Mix uploaded user face with selected preset face.
    Using alpha=0.5 for equal blending.
    """
    # 1. Save User Image
    user_filename = f"{uuid.uuid4()}_{file.filename}"
    user_path = os.path.join(UPLOAD_DIR, user_filename)
    with open(user_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 2. Load Images
    img1 = cv2.imread(user_path) # User
    preset_path = os.path.join(PRESETS_DIR, preset_id)
    if not os.path.exists(preset_path):
        raise HTTPException(status_code=404, detail="Preset not found")
    img2 = cv2.imread(preset_path) # Celebrity

    # Resize img2 to match img1 height for better consistency, maintaining aspect ratio
    h1, w1 = img1.shape[:2]
    h2, w2 = img2.shape[:2]
    scale = h1 / h2
    img2 = cv2.resize(img2, (int(w2 * scale), int(h2 * scale)))

    # 3. Get Landmarks
    points1 = get_landmarks(img1)
    points2 = get_landmarks(img2)

    if points1 is None or points2 is None:
        raise HTTPException(status_code=400, detail="Could not detect face in one of the images.")

    # 4. Delaunay Triangulation
    # Use convex hull of points1
    hull1 = cv2.convexHull(points1, returnPoints=False)
    hull_idx = [h[0] for h in hull1]
    
    # Create rect containing the face (optional, but we use the full image for simplicity or just face region)
    # For simplicity in this demo, we compute Delaunay on the hull + some internal points or just standard 68 points equivalent.
    # MediaPipe gives 468 points. That's a lot for Delaunay. Let's downsample or use specific indices if needed.
    # For this MVP, we'll use all points but it might be slow.
    # Optimization: Use a subset of key points (contours, eyes, nose, mouth)
    # MediaPipe indices: https://github.com/google/mediapipe/blob/master/mediapipe/modules/face_geometry/data/canonical_face_model_uv_visualization.png
    # We'll stick to all points for high detail, or reduce if slow.
    
    # Using average points for destination
    alpha = 0.5
    points_morph = []
    for i in range(len(points1)):
        x = (1 - alpha) * points1[i][0] + alpha * points2[i][0]
        y = (1 - alpha) * points1[i][1] + alpha * points2[i][1]
        points_morph.append((int(x), int(y)))
    
    # Create empty image for output
    img_morph = np.zeros(img1.shape, dtype=img1.dtype)

    # Delaunay Triangulation on the average points
    rect = (0, 0, img_morph.shape[1], img_morph.shape[0])
    subdiv = cv2.Subdiv2D(rect)
    
    # Insert points into subdiv
    # Important: Subdiv2D can crash if points are outside rect or duplicates.
    # We'll ensure points are within bounds.
    h, w = img_morph.shape[:2]
    valid_points_morph = []
    valid_indices = []
    
    for i, p in enumerate(points_morph):
        if 0 <= p[0] < w and 0 <= p[1] < h:
            try:
                subdiv.insert(p)
                valid_points_morph.append(p)
                valid_indices.append(i)
            except:
                pass

    triangleList = subdiv.getTriangleList()
    
    # 5. Warp and Blend
    # Create a list of triangles (indices)
    delaunay_tri = []
    
    # Map coordinates back to indices
    # This is slow O(N^2), better to cache or use a mapping.
    # Since we inserted points, we need to recover which indices they correspond to.
    # Optimization: Build a spatial map or just trust the order? No, Subdiv changes order.
    # Better approach for morphing: Define triangles explicitly or match coordinates.
    
    # Alternative: Use a fixed triangulation if points are consistent? No.
    # Let's simply coordinate match.
    
    pt_map = {}
    for idx, pt in enumerate(points_morph):
        pt_map[pt] = idx

    for t in triangleList:
        pts = [(t[0], t[1]), (t[2], t[3]), (t[4], t[5])]
        indices = []
        for pt in pts:
            # Find closest point in valid_points_morph
            # Because getTriangleList returns floats, we need to round and match
            # Exact match might fail due to float conversion
            min_dist = 1000
            match_idx = -1
            for i, v_pt in enumerate(points_morph):
                 dist = abs(pt[0] - v_pt[0]) + abs(pt[1] - v_pt[1])
                 if dist < 1.0:
                     match_idx = i
                     break
            if match_idx != -1:
                indices.append(match_idx)
        
        if len(indices) == 3:
            delaunay_tri.append(indices)

    # Perform Morphing
    # For simplicity, we can also just start with img1 as base to fill background
    img_morph = np.copy(img1) 

    for indices in delaunay_tri:
        t1 = [points1[indices[0]], points1[indices[1]], points1[indices[2]]]
        t2 = [points2[indices[0]], points2[indices[1]], points2[indices[2]]]
        t = [points_morph[indices[0]], points_morph[indices[1]], points_morph[indices[2]]]

        morph_triangle(img1, img2, img_morph, t1, t2, t, alpha)

    # 6. Beautify
    final_res = beautify_face(img_morph)

    # Save Result
    res_filename = f"mix_{uuid.uuid4()}.jpg"
    res_path = os.path.join(RESULT_DIR, res_filename)
    cv2.imwrite(res_path, final_res)

    return {"result_url": f"/results/{res_filename}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
