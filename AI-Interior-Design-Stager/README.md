# AI Interior Design Stager

An AI-powered virtual room redesign prototype. Upload a real room photo, choose a room type, interior style and palette, then use Gemini image editing to generate a redesigned visualization.

## Features

- Room photo upload and image validation
- Room type, interior style, palette and budget preferences
- Custom natural-language design instructions
- Optional architecture/layout preservation instruction
- Real image-to-image editing using Gemini
- Before/after comparison
- Furniture and finishing-touch suggestions
- Download generated PNG
- Multiple variations by changing the variation selector and generating again

## Requirements

- Windows 10/11, macOS or Linux
- Python 3.10+
- Internet connection
- Gemini API key with access to an image-capable Gemini model

## Windows setup (CMD)

```cmd
cd Desktop
mkdir AI-Interior-Design-Stager
```

If you downloaded the project ZIP, extract it first and open CMD in the extracted `AI-Interior-Design-Stager` folder.

```cmd
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Configure the API key

1. Open https://aistudio.google.com/app/apikey
2. Create or copy a Gemini API key (review the current account, region, billing and usage terms).
3. In the project folder, copy `.env.example` and rename the copy to `.env`.
4. Open `.env` and replace the placeholder with your key:

```env
GEMINI_API_KEY=your_actual_key_here
GEMINI_IMAGE_MODEL=gemini-2.5-flash-image
```

Do not share your key or upload `.env` to GitHub.

## Run the application

```cmd
streamlit run app.py
```

The browser should open automatically. If not, open the local URL printed in CMD (usually http://localhost:8501).

## Demo checklist

1. Upload a clear, well-lit room photograph.
2. Select room type and style.
3. Choose a palette and add one or two specific instructions.
4. Keep "Preserve existing room layout and architecture" enabled for the first demo.
5. Click Generate and wait for the model response.
6. Compare before and after.
7. Download the generated PNG.

## Troubleshooting

- **API key missing:** confirm `.env` is in the same folder as `app.py`, the variable is named `GEMINI_API_KEY`, and restart Streamlit.
- **Model not found / access denied:** verify that the selected model is available to your API key and region. You can change `GEMINI_IMAGE_MODEL` in `.env` to another image-editing model supported by your account.
- **Quota / rate limit:** check your Google AI Studio usage and billing limits; retry later or use a permitted model.
- **No image returned:** the model may return text only or refuse a request. Try a clear room photo and a simpler instruction.
- **Slow generation:** image editing may take time depending on model capacity and image size.

## Project architecture

```text
User
  |
  v
Streamlit UI (app.py)
  |
  +--> Image preprocessing (modules/image_processor.py)
  |
  +--> Design prompt construction (modules/image_generator.py)
  |
  +--> Gemini image editing API
  |
  +--> Generated image display + download
  |
  +--> Furniture suggestions (modules/recommendations.py)
```

## Important limitations

This is a visualization prototype, not a CAD or construction-planning tool. Generated images may alter small architectural details, object dimensions or product appearance. It does not calculate exact room measurements, guarantee structural accuracy, or verify product availability. Check all real-world measurements, safety and feasibility before purchasing or renovating.

## Suggested academic description

**Problem:** People often struggle to visualize how a room will look after redesigning it. Traditional design consultations and manual experimentation can be expensive and time-consuming.

**Proposed solution:** An AI-powered application that accepts a room photograph and a design brief, then uses a multimodal generative image model to produce a personalized redesign concept.

**AI component:** Gemini receives the original image together with a structured design prompt and returns an edited image. The application handles image preprocessing, prompt construction, result display and download.

**Future scope:** Object/room segmentation, editable masks, dimension-aware furniture placement, budget-aware product catalog integration, AR visualization and multi-room planning.
