GENERATORS = {
    "luma": {
        "resolution": (640, 360),
        "watermarks": [
            {
                "label": "logo",
                "bbox": {"left": 520, "top": 21, "width": 99, "height": 25},
                "blur_kernel": 5,
                "blur_sigma": 2.0,
            }
        ],
    },
    "runway": {
        "resolution": (1280, 720),
        "watermarks": [
            {
                "label": "logo",
                "bbox": {"left": 1140, "top": 655, "width": 130, "height": 35},
                "blur_kernel": 5,
                "blur_sigma": 2.0,
            }
        ],
    },
}
