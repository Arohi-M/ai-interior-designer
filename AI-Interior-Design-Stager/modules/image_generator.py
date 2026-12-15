
import os
import base64
from io import BytesIO

import requests
from PIL import Image


MODEL_NAME = os.getenv(
    "CLOUDFLARE_MODEL",
    "@cf/black-forest-labs/flux-2-klein-4b"
)


def build_design_prompt(
    room_type, style, palette, budget,
    preserve, instructions, variation
):
    structure = (
        "Preserve the original room architecture, camera angle, "
        "perspective, wall positions, windows, doors and room geometry."
        if preserve else
        "You may propose a more substantial but physically realistic layout refresh."
    )

    extra = (
        instructions.strip()
        if instructions and instructions.strip()
        else "Use your design judgment to create a cohesive, functional space."
    )

    variation_note = {
        "1 · Balanced": "Create a tasteful, practical and balanced design.",
        "2 · Creative": "Introduce distinctive design elements while keeping the room livable.",
        "3 · Bold": "Use an expressive design direction without clutter."
    }.get(variation, "")

    return f"""
You are an expert interior designer and architectural visualization artist.

Edit the provided original room photograph.
The output must be a redesign of the same room, not an unrelated room.

Room type: {room_type}
Interior style: {style}
Colour palette: {palette}
Budget preference: {budget}

Architecture instructions:
{structure}

Client instructions:
{extra}

Variation:
{variation_note}

Create a photorealistic professionally staged interior.
Add appropriate furniture, lighting, textiles, decorations,
plants and finishes according to the selected style.

Maintain realistic furniture scale, natural perspective,
believable shadows and functional circulation space.

Keep existing doors and windows recognizable.
Do not add text, watermarks, labels, people or collages.

Return one finished redesigned room image.
"""


def generate_redesign(image: Image.Image, prompt: str):

    token = os.getenv("CLOUDFLARE_API_TOKEN")
    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")

    if not token:
        raise RuntimeError(
            "CLOUDFLARE_API_TOKEN is missing from .env"
        )

    if not account_id:
        raise RuntimeError(
            "CLOUDFLARE_ACCOUNT_ID is missing from .env"
        )

    # Prepare the reference image.
    # Klein 4B reference images must be smaller than 512x512.
    image = image.convert("RGB")
    image.thumbnail((512, 512))

    image_buffer = BytesIO()
    image.save(image_buffer, format="JPEG", quality=90)
    image_bytes = image_buffer.getvalue()

    # Choose a practical output size while retaining aspect ratio.
    original_width, original_height = image.size

    def valid_dimension(value):
        value = round(value / 64) * 64
        return max(256, min(1024, value))

    width = valid_dimension(original_width)
    height = valid_dimension(original_height)

    url = (
        "https://api.cloudflare.com/client/v4/accounts/"
        f"{account_id}/ai/run/{MODEL_NAME}"
    )

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # FLUX.2 Klein requires multipart/form-data.
    # Requests automatically creates the multipart boundary.
    data = {
        "prompt": prompt,
        "width": str(width),
        "height": str(height),
        "guidance": "4"
    }

    files = {
        "input_image_0": (
            "room.jpg",
            image_bytes,
            "image/jpeg"
        )
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            data=data,
            files=files,
            timeout=300
        )

        if not response.ok:
            try:
                error_data = response.json()
                error_message = str(error_data)
            except ValueError:
                error_message = response.text[:1500]

            raise RuntimeError(
                f"Cloudflare API error ({response.status_code}): "
                f"{error_message}"
            )

        # Klein normally returns a JSON result containing
        # the generated image as a Base64 string.
        content_type = response.headers.get(
            "Content-Type", ""
        ).lower()

        if "application/json" in content_type:
            result_data = response.json()

            if result_data.get("success") is False:
                raise RuntimeError(
                    str(result_data.get("errors", result_data))
                )

            result = result_data.get("result", {})

            encoded_image = result.get("image")

            if not encoded_image:
                raise RuntimeError(
                    "Cloudflare responded successfully, "
                    "but no generated image was found."
                )

            if encoded_image.startswith("data:"):
                encoded_image = encoded_image.split(",", 1)[1]

            generated_bytes = base64.b64decode(
                encoded_image
            )

        else:
            generated_bytes = response.content

        generated_image = Image.open(
            BytesIO(generated_bytes)
        ).convert("RGB")

        return (
            generated_image,
            "Successfully generated using Cloudflare FLUX.2 Klein 4B."
        )

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "Cloudflare image generation timed out. Please retry."
        )

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Cloudflare connection error: {error}"
        )

    except Exception as error:
        if isinstance(error, RuntimeError):
            raise

        raise RuntimeError(
            f"Could not process the generated image: {error}"
        )
