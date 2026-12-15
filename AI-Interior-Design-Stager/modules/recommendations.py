def get_recommendations(room, style, palette):
    style_items = {
        "Modern minimalist": [
            ("Low-profile sofa", "Clean silhouette and neutral upholstery."),
            ("Layered warm lighting", "Combine ceiling, floor and accent lights."),
            ("Closed storage", "Reduce visual clutter and keep surfaces calm."),
        ],
        "Scandinavian": [
            ("Light oak furniture", "Natural wood adds warmth and simplicity."),
            ("Textured neutral rug", "Adds comfort without overwhelming the room."),
            ("Indoor greenery", "Softens the space with natural colour."),
        ],
        "Luxury contemporary": [
            ("Statement accent chair", "A sculptural piece creates a focal point."),
            ("Brass or metallic accents", "Use sparingly for a refined finish."),
            ("Layered curtains", "Sheer and blackout layers add depth."),
        ],
        "Bohemian": [
            ("Patterned cushions", "Mix patterns within a coordinated palette."),
            ("Woven pendant light", "Adds texture and a relaxed character."),
            ("Large leafy plants", "Bring softness and organic shapes."),
        ],
        "Industrial": [
            ("Metal-frame shelving", "Functional storage with an industrial edge."),
            ("Textured lighting", "Black metal fixtures create contrast."),
            ("Warm wood accents", "Balance harder finishes with natural materials."),
        ],
        "Japandi": [
            ("Low natural-wood furniture", "Simple forms and grounded proportions."),
            ("Linen textiles", "Soft, tactile layers keep the room calm."),
            ("Ceramic decor", "A few handcrafted pieces add character."),
        ],
        "Traditional Indian": [
            ("Carved wood accent", "Introduce craftsmanship as a focal point."),
            ("Handwoven textiles", "Use cushions or rugs for rich texture."),
            ("Brass decor accents", "Add warmth through restrained detailing."),
        ],
        "Mid-century modern": [
            ("Tapered-leg furniture", "A classic silhouette with visual lightness."),
            ("Geometric rug", "Adds pattern and defines the seating area."),
            ("Warm wood sideboard", "Combines storage with timeless character."),
        ],
    }
    return style_items.get(style, [
        ("Functional furniture", f"Choose pieces scaled for the {room.lower()}."),
        ("Layered lighting", "Combine ambient and task lighting."),
        ("Finishing touches", "Use textiles, art and greenery to add personality."),
    ])
