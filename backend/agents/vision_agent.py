"""Runs uploaded medical images through the vision service."""
from services.vision_service import analyze_image


class VisionAgent:
    def __init__(self):
        self.name = "VisionAgent"

    def process(self, image_paths: list) -> dict:
        if not image_paths:
            return {"status": "skipped", "message": "No images provided", "descriptions": []}

        descriptions = []
        for path in image_paths:
            descriptions.append({"path": path, "description": analyze_image(path)})

        return {
            "status": "ok",
            "message": f"Analyzed {len(descriptions)} image(s)",
            "descriptions": descriptions,
        }
