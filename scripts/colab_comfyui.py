"""Start ComfyUI with FLUX/WAN on Colab T4."""
import subprocess, sys, os, time, json, urllib.request, logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("colab_comfyui")

COMFY_DIR = "/content/ComfyUI"
COMFY_PORT = 8188

def install_comfyui():
    if os.path.exists(COMFY_DIR):
        return
    subprocess.run(["git", "clone", "https://github.com/comfyanonymous/ComfyUI.git", COMFY_DIR], check=True)
    subprocess.run(["pip", "install", "-q", "-r", f"{COMFY_DIR}/requirements.txt"], check=True)
    # Install custom nodes for FLUX
    custom = f"{COMFY_DIR}/custom_nodes"
    nodes = [
        "https://github.com/comfyanonymous/ComfyUI_Flux",
    ]
    for url in nodes:
        name = url.rstrip("/").split("/")[-1]
        if not os.path.exists(f"{custom}/{name}"):
            subprocess.run(["git", "clone", url, f"{custom}/{name}"], capture_output=True)
    # Download FLUX model
    models = f"{COMFY_DIR}/models/unet"
    os.makedirs(models, exist_ok=True)
    flux_path = f"{models}/flux1-dev-fp8.safetensors"
    if not os.path.exists(flux_path):
        subprocess.run([
            "wget", "-O", flux_path,
            "https://huggingface.co/lllyasviel/flux1-dev-fp8/resolve/main/flux1-dev-fp8.safetensors"
        ], capture_output=True)
    # Download CLIP + VAE
    clip = f"{COMFY_DIR}/models/clip"
    os.makedirs(clip, exist_ok=True)
    for fname, url in [
        ("clip_l.safetensors", "https://huggingface.co/comfyanonymous/flux_text_encoders/resolve/main/clip_l.safetensors"),
        ("t5xxl_fp8_e4m3fn.safetensors", "https://huggingface.co/comfyanonymous/flux_text_encoders/resolve/main/t5xxl_fp8_e4m3fn.safetensors"),
    ]:
        if not os.path.exists(f"{clip}/{fname}"):
            subprocess.run(["wget", "-O", f"{clip}/{fname}", url], capture_output=True)
    vae = f"{COMFY_DIR}/models/vae"
    os.makedirs(vae, exist_ok=True)
    if not os.path.exists(f"{vae}/ae.safetensors"):
        subprocess.run([
            "wget", "-O", f"{vae}/ae.safetensors",
            "https://huggingface.com/black-forest-labs/FLUX.1-dev/resolve/main/vae/diffusion_pytorch_model.safetensors"
        ], capture_output=True)
    log.info("ComfyUI + FLUX installed")

def start():
    install_comfyui()
    log.info("Starting ComfyUI...")
    proc = subprocess.Popen(
        [sys.executable, "main.py", "--listen", "0.0.0.0", "--port", str(COMFY_PORT)],
        cwd=COMFY_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    # Wait for it to be ready
    for i in range(60):
        try:
            r = urllib.request.urlopen(f"http://127.0.0.1:{COMFY_PORT}/system/stats", timeout=2)
            if r.status == 200:
                log.info(f"ComfyUI ready on port {COMFY_PORT}")
                return proc
        except:
            pass
        time.sleep(2)
    log.warning("ComfyUI may not have started")
    return proc

if __name__ == "__main__":
    start()
