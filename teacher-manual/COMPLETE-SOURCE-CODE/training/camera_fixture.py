"""Build a Chromium camera fixture from a held-out photograph, without altering training."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent
rows = json.loads((root / "runs" / "predictions.json").read_text())
row = next(row for row in rows if row["split"] == "test" and row["accepted"]
           and row["actual"] == "Healthy Leaf" and row["rawPrediction"] == row["actual"])
with Image.open(root / "data" / row["path"]) as image:
    image = image.resize((320, 320), Image.Resampling.BILINEAR)
    yuv = np.asarray(image.convert("YCbCr"))
with (root / "runs" / "held-out-camera.y4m").open("wb") as stream:
    stream.write(b"YUV4MPEG2 W320 H320 F30:1 Ip A1:1 C420jpeg\n")
    for _ in range(90):
        stream.write(b"FRAME\n")
        stream.write(yuv[:, :, 0].tobytes())
        stream.write(yuv[::2, ::2, 1].tobytes())
        stream.write(yuv[::2, ::2, 2].tobytes())
print("Camera fixture from", row["path"])

