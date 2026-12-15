# AI Interior Design Stager — Demo & Viva Notes

## 60-second project explanation
AI Interior Design Stager is a virtual room redesign application. A user uploads a photo of an existing room, selects the room type, design style, colour palette and budget preference, and can add custom instructions. The application preprocesses the image and sends it with a structured prompt to a multimodal generative AI image-editing model. The model returns a redesigned image, which is displayed beside the original. Users can download the result and review suggested furniture and finishing touches.

## Problem statement
People may know the interior style they like but find it difficult to imagine how it will look in their own room. Manual experimentation and professional visualization can take time and money. The project explores how generative AI can make early-stage interior visualization more accessible.

## Objectives
1. Build a simple interface for uploading room photos.
2. Allow users to specify room type, style, palette and design instructions.
3. Use image-conditioned generative AI to edit the uploaded room.
4. Compare original and redesigned images.
5. Provide basic design suggestions and downloadable results.

## Technology stack
- Python: application logic
- Streamlit: interactive web UI
- Pillow: image loading, orientation correction and resizing
- Google Gen AI Python SDK: model API integration
- Gemini image model: image-conditioned design generation
- python-dotenv: local API-key configuration
- Git/GitHub: source control

## How the AI works
1. User uploads an image.
2. Pillow corrects orientation, converts to RGB and resizes the image.
3. The app constructs a prompt from room type, style, palette, budget, layout-preservation preference and user instructions.
4. The original image and prompt are sent to the Gemini image model.
5. The app extracts the generated image from the model response.
6. Streamlit displays the before/after result and provides a PNG download.

## Important honesty point
The current prototype uses a hosted multimodal generative AI model for image editing. It does not yet train a custom model, calculate room dimensions, or guarantee exact preservation of every architectural detail. The furniture suggestions are rule-based recommendations, not products retrieved from a live store catalog.

## Likely viva questions

**Q1. Is this an AI/ML project?**  
Yes. It integrates a generative AI image model that conditions its output on the uploaded room photograph and a user-defined design prompt.

**Q2. Are you training your own model?**  
No. The current prototype integrates a pretrained hosted image-generation/editing model. Fine-tuning or training a domain-specific model is a possible future extension.

**Q3. What is image-to-image generation?**  
It is a generative task in which an input image and instructions guide the creation of a modified output image.

**Q4. Why use prompt engineering?**  
The prompt converts the user's choices into explicit design constraints, such as style, palette, room type and which architectural elements should remain unchanged.

**Q5. Does the app preserve exact dimensions?**  
No. It attempts to preserve visible layout and perspective, but it is not a measurement or CAD system.

**Q6. What are the limitations?**  
Output quality depends on input photo quality, model availability and prompt interpretation. It may alter small details, and API use can have quotas or costs.

**Q7. What can be added in future?**  
Room segmentation, editable masks, dimension-aware furniture placement, product catalog integration, budget optimization, AR/VR and multi-room planning.
