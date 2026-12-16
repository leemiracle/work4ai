"""verify #8 Wav2Lip 素材准备：astronaut 人脸图 + 合成语音段 wav"""
import numpy as np, wave, os

# 1. 人脸图（skimage astronaut 内置）
from skimage.data import astronaut
from PIL import Image
img = Image.fromarray(astronaut())
os.makedirs("/usr-data/data2/aiplus/awesome-universe/verify/8-assets", exist_ok=True)
img.save("/usr-data/data2/aiplus/awesome-universe/verify/8-assets/face.jpg")
print("face.jpg", img.size)

# 2. 音频：模拟语音节奏（低频共振峰变化的可听段，mel 特征丰富）
sr = 16000; dur = 4.0
t = np.linspace(0, dur, int(sr * dur), False)
env = 0.5 * (1 + np.sin(2 * np.pi * 3 * t))  # 3Hz 音节包络
f0 = 120 + 40 * np.sin(2 * np.pi * 1.5 * t)  # 基频起伏
x = np.zeros_like(t)
for h in range(1, 6):
    x += (0.6 / h) * np.sin(2 * np.pi * f0 * h * t)
x = (x * env).astype(np.float32)
w = wave.open("/usr-data/data2/aiplus/awesome-universe/verify/8-assets/speech.wav", "w")
w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((x * 32767 * 0.4).astype(np.int16).tobytes()); w.close()
print("speech.wav", os.path.getsize("/usr-data/data2/aiplus/awesome-universe/verify/8-assets/speech.wav"), "B")
