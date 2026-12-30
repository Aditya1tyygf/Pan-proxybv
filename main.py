from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import httpx
import re

app = FastAPI(title="Mobile to PAN API", version="1.0.0")

# Original source URL
SOURCE_URL = "https://mobileto-pan.vercel.app/number={number}"

# Fields to remove from response
REMOVE_FIELDS = ["developer", "powered_by"]


@app.get("/")
async def root():
    return {"status": "ok", "message": "Mobile to PAN API is running"}


@app.get("/number={number}")
async def get_pan(number: str):
    # Validate 10-digit mobile number
    if not re.fullmatch(r"[6-9]\d{9}", number):
        raise HTTPException(status_code=400, detail="Invalid mobile number. Must be 10 digits starting with 6-9.")

    url = SOURCE_URL.format(number=number)

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            data = resp.json()
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail="Upstream error")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Failed to reach upstream service")
    except ValueError:
        raise HTTPException(status_code=502, detail="Invalid response from upstream")

    # Remove unwanted fields
    for field in REMOVE_FIELDS:
        data.pop(field, None)

    return JSONResponse(content=data)


@app.get("/api/{number}")
async def get_pan_api(number: str):
    return await get_pan(number)
