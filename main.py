
import os
import base64
import urllib.request
import urllib.parse
import urllib.error
import time

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from google import genai
from google.genai import types, errors


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")


# ==========================================
# 2. GEMINI CLIENT - AI CHAT
# ==========================================

client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(
        timeout=60000
    )
)


# ==========================================
# 3. FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Gemini AI Chat & Pollinations Image Generator",
    version="2.0.0"
)


# ==========================================
# 4. CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# 5. REQUEST MODELS
# ==========================================

class ChatRequest(BaseModel):
    message: str


class ImageRequest(BaseModel):
    prompt: str


# ==========================================
# 6. HOME ROUTE
# ==========================================

@app.get("/")
def home():

    return {
        "status": "success",
        "message": "Gemini AI Chat and Pollinations Image Generator is Running!"
    }


# ==========================================
# 7. AI CHAT - GEMINI API
# ==========================================

@app.post("/chat")
def chat(request: ChatRequest):

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    try:

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=request.message
        )

        if not response.text:
            raise HTTPException(
                status_code=502,
                detail="Gemini returned an empty response"
            )

        return {
            "reply": response.text
        }

    except errors.APIError as e:

        raise HTTPException(
            status_code=502,
            detail=f"Gemini API Error: {e.message}"
        )

    except HTTPException:
        raise

    except Exception as e:

        print("Gemini Chat Error:", str(e))

        raise HTTPException(
            status_code=500,
            detail=f"Chat failed: {str(e)}"
        )


# ==========================================
# 8. IMAGE GENERATION - POLLINATIONS AI
# ==========================================

@app.post("/generate-image")
def generate_image(request: ImageRequest):

    if not request.prompt.strip():
        raise HTTPException(
            status_code=400,
            detail="Image prompt cannot be empty"
        )

    prompt = request.prompt.strip()

    print("\n================================")
    print("Image Generation Request:", prompt)
    print("================================")

    encoded_prompt = urllib.parse.quote(
        prompt,
        safe=""
    )

    image_url = (
        f"https://image.pollinations.ai/prompt/{encoded_prompt}"
        "?width=768&height=768&nologo=true"
    )

    # Maximum 3 attempts for temporary errors
    for attempt in range(1, 4):

        try:

            print(f"Generating image - Attempt {attempt}/3")

            req = urllib.request.Request(
                image_url,
                headers={
                    "Accept": "image/*",
                    "User-Agent": "Mozilla/5.0"
                }
            )

            with urllib.request.urlopen(
                req,
                timeout=180
            ) as response:

                image_data = response.read()

                mime_type = response.headers.get(
                    "Content-Type",
                    ""
                ).split(";")[0].lower()

                status_code = response.status

            # Check HTTP status
            if status_code != 200:
                raise HTTPException(
                    status_code=502,
                    detail=f"Unexpected provider status: {status_code}"
                )

            # Validate image format
            if mime_type not in (
                "image/jpeg",
                "image/png",
                "image/webp",
                "image/gif"
            ):
                raise HTTPException(
                    status_code=502,
                    detail=f"Invalid image format: {mime_type}"
                )

            # Validate image data
            if not image_data:
                raise HTTPException(
                    status_code=502,
                    detail="Pollinations returned an empty image"
                )

            # Check image signature
            valid_image = (
                image_data.startswith(b"\xff\xd8\xff")
                or image_data.startswith(b"\x89PNG\r\n\x1a\n")
                or image_data.startswith(b"RIFF")
                or image_data.startswith(b"GIF8")
            )

            if not valid_image:
                raise HTTPException(
                    status_code=502,
                    detail="Received invalid image data"
                )

            # Convert image to Base64
            image_base64 = base64.b64encode(
                image_data
            ).decode("utf-8")

            print("Image Generated Successfully!")
            print("Image Format:", mime_type)
            print("Image Size:", len(image_data), "bytes")
            print("================================\n")

            return {
                "image": image_base64,
                "mime_type": mime_type,
                "message": "Image generated successfully"
            }

        except urllib.error.HTTPError as e:

            # Read response safely as bytes
            error_data = e.read()

            print("Pollinations HTTP Error:", e.code)
            print("Attempt:", attempt)

            # HTTP 402 - Payment/access restriction
            if e.code == 402:

                print(
                    "Provider returned HTTP 402. "
                    "No automatic retry."
                )

                raise HTTPException(
                    status_code=402,
                    detail=(
                        "Pollinations returned HTTP 402. "
                        "The current API request is not being "
                        "accepted under the provider's access "
                        "or payment conditions. Check the "
                        "official Pollinations API documentation."
                    )
                )

            # HTTP 429 - Rate limit
            if e.code == 429:

                retry_after = e.headers.get("Retry-After")

                print("Pollinations rate limit reached.")
                print("Retry-After:", retry_after)

                raise HTTPException(
                    status_code=429,
                    detail=(
                        "Pollinations rate limit reached. "
                        "Please wait before generating another image."
                    ),
                    headers={
                        "Retry-After": retry_after or "45"
                    }
                )

            # Other HTTP errors
            print(
                "Provider response type:",
                e.headers.get("Content-Type", "Unknown")
            )

            if e.code < 500 or attempt == 3:

                raise HTTPException(
                    status_code=502,
                    detail=f"Pollinations API Error: HTTP {e.code}"
                )

        except urllib.error.URLError as e:

            print("Connection Error:", str(e.reason))

            if attempt == 3:

                raise HTTPException(
                    status_code=504,
                    detail=f"Pollinations connection failed: {e.reason}"
                )

        except TimeoutError:

            print("Image generation timed out.")

            if attempt == 3:

                raise HTTPException(
                    status_code=504,
                    detail="Pollinations image generation timed out."
                )

        except HTTPException:
            raise

        except Exception as e:

            print("Unexpected Image Error:", str(e))

            raise HTTPException(
                status_code=500,
                detail=f"Image generation failed: {str(e)}"
            )

        # Retry only temporary failures
        if attempt < 3:

            print("Temporary error. Retrying in 5 seconds...")
            time.sleep(5)

    raise HTTPException(
        status_code=502,
        detail="Image generation failed after 3 attempts."
    )


# ==========================================
# 9. RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        reload=True
    )
