# app.py - Tool tạo ảnh hàng loạt với Imagen 3 (UI bằng Streamlit, tiếng Việt)
# Tính năng: upload sa.json + prompts.txt, chọn tỉ lệ ảnh, CHỌN SỐ ẢNH/PROMPT, Generate, tải ZIP

import io, base64, zipfile, json
import streamlit as st
import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request

# ===== Cấu hình cơ bản =====
LOCATION = "us-central1"
MODEL = "imagen-3.0-generate-002"   # hoặc "imagen-3.0-fast-generate-001"
MIME = "image/jpeg"
COMPRESSION_QUALITY = 90

ASPECT_CHOICES = {
    "Vuông (1:1)": "1:1",
    "Ngang (16:9 – YouTube)": "16:9",
    "Dọc (9:16 – Reels/Story)": "9:16",
    "Ngang (4:3)": "4:3",
    "Dọc (3:4)": "3:4",
}

st.set_page_config(page_title="Tạo ảnh bằng Imagen 3", page_icon="🎨", layout="centered")
st.title("🎨 Tool tạo ảnh hàng loạt — Imagen 3")

st.markdown("**B1.** Điền **Project ID** của bạn (vd: `civic-nation-472116-s0`).")
project_id = st.text_input("Project ID:", value="", placeholder="vd: civic-nation-472116-s0")

st.markdown("**B2.** Tải lên **Service Account key** (`sa.json`).")
sa_file = st.file_uploader("📂 Tải lên sa.json", type=["json"])

st.markdown("**B3.** Tải lên **prompts.txt** (mỗi dòng 1 prompt).")
prompts_file = st.file_uploader("📂 Tải lên prompts.txt", type=["txt"])

st.markdown("**B4.** Tuỳ chọn sinh ảnh.")
col1, col2 = st.columns(2)
with col1:
    aspect_label = st.selectbox("Tỉ lệ ảnh (aspect ratio):", list(ASPECT_CHOICES.keys()))
    aspect_ratio = ASPECT_CHOICES[aspect_label]
with col2:
    # SỐ ẢNH / PROMPT: 1–4
    num_per_prompt = st.slider("Số ảnh / 1 prompt", min_value=1, max_value=4, value=1, step=1)

st.divider()

# ===== Helpers =====
def get_token_from_sa_json(sa_dict: dict) -> str:
    scopes = ["https://www.googleapis.com/auth/cloud-platform"]
    creds = service_account.Credentials.from_service_account_info(sa_dict, scopes=scopes)
    creds.refresh(Request())
    return creds.token

def call_imagen(project_id: str, token: str, prompt: str, aspect_ratio: str, sample_count: int):
    url = (
        f"https://{LOCATION}-aiplatform.googleapis.com/v1/"
        f"projects/{project_id}/locations/{LOCATION}/publishers/google/models/{MODEL}:predict"
    )
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    body = {
        "instances": [{"prompt": prompt}],
        "parameters": {
            "sampleCount": sample_count,
            "aspectRatio": aspect_ratio,
            "outputOptions": {"mimeType": MIME, "compressionQuality": COMPRESSION_QUALITY},
            "enhancePrompt": True,
            "includeRaiReason": True,
        },
    }
    resp = requests.post(url, headers=headers, json=body, timeout=300)
    if resp.status_code != 200:
        raise RuntimeError(f"HTTP {resp.status_code}: {resp.text[:500]}")
    data = resp.json()
    results = []
    for pred in data.get("predictions", []):
        b64 = pred["bytesBase64Encoded"]
        mime = pred.get("mimeType", MIME)
        results.append((b64, mime))
    return results

# ===== Action =====
if st.button("🚀 Tạo ảnh & Tải ZIP", use_container_width=True):
    if not project_id:
        st.error("Vui lòng nhập **Project ID**."); st.stop()
    if not sa_file:
        st.error("Vui lòng tải lên **sa.json**."); st.stop()
    if not prompts_file:
        st.error("Vui lòng tải lên **prompts.txt**."); st.stop()

    try:
        sa_dict = json.loads(sa_file.getvalue().decode("utf-8"))
    except Exception as e:
        st.error(f"Không đọc được sa.json: {e}")
        st.stop()

    prompts_raw = prompts_file.getvalue().decode("utf-8").splitlines()
    prompts = [p.strip() for p in prompts_raw if p.strip()]
    if not prompts:
        st.error("`prompts.txt` rỗng."); st.stop()

    with st.spinner("Đang lấy Access Token…"):
        try:
            token = get_token_from_sa_json(sa_dict)
        except Exception as e:
            st.error(f"Lỗi lấy token: {e}")
            st.stop()

    progress = st.progress(0)
    log = st.empty()

    total = len(prompts)
    ok_images = 0

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for i, prompt in enumerate(prompts, start=1):
            log.info(f"Đang xử lý [{i}/{total}] — {prompt}")
            try:
                results = call_imagen(project_id, token, prompt, aspect_ratio, num_per_prompt)
                if not results:
                    zf.writestr(f"{i}_ERROR.txt", f"{prompt}\n\nError: No predictions returned")
                else:
                    for idx, (b64, mime) in enumerate(results, start=1):
                        img_bytes = base64.b64decode(b64)
                        ext = "jpg" if "jpeg" in mime else "png"
                        zf.writestr(f"{i}_{idx}.{ext}", img_bytes)
                        ok_images += 1
            except Exception as e:
                zf.writestr(f"{i}_ERROR.txt", f"{prompt}\n\nError:\n{str(e)}")

            progress.progress(i / total)

    buffer.seek(0)
    st.success(f"Hoàn tất: tạo {ok_images} ảnh cho {len(prompts)} prompt.")
    st.download_button(
        "📦 Tải về images.zip",
        data=buffer.getvalue(),
        file_name="images.zip",
        mime="application/zip",
        use_container_width=True,
    )

st.caption("• Mỗi người dùng nên dùng `sa.json` của **chính họ**. Tool chạy cục bộ, không lưu dữ liệu ra ngoài.")