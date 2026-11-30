import random
from datetime import datetime, timezone

from fastapi import APIRouter, File, UploadFile
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/api", tags=["Maritime"])


@router.post("/analyze")
async def analyze_maritime(
    sar_image: UploadFile | None = File(None),
    optical_image: UploadFile | None = File(None),
    ais_file: UploadFile | None = File(None),
):
    names = "".join(
        [
            await read_name(sar_image),
            await read_name(optical_image),
            await read_name(ais_file),
        ]
    )
    seed = sum(ord(character) for character in names)
    rng = random.Random(seed)

    detections = []
    vessel_count = rng.randint(12, 18)
    for index in range(vessel_count):
        confidence = round(rng.uniform(0.82, 0.98), 2)
        status = "Confirmed" if index < 10 else ("Dark ship" if index < 14 else "Ghost ship")
        detections.append(
            {
                "id": f"V-{4271 + index}",
                "name": ["Ocean Pearl", "Nordic Star", "Blue Horizon", "Sea Falcon", "Atlas Trader"][index % 5],
                "source": "SAR + Optical" if index % 3 else "SAR",
                "status": status,
                "confidence": confidence,
                "speed": round(rng.uniform(8.2, 24.8), 1),
                "heading": rng.randint(0, 359),
                "x": round(rng.uniform(0.08, 0.88), 3),
                "y": round(rng.uniform(0.12, 0.86), 3),
                "w": round(rng.uniform(0.025, 0.065), 3),
                "h": round(rng.uniform(0.06, 0.13), 3),
                "angle": rng.randint(-40, 40),
            }
        )

    return JSONResponse(
        {
            "run_id": f"RUN-{datetime.now(timezone.utc):%Y%m%d-%H%M}",
            "processed_at": datetime.now(timezone.utc).isoformat(),
            "source_count": sum(bool(item) for item in (sar_image, optical_image, ais_file)),
            "detections": detections,
            "summary": {
                "total": len(detections),
                "confirmed": sum(d["status"] == "Confirmed" for d in detections),
                "dark": sum(d["status"] == "Dark ship" for d in detections),
                "ghost": sum(d["status"] == "Ghost ship" for d in detections),
                "confidence": round(sum(d["confidence"] for d in detections) / len(detections), 3),
            },
        }
    )


async def read_name(upload: UploadFile | None) -> str:
    if upload is None:
        return ""
    await upload.seek(0)
    content = await upload.read()
    return upload.filename or str(len(content))
